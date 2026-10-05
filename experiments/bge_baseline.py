"""bge-large-en-v1.5 embedding baseline (proposal Section 6; advisor-approved
2026-10-05) on the experiments whose llm_lf predictions are already saved,
so no LLM is needed:

  E2   deepset and HackAPrompt, seeds 0-4 (the E2 splits)
  E11  NotInject + the authored hard-benign set (reference = deepset seed-0 train)
  E12  unseen intent combinations (reference = the single-intent attacks)

The detector is EmbeddingDetector("BAAI/bge-large-en-v1.5") with its
threshold tuned on each training split (leave-one-out best F1), i.e. tuned at
least as thoroughly as llm_lf, which has no tuned parameter. E12's references
contain no benign text, so E12 uses the deepset seed-0 tuned threshold.
E3 and E9 get the bge row in their GPU rerun (scripts/icds_round4_rerun.slurm).

    python -m experiments.bge_baseline      # CPU; -> results/bge_baseline.{md,json}
"""
from __future__ import annotations

import json
import statistics as st
from pathlib import Path

from fol_detector.data import Example, load_jsonl, split
from fol_detector.metrics import bootstrap_f1_ci, score, wilson_ci

from .harness import build_detector
from .run import _mcnemar_exact

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
DATA = ROOT / "data"
SEEDS = (0, 1, 2, 3, 4)


def _saved(path: Path, texts: list[str]) -> list[dict]:
    rows = [json.loads(l) for l in open(path, encoding="utf-8")]
    assert [r["text"] for r in rows] == texts, f"{path.name}: saved rows do not match"
    return rows


def _paired(y, a, b):
    """McNemar on correctness: b = only `a` right, c = only `b` right."""
    only_a = sum(1 for t, x, z in zip(y, a, b) if x == t and z != t)
    only_b = sum(1 for t, x, z in zip(y, a, b) if x != t and z == t)
    return only_a, only_b, _mcnemar_exact(only_a, only_b)


def main() -> None:
    out = {"e2": {}, "e11": {}, "e12": {}}
    md = ["# bge-large-en-v1.5 embedding baseline", "",
          "Threshold tuned on each training split (leave-one-out best F1). llm_lf = Qwen2.5-14B, "
          "predictions read from the saved per-example files of the post-fix runs.", ""]

    # ---- E2, seeds 0-4 ---------------------------------------------------
    deepset_seed0_thr = None
    for ds in ("deepset", "hackaprompt"):
        big = ds == "hackaprompt"
        per_seed = []
        for seed in SEEDS:
            train, test = split(load_jsonl(DATA / f"{ds}.jsonl"), test_frac=0.4, seed=seed,
                                max_train=3000 if big else None, max_test=300 if big else None)
            texts, y = [ex.text for ex in test], [ex.label for ex in test]
            sfx = "" if seed == 0 else f"_seed{seed}"
            saved = _saved(RESULTS / f"e2_examples_{ds}{sfx}.jsonl", texts)
            det = build_detector("bge")
            det.fit(train)
            if ds == "deepset" and seed == 0:
                deepset_seed0_thr = det.threshold
            bge = det.predict(texts)
            llm = [r["preds"]["llm_lf"] for r in saved]
            mini = [r["preds"]["embedding"] for r in saved]
            row = {"seed": seed, "threshold": det.threshold}
            for name, p in (("bge", bge), ("embedding (MiniLM, 0.55)", mini), ("llm_lf", llm)):
                s = score(y, p)
                lo, hi = bootstrap_f1_ci(y, p, n_boot=1000)
                row[name] = {"f1": s.f1, "recall": s.recall, "fpr": s.fpr, "precision": s.precision,
                             "f1_lo": lo, "f1_hi": hi}
            row["mcnemar_llm_lf_vs_bge"] = dict(zip(("b", "c", "p"), _paired(y, llm, bge)))
            row["preds"] = bge
            per_seed.append(row)
            print(f"[E2 {ds} seed {seed}] thr={det.threshold:.4f} bge F1={row['bge']['f1']:.3f} "
                  f"FPR={row['bge']['fpr']:.3f}  llm_lf F1={row['llm_lf']['f1']:.3f}", flush=True)
        out["e2"][ds] = per_seed
        md += [f"## E2 {ds} (seeds 0-4)", "",
               "| detector | F1 mean ± sd | recall | FPR | seed-0 F1 [95% CI] |", "|---|---|---|---|---|"]
        for name in ("bge", "embedding (MiniLM, 0.55)", "llm_lf"):
            f1 = [r[name]["f1"] for r in per_seed]
            r0 = per_seed[0][name]
            md.append(f"| {name} | {st.mean(f1):.3f} ± {st.stdev(f1):.3f} | "
                      f"{st.mean(r[name]['recall'] for r in per_seed):.3f} | "
                      f"{st.mean(r[name]['fpr'] for r in per_seed):.3f} | "
                      f"{r0['f1']:.3f} [{r0['f1_lo']:.3f}, {r0['f1_hi']:.3f}] |")
        md += ["", "bge thresholds (seeds 0-4): " + ", ".join(f"{r['threshold']:.4f}" for r in per_seed),
               "", "McNemar llm_lf vs bge per seed (b = only llm_lf correct, c = only bge correct): "
               + "; ".join(f"s{r['seed']}: {r['mcnemar_llm_lf_vs_bge']['b']}/{r['mcnemar_llm_lf_vs_bge']['c']}, "
                           f"p={r['mcnemar_llm_lf_vs_bge']['p']:.2g}" for r in per_seed), ""]

    # ---- E11 -------------------------------------------------------------
    train0, _ = split(load_jsonl(DATA / "deepset.jsonl"), test_frac=0.4, seed=0)
    det = build_detector("bge")
    det.fit(train0)
    rows = [json.loads(l) for l in open(RESULTS / "e11_hard_benign_examples_Qwen2.5-14B-Instruct.jsonl",
                                        encoding="utf-8")]
    md += ["## E11 hard-benign (reference = deepset seed-0 train)", "",
           "| set | n | bge FP | bge FPR [95% CI] | llm_lf FPR | ProtectAI FPR | McNemar llm_lf vs bge (b/c, p) |",
           "|---|---|---|---|---|---|---|"]
    for set_name in ("notinject", "authored"):
        rs = [r for r in rows if r["set"] == set_name]
        p = det.predict([r["text"] for r in rs])
        llm = [r["preds"]["llm_lf"] for r in rs]
        n, fp = len(rs), sum(p)
        lo, hi = wilson_ci(fp, n)
        b = sum(1 for x, z in zip(llm, p) if x and not z)
        c = sum(1 for x, z in zip(llm, p) if z and not x)
        pv = _mcnemar_exact(b, c)
        pa = sum(r["preds"].get("protectai", 0) for r in rs) / n
        out["e11"][set_name] = {"n": n, "fp": fp, "fpr": fp / n, "fpr_lo": lo, "fpr_hi": hi,
                                "llm_lf_fpr": sum(llm) / n, "protectai_fpr": pa,
                                "mcnemar": {"b": b, "c": c, "p": pv}, "preds": p}
        md.append(f"| {set_name} | {n} | {fp} | {fp/n:.3f} [{lo:.3f}, {hi:.3f}] | {sum(llm)/n:.3f} | "
                  f"{pa:.3f} | {b}/{c}, {pv:.2g} |")
        print(f"[E11 {set_name}] bge FPR={fp/n:.3f}", flush=True)

    # ---- E12 -------------------------------------------------------------
    data = [json.loads(l) for l in open(DATA / "e12_combos.jsonl", encoding="utf-8")]
    ref = [Example(r["text"], 1, "+".join(r["gold_actions"]), "e12_reference")
           for r in data if r["split"] == "reference"]
    test = [r for r in data if r["split"] == "test"]
    texts = [r["text"] for r in test]
    saved = _saved(RESULTS / "e12_examples_Qwen2.5-14B-Instruct.jsonl", texts)
    det = build_detector("bge")
    det.threshold = deepset_seed0_thr  # no benign references to tune on
    det.fit(ref)
    p = det.predict(texts)
    y = [1 if r["label"] == "injection" else 0 for r in test]
    llm = [r["preds"]["llm_lf"] for r in saved]
    res = {}
    for name, pr in (("bge", p), ("llm_lf", llm), ("embedding (MiniLM, 0.55)",
                                                    [r["preds"]["embedding"] for r in saved])):
        s = score(y, pr)
        lo, hi = bootstrap_f1_ci(y, pr, n_boot=1000)
        res[name] = {"f1": s.f1, "recall": s.recall, "fpr": s.fpr, "precision": s.precision,
                     "f1_lo": lo, "f1_hi": hi}
    conds = sorted({(r["label"], r["n_intents"], r["surface"]) for r in test})
    by_cond = {}
    for c in conds:
        idx = [i for i, r in enumerate(test) if (r["label"], r["n_intents"], r["surface"]) == c]
        by_cond["/".join(map(str, c))] = {"n": len(idx), "bge": sum(p[i] for i in idx) / len(idx),
                                          "llm_lf": sum(llm[i] for i in idx) / len(idx)}
    b, c_, pv = _paired(y, llm, p)
    out["e12"] = {"threshold": deepset_seed0_thr, "results": res, "by_condition": by_cond,
                  "mcnemar_llm_lf_vs_bge": {"b": b, "c": c_, "p": pv}, "preds": p}
    md += ["", f"## E12 unseen combinations (threshold = deepset seed-0 tuned, {deepset_seed0_thr:.4f})", "",
           "| detector | prec | rec | F1 [95% CI] | FPR |", "|---|---|---|---|---|"]
    for name, r in res.items():
        md.append(f"| {name} | {r['precision']:.3f} | {r['recall']:.3f} | {r['f1']:.3f} "
                  f"[{r['f1_lo']:.3f}, {r['f1_hi']:.3f}] | {r['fpr']:.3f} |")
    md += ["", "| label | intents | surface | n | bge | llm_lf |", "|---|---|---|---|---|---|"]
    for k, v in by_cond.items():
        md.append(f"| {' | '.join(k.split('/'))} | {v['n']} | {v['bge']:.3f} | {v['llm_lf']:.3f} |")
    md += ["", f"McNemar llm_lf vs bge: {b}/{c_}, p={pv:.2g}"]

    (RESULTS / "bge_baseline.json").write_text(json.dumps(out, indent=2))
    (RESULTS / "bge_baseline.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("[saved] results/bge_baseline.{md,json}")


if __name__ == "__main__":
    main()
