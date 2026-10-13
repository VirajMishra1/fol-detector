"""Input-level re-analysis of the span-deletion faithfulness test (second thesis
review, item 15): predicate instances from one input are not independent, so
compare evidence vs random deletion per input (sign test) and with a bootstrap
over inputs. Reads results/explain_faithfulness_examples.jsonl.

    python scripts/faithfulness_by_input.py  # -> results/thesis_review_oct12/faithfulness_by_input.json
"""
import json
import random
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rows = [json.loads(l) for l in open(ROOT / "results/explain_faithfulness_examples.jsonl", encoding="utf-8")]
el = [r for r in rows if r.get("located") and not r.get("whole_text") and not r["set"].startswith("NotInject")]
pr = [r for r in el if r.get("random_deleted") is not None]


def drop(r, key):
    return r["pred"] not in r[key]


by: dict = {}
for r in pr:
    by.setdefault(r["text"], []).append(r)
diff = [sum(drop(r, "deleted") for r in v) / len(v) - sum(drop(r, "random_deleted") for r in v) / len(v)
        for v in by.values()]
pos, neg = sum(x > 0 for x in diff), sum(x < 0 for x in diff)
n = pos + neg
p = min(1.0, 2 * sum(comb(n, i) for i in range(min(pos, neg) + 1)) / 2 ** n)
keys = list(by)
random.seed(0)
boot = []
for _ in range(5000):
    smp = [by[random.choice(keys)] for _ in keys]
    m = sum(len(v) for v in smp)
    boot.append((sum(drop(r, "deleted") for v in smp for r in v) - sum(drop(r, "random_deleted") for v in smp for r in v)) / m)
boot.sort()
out = {"eligible_instances": len(el), "paired_instances": len(pr), "inputs": len(by),
       "inputs_from_E12": sum(v[0]["set"] == "E12" for v in by.values()),
       "inputs_evidence_gt_random": pos, "inputs_evidence_lt_random": neg, "ties": len(diff) - n,
       "sign_test_p": p, "instance_diff": (sum(drop(r, "deleted") for r in pr) - sum(drop(r, "random_deleted") for r in pr)) / len(pr),
       "input_bootstrap_95": [boot[124], boot[4874]]}
(ROOT / "results/thesis_review_oct12").mkdir(parents=True, exist_ok=True)
(ROOT / "results/thesis_review_oct12/faithfulness_by_input.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
