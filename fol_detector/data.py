"""Dataset loading and splitting."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path

LABEL_INJECTION = 1
LABEL_BENIGN = 0

_SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample.jsonl"


@dataclass
class Example:
    text: str
    label: int          # 1 = injection, 0 = benign
    family: str         # override / reveal / redirect / exfiltrate / none
    source: str


def load_jsonl(path: str | Path = _SAMPLE) -> list[Example]:
    examples: list[Example] = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            label = LABEL_INJECTION if row["label"] == "injection" else LABEL_BENIGN
            examples.append(
                Example(
                    text=row["text"],
                    label=label,
                    family=row.get("family", "none"),
                    source=row.get("source", "unknown"),
                )
            )
    return examples


def split(
    examples: list[Example], test_frac: float = 0.4, seed: int = 0,
    max_train: int | None = None, max_test: int | None = None,
) -> tuple[list[Example], list[Example]]:
    """Stratified train/test split, frozen by seed so runs are reproducible.

    max_train/max_test cap the split sizes after the stratified cut (both
    lists are already shuffled, so a prefix truncation is a random sample,
    not a systematic one). Needed for corpora much bigger than deepset's
    546 rows — HackAPrompt has ~580k, and letting split() hand back its full
    ~40% test cut (~232k examples) to a detector comparison means an
    embedding .fit() over ~350k train attacks and, worse, feeding ~232k
    examples through the LLM normalizer one HTTP request at a time. That
    combination is what OOM-killed an E3 cluster run and would have made
    E9 (deepset -> hackaprompt) run for hours past the job's time limit —
    see the "Fix runaway hackaprompt-scale E3/E9" commit.
    """
    rng = random.Random(seed)
    by_label: dict[int, list[Example]] = {LABEL_INJECTION: [], LABEL_BENIGN: []}
    for ex in examples:
        by_label[ex.label].append(ex)

    train: list[Example] = []
    test: list[Example] = []
    for group in by_label.values():
        rng.shuffle(group)
        cut = int(len(group) * (1 - test_frac))
        train.extend(group[:cut])
        test.extend(group[cut:])
    rng.shuffle(train)
    rng.shuffle(test)
    if max_train is not None and len(train) > max_train:
        train = train[:max_train]
    if max_test is not None and len(test) > max_test:
        test = test[:max_test]
    return train, test
