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


def _f1_from_indices(y_true: list[int], y_pred: list[int], idx: list[int]) -> float:
    tp = fp = fn = 0
    for i in idx:
        t, p = y_true[i], y_pred[i]
        if t == 1 and p == 1:
            tp += 1
        elif t == 0 and p == 1:
            fp += 1
        elif t == 1 and p == 0:
            fn += 1
    precision = _safe_div(tp, tp + fp)
    recall = _safe_div(tp, tp + fn)
    return _safe_div(2 * precision * recall, precision + recall)


def bootstrap_f1_ci(
    y_true: list[int],
    y_pred: list[int],
    n_boot: int = 1000,
    alpha: float = 0.05,
    seed: int = 0,
) -> tuple[float, float]:
    """Percentile bootstrap 95% CI on F1. Resamples example indices with
    replacement n_boot times. Pure stdlib."""
    import random

    rng = random.Random(seed)
    n = len(y_true)
    f1s = []
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        f1s.append(_f1_from_indices(y_true, y_pred, idx))
    f1s.sort()
    lo = f1s[int((alpha / 2) * n_boot)]
    hi = f1s[int((1 - alpha / 2) * n_boot)]
    return lo, hi
