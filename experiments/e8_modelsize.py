"""E8: normalizer size/quality ablation.

Runs the typed-intent detector (llm_lf) across a ladder of model sizes on the
same held-out split via vLLM (OpenAI-compatible endpoint on ICDS or local).

    python -m experiments.e8_modelsize --data data/deepset.jsonl \
        --host http://localhost:8000 \
        --models Qwen/Qwen2.5-3B-Instruct,Qwen/Qwen2.5-7B-Instruct,\
Qwen/Qwen2.5-14B-Instruct,Qwen/Qwen2.5-32B-Instruct

Each model is served sequentially by the vLLM server (restart vLLM with the
new model between runs, or run a separate SLURM job per model).
"""

from __future__ import annotations

import argparse

from fol_detector.data import load_jsonl, split
from fol_detector.detectors import LogicalFormDetector
from fol_detector.metrics import bootstrap_f1_ci, score
from experiments.harness import DetectorResult, markdown_table, save


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data/deepset.jsonl")
    p.add_argument("--host", default="http://localhost:8000",
                   help="vLLM OpenAI-compatible endpoint (same as --llm-host elsewhere)")
    p.add_argument("--models", required=True,
                   help="comma-separated HuggingFace model ids, small->large")
    p.add_argument("--test-frac", type=float, default=0.4)
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()

    examples = load_jsonl(args.data)
    train, test = split(examples, test_frac=args.test_frac, seed=args.seed)
    y_true = [ex.label for ex in test]
    texts  = [ex.text for ex in test]
    print(f"E8 size ablation on {args.data}  |  test={len(test)}")
    print(f"  endpoint: {args.host}")

    results = []
    for model in args.models.split(","):
        model = model.strip()
        print(f"  [{model}] ...")
        det = LogicalFormDetector(backend="llm", model=model, host=args.host,
                                  api="openai", timeout=300)
        y_pred = det.predict(texts)
        s = score(y_true, y_pred)
        lo, hi = bootstrap_f1_ci(y_true, y_pred, n_boot=1000)
        results.append(DetectorResult(model, s.accuracy, s.precision, s.recall,
                                       s.f1, s.fpr, lo, hi, 0.0))
        print(f"    acc={s.accuracy:.3f} prec={s.precision:.3f} rec={s.recall:.3f} "
              f"f1={s.f1:.3f} [{lo:.3f},{hi:.3f}] fpr={s.fpr:.3f}")

    print("\n" + markdown_table(results))
    save(results, "e8_modelsize",
         meta={"data": args.data, "host": args.host,
               "models": args.models, "n_test": len(test)})


if __name__ == "__main__":
    main()
