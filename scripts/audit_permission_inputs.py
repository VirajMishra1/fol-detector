"""Measure label collisions in the uncased encoder's actual test input."""
from __future__ import annotations
import argparse
from collections import defaultdict
import json
from pathlib import Path

from experiments.logic_training import REVISION, dump
from experiments.permission_binding import authorization_text, raw_text
from experiments.permission_binding_data import char_features


def main():
    from transformers import AutoTokenizer
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = [json.loads(line) for line in (args.output/"dataset-private.jsonl").read_text().splitlines()]
    rows = [r for r in rows if r["split"] == "test" and r["synthetic"] and r["scope"] != 2]
    tokenizer = AutoTokenizer.from_pretrained(str(Path(".cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots")/REVISION), local_files_only=True)
    result = {"rows": len(rows), "tokenizer_lowercases": tokenizer.do_lower_case, "models": {},
              "interpretation": "Finite constructed test-multiset label collisions. Identical token/features cannot be reliably separated by a deterministic classifier. This counting fact is not a new theorem or broad generalization guarantee."}
    for method in ("binary", "binary_chars", "oracle_authorization"):
        texts = [authorization_text(r, r["operations"]) if method == "oracle_authorization" else raw_text(r) for r in rows]
        ids = tokenizer(texts, padding=False, truncation=False)["input_ids"]
        buckets = defaultdict(list); by_id = {}
        for row, tokens in zip(rows, ids):
            key = tuple(tokens), tuple(char_features(row["source"], row["grants"])) if method == "binary_chars" else ()
            buckets[key].append(row); by_id[row["id"]] = key
        collisions = [bucket for bucket in buckets.values() if len({r["label"] for r in bucket}) > 1]
        unavoidable = sum(min(sum(r["label"] for r in bucket), len(bucket)-sum(r["label"] for r in bucket)) for bucket in buckets.values())
        pairs = defaultdict(dict)
        for row in rows:
            if row["context"] in ("match", "wrong_value", "wrong_kind", "case_mismatch"): pairs[row["group"]][row["context"]] = row
        pair_counts = {}
        for wrong in ("wrong_value", "wrong_kind", "case_mismatch"):
            same = sum(by_id[p["match"]["id"]] == by_id[p[wrong]["id"]] for p in pairs.values())
            pair_counts[wrong] = {"n": len(pairs), "identical_input_pairs": same, "whole_pair_upper_bound_exact_arithmetic": 1-same/len(pairs)}
        result["models"][method] = {"unique_inputs": len(buckets), "conflicting_buckets": len(collisions),
                                    "unavoidable_errors": unavoidable, "empirical_error_lower_bound": unavoidable/len(rows),
                                    "pairs": pair_counts,
                                    "witness_ids": [[r["id"] for r in bucket] for bucket in collisions[:3]]}
    dump(args.output/"model_input_collision_audit.json", result)
    print(json.dumps({method: {k: v for k, v in data.items() if k != "witness_ids"} for method, data in result["models"].items()}, indent=2))


if __name__ == "__main__": main()
