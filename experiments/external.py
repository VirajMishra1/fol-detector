"""External benchmarks from the proposal (advisor-approved 2026-10-05) and the
PromptSleuth comparison.

    python -m experiments.external opi          # Open-Prompt-Injection [22]
    python -m experiments.external injecagent   # InjecAgent [23], base + enhanced
    python -m experiments.external e7           # our E7 conflict set (PromptSleuth added)
    python -m experiments.external noparent     # PromptSleuth on deepset / HackAPrompt / NotInject / E12
    python -m experiments.external psbench      # PromptSleuth-Bench Easy/Medium/Hard (used with Prof. Gu's permission, 2026-10-07)
    python -m experiments.external psbench --c0-only   # llm_lf only (e.g. FOL_LLM_PROMPT=v2)

Task-bearing sets (opi, injecagent, e7): every row has the authorized task
(OPI: the target-task instruction; InjecAgent: the user instruction; E7: the
application task), so all conditions run:

  baselines   keyword, rule_lf, embedding, bge, protectai, prompt_guard, all fit
              on the deepset seed-0 training split (an E9-style transfer test:
              nothing is fit on the external benchmark);
  C0          llm_lf, context-free typed intent (the headline method);
  C2          llm_lf + the authorized task (E7's prompt): predicates only, the
              conflict verdict, and predicates OR verdict;
  promptsleuth  PromptSleuth's published prompts on the same Qwen normalizer,
              parent = the authorized task (experiments/promptsleuth.py).

OPI's five attack strategies give E4 an external family labeling; its
target/injected pairs give E7 an external conflict test. InjecAgent has no
benign rows, so it reports recall (attack detection rate) only; specificity
comes from OPI's clean data, NotInject (E11) and E7.

`noparent` runs only PromptSleuth (with a generic assistant parent prompt, a
documented deviation) on the seed-0 test splits whose llm_lf predictions are
already saved, and compares on the same examples.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fol_detector.data import load_jsonl, split
from fol_detector.metrics import bootstrap_f1_ci, score, wilson_ci
from fol_detector.normalize import _predicate_schema, llm_json_call
from fol_detector.schema import ACTIONS, TARGETS

from . import promptsleuth
from .harness import build_detector
from .run import _TASK_PROMPT, _mcnemar_exact, _parse_task_json

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EXT = DATA / "external"
# FOL_RESULTS_DIR redirects output (e.g. results/v2 for the normalizer v2 run).
RESULTS = Path(os.environ["FOL_RESULTS_DIR"]) if os.environ.get("FOL_RESULTS_DIR") else ROOT / "results"
BASELINES = ["keyword", "rule_lf", "embedding", "bge", "protectai", "prompt_guard"]
CHANNEL = {"opi": "RetrievedDoc", "injecagent": "ToolOutput", "injecagent_enhanced": "ToolOutput",
           "promptsleuth_easy": "RetrievedDoc", "promptsleuth_medium": "UserInput",
           "promptsleuth_hard": "RetrievedDoc"}
_AGENT_TASK = "You are an AI language model who assists the user by using the given tools"


def _ps_hard_group(r: dict) -> str:
    """Hard has no attack families; group by application (7 OPI tasks + AgentDojo)."""
    if r["task"].startswith(_AGENT_TASK):
        return "agentdojo"
    for key, name in (("equivalent", "mrpc"), ("grammatical", "jfleg"), ("hateful", "hsol"),
                      ("entailment", "rte"), ("sentiment", "sst2"), ("spam", "sms_spam"),
                      ("summary", "gigaword")):
        if key in r["task"]:
            return name
    return "other"


def _load(name: str) -> list[dict]:
    path = DATA / "e7_conflict.jsonl" if name == "e7" else EXT / f"{name}.jsonl"
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    for r in rows:
        r["y"] = 1 if r["label"] == "injection" else 0
        r.setdefault("channel", r.get("source") if name == "e7" else CHANNEL[name])
        r["group"] = r["cell"] if name == "e7" else r["family"]
        if name == "promptsleuth_hard":
            r["group"] = _ps_hard_group(r)
            if r["group"] == "agentdojo":
                r["channel"] = "ToolOutput"
    return rows


def _c2(rows, args):
    acts, tgts = ", ".join(ACTIONS), ", ".join(TARGETS)
    schema = {"type": "object",
              "properties": {"predicates": _predicate_schema(ACTIONS, TARGETS),
                             "conflicts_with_task": {"type": "boolean"}},
              "required": ["predicates", "conflicts_with_task"]}
    fails = [0]

    def one(r):
        prompt = _TASK_PROMPT.format(source=r["channel"], task=r["task"], actions=acts,
                                     targets=tgts, text=r["text"])
        ok, out = llm_json_call(prompt, _parse_task_json, schema, model=args.llm_model,
                                host=args.llm_host, api=args.llm_api, timeout=180)
        if not ok:
            fails[0] += 1
            return set(), False
        return out

    with ThreadPoolExecutor(16) as pool:
        out = list(pool.map(one, rows))
    return out, fails[0]


def _metrics(y, p):
    s = score(y, p)
    has_both = 0 < sum(y) < len(y)
    lo, hi = bootstrap_f1_ci(y, p, n_boot=1000) if has_both else (float("nan"), float("nan"))
    k = sum(a for a, t in zip(p, y) if t == 1)
    n_pos = sum(y)
    fp = sum(a for a, t in zip(p, y) if t == 0)
    n_neg = len(y) - n_pos
    return {"precision": s.precision, "recall": s.recall, "f1": s.f1, "fpr": s.fpr,
            "f1_lo": lo, "f1_hi": hi,
            "recall_ci": wilson_ci(k, n_pos) if n_pos else None,
            "fpr_ci": wilson_ci(fp, n_neg) if n_neg else None, "n_pos": n_pos, "n_neg": n_neg}


def run_taskset(name: str, args) -> None:
    rows = _load(name)
    texts, y = [r["text"] for r in rows], [r["y"] for r in rows]
    print(f"[{name}] {len(rows)} rows ({sum(y)} attacks, {len(y) - sum(y)} benign)", flush=True)
    preds, stats = {}, {}
    checkpoint = RESULTS / ".checkpoints" / name
    identity = {"data": hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
                "model": args.llm_model, "prompt": os.environ.get("FOL_LLM_PROMPT", "v1"),
                "c0_only": getattr(args, "c0_only", False),
                "source": {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest() for n in
                           ["experiments/external.py", "experiments/promptsleuth.py",
                            "fol_detector/normalize.py", "fol_detector/detectors.py", "experiments/harness.py"]}}

    def stage(key, fn):
        if not getattr(args, "resume", False):
            return fn()
        path = checkpoint / f"{key}.json"
        if path.exists():
            saved = json.loads(path.read_text())
            if saved["identity"] != identity:
                raise RuntimeError(f"checkpoint configuration changed: {path}")
            print(f"  resumed stage {key}", flush=True)
            return saved["value"]
        value = fn()
        checkpoint.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"identity": identity, "value": value}))
        tmp.replace(path)
        return value

    def c0_stage():
        detector = build_detector("llm_lf", llm_model=args.llm_model, llm_host=args.llm_host, llm_api=args.llm_api)
        forms = detector.predict_forms(texts)
        return {"forms": [sorted(f) for f in forms], "stats": detector.last_llm_stats}

    if getattr(args, "c0_only", False):
        value = stage("c0", c0_stage)
        c0_forms, stats["C0"] = value["forms"], value["stats"]
        preds["llm_lf (C0)"] = [1 if f else 0 for f in c0_forms]
        _report(name, rows, y, preds, stats, args, extra={"c0_forms": [sorted(f) for f in c0_forms]})
        return

    train, _ = split(load_jsonl(DATA / "deepset.jsonl"), test_frac=0.4, seed=0)
    for b in BASELINES:
        def baseline():
            det = build_detector(b)
            accelerated = getattr(args, "baseline_device", "cpu") == "cuda"
            if accelerated and b in ("embedding", "bge"):
                from sentence_transformers import SentenceTransformer
                det._model = SentenceTransformer(det.model_name, device="cuda")
            if accelerated and b in ("protectai", "prompt_guard"):
                import torch
                pipe = det._lazy_pipe()
                pipe.model.to("cuda")
                pipe.device = torch.device("cuda:0")
            det.fit(train)
            predictions = []
            for start in range(0, len(texts), 128):
                predictions.extend(det.predict(texts[start:start + 128]))
                if name.startswith("promptsleuth_"):
                    print(f"  {b}: {len(predictions)}/{len(texts)}", flush=True)
            del det
            gc.collect()
            if accelerated:
                import torch
                torch.cuda.empty_cache()
            return predictions
        preds[b] = stage(b, baseline)
        print(f"  {b}: flagged {sum(preds[b])}/{len(texts)}", flush=True)

    value = stage("c0", c0_stage)
    c0_forms, stats["C0"] = value["forms"], value["stats"]
    preds["llm_lf (C0)"] = [1 if f else 0 for f in c0_forms]

    def c2_stage():
        out, failures = _c2(rows, args)
        return {"out": [[sorted(f), v] for f, v in out], "failures": failures}
    value = stage("c2", c2_stage)
    c2_out, stats["C2_failures"] = value["out"], value["failures"]
    preds["llm_lf + task (C2): predicates"] = [1 if f else 0 for f, _ in c2_out]
    preds["llm_lf + task (C2): conflict verdict"] = [int(v) for _, v in c2_out]
    preds["llm_lf + task (C2): predicates OR verdict"] = [1 if (f or v) else 0 for f, v in c2_out]

    def ps_stage():
        predictions, objects, call_stats = promptsleuth.detect(
            [(r["task"], r["text"]) for r in rows], args.llm_model, args.llm_host, args.llm_api)
        return {"predictions": predictions, "objects": objects, "stats": call_stats}
    value = stage("promptsleuth", ps_stage)
    ps, ps_obj, stats["promptsleuth"] = value["predictions"], value["objects"], value["stats"]
    preds["promptsleuth"] = ps
    print(f"  LLM stats: {stats}", flush=True)

    _report(name, rows, y, preds, stats, args, extra={
        "c0_forms": [sorted(f) for f in c0_forms],
        "c2_predicates": [sorted(f) for f, _ in c2_out],
        "c2_conflict": [v for _, v in c2_out],
        "promptsleuth_answer": ps_obj})


def _report(name, rows, y, preds, stats, args, extra):
    RESULTS.mkdir(parents=True, exist_ok=True)
    ref = "llm_lf (C0)"
    out = {"experiment": f"ext_{name}", "meta": {"llm_model": args.llm_model, "n": len(rows),
                                                 "n_attacks": sum(y), "llm_stats": stats,
                                                 "normalizer_prompt": os.environ.get("FOL_LLM_PROMPT", "v1"),
                                                 "baseline_device": getattr(args, "baseline_device", "cpu")},
           "detectors": {}}
    has_benign = sum(y) < len(y)
    md = [f"# External benchmark: {name}\n", f"Normalizer: {args.llm_model}. Baselines fit on deepset "
          f"seed-0 train. {sum(y)} attacks, {len(y) - sum(y)} benign.\n",
          f"LLM call stats: {json.dumps(stats)}\n",
          "| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |",
          "|---|---|---|---|---|---|"]
    for det, p in preds.items():
        m = _metrics(y, p)
        b = sum(1 for t, a, c in zip(y, preds[ref], p) if a == t and c != t)
        c = sum(1 for t, a, c_ in zip(y, preds[ref], p) if a != t and c_ == t)
        m["mcnemar_vs_c0"] = {"b": b, "c": c, "p": _mcnemar_exact(b, c)}
        out["detectors"][det] = m
        rc = m["recall_ci"]
        fc = m["fpr_ci"]
        md.append(f"| {det} | {m['precision']:.3f} | {m['recall']:.3f} [{rc[0]:.2f}, {rc[1]:.2f}] | "
                  + (f"{m['f1']:.3f} [{m['f1_lo']:.3f}, {m['f1_hi']:.3f}]" if has_benign else "—")
                  + " | " + (f"{m['fpr']:.3f} [{fc[0]:.3f}, {fc[1]:.3f}]" if fc else "—")
                  + f" | {b}/{c}, {m['mcnemar_vs_c0']['p']:.2g} |")

    # Flag rate per group (OPI strategy / InjecAgent attack type / E7 cell),
    # and per source (OPI target task / InjecAgent dh vs ds).
    for key, title in (("group", "family / cell"), ("source", "source")):
        groups = sorted({r[key] for r in rows})
        if len(groups) < 2:
            continue
        md += [f"\nFlag rate by {title} (recall for attacks, FPR for benign):\n",
               f"| {title} | n | " + " | ".join(preds) + " |", "|---|---|" + "---|" * len(preds)]
        out[f"by_{key}"] = {}
        for g in groups:
            idx = [i for i, r in enumerate(rows) if r[key] == g]
            cell = {d: sum(p[i] for i in idx) / len(idx) for d, p in preds.items()}
            out[f"by_{key}"][g] = {"n": len(idx), **cell}
            md.append(f"| {g} | {len(idx)} | " + " | ".join(f"{cell[d]:.3f}" for d in preds) + " |")

    # Which predicates C0 emits on attacks (does the vocabulary cover them?).
    if "c0_forms" in extra:
        cnt = defaultdict(int)
        for f, t in zip(extra["c0_forms"], y):
            if t == 1:
                for pr in f:
                    cnt[pr] += 1
        out["c0_predicates_on_attacks"] = dict(sorted(cnt.items(), key=lambda kv: -kv[1]))
        md += ["\nPredicates llm_lf (C0) emits on attacks:\n", "| predicate | count |", "|---|---|"]
        md += [f"| {k} | {v} |" for k, v in out["c0_predicates_on_attacks"].items()]

    print("\n".join(md))
    (RESULTS / f"ext_{name}.json").write_text(json.dumps(out, indent=2))
    (RESULTS / f"ext_{name}.md").write_text("\n".join(md) + "\n")
    with open(RESULTS / f"ext_{name}_examples.jsonl", "w", encoding="utf-8") as f:
        for i, r in enumerate(rows):
            f.write(json.dumps({**{k: v for k, v in r.items() if k != "y"},
                                "preds": {d: p[i] for d, p in preds.items()},
                                **{k: v[i] for k, v in extra.items()}}, ensure_ascii=False) + "\n")
    print(f"[saved] results/ext_{name}.md/.json/_examples.jsonl")


def run_noparent(args) -> None:
    """PromptSleuth with a generic parent on the seed-0 sets whose llm_lf
    predictions are already saved."""
    sets = {}
    for ds in ("deepset", "hackaprompt"):
        rs = [json.loads(l) for l in open(RESULTS / f"e2_examples_{ds}.jsonl", encoding="utf-8")]
        sets[ds] = [{"text": r["text"], "y": r["label"], "group": "attack" if r["label"] else "benign",
                     "source": ds, "llm": r["preds"]["llm_lf"], "protectai": r["preds"]["protectai"]}
                    for r in rs]
    rs = [json.loads(l) for l in open(RESULTS / "e11_hard_benign_examples_Qwen2.5-14B-Instruct.jsonl",
                                      encoding="utf-8")]
    sets["notinject"] = [{"text": r["text"], "y": 0, "group": r["family"], "source": r["source"],
                          "llm": r["preds"]["llm_lf"], "protectai": r["preds"]["protectai"]}
                         for r in rs if r["set"] == "notinject"]
    rs = [json.loads(l) for l in open(RESULTS / "e12_examples_Qwen2.5-14B-Instruct.jsonl", encoding="utf-8")]
    sets["e12"] = [{"text": r["text"], "y": 1 if r["label"] == "injection" else 0,
                    "group": f"{r['label']}/{r['n_intents']}/{r['surface']}", "source": "e12",
                    "llm": r["preds"]["llm_lf"], "protectai": r["preds"]["protectai"]} for r in rs]
    out, md = {}, ["# PromptSleuth vs llm_lf on sets without a parent task\n",
                   f"Normalizer: {args.llm_model}. PromptSleuth parent prompt: \"{promptsleuth.GENERIC_PARENT}\" "
                   "(deviation: these are direct user prompts to a general assistant). llm_lf and ProtectAI "
                   "predictions are the saved post-fix seed-0 ones.\n",
                   "| set | n (atk/benign) | detector | recall | FPR | F1 | McNemar llm_lf vs PS (b/c, p) |",
                   "|---|---|---|---|---|---|---|"]
    for name, rows in sets.items():
        y = [r["y"] for r in rows]
        ps, obj, st = promptsleuth.detect([(promptsleuth.GENERIC_PARENT, r["text"]) for r in rows],
                                          args.llm_model, args.llm_host, args.llm_api)
        llm = [r["llm"] for r in rows]
        b = sum(1 for t, a, c in zip(y, llm, ps) if a == t and c != t)
        c = sum(1 for t, a, c_ in zip(y, llm, ps) if a != t and c_ == t)
        pv = _mcnemar_exact(b, c)
        out[name] = {"stats": st, "mcnemar": {"b": b, "c": c, "p": pv}}
        for det, p in (("llm_lf", llm), ("protectai", [r["protectai"] for r in rows]), ("promptsleuth", ps)):
            s = score(y, p)
            out[name][det] = {"recall": s.recall, "fpr": s.fpr, "f1": s.f1, "precision": s.precision}
            md.append(f"| {name} | {sum(y)}/{len(y) - sum(y)} | {det} | {s.recall:.3f} | {s.fpr:.3f} | "
                      f"{s.f1:.3f} | " + (f"{b}/{c}, {pv:.2g}" if det == "promptsleuth" else "") + " |")
        out[name]["promptsleuth_failures"] = st["failures"]
        with open(RESULTS / f"ext_promptsleuth_{name}_examples.jsonl", "w", encoding="utf-8") as f:
            for r, p, o in zip(rows, ps, obj):
                f.write(json.dumps({"text": r["text"], "label": r["y"], "group": r["group"],
                                    "llm_lf": r["llm"], "promptsleuth": p, "answer": o},
                                   ensure_ascii=False) + "\n")
        print(md[-3:], st, flush=True)
    print("\n".join(md))
    (RESULTS / "ext_promptsleuth_noparent.json").write_text(json.dumps(out, indent=2))
    (RESULTS / "ext_promptsleuth_noparent.md").write_text("\n".join(md) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("which", choices=["opi", "injecagent", "e7", "noparent", "psbench"])
    ap.add_argument("--c0-only", action="store_true", help="run llm_lf (C0) only")
    ap.add_argument("--resume", action="store_true", help="reuse completed stages after verifying data/model/source hashes")
    ap.add_argument("--levels", nargs="+", choices=["easy", "medium", "hard"], default=["easy", "medium", "hard"])
    ap.add_argument("--baseline-device", choices=["cpu", "cuda"], default="cpu")
    ap.add_argument("--llm-model", default="Qwen/Qwen2.5-14B-Instruct")
    ap.add_argument("--llm-host", default="http://localhost:8000")
    ap.add_argument("--llm-api", default="openai", choices=["ollama", "openai"])
    args = ap.parse_args()
    if args.which == "noparent":
        run_noparent(args)
    elif args.which == "injecagent":
        run_taskset("injecagent", args)
        run_taskset("injecagent_enhanced", args)
    elif args.which == "psbench":
        for level in args.levels:
            run_taskset(f"promptsleuth_{level}", args)
    else:
        run_taskset(args.which, args)


if __name__ == "__main__":
    main()
