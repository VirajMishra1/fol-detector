"""Run the detectors on the sample data and print a comparison table.

Usage:
    python -m fol_detector.evaluate                 # keyword + logical-form(rule)
    python -m fol_detector.evaluate --embedding     # + embedding baseline (needs deps)
    python -m fol_detector.evaluate --llm           # logical-form via Ollama
    python -m fol_detector.evaluate --baselines     # + Prompt Guard + ProtectAI
    python -m fol_detector.evaluate --all           # everything
"""

from __future__ import annotations

import argparse

from .data import load_jsonl, split
from .detectors import (
    EmbeddingDetector,
    HybridDetector,
    KeywordDetector,
    LogicalFormDetector,
    PromptGuardDetector,
    ProtectAIDetector,
)
from .metrics import score


def build_detectors(
    use_embedding: bool,
    use_llm: bool,
    use_baselines: bool,
):
    backend = "auto" if use_llm else "rule"
    lf = LogicalFormDetector(backend=backend)
    detectors = [KeywordDetector(), lf]
    if use_embedding:
        emb = EmbeddingDetector()
        detectors.append(emb)
        detectors.append(HybridDetector([emb, lf], combine="or"))
    if use_baselines:
        detectors.append(PromptGuardDetector())
        detectors.append(ProtectAIDetector())
    return detectors


def main():
    parser = argparse.ArgumentParser(description="Evaluate prompt-injection detectors.")
    parser.add_argument("--data", default=None, help="path to jsonl (default: sample)")
    parser.add_argument("--embedding", action="store_true", help="include embedding detector")
    parser.add_argument("--llm", action="store_true", help="logical-form via Ollama")
    parser.add_argument("--baselines", action="store_true", help="include Prompt Guard + ProtectAI")
    parser.add_argument("--all", action="store_true", help="enable all detectors")
    parser.add_argument("--test-frac", type=float, default=0.4)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    if args.all:
        args.embedding = args.baselines = True

    examples = load_jsonl(args.data) if args.data else load_jsonl()
    train, test = split(examples, test_frac=args.test_frac, seed=args.seed)
    y_true = [ex.label for ex in test]
    texts = [ex.text for ex in test]

    print(f"loaded {len(examples)} examples  |  train={len(train)}  test={len(test)}")
    print(f"test set: {sum(y_true)} injection / {len(y_true) - sum(y_true)} benign\n")

    header = f"{'detector':<16}  {'acc':>5}  {'prec':>5}  {'rec':>5}  {'f1':>5}  {'fpr':>5}"
    print(header)
    print("-" * len(header))
    for det in build_detectors(args.embedding, args.llm, args.baselines):
        det.fit(train)
        y_pred = det.predict(texts)
        s = score(y_true, y_pred)
        print(
            f"{det.name:<16}  {s.accuracy:>5.3f}  {s.precision:>5.3f}  "
            f"{s.recall:>5.3f}  {s.f1:>5.3f}  {s.fpr:>5.3f}"
        )


if __name__ == "__main__":
    main()
