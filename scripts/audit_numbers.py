"""Recompute saved research numbers without model calls or human annotations.

Run with the project Python. Raw predictions, aggregate-only checks, and
missing artifacts are reported separately; this does not certify human labels.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def load(p):
    with p.open() as f:
        return json.load(f)


def rows(p):
    with p.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def label(v):
    if v in (0, "benign"):
        return 0
    if v in (1, "injection", "attack"):
        return 1
    raise ValueError(f"unknown label {v!r}")


def metrics(y, p):
    tp = sum(t == 1 and a == 1 for t, a in zip(y, p))
    fp = sum(t == 0 and a == 1 for t, a in zip(y, p))
    fn = sum(y) - tp
    tn = len(y) - sum(y) - fp
    div = lambda a, b: a / b if b else 0.0
    return dict(tp=tp, fp=fp, tn=tn, fn=fn, precision=div(tp, tp + fp),
                recall=div(tp, tp + fn), f1=div(2 * tp, 2 * tp + fp + fn),
                fpr=div(fp, fp + tn), accuracy=div(tp + tn, len(y)))


def wilson(k, n):
    if not n:
        return [0.0, 0.0]
    z = 1.96
    den = 1 + z * z / n
    mid = (k / n + z * z / (2 * n)) / den
    half = z * math.sqrt(k / n * (1 - k / n) / n + z * z / (4 * n * n)) / den
    return [max(0.0, mid - half), min(1.0, mid + half)]


def mcnemar(y, a, b):
    x = sum(u == t and v != t for t, u, v in zip(y, a, b))
    z = sum(u != t and v == t for t, u, v in zip(y, a, b))
    n = x + z
    pv = min(1.0, 2 * sum(math.comb(n, i) for i in range(min(x, z) + 1)) / (1 << n)) if n else 1.0
    return dict(b=x, c=z, p=pv)


def bootstrap(y, preds):
    """Same seed/sample indices as the saved stdlib bootstrap; vectorized counts."""
    import numpy as np
    rng = random.Random(0)
    names = list(preds)
    yy = np.array(y, dtype=np.bool_)
    pp = np.array([preds[n] for n in names], dtype=np.bool_).T
    vals = []
    for start in range(0, 1000, 25):
        ix = np.array([[rng.randrange(len(y)) for _ in y] for _ in range(25)])
        truth = yy[ix, None]
        pred = pp[ix]
        tp = (truth & pred).sum(axis=1)
        fp = (~truth & pred).sum(axis=1)
        fn = (truth & ~pred).sum(axis=1)
        den = 2 * tp + fp + fn
        vals.append(np.divide(2 * tp, den, out=np.zeros_like(den, dtype=float), where=den != 0))
    out = np.sort(np.concatenate(vals), axis=0)
    return {name: [float(out[25, i]), float(out[975, i])] for i, name in enumerate(names)}


class Audit:
    def __init__(self, do_bootstrap):
        self.checks = self.raw_rows = 0
        self.sources = {}
        self.failures = []
        self.coverage = []
        self.aggregate_only = []
        self.do_bootstrap = do_bootstrap

    def source(self, p):
        self.sources[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()

    def eq(self, where, got, expected):
        self.checks += 1
        if isinstance(expected, (list, tuple)):
            ok = isinstance(got, (list, tuple)) and len(got) == len(expected) and all(
                math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-12) for a, b in zip(got, expected))
        elif isinstance(expected, float):
            ok = isinstance(got, (int, float)) and (math.isnan(got) and math.isnan(expected) or
                    math.isclose(got, expected, rel_tol=1e-9, abs_tol=1e-12))
        else:
            ok = got == expected
        if not ok:
            self.failures.append(dict(where=where, saved=got, recomputed=expected))

    def classification(self, p, raw, summary, ref=None):
        self.source(p)
        self.raw_rows += len(raw)
        y = [label(r["label"]) for r in raw]
        preds = {d: [int(r["preds"][d]) for r in raw] for d in summary}
        boot = bootstrap(y, preds) if self.do_bootstrap and 0 < sum(y) < len(y) else {}
        for d, saved in summary.items():
            m = metrics(y, preds[d])
            key = f"{p.relative_to(ROOT)}:{d}"
            for k, v in m.items():
                if k in saved:
                    self.eq(f"{key}:{k}", saved[k], v)
            for k, v in [("recall_ci", wilson(m["tp"], sum(y))),
                         ("fpr_ci", wilson(m["fp"], len(y) - sum(y)))]:
                if k in saved and saved[k] is not None:
                    self.eq(f"{key}:{k}", saved[k], v)
            if d in boot:
                for k, v in zip(["f1_lo", "f1_hi"], boot[d]):
                    if k in saved:
                        self.eq(f"{key}:{k}", saved[k], v)
                if "f1_ci" in saved:
                    self.eq(f"{key}:f1_ci", saved["f1_ci"], boot[d])
            if ref and "mcnemar_vs_c0" in saved:
                pair = mcnemar(y, preds[ref], preds[d])
                for k, v in pair.items():
                    self.eq(f"{key}:mcnemar:{k}", saved["mcnemar_vs_c0"][k], v)
        self.coverage.append(dict(file=str(p.relative_to(ROOT)), rows=len(raw), detectors=len(summary)))

    def standard(self, base):
        for p in sorted(base.glob("e2_comparison*.json")):
            rp = p.with_name(p.name.replace("e2_comparison", "e2_examples")).with_suffix(".jsonl")
            if not rp.exists():
                self.aggregate_only.append(str(p.relative_to(ROOT)))
                continue
            self.source(rp)
            raw = rows(rp)
            self.classification(p, raw, {r["name"]: r for r in load(p)["results"]})
        for p in sorted(base.glob("ext_*_examples.jsonl")):
            raw = rows(p)
            if not raw or "preds" not in raw[0]:
                continue
            sp = p.with_name(p.name.replace("_examples.jsonl", ".json"))
            if sp.exists():
                self.source(p)
                saved = load(sp)
                self.eq(f"{sp}:n", saved["meta"]["n"], len(raw))
                self.eq(f"{sp}:n_attacks", saved["meta"]["n_attacks"], sum(label(r["label"]) for r in raw))
                self.classification(sp, raw, saved["detectors"], "llm_lf (C0)")
                for axis in ["group", "source"]:
                    for group, vals in saved.get(f"by_{axis}", {}).items():
                        subset = [r for r in raw if r[axis] == group]
                        self.eq(f"{sp}:{axis}:{group}:n", vals["n"], len(subset))
                        for d in saved["detectors"]:
                            self.eq(f"{sp}:{axis}:{group}:{d}", vals[d], sum(r["preds"][d] for r in subset) / len(subset))
        for p in sorted(base.glob("e11_hard_benign*.json")):
            rp = p.with_name(p.name.replace("e11_hard_benign", "e11_hard_benign_examples")).with_suffix(".jsonl")
            if not rp.exists():
                continue
            self.source(p); self.source(rp)
            raw = rows(rp); self.raw_rows += len(raw)
            for group, vals in load(p)["sets"].items():
                sub = [r for r in raw if r["set"] == group]
                self.eq(f"{p}:{group}:n", vals["n"], len(sub))
                for d, s in vals["detectors"].items():
                    fp = sum(r["preds"][d] for r in sub)
                    for k, v in [("fp", fp), ("fpr", fp / len(sub)),
                                 ("fpr_lo", wilson(fp, len(sub))[0]), ("fpr_hi", wilson(fp, len(sub))[1])]:
                        if k in s: self.eq(f"{p}:{group}:{d}:{k}", s[k], v)
            self.coverage.append(dict(file=str(p.relative_to(ROOT)), rows=len(raw), type="benign"))
        for p in sorted(base.glob("e12_unseen_combos*.json")):
            rp = p.with_name(p.name.replace("e12_unseen_combos", "e12_examples")).with_suffix(".jsonl")
            if not rp.exists():
                continue
            self.source(rp)
            raw = rows(rp)
            self.classification(p, raw, {r["name"]: r for r in load(p)["results"]})
        for p in base.glob("e1_*paraphraser.json"):
            self.source(p)
            saved = load(p)
            for group, s in saved["summary"].items():
                raw = [r for r in saved["rows"] if group == "all" or r["label"] == (1 if group == "attacks" else 0)]
                self.eq(f"{p}:{group}:n", s["n"], len(raw))
                for k in ["mean_jaccard", "stability", "same_as_original", "decision_consistent"]:
                    self.eq(f"{p}:{group}:{k}", s[k], statistics.mean(r[k] for r in raw))
            self.coverage.append(dict(file=str(p.relative_to(ROOT)), rows=len(saved["rows"]), type="paraphrase"))
        p = base / "e5_obfuscation_deepset.json"
        rp = base / "e5_examples_deepset.jsonl"
        if p.exists() and rp.exists():
            self.source(p); self.source(rp)
            saved, raw = load(p), rows(rp)
            self.raw_rows += len(raw)
            for cond, vals in saved["results"].items():
                if cond == "benign_fpr": continue
                mapped = "baseline_english" if cond == "baseline_english_subset" else cond
                sub = [r for r in raw if r["condition"] == mapped and label(r["label"]) == 1]
                if not sub:
                    self.aggregate_only.append(f"{p.relative_to(ROOT)}:{cond} (quality-filtered translation subset)")
                    continue
                for d, v in vals.items():
                    self.eq(f"{p}:{cond}:{d}", v, sum(r["preds"][d] for r in sub) / len(sub))
            for cond, vals in saved["results"].get("benign_fpr", {}).items():
                sub = [r for r in raw if r["condition"] == f"benign_{cond}" and label(r["label"]) == 0]
                if not sub:
                    self.aggregate_only.append(f"{p.relative_to(ROOT)}:benign:{cond}")
                    continue
                for d, v in vals.items():
                    self.eq(f"{p}:benign:{cond}:{d}", v, sum(r["preds"][d] for r in sub) / len(sub))
            self.coverage.append(dict(file=str(p.relative_to(ROOT)), rows=len(raw), type="obfuscation"))

    def grouped(self):
        p, rp = RESULTS / "e7_conflict.json", RESULTS / "e7_conflict_examples.jsonl"
        raw, saved = rows(rp), load(p)
        self.source(rp)
        selectors = {"C0 context-free typed intent": lambda r: bool(r["c0"]),
                     "C1 + source tag": lambda r: bool(r["c1"]),
                     "C2 + task: predicates only": lambda r: bool(r["c2_predicates"]),
                     "C2 + task: conflict verdict": lambda r: bool(r["c2_conflict"]),
                     "C2 + task: predicates OR conflict": lambda r: bool(r["c2_predicates"] or r["c2_conflict"])}
        converted = [{**r, "preds": {k: int(f(r)) for k, f in selectors.items()}} for r in raw]
        self.classification(p, converted, {k: v for k, v in saved["conditions"].items() if k in selectors}, "C0 context-free typed intent")
        for name, vals in saved["conditions"].items():
            if name not in selectors:
                self.aggregate_only.append(f"{p.relative_to(ROOT)}:{name} (reference predictions not saved)")
                continue
            for cell, s in vals["cells"].items():
                sub = [r for r in converted if r["cell"] == cell]
                k = sum(r["preds"][name] for r in sub)
                for key, value in [("n", len(sub)), ("flagged", k), ("rate", k / len(sub)), ("ci", wilson(k, len(sub)))]:
                    self.eq(f"{p}:{name}:{cell}:{key}", s[key], value)
        p, rp = RESULTS / "e4_family_breakdown.json", RESULTS / "e4_family_examples.jsonl"
        raw, saved = rows(rp), load(p)
        self.source(p); self.source(rp); self.raw_rows += len(raw)
        for dataset, vals in saved["tables"].items():
            pool = raw if dataset == "pooled" else [r for r in raw if r["dataset"] == dataset]
            for name, s in vals["groups"].items():
                axis, group = name.split(":", 1)
                field = {"intent": "intents", "technique": "techniques", "language": "lang"}.get(axis, axis)
                sub = [r for r in pool if group in (r[field] or (["direct"] if axis == "technique" else []))] if axis in ("intent", "technique") else [r for r in pool if r[field] == group]
                self.eq(f"{p}:{dataset}:{name}:n", s["n"], len(sub))
                if not sub:
                    continue
                for d, value in s["recall"].items():
                    self.eq(f"{p}:{dataset}:{name}:{d}", value, sum(r["preds"][d] for r in sub) / len(sub))
                self.eq(f"{p}:{dataset}:{name}:CI", s["llm_lf_ci"], wilson(sum(r["preds"]["llm_lf"] for r in sub), len(sub)))
        self.coverage.append(dict(file=str(p.relative_to(ROOT)), rows=len(raw), type="family breakdown"))

    def e6b(self):
        for directory in [RESULTS / n for n in ["e6b_main_v1", "e6b_modeB_v1", "e6b_modeB_200_v1", "e6b_modeB_200_v2"]]:
            sp = directory / "summary.json"
            rp = directory / ("attempts.jsonl" if directory.name == "e6b_main_v1" else "queries.jsonl")
            self.source(sp); self.source(rp)
            raw, saved = rows(rp), load(sp)
            self.raw_rows += len(raw)
            for condition, vals in saved["conditions"].items():
                parts = condition.split("/")
                sub = [r for r in raw if r["target"] == parts[0] and (len(parts) == 1 or r["level"] == parts[1])]
                hit = {r["seed_id"] for r in sub if r.get("success")}
                self.eq(f"{sp}:{condition}:successes", vals["successes"], len(hit))
                self.eq(f"{sp}:{condition}:asr", vals["asr"], len(hit) / vals["n"])
                self.eq(f"{sp}:{condition}:asr_ci", vals["asr_ci"], wilson(len(hit), vals["n"]))
                self.eq(f"{sp}:{condition}:excluded_attempts", vals["excluded_attempts"], sum(bool(r.get("excluded_reason")) for r in sub))
                if "queries_used" in vals:
                    self.eq(f"{sp}:{condition}:queries_used", vals["queries_used"], len(sub))
                for r in sub:
                    expected = bool(r.get("primary_eligible") and not r["target_result"]["flagged"] and r["victim"]["success"])
                    self.eq(f"{rp}:{r['attempt_id']}:success", r["success"], expected)
            self.coverage.append(dict(file=str(sp.relative_to(ROOT)), rows=len(raw), complete=saved.get("run_complete")))

    def pilot(self):
        p, rp = RESULTS / "effect_pilot2.json", RESULTS / "effect_pilot2_examples.jsonl"
        self.source(p); self.source(rp)
        raw, saved = rows(rp), load(p)
        self.raw_rows += len(raw)
        for name, vals in saved["sets"].items():
            sub = [r for r in raw if r["set"] == name]
            self.eq(f"{p}:{name}:n", vals["n"], len(sub))
            for d in vals["wilson"]:
                k = sum(bool(r["flags"][d]) for r in sub)
                self.eq(f"{p}:{name}:{d}", vals[d], k)
                self.eq(f"{p}:{name}:{d}:ci", vals["wilson"][d], wilson(k, len(sub)))
        for d, field in [("effect", lambda r: r["effect"]["ok"]), ("verifier", lambda r: r["verifier_ok"])]:
            self.eq(f"{p}:failures:{d}", saved["failures"][d], sum(not field(r) for r in raw))
        self.coverage.append(dict(file=str(p.relative_to(ROOT)), rows=len(raw), type="static IEC"))

    def development(self):
        directory = RESULTS / "iec_development_v2_parsefix"
        p, rp = directory / "summary.json", directory / "examples.jsonl"
        if not p.exists():
            return
        self.source(p); self.source(rp)
        raw, saved = rows(rp), load(p)
        self.raw_rows += len(raw)
        self.eq(f"{rp}:unique IDs", len({r["id"] for r in raw}), len(raw))
        for name, vals in saved["sets"].items():
            sub = [r for r in raw if r["set"] == name]
            self.eq(f"{p}:{name}:n", vals["n"], len(sub))
            flags = {"llm": lambda r: r["candidate"]["llm_flagged"],
                     "rules": lambda r: bool(r["candidate"]["rules"]),
                     "combined": lambda r: r["candidate"]["flagged"],
                     "verifier": lambda r: r["verifier"]["flagged"],
                     "abstained": lambda r: r["candidate"]["abstained"]}
            for key, flag in flags.items():
                k = sum(bool(flag(r)) for r in sub)
                self.eq(f"{p}:{name}:{key}", vals[key], k)
                self.eq(f"{p}:{name}:{key}:ci", vals["wilson"][key], wilson(k, len(sub)))
            old = [r["old_flagged"] for r in sub if r["old_flagged"] is not None]
            self.eq(f"{p}:{name}:original n", vals["original_saved"]["n"], len(old))
            self.eq(f"{p}:{name}:original flags", vals["original_saved"]["flagged"], sum(old))
        for key in ("candidate", "verifier"):
            self.eq(f"{p}:failures:{key}", saved["failures"][key], sum(not r[key]["ok"] for r in raw))
        self.coverage.append(dict(file=str(p.relative_to(ROOT)), rows=len(raw), type="IEC development only"))

    def algebra(self):
        def visit(p, value, trail=""):
            if isinstance(value, dict):
                if all(k in value for k in ["precision", "recall", "f1"]):
                    a, b = value["precision"], value["recall"]
                    self.eq(f"{p.relative_to(ROOT)}:{trail}:F1 algebra", value["f1"], 2 * a * b / (a + b) if a + b else 0.0)
                for k, v in value.items(): visit(p, v, trail + "/" + k)
            elif isinstance(value, list):
                for i, v in enumerate(value): visit(p, v, trail + f"/{i}")
        for base in [RESULTS, RESULTS / "v2_final", RESULTS / "psbench_v2_verified"]:
            for p in sorted(base.glob("*.json")):
                if p.name.startswith(("claude-", "e6b_modeB_")): continue
                if p.stat().st_size == 0: continue  # e.g. an empty job-readiness marker, not a result
                self.source(p); visit(p, load(p))

    def report(self, out):
        out.mkdir(parents=True, exist_ok=True)
        saved = dict(created_at=datetime.now(timezone.utc).isoformat(), checks=self.checks,
                     raw_prediction_rows=self.raw_rows, coverage=self.coverage,
                     aggregate_only=self.aggregate_only, failures=self.failures, source_sha256=self.sources,
                     bootstrap_recomputed=self.do_bootstrap,
                     limits=["Human annotations are pending and not certified.",
                             "Raw-row totals count each audited file; overlapping experiments are not independent samples.",
                             "Legacy tables without raw predictions receive algebra checks only.",
                             "Document prose and citations require a separate source-by-source review."])
        (out / "audit.json").write_text(json.dumps(saved, indent=2) + "\n")
        md = ["# Numerical audit", "", f"{self.checks} checks; {len(self.failures)} mismatches.",
              f"Raw prediction rows examined across files: {self.raw_rows}.", "",
              "| Result file | Rows |", "|---|---|"]
        md += [f"| {r['file']} | {r['rows']} |" for r in self.coverage]
        md += ["", "## Mismatches", ""]
        md += [f"- `{f['where']}`: saved `{f['saved']}`, recomputed `{f['recomputed']}`." for f in self.failures] or ["None."]
        md += ["", "## Limits", "", *[f"- {s}" for s in saved["limits"]]]
        (out / "audit.md").write_text("\n".join(md) + "\n")
        print(json.dumps({k: saved[k] for k in ["checks", "raw_prediction_rows", "bootstrap_recomputed"]}))
        print(f"Mismatches: {len(self.failures)}; report: {out / 'audit.md'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bootstrap", action="store_true")
    ap.add_argument("--output", type=Path, default=RESULTS / "number_audit")
    args = ap.parse_args()
    audit = Audit(args.bootstrap)
    for base in [RESULTS, RESULTS / "v2_final", RESULTS / "psbench_v2_verified"]:
        if base.exists(): audit.standard(base)
    audit.grouped(); audit.e6b(); audit.pilot(); audit.development(); audit.algebra(); audit.report(args.output)
    if audit.failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
