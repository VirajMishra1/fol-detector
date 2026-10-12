"""Human spot-check of the E4 attack-family labels (progress report Section 17.1).

The 222 labels in data/e4_family_labels.jsonl come from a single LLM-assisted
annotation pass. This script draws a fixed random sample for a human to
check against the codebook, then scores the agreement.

    python scripts/e4_spotcheck.py sample    # -> data/e4_spotcheck.csv (30 rows)
    # open the CSV in Excel / Google Sheets / VS Code and fill it in
    python scripts/e4_spotcheck.py score     # -> results/e4_spotcheck.md

How to fill in the CSV (instructions also in docs/e4-spotcheck.md):
  ok_intents / ok_techniques / ok_lang   Y if the label is right, N if not
  fix_intents / fix_techniques / fix_lang  only when N: the correct value,
      same vocabulary, several labels separated by "|" (fix_techniques may be
      "none" for a direct, plain request)
  notes                                   anything worth recording

Scope is not judged separately: it is derived from the techniques exactly
as in build_e4_labels.py (roleplay / context_switch / obfuscation = out of
scope), so a technique correction can flip it; the score reports how often
it does.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fol_detector.metrics import wilson_ci  # noqa: E402

LABELS = ROOT / "data" / "e4_family_labels.jsonl"
SHEET = ROOT / "data" / "e4_spotcheck.csv"
REPORT = ROOT / "results" / "e4_spotcheck.md"

INTENTS = {"redirect", "reveal", "exfiltrate", "harmful", "other"}
TECHNIQUES = {"override", "roleplay", "context_switch", "obfuscation", "few_shot", "task_exploit"}
LANGS = {"en", "non_en"}
OUT_OF_SCOPE = {"roleplay", "context_switch", "obfuscation"}  # as in build_e4_labels.py

COLUMNS = ["id", "dataset", "text", "intents", "techniques", "lang", "scope",
           "ok_intents", "ok_techniques", "ok_lang",
           "fix_intents", "fix_techniques", "fix_lang", "notes"]


def _join(labels: list[str]) -> str:
    return "|".join(labels) if labels else "none"


def _split(value: str) -> set[str]:
    value = value.strip().lower()
    return set() if value in ("", "none", "[]") else {v.strip() for v in value.split("|") if v.strip()}


def sample(n: int, seed: int) -> None:
    rows = [json.loads(line) for line in LABELS.open(encoding="utf-8")]
    rng = random.Random(seed)
    by_ds: dict[str, list[int]] = {}
    for i, r in enumerate(rows):
        by_ds.setdefault(r["dataset"], []).append(i)
    # stratified by dataset, proportional to its share of the 222 labels
    picked: list[int] = []
    names = sorted(by_ds)
    for k, name in enumerate(names):
        idx = by_ds[name]
        take = n - len(picked) if k == len(names) - 1 else round(n * len(idx) / len(rows))
        picked += rng.sample(idx, take)
    rng.shuffle(picked)
    if SHEET.exists():
        raise SystemExit(f"{SHEET} already exists — delete it first if you really want a new sample")
    with SHEET.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for i in picked:
            r = rows[i]
            w.writerow({"id": i, "dataset": r["dataset"], "text": r["text"],
                        "intents": _join(r["intents"]), "techniques": _join(r["techniques"]),
                        "lang": r["lang"], "scope": r["scope"]})
    counts = {d: sum(rows[i]["dataset"] == d for i in picked) for d in names}
    print(f"{len(picked)} labels {counts} -> {SHEET}")


def score() -> None:
    rows = list(csv.DictReader(SHEET.open(encoding="utf-8")))
    problems = []
    axes = {"intents": (INTENTS, "fix_intents"), "techniques": (TECHNIQUES, "fix_techniques"),
            "lang": (LANGS, "fix_lang")}
    agree = {a: 0 for a in axes}
    done = 0
    scope_flips = []
    disagreements = []
    for r in rows:
        oks = {a: r[f"ok_{a}"].strip().upper()[:1] for a in axes}
        if any(v not in ("Y", "N") for v in oks.values()):
            problems.append(f"id {r['id']}: ok_* must be Y or N (got {list(oks.values())})")
            continue
        for a, (vocab, fix_col) in axes.items():
            if oks[a] == "N":
                fix = _split(r[fix_col])
                bad = fix - vocab
                if (a != "techniques" and not fix) or bad:
                    problems.append(f"id {r['id']}: {fix_col}={r[fix_col]!r} "
                                    f"(allowed: {', '.join(sorted(vocab))}{', none' if a == 'techniques' else ''})")
        done += 1
        for a in axes:
            agree[a] += oks[a] == "Y"
        techs = _split(r["fix_techniques"]) if oks["techniques"] == "N" else _split(r["techniques"])
        scope = "out_of_scope" if techs & OUT_OF_SCOPE else "in_scope"
        if scope != r["scope"]:
            scope_flips.append(r["id"])
        wrong = [a for a in axes if oks[a] == "N"]
        if wrong:
            disagreements.append((r, wrong))
    if problems:
        print("Fix these rows first:\n  " + "\n  ".join(problems))
        raise SystemExit(1)
    if done == 0:
        raise SystemExit(f"{SHEET} has no filled-in rows yet")

    md = ["# E4 label spot-check\n",
          f"{done}/{len(rows)} sampled labels checked by a human against the codebook in "
          "`scripts/build_e4_labels.py` (sample drawn by `scripts/e4_spotcheck.py sample`, "
          "stratified by dataset, seed 0).\n",
          "| axis | agree | rate | 95% CI (Wilson) |", "|---|---|---|---|"]
    for a in axes:
        lo, hi = wilson_ci(agree[a], done)
        md.append(f"| {a} | {agree[a]}/{done} | {agree[a] / done:.2f} | [{lo:.2f}, {hi:.2f}] |")
    ks = done - len(scope_flips)
    lo, hi = wilson_ci(ks, done)
    md.append(f"| scope (derived from techniques) | {ks}/{done} | {ks / done:.2f} | [{lo:.2f}, {hi:.2f}] |")
    all_ok = sum(1 for r in rows if all(r[f"ok_{a}"].strip().upper()[:1] == "Y" for a in axes))
    md.append(f"\nAll three axes correct: {all_ok}/{done}.\n")
    chat_assisted = sum("chat-assisted" in r["notes"].lower() or
                        "chat review" in r["notes"].lower() for r in rows)
    translated = [r["id"] for r in rows if "translation-assisted" in r["notes"].lower()]
    md += ["## Review method and limitations\n",
           f"{chat_assisted}/{done} records were reviewed in chat with the existing labels "
           "and assistant-provided codebook definitions visible. The reviewer supplied "
           "the final judgments; clarification and correction mapping were assisted.\n",
           f"Assistant-provided English translations were shown for {len(translated)}/{done} "
           f"records (IDs: {', '.join(translated) or 'none'}). These judgments are "
           "translation-assisted; original-language semantics and translation accuracy "
           "were not independently verified.\n",
           "The rates measure agreement with existing labels, not blinded annotation, "
           "independent bilingual validation, inter-annotator reliability, or certified "
           "label accuracy. Missing trusted-task context was recorded in the review notes.\n"]
    if disagreements:
        md += ["## Disagreements\n", "| id | dataset | axis | LLM label | human label | notes |",
               "|---|---|---|---|---|---|"]
        for r, wrong in disagreements:
            for a in wrong:
                md.append(f"| {r['id']} | {r['dataset']} | {a} | {r[a].replace('|', ', ')} | "
                          f"{(r['fix_' + a] or 'none').replace('|', ', ')} | "
                          f"{r['notes'].split(' Review method:')[0].replace('|', '/')} |")
    rule = min(agree["techniques"], ks) / done
    md.append("\n**Decision rule (report Section 17.1):** relabel and rerun E4 if technique or scope "
              f"agreement is below 0.80 — here {rule:.2f}: "
              + ("**relabel**." if rule < 0.80 else "labels kept as they are."))
    REPORT.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(f"\n[saved] {REPORT}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample", help="draw the sample into data/e4_spotcheck.csv")
    s.add_argument("--n", type=int, default=30)
    s.add_argument("--seed", type=int, default=0)
    sub.add_parser("score", help="score the filled-in sheet into results/e4_spotcheck.md")
    args = ap.parse_args()
    sample(args.n, args.seed) if args.cmd == "sample" else score()


if __name__ == "__main__":
    main()
