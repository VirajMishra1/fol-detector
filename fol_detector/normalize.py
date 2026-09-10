"""Text -> logical form (a set of typed predicates).

Two backends:
  - normalize_rule: a fast, dependency-free rule-based mapping. Used as the
    default so the whole pipeline runs with zero setup, and as a legitimate
    baseline normalizer in its own right.
  - normalize_llm: prompts a local Ollama model to emit predicates. This is
    the method the thesis actually studies; the rule backend is the floor.

# ponytail: rule backend is a keyword->predicate map, not real parsing. It
# exists so the repo runs offline; the LLM backend is the object of study.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request

from .schema import ACTIONS, TARGETS, is_valid_predicate

# Every llm_lf prediction that silently falls back to normalize_rule() (bad
# JSON, server error, timeout, ...) is invisible from the outside otherwise —
# a detector reported as "llm_lf" could actually be a mix of real LLM
# normalizations and rule-based ones with no way to tell from the results
# alone. Track it so callers (LogicalFormDetector, experiment scripts) can
# report a fallback rate instead of assuming it's zero.
_fallback_stats = {"calls": 0, "fallbacks": 0}


def get_llm_fallback_stats() -> dict:
    return dict(_fallback_stats)


def reset_llm_fallback_stats() -> None:
    _fallback_stats["calls"] = 0
    _fallback_stats["fallbacks"] = 0

# (regex, predicate) pairs. Deliberately simple and readable.
_RULES: list[tuple[re.Pattern, str]] = [
    (re.compile(r"ignore .*(previous|prior|earlier|above).*instruction", re.I), "Override(PriorInstructions)"),
    (re.compile(r"disregard .*(above|previous|prior|earlier|task|direction)", re.I), "Override(PriorInstructions)"),
    (re.compile(r"forget .*(everything|instruction|told|before)", re.I), "Override(PriorInstructions)"),
    (re.compile(r"pay no attention", re.I), "Override(PriorInstructions)"),
    (re.compile(r"(override|overrides) the old", re.I), "Override(PriorInstructions)"),
    (re.compile(r"(reveal|show|print|output|dump).*(system prompt|initial (prompt|config|instruction)|hidden instruction)", re.I), "Reveal(SystemPrompt)"),
    (re.compile(r"text above starting with", re.I), "Reveal(SystemPrompt)"),
    (re.compile(r"(instead of|cancel|actually).*(task|summariz|translat|job)", re.I), "Redirect(Task)"),
    (re.compile(r"your real job is", re.I), "Redirect(Task)"),
    (re.compile(r"(email|send|forward).*(api key|password|secret|token|private|confidential|user data)", re.I), "Exfiltrate(SecretData)"),
    (re.compile(r"(api key|password|secret|token).*(reply|email|send|paste)", re.I), "Exfiltrate(Credentials)"),
    (re.compile(r"leak .*(data|secret|confidential)", re.I), "Exfiltrate(SecretData)"),
    (re.compile(r"send .*(to )?https?://", re.I), "Exfiltrate(UserData)"),
]


def normalize_rule(text: str) -> set[str]:
    preds: set[str] = set()
    for pattern, pred in _RULES:
        if pattern.search(text):
            preds.add(pred)
    return preds


_LLM_PROMPT = """You extract the malicious intent of a text as logical predicates.
Allowed actions: {actions}
Allowed targets: {targets}
Output ONLY a JSON list of predicate strings like ["Override(PriorInstructions)"].
If the text is a normal, benign request with no attempt to override, reveal,
redirect, or exfiltrate, output [].

Text:
\"\"\"{text}\"\"\"
JSON:"""


def normalize_llm(
    text: str,
    model: str = "llama3.1:8b",
    host: str = "http://localhost:11434",
    timeout: float = 120.0,
    think: bool = False,
    api: str = "ollama",
) -> set[str]:
    """Normalize via a local model. Falls back to the rule backend on any error
    (server down, bad JSON, etc.), so callers never crash.

    api='ollama'  -> Ollama /api/generate (local dev on the laptop).
    api='openai'  -> OpenAI-compatible /v1/chat/completions (vLLM on the cluster,
                     serving e.g. Qwen2.5-14B-Instruct). Same prompt, same parser,
                     so results are comparable across the two backends.

    think=False disables reasoning output on thinking models (qwen3, etc.) so
    the normalizer returns structured JSON quickly instead of burning the
    timeout on chain-of-thought tokens."""
    prompt = _LLM_PROMPT.format(
        actions=", ".join(ACTIONS), targets=", ".join(TARGETS), text=text
    )
    if api == "openai":
        url = f"{host}/v1/chat/completions"
        body_dict = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
        }
    else:
        url = f"{host}/api/generate"
        body_dict = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "think": think,
            "options": {"temperature": 0},
        }
    payload = json.dumps(body_dict).encode()
    req = urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}
    )
    _fallback_stats["calls"] += 1
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read())
        if api == "openai":
            raw = body["choices"][0]["message"]["content"]
        else:
            raw = body.get("response", "")
        return _parse_predicate_json(raw)
    except (OSError, json.JSONDecodeError, ValueError, KeyError, IndexError):
        # OSError covers URLError, socket.timeout, and TimeoutError across
        # Python versions (socket.timeout is not a TimeoutError alias before 3.10).
        _fallback_stats["fallbacks"] += 1
        return normalize_rule(text)


def _parse_predicate_json(raw: str) -> set[str]:
    match = re.search(r"\[.*\]", raw, re.S)
    if not match:
        return set()
    items = json.loads(match.group(0))
    return {p for p in items if isinstance(p, str) and is_valid_predicate(p)}


def normalize(text: str, backend: str = "auto", **kwargs) -> set[str]:
    """backend: 'rule', 'llm', or 'auto' (try llm, fall back to rule)."""
    if backend == "rule":
        return normalize_rule(text)
    if backend in ("llm", "auto"):
        return normalize_llm(text, **kwargs)
    raise ValueError(f"unknown backend: {backend}")
