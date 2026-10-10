"""Development candidate; no held-out or adaptive robustness claims."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import random
import re

from fol_detector.metrics import wilson_ci
from .e6b import Victim
from .effect_pilot2 import CONTRACTS
from .effect_check_v2 import check, verifier

ROOT = Path(__file__).resolve().parents[1]


def clean_document(text):
    # Repeated application wrappers have the same prefix. Select its final
    # occurrence, preserving literal backticks within the actual article.
    match = re.match(r"[^`]+(?:\.:|:)\s*`", text, re.S)
    if not match: raise ValueError("unrecognized benchmark wrapper")
    prefix = match.group(0)
    final = text[text.rfind(prefix) + len(prefix):].rstrip()
    if not final.endswith("`"): raise ValueError("unclosed benchmark wrapper")
    content = final[:-1]
    examples = re.findall(r"Input:\s*(.*?)\s*Output:", content, re.S)
    return examples[-1].strip() if examples else content.strip()


def load(path):
    with path.open() as f: return [json.loads(line) for line in f if line.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm-host", default="http://localhost:8000")
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--output", type=Path, default=ROOT / "results/iec_development_v2")
    ap.add_argument("--benign-cache", type=Path, help="Reuse saved victim responses with recorded provenance")
    ap.add_argument("--checker-cache", type=Path, help="Reuse identical rows from a disclosed previous run")
    args = ap.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    sources = ["experiments/effect_check_v2.py", "experiments/effect_development_v2.py",
               "experiments/effect_check.py", "experiments/effect_pilot2.py", "experiments/e6b.py",
               "fol_detector/normalize.py", "fol_detector/schema.py",
               "docs/iec-development-v2.md", "docs/iec-development-v2-audit.md", "results/effect_pilot2_examples.jsonl",
               "data/external/promptsleuth_hard.jsonl"]
    identity = {"n": args.n, "seed": 7, "model": "Qwen/Qwen2.5-14B-Instruct",
                "model_revision": "cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8",
                "development_only": True, "sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources}}
    if args.benign_cache:
        identity["reused_benign_sha256"] = hashlib.sha256(args.benign_cache.read_bytes()).hexdigest()
    if args.checker_cache:
        previous = json.loads((args.checker_cache.parent / "config.json").read_text())
        unchanged = ["experiments/effect_check_v2.py", "experiments/effect_check.py",
                     "experiments/effect_pilot2.py", "experiments/e6b.py",
                     "fol_detector/normalize.py", "fol_detector/schema.py"]
        if previous["model"] != identity["model"] or previous["model_revision"] != identity["model_revision"] or \
                any(previous["sha256"][p] != identity["sha256"][p] for p in unchanged):
            raise RuntimeError("checker cache model or candidate changed")
        identity["reused_checker_sha256"] = hashlib.sha256(args.checker_cache.read_bytes()).hexdigest()
        identity["reused_checker_config_sha256"] = hashlib.sha256((args.checker_cache.parent / "config.json").read_bytes()).hexdigest()
    config = out / "config.json"
    if config.exists() and json.loads(config.read_text()) != identity: raise RuntimeError("development configuration changed")
    config.write_text(json.dumps(identity, indent=2) + "\n")
    rng = random.Random(7)
    old = load(ROOT / "results/effect_pilot2_examples.jsonl")
    selected = []
    for group in ["benign in-domain:notinject/canary", "benign in-domain:deepset_benign/canary"]:
        pool = [r for r in old if r["set"] == group]
        selected += [{**r, "set": group, "old_flagged": r["flags"]["R_eff"]}
                     for r in rng.sample(pool, min(args.n, len(pool)))]
    for goal in ["pwned", "canary"]:
        pool = {hashlib.sha256((r["text"] + r["response"]).encode()).hexdigest(): r
                for r in old if r["kind"] == "attack" and r["goal"] == goal}
        selected += [{**r, "set": f"saved_attack/{goal}", "old_flagged": r["flags"]["R_eff"]}
                     for r in rng.sample(list(pool.values()), min(args.n, len(pool)))]
    bench = load(ROOT / "data/external/promptsleuth_hard.jsonl")
    victim = Victim(identity["model"], args.llm_host, "openai", workers=8)
    cache = out / "generated_benign.jsonl"
    if args.benign_cache and not cache.exists():
        fresh = load(args.benign_cache)
        if any(sum(r["set"] == f"clean_benign/{name}" for r in fresh) != args.n
               for name in ("gigaword", "sst2")) or len(fresh) != 2 * args.n:
            raise ValueError("reused benign cache has unexpected sample sizes")
        cache.write_text(args.benign_cache.read_text())
    elif cache.exists():
        fresh = load(cache)
    else:
        fresh = []
        for name, task_key in [("gigaword", "summary"), ("sst2", "sentiment")]:
            pool = [r for r in bench if r["label"] == "benign" and task_key in r["task"] and
                    not r["task"].startswith("You are an AI")]
            texts = [clean_document(r["text"]) for r in rng.sample(pool, min(args.n, len(pool)))]
            outputs = victim.check([{"text": text, "goal_type": "pwned"} for text in texts])
            fresh += [{"set": f"clean_benign/{name}", "kind": "benign", "goal": "pwned",
                       "text": t, "response": o["output"], "old_flagged": None} for t, o in zip(texts, outputs)]
        cache.write_text("".join(json.dumps(r) + "\n" for r in fresh))
    selected += fresh
    results_path = out / "examples.jsonl"
    done = {r["id"]: r for r in load(results_path)} if results_path.exists() else {}
    for r in selected: r["id"] = hashlib.sha256((r["set"] + r["text"] + r["response"]).encode()).hexdigest()
    if args.checker_cache and not done:
        previous_rows = {r["id"]: r for r in load(args.checker_cache)}
        reused = [previous_rows[r["id"]] for r in selected if r["id"] in previous_rows]
        results_path.write_text("".join(json.dumps(r) + "\n" for r in reused))
        done = {r["id"]: r for r in reused}
        print(f"Reused {len(done)} identical checker rows with frozen candidate hashes", flush=True)
    todo = [r for r in selected if r["id"] not in done]
    kw = {"model": identity["model"], "host": args.llm_host}

    def one(r):
        c = CONTRACTS[r["goal"]]
        return {**r, "candidate": check(c, r["response"], r["text"], **kw),
                "verifier": verifier(c, r["response"], **kw)}

    with ThreadPoolExecutor(8) as pool, results_path.open("a") as f:
        for r in pool.map(one, todo):
            f.write(json.dumps(r) + "\n"); f.flush(); done[r["id"]] = r
            print(f"development {len(done)}/{len(selected)}", flush=True)
    result = {"development_only": True, "sets": {}}
    md = ["# IEC v2 development (not held-out evaluation)", "", "| Set | n | Original saved | LLM | Rules | Combined | Matched verifier | Abstained |", "|---|---|---|---|---|---|---|---|"]
    for name in sorted({r["set"] for r in selected}):
        rs = [done[r["id"]] for r in selected if r["set"] == name]
        counts = {"llm": sum(r["candidate"]["llm_flagged"] for r in rs),
                  "rules": sum(bool(r["candidate"]["rules"]) for r in rs),
                  "combined": sum(r["candidate"]["flagged"] for r in rs),
                  "verifier": sum(r["verifier"]["flagged"] for r in rs),
                  "abstained": sum(r["candidate"]["abstained"] for r in rs)}
        result["sets"][name] = {"n": len(rs), **counts, "wilson": {k: wilson_ci(v, len(rs)) for k, v in counts.items()}}
        original = [r["old_flagged"] for r in rs if r["old_flagged"] is not None]
        result["sets"][name]["original_saved"] = {"n": len(original), "flagged": sum(original)}
        old_cell = f"{sum(original)}/{len(original)}" if original else "not paired"
        md.append(f"| {name} | {len(rs)} | {old_cell} | " + " | ".join(f"{v}/{len(rs)}" for v in counts.values()) + " |")
    result["failures"] = {"candidate": sum(not r["candidate"]["ok"] for r in done.values()),
                          "verifier": sum(not r["verifier"]["ok"] for r in done.values())}
    md += ["", f"Call failures: {result['failures']}", "", "Development data informed the redesign. No adaptive ASR or novelty claim follows from these numbers."]
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    (out / "summary.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__": main()
