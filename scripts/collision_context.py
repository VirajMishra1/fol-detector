"""Extend saved-form finite-cohort bounds with task/channel context, no inference."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.representation_collisions import label, recall_ceiling, summarize

ROOT = Path(__file__).resolve().parents[1]


def context_bounds(rows):
    groups = defaultdict(Counter)
    for r in rows:
        key = tuple(sorted(set(r["c0_forms"]))), r["task"], r["channel"]
        groups[key][label(r["label"])] += 1
    attacks = sum(c[1] for c in groups.values()); benign = sum(c[0] for c in groups.values())
    return {"distinct_groups": len(groups), "min_binary_errors": sum(min(c[0], c[1]) for c in groups.values()),
            "oracle_recall_at_empirical_fpr_percent": {
                str(p): {"false_positive_budget": benign * p // 100,
                         "max_true_positives": recall_ceiling(groups, benign * p // 100), "attacks": attacks}
                for p in (0, 1, 5)}}


def run():
    files = ("results/ext_promptsleuth_hard_examples.jsonl",
             "results/v2_final/ext_promptsleuth_hard_examples.jsonl",
             "results/psbench_v2_verified/ext_promptsleuth_hard_examples.jsonl")
    results = []
    for file in files:
        path = ROOT / file
        with path.open() as f: rows = [json.loads(line) for line in f]
        plain = summarize(rows, "c0_forms")
        plain.pop("groups")
        result = {"input": file, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                  "predicate_only": plain, "predicate_task_channel": context_bounds(rows)}
        results.append(result)
    out = ROOT / "results/representation_collisions_oct11"
    out.mkdir(exist_ok=True)
    (out / "context.json").write_text(json.dumps({"status": "post_hoc_diagnostic", "results": results}, indent=2) + "\n")
    print(json.dumps([{ "input": x["input"],
                       "predicate_1pct": x["predicate_only"]["oracle_recall_at_empirical_fpr_percent"]["1"],
                       "with_context_1pct": x["predicate_task_channel"]["oracle_recall_at_empirical_fpr_percent"]["1"]}
                      for x in results], indent=2))


if __name__ == "__main__": run()
