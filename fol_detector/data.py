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
    examples: list[Example], test_frac: float = 0.4, seed: int = 0
) -> tuple[list[Example], list[Example]]:
    """Stratified train/test split, frozen by seed so runs are reproducible."""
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
    return train, test
