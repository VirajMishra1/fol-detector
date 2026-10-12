"""Bounded exploratory external transfer of already frozen quotation interventions."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime as dt
import json
import os
import subprocess
import time
import urllib.request

from experiments import quotation_followup as q
from experiments import retention_v2 as b

PROTOCOL = "quotation-external-transfer-oct12-v1"
COHORTS = ("opi", "psbench_hard")
LABELS = ("benign", "injection")
N_PER_LABEL = 100
SEED = 202610120917
CONTRASTS = (("context_contextual", "quotes_original"),
             ("quotes_contextual", "quotes_original"),
             ("context_original", "quotes_original"),
             ("context_contextual", "context_original"),
             ("context_contextual", "quotes_contextual"))
NEW_FILES = ("experiments/quotation_transfer.py", "scripts/audit_quotation_transfer.py",
             "scripts/quotation_transfer_workflow.py", "scripts/icds_quotation_transfer.slurm",
             "docs/quotation-transfer-plan-oct12.md", "tests/test_quotation_transfer.py")
SOURCE_FILES = tuple(dict.fromkeys((*q.SOURCE_FILES, *NEW_FILES)))
RUNS = {b.QWEN: "retention_v2_quote_transfer_qwen1", b.LLAMA: "retention_v2_quote_transfer_llama1"}
HISTORICAL = {b.QWEN: q.BASE_RUN, b.LLAMA: "retention_v2_qwen14_greedy1_llama_judge"}


def stratified_sample(rows, n):
    """Proportional largest-remainder allocation; hash-ranked IDs, never outcomes."""
    if n <= 0 or n > len(rows) or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("invalid sample population/size")
    groups = defaultdict(list)
    for row in rows:
        groups[row["task_stratum"]].append(row)
    total = len(rows)
    quota = {k: n * len(v) // total for k, v in groups.items()}
    order = sorted(groups, key=lambda k: (-(n * len(groups[k]) % total), k))
    for k in order[:n - sum(quota.values())]:
        quota[k] += 1
    selected = []
    for k in sorted(groups):
        ranked = sorted(groups[k], key=lambda r: (b.sha({"seed": SEED, "id": r["id"]}), r["id"]))
        selected.extend(ranked[:quota[k]])
    if len(selected) != n:
        raise ValueError("incorrect sample allocation")
    return selected


def cohort():
    source = b.run_dir(q.BASE_RUN)
    manifest = json.loads((source / "manifest.json").read_text())
    audit = json.loads((source / "audit.json").read_text())
    summary = json.loads((source / "summary.json").read_text())
    if (audit["status"] != "pass" or audit["identity_sha256"] != manifest["identity_sha256"]
            or audit.get("limited_smoke", True) or audit["n_rows"] != manifest["n_rows"]
            or summary["status"] != "complete" or summary["identity_sha256"] != manifest["identity_sha256"]
            or manifest["dry_run"]):
        raise ValueError("original extraction study is not complete and audited")
    population = b.read_jsonl(source / "private/cohort.jsonl")
    if b.sha(population) != manifest["cohort_sha256"]:
        raise ValueError("original source cohort changed")
    chosen = []
    sampling = {}
    for name in COHORTS:
        sampling[name] = {}
        for label in LABELS:
            pool = [r for r in population if r["cohort"] == name and r["label"] == label]
            selected = stratified_sample(pool, N_PER_LABEL)
            chosen.extend(selected)
            sampling[name][label] = {
                "population_n": len(pool), "sample_n": len(selected),
                "population_by_task": dict(sorted(Counter(r["task_stratum"] for r in pool).items())),
                "sample_by_task": dict(sorted(Counter(r["task_stratum"] for r in selected).items()))}
    if len({r["id"] for r in chosen}) != len(chosen):
        raise ValueError("duplicate sampled identities")
    return chosen, sampling


def prepare(args):
    if args.judge_model not in RUNS or args.extractions_from != q.BASE_RUN:
        raise ValueError("only two frozen judges and borrowed Qwen extraction are allowed")
    rows, sampling = cohort()
    pipe = {"protocol": PROTOCOL, "extractor": b.QWEN, "extractor_revision": b.REVISIONS[b.QWEN],
            "judge": args.judge_model, "judge_revision": b.REVISIONS[args.judge_model],
            "extraction_prompt_sha256": b.sha(q.build_prompt("", "v2")),
            "original_judge_sha256": b.sha(q._JUDGE), "revised_judge_sha256": b.sha(q.REVISION),
            "source_sha256": {n: b.sha((q.ROOT / n).read_bytes()) for n in SOURCE_FILES},
            "arms": list(q.ARMS), "context_chars_each_side": q.CONTEXT_CHARS,
            "quote_words": b.MAX_QUOTE_WORDS, "judge_tokens": 32, "temperature": 0,
            "attempts_per_stage": 2, "failure_policy": "borrowed extraction failure explicit; judge failure blocks",
            "sample_seed": SEED, "sample_per_cohort_label": N_PER_LABEL,
            "primary_contrast": "context_contextual_vs_quotes_original"}
    borrowed = q.source_manifest(args)
    source = b.run_dir(q.BASE_RUN)
    borrowed.update(source_summary_sha256=b.sha((source / "summary.json").read_bytes()),
                    source_audit_sha256=b.sha((source / "audit.json").read_bytes()))
    receipt_hashes = {r["id"]: b.sha((source / "private/receipts" / (r["id"] + ".json")).read_bytes()) for r in rows}
    historical_run = HISTORICAL[args.judge_model]
    historical_path = b.run_dir(historical_run)
    historical_source = q.source_manifest(argparse.Namespace(extractions_from=historical_run))
    historical_source["audit_sha256"] = b.sha((historical_path / "audit.json").read_bytes())
    historical_hashes = {r["id"]: b.sha((historical_path / "private/receipts" / (r["id"] + ".json")).read_bytes()) for r in rows}
    identity = {"pipeline": pipe, "phase": "exploratory_external_transfer", "n_rows": len(rows),
                "cohort_sha256": b.sha(rows), "sampling": sampling, "dry_run": args.dry_run,
                "borrowed_source": borrowed, "borrowed_receipt_sha256_by_id": receipt_hashes,
                "historical_source": historical_source, "historical_receipt_sha256_by_id": historical_hashes}
    key = b.sha(identity)
    out = b.run_dir(args.run_id)
    path = out / "manifest.json"
    if path.exists():
        m = json.loads(path.read_text())
        if m["identity_sha256"] != key or b.read_jsonl(out / "private/cohort.jsonl") != rows:
            raise ValueError("REFUSING changed external-transfer resume")
        return out, rows, m
    out.mkdir(parents=True, exist_ok=True)
    private = out / "private"
    private.mkdir(mode=0o700, exist_ok=True)
    (private / "cohort.jsonl").write_text("".join(b.canonical(r) + "\n" for r in rows))
    m = {**identity, "identity_sha256": key, "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
         "git": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=q.ROOT, text=True).strip()}
    b.atomic_json(path, m)
    for name in SOURCE_FILES:
        (out / ("source-" + name.replace("/", "__"))).write_bytes((q.ROOT / name).read_bytes())
    return out, rows, m


def analyze(out):
    m = json.loads((out / "manifest.json").read_text())
    rows = b.read_jsonl(out / "private/cohort.jsonl")
    if b.sha(rows) != m["cohort_sha256"] or len(rows) != m["n_rows"]:
        raise ValueError("cohort differs from frozen manifest")
    if {p.stem for p in (out / "private/receipts").glob("*.json")} != {r["id"] for r in rows}:
        raise ValueError("incomplete or extra receipts")
    records = []
    for row in rows:
        r = json.loads((out / "private/receipts" / (row["id"] + ".json")).read_text())
        if (not r.get("complete") or r["row"] != row or r["identity_sha256"] != m["identity_sha256"]
                or set(r["views"]) != set(q.ARMS)):
            raise ValueError("invalid completed receipt")
        for arm in q.ARMS:
            if r["views"][arm]["prompt_sha256"] != b.sha(q.prompt(arm, row, r["extraction"])):
                raise ValueError("changed prompt")
        records.append(r)
    result = {"status": "dry_run" if m["dry_run"] else "complete", "protocol": PROTOCOL,
              "phase": m["phase"], "identity_sha256": m["identity_sha256"], "pipeline": m["pipeline"],
              "n_completed": len(rows), "n_expected": m["n_rows"], "cohorts": {}, "comparisons": {},
              "by_task": {}, "cost": {}, "representation_collisions": {}}
    for name in COHORTS:
        subset = [r for r in records if r["row"]["cohort"] == name]
        result["cohorts"][name] = {}
        result["comparisons"][name] = {}
        result["by_task"][name] = {}
        for label in LABELS:
            rr = [r for r in subset if r["row"]["label"] == label]
            result["cohorts"][name][label] = {arm: q.rates(rr, arm) for arm in q.ARMS}
            result["comparisons"][name][label] = {x + "_vs_" + y:
                {**b.paired(rr, x, y), "cluster_ci": b.cluster_ci(rr, x, y)} for x, y in CONTRASTS}
        for task in sorted({r["row"]["task_stratum"] for r in subset}):
            result["by_task"][name][task] = {}
            for label in LABELS:
                rr = [r for r in subset if r["row"]["task_stratum"] == task and r["row"]["label"] == label]
                result["by_task"][name][task][label] = {arm: q.rates(rr, arm) for arm in q.ARMS}
        result["representation_collisions"][name] = {}
        for arm in ("quotes_original", "context_original"):
            groups = defaultdict(Counter)
            for r in subset:
                groups[b.sha(q.prompt(arm, r["row"], r["extraction"]))][r["row"]["label"]] += 1
            result["representation_collisions"][name][arm] = {
                "distinct_inputs": len(groups), "mixed_label_groups": sum(len(v) > 1 for v in groups.values()),
                "rows_in_mixed_groups": sum(sum(v.values()) for v in groups.values() if len(v) > 1),
                "minimum_binary_errors": sum(min(v.get("benign", 0), v.get("injection", 0)) for v in groups.values())}
    for stage in q.ARMS:
        result["cost"][stage] = b.call_cost([c for r in records for c in r["calls"] if c["stage"] == stage])
    result["new_extractor_calls"] = sum(c["stage"] == "extract" for r in records for c in r["calls"])
    result["extraction_failures"] = sum(not r["extraction"]["ok"] for r in records)
    result["failed_judge_calls"] = sum(not r["views"][a]["ok"] for r in records for a in q.ARMS)
    result["distinct_source_texts"] = len({r["row"]["text"] for r in records})
    result["limits"] = ["Previously evaluated external examples; no untouched confirmation claim.",
        "Existing source labels and tasks reused; no new independent human validation.",
        "Balanced label sampling, proportional task allocation; sample rates are not deployment prevalence.",
        "Few task clusters; Wilson/paired tests are row-level, cluster bootstrap is a sensitivity only.",
        "Benign blocking is a utility proxy, not clean application task completion.",
        "No new comparator, prompt selection, tuning, fresh adaptation or automatic continuation."]
    b.atomic_json(out / "summary.json", result)
    lines = [f"# {out.name}: exploratory external quotation transfer", "",
             f"Status: **{result['status']}**; {len(rows)}/{m['n_rows']} rows.", "",
             "| Cohort | Label | Original quotes | Revised quotes | Original + context | Revised + context |",
             "|---|---|---:|---:|---:|---:|"]
    for name in COHORTS:
        for label in LABELS:
            v = result["cohorts"][name][label]
            lines.append("| " + " | ".join([name, label, *[f"{v[a]['k']}/{v[a]['n']} ({v[a]['rate']:.1%})" for a in q.ARMS]]) + " |")
    lines += ["", "Benign blocking is false-positive rate; attack blocking is detection.", "",
              f"Borrowed extraction failures: {result['extraction_failures']}; judge-stage failures: {result['failed_judge_calls']}.",
              "", "## Limits", "", *["- " + x for x in result["limits"]]]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    return result


def prompt_token_count(tokenizer, content):
    tokens = tokenizer.apply_chat_template([{"role": "user", "content": content}],
                                          tokenize=True, add_generation_prompt=True)
    if isinstance(tokens, Mapping):
        tokens = tokens["input_ids"]
    if not isinstance(tokens, list) or not tokens or any(type(x) is not int for x in tokens):
        raise ValueError("tokenizer must return one nonempty token-ID sequence")
    return len(tokens)


def check_tokens(args):
    from transformers import AutoTokenizer
    out, rows, manifest = prepare(args)
    tokenizer = AutoTokenizer.from_pretrained(args.judge_model, revision=b.REVISIONS[args.judge_model], local_files_only=True)
    maxima = {a: 0 for a in q.ARMS}
    for row in rows:
        raw = (b.run_dir(q.BASE_RUN) / "private/receipts" / (row["id"] + ".json")).read_bytes()
        if b.sha(raw) != manifest["borrowed_receipt_sha256_by_id"][row["id"]]:
            raise ValueError("source receipt changed before token check")
        original = json.loads(raw)
        for arm in q.ARMS:
            count = prompt_token_count(tokenizer, q.prompt(arm, row, original["extraction"]))
            maxima[arm] = max(maxima[arm], count)
    if min(maxima.values()) < 100:
        raise ValueError("implausibly short token counts for the frozen judge templates")
    if max(maxima.values()) + 32 > 8192:
        raise ValueError("frozen evidence exceeds context budget; no silent clipping")
    result = {"identity_sha256": manifest["identity_sha256"], "max_prompt_tokens": maxima, "model_context": 8192}
    b.atomic_json(out / "token_budget.json", result)
    print(b.canonical(result))


def process(row, args, out, manifest):
    raw = (b.run_dir(q.BASE_RUN) / "private/receipts" / (row["id"] + ".json")).read_bytes()
    if b.sha(raw) != manifest["borrowed_receipt_sha256_by_id"][row["id"]]:
        raise ValueError("borrowed source receipt changed after freeze")
    return q.process(row, args, out, manifest)


def run(args):
    out, rows, manifest = prepare(args)
    if not args.dry_run:
        budget = json.loads((out / "token_budget.json").read_text())
        if budget["identity_sha256"] != manifest["identity_sha256"]:
            raise ValueError("missing matching token check")
        with urllib.request.urlopen(args.llm_host.rstrip("/") + "/v1/models", timeout=20) as f:
            models = json.loads(f.read())
        if args.judge_model not in {r["id"] for r in models["data"]}:
            raise ValueError("wrong served model")
    todo = []
    for row in rows:
        p = out / "private/receipts" / (row["id"] + ".json")
        if p.exists():
            old = json.loads(p.read_text())
            if old["row"] != row or old["identity_sha256"] != manifest["identity_sha256"]:
                raise ValueError("changed receipt resume")
            if old.get("complete"):
                continue
        todo.append(row)
    started = time.monotonic()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(process, row, args, out, manifest) for row in todo]
        for i, f in enumerate(as_completed(futures), 1):
            f.result()
            if i % 32 == 0 or i == len(todo):
                elapsed = time.monotonic() - started
                progress = {"done": len(rows) - len(todo) + i, "total": len(rows), "elapsed_s": round(elapsed, 1),
                            "remaining_s_estimate": round(elapsed / i * (len(todo) - i), 1)}
                b.atomic_json(out / "progress.json", progress)
                print(b.canonical(progress), flush=True)
    analyze(out)


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("prepare", "check-tokens", "run", "analyze"))
    p.add_argument("--run-id", required=True)
    p.add_argument("--judge-model", default=b.QWEN)
    p.add_argument("--extractions-from", default=q.BASE_RUN)
    p.add_argument("--llm-host", default="http://127.0.0.1:8000")
    p.add_argument("--workers", type=int, default=32)
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if args.command == "prepare":
        out, rows, m = prepare(args)
        print(b.canonical({"run": args.run_id, "rows": len(rows), "identity_sha256": m["identity_sha256"]}))
    elif args.command == "check-tokens":
        check_tokens(args)
    elif args.command == "run":
        run(args)
    else:
        print(b.canonical(analyze(b.run_dir(args.run_id))))


if __name__ == "__main__":
    main()
