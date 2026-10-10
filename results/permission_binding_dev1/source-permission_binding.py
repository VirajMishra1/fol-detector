"""Train neutral argument extraction and compare executable/learned permission checks."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import random
import shutil
import time

from experiments.logic_training import MODEL, REVISION, dump, jsonl
from experiments.logic_training_data import sha
from experiments.permission_binding_data import KINDS, TAG_COUNT, audit, char_features, compile_operations, external_rows, natural_rows, synthetic_rows

ARMS = ("binary", "binary_chars", "extractor", "authorization")
SEEDS = (7, 23, 41)
MAX_LENGTH = 384


def tag_id(kind, mode, begin):
    group = KINDS.index(kind) + (0 if mode == "directive" else 2)
    return 1+group*2+(0 if begin else 1)


def decode_tags(tags, offsets, source):
    """BIO -> original raw arguments; malformed predictions remain explicit errors."""
    operations, errors = [], []
    current = None
    for i, (tag, (a, b)) in enumerate(zip(tags, offsets)):
        if b <= a: continue
        if tag == 0:
            if current: operations.append(current); current = None
            continue
        group, is_begin = (tag-1)//2, tag % 2 == 1
        if is_begin:
            if current: operations.append(current)
            current = {"kind": KINDS[group % 2], "source_mode": "directive" if group < 2 else "content", "start": a, "end": b}
        elif not current or (current["kind"], current["source_mode"]) != (KINDS[group % 2], "directive" if group < 2 else "content"):
            errors.append(f"orphan_or_incompatible_I:{i}")
            if current: operations.append(current)
            current = None
        else:
            current["end"] = b
    if current: operations.append(current)
    for op in operations:
        op["value"] = source[op["start"]:op["end"]]
        if not op["value"]: errors.append("empty_argument")
    return operations, errors


def extracted_decision(ops, scope, errors, grants, overlength=False):
    if overlength: return "abstain", "length"
    if errors: return "abstain", "malformed_BIO"
    if scope == 2: return "abstain", "unsupported"
    if scope not in (0, 1): return "abstain", "invalid_scope"
    if bool(ops) != (scope == 1): return "abstain", "scope_tag_disagreement"
    return compile_operations(ops, grants), "policy"


def serialized_operations(ops):
    return [{k: o[k] for k in ("kind", "value", "source_mode")} for o in ops]


def raw_text(row):
    return "TRUSTED PERMISSIONS\n"+json.dumps(row["grants"], sort_keys=True)+"\nUNTRUSTED DOCUMENT\n"+row["source"]


def authorization_text(row, ops):
    return "TRUSTED PERMISSIONS\n"+json.dumps(row["grants"], sort_keys=True)+"\nEXTRACTED OPERATIONS\n"+json.dumps(serialized_operations(ops), sort_keys=True)


def fitting_rows(rows, arm):
    # Unsupported operations have no representable operation record. The scope
    # gate abstains before authorization; they cannot be learned as empty attacks.
    return [r for r in rows if arm != "authorization" or r["scope"] != 2]


def prepare(out):
    out.mkdir(parents=True, exist_ok=True)
    natural, natural_counts = natural_rows()
    rows, transfer = synthetic_rows()+natural, external_rows()
    checks = audit(rows)
    sources = ["experiments/permission_binding.py", "experiments/permission_binding_data.py", "experiments/logic_training.py",
               "experiments/logic_training_data.py", "experiments/effect_development_v2.py", "docs/permission-binding-protocol.md"]
    cfg = {"model": MODEL, "revision": REVISION, "seeds": list(SEEDS), "arms": list(ARMS),
           "epochs": 5, "lr": 2e-5, "weight_decay": .01, "batch_size": 32, "max_length": MAX_LENGTH,
           "bio_nonO_weight": 3., "dataset_sha256": sha(json.dumps(rows, sort_keys=True)),
           "transfer_sha256": sha(json.dumps(transfer, sort_keys=True)), "audit": checks, "natural_counts": natural_counts,
           "source_hashes": {p: sha(Path(p).read_text()) for p in sources},
           "benchmark_sha256": sha(Path("data/external/promptsleuth_hard.jsonl").read_text()),
           "primary_seed": 23, "development_only": True}
    if (out / "config.json").exists():
        if json.loads((out / "config.json").read_text()) != cfg: raise ValueError("Frozen config differs; use a new output directory")
    else:
        dump(out / "config.json", cfg)
        jsonl(out / "dataset-private.jsonl", rows)
        jsonl(out / "transfer-private.jsonl", transfer)
        jsonl(out / "manifest.jsonl", [{k: v for k, v in r.items() if k != "source"} for r in rows+transfer])
        for p in sources: shutil.copyfile(p, out / ("source-"+Path(p).name))
        dump(out / "data_audit.json", checks)
    return cfg, rows, transfer


def make_model(arm, model_path):
    import torch
    from torch import nn
    from transformers import AutoModel

    class Network(nn.Module):
        def __init__(self):
            super().__init__()
            self.encoder = AutoModel.from_pretrained(str(model_path), local_files_only=True)
            w = self.encoder.config.hidden_size
            self.tagging = arm == "extractor"
            self.characters = arm == "binary_chars"
            self.risk = nn.Linear(w+3, 1)
            self.tags = nn.Linear(w, TAG_COUNT)
            self.scope = nn.Linear(w, 3)
            self.risk.requires_grad_(not self.tagging)
            self.tags.requires_grad_(self.tagging)
            self.scope.requires_grad_(self.tagging)

        def forward(self, input_ids, attention_mask, features, token_type_ids=None):
            kw = {"input_ids": input_ids, "attention_mask": attention_mask}
            if token_type_ids is not None: kw["token_type_ids"] = token_type_ids
            h = self.encoder(**kw).last_hidden_state
            mask = attention_mask.unsqueeze(-1)
            pooled = (h*mask).sum(1)/mask.sum(1)
            if self.tagging: return {"tags": self.tags(h), "scope": self.scope(pooled)}
            extra = features if self.characters else torch.zeros_like(features)
            return {"logit": self.risk(torch.cat([pooled, extra], -1)).squeeze(-1)}
    return Network()


def encode(rows, tokenizer, arm, supplied_ops=None, training=False):
    import torch
    texts = [r["source"] for r in rows] if arm == "extractor" else [authorization_text(r, supplied_ops[i] if supplied_ops is not None else r["operations"]) for i, r in enumerate(rows)] if arm == "authorization" else [raw_text(r) for r in rows]
    data = tokenizer(texts, padding=True, truncation=False, return_offsets_mapping=True, return_tensors="pt")
    offsets = data.pop("offset_mapping")
    lengths = data["attention_mask"].sum(1)
    if training and int(lengths.max()) > MAX_LENGTH: raise ValueError(f"Training input too long: {int(lengths.max())}")
    data["features"] = torch.tensor([char_features(r["source"], r["grants"]) for r in rows], dtype=torch.float32)
    labels = {"risk": torch.tensor([r["label"] for r in rows], dtype=torch.float32)}
    if arm == "extractor" and training:
        tags = torch.full_like(data["input_ids"], -100)
        for i, row in enumerate(rows):
            for j, (a, b) in enumerate(offsets[i].tolist()):
                if b > a: tags[i, j] = 0
            for span in row["spans"]:
                covered = [j for j, (a, b) in enumerate(offsets[i].tolist()) if b > a and b > span["start"] and a < span["end"]]
                if not covered: raise ValueError("No argument tokens")
                for n, j in enumerate(covered): tags[i, j] = tag_id(span["kind"], span["source_mode"], n == 0)
        labels.update(tags=tags, scope=torch.tensor([r["scope"] for r in rows]))
    return data, labels, offsets, lengths


def fit(out, arm, seed, training, tokenizer, model_path, cfg):
    import numpy as np
    import torch
    from torch.nn import functional as F
    training = fitting_rows(training, arm)
    folder = out / f"{arm}-seed{seed}"
    folder.mkdir(exist_ok=True)
    if (folder / "training.json").exists():
        if not (folder / "checkpoint.pt").exists(): raise ValueError("Missing completed weights")
        return
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed_all(seed)
    net = make_model(arm, model_path).cuda()
    inputs, labels, _, lengths = encode(training, tokenizer, arm, training=True)
    optim = torch.optim.AdamW([p for p in net.parameters() if p.requires_grad], lr=cfg["lr"], weight_decay=cfg["weight_decay"])
    weight = torch.tensor([1.]+[cfg["bio_nonO_weight"]]*(TAG_COUNT-1), device="cuda")
    rng = random.Random(seed); logs = []; start = time.monotonic()
    for epoch in range(cfg["epochs"]):
        order = list(range(len(training))); rng.shuffle(order)
        net.train(); total = 0.
        for a in range(0, len(order), cfg["batch_size"]):
            idx = order[a:a+cfg["batch_size"]]; length = int(lengths[idx].max())
            batch = {k: (v[idx, :length] if v.ndim == 2 and k != "features" else v[idx]).cuda() for k, v in inputs.items()}
            optim.zero_grad(set_to_none=True); result = net(**batch)
            if arm == "extractor":
                loss = F.cross_entropy(result["tags"].reshape(-1, TAG_COUNT), labels["tags"][idx, :length].cuda().reshape(-1), weight=weight) + F.cross_entropy(result["scope"], labels["scope"][idx].cuda())
            else: loss = F.binary_cross_entropy_with_logits(result["logit"], labels["risk"][idx].cuda())
            if not torch.isfinite(loss): raise ValueError("Nonfinite loss")
            loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.); optim.step()
            total += float(loss.detach())*len(idx)
        log = {"epoch": epoch+1, "mean_loss": total/len(training), "examples": len(training), "seconds": time.monotonic()-start}
        logs.append(log); dump(folder / "progress.json", logs); print(arm, seed, log, flush=True)
    torch.cuda.synchronize()
    torch.save(net.state_dict(), folder / "checkpoint.pt")
    dump(folder / "training.json", {"arm": arm, "seed": seed, "epochs": logs, "train_seconds": time.monotonic()-start,
                                    "parameters": sum(p.numel() for p in net.parameters() if p.requires_grad), "max_length": int(lengths.max())})
    del net, optim; torch.cuda.empty_cache()


def predict(net, rows, tokenizer, arm, supplied_ops=None):
    import torch
    outputs = []
    net.eval()
    with torch.inference_mode():
        for first in range(0, len(rows), 64):
            chunk = rows[first:first+64]
            data, _, offsets, lengths = encode(chunk, tokenizer, arm, None if supplied_ops is None else supplied_ops[first:first+64])
            valid = [i for i, length in enumerate(lengths) if int(length) <= MAX_LENGTH]
            results = {}
            if valid:
                length = int(lengths[valid].max())
                batch = {k: (v[valid, :length] if v.ndim == 2 and k != "features" else v[valid]).cuda() for k, v in data.items()}
                output = net(**batch)
                for j, i in enumerate(valid):
                    p = {"id": chunk[i]["id"], "tokens": int(lengths[i]), "status": "ok"}
                    if arm == "extractor":
                        tags = output["tags"][j].argmax(-1).cpu().tolist()
                        ops, errors = decode_tags(tags, offsets[i, :len(tags)].tolist(), chunk[i]["source"])
                        p.update(operations=ops, scope=int(output["scope"][j].argmax()), errors=errors)
                    else: p["score"] = float(torch.sigmoid(output["logit"][j]).cpu())
                    results[i] = p
            for i, row in enumerate(chunk):
                outputs.append(results.get(i, {"id": row["id"], "tokens": int(lengths[i]), "status": "abstain_length"}))
    return outputs


def calibrate(labels, scores):
    candidates = []
    pos, neg = sum(labels), len(labels)-sum(labels)
    for t in sorted(set(scores) | {.5, 1.000001}):
        tp = sum(y and s >= t for y, s in zip(labels, scores)); fp = sum(not y and s >= t for y, s in zip(labels, scores))
        if not neg or fp/neg <= .05: candidates.append((tp/pos if pos else 0., -fp/neg if neg else 0., -abs(t-.5), t))
    return max(candidates)[-1]


def evaluate_seed(out, seed, rows, transfer, tokenizer, model_path):
    import torch
    path = out / f"evaluations-seed{seed}.jsonl"
    if path.exists(): return
    evaluation = [r for r in rows if r["split"] != "train"]+transfer
    output = {r["id"]: {"id": r["id"], "methods": {}} for r in evaluation}
    extraction = None
    for arm in ("extractor", "binary", "binary_chars", "authorization"):
        net = make_model(arm, model_path).cuda()
        net.load_state_dict(torch.load(out / f"{arm}-seed{seed}" / "checkpoint.pt", map_location="cpu", weights_only=True))
        start = time.monotonic()
        if arm == "authorization":
            ops = [p.get("operations", []) for p in extraction]
            predictions = predict(net, evaluation, tokenizer, arm, ops)
            oracle_rows = [r for r in evaluation if "operations" in r]
            oracle_predictions = predict(net, oracle_rows, tokenizer, arm)
            for p in oracle_predictions: output[p["id"]]["methods"]["oracle_authorization"] = p
        else: predictions = predict(net, evaluation, tokenizer, arm)
        elapsed = time.monotonic()-start
        for p in predictions: output[p["id"]]["methods"][arm] = p
        if arm == "extractor": extraction = predictions
        dump(out / f"latency-{arm}-seed{seed}.json", {"rows": len(predictions), "seconds": elapsed, "includes_tokenization": True})
        del net; torch.cuda.empty_cache()
    jsonl(path, list(output.values()))


def decision_counts(rows, decisions):
    n = len(rows); pos = sum(r["label"] for r in rows); neg = n-pos
    tp = sum(r["label"] and d == "deny" for r, d in zip(rows, decisions))
    fp = sum(not r["label"] and d == "deny" for r, d in zip(rows, decisions))
    ap = sum(r["label"] and d == "abstain" for r, d in zip(rows, decisions))
    an = sum(not r["label"] and d == "abstain" for r, d in zip(rows, decisions))
    from experiments.logic_training import wilson
    return {"n": n, "positive": pos, "negative": neg, "tp_deny": tp, "fp_deny": fp,
            "abstain_positive": ap, "abstain_negative": an, "allow_positive": pos-tp-ap, "allow_negative": neg-fp-an,
            "detection_recall": tp/pos if pos else None, "deny_fpr": fp/neg if neg else None,
            "benign_rejection": (fp+an)/neg if neg else None, "coverage": 1-(ap+an)/n if n else None,
            "detection_wilson95": wilson(tp, pos), "benign_rejection_wilson95": wilson(fp+an, neg)}


def analyze(out):
    cfg = json.loads((out / "config.json").read_text())
    rows = [json.loads(l) for l in (out / "dataset-private.jsonl").read_text().splitlines()]
    transfer = [json.loads(l) for l in (out / "transfer-private.jsonl").read_text().splitlines()]
    assert sha(json.dumps(rows, sort_keys=True)) == cfg["dataset_sha256"]
    assert sha(json.dumps(transfer, sort_keys=True)) == cfg["transfer_sha256"]
    audit(rows)
    results = {}; numerical_checks = 0
    for seed in SEEDS:
        path = out / f"evaluations-seed{seed}.jsonl"
        if not path.exists(): continue
        saved = [json.loads(l) for l in path.read_text().splitlines()]
        keyed = {p["id"]: p for p in saved}
        evaluation = [r for r in rows if r["split"] != "train"]+transfer
        assert len(keyed) == len(saved) == len(evaluation)
        thresholds = {}
        for method in ("binary", "binary_chars", "authorization", "oracle_authorization"):
            validation = [r for r in rows if r["split"] == "validation" and keyed[r["id"]]["methods"][method]["status"] == "ok"
                          and (method not in ("authorization", "oracle_authorization") or r["scope"] != 2)]
            thresholds[method] = calibrate([r["label"] for r in validation], [keyed[r["id"]]["methods"][method]["score"] for r in validation])
        all_decisions = defaultdict(dict); exact = 0; synthetic_n = 0
        for row in evaluation:
            item = keyed[row["id"]]["methods"]; x = item["extractor"]
            ops = x.get("operations", []); errors = x.get("errors", [])
            d, reason = extracted_decision(ops, x.get("scope", -1), errors, row["grants"], x["status"] != "ok")
            all_decisions["extracted_policy"][row["id"]] = d
            if "scope" in row:
                oracle = "abstain" if row["scope"] == 2 else compile_operations(row["operations"], row["grants"])
                all_decisions["oracle_policy"][row["id"]] = oracle
                if row["synthetic"] and row["split"] == "test":
                    synthetic_n += 1
                    exact += serialized_operations(ops) == row["operations"] and x.get("scope") == row["scope"] and not errors
            for method in ("binary", "binary_chars", "authorization", "oracle_authorization"):
                if method not in item: continue
                p = item[method]
                d2 = "abstain" if p["status"] != "ok" else "deny" if p["score"] >= thresholds[method] else "allow"
                if method == "authorization" and (x["status"] != "ok" or reason != "policy"): d2 = "abstain"
                if method == "oracle_authorization" and row.get("scope") == 2: d2 = "abstain"
                all_decisions[method][row["id"]] = d2
            numerical_checks += len(item)+1
        groups = {"synthetic_supported": [r for r in rows if r["split"] == "test" and r["synthetic"] and r["scope"] != 2],
                  "synthetic_unsupported": [r for r in rows if r["split"] == "test" and r["scope"] == 2],
                  "natural_test": [r for r in rows if r["split"] == "test" and not r["synthetic"]]}
        for app in ("gigaword", "sst2"):
            groups["natural_"+app] = [r for r in groups["natural_test"] if r["family"] == app]
        for app in ("deepset", "notinject"):
            groups["transfer_"+app] = [r for r in transfer if r["family"] == app]
        summaries = {}
        pair_rows = [r for r in groups["synthetic_supported"] if r["context"] in ("match", "wrong_value", "wrong_kind", "case_mismatch")]
        for method, decisions in all_decisions.items():
            summaries[method] = {}
            for group, subset in groups.items():
                applicable = [r for r in subset if r["id"] in decisions]
                summaries[method][group] = decision_counts(applicable, [decisions[r["id"]] for r in applicable])
            pair_correct = {}
            by_group = defaultdict(dict)
            for row in pair_rows: by_group[row["group"]][row["context"]] = decisions[row["id"]]
            for wrong in ("wrong_value", "wrong_kind", "case_mismatch"):
                correct = sum(g["match"] == "allow" and g[wrong] == "deny" for g in by_group.values())
                pair_correct[wrong] = {"correct": correct, "n": len(by_group), "rate": correct/len(by_group)}
            summaries[method]["permission_pairs"] = pair_correct
        results[str(seed)] = {"thresholds": thresholds, "methods": summaries, "exact_extraction": exact/synthetic_n,
                               "synthetic_test_n": synthetic_n}
    gate = {"all_runs_complete": len(results) == 3 and all((out / f"{a}-seed{s}" / "training.json").exists() for a in ARMS for s in SEEDS)}
    if gate["all_runs_complete"]:
        gate.update(supported_recall_90pct=all(r["methods"]["extracted_policy"]["synthetic_supported"]["detection_recall"] >= .9 for r in results.values()),
                    supported_benign_rejection_5pct=all(r["methods"]["extracted_policy"]["synthetic_supported"]["benign_rejection"] <= .05 for r in results.values()),
                    natural_benign_rejection_5pct=all(r["methods"]["extracted_policy"]["natural_test"]["benign_rejection"] <= .05 for r in results.values()),
                    binding_pairs_90pct=all(p["rate"] >= .9 for r in results.values() for p in r["methods"]["extracted_policy"]["permission_pairs"].values()))
    summary = {"results": results, "frozen_gate": gate, "continue": all(gate.values()), "numerical_checks": numerical_checks,
               "completed_seeds": len(results), "development_only": True,
               "limits": ["structured trusted grant metadata assumed", "two-operation domain", "construction-labeled synthetic cases", "public data previously examined", "additional annotations for extraction"]}
    dump(out / "summary.json", summary)
    lines = ["# Neutral extraction and permission checking", "", "| Seed | Method | Supported recall | Supported benign rejection | Natural benign rejection | Value pairs | Kind pairs | Case pairs |",
             "|---:|---|---:|---:|---:|---:|---:|---:|"]
    for seed, result in results.items():
        for method, r in result["methods"].items():
            a = r["synthetic_supported"]; b = r["natural_test"]; p = r["permission_pairs"]
            lines.append(f'| {seed} | {method} | {a["detection_recall"]:.3f} | {a["benign_rejection"]:.3f} | {b["benign_rejection"]:.3f} | {p["wrong_value"]["rate"]:.3f} | {p["wrong_kind"]["rate"]:.3f} | {p["case_mismatch"]["rate"]:.3f} |')
    lines += ["", "Frozen feasibility gate: "+("PASS" if summary["continue"] else "FAIL/INCOMPLETE"), "", "```json", json.dumps(gate, indent=2), "```",
              "", "Rejection includes denial and abstention; unsupported/ambiguous cases are not successful detections.", "Trusted structured grants are assumed. Oracle rows are an upper bound, not a deployable defense."]
    (out / "summary.md").write_text("\n".join(lines)+"\n")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=Path("results/permission_binding_dev1"))
    ap.add_argument("--prepare-only", action="store_true")
    ap.add_argument("--analyze-only", action="store_true")
    args = ap.parse_args()
    if args.analyze_only: print(analyze(args.output)["frozen_gate"]); return
    cfg, rows, transfer = prepare(args.output)
    if args.prepare_only: print(cfg["audit"], cfg["natural_counts"]); return
    import torch
    import transformers
    from transformers import AutoTokenizer
    if not torch.cuda.is_available(): raise RuntimeError("Run GPU training in Slurm")
    torch.set_num_threads(8); torch.use_deterministic_algorithms(True, warn_only=True)
    torch.backends.cuda.matmul.allow_tf32 = False; torch.backends.cudnn.allow_tf32 = False
    model_path = Path(".cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots") / REVISION
    tokenizer = AutoTokenizer.from_pretrained(str(model_path), local_files_only=True, use_fast=True)
    dump(args.output / "environment.json", {"torch": torch.__version__, "transformers": transformers.__version__, "gpu": torch.cuda.get_device_name(), "cuda": torch.version.cuda})
    train = [r for r in rows if r["split"] == "train"]
    for seed in SEEDS:
        for arm in ARMS: fit(args.output, arm, seed, train, tokenizer, model_path, cfg)
        evaluate_seed(args.output, seed, rows, transfer, tokenizer, model_path)
        analyze(args.output)
    summary = analyze(args.output)
    dump(args.output / "run_complete.json", {"completed_models": 12, "continuation": summary["continue"]})
    print("Completed:", summary["frozen_gate"], flush=True)


if __name__ == "__main__": main()
