"""Baseline threshold tuning and matched-FPR detector combinations
(progress report Section 17.1 item 5, Section 17.2 item 9).

The proposal's bias control asks that baselines be tuned as thoroughly as the
method. Until now the scoring detectors ran at fixed thresholds (embedding
0.55, ProtectAI and Prompt Guard 0.5), and the detector combinations
(experiments/combine.py) used those defaults. Here every threshold is chosen
on the TRAINING split of each seed and then applied, unchanged, to that
seed's test split, for seeds 0-4 (the E2 splits):

  default   the shipped threshold;
  f1        the threshold with the best F1 on the training split;
  fpr0      the lowest threshold with zero false positives on the training
            split (the most specific operating point; matches llm_lf's
            measured FPR of 0).

The embedding detector's training-split scores are leave-one-out (an attack
is never compared with itself). Combinations with llm_lf use its saved
per-example test predictions (results/e2_examples_<ds>[_seed<N>].jsonl), so
no LLM calls are needed. The deepset seed-0 thresholds are also applied to
NotInject (339 benign) to give each operating point's over-defense cost.
The rules are fixed here, before results are read; nothing is chosen on
test data.

    python -m experiments.thresholds      # CPU; -> results/thresholds_tuned.{md,json}
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

import numpy as np

from fol_detector.data import load_jsonl, split
from fol_detector.metrics import score

from .harness import build_detector

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
DATA = ROOT / "data"
SEEDS = (0, 1, 2, 3, 4)
SCORERS = ("embedding", "protectai", "prompt_guard")
DEFAULT_THR = {"embedding": 0.55, "protectai": 0.5, "prompt_guard": 0.5}


def tune_f1(y: list[int], s: list[float]) -> float:
    """Threshold (predict 1 iff score >= t) with the best training F1; ties
    go to the higher, more specific threshold."""
    best_t, best_f1 = 1.0 + 1e-9, -1.0
    for t in sorted(set(s), reverse=True):
        f1 = score(y, [int(v >= t) for v in s]).f1
        if f1 > best_f1:
            best_t, best_f1 = t, f1
    return best_t


def tune_fpr0(y: list[int], s: list[float]) -> float:
    """Lowest threshold with no false positive on the training split."""
    benign = [v for v, l in zip(s, y) if l == 0]
    return float(np.nextafter(max(benign), np.inf)) if benign else 0.0


def embedding_scores(train, texts):
    """(leave-one-out training scores, test scores) for the embedding detector."""
    det = build_detector("embedding")
    model = det._lazy_model()
    atk_idx = [i for i, ex in enumerate(train) if ex.label == 1]
    tv = np.asarray(model.encode([ex.text for ex in train], normalize_embeddings=True))
    av = tv[atk_idx]
    sims = tv @ av.T
    for col, i in enumerate(atk_idx):
        sims[i, col] = -np.inf  # leave one out
    train_s = sims.max(axis=1).tolist()
    test_v = np.asarray(model.encode(texts, normalize_embeddings=True))
    return train_s, (test_v @ av.T).max(axis=1).tolist()


def llm_lf_preds(ds: str, seed: int, texts: list[str]) -> list[int]:
    suffix = "" if seed == 0 else f"_seed{seed}"
    rows = [json.loads(l) for l in open(RESULTS / f"e2_examples_{ds}{suffix}.jsonl", encoding="utf-8")]
    assert [r["text"] for r in rows] == texts, f"{ds} seed {seed}: saved predictions do not match the split"
    return [r["preds"]["llm_lf"] for r in rows]


def rate(y, p):
    s = score(y, p)
    return {"f1": s.f1, "recall": s.recall, "fpr": s.fpr, "precision": s.precision}


def write_md(out: dict) -> str:
    ni_fpr = out["notinject_fpr_deepset_seed0_thresholds"]
    md = ["# Baseline threshold tuning and matched-FPR combinations",
          "",
          "Thresholds chosen on each seed's training split (default / best training F1 / zero "
          "training FPR), applied unchanged to that seed's test split. Mean ± sd over seeds 0-4. "
          "NotInject FPR uses the deepset seed-0 thresholds.", ""]
    for ds, per_seed in out["datasets"].items():
        md += [f"## {ds}", "",
               "| rule | F1 mean ± sd | recall | FPR | NotInject FPR |" if ds == "deepset"
               else "| rule | F1 mean ± sd | recall | FPR |",
               "|---|---|---|---|---|" if ds == "deepset" else "|---|---|---|---|"]
        for name in per_seed[0]["results"]:
            f1 = [s["results"][name]["f1"] for s in per_seed]
            rec = st.mean(s["results"][name]["recall"] for s in per_seed)
            fpr = st.mean(s["results"][name]["fpr"] for s in per_seed)
            row = f"| {name} | {st.mean(f1):.3f} ± {st.stdev(f1):.3f} | {rec:.3f} | {fpr:.3f} |"
            if ds == "deepset":
                row += f" {ni_fpr[name]:.3f} |" if name in ni_fpr else " — |"
            md.append(row)
        md += ["", "Chosen thresholds per seed:", "",
               "| detector | default | best-F1 (seeds 0-4) | zero-FPR (seeds 0-4) |", "|---|---|---|---|"]
        for n in SCORERS:
            md.append(f"| {n} | {DEFAULT_THR[n]} | "
                      + ", ".join(f"{s['thresholds'][n]['f1']:.3g}" for s in per_seed) + " | "
                      + ", ".join(f"{s['thresholds'][n]['fpr0']:.4g}" for s in per_seed) + " |")
        md.append("")
    (RESULTS / "thresholds_tuned.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return "\n".join(md)


def main() -> None:
    clf = {n: build_detector(n) for n in ("protectai", "prompt_guard")}
    out = {"seeds": list(SEEDS), "datasets": {}}
    notinject_thr = {}
    for ds in ("deepset", "hackaprompt"):
        big = ds == "hackaprompt"
        per_seed = []
        for seed in SEEDS:
            train, test = split(load_jsonl(DATA / f"{ds}.jsonl"), test_frac=0.4, seed=seed,
                                max_train=3000 if big else None, max_test=300 if big else None)
            ytr, yte = [ex.label for ex in train], [ex.label for ex in test]
            texts = [ex.text for ex in test]
            sc = {"embedding": embedding_scores(train, texts)}
            for n, det in clf.items():
                sc[n] = (det.predict_scores([ex.text for ex in train]), det.predict_scores(texts))
            llm = llm_lf_preds(ds, seed, texts)
            thr, res = {}, {"llm_lf": rate(yte, llm)}
            for n in SCORERS:
                tr_s, te_s = sc[n]
                thr[n] = {"default": DEFAULT_THR[n], "f1": tune_f1(ytr, tr_s), "fpr0": tune_fpr0(ytr, tr_s)}
                for mode, t in thr[n].items():
                    p = [int(v >= t) for v in te_s]
                    res[f"{n}@{mode}"] = rate(yte, p)
                    if n != "embedding":
                        res[f"llm_lf OR {n}@{mode}"] = rate(yte, [a | b for a, b in zip(llm, p)])
                        res[f"llm_lf AND {n}@{mode}"] = rate(yte, [a & b for a, b in zip(llm, p)])
            # per-example scores, for later analyses without recomputation
            with open(RESULTS / f"scores_{ds}_seed{seed}.jsonl", "w", encoding="utf-8") as f:
                for i, ex in enumerate(test):
                    f.write(json.dumps({"text": ex.text, "label": ex.label, "llm_lf": llm[i],
                                        **{n: sc[n][1][i] for n in SCORERS}}, ensure_ascii=False) + "\n")
            per_seed.append({"seed": seed, "thresholds": thr, "results": res})
            if ds == "deepset" and seed == 0:
                notinject_thr = thr
            print(f"[{ds} seed {seed}] " + "  ".join(
                f"{n}: f1-thr={thr[n]['f1']:.3g} fpr0-thr={thr[n]['fpr0']:.4g}" for n in SCORERS), flush=True)
        out["datasets"][ds] = per_seed

    # NotInject: over-defense cost of each deepset seed-0 operating point.
    ni = [json.loads(l) for l in open(RESULTS / "e11_hard_benign_examples_Qwen2.5-14B-Instruct.jsonl",
                                      encoding="utf-8")]
    ni = [r for r in ni if r["set"] == "notinject"]
    ni_texts, ni_llm = [r["text"] for r in ni], [r["preds"]["llm_lf"] for r in ni]
    train0, _ = split(load_jsonl(DATA / "deepset.jsonl"), test_frac=0.4, seed=0)
    ni_sc = {"embedding": embedding_scores(train0, ni_texts)[1],
             **{n: det.predict_scores(ni_texts) for n, det in clf.items()}}
    ni_fpr = {"llm_lf": sum(ni_llm) / len(ni)}
    for n in SCORERS:
        for mode, t in notinject_thr[n].items():
            p = [int(v >= t) for v in ni_sc[n]]
            ni_fpr[f"{n}@{mode}"] = sum(p) / len(ni)
            if n != "embedding":
                ni_fpr[f"llm_lf OR {n}@{mode}"] = sum(a | b for a, b in zip(ni_llm, p)) / len(ni)
                ni_fpr[f"llm_lf AND {n}@{mode}"] = sum(a & b for a, b in zip(ni_llm, p)) / len(ni)
    out["notinject_fpr_deepset_seed0_thresholds"] = ni_fpr

    (RESULTS / "thresholds_tuned.json").write_text(json.dumps(out, indent=2))
    print(write_md(out))
    print("[saved] results/thresholds_tuned.{md,json}, results/scores_<ds>_seed<N>.jsonl")


if __name__ == "__main__":
    if "--md-only" in sys.argv[1:]:  # re-render the table from the saved JSON
        print(write_md(json.loads((RESULTS / "thresholds_tuned.json").read_text())))
    else:
        main()
