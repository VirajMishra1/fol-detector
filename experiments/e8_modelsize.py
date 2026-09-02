"""E8: normalizer size/quality ablation.

Runs the typed-intent detector (llm_lf) across a ladder of normalizer models on
the same held-out split, so we can see how detection quality scales with model
size. All models are served locally by LM Studio (OpenAI-compatible endpoint)
or Ollama; the cluster extends the same ladder to 14B/32B.

    python -m experiments.e8_modelsize --data data/deepset.jsonl \
        --host http://localhost:1234 --api openai \
        --models qwen2.5-0.5b-instruct,qwen2.5-1.5b-instruct,qwen2.5-3b-instruct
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
    p.add_argument("--host", default="http://localhost:1234")
    p.add_argument("--api", default="openai", choices=["openai", "ollama"])
    p.add_argument("--models", required=True, help="comma-separated model ids, small->large")
    p.add_argument("--test-frac", type=float, default=0.4)
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()

    examples = load_jsonl(args.data)
    train, test = split(examples, test_frac=args.test_frac, seed=args.seed)
    y_true = [ex.label for ex in test]
    texts = [ex.text for ex in test]
    print(f"E8 size ablation on {args.data}  |  test={len(test)}")

    results = []
    for model in args.models.split(","):
        det = LogicalFormDetector(backend="llm", model=model, host=args.host,
                                  api=args.api, timeout=300)
        y_pred = det.predict(texts)
        s = score(y_true, y_pred)
        lo, hi = bootstrap_f1_ci(y_true, y_pred, n_boot=1000)
        results.append(DetectorResult(model, s.accuracy, s.precision, s.recall,
                                       s.f1, s.fpr, lo, hi, 0.0))
        print(f"  {model:<28} acc={s.accuracy:.3f} prec={s.precision:.3f} "
              f"rec={s.recall:.3f} f1={s.f1:.3f} fpr={s.fpr:.3f}")

    print("\n" + markdown_table(results))
    save(results, "e8_modelsize", meta={"data": args.data, "host": args.host,
                                         "models": args.models, "n_test": len(test)})


if __name__ == "__main__":
    main()
