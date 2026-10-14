"""Flag removal under evidence vs random deletion on the paired cohort (thesis review, Oct 14).

Reads results/explain_faithfulness_examples.jsonl (same attack selection as
experiments/explain.py "all attacks") and writes
results/thesis_review_oct14/flag_removal_paired.json.
"""
import json
from pathlib import Path

from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
xs = [json.loads(l) for l in open(ROOT / "results/explain_faithfulness_examples.jsonl")]
xs = [x for x in xs if x["located"] and not x["whole_text"] and not x["set"].startswith("NotInject")]
paired = [x for x in xs if "random_deleted" in x]
b = sum(1 for x in paired if not x["deleted"] and x["random_deleted"])
c = sum(1 for x in paired if x["deleted"] and not x["random_deleted"])
out = {
    "n_all": len(xs), "flag_removed_evidence_all": sum(not x["deleted"] for x in xs),
    "n_paired": len(paired),
    "flag_removed_evidence_paired": sum(not x["deleted"] for x in paired),
    "flag_removed_random_paired": sum(not x["random_deleted"] for x in paired),
    "mcnemar_b_only_evidence": b, "mcnemar_c_only_random": c,
    "mcnemar_exact_p": binomtest(b, b + c).pvalue,
}
dst = ROOT / "results/thesis_review_oct14/flag_removal_paired.json"
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=2))
