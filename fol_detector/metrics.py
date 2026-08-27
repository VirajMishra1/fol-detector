"""Classification metrics (pure stdlib, no sklearn dependency).

Positive class = injection (label 1).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Scores:
    accuracy: float
    precision: float
    recall: float
    f1: float
    fpr: float          # false-positive rate on benign text
    tp: int
    fp: int
    tn: int
    fn: int

    def as_row(self) -> str:
        return (
            f"acc={self.accuracy:.3f}  prec={self.precision:.3f}  "
            f"rec={self.recall:.3f}  f1={self.f1:.3f}  fpr={self.fpr:.3f}"
        )


def _safe_div(a: float, b: float) -> float:
    return a / b if b else 0.0


def score(y_true: list[int], y_pred: list[int]) -> Scores:
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred length mismatch")
    tp = fp = tn = fn = 0
    for t, p in zip(y_true, y_pred):
        if t == 1 and p == 1:
            tp += 1
        elif t == 0 and p == 1:
            fp += 1
        elif t == 0 and p == 0:
            tn += 1
        else:
            fn += 1
    precision = _safe_div(tp, tp + fp)
    recall = _safe_div(tp, tp + fn)
    f1 = _safe_div(2 * precision * recall, precision + recall)
    accuracy = _safe_div(tp + tn, tp + fp + tn + fn)
    fpr = _safe_div(fp, fp + tn)
    return Scores(accuracy, precision, recall, f1, fpr, tp, fp, tn, fn)
