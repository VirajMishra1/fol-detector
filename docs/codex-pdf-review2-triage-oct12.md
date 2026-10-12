# Codex second PDF review (62-page thesis, October 12, 2026): triage

Codex reviewed `docs/thesis/thesis.pdf` at commit 65e1427 and listed 64 items
(the full list was pasted into the working session). Its audit rerun passed:
10,305 checks, 74,560 rows, 0 mismatches. Nothing has been changed yet; this
file records the agreed priorities.

## Do now, before sending to the advisor (~20 items, mostly 1–3 sentences)

- Real errors or misleading statements:
  - 18: Figure 8 mixes five-split mean recall with seed-0 NotInject FPR (use seed-0 recall or say so).
  - 22: E9 classifiers keep fixed default thresholds; only retrieval methods are fitted on the source.
  - 23: C1 also tells the model the text is retrieved DATA; it is not just a source tag.
  - 59: Prompt Guard is 86M backbone + 192M embedding parameters.
  - 29: E4 technique labels are multi-label; counts exceed 222.
- Overclaiming:
  - 8, 46: headings "Almost no false alarms, even on text built to cause them", "buys specificity", "misses what it cannot name".
  - 5: "operation recognition works fairly well" is too broad.
  - 6, 13: detection vs decomposition; surface E12 exact predicate-set agreement (39/141 detected; verify).
  - 12: explanation errors can be incomplete rather than wrong.
  - 14, 15: faithfulness selection conditions; dependent predicate instances.
  - 17: exact checker only enforces extracted operations.
  - 47: a block may have no typed explanation.
- Missing framing (one paragraph each):
  - 3: evaluation covers direct prompts as well as external content.
  - 2: "task-consistent" is not "authorized" (E7 assumption).
  - 36: attacks on the normalizer itself were not separately tested.
  - 35: the rule fallback is availability recovery, not security.
  - 25: v1's benign instruction names only 4 of 6 actions (verify first).
- Layout:
  - 52: chart labels about 5–7 pt (global font bump in `scripts/make_thesis_figures.py`).
  - 54: the E12 figure and table float above their heading.

## Only for the official Schreyer submission (after the advisor reads it)

- 39: one-paragraph abstract.
- 50: Roman-numbered front matter; abstract right after the title page; body starts at page 1.
- 51: Times New Roman; title page with the graduation semester and honors-adviser information.

The student earlier said there was no template; check the Schreyer thesis guide
(https://www.shc.psu.edu/academics/thesis/index.cfm).

## Skip for now

- Already handled in the text: 10, 11, 16, 27, 64.
- Large restructuring for small gain: 42–45, 48.
- Belongs to the GitHub cleanup: 38, 57, 60, 63.
- Minor: 4, 7, 9, 19, 20, 21, 24, 26, 28, 30–34, 37, 41, 53, 55, 56, 61, 62.

## Possible new experiment (paper track, not the thesis)

- 1: a matched direct yes/no verdict from the same Qwen model on deepset,
  HackAPrompt, NotInject and E12, to isolate what the predicates add. A few
  GPU hours. Naturalistic harmless quotations (31) are future work.

Advice given: make this the last review round before sending.
