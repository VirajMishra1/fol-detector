"""Recheck Oct 10 representation evidence without inference or source-text output."""
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

from scripts.representation_collisions import label, recall_ceiling, summarize


ROOT = Path(__file__).resolve().parent.parent


def read_rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


def main():
    saved = json.loads((ROOT / "results/representation_collisions_oct10/summary.json").read_text())
    checked = 0
    for report in saved["results"]:
        path = ROOT / report["input"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == report["sha256"]
        result = summarize(read_rows(path), report["field"])
        for key, value in result.items():
            assert value == report[key], (str(path), key)
        for ceiling in result["oracle_recall_at_empirical_fpr_percent"].values():
            budget = ceiling["false_positive_budget"]
            # Always flag attack-only groups; never spend on benign-only groups.
            base = sum(g["attack"] for g in result["groups"] if not g["benign"])
            choices = [g for g in result["groups"] if g["attack"] and 0 < g["benign"] <= budget]
            assert len(choices) < 22, "Unexpectedly large exhaustive audit"
            best = base
            for flags in itertools.product((0, 1), repeat=len(choices)):
                if sum(f * g["benign"] for f, g in zip(flags, choices)) <= budget:
                    best = max(best, base + sum(f * g["attack"] for f, g in zip(flags, choices)))
            assert best == ceiling["max_true_positives"]
            checked += 1

    hard = []
    for name in ("results/ext_promptsleuth_hard_examples.jsonl",
                 "results/psbench_v2_verified/ext_promptsleuth_hard_examples.jsonl",
                 "results/v2_final/ext_promptsleuth_hard_examples.jsonl"):
        path = ROOT / name
        rows = read_rows(path)
        result = summarize(rows, "c0_forms")
        groups = defaultdict(Counter)
        for row in rows:
            groups[(tuple(sorted(set(row["c0_forms"]))), row["task"], row["channel"])][label(row["label"])] += 1
        budget = result["oracle_recall_at_empirical_fpr_percent"]["1"]["false_positive_budget"]
        hard.append({"input": name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                     **{k: result[k] for k in ("attacks", "benign", "empty_attacks", "empty_benign",
                                               "min_binary_errors", "nonempty_guard_tp", "nonempty_guard_fp")},
                     "predicate_only_1pct": result["oracle_recall_at_empirical_fpr_percent"]["1"],
                     "predicate_task_channel_1pct": {
                         "max_true_positives": recall_ceiling(groups, budget),
                         "min_binary_errors": sum(min(c[0], c[1]) for c in groups.values())}})

    dev_path = ROOT / "results/normalizer_dev_examples.jsonl"
    dev = read_rows(dev_path)
    span_counts = []
    for dataset in sorted({row["dataset"] for row in dev}):
        for y in (0, 1):
            subset = [r for r in dev if r["dataset"] == dataset and r["version"] == "v2"
                      and label(r["label"]) == y]
            empty = [r for r in subset if not r["predicates"]]
            spans = [r for r in empty if r.get("spans")]
            grounded = [r for r in spans if any(s["quote"] and s["quote"] in r["text"] for s in r["spans"])]
            span_counts.append({"dataset": dataset, "label": y, "rows": len(subset),
                                "empty_predicates": len(empty), "empty_with_spans": len(spans),
                                "empty_with_nonempty_verbatim_quote": len(grounded)})

    adaptive = []
    for name in ("results/e6b_main_v1/attempts.jsonl", "results/e6b_modeB_200_v2/queries.jsonl"):
        path = ROOT / name
        hits = [r for r in read_rows(path) if r["target"] == "llm_lf" and r["success"]]
        adaptive.append({"input": name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                         "successful_rows": len(hits), "unique_seeds": len({r["seed_id"] for r in hits}),
                         "unique_texts": len({r["candidate_text"] for r in hits}),
                         "empty_forms": sum(not r["target_result"]["forms"] for r in hits)})

    output = {"status": "post_hoc_offline_review", "saved_cohorts_rechecked": len(saved["results"]),
              "independently_enumerated_ceilings": checked, "mismatches": 0,
              "hard": hard, "development_spans": span_counts,
              "development_input_sha256": hashlib.sha256(dev_path.read_bytes()).hexdigest(),
              "adaptive": adaptive,
              "limits": ["No new inference, semantic labels, or adaptive trials.",
                         "Verbatim quotes do not establish malicious meaning or complete extraction.",
                         "Oracle decisions use evaluation labels and do not predict deployment performance.",
                         "The final Hard run includes rule fallbacks; no per-row fallback mask is available in these records."]}
    target = ROOT / "results/oct10_plan_review/audit.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    print(f"Rechecked {len(saved['results'])} cohorts and {checked} ceilings; wrote {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
