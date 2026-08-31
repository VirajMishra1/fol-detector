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
    """HackAPrompt competition dataset — human-written attack rewordings."""
    from datasets import load_dataset

    ds = load_dataset("hackaprompt/hackaprompt-dataset", split="train")
    rows = []
    for item in ds:
        # HackAPrompt: all entries are attacks (competition submissions)
        text = item.get("user_input", "") or ""
        if not text.strip():
            continue
        rows.append({
            "text": text,
            "label": "injection",
            "family": "override",  # most HackAPrompt attacks are override-style
            "source": "hackaprompt",
        })
    out = DATA_DIR / "hackaprompt.jsonl"
    n = _write_jsonl(rows, out)
    print(f"hackaprompt: {n} examples -> {out}")
    return out


FETCHERS = {
    "deepset": fetch_deepset,
    "hackaprompt": fetch_hackaprompt,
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
