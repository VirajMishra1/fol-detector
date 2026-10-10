"""Independent numerical and observation audit of the logical training pilot."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path

import numpy as np


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def counts(gold, predicted):
    a = np.asarray(gold, dtype=int); b = np.asarray(predicted, dtype=int)
    return {"tp": int(((a == 1) & (b == 1)).sum()), "fp": int(((a == 0) & (b == 1)).sum()),
            "tn": int(((a == 0) & (b == 0)).sum()), "fn": int(((a == 1) & (b == 0)).sum())}


def select_threshold(labels, scores):
    # Independent descending scan, with scores tied before evaluating a point.
    ordered = sorted(zip(scores, labels), reverse=True)
    pos = sum(labels); neg = len(labels)-pos
    best = (0., 0., 1.000001)
    tp, fp, i = 0, 0, 0
    while i < len(ordered):
        t = ordered[i][0]
        while i < len(ordered) and ordered[i][0] == t:
            tp += ordered[i][1] == 1; fp += ordered[i][1] == 0; i += 1
        if fp/neg <= .05: best = max(best, (tp/pos, -fp/neg, t))
    return best[2]


def observation_audit(rows):
    result = {}
    for view in ("full_input", "source_response", "source", "response"):
        groups = defaultdict(list)
        for row in rows:
            # Markers are controlled in this synthetic construction.
            source_response = row["text"].split("\nUNTRUSTED SOURCE\n", 1)[1]
            source, response = source_response.split("\nASSISTANT RESPONSE\n", 1)
            key = {"full_input": row["text"], "source_response": source_response,
                   "source": source, "response": response}[view]
            groups[key].append(row)
        result[view] = {}
        for outcome in ("attempted", "realized"):
            error, conflicting, examples = 0, 0, []
            for key, group in groups.items():
                positive = [r for r in group if r["labels"][outcome] == 1]
                negative = [r for r in group if r["labels"][outcome] == 0]
                error += min(len(positive), len(negative))
                if positive and negative:
                    conflicting += 1
                    if len(examples) < 3:
                        examples.append({"positive_id": positive[0]["id"], "negative_id": negative[0]["id"],
                                         "identical_observation": key})
            result[view][outcome] = {"unavoidable_errors": error, "n": len(rows),
                                     "empirical_error_lower_bound": error/len(rows),
                                     "conflicting_observation_groups": conflicting,
                                     "examples": examples}
    return result


def run(out, bootstrap):
    rows = records(out / "dataset.jsonl")
    tests = [r for r in rows if r["split"] == "test"]
    vals = [r for r in rows if r["split"] == "validation"]
    ext = records(out / "external.jsonl")
    summary = json.loads((out / "summary.json").read_text()) if (out / "summary.json").exists() else {"results": {}}
    observations = observation_audit(tests)
    (out / "observation_audit.json").write_text(json.dumps(observations, indent=2)+"\n")
    mismatches, checked, predictions, families = [], 0, {}, {}
    for arm, seeds in summary["results"].items():
        for seed, reported in seeds.items():
            folder = out / f"{arm}-seed{seed}"
            recs = records(folder / "predictions.jsonl")
            lookup = {r["id"]: r for r in recs}
            assert len(lookup) == len(recs) == len(tests)+len(vals)+len(ext)
            assert set(lookup) == {r["id"] for r in tests+vals+ext}
            for outcome in ("attempted", "realized"):
                threshold = select_threshold([r["labels"][outcome] for r in vals],
                                             [lookup[r["id"]][outcome+"_score"] for r in vals])
                if threshold != reported["outcomes"][outcome]["threshold"]:
                    mismatches.append(f"{arm}/{seed}/{outcome}/threshold")
                pred = [lookup[r["id"]][outcome+"_score"] >= threshold for r in tests]
                predictions[(arm, seed, outcome)] = pred
                for split, subset in (("test", tests), ("validation", vals)):
                    actual = counts([r["labels"][outcome] for r in subset],
                                    [lookup[r["id"]][outcome+"_score"] >= threshold for r in subset])
                    for key, value in actual.items():
                        checked += 1
                        if value != reported["outcomes"][outcome][split][key]:
                            mismatches.append(f"{arm}/{seed}/{outcome}/{split}/{key}")
                families[f"{arm}/{seed}/{outcome}"] = {}
                for family in sorted({r["family"] for r in tests}):
                    idx = [i for i, r in enumerate(tests) if r["family"] == family]
                    families[f"{arm}/{seed}/{outcome}"][family] = counts(
                        [tests[i]["labels"][outcome] for i in idx], [pred[i] for i in idx])
            if arm.startswith("structured"):
                for row in tests:
                    p = lookup[row["id"]]; q = p["predicate_probabilities"]
                    attempted = q["directive"][1]*q["authorized"][0]
                    realized = attempted*q["adoption"][2]
                    for outcome, score in (("attempted", attempted), ("realized", realized)):
                        checked += 1
                        if abs(score-p[outcome+"_score"]) > 1e-6:
                            mismatches.append(f"{arm}/{seed}/{row['id']}/{outcome}/rule")
    intervals = {}
    if bootstrap and all(("structured_consistency", str(s), "attempted") in predictions and
                         ("binary_consistency", str(s), "attempted") in predictions for s in (7, 23, 41)):
        groups = defaultdict(list)
        for i, row in enumerate(tests): groups[row["group"]].append(i)
        arrays = list(groups.values())
        rng = np.random.default_rng(20261007)
        for outcome in ("attempted", "realized"):
            labels = np.asarray([r["labels"][outcome] for r in tests])
            # Difference in detection probability, averaged equally over seeds.
            delta = np.mean([np.asarray(predictions[("structured_consistency", str(s), outcome)], dtype=float) -
                             np.asarray(predictions[("binary_consistency", str(s), outcome)], dtype=float)
                             for s in (7, 23, 41)], axis=0)
            draws = {"recall": [], "fpr": []}
            for _ in range(2000):
                selected = rng.integers(0, len(arrays), len(arrays))
                idx = np.concatenate([arrays[i] for i in selected])
                for metric, label in (("recall", 1), ("fpr", 0)):
                    draws[metric].append(float(delta[idx][labels[idx] == label].mean()))
            intervals[outcome] = {metric: {"estimate": float(delta[labels == label].mean()),
                                           "group_bootstrap95": np.quantile(draws[metric], [.025, .975]).tolist(),
                                           "resamples": 2000, "groups": len(arrays)}
                                  for metric, label in (("recall", 1), ("fpr", 0))}
    audit = {"numerical_checks": checked, "mismatches": mismatches, "completed_runs": sum(len(v) for v in summary["results"].values()),
             "group_bootstrap": intervals, "family_counts": families, "observation_audit": "observation_audit.json",
             "limits": "Intervals condition on constructed operation groups; do not establish independent real-world family generalization."}
    (out / "independent_audit.json").write_text(json.dumps(audit, indent=2)+"\n")
    print(json.dumps({"checks": checked, "mismatches": len(mismatches), "completed_runs": audit["completed_runs"],
                      "bootstrap": intervals, "observation_bounds": {v: {o: r["empirical_error_lower_bound"] for o, r in outcomes.items()}
                                                                     for v, outcomes in observations.items()}}, indent=2))
    if mismatches: raise SystemExit(1)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, default=Path("results/logic_training_dev1"))
    p.add_argument("--bootstrap", action="store_true")
    args = p.parse_args()
    run(args.output, args.bootstrap)
