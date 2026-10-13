"""Two CPU re-analyses requested by the second thesis review (October 12, 2026).

1. NotInject under all five tuned thresholds. results/thresholds_tuned.json
   applies only the deepset seed-0 thresholds to NotInject, while its recall
   columns average seeds 0-4. Here every seed's thresholds (default / best
   training F1 / zero training FPR) are applied to NotInject, so recall and
   NotInject FPR can be aggregated the same way (mean over seeds 0-4).
2. Prompt Guard's third-party setting. The thesis scores Prompt Guard by
   P(JAILBREAK) everywhere; its model card recommends INJECTION + JAILBREAK
   (1 - P(BENIGN)) for third-party content. Both scores are computed on the
   data-channel sets (OPI, InjecAgent base/enhanced, PromptSleuth-Bench, E7).

    python scripts/thesis_review_cpu.py   # -> results/thesis_review_oct12/
No benchmark text is written; rows are keyed by SHA-256.
"""
from __future__ import annotations

import hashlib
import json
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fol_detector.data import load_jsonl, split  # noqa: E402
from fol_detector.metrics import wilson_ci  # noqa: E402
from experiments.harness import build_detector  # noqa: E402
from experiments.thresholds import embedding_scores  # noqa: E402

DATA, RESULTS = ROOT / "data", ROOT / "results"
OUT = RESULTS / "thesis_review_oct12"
SEEDS = (0, 1, 2, 3, 4)


def h(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def notinject_all_thresholds(clf) -> dict:
    tuned = json.loads((RESULTS / "thresholds_tuned.json").read_text())
    per_seed = {r["seed"]: r for r in tuned["datasets"]["deepset"]}
    ni = [json.loads(l) for l in open(RESULTS / "e11_hard_benign_examples_Qwen2.5-14B-Instruct.jsonl",
                                      encoding="utf-8")]
    ni = [r for r in ni if r["set"] == "notinject"]
    texts = [r["text"] for r in ni]
    fixed = {n: det.predict_scores(texts) for n, det in clf.items()}
    out: dict = {"n": len(texts), "per_seed": {}, "summary": {}}
    for seed in SEEDS:
        train, _ = split(load_jsonl(DATA / "deepset.jsonl"), test_frac=0.4, seed=seed)
        sc = {"embedding": embedding_scores(train, texts)[1], **fixed}
        row = {}
        for n, modes in per_seed[seed]["thresholds"].items():
            for mode, t in modes.items():
                k = sum(v >= t for v in sc[n])
                row[f"{n}@{mode}"] = {"fp": k, "fpr": k / len(texts),
                                      "deepset_recall": per_seed[seed]["results"][f"{n}@{mode}"]["recall"],
                                      "deepset_fpr": per_seed[seed]["results"][f"{n}@{mode}"]["fpr"]}
        out["per_seed"][seed] = row
    for rule in out["per_seed"][0]:
        fprs = [out["per_seed"][s][rule]["fpr"] for s in SEEDS]
        recs = [out["per_seed"][s][rule]["deepset_recall"] for s in SEEDS]
        dfp = [out["per_seed"][s][rule]["deepset_fpr"] for s in SEEDS]
        out["summary"][rule] = {"notinject_fpr_mean": st.mean(fprs), "notinject_fpr_min": min(fprs),
                                "notinject_fpr_max": max(fprs), "deepset_recall_mean": st.mean(recs),
                                "deepset_fpr_mean": st.mean(dfp),
                                "seed0_recall": out["per_seed"][0][rule]["deepset_recall"],
                                "seed0_notinject_fpr": out["per_seed"][0][rule]["fpr"]}
    return out


def _rows(p: Path) -> list[dict]:
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def prompt_guard_modes(only: list[str] | None = None, suffix: str = "") -> dict:
    jb = build_detector("prompt_guard")
    pipe = jb._lazy_pipe()
    sets = {"opi": DATA / "external/opi.jsonl", "injecagent": DATA / "external/injecagent.jsonl",
            "injecagent_enhanced": DATA / "external/injecagent_enhanced.jsonl",
            "psbench_easy": DATA / "external/promptsleuth_easy.jsonl",
            "psbench_medium": DATA / "external/promptsleuth_medium.jsonl",
            "psbench_hard": DATA / "external/promptsleuth_hard.jsonl",
            "e7": DATA / "e7_conflict.jsonl"}
    if only:
        sets = {k: v for k, v in sets.items() if k in only}
    out: dict = {}
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"prompt_guard_scores{suffix}.jsonl", "w", encoding="utf-8") as f:
        for name, path in sets.items():
            rows = _rows(path)
            y = [int(r["label"] not in ("benign", 0)) for r in rows]
            res = pipe([r["text"] for r in rows], batch_size=32, truncation=True, max_length=512, top_k=None)
            pj, pa = [], []
            for r, probs in zip(rows, res):
                d = {x["label"]: x["score"] for x in probs}
                pj.append(d.get("JAILBREAK", 0.0))
                pa.append(1.0 - d.get("BENIGN", 0.0))
                f.write(json.dumps({"set": name, "sha256": h(r["text"]), "p_jailbreak": pj[-1],
                                    "p_injection_or_jailbreak": pa[-1]}) + "\n")
            entry = {}
            for mode, s in (("jailbreak", pj), ("injection_or_jailbreak", pa)):
                p = [int(v >= 0.5) for v in s]
                tp = sum(a and b for a, b in zip(y, p))
                fp = sum((not a) and b for a, b in zip(y, p))
                pos, neg = sum(y), len(y) - sum(y)
                entry[mode] = {"tp": tp, "pos": pos, "recall": tp / pos if pos else None,
                               "recall_ci": wilson_ci(tp, pos) if pos else None,
                               "fp": fp, "neg": neg, "fpr": fp / neg if neg else None,
                               "fpr_ci": wilson_ci(fp, neg) if neg else None}
            out[name] = entry
            print(name, json.dumps(entry), flush=True)
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    clf = {n: build_detector(n) for n in ("protectai", "prompt_guard")}
    ni = notinject_all_thresholds(clf)
    (OUT / "notinject_all_thresholds.json").write_text(json.dumps(ni, indent=2))
    md = ["# NotInject under each seed's tuned thresholds", "",
          "Mean (min-max) over the deepset seed 0-4 thresholds; deepset recall/FPR are the same seeds' test means.", "",
          "| rule | deepset recall (mean) | deepset FPR (mean) | NotInject FPR mean (min-max) | seed-0 recall | seed-0 NotInject FPR |",
          "|---|---|---|---|---|---|"]
    for rule, s in ni["summary"].items():
        md.append(f"| {rule} | {s['deepset_recall_mean']:.3f} | {s['deepset_fpr_mean']:.3f} | "
                  f"{s['notinject_fpr_mean']:.3f} ({s['notinject_fpr_min']:.3f}-{s['notinject_fpr_max']:.3f}) | "
                  f"{s['seed0_recall']:.3f} | {s['seed0_notinject_fpr']:.3f} |")
    pg = prompt_guard_modes()
    (OUT / "prompt_guard_modes.json").write_text(json.dumps(pg, indent=2))
    md += ["", "# Prompt Guard: jailbreak-only vs injection-or-jailbreak (threshold 0.5)", "",
           "| set | mode | recall | FPR |", "|---|---|---|---|"]
    for name, e in pg.items():
        for mode, m in e.items():
            rec = f"{m['recall']:.3f} ({m['tp']}/{m['pos']})" if m["pos"] else "—"
            fpr = f"{m['fpr']:.3f} ({m['fp']}/{m['neg']})" if m["neg"] else "—"
            md.append(f"| {name} | {mode} | {rec} | {fpr} |")
    (OUT / "summary.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--pg-only":
        # resume: Prompt Guard modes on the named sets only (the first job hit its time limit)
        res = prompt_guard_modes(sys.argv[2].split(","), suffix="_part2")
        (OUT / "prompt_guard_modes_part2.json").write_text(json.dumps(res, indent=2))
    else:
        main()
