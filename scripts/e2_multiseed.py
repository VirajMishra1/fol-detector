"""Summarize E2 over seeds 0-4 (seed 0 = results/e2_comparison_<ds>.json,
seeds 1-4 = *_seed<N>.json from scripts/icds_round3.slurm) as mean, sd and
range per detector -> results/e2_multiseed.md."""
import json
import statistics as st
from pathlib import Path

R = Path(__file__).resolve().parent.parent / "results"
out = ["# E2 over seeds 0-4 (Qwen2.5-14B normalizer)", ""]
for ds in ("deepset", "hackaprompt"):
    files = [R / f"e2_comparison_{ds}.json"] + [R / f"e2_comparison_{ds}_seed{s}.json" for s in (1, 2, 3, 4)]
    per = {}
    for f in files:
        for r in json.loads(f.read_text())["results"]:
            per.setdefault(r["name"], []).append(r)
    out += [f"## {ds}", "", "| detector | F1 mean ± sd | F1 range | recall mean | FPR mean |", "|---|---|---|---|---|"]
    for n, rs in per.items():
        f1 = [r["f1"] for r in rs]
        out.append(f"| {n} | {st.mean(f1):.3f} ± {st.stdev(f1):.3f} | [{min(f1):.3f}, {max(f1):.3f}] "
                   f"| {st.mean(r['recall'] for r in rs):.3f} | {st.mean(r['fpr'] for r in rs):.3f} |")
    out.append("")
(R / "e2_multiseed.md").write_text("\n".join(out))
print("\n".join(out))
