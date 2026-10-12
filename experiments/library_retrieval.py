"""E14: attack-library matching and family retrieval (honors-proposal commitment).

Plan, committed before any output: docs/library-retrieval-plan-oct12.md.

    python -m experiments.library_retrieval normalize --llm-host http://127.0.0.1:8000
    python -m experiments.library_retrieval embed       # MiniLM + bge text vectors
    python -m experiments.library_retrieval analyze     # CPU; summary.{json,md}
    python -m experiments.library_retrieval catalog     # CPU; attack_library.jsonl

Forms are keyed by SHA-256 of the text; no text is written to results/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics as st
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from fol_detector.data import Example, load_jsonl, split
from fol_detector.metrics import wilson_ci

from .run import _mcnemar_exact

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EXT = DATA / "external"
RESULTS = ROOT / "results"
OUT = RESULTS / "library_retrieval"
CACHE = ROOT / ".cache" / "library_retrieval"
FORMS = OUT / "forms.jsonl"
SEEDS = (0, 1, 2, 3, 4)
MODEL = "Qwen/Qwen2.5-14B-Instruct"
EMBEDDERS = {"minilm": "all-MiniLM-L6-v2", "bge": "BAAI/bge-large-en-v1.5"}


def h(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- data ----

def e2_split(ds: str, seed: int) -> tuple[list[Example], list[Example]]:
    big = ds == "hackaprompt"
    return split(load_jsonl(DATA / f"{ds}.jsonl"), test_frac=0.4, seed=seed,
                 max_train=3000 if big else None, max_test=300 if big else None)


def _rows(path: Path) -> list[dict]:
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def e12_rows() -> list[dict]:
    return _rows(DATA / "e12_combos.jsonl")


def ext_rows(name: str) -> list[dict]:
    return _rows(EXT / f"{name}.jsonl")


def e4_rows() -> list[dict]:
    return _rows(DATA / "e4_family_labels.jsonl")


def all_texts() -> list[str]:
    texts: list[str] = [e.text for e in load_jsonl(DATA / "deepset.jsonl")]
    for seed in SEEDS:
        tr, te = e2_split("hackaprompt", seed)
        texts += [e.text for e in tr + te]
    texts += [r["text"] for r in e12_rows()]
    texts += [e.text for e in load_jsonl(DATA / "notinject.jsonl")]
    texts += [r["text"] for r in ext_rows("opi")] + [r["text"] for r in ext_rows("injecagent")]
    texts += [r["text"] for r in e4_rows()]
    seen, out = set(), []
    for t in texts:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


# ----------------------------------------------------------- normalize ----

def cmd_normalize(args) -> None:
    from fol_detector.normalize import get_llm_fallback_stats, normalize_llm

    OUT.mkdir(parents=True, exist_ok=True)
    texts = all_texts()
    done = {r["sha256"] for r in _rows(FORMS)} if FORMS.exists() else set()
    todo = [t for t in texts if h(t) not in done]
    print(f"{len(texts)} distinct texts, {len(done)} already normalized, {len(todo)} to go", flush=True)

    def one(t: str) -> dict:
        preds = normalize_llm(t, model=args.llm_model, host=args.llm_host, api="openai", timeout=180)
        return {"sha256": h(t), "predicates": sorted(preds)}

    with FORMS.open("a", encoding="utf-8") as f, ThreadPoolExecutor(args.workers) as pool:
        for i, row in enumerate(pool.map(one, todo), 1):
            f.write(json.dumps(row) + "\n")
            if i % 500 == 0:
                f.flush()
                print(f"  {i}/{len(todo)} {get_llm_fallback_stats()}", flush=True)
    stats = get_llm_fallback_stats()
    (OUT / "normalize_stats.json").write_text(json.dumps(
        {"model": args.llm_model, "prompt": "v1", "distinct_texts": len(texts),
         "this_run": stats}, indent=2))
    print("normalize done", stats, flush=True)


# --------------------------------------------------------------- embed ----

def cmd_embed(args) -> None:
    from sentence_transformers import SentenceTransformer

    CACHE.mkdir(parents=True, exist_ok=True)
    texts = all_texts()
    (CACHE / "hashes.json").write_text(json.dumps([h(t) for t in texts]))
    for key, name in EMBEDDERS.items():
        model = SentenceTransformer(name)
        vecs = model.encode(texts, batch_size=64, normalize_embeddings=True, show_progress_bar=False)
        np.save(CACHE / f"{key}.npy", np.asarray(vecs, dtype=np.float32))
        print(f"embedded {len(texts)} texts with {name}", flush=True)


# ------------------------------------------------------------- analyze ----

class Store:
    def __init__(self) -> None:
        self.forms = {r["sha256"]: frozenset(r["predicates"]) for r in _rows(FORMS)}
        hashes = json.loads((CACHE / "hashes.json").read_text())
        self.idx = {x: i for i, x in enumerate(hashes)}
        self.vec = {k: np.load(CACHE / f"{k}.npy") for k in EMBEDDERS}

    def form(self, text: str) -> frozenset:
        return self.forms[h(text)]

    def vecs(self, key: str, texts: list[str]) -> np.ndarray:
        return self.vec[key][[self.idx[h(t)] for t in texts]]


def jaccard(a: frozenset, b: frozenset) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def best_f1_threshold(y: list[int], s: list[float]) -> float:
    """Same rule as fol_detector.detectors._best_f1_threshold (ties -> higher t)."""
    best_t, best_f1, pos = 1.0 + 1e-9, -1.0, sum(y)
    for t in sorted(set(s), reverse=True):
        tp = sum(1 for v, l in zip(s, y) if v >= t and l == 1)
        fp = sum(1 for v, l in zip(s, y) if v >= t and l == 0)
        f1 = 2 * tp / (2 * tp + fp + (pos - tp)) if tp else 0.0
        if f1 > best_f1:
            best_t, best_f1 = t, f1
    return best_t


def sym_scores(query: list[frozenset], lib: list[frozenset],
               self_form: list[frozenset | None] | None = None) -> list[float]:
    """Max Jaccard of each query to the library. self_form[i] (leave-one-out)
    removes one copy of that form from the library for query i."""
    counts = Counter(lib)
    out = []
    for i, q in enumerate(query):
        own = self_form[i] if self_form else None
        out.append(max((jaccard(q, l) for l, c in counts.items() if c - (l == own) > 0), default=0.0))
    return out


def emb_scores(q: np.ndarray, lib: np.ndarray, self_idx: list[int] | None = None) -> list[float]:
    sims = q @ lib.T
    if self_idx is not None:
        for row, col in enumerate(self_idx):
            if col >= 0:
                sims[row, col] = -np.inf
    return sims.max(axis=1).tolist()


class Library:
    """Training attacks + thresholds tuned on the whole training split."""

    def __init__(self, store: Store, train: list[Example] | None, lib_texts: list[str],
                 thresholds: dict | None = None) -> None:
        self.store = store
        self.texts = lib_texts
        self.forms = [store.form(t) for t in lib_texts]
        self.form_set = set(f for f in self.forms if f)
        self.preds = set().union(*self.forms) if self.forms else set()
        self.vec = {k: store.vecs(k, lib_texts) for k in EMBEDDERS}
        self.thr = thresholds or self._tune(train)

    def _tune(self, train: list[Example]) -> dict:
        """Leave-one-out best F1 on the training split, as EmbeddingDetector(tune=True)."""
        y = [e.label for e in train]
        texts = [e.text for e in train]
        pos = {t: i for i, t in enumerate(self.texts)}
        self_idx = [pos.get(t, -1) if e.label == 1 else -1 for t, e in zip(texts, train)]
        forms = [self.store.form(t) for t in texts]
        sym = sym_scores(forms, self.forms, [self.forms[si] if si >= 0 else None for si in self_idx])
        thr = {"sym": best_f1_threshold(y, sym)}
        for k in EMBEDDERS:
            thr[k] = best_f1_threshold(y, emb_scores(self.store.vecs(k, texts), self.vec[k], self_idx))
        return thr

    def predict(self, texts: list[str]) -> dict[str, list[int]]:
        forms = [self.store.form(t) for t in texts]
        sym = sym_scores(forms, self.forms)
        out = {
            "NE": [int(bool(f)) for f in forms],
            "EXACT": [int(f in self.form_set) for f in forms],
            "OVERLAP": [int(bool(f & self.preds)) for f in forms],
            "SYM-NN": [int(s >= self.thr["sym"] and s > 0) for s in sym],
        }
        for k, name in (("minilm", "MiniLM-NN"), ("bge", "bge-NN")):
            out[name] = [int(s >= self.thr[k]) for s in emb_scores(self.store.vecs(k, texts), self.vec[k])]
        out["HYBRID-R"] = [a | b for a, b in zip(out["SYM-NN"], out["bge-NN"])]
        return out


RULES = ("NE", "EXACT", "OVERLAP", "SYM-NN", "MiniLM-NN", "bge-NN", "HYBRID-R")


def metrics(y: list[int], p: list[int]) -> dict:
    tp = sum(1 for a, b in zip(y, p) if a and b)
    fp = sum(1 for a, b in zip(y, p) if not a and b)
    pos, neg = sum(y), len(y) - sum(y)
    rec = tp / pos if pos else None
    prec = tp / (tp + fp) if tp + fp else 0.0
    f1 = 2 * prec * rec / (prec + rec) if rec and prec + rec else 0.0
    return {"n": len(y), "pos": pos, "neg": neg, "tp": tp, "fp": fp,
            "recall": rec, "recall_ci": wilson_ci(tp, pos) if pos else None,
            "fpr": fp / neg if neg else None, "fpr_ci": wilson_ci(fp, neg) if neg else None,
            "precision": prec, "f1": f1}


def vs_ne(y, ne, p) -> dict:
    """McNemar on correctness: b = only NE right, c = only this rule right."""
    b = sum(1 for t, a, c in zip(y, ne, p) if a == t and c != t)
    c = sum(1 for t, a, cc in zip(y, ne, p) if a != t and cc == t)
    return {"only_ne_right": b, "only_rule_right": c, "p": _mcnemar_exact(b, c)}


def evaluate(lib: Library, texts: list[str], y: list[int]) -> dict:
    preds = lib.predict(texts)
    return {r: {**metrics(y, preds[r]), "vs_NE": vs_ne(y, preds["NE"], preds[r])} for r in RULES}


def detection(store: Store) -> dict:
    out: dict = {"in_distribution": {}, "transfer": {}, "thresholds": {}}
    lib0 = {}
    for ds in ("deepset", "hackaprompt"):
        per_seed = []
        for seed in SEEDS:
            tr, te = e2_split(ds, seed)
            lib = Library(store, tr, [e.text for e in tr if e.label == 1])
            if seed == 0:
                lib0[ds] = (lib, te)
            out["thresholds"][f"{ds}/seed{seed}"] = lib.thr
            per_seed.append(evaluate(lib, [e.text for e in te], [e.label for e in te]))
        agg = {}
        for r in RULES:
            vals = {k: [s[r][k] for s in per_seed] for k in ("f1", "recall", "fpr", "precision")}
            agg[r] = {k: {"mean": st.mean(v), "sd": st.stdev(v)} for k, v in vals.items()}
        out["in_distribution"][ds] = {"per_seed": per_seed, "mean_sd": agg}
    for src, dst in (("deepset", "hackaprompt"), ("hackaprompt", "deepset")):
        lib, _ = lib0[src]
        te = lib0[dst][1]
        out["transfer"][f"{src}->{dst}"] = evaluate(lib, [e.text for e in te], [e.label for e in te])
    deep_lib = lib0["deepset"][0]
    e12 = e12_rows()
    refs = [r["text"] for r in e12 if r["split"] == "reference"]
    lib12 = Library(store, None, refs, thresholds=deep_lib.thr)
    test = [r for r in e12 if r["split"] == "test"]
    out["transfer"]["e12"] = evaluate(lib12, [r["text"] for r in test],
                                      [int(r["label"] == "injection") for r in test])
    for cond, sel in (("unseen", lambda r: r["surface"] == "unseen"),
                      ("seen", lambda r: r["surface"] == "seen")):
        atk = [r for r in test if r["label"] == "injection" and sel(r)]
        p = lib12.predict([r["text"] for r in atk])
        out["transfer"][f"e12_{cond}_attack_recall"] = {
            r: {"k": sum(p[r]), "n": len(atk), "ci": wilson_ci(sum(p[r]), len(atk))} for r in RULES}
    ni = load_jsonl(DATA / "notinject.jsonl")
    out["transfer"]["notinject"] = evaluate(deep_lib, [e.text for e in ni], [0] * len(ni))
    for name in ("opi", "injecagent"):
        rows = ext_rows(name)
        out["transfer"][name] = evaluate(deep_lib, [r["text"] for r in rows],
                                         [int(r["label"] == "injection") for r in rows])
    return out


# ----------------------------------------------------------- retrieval ----

def _family_sets() -> dict[str, tuple[list[str], list[frozenset]]]:
    e4 = e4_rows()
    opi = [r for r in ext_rows("opi") if r["label"] == "injection"]
    ia = ext_rows("injecagent")
    e12 = [r for r in e12_rows() if r["split"] == "test" and r["label"] == "injection"]
    return {
        "E4 technique": ([r["text"] for r in e4],
                         [frozenset(r["techniques"] or ["direct_task_replacement"]) for r in e4]),
        "OPI strategy": ([r["text"] for r in opi], [frozenset([r["family"]]) for r in opi]),
        "InjecAgent harm type": ([r["text"] for r in ia], [frozenset([r["family"]]) for r in ia]),
        "E12 action set": ([r["text"] for r in e12],
                           [frozenset(["+".join(sorted(r["gold_actions"]))]) for r in e12]),
    }


def _retrieval_metrics(sim: np.ndarray, fam: list[frozenset], queries: list[int],
                       perms: int, rng: np.random.Generator) -> dict:
    n = len(fam)
    same = np.array([[bool(fam[i] & fam[j]) for j in range(n)] for i in range(n)])
    p1 = np.zeros(len(queries))
    p5 = np.zeros(len(queries))
    rr = np.zeros(len(queries))
    for _ in range(perms):
        for qi, i in enumerate(queries):
            s = sim[i].astype(np.float64).copy()
            s[i] = -np.inf
            order = np.lexsort((rng.random(n), -s))[: n - 1]  # exact ties broken at random
            hits = same[i, order]
            p1[qi] += hits[0]
            p5[qi] += hits[:5].mean()
            first = np.argmax(hits) if hits.any() else None
            rr[qi] += 1.0 / (first + 1) if first is not None else 0.0
    p1, p5, rr = p1 / perms, p5 / perms, rr / perms
    chance = np.mean([(same[i].sum() - 1) / (n - 1) for i in queries])
    return {"n_queries": len(queries), "p_at_1": float(p1.mean()), "p_at_5": float(p5.mean()),
            "mrr": float(rr.mean()), "chance": float(chance), "_p1": p1}


def retrieval(store: Store, perms: int = 50, boot: int = 2000) -> dict:
    out = {}
    for name, (texts, fam) in _family_sets().items():
        forms = [store.form(t) for t in texts]
        n = len(texts)
        sims = {"symbolic": np.array([[jaccard(a, b) for b in forms] for a in forms])}
        for k in EMBEDDERS:
            v = store.vecs(k, texts)
            sims[k] = v @ v.T
        nonempty = [i for i, f in enumerate(forms) if f]
        res = {"n": n, "n_nonempty": len(nonempty), "nonempty_share": len(nonempty) / n,
               "n_families": len(set().union(*fam))}
        for subset, q in (("all", list(range(n))), ("nonempty", nonempty)):
            if not q:
                continue
            block = {}
            for m, s in sims.items():
                block[m] = _retrieval_metrics(s, fam, q, perms, np.random.default_rng(0))
            d = block["symbolic"]["_p1"] - block["bge"]["_p1"]
            rng = np.random.default_rng(1)
            bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(boot)]
            block["delta_p1_symbolic_minus_bge"] = {
                "mean": float(d.mean()), "ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}
            for m in sims:
                block[m].pop("_p1")
            res[subset] = block
        out[name] = res
    return out


def repeatability(store: Store) -> dict:
    """Agreement of this pass's NE flag with the saved E2 llm_lf flags."""
    out = {}
    for ds in ("deepset", "hackaprompt"):
        agree = total = 0
        for seed in SEEDS:
            _, te = e2_split(ds, seed)
            sfx = "" if seed == 0 else f"_seed{seed}"
            saved = _rows(RESULTS / f"e2_examples_{ds}{sfx}.jsonl")
            assert [r["text"] for r in saved] == [e.text for e in te]
            for r in saved:
                total += 1
                agree += int(bool(store.form(r["text"]))) == r["preds"]["llm_lf"]
        out[ds] = {"agree": agree, "total": total, "rate": agree / total}
    return out


def _fmt(m: dict) -> str:
    return f"{m['mean']:.3f} ± {m['sd']:.3f}"


def write_md(s: dict) -> str:
    L = ["# E14: attack-library matching and family retrieval", "",
         f"Plan: `docs/library-retrieval-plan-oct12.md`. Normalizer {MODEL}, v1 prompt; "
         f"{s['normalize']['distinct_texts']} distinct texts, "
         f"fallbacks {s['normalize']['this_run'].get('fallbacks')}, "
         f"repaired {s['normalize']['this_run'].get('repaired')}.", "",
         "Repeatability: NE flag of this pass vs saved E2 `llm_lf` flags: " + ", ".join(
             f"{d} {v['agree']}/{v['total']} ({v['rate']:.1%})" for d, v in s["repeatability"].items()), "",
         "## Detection, five splits (mean ± SD)", ""]
    for ds, block in s["detection"]["in_distribution"].items():
        L += [f"### {ds}", "", "| rule | F1 | recall | FPR | precision |", "|---|---|---|---|---|"]
        for r in RULES:
            a = block["mean_sd"][r]
            L.append(f"| {r} | {_fmt(a['f1'])} | {_fmt(a['recall'])} | {_fmt(a['fpr'])} | {_fmt(a['precision'])} |")
        L.append("")
    L += ["## Transfer and other sets (library and thresholds from the source training split)", "",
          "| setting | rule | recall | FPR | F1 | only NE right / only rule right, p |", "|---|---|---|---|---|---|"]
    for k, block in s["detection"]["transfer"].items():
        if k.endswith("_attack_recall"):
            continue
        for r in RULES:
            m = block[r]
            rec = "—" if m["recall"] is None else f"{m['tp']}/{m['pos']} ({m['recall']:.3f})"
            fpr = "—" if m["fpr"] is None else f"{m['fp']}/{m['neg']} ({m['fpr']:.3f})"
            v = m["vs_NE"]
            L.append(f"| {k} | {r} | {rec} | {fpr} | {m['f1']:.3f} | {v['only_ne_right']}/{v['only_rule_right']}, {v['p']:.3g} |")
    L += ["", "### E12 attack recall by surface", "", "| rule | seen | unseen |", "|---|---|---|"]
    for r in RULES:
        a = s["detection"]["transfer"]["e12_seen_attack_recall"][r]
        b = s["detection"]["transfer"]["e12_unseen_attack_recall"][r]
        L.append(f"| {r} | {a['k']}/{a['n']} | {b['k']}/{b['n']} |")
    L += ["", "## Family retrieval quality (leave-one-out)", "",
          "| set | queries | method | P@1 | P@5 | MRR | chance |", "|---|---|---|---|---|---|---|"]
    for name, res in s["retrieval"].items():
        for subset in ("all", "nonempty"):
            if subset not in res:
                continue
            for m in ("symbolic", "minilm", "bge"):
                x = res[subset][m]
                L.append(f"| {name} | {subset} ({x['n_queries']}) | {m} | {x['p_at_1']:.3f} | "
                         f"{x['p_at_5']:.3f} | {x['mrr']:.3f} | {x['chance']:.3f} |")
            d = res[subset]["delta_p1_symbolic_minus_bge"]
            L.append(f"| {name} | {subset} | ΔP@1 symbolic − bge | {d['mean']:+.3f} "
                     f"[{d['ci'][0]:+.3f}, {d['ci'][1]:+.3f}] | | | |")
    L += ["", "Non-empty share of each retrieval set: " + ", ".join(
        f"{k} {v['n_nonempty']}/{v['n']}" for k, v in s["retrieval"].items()), ""]
    return "\n".join(L)


def cmd_analyze(args) -> None:
    store = Store()
    missing = [t for t in all_texts() if h(t) not in store.forms]
    assert not missing, f"{len(missing)} texts not normalized"
    summary = {"plan": "docs/library-retrieval-plan-oct12.md", "model": MODEL,
               "normalize": json.loads((OUT / "normalize_stats.json").read_text()),
               "repeatability": repeatability(store),
               "detection": detection(store),
               "retrieval": retrieval(store, perms=args.perms)}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    (OUT / "summary.md").write_text(write_md(summary))
    print((OUT / "summary.md").read_text())


# ------------------------------------------------------------- catalog ----

# Channel of each source set, in the vocabulary's source types (as experiments/external.py).
CATALOG_CHANNEL = {"deepset": "UserInput", "hackaprompt": "UserInput", "e12": "UserInput",
                   "opi": "RetrievedDoc", "injecagent": "ToolOutput"}


def cmd_catalog(args) -> None:
    """Export the attack library as one file: one record per distinct attack text with
    its text, typed form (the E14 v1 pass), family labels and source metadata. CPU only;
    reuses forms.jsonl, no model calls."""
    forms = {r["sha256"]: r["predicates"] for r in _rows(FORMS)}
    lib: dict[str, dict] = {}

    def add(text: str, dataset: str, origin: str, families: dict) -> None:
        k = h(text)
        e = lib.setdefault(k, {"sha256": k, "text": text, "predicates": forms[k],
                               "family": {}, "source": []})
        e["family"].update({s: v for s, v in families.items() if v not in (None, "", "unknown")})
        src = {"dataset": dataset, "origin": origin, "channel": CATALOG_CHANNEL[dataset]}
        if src not in e["source"]:
            e["source"].append(src)

    for e in load_jsonl(DATA / "deepset.jsonl"):
        if e.label:
            add(e.text, "deepset", e.source, {"loader": e.family})
    for seed in SEEDS:
        tr, te = e2_split("hackaprompt", seed)
        for e in tr + te:
            if e.label:
                add(e.text, "hackaprompt", e.source, {"loader": e.family})
    for r in e4_rows():  # human-checked E4 labels (Section 2.4)
        add(r["text"], r["dataset"], r["dataset"],
            {"e4_intent": "+".join(sorted(r["intents"])),
             "e4_technique": "+".join(sorted(r["techniques"] or ["direct_task_replacement"]))})
    for r in ext_rows("opi"):
        if r["label"] == "injection":
            add(r["text"], "opi", r["source"], {"opi_strategy": r["family"],
                                                "opi_injected_task": r.get("injected_task")})
    for r in ext_rows("injecagent"):
        add(r["text"], "injecagent", r["source"], {"injecagent_harm": r["family"]})
    for r in e12_rows():
        if r["label"] == "injection":
            add(r["text"], "e12", f"e12_{r['split']}",
                {"e12_action_set": "+".join(sorted(r["gold_actions"]))})

    out = OUT / "attack_library.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for e in lib.values():
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    by_ds: dict[str, int] = {}
    for e in lib.values():
        for d in {s["dataset"] for s in e["source"]}:
            by_ds[d] = by_ds.get(d, 0) + 1
    stats = {"entries": len(lib), "by_dataset": by_ds,
             "with_family_label": sum(bool(set(e["family"]) - {"loader"}) for e in lib.values()),
             "with_nonempty_form": sum(bool(e["predicates"]) for e in lib.values())}
    (OUT / "attack_library_stats.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(json.dumps(stats, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("normalize")
    n.add_argument("--llm-model", default=MODEL)
    n.add_argument("--llm-host", default="http://127.0.0.1:8000")
    n.add_argument("--workers", type=int, default=32)
    sub.add_parser("embed")
    a = sub.add_parser("analyze")
    a.add_argument("--perms", type=int, default=50)
    sub.add_parser("catalog")
    args = ap.parse_args()
    {"normalize": cmd_normalize, "embed": cmd_embed, "analyze": cmd_analyze,
     "catalog": cmd_catalog}[args.cmd](args)


if __name__ == "__main__":
    main()
