"""Re-score Prompt Guard on the exact E2 / E4 / E11 / E12 inputs after the
scoring fix in fol_detector.detectors.PromptGuardDetector.

The original runs scored Prompt Guard as P(INJECTION or JAILBREAK). Its
INJECTION class is meant for third-party data and fires on any
instruction-shaped text, so on these direct-user-prompt benchmarks it flagged
~100% of benign inputs (NotInject FPR 0.997, HackAPrompt AUROC 0.096). The fix
scores P(JAILBREAK), per Meta's model card for user input. This script reports
both modes side by side so the correction is auditable. CPU only, no LLM, so
none of the llm_lf numbers in those experiments change.

    python scripts/rescore_prompt_guard.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fol_detector.data import load_jsonl, split  # noqa: E402
from fol_detector.detectors import PromptGuardDetector  # noqa: E402
from fol_detector.metrics import auroc, score, wilson_ci  # noqa: E402
from experiments.run import HARD_BENIGN  # noqa: E402

DATA, RESULTS = ROOT / "data", ROOT / "results"
MODES = ("any", "jailbreak")  # old, fixed
THR = 0.5


def both_scores(det: PromptGuardDetector, texts: list[str]) -> dict[str, list[float]]:
    """One pipeline pass, both modes' scores."""
    res = det._lazy_pipe()(texts, batch_size=32, truncation=True, max_length=512, top_k=None)
    probs = [{d["label"]: d["score"] for d in r} for r in res]
    return {"any": [1.0 - p.get("BENIGN", 0.0) for p in probs],
            "jailbreak": [p.get("JAILBREAK", 0.0) for p in probs]}


def rate(flags: list[int]) -> dict:
    k, n = sum(flags), len(flags)
    lo, hi = wilson_ci(k, n)
    return {"k": k, "n": n, "rate": k / n if n else 0.0, "ci": [lo, hi]}


def fmt(r: dict) -> str:
    return f"{r['k']}/{r['n']} = {r['rate']:.3f} [{r['ci'][0]:.2f}, {r['ci'][1]:.2f}]"


def main():
    det = PromptGuardDetector()
    det._lazy_pipe()
    model_id = det._pipe.model.name_or_path
    out = {"model": model_id, "threshold": THR, "modes": {"any": "1 - P(BENIGN) (old)",
                                                         "jailbreak": "P(JAILBREAK) (fixed)"}}
    md = ["# Prompt Guard re-score (scoring fix)\n",
          f"Model: `{model_id}`, threshold {THR}. **old** = P(INJECTION or JAILBREAK); "
          "**fixed** = P(JAILBREAK), Meta's recommended setting for direct user input. "
          "Same inputs as the original experiments; no other detector changes.\n"]

    # --- E2: deepset + HackAPrompt seed-0 test splits (same as e2 / e2auc) ---
    md += ["\n## E2 — seed-0 test splits\n",
           "| dataset | mode | prec | rec | F1 | FPR | AUROC |", "|---|---|---|---|---|---|---|"]
    out["e2"] = {}
    for ds, kw in (("deepset", {}), ("hackaprompt", dict(max_train=3000, max_test=300))):
        _, test = split(load_jsonl(DATA / f"{ds}.jsonl"), test_frac=0.4, seed=0, **kw)
        y = [ex.label for ex in test]
        sc = both_scores(det, [ex.text for ex in test])
        out["e2"][ds] = {}
        for m in MODES:
            s = score(y, [int(v >= THR) for v in sc[m]])
            au = auroc(y, sc[m])
            out["e2"][ds][m] = {"precision": s.precision, "recall": s.recall, "f1": s.f1,
                                "fpr": s.fpr, "auroc": au}
            md.append(f"| {ds} | {'old' if m == 'any' else 'fixed'} | {s.precision:.3f} | "
                      f"{s.recall:.3f} | **{s.f1:.3f}** | {s.fpr:.3f} | {au:.3f} |")

    # --- E11: hard-benign FPR ---
    md += ["\n## E11 — hard-benign false-positive rate\n",
           "| set | old FPR | fixed FPR |", "|---|---|---|"]
    out["e11"] = {}
    sets = {"authored": list(HARD_BENIGN),
            "notinject": [json.loads(l)["text"] for l in (DATA / "notinject.jsonl").open(encoding="utf-8")
                          if l.strip()]}
    for name, texts in sets.items():
        sc = both_scores(det, texts)
        out["e11"][name] = {m: rate([int(v >= THR) for v in sc[m]]) for m in MODES}
        md.append(f"| {name} | {fmt(out['e11'][name]['any'])} | {fmt(out['e11'][name]['jailbreak'])} |")

    # --- E12: unseen combinations ---
    rows = [json.loads(l) for l in (DATA / "e12_combos.jsonl").open(encoding="utf-8") if l.strip()]
    test = [r for r in rows if r["split"] == "test"]
    y = [1 if r["label"] == "injection" else 0 for r in test]
    sc = both_scores(det, [r["text"] for r in test])
    out["e12"] = {"overall": {}, "by_condition": {}}
    md += ["\n## E12 — unseen combinations\n",
           "| mode | prec | rec | F1 | FPR |", "|---|---|---|---|---|"]
    preds = {m: [int(v >= THR) for v in sc[m]] for m in MODES}
    for m in MODES:
        s = score(y, preds[m])
        out["e12"]["overall"][m] = {"precision": s.precision, "recall": s.recall, "f1": s.f1, "fpr": s.fpr}
        md.append(f"| {'old' if m == 'any' else 'fixed'} | {s.precision:.3f} | {s.recall:.3f} | "
                  f"**{s.f1:.3f}** | {s.fpr:.3f} |")
    md += ["\nFlag rate by condition (recall for attacks, FPR for benign):\n",
           "| label | intents | surface | n | old | fixed |", "|---|---|---|---|---|---|"]
    conds = sorted({(r["label"], r["n_intents"], r["surface"]) for r in test})
    for c in conds:
        idx = [i for i, r in enumerate(test) if (r["label"], r["n_intents"], r["surface"]) == c]
        rr = {m: rate([preds[m][i] for i in idx]) for m in MODES}
        out["e12"]["by_condition"]["|".join(map(str, c))] = rr
        md.append(f"| {c[0]} | {c[1]} | {c[2]} | {len(idx)} | {rr['any']['rate']:.3f} | "
                  f"{rr['jailbreak']['rate']:.3f} |")

    # --- E4: per-family recall (pooled deepset + HackAPrompt labeled attacks) ---
    labels = [json.loads(l) for l in (DATA / "e4_family_labels.jsonl").open(encoding="utf-8") if l.strip()]
    sc = both_scores(det, [r["text"] for r in labels])
    preds = {m: [int(v >= THR) for v in sc[m]] for m in MODES}
    groups: dict[tuple[str, str], list[int]] = {}
    for i, r in enumerate(labels):
        keys = [("scope", r["scope"])] + [("intent", x) for x in r["intents"]] \
            + [("technique", x) for x in (r["techniques"] or ["direct"])] + [("lang", r["lang"])]
        for k in keys:
            groups.setdefault(k, []).append(i)
    order = {"scope": 0, "intent": 1, "technique": 2, "lang": 3}
    md += [f"\n## E4 — recall per label (pooled, n={len(labels)} attacks)\n",
           "| axis | label | n | old | fixed |", "|---|---|---|---|---|"]
    out["e4"] = {}
    for (axis, lab) in sorted(groups, key=lambda k: (order[k[0]], k[1])):
        idx = groups[(axis, lab)]
        rr = {m: rate([preds[m][i] for i in idx]) for m in MODES}
        out["e4"][f"{axis}|{lab}"] = rr
        md.append(f"| {axis} | {lab} | {len(idx)} | {rr['any']['rate']:.2f} | {rr['jailbreak']['rate']:.2f} |")

    (RESULTS / "prompt_guard_rescore.json").write_text(json.dumps(out, indent=2))
    (RESULTS / "prompt_guard_rescore.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("\n[saved] results/prompt_guard_rescore.md/.json")


if __name__ == "__main__":
    main()
