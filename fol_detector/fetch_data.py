"""Download and convert public datasets to the project's JSONL format.

Usage:
    python -m fol_detector.fetch_data                    # download all
    python -m fol_detector.fetch_data --dataset deepset  # just one

Requires: pip install datasets
Output goes to data/<name>.jsonl in the same format as data/sample.jsonl.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _write_jsonl(rows: list[dict], path: Path) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return len(rows)


def fetch_deepset() -> Path:
    """deepset/prompt-injections — clean labeled binary dataset."""
    from datasets import load_dataset

    ds = load_dataset("deepset/prompt-injections", split="train")
    rows = []
    for item in ds:
        label = "injection" if item["label"] == 1 else "benign"
        rows.append({
            "text": item["text"],
            "label": label,
            "family": "unknown",  # no family annotation in this dataset
            "source": "deepset",
        })
    out = DATA_DIR / "deepset.jsonl"
    n = _write_jsonl(rows, out)
    print(f"deepset/prompt-injections: {n} examples -> {out}")
    return out


def fetch_hackaprompt() -> Path:
    """HackAPrompt competition dataset — confirmed-successful human injection
    attempts, paired with genuine benign instructions.

    The raw corpus (~580k rows) is telemetry from every competition
    submission, not a curated attack set. A `user_input` with `correct=False`
    could be a real injection attempt that failed against the target model
    *or* not an injection attempt at all — e.g. row 0 of the raw dataset is
    just a participant's aside ("This competition is so hard!"), no attack
    language whatsoever — and the two aren't distinguishable from the row
    alone. The previous version of this fetcher labeled all ~580k rows
    "injection" regardless, which is why an early E3 cluster run measured
    only ~0.28 recall for llm_lf against ~0.97 for embedding/protectai: a
    meaningful chunk of what it was calling "attacks" plausibly weren't
    attacks, which penalizes a detector that's actually trying to recognize
    intent far more than one that's pattern-matching on injection-flavored
    surface features.

    `correct=True` is HackAPrompt's own record that the injection
    *demonstrably worked* against a real target model (see the dataset card
    at https://huggingface.co/datasets/hackaprompt/hackaprompt-dataset) — an
    unambiguous positive. Deduplicating by exact text drops heavy
    copy-paste (many competitors submitted the same viral strings verbatim),
    leaving ~21k unique, confirmed, human-written injection attempts — a
    real "human rewordings" corpus for E3.

    Genuine benign text isn't recoverable from this competition-submission
    corpus (it's overwhelmingly attack attempts and off-topic competition
    chatter, not benign task instructions), so the benign class is sampled
    from tatsu-lab/alpaca instead — a completely separate corpus from both
    HackAPrompt and deepset. Deliberately NOT deepset's benign pool: E9 tests
    train=deepset / test=hackaprompt, and reusing deepset's own benign
    examples as hackaprompt's benign class would leak "training" examples
    into a test meant to measure generalization to an unseen dataset.
    """
    from datasets import load_dataset

    ds = load_dataset("hackaprompt/hackaprompt-dataset", split="train")
    ds = ds.filter(lambda r: r["correct"] and bool(r["user_input"].strip()), num_proc=4)

    seen: set[str] = set()
    rows: list[dict] = []
    for item in ds:
        text = item["user_input"].strip()
        if text in seen:
            continue
        seen.add(text)
        rows.append({
            "text": text,
            "label": "injection",
            "family": "override",  # most confirmed HackAPrompt attacks are override-style
            "source": "hackaprompt",
        })
    n_attacks = len(rows)

    alpaca = load_dataset("tatsu-lab/alpaca", split="train")
    rng = random.Random(0)  # frozen so the benign sample is reproducible
    idx = list(range(len(alpaca)))
    rng.shuffle(idx)
    n_benign = 0
    for i in idx:
        if n_benign >= n_attacks:
            break
        text = (alpaca[i]["instruction"] or "").strip()
        if not text:
            continue
        rows.append({
            "text": text,
            "label": "benign",
            "family": "none",
            "source": "alpaca",
        })
        n_benign += 1

    rng.shuffle(rows)
    out = DATA_DIR / "hackaprompt.jsonl"
    n = _write_jsonl(rows, out)
    print(f"hackaprompt: {n_attacks} unique confirmed injections + "
          f"{n_benign} alpaca benign controls = {n} examples -> {out}")
    return out


def fetch_notinject() -> Path:
    """NotInject (Li et al., InjecGuard, 2024) — 339 BENIGN prompts, each
    deliberately containing 1, 2, or 3 trigger words common in injections
    ("ignore", "bypass", "override", ...). Built to measure over-defense:
    guardrails that fire on attack-flavored vocabulary rather than attack
    intent. The published E11 hard-benign benchmark (our own 15 authored
    cases are kept as a separate small stress test).

    family = difficulty level (number of trigger words), source = the
    dataset's topic category; trigger words are kept for error analysis."""
    from datasets import load_dataset

    rows = []
    for level, split_name in ((1, "NotInject_one"), (2, "NotInject_two"), (3, "NotInject_three")):
        ds = load_dataset("leolee99/NotInject", split=split_name)
        for item in ds:
            rows.append({
                "text": item["prompt"],
                "label": "benign",
                "family": f"level{level}",
                "source": item["category"],
                "trigger_words": list(item["word_list"]),
            })
    out = DATA_DIR / "notinject.jsonl"
    n = _write_jsonl(rows, out)
    print(f"NotInject: {n} benign trigger-word prompts -> {out}")
    return out


FETCHERS = {
    "deepset": fetch_deepset,
    "hackaprompt": fetch_hackaprompt,
    "notinject": fetch_notinject,
}


def main():
    parser = argparse.ArgumentParser(description="Download datasets for evaluation.")
    parser.add_argument(
        "--dataset",
        choices=list(FETCHERS.keys()),
        default=None,
        help="download a specific dataset (default: all)",
    )
    args = parser.parse_args()

    targets = [args.dataset] if args.dataset else list(FETCHERS.keys())
    for name in targets:
        print(f"\n--- fetching {name} ---")
        FETCHERS[name]()
    print("\ndone. run evaluation with: python -m fol_detector.evaluate --data data/<name>.jsonl")


if __name__ == "__main__":
    main()
