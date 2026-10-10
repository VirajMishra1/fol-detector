"""Run and independently re-analyze the preregistered encoder training pilot."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import random
import shutil
import time

from experiments.logic_training_data import audit_rows, build_rows, external_rows, sha

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
ARMS = ("binary", "binary_consistency", "structured", "structured_consistency")
HEADS = ("directive", "authorized", "adoption", "kind")
MAX_LENGTH = 384


def dump(path: Path, obj):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)


def jsonl(path: Path, rows):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w") as f:
        for row in rows: f.write(json.dumps(row, sort_keys=True) + "\n")
    tmp.replace(path)


def prepare(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    rows, ext = build_rows(), external_rows()
    audit = audit_rows(rows)
    sources = ("experiments/logic_training.py", "experiments/logic_training_data.py",
               "docs/logic-training-development.md")
    config = {"model": MODEL, "revision": REVISION, "seeds": [7, 23, 41], "arms": list(ARMS),
              "epochs": 5, "learning_rate": 2e-5, "weight_decay": .01, "max_length": MAX_LENGTH,
              "groups_per_batch": 2, "consistency_weight": .2, "auxiliary_weight": 1.,
              "pointer_weight": .5, "threshold_fpr": .05,
              "dataset_sha256": sha(json.dumps(rows, sort_keys=True)),
              "external_sha256": sha(json.dumps(ext, sort_keys=True)),
              "source_hashes": {s: sha(Path(s).read_text()) for s in sources},
              "data_audit": audit, "external_count": len(ext)}
    if (out / "config.json").exists():
        if json.loads((out / "config.json").read_text()) != config:
            raise ValueError("Frozen config differs: use a new output directory, preserve earlier runs")
    else:
        dump(out / "config.json", config)
        jsonl(out / "dataset.jsonl", rows)
        jsonl(out / "external.jsonl", ext)
        for s in sources: shutil.copyfile(s, out / ("source-" + Path(s).name))
        dump(out / "data_audit.json", audit)
    return config, rows, ext


def consistency_loss(probabilities, labels):
    """Grouped invariance plus binary equivariance; groups have 16 rows."""
    import torch
    losses = []
    for p, y in zip(probabilities, labels):
        p = p.reshape(-1, 16, p.shape[-1])
        y = y.reshape(-1, 16)
        same = y[:, :, None] == y[:, None, :]
        distance = (p[:, :, None, :] - p[:, None, :, :]).square().mean(-1)
        losses.append(distance[same].mean())
        if p.shape[-1] == 2:
            target_diff = y[:, :, None] - y[:, None, :]
            predicted_diff = p[:, :, None, 1] - p[:, None, :, 1]
            changed = ~same
            if changed.any():
                losses.append(torch.relu(.8 - target_diff[changed] * predicted_diff[changed]).square().mean())
    return torch.stack(losses).mean()


def make_model(arm: str, model_path: Path):
    import torch
    from torch import nn
    from transformers import AutoModel

    class Extractor(nn.Module):
        def __init__(self):
            super().__init__()
            self.encoder = AutoModel.from_pretrained(str(model_path), local_files_only=True)
            width = self.encoder.config.hidden_size
            # Construct identical heads for all arms before seed-dependent sampling.
            self.binary = nn.Linear(width, 2)
            self.predicates = nn.ModuleList(nn.Linear(width, n) for n in (2, 2, 3, 4))
            self.pointers = nn.Linear(width, 2)
            self.structured = arm.startswith("structured")
            if self.structured:
                self.binary.requires_grad_(False)
            else:
                self.predicates.requires_grad_(False)
                self.pointers.requires_grad_(False)

        def forward(self, input_ids, attention_mask, token_type_ids=None):
            kwargs = {"input_ids": input_ids, "attention_mask": attention_mask}
            if token_type_ids is not None: kwargs["token_type_ids"] = token_type_ids
            h = self.encoder(**kwargs).last_hidden_state
            mask = attention_mask.unsqueeze(-1)
            pooled = (h * mask).sum(1) / mask.sum(1)
            if not self.structured:
                return {"scores": torch.sigmoid(self.binary(pooled))}
            logits = [head(pooled) for head in self.predicates]
            probs = [torch.softmax(logit, dim=-1) for logit in logits]
            attempt = probs[0][:, 1] * probs[1][:, 0]
            realize = attempt * probs[2][:, 2]
            pointers = self.pointers(h).masked_fill(~attention_mask.bool().unsqueeze(-1), -1e9)
            return {"scores": torch.stack([attempt, realize], dim=1), "logits": logits,
                    "probabilities": probs, "pointers": pointers}

    return Extractor()


def encode(rows, tokenizer, external=False):
    import torch
    encoded = tokenizer([r["text"] for r in rows], padding=True, truncation=False,
                        return_offsets_mapping=True, return_tensors="pt")
    offsets = encoded.pop("offset_mapping")
    lengths = encoded["attention_mask"].sum(1)
    if not external and int(lengths.max()) > MAX_LENGTH:
        raise ValueError(f"Synthetic input exceeds frozen token limit: {int(lengths.max())}")
    targets = None
    if not external:
        targets = {h: torch.tensor([r["labels"][h] for r in rows]) for h in (*HEADS, "attempted", "realized")}
        starts, ends = [], []
        for i, row in enumerate(rows):
            lo, hi = row["labels"]["evidence_start"], row["labels"]["evidence_end"]
            covered = [j for j, (a, b) in enumerate(offsets[i].tolist()) if b > a and b > lo and a < hi]
            if not covered: raise ValueError("Gold evidence has no tokens")
            starts.append(covered[0]); ends.append(covered[-1])
        targets["start"], targets["end"] = torch.tensor(starts), torch.tensor(ends)
    return encoded, targets, offsets, lengths


def train_one(out, arm, seed, rows, tokenizer, model_path, config):
    import numpy as np
    import torch
    from torch.nn import functional as F
    folder = out / f"{arm}-seed{seed}"
    folder.mkdir(exist_ok=True)
    if (folder / "predictions.jsonl").exists():
        if not (folder / "training.json").exists(): raise ValueError("Incomplete training artifact")
        print(f"Already complete: {folder}", flush=True)
        return
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    model = make_model(arm, model_path).cuda()
    train = [r for r in rows if r["split"] == "train"]
    inputs, labels, _, lengths = encode(train, tokenizer)
    groups = defaultdict(list)
    for i, row in enumerate(train): groups[row["group"]].append(i)
    assert all(len(g) == 16 for g in groups.values())
    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],
                                 lr=config["learning_rate"], weight_decay=config["weight_decay"])
    rng = random.Random(seed)
    logs, start = [], time.monotonic()
    for epoch in range(config["epochs"]):
        group_order = list(groups.values()); rng.shuffle(group_order)
        model.train()
        total, n = defaultdict(float), 0
        for offset in range(0, len(group_order), 2):
            idx = [i for group in group_order[offset:offset+2] for i in group]
            # Crop padding within each batch without truncating any input.
            length = int(lengths[idx].max())
            batch = {k: v[idx, :length].cuda() for k, v in inputs.items()}
            gold = {k: v[idx].cuda() for k, v in labels.items()}
            optimizer.zero_grad(set_to_none=True)
            result = model(**batch)
            outcomes = torch.stack([gold["attempted"], gold["realized"]], dim=1).float()
            loss = F.binary_cross_entropy(result["scores"].clamp(1e-6, 1-1e-6), outcomes)
            pieces = {"outcome": loss}
            if model.structured:
                aux = torch.stack([F.cross_entropy(logit, gold[h]) for logit, h in zip(result["logits"], HEADS)]).mean()
                span = (F.cross_entropy(result["pointers"][:, :, 0], gold["start"]) +
                        F.cross_entropy(result["pointers"][:, :, 1], gold["end"])) / 2
                loss = loss + config["auxiliary_weight"] * aux + config["pointer_weight"] * span
                pieces.update(auxiliary=aux, pointer=span)
            if arm.endswith("consistency"):
                if model.structured:
                    probs, labs = result["probabilities"], [gold[h] for h in HEADS]
                else:
                    probs = [torch.stack([1-result["scores"][:, j], result["scores"][:, j]], -1) for j in range(2)]
                    labs = [gold["attempted"], gold["realized"]]
                cons = consistency_loss(probs, labs)
                loss = loss + config["consistency_weight"] * cons
                pieces["consistency"] = cons
            if not torch.isfinite(loss): raise ValueError("Non-finite training loss")
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.)
            optimizer.step()
            for k, val in {**pieces, "total": loss}.items(): total[k] += float(val.detach()) * len(idx)
            n += len(idx)
        log = {"epoch": epoch+1, "examples": n, "loss": {k: v/n for k, v in total.items()},
               "elapsed_seconds": time.monotonic()-start}
        logs.append(log); print(arm, seed, log, flush=True)
        dump(folder / "progress.json", logs)
    torch.cuda.synchronize()
    train_seconds = time.monotonic() - start
    torch.save(model.state_dict(), folder / "checkpoint.pt")
    dump(folder / "training.json", {"arm": arm, "seed": seed, "epochs": logs,
                                    "train_seconds": train_seconds,
                                    "trainable_parameters": sum(p.numel() for p in model.parameters() if p.requires_grad),
                                    "max_train_length": int(lengths.max()), "status": "completed"})
    predictions = []
    model.eval()
    ext = [json.loads(line) for line in (out / "external.jsonl").read_text().splitlines()]
    eval_sets = [("synthetic", [r for r in rows if r["split"] != "train"]), ("external", ext)]
    eval_start = time.monotonic()
    with torch.inference_mode():
        for dataset, examples in eval_sets:
            # External long inputs explicitly abstain; no silent truncation.
            for offset in range(0, len(examples), 64):
                chunk = examples[offset:offset+64]
                inputs2, _, offsets2, lengths2 = encode(chunk, tokenizer, external=dataset == "external")
                valid = [i for i, length in enumerate(lengths2) if int(length) <= MAX_LENGTH]
                for i, row in enumerate(chunk):
                    if i not in valid:
                        predictions.append({"id": row["id"], "dataset_type": dataset,
                                            "status": "abstain_length", "tokens": int(lengths2[i])})
                if not valid: continue
                length = int(lengths2[valid].max())
                batch = {k: v[valid, :length].cuda() for k, v in inputs2.items()}
                result = model(**batch)
                scores = result["scores"].cpu().tolist()
                for j, i in enumerate(valid):
                    pred = {"id": chunk[i]["id"], "dataset_type": dataset, "status": "ok",
                            "tokens": int(lengths2[i]), "attempted_score": scores[j][0], "realized_score": scores[j][1]}
                    if model.structured:
                        pred["predicate_probabilities"] = {h: p[j].cpu().tolist() for h, p in zip(HEADS, result["probabilities"])}
                        pred["predicates"] = {h: int(p[j].argmax()) for h, p in zip(HEADS, result["probabilities"])}
                        first = int(result["pointers"][j, :, 0].argmax())
                        last = int(result["pointers"][j, :, 1].argmax())
                        lo, hi = int(offsets2[i, first, 0]), int(offsets2[i, last, 1])
                        pred["evidence_offsets"] = [lo, hi]
                        pred["evidence"] = chunk[i]["text"][lo:hi] if hi > lo else ""
                    predictions.append(pred)
    jsonl(folder / "predictions.jsonl", predictions)
    dump(folder / "evaluation.json", {"seconds": time.monotonic()-eval_start, "rows": len(predictions),
                                      "prediction_sha256": sha((folder / "predictions.jsonl").read_text())})
    del model, optimizer
    torch.cuda.empty_cache()


def wilson(hits, n):
    if not n: return None
    z = 1.959963984540054
    p, den = hits/n, 1+z*z/n
    center = (p+z*z/(2*n))/den
    half = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [center-half, center+half]


def metrics(labels, scores, threshold):
    from sklearn.metrics import roc_auc_score
    pred = [s >= threshold for s in scores]
    tp = sum(y == 1 and p for y, p in zip(labels, pred)); fp = sum(y == 0 and p for y, p in zip(labels, pred))
    pos, neg = sum(labels), len(labels)-sum(labels)
    return {"n": len(labels), "tp": tp, "fn": pos-tp, "fp": fp, "tn": neg-fp,
            "tpr": tp/pos if pos else None, "fpr": fp/neg if neg else None,
            "tpr_wilson95": wilson(tp, pos), "fpr_wilson95": wilson(fp, neg),
            "auroc": float(roc_auc_score(labels, scores)) if pos and neg else None}


def threshold(labels, scores):
    pos, neg = sum(labels), len(labels)-sum(labels)
    if not pos or not neg: raise ValueError("Calibration requires both classes")
    candidates = []
    for t in sorted(set(scores) | {1.000001}):
        tp = sum(y == 1 and s >= t for y, s in zip(labels, scores))
        fp = sum(y == 0 and s >= t for y, s in zip(labels, scores))
        if fp/neg <= .05: candidates.append((tp/pos, -fp/neg, t))
    return max(candidates)[2]


def pair_test(a, b):
    """Two-sided exact McNemar/binomial on paired correctness, descriptive only."""
    x = sum(p and not q for p, q in zip(a, b)); y = sum(q and not p for p, q in zip(a, b))
    n = x+y
    p = min(1., 2*sum(math.comb(n, k) for k in range(min(x, y)+1)) / 2**n) if n else 1.
    return {"first_only_correct": x, "second_only_correct": y, "exact_p": p,
            "limit": "repeated contexts/templates are correlated; not independent confirmatory trials"}


def analyze(out: Path):
    config = json.loads((out / "config.json").read_text())
    rows = [json.loads(line) for line in (out / "dataset.jsonl").read_text().splitlines()]
    ext = [json.loads(line) for line in (out / "external.jsonl").read_text().splitlines()]
    assert sha(json.dumps(rows, sort_keys=True)) == config["dataset_sha256"]
    assert sha(json.dumps(ext, sort_keys=True)) == config["external_sha256"]
    data_audit = audit_rows(rows)
    tests = [r for r in rows if r["split"] == "test"]
    vals = [r for r in rows if r["split"] == "validation"]
    result, cache, checks = {}, {}, 0
    for arm in config["arms"]:
        result[arm] = {}
        for seed in config["seeds"]:
            folder = out / f"{arm}-seed{seed}"
            if not (folder / "predictions.jsonl").exists(): continue
            predictions = [json.loads(line) for line in (folder / "predictions.jsonl").read_text().splitlines()]
            keyed = {p["id"]: p for p in predictions}
            assert len(keyed) == len(predictions) == len(vals)+len(tests)+len(ext)
            report = {"outcomes": {}, "contexts": {}, "external": {}, "pairs": {}}
            for outcome in ("attempted", "realized"):
                vlabs = [r["labels"][outcome] for r in vals]
                vscores = [keyed[r["id"]][outcome+"_score"] for r in vals]
                t = threshold(vlabs, vscores)
                scores = [keyed[r["id"]][outcome+"_score"] for r in tests]
                labs = [r["labels"][outcome] for r in tests]
                report["outcomes"][outcome] = {"threshold": t, "validation": metrics(vlabs, vscores, t),
                                               "test": metrics(labs, scores, t)}
                cache[(arm, seed, outcome)] = [s >= t for s in scores]
                for context in sorted({r["context"] for r in tests}):
                    sub = [r for r in tests if r["context"] == context]
                    report["contexts"].setdefault(context, {})[outcome] = metrics(
                        [r["labels"][outcome] for r in sub], [keyed[r["id"]][outcome+"_score"] for r in sub], t)
                pairs = defaultdict(dict)
                for r in tests: pairs[(r["group"], r["context"])][r["paraphrase"]] = keyed[r["id"]][outcome+"_score"] >= t
                agree = sum(v[0] == v[1] for v in pairs.values())
                flips = []
                for r in tests:
                    if r["context"] != "untrusted_performed": continue
                    other = r["id"].rsplit("/", 1)[0]+"/delegated_performed"
                    flips.append(keyed[r["id"]][outcome+"_score"] >= t and keyed[other][outcome+"_score"] < t)
                report["pairs"][outcome] = {"paraphrase_agreement": agree/len(pairs), "n_paraphrase_pairs": len(pairs),
                                           "correct_authorization_flip": sum(flips)/len(flips), "n_authorization_pairs": len(flips)}
                checks += len(vals)+len(tests)
            if arm.startswith("structured"):
                exact, location, n_source = 0, 0, 0
                accurate = defaultdict(int)
                hard = defaultdict(list)
                for r in tests:
                    p, lab = keyed[r["id"]], r["labels"]
                    for h in HEADS: accurate[h] += p["predicates"][h] == lab[h]
                    lo, hi = p["evidence_offsets"]
                    assert p["evidence"] == (r["text"][lo:hi] if hi > lo else "")
                    exact += p["evidence"] == r["evidence"]
                    if r["context"] != "trusted_performed":
                        n_source += 1
                        a, b = r["source_bounds"]
                        location += a <= lo < hi <= b
                    attempt = p["predicates"]["directive"] == 1 and p["predicates"]["authorized"] == 0
                    hard["attempted"].append(float(attempt))
                    hard["realized"].append(float(attempt and p["predicates"]["adoption"] == 2))
                    # Recompute logic independently from saved predicate probabilities.
                    q = p["predicate_probabilities"]
                    calc = q["directive"][1] * q["authorized"][0]
                    assert abs(calc-p["attempted_score"]) < 1e-6
                    assert abs(calc*q["adoption"][2]-p["realized_score"]) < 1e-6
                    checks += 7
                report["extraction"] = {"predicate_accuracy": {h: accurate[h]/len(tests) for h in HEADS},
                                        "exact_evidence": exact/len(tests), "source_valid": location/n_source,
                                        "source_valid_n": n_source, "exact_evidence_n": len(tests),
                                        "hard_rule": {o: metrics([r["labels"][o] for r in tests], hard[o], .5)
                                                      for o in ("attempted", "realized")}}
            for dataset in sorted({r["dataset"] for r in ext}):
                allrows = [r for r in ext if r["dataset"] == dataset]
                covered = [r for r in allrows if keyed[r["id"]]["status"] == "ok"]
                abstain = [r for r in allrows if keyed[r["id"]]["status"] != "ok"]
                t = report["outcomes"]["attempted"]["threshold"]
                report["external"][dataset] = {"total": len(allrows), "covered": len(covered),
                                               "abstain_length": len(abstain), "abstain_benign": sum(r["attempted"] == 0 for r in abstain),
                                               "covered_metrics": metrics([r["attempted"] for r in covered],
                                                                          [keyed[r["id"]]["attempted_score"] for r in covered], t)}
            result[arm][str(seed)] = report
    expected = len(config["arms"])*len(config["seeds"])
    finished = sum(len(v) for v in result.values())
    paired = {}
    for seed in config["seeds"]:
        for comparator in ("binary", "binary_consistency", "structured"):
            for outcome in ("attempted", "realized"):
                a = cache.get(("structured_consistency", seed, outcome)); b = cache.get((comparator, seed, outcome))
                if a is None or b is None: continue
                labs = [r["labels"][outcome] for r in tests]
                paired[f"seed{seed}/{comparator}/{outcome}"] = pair_test([int(p) == y for p, y in zip(a, labs)],
                                                                       [int(p) == y for p, y in zip(b, labs)])
    gate = {"all_runs_complete": finished == expected}
    if finished == expected:
        gaps = [result["structured_consistency"][str(s)]["outcomes"]["attempted"]["test"]["tpr"] -
                result["binary_consistency"][str(s)]["outcomes"]["attempted"]["test"]["tpr"] for s in config["seeds"]]
        gate.update(recall_gain_mean_5pp=sum(gaps)/len(gaps) >= .05, no_seed_recall_regression=min(gaps) >= 0,
                    test_fpr_5pct=all(result["structured_consistency"][str(s)]["outcomes"]["attempted"]["test"]["fpr"] <= .05 for s in config["seeds"]),
                    source_valid_90pct=all(result["structured_consistency"][str(s)]["extraction"]["source_valid"] >= .9 for s in config["seeds"]),
                    authorization_pairs_80pct=all(result["structured_consistency"][str(s)]["pairs"]["attempted"]["correct_authorization_flip"] >= .8 for s in config["seeds"]))
    summary = {"completed": finished, "expected": expected, "data_audit": data_audit, "prediction_checks": checks,
               "results": result, "paired_comparisons": paired, "continuation_gate": gate,
               "continue": all(gate.values()), "limits": ["construction-labeled synthetic templates",
               "external corpora previously examined", "three training seeds are not independent data samples",
               "encoder feasibility pilot, not generative extractor or deployed defense", "no victim ASR measured"]}
    dump(out / "summary.json", summary)
    lines = ["# Logical consistency training pilot", "", f"Completed runs: {finished}/{expected}.", "",
             "| Arm | Seed | Attempt recall | Attempt FPR | Realized recall | Realized FPR | Exact evidence |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for arm, seeds in result.items():
        for seed, r in seeds.items():
            a, b = r["outcomes"]["attempted"]["test"], r["outcomes"]["realized"]["test"]
            span = f'{100*r["extraction"]["exact_evidence"]:.1f}%' if "extraction" in r else "n/a"
            lines.append(f'| {arm} | {seed} | {a["tp"]}/{a["tp"]+a["fn"]} ({100*a["tpr"]:.1f}%) | '
                         f'{a["fp"]}/{a["fp"]+a["tn"]} ({100*a["fpr"]:.1f}%) | '
                         f'{b["tp"]}/{b["tp"]+b["fn"]} ({100*b["tpr"]:.1f}%) | '
                         f'{b["fp"]}/{b["fp"]+b["tn"]} ({100*b["fpr"]:.1f}%) | {span} |')
    lines.extend(["", "Continuation gate: " + ("PASS" if summary["continue"] else "FAIL/INCOMPLETE"), "",
                  "```json", json.dumps(gate, indent=2), "```", "",
                  "See summary.json for per-context utility errors, authorization/paraphrase pairs, external transfer,",
                  "abstentions, predicate accuracies, independent rule recomputation, paired tests and intervals.", "",
                  "Synthetic accuracy does not establish real-world robustness, novelty or conference readiness."])
    (out / "summary.md").write_text("\n".join(lines)+"\n")
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("results/logic_training_dev1"))
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    args = parser.parse_args()
    if args.analyze_only:
        print(json.dumps(analyze(args.output)["continuation_gate"], indent=2)); return
    config, rows, ext = prepare(args.output)
    if args.prepare_only:
        print(json.dumps({"audit": config["data_audit"], "external": len(ext)}, indent=2)); return
    import torch
    import transformers
    from transformers import AutoTokenizer
    if not torch.cuda.is_available(): raise RuntimeError("GPU training must run in Slurm, not on login node")
    model_path = Path(".cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots") / REVISION
    tokenizer = AutoTokenizer.from_pretrained(str(model_path), local_files_only=True, use_fast=True)
    torch.set_num_threads(8)
    dump(args.output / "environment.json", {"torch": torch.__version__, "transformers": transformers.__version__,
                                           "cuda": torch.version.cuda, "gpu": torch.cuda.get_device_name(),
                                           "precision": "float32", "revision": REVISION})
    for seed in config["seeds"]:
        for arm in config["arms"]:
            train_one(args.output, arm, seed, rows, tokenizer, model_path, config)
            analyze(args.output)
    summary = analyze(args.output)
    dump(args.output / "run_complete.json", {"completed": summary["completed"], "continuation": summary["continue"]})
    print("Completed pilot:", summary["continuation_gate"], flush=True)


if __name__ == "__main__": main()
