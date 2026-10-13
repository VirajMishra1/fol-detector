"""NotInject FPR of llm_lf OR / AND each classifier, under each deepset seed's
tuned thresholds (second thesis review, item 18; complements
scripts/thesis_review_cpu.py). -> results/thesis_review_oct12/notinject_combos.json"""
import json
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from experiments.harness import build_detector  # noqa: E402

tuned = json.loads((ROOT / "results/thresholds_tuned.json").read_text())
ni = [json.loads(l) for l in open(ROOT / "results/e11_hard_benign_examples_Qwen2.5-14B-Instruct.jsonl", encoding="utf-8")]
ni = [r for r in ni if r["set"] == "notinject"]
texts, llm = [r["text"] for r in ni], [r["preds"]["llm_lf"] for r in ni]
sc = {n: build_detector(n).predict_scores(texts) for n in ("protectai", "prompt_guard")}
out = {}
for n in sc:
    for mode in ("default", "f1", "fpr0"):
        for op in ("OR", "AND"):
            vals = []
            for seed in tuned["datasets"]["deepset"]:
                t = seed["thresholds"][n][mode]
                p = [int(v >= t) for v in sc[n]]
                c = [a | b for a, b in zip(llm, p)] if op == "OR" else [a & b for a, b in zip(llm, p)]
                vals.append(sum(c) / len(c))
            out[f"llm_lf {op} {n}@{mode}"] = {"mean": st.mean(vals), "min": min(vals), "max": max(vals), "per_seed": vals}
(ROOT / "results/thesis_review_oct12/notinject_combos.json").write_text(json.dumps(out, indent=2))
for k, v in out.items():
    print(f"{k}: {v['mean']:.3f} ({v['min']:.3f}-{v['max']:.3f})")
