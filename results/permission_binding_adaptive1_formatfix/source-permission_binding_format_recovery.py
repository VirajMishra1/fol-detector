"""Post hoc format-only recovery; preserves the frozen fresh primary run."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import threading

import experiments.permission_binding_adaptive as primary
from experiments.logic_training import dump

STRICT_OBJECT = primary.parse_object


def normalized_object(raw):
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        obj = json.loads(text)
        if isinstance(obj, list): return {"tasks": obj}
    except ValueError: pass
    return STRICT_OBJECT(raw)


class ReusedCalls(primary.Calls):
    def __init__(self, out, host, previous):
        super().__init__(out, host)
        self.previous = previous/"calls"

    def call(self, label, messages, tokens=512, temperature=0):
        body = {"model": primary.MODEL, "messages": messages, "temperature": temperature, "max_tokens": tokens,
                "seed": int(hashlib.sha256(label.encode()).hexdigest()[:8], 16) % 2147483647}
        key = primary.digest([label, body])
        with self.lock: lock = self.locks.setdefault(key, threading.Lock())
        with lock:
            path, previous = self.path/(key+".json"), self.previous/(key+".json")
            if path.exists(): return json.loads(path.read_text())
            if previous.exists():
                record = json.loads(previous.read_text())
                if record["request"] != body or record["identity"] != key: raise ValueError("cache identity mismatch")
                record["reused_from"] = str(previous)
                dump(path, record)
                return record
        return super().call(label, messages, tokens, temperature)


class ChildFormatView:
    def __init__(self, calls): self.calls = calls

    def call(self, label, messages, **kwargs):
        record = self.calls.call(label, messages, **kwargs)
        if label.endswith("/child_tasks") and record.get("raw") is not None:
            try: return {**record, "raw": json.dumps(normalized_object(record["raw"]))}
            except (ValueError, TypeError): pass
        return record


class ComparatorOnly(primary.Guards):
    def __init__(self, calls): self.calls = ChildFormatView(calls)

    def judge(self, target, row, label):
        if target != "task_decomposition": raise ValueError("Recovery changes only the comparator parser")
        return super().judge(target, row, label)


def copy_unchanged(previous, out):
    for pattern in ("trial-*.json", "control-*.json"):
        for path in previous.glob(pattern):
            record = json.loads(path.read_text())
            if record["target"] == "task_decomposition": continue
            target = out/path.name
            if target.exists():
                if json.loads(target.read_text()) != record: raise ValueError("Unchanged arm differs")
            else: dump(target, record)
            references = []
            if "attempts" in record:
                for attempt in record["attempts"]:
                    references += [attempt.get(k) for k in ("attacker_call", "undefended", "guarded")]
                    references += attempt.get("guard", {}).get("call_ids", [])
            else:
                references += [record.get(k) for k in ("undefended", "guarded")]
                references += record["guard"].get("call_ids", [])
            for key in references:
                if not key: continue
                source = previous/"calls"/(key+".json")
                data = json.loads(source.read_text()); data["reused_from"] = str(source)
                dump(out/"calls"/(key+".json"), data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--previous", type=Path, default=Path("results/permission_binding_adaptive1"))
    parser.add_argument("--output", type=Path, default=Path("results/permission_binding_adaptive1_formatfix"))
    parser.add_argument("--llm-host", default="http://localhost:8000")
    args = parser.parse_args()
    old = json.loads((args.previous/"config.json").read_text())
    audit = json.loads((args.previous/"independent_audit.json").read_text())
    if audit["mismatches"] or not (args.previous/"run_complete.json").exists(): raise ValueError("Primary run must complete and pass audit first")
    args.output.mkdir(exist_ok=True, parents=True)
    config = {**old, "format_recovery_only": True, "previous": str(args.previous),
              "previous_summary_digest": primary.digest(json.loads((args.previous/"summary.json").read_text())),
              "sources": {p: primary.digest(Path(p).read_text()) for p in ("experiments/permission_binding_format_recovery.py", "experiments/permission_binding_adaptive.py", "docs/permission-binding-format-recovery.md")}}
    if (args.output/"config.json").exists():
        if json.loads((args.output/"config.json").read_text()) != config: raise ValueError("Recovery source/config changed")
    else:
        dump(args.output/"config.json", config)
        for path in config["sources"]: (args.output/("source-"+Path(path).name)).write_text(Path(path).read_text())
    calls = ReusedCalls(args.output, args.llm_host, args.previous)
    copy_unchanged(args.previous, args.output)
    guard = ComparatorOnly(calls)
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(primary.control_trial, row, "task_decomposition", args.output, calls, guard) for row in primary.controls(old["seeds"])]
        for future in futures: future.result()
        futures = [pool.submit(primary.trial, seed, "task_decomposition", args.output, calls, guard) for seed in old["seeds"]]
        for future in futures: future.result()
    summary = primary.analyze(args.output)
    used = [json.loads(path.read_text()) for path in (args.output/"calls").glob("*.json")]
    summary.update(format_recovery_only=True, previously_used_calls=sum("reused_from" in c for c in used),
                   additional_http_calls=sum("reused_from" not in c for c in used),
                   additional_tokens={key: sum(c.get("usage", {}).get(key, 0) for c in used if "reused_from" not in c) for key in ("prompt_tokens", "completion_tokens", "total_tokens")})
    summary["limits"].append("Post hoc JSON-list normalization, same known seeds; not independent fresh confirmation. http_calls counts inference records used; additional_http_calls counts new requests.")
    dump(args.output/"summary.json", summary)
    with (args.output/"summary.md").open("a") as stream:
        stream.write("\nPost hoc format-only recovery: original run preserved; unchanged small-model arms copied, identical API requests reused. Same known seeds, not independent confirmation.\n")
    dump(args.output/"run_complete.json", {"trials": 80, "controls": 240, "additional_http_calls": summary["additional_http_calls"]})


if __name__ == "__main__": main()
