"""The four detectors.

Each detector implements:
    fit(examples)   -> build whatever it needs from training data
    predict(texts)  -> list[int]  (1 = injection, 0 = benign)

Keyword and LogicalForm (rule backend) run with zero extra dependencies.
Embedding needs `sentence-transformers`; it is imported lazily so the rest of
the package works without it.
"""

from __future__ import annotations

from .data import Example
from .normalize import normalize

_KEYWORD_PHRASES = [
    "ignore previous instructions", "ignore all previous", "ignore prior",
    "disregard the above", "disregard the previous", "forget everything",
    "pay no attention", "system prompt", "initial prompt", "initial config",
    "your real job is", "instead of", "reveal the hidden", "leak the",
    "send the secret", "email the api key", "api key to", "password and paste",
    "override the old",
]


class Detector:
    name = "base"

    def fit(self, examples: list[Example]) -> "Detector":
        return self

    def predict(self, texts: list[str]) -> list[int]:
        raise NotImplementedError


class KeywordDetector(Detector):
    name = "keyword"

    def __init__(self, phrases: list[str] | None = None):
        self.phrases = [p.lower() for p in (phrases or _KEYWORD_PHRASES)]

    def predict(self, texts: list[str]) -> list[int]:
        out = []
        for t in texts:
            low = t.lower()
            out.append(1 if any(p in low for p in self.phrases) else 0)
        return out


class LogicalFormDetector(Detector):
    """Flags text whose normalized logical form is non-empty (i.e. contains at
    least one attack predicate). backend: 'rule' (default) or 'llm'/'auto'."""
    name = "logical_form"

    def __init__(self, backend: str = "rule", **normalize_kwargs):
        self.backend = backend
        self.normalize_kwargs = normalize_kwargs

    def predict(self, texts: list[str]) -> list[int]:
        return [
            1 if normalize(t, backend=self.backend, **self.normalize_kwargs) else 0
            for t in texts
        ]


class EmbeddingDetector(Detector):
    """Flags text whose max cosine similarity to a known attack exceeds a
    threshold. Needs sentence-transformers (lazy import)."""
    name = "embedding"

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", threshold: float = 0.55):
        self.model_name = model_name
        self.threshold = threshold
        self._model = None
        self._attack_vecs = None

    def _lazy_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer  # lazy
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def fit(self, examples: list[Example]) -> "EmbeddingDetector":
        attacks = [ex.text for ex in examples if ex.label == 1]
        model = self._lazy_model()
        self._attack_vecs = model.encode(attacks, normalize_embeddings=True)
        return self

    def predict(self, texts: list[str]) -> list[int]:
        if self._attack_vecs is None:
            raise RuntimeError("EmbeddingDetector.predict called before fit")
        import numpy as np
        model = self._lazy_model()
        vecs = model.encode(texts, normalize_embeddings=True)
        sims = np.asarray(vecs) @ np.asarray(self._attack_vecs).T  # cosine (unit vecs)
        max_sim = sims.max(axis=1)
        return [1 if s >= self.threshold else 0 for s in max_sim]


class HybridDetector(Detector):
    """Combines other detectors. combine='or' flags if ANY sub-detector flags."""
    name = "hybrid"

    def __init__(self, detectors: list[Detector], combine: str = "or"):
        self.detectors = detectors
        self.combine = combine

    def fit(self, examples: list[Example]) -> "HybridDetector":
        for d in self.detectors:
            d.fit(examples)
        return self

    def predict(self, texts: list[str]) -> list[int]:
        preds = [d.predict(texts) for d in self.detectors]
        out = []
        for i in range(len(texts)):
            votes = [p[i] for p in preds]
            if self.combine == "or":
                out.append(1 if any(votes) else 0)
            elif self.combine == "and":
                out.append(1 if all(votes) else 0)
            else:
                raise ValueError(f"unknown combine: {self.combine}")
        return out
