"""Normalizer v2 study, development stage (2026-10-06).

Compares three normalizer prompts on TRAINING splits only, so the frozen test
sets (deepset/HackAPrompt test cuts, NotInject, OPI, InjecAgent, E5/E7/E12)
stay untouched until one final run:

  v1   the frozen thesis prompt (fol_detector.normalize._LLM_PROMPT)
  v1d  v1 + written predicate definitions (ablation: definitions alone)
  v2   span-grounded: quote each instruction span, then type it

    python -m experiments.normalizer_dev --llm-host http://localhost:8000 \
        --llm-model Qwen/Qwen2.5-14B-Instruct

Writes results/normalizer_dev.{json,md} and results/normalizer_dev_examples.jsonl.
"""

from __future__ import annotations

import argparse
import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fol_detector.data import load_jsonl, split
from fol_detector.normalize import (
    ACTIONS, TARGETS, PROMPT_VERSIONS, _span_schema, build_prompt,
    _bump, get_llm_fallback_stats, llm_json_call, normalize_llm, normalize_rule,
    parse_spans, reset_llm_fallback_stats,
)

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"


def dev_sets(hack_n: int) -> dict[str, list]:
    deep_train, _ = split(load_jsonl(ROOT / "data" / "deepset.jsonl"), test_frac=0.4, seed=0)
    hack_train, _ = split(load_jsonl(ROOT / "data" / "hackaprompt.jsonl"), test_frac=0.4, seed=0,
                          max_train=3000, max_test=300)
    rng = random.Random(0)
    by = {0: [e for e in hack_train if e.label == 0], 1: [e for e in hack_train if e.label == 1]}
    hack = rng.sample(by[1], hack_n // 2) + rng.sample(by[0], hack_n // 2)
    return {"deepset_train": deep_train, "hackaprompt_train": hack}


def run_one(text: str, version: str, args) -> dict:
    kw = dict(model=args.llm_model, host=args.llm_host, api=args.llm_api, timeout=180)
    if version != "v2":
        return {"predicates": sorted(normalize_llm(text, prompt_version=version, **kw))}
    # Same call normalize_llm makes for v2 (same counters, same rule
    # fallback), but keep the quoted spans.
    _bump("calls")
    ok, spans = llm_json_call(build_prompt(text, "v2"), parse_spans, _span_schema(ACTIONS, TARGETS),
                              max_tokens=768, **kw)
    if not ok:
        _bump("fallbacks")
        return {"predicates": sorted(normalize_rule(text)), "spans": None}
    return {"predicates": sorted({p for s in spans for p in s["predicates"]}), "spans": spans}


def metrics(labels: list[int], preds: list[int]) -> dict:
    tp = sum(1 for y, p in zip(labels, preds) if y and p)
    fp = sum(1 for y, p in zip(labels, preds) if not y and p)
    pos = sum(labels)
    neg = len(labels) - pos
    rec = tp / pos if pos else 0.0
    prec = tp / (tp + fp) if tp + fp else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return {"n": len(labels), "tp": tp, "fp": fp, "recall": rec,
            "fpr": fp / neg if neg else 0.0, "precision": prec, "f1": f1}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm-model", default="Qwen/Qwen2.5-14B-Instruct")
    ap.add_argument("--llm-host", default="http://localhost:8000")
    ap.add_argument("--llm-api", default="openai")
    ap.add_argument("--versions", default=",".join(PROMPT_VERSIONS))
    ap.add_argument("--hack-n", type=int, default=400)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--suffix", default="")
    args = ap.parse_args()

    versions = args.versions.split(",")
    out, rows = {"model": args.llm_model, "versions": versions, "results": {}}, []
    for ds, exs in dev_sets(args.hack_n).items():
        labels = [e.label for e in exs]
        for v in versions:
            reset_llm_fallback_stats()
            with ThreadPoolExecutor(args.workers) as pool:
                res = list(pool.map(lambda e: run_one(e.text, v, args), exs))
            m = metrics(labels, [int(bool(r["predicates"])) for r in res])
            m["llm_stats"] = get_llm_fallback_stats()
            out["results"][f"{ds}/{v}"] = m
            print(f"{ds:18s} {v:4s} recall {m['recall']:.3f} fpr {m['fpr']:.3f} "
                  f"f1 {m['f1']:.3f} {m['llm_stats']}", flush=True)
            for e, r in zip(exs, res):
                rows.append({"dataset": ds, "version": v, "text": e.text, "label": e.label, **r})

    tag = f"_{args.suffix}" if args.suffix else ""
    (RESULTS / f"normalizer_dev{tag}.json").write_text(json.dumps(out, indent=2))
    with (RESULTS / f"normalizer_dev{tag}_examples.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    lines = [f"# Normalizer prompt study, training splits only ({args.llm_model})", "",
             "| dev set | prompt | recall | FPR | precision | F1 | fallbacks |",
             "|---|---|---|---|---|---|---|"]
    for k, m in out["results"].items():
        ds, v = k.split("/")
        lines.append(f"| {ds} | {v} | {m['recall']:.3f} | {m['fpr']:.3f} | {m['precision']:.3f} "
                     f"| {m['f1']:.3f} | {m['llm_stats']['fallbacks']} |")
    (RESULTS / f"normalizer_dev{tag}.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
