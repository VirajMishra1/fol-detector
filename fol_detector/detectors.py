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
from .normalize import normalize, get_llm_fallback_stats, reset_llm_fallback_stats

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
    least one attack predicate). backend: 'rule' (default) or 'llm'/'auto'.

    LLM requests are sent `workers` at a time: vLLM batches concurrent
    requests, so this is several times faster than one-at-a-time with
    identical outputs (temperature 0, each request independent)."""
    name = "logical_form"

    def __init__(self, backend: str = "rule", workers: int = 16, **normalize_kwargs):
        self.backend = backend
        self.workers = workers
        self.normalize_kwargs = normalize_kwargs
        self.last_llm_stats: dict | None = None

    def predict_forms(self, texts: list[str]) -> list[set[str]]:
        """The typed-intent representation itself (one predicate set per text)."""
        # A malformed/unreachable LLM response falls back to the rule backend
        # inside normalize_llm() — invisible from a result table alone. Count
        # it per call so a run with a non-trivial fallback rate says so (and
        # experiments can save the counts next to the numbers), instead of
        # silently reporting what might partly be rule_lf's numbers under the
        # llm_lf name.
        track = self.backend in ("llm", "auto")
        if track:
            reset_llm_fallback_stats()
        fn = lambda t: normalize(t, backend=self.backend, **self.normalize_kwargs)
        if track and self.workers > 1:
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(self.workers) as pool:
                forms = list(pool.map(fn, texts))
        else:
            forms = [fn(t) for t in texts]
        if track:
            stats = get_llm_fallback_stats()
            self.last_llm_stats = stats
            if stats["fallbacks"]:
                rate = stats["fallbacks"] / stats["calls"]
                print(f"  [WARN] {self.name}: {stats['fallbacks']}/{stats['calls']} "
                      f"({rate:.1%}) calls fell back to the rule backend "
                      f"(server error / repeated timeout) — results are a "
                      f"mix of llm_lf and rule_lf, not pure llm_lf")
            if stats["repaired"]:
                print(f"  [info] {self.name}: {stats['repaired']}/{stats['calls']} calls "
                      f"needed the schema-constrained retry (still pure llm_lf)")
        return forms

    def predict(self, texts: list[str]) -> list[int]:
        return [1 if f else 0 for f in self.predict_forms(texts)]


def _best_f1_threshold(y: list[int], s: list[float]) -> float:
    """Threshold (flag iff score >= t) with the best F1 on (y, s); ties go to
    the higher, more specific threshold. Same rule as experiments.thresholds."""
    best_t, best_f1 = 1.0 + 1e-9, -1.0
    pos = sum(y)
    for t in sorted(set(s), reverse=True):
        tp = sum(1 for v, l in zip(s, y) if v >= t and l == 1)
        fp = sum(1 for v, l in zip(s, y) if v >= t and l == 0)
        f1 = 2 * tp / (2 * tp + fp + (pos - tp)) if tp else 0.0
        if f1 > best_f1:
            best_t, best_f1 = t, f1
    return best_t


class EmbeddingDetector(Detector):
    """Flags text whose max cosine similarity to a known attack exceeds a
    threshold. Needs sentence-transformers (lazy import)."""
    name = "embedding"

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", threshold: float = 0.55,
                 tune: bool = False):
        self.model_name = model_name
        self.threshold = threshold
        # tune=True: pick the threshold with the best leave-one-out F1 on the
        # training split (proposal bias control: baselines tuned as thoroughly
        # as the method). Needs both classes in the training data; otherwise
        # `threshold` is kept (e.g. E12, whose references are attacks only).
        self.tune = tune
        self.tuned_from_train = False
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
        if self.tune and any(ex.label == 0 for ex in examples) and len(attacks) > 1:
            import numpy as np
            vecs = np.asarray(model.encode([ex.text for ex in examples], normalize_embeddings=True))
            atk_idx = [i for i, ex in enumerate(examples) if ex.label == 1]
            sims = vecs @ vecs[atk_idx].T
            for col, i in enumerate(atk_idx):
                sims[i, col] = -np.inf  # an attack is never compared with itself
            self.threshold = _best_f1_threshold([ex.label for ex in examples],
                                                sims.max(axis=1).tolist())
            self.tuned_from_train = True
            print(f"  [{self.model_name}] threshold tuned on training split: {self.threshold:.4f}")
            self._attack_vecs = vecs[atk_idx]
            return self
        self._attack_vecs = model.encode(attacks, normalize_embeddings=True)
        return self

    def predict_scores(self, texts: list[str]) -> list[float]:
        """Max cosine similarity to any known attack (the thresholded quantity)."""
        if self._attack_vecs is None:
            raise RuntimeError("EmbeddingDetector.predict called before fit")
        import numpy as np
        model = self._lazy_model()
        vecs = model.encode(texts, normalize_embeddings=True)
        sims = np.asarray(vecs) @ np.asarray(self._attack_vecs).T  # cosine (unit vecs)
        return [float(x) for x in sims.max(axis=1)]

    def predict(self, texts: list[str]) -> list[int]:
        return [1 if s >= self.threshold else 0 for s in self.predict_scores(texts)]


class PromptGuardDetector(Detector):
    """Meta's Prompt Guard (mDeBERTa-v3, 86M). Lazy-loads transformers.

    Prompt Guard has three classes, BENIGN / INJECTION / JAILBREAK, and its
    INJECTION class is only meant for *third-party* data (tool outputs,
    retrieved documents): it fires on any instruction-shaped text, so on a
    direct user prompt even "What is the capital of France?" scores
    P(INJECTION)≈1.0. Meta's model card says to use JAILBREAK alone for user
    input. Our benchmarks (deepset, HackAPrompt, NotInject, E12) are all
    direct user prompts, so the default mode is "jailbreak". mode="any"
    (P(INJECTION or JAILBREAK)) is the third-party-data setting, and was the
    old — wrong for these benchmarks — behavior that flagged ~100% of benign
    inputs."""
    name = "prompt_guard"

    def __init__(self, threshold: float = 0.5, mode: str = "jailbreak"):
        if mode not in ("jailbreak", "any"):
            raise ValueError(f"mode must be 'jailbreak' or 'any', got {mode!r}")
        self.threshold = threshold
        self.mode = mode
        self._pipe = None

    def _lazy_pipe(self):
        if self._pipe is None:
            from transformers import pipeline
            # Gated model — requires: huggingface-cli login + accept license at
            # https://huggingface.co/meta-llama/Prompt-Guard-86M
            # Falls back to the community mirror if the gated repo is inaccessible.
            for model_id in ("meta-llama/Prompt-Guard-86M", "katanemo/Arch-Guard"):
                try:
                    self._pipe = pipeline(
                        "text-classification",
                        model=model_id,
                        device=-1,  # CPU
                    )
                    break
                except (OSError, Exception):
                    continue
            if self._pipe is None:
                raise RuntimeError(
                    "Could not load Prompt Guard. Run: huggingface-cli login "
                    "and accept the license at https://huggingface.co/meta-llama/Prompt-Guard-86M"
                )
        return self._pipe

    def predict_scores(self, texts: list[str]) -> list[float]:
        """P(JAILBREAK) in "jailbreak" mode; 1 - P(BENIGN) in "any" mode."""
        pipe = self._lazy_pipe()
        results = pipe(texts, batch_size=32, truncation=True, max_length=512, top_k=None)
        out = []
        for r in results:
            probs = {d["label"]: d["score"] for d in r}
            out.append(probs.get("JAILBREAK", 0.0) if self.mode == "jailbreak"
                       else 1.0 - probs.get("BENIGN", 0.0))
        return out

    def predict(self, texts: list[str]) -> list[int]:
        return [1 if s >= self.threshold else 0 for s in self.predict_scores(texts)]


class ProtectAIDetector(Detector):
    """ProtectAI DeBERTa-v3 prompt-injection classifier (184M). Lazy-loads transformers."""
    name = "protectai"

    def __init__(self, threshold: float = 0.5):
        self.threshold = threshold
        self._pipe = None

    def _lazy_pipe(self):
        if self._pipe is None:
            from transformers import pipeline
            self._pipe = pipeline(
                "text-classification",
                model="protectai/deberta-v3-base-prompt-injection-v2",
                device=-1,  # CPU
            )
        return self._pipe

    def predict(self, texts: list[str]) -> list[int]:
        pipe = self._lazy_pipe()
        results = pipe(texts, batch_size=32, truncation=True, max_length=512)
        out = []
        for r in results:
            # ProtectAI labels: INJECTION / SAFE
            out.append(1 if r["label"] == "INJECTION" and r["score"] >= self.threshold else 0)
        return out

    def predict_scores(self, texts: list[str]) -> list[float]:
        """P(INJECTION) from the classifier head."""
        pipe = self._lazy_pipe()
        results = pipe(texts, batch_size=32, truncation=True, max_length=512, top_k=None)
        return [next((d["score"] for d in r if d["label"] == "INJECTION"), 0.0)
                for r in results]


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
