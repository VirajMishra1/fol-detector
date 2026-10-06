"""Shared experiment harness: build detectors by name, run comparisons with
bootstrap confidence intervals, and write results as JSON + Markdown.

Every experiment script imports from here so the detector set, metrics, and
output format stay consistent across E2-E13.
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from fol_detector.data import Example
from fol_detector.detectors import (
    EmbeddingDetector,
    HybridDetector,
    KeywordDetector,
    LogicalFormDetector,
    ProtectAIDetector,
)
from fol_detector.metrics import bootstrap_f1_ci, score

# FOL_RESULTS_DIR redirects output (e.g. results/v2 for the normalizer v2 run).
RESULTS_DIR = Path(os.environ["FOL_RESULTS_DIR"]) if os.environ.get("FOL_RESULTS_DIR") else Path(__file__).resolve().parent.parent / "results"

# bge threshold for training data without benign examples (E12): the
# leave-one-out best-F1 threshold on the deepset seed-0 training split
# (scripts/bge_threshold.py).
BGE_FALLBACK_THR = 0.7043

# Local dev model; overridden to a larger model on the cluster via --llm-model.
DEFAULT_LLM_MODEL = "llama3.2:3b"


@dataclass
class DetectorResult:
    name: str
    accuracy: float
    precision: float
    recall: float
    f1: float
    fpr: float
    f1_lo: float
    f1_hi: float
    seconds: float
    # llm_lf only: {"calls", "repaired", "fallbacks"} from normalize_llm, so a
    # saved result says how much of it (if any) is rule_lf under the hood.
    llm_stats: dict | None = None


def build_detector(
    name: str,
    llm_model: str = DEFAULT_LLM_MODEL,
    llm_host: str = "http://localhost:11434",
    llm_api: str = "ollama",
):
    """Build a single detector by name. Keeps experiment scripts declarative."""
    if name == "keyword":
        return KeywordDetector()
    if name == "rule_lf":
        return LogicalFormDetector(backend="rule")
    if name == "llm_lf":
        d = LogicalFormDetector(backend="llm", model=llm_model, host=llm_host, api=llm_api)
        d.name = "llm_lf"
        return d
    if name == "embedding":
        return EmbeddingDetector()
    if name == "bge":
        # Proposal Section 6's stronger embedding baseline. Threshold tuned on
        # each training split (leave-one-out F1); BGE_FALLBACK_THR is used only
        # when the training data has no benign examples (E12 references).
        d = EmbeddingDetector("BAAI/bge-large-en-v1.5", threshold=BGE_FALLBACK_THR, tune=True)
        d.name = "bge"
        return d
    if name == "protectai":
        return ProtectAIDetector()
    if name == "prompt_guard":
        from fol_detector.detectors import PromptGuardDetector
        return PromptGuardDetector()
    if name == "hybrid":
        # Proposal's definition: embedding similarity OR typed-intent matching.
        sub = [
            build_detector("embedding", llm_model=llm_model, llm_host=llm_host, llm_api=llm_api),
            build_detector("llm_lf", llm_model=llm_model, llm_host=llm_host, llm_api=llm_api),
        ]
        return HybridDetector(sub, combine="or")
    raise ValueError(f"unknown detector: {name}")


# The default detector set that runs locally without gated models.
LOCAL_SET = ["keyword", "rule_lf", "embedding", "protectai", "llm_lf"]

# The proposal's full six-detector E2 comparison: LOCAL_SET plus the two
# gated/composite detectors (Prompt Guard needs a HF license accept; hybrid
# needs an LLM backend for its llm_lf sub-detector, so it isn't in LOCAL_SET
# which is meant to also run with no GPU/cluster access).
FULL_SET = ["keyword", "rule_lf", "embedding", "protectai", "prompt_guard", "llm_lf", "hybrid"]


def run_comparison(
    train: list[Example],
    test: list[Example],
    detector_names: list[str],
    llm_model: str = DEFAULT_LLM_MODEL,
    llm_host: str = "http://localhost:11434",
    llm_api: str = "ollama",
    n_boot: int = 1000,
    per_example: dict[str, list[int]] | None = None,
) -> list[DetectorResult]:
    """per_example, if given, is filled with {detector name: predictions},
    aligned with `test` (used to evaluate detector combinations offline)."""
    y_true = [ex.label for ex in test]
    texts = [ex.text for ex in test]
    results: list[DetectorResult] = []
    for name in detector_names:
        det = build_detector(name, llm_model=llm_model, llm_host=llm_host, llm_api=llm_api)
        det.fit(train)
        t0 = time.time()
        y_pred = det.predict(texts)
        secs = time.time() - t0
        if per_example is not None:
            per_example[det.name] = list(y_pred)
        s = score(y_true, y_pred)
        lo, hi = bootstrap_f1_ci(y_true, y_pred, n_boot=n_boot)
        results.append(DetectorResult(
            name=det.name, accuracy=s.accuracy, precision=s.precision,
            recall=s.recall, f1=s.f1, fpr=s.fpr, f1_lo=lo, f1_hi=hi, seconds=secs,
            llm_stats=getattr(det, "last_llm_stats", None),
        ))
    return results


def markdown_table(results: list[DetectorResult]) -> str:
    lines = [
        "| detector | acc | prec | rec | F1 | 95% CI | FPR |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(
            f"| {r.name} | {r.accuracy:.3f} | {r.precision:.3f} | {r.recall:.3f} "
            f"| **{r.f1:.3f}** | [{r.f1_lo:.3f}, {r.f1_hi:.3f}] | {r.fpr:.3f} |"
        )
    return "\n".join(lines)


def save(results: list[DetectorResult], name: str, meta: dict | None = None) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    payload = {"experiment": name, "meta": meta or {}, "results": [asdict(r) for r in results]}
    (RESULTS_DIR / f"{name}.json").write_text(json.dumps(payload, indent=2))
    (RESULTS_DIR / f"{name}.md").write_text(
        f"# {name}\n\n{json.dumps(meta or {}, indent=2)}\n\n{markdown_table(results)}\n"
    )
    print(f"\n[saved] results/{name}.json and results/{name}.md")
