"""Detector combinations: do llm_lf's low false-positive rate and the
learned classifiers' higher recall compose into a better operating point
than any single detector?

Offline — reads the per-example predictions the experiments already saved,
no LLM or model calls:
    results/e2_examples_{deepset,hackaprompt}.jsonl   (E2 seed-0 test splits)
    results/e11_hard_benign_examples.jsonl            (NotInject + authored; FPR only)
    results/e12_examples.jsonl                        (unseen intent combinations)

The rules are fixed here, before looking at results, and every rule is
reported on every set — nothing is selected on test data. Combining
detectors is not new in itself (e.g. Palisade, arXiv 2410.21146); the
question is which combination of *these* detectors, if any, dominates the
singles on (recall, FPR) across sets.

    python -m experiments.combine
    python -m experiments.combine --in-dir DIR --out-dir DIR   # e.g. a preview
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from fol_detector.metrics import bootstrap_f1_ci, score, wilson_ci

RESULTS = Path(__file__).resolve().parent.parent / "results"

# name -> (description, rule over one example's {detector: 0/1} predictions)
RULES = {
    "llm_lf": ("typed intent alone", lambda p: p["llm_lf"]),
    "protectai": ("ProtectAI alone", lambda p: p["protectai"]),
    "prompt_guard": ("Prompt Guard alone", lambda p: p["prompt_guard"]),
    "embedding": ("embedding alone", lambda p: p["embedding"]),
    "llm_lf OR embedding": ("the proposal's hybrid", lambda p: p["llm_lf"] | p["embedding"]),
    "llm_lf OR protectai": ("either flags", lambda p: p["llm_lf"] | p["protectai"]),
    "llm_lf OR prompt_guard": ("either flags", lambda p: p["llm_lf"] | p["prompt_guard"]),
    "llm_lf AND protectai": ("ProtectAI flags, llm_lf confirms", lambda p: p["llm_lf"] & p["protectai"]),
    "2-of-3 vote": ("llm_lf, protectai, prompt_guard majority",
                    lambda p: int(p["llm_lf"] + p["protectai"] + p["prompt_guard"] >= 2)),
    "llm_lf OR (protectai AND prompt_guard)": ("llm_lf, or both classifiers agree",
                                               lambda p: p["llm_lf"] | (p["protectai"] & p["prompt_guard"])),
}
NEEDED = {"llm_lf", "protectai", "prompt_guard", "embedding"}


def _load(path: Path, label_fn) -> list[tuple[int, dict]] | None:
    if not path.exists():
        return None
    rows = [json.loads(l) for l in path.open(encoding="utf-8") if l.strip()]
    return [(label_fn(r), r["preds"]) for r in rows]


def load_sets(base: Path = RESULTS) -> dict[str, list[tuple[int, dict]]]:
    sets = {}
    for ds in ("deepset", "hackaprompt"):
        s = _load(base / f"e2_examples_{ds}.jsonl", lambda r: int(r["label"]))
        if s:
            sets[ds] = s
    e11 = _load(base / "e11_hard_benign_examples.jsonl", lambda r: 0)
    if e11:
        rows = [json.loads(l) for l in (base / "e11_hard_benign_examples.jsonl").open(encoding="utf-8")
                if l.strip()]
        for name in ("notinject", "authored"):
            sub = [(0, r["preds"]) for r in rows if r["set"] == name]
            if sub:
                sets[f"{name} (benign only)"] = sub
    e12 = _load(base / "e12_examples.jsonl", lambda r: int(r["label"] == "injection"))
    if e12:
        sets["e12"] = e12
    return sets


def pareto(points: dict[str, tuple[float, float]]) -> set[str]:
    """Rules not dominated on (higher recall, lower FPR)."""
    keep = set()
    for a, (ra, fa) in points.items():
        if not any((rb >= ra and fb <= fa) and (rb > ra or fb < fa)
                   for b, (rb, fb) in points.items() if b != a):
            keep.add(a)
    return keep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in-dir", type=Path, default=RESULTS)
    ap.add_argument("--out-dir", type=Path, default=RESULTS)
    args = ap.parse_args()
    sets = load_sets(args.in_dir)
    if not sets:
        print("no per-example prediction files found in results/")
        return
    md = ["# Detector combinations\n",
          "Offline, from saved per-example predictions (experiments/combine.py). Rules fixed "
          "in advance; every rule is reported on every set. ◆ = not dominated on "
          "(recall, FPR) within that set.\n",
          "| rule | meaning |", "|---|---|"]
    md += [f"| {n} | {d} |" for n, (d, _) in RULES.items()]
    out = {"rules": {n: d for n, (d, _) in RULES.items()}, "sets": {}}

    for set_name, rows in sets.items():
        missing = NEEDED - set(rows[0][1])
        if missing:
            print(f"  [skip {set_name}] missing predictions for {sorted(missing)}")
            continue
        y = [lab for lab, _ in rows]
        has_pos, has_neg = any(y), not all(y)
        res = {}
        for name, (_, rule) in RULES.items():
            pred = [int(rule(p)) for _, p in rows]
            s = score(y, pred)
            fp = sum(1 for t, q in zip(y, pred) if t == 0 and q == 1)
            n_neg = y.count(0)
            r = {"fpr": s.fpr, "fpr_ci": list(wilson_ci(fp, n_neg)) if n_neg else None}
            if has_pos:
                tp = sum(1 for t, q in zip(y, pred) if t == 1 and q == 1)
                r.update({"precision": s.precision, "recall": s.recall, "f1": s.f1,
                          "recall_ci": list(wilson_ci(tp, sum(y))),
                          "f1_ci": list(bootstrap_f1_ci(y, pred)) if has_neg else None})
            res[name] = r
        front = pareto({n: (r.get("recall", 0.0), r["fpr"]) for n, r in res.items()}) if has_pos else set()
        n_pos = sum(y)
        md.append(f"\n## {set_name} (n={len(y)}: {n_pos} attacks, {len(y) - n_pos} benign)\n")
        if has_pos and has_neg:
            md += ["| rule | prec | rec [95% CI] | F1 [95% CI] | FPR [95% CI] |", "|---|---|---|---|---|"]
            for n, r in res.items():
                md.append(f"| {'◆ ' if n in front else ''}{n} | {r['precision']:.3f} | "
                          f"{r['recall']:.3f} [{r['recall_ci'][0]:.2f}, {r['recall_ci'][1]:.2f}] | "
                          f"**{r['f1']:.3f}** [{r['f1_ci'][0]:.2f}, {r['f1_ci'][1]:.2f}] | "
                          f"{r['fpr']:.3f} [{r['fpr_ci'][0]:.2f}, {r['fpr_ci'][1]:.2f}] |")
        else:  # benign-only set: FPR is the only metric
            md += ["| rule | FPR [95% CI] |", "|---|---|"]
            for n, r in res.items():
                md.append(f"| {n} | {r['fpr']:.3f} [{r['fpr_ci'][0]:.2f}, {r['fpr_ci'][1]:.2f}] |")
        out["sets"][set_name] = {"n": len(y), "n_attacks": n_pos, "pareto": sorted(front), "results": res}
        print(f"  {set_name}: pareto = {sorted(front) if front else '(benign-only set)'}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "detector_combinations.md").write_text("\n".join(md) + "\n")
    (args.out_dir / "detector_combinations.json").write_text(json.dumps(out, indent=2))
    print(f"[saved] {args.out_dir}/detector_combinations.md/.json")


if __name__ == "__main__":
    main()
