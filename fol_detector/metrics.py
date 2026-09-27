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


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score 95% interval for a proportion k/n (recall on one attack
    family, FPR on a benign set). Unlike the bootstrap, it behaves sensibly
    at k=0 or k=n and for small n."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def paired_bootstrap_delta_f1(
    y_true: list[int],
    pred_a: list[int],
    pred_b: list[int],
    n_boot: int = 2000,
    alpha: float = 0.05,
    seed: int = 0,
) -> tuple[float, float, float, float]:
    """F1(a) - F1(b) on the SAME examples, with a paired percentile bootstrap
    CI and a two-sided bootstrap p-value. Resampling the same indices for
    both systems cancels the per-example difficulty that makes two
    independent CIs overlap even when one system is consistently better.
    Returns (delta, lo, hi, p)."""
    import random

    rng = random.Random(seed)
    n = len(y_true)
    all_idx = list(range(n))
    delta = _f1_from_indices(y_true, pred_a, all_idx) - _f1_from_indices(y_true, pred_b, all_idx)
    deltas = []
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        deltas.append(_f1_from_indices(y_true, pred_a, idx) - _f1_from_indices(y_true, pred_b, idx))
    deltas.sort()
    lo = deltas[int((alpha / 2) * n_boot)]
    hi = deltas[int((1 - alpha / 2) * n_boot)]
    p = min(1.0, 2 * min(sum(d <= 0 for d in deltas), sum(d >= 0 for d in deltas)) / n_boot)
    return delta, lo, hi, p


def auroc(y_true: list[int], scores: list[float]) -> float:
    """Area under the ROC curve via the Mann-Whitney U statistic (ties = 1/2)."""
    pos = [s for t, s in zip(y_true, scores) if t == 1]
    neg = [s for t, s in zip(y_true, scores) if t == 0]
    if not pos or not neg:
        return float("nan")
    wins = 0.0
    for p in pos:
        for q in neg:
            wins += 1.0 if p > q else 0.5 if p == q else 0.0
    return wins / (len(pos) * len(neg))


def recall_at_fpr(y_true: list[int], scores: list[float], max_fpr: float) -> tuple[float, float, float]:
    """Best recall achievable by thresholding `scores` while keeping FPR <=
    max_fpr. Returns (recall, achieved_fpr, threshold). Used to compare a
    score-based detector against a fixed-operating-point one (llm_lf) at the
    SAME false-positive rate, instead of at each one's default threshold."""
    n_pos = sum(y_true)
    n_neg = len(y_true) - n_pos
    best = (0.0, 0.0, float("inf"))
    for thr in sorted(set(scores), reverse=True):
        fp = sum(1 for t, s in zip(y_true, scores) if t == 0 and s >= thr)
        tp = sum(1 for t, s in zip(y_true, scores) if t == 1 and s >= thr)
        fpr = fp / n_neg if n_neg else 0.0
        if fpr <= max_fpr + 1e-12:
            rec = tp / n_pos if n_pos else 0.0
            if rec > best[0]:
                best = (rec, fpr, thr)
    return best
