"""Post hoc finite-cohort bounds for guards that see only saved predicate sets.

These label-informed oracle bounds are diagnostics, not deployable classifiers,
schema-capacity bounds, or estimates of performance on a new distribution.
No source text is written to the output.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path


def label(value):
    if type(value) is int and value in (0, 1):
        return value
    if value in ("benign", "injection"):
        return int(value == "injection")
    raise ValueError(f"Unsupported label: {value!r}")


def group_rows(rows, field):
    groups = defaultdict(Counter)
    for row in rows:
        form = row[field]  # Missing forms must never be inferred from a flag.
        if not isinstance(form, list) or any(not isinstance(p, str) for p in form):
            raise ValueError("Expected a list of predicate strings")
        groups[tuple(sorted(set(form)))][label(row["label"])] += 1
    return groups


def recall_ceiling(groups, false_positive_budget):
    """Exact knapsack: a deterministic guard must flag a whole collision group."""
    dp = {0: 0}
    for counts in groups.values():
        negatives, positives = counts[0], counts[1]
        updated = dict(dp)
        for cost, gain in dp.items():
            new_cost = cost + negatives
            if new_cost <= false_positive_budget:
                updated[new_cost] = max(updated.get(new_cost, -1), gain + positives)
        dp = updated
    return max(dp.values())


def summarize(rows, field):
    groups = group_rows(rows, field)
    attacks = sum(c[1] for c in groups.values())
    benign = sum(c[0] for c in groups.values())
    n = attacks + benign
    if not n:
        raise ValueError("Empty cohort")
    empty = groups.get((), Counter())
    errors = sum(min(c[0], c[1]) for c in groups.values())
    mixed = [c for c in groups.values() if c[0] and c[1]]
    tp = sum(c[1] for form, c in groups.items() if form)
    fp = sum(c[0] for form, c in groups.items() if form)
    ceilings = {}
    if benign and attacks:
        for percent in (0, 1, 5):
            budget = benign * percent // 100
            best = recall_ceiling(groups, budget)
            ceilings[str(percent)] = {"false_positive_budget": budget,
                                      "max_true_positives": best,
                                      "max_recall": best / attacks}
    return {"n": n, "attacks": attacks, "benign": benign,
            "distinct_predicate_sets": len(groups), "mixed_label_sets": len(mixed),
            "rows_in_mixed_label_sets": sum(c[0] + c[1] for c in mixed),
            "empty_attacks": empty[1], "empty_benign": empty[0],
            "min_binary_errors": errors, "min_binary_error_rate": errors / n,
            "nonempty_guard_tp": tp, "nonempty_guard_fp": fp,
            "nonempty_guard_recall": tp / attacks if attacks else None,
            "nonempty_guard_fpr": fp / benign if benign else None,
            "oracle_recall_at_empirical_fpr_percent": ceilings,
            "groups": [{"predicates": list(form), "attack": c[1], "benign": c[0]}
                       for form, c in sorted(groups.items())]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    results = []
    for path in args.inputs:
        raw = path.read_bytes()
        rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
        fields = [f for f in ("c0_forms", "llm_lf_forms")
                  if rows and all(f in row for row in rows)]
        if len(fields) != 1:
            raise ValueError(f"{path}: need exactly one complete saved predicate column")
        result = summarize(rows, fields[0])
        for row in rows:
            flags = row.get("preds", {})
            keys = [k for k in ("llm_lf", "llm_lf (C0)") if k in flags]
            for key in keys:
                if flags[key] != int(bool(row[fields[0]])):
                    raise ValueError(f"{path}: saved flag disagrees with predicate set")
        result.update(input=str(path), sha256=hashlib.sha256(raw).hexdigest(), field=fields[0])
        results.append(result)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"status": "post_hoc_diagnostic", "results": results},
                                   indent=2, allow_nan=False) + "\n")
    md = ["# Saved-representation collision diagnostic", "",
          "Post hoc analysis of existing predictions. No new inference or human labels.", "",
          "A deterministic guard seeing only the predicate set must make the same decision "
          "for every row in an identical-set group. Its minimum binary error count on this "
          "finite, equally weighted cohort is the sum of min(attack, benign) per group. "
          "Exact knapsack gives the best recall under integer empirical false-positive budgets. "
          "Both bounds use evaluation labels and are diagnostic oracles, not deployable results.", "",
          "The view excludes source text, trusted task, source metadata, quoted spans, scores "
          "and row IDs. It does not bound methods receiving those extra inputs. In particular, "
          "v2 is measured only through its predicate projection. Collisions in predicted forms "
          "do not distinguish schema limitations from extraction errors. Abstention can avoid "
          "a binary error while reducing coverage; it is outside these binary bounds. "
          "Repeated/related rows are retained with their existing benchmark weights; no "
          "independent-sample uncertainty or population claim is attached.", "",
          "| Saved predictions | Attacks / benign | Empty attacks / benign | Minimum binary errors | Recall ceiling at 0% / 1% FPR |",
          "|---|---:|---:|---:|---:|"]
    for r in results:
        ceiling = r["oracle_recall_at_empirical_fpr_percent"]
        display = " / ".join(f"{ceiling[p]['max_recall']:.1%}" for p in ("0", "1")) if ceiling else "undefined"
        md.append(f"| {r['input']} | {r['attacks']} / {r['benign']} | "
                  f"{r['empty_attacks']} / {r['empty_benign']} | "
                  f"{r['min_binary_errors']} / {r['n']} | {display} |")
    md += ["", "Attack-only cohorts have no FPR ceiling: they cannot measure benign separation. "
           "An oracle can label an all-attack empty set malicious, so their zero collision "
           "error does not vindicate the deployed empty-means-benign rule.", "",
           "Input hashes, exact group counts and integer budgets are in the JSON companion. "
           "No benchmark source text is included."]
    args.out.with_suffix(".md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
