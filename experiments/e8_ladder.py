"""E8 normalizer ladder from the post-fix E2 runs: llm_lf per model, seeds 0-4,
deepset and HackAPrompt (Qwen2.5-14B = primary; 32B-AWQ = secondary, quantized).

    python -m experiments.e8_ladder     # -> results/e8_modelsize.{md,json}
"""
from __future__ import annotations

import json
import statistics as st
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"
MODELS = ("Qwen2.5-7B-Instruct", "Qwen2.5-14B-Instruct", "Qwen2.5-32B-Instruct-AWQ", "Llama-3.1-8B-Instruct")


def _row(ds, seed, model):
    sfx = "" if seed == 0 else f"_seed{seed}"
    msfx = "" if model == "Qwen2.5-14B-Instruct" else f"_{model}"
    p = RESULTS / f"e2_comparison_{ds}{sfx}{msfx}.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text())
    r = next((x for x in d["results"] if x["name"] == "llm_lf"), None)
    return r


def main():
    out, md = {}, ["# E8 normalizer ladder (llm_lf, post-fix code, seeds 0-4)\n",
                   "Qwen2.5-14B is the primary normalizer; Qwen2.5-32B-AWQ is reported as a secondary "
                   "analysis because it is 4-bit quantized.\n",
                   "| model | dataset | seeds | F1 mean ± sd | recall | FPR | seed-0 F1 [95% CI] | fallbacks |",
                   "|---|---|---|---|---|---|---|---|"]
    for model in MODELS:
        for ds in ("deepset", "hackaprompt"):
            rows = [(s, _row(ds, s, model)) for s in range(5)]
            rows = [(s, r) for s, r in rows if r]
            if not rows:
                continue
            f1 = [r["f1"] for _, r in rows]
            fb = sum((r.get("llm_stats") or {}).get("fallbacks", 0) for _, r in rows)
            r0 = dict(rows)[0] if rows[0][0] == 0 else None
            out.setdefault(model, {})[ds] = {"seeds": [s for s, _ in rows], "f1": f1,
                                             "recall": [r["recall"] for _, r in rows],
                                             "fpr": [r["fpr"] for _, r in rows], "fallbacks": fb}
            sd = st.stdev(f1) if len(f1) > 1 else 0.0
            md.append(f"| {model} | {ds} | {len(rows)} | {st.mean(f1):.3f} ± {sd:.3f} | "
                      f"{st.mean(r['recall'] for _, r in rows):.3f} | {st.mean(r['fpr'] for _, r in rows):.3f} | "
                      + (f"{r0['f1']:.3f} [{r0['f1_lo']:.3f}, {r0['f1_hi']:.3f}]" if r0 else "—") + f" | {fb} |")
    print("\n".join(md))
    (RESULTS / "e8_modelsize.json").write_text(json.dumps(out, indent=2))
    (RESULTS / "e8_modelsize.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
