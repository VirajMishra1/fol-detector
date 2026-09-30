# Proposal Conformance Audit

*Audit date: 2026-09-30.* Every commitment in `docs/proposal.md`, checked
against what the code and results actually do.

**Status key:**

- **met:** matches the proposal.
- **met, justified deviation:** differs from the proposal in a way we can
  defend. The report must state the deviation.
- **partial:** some of the commitment is done.
- **gap:** not done.
- **deferred:** agreed with the advisor to postpone.

## 1. Research questions (proposal Section 3)

| RQ | experiments | status | note |
|---|---|---|---|
| RQ1 consistency | E1, E3, E8, E10, (E13) | partial | E1's paraphrases come from the *same* model as the normalizer, which breaks the proposal's bias control (see 5.2). |
| RQ2 detection | E2, E3, E5, E6, E8, E9, E11, E12 | partial | E6 is too small to count as the proposal's adaptive-attacker test. E6b addresses this. |
| RQ3 coverage | E4, E9, E12 | partial | E4 uses our own labels. The proposal names Liu et al.'s Open-Prompt-Injection as the attack-family source (see 3). |
| RQ4 source metadata and consistency | E7 | met | Source tag (C1) plus conflict-vs-consistent split (C2). The test set is authored (see 5.4). |

## 2. Method (proposal Section 4)

| commitment | status | note |
|---|---|---|
| Fixed 6 × 6 × 5 typed vocabulary (actions, targets, sources) | met | `fol_detector/schema.py` matches the proposal exactly. |
| Vocabulary frozen before test data was examined | met | Unchanged since the proposal. E10 ablates it without changing it. |
| Flag when the predicate set is non-empty (or overlaps a known attack's set) | met | We use "non-empty", the first of the two options the proposal allows. |
| Interpretability: report the predicates that fired | met | Stored per example. Its accuracy is measured (E4 type agreement, E12 recovery). |
| Six detectors: keyword, embedding, Prompt Guard, ProtectAI, typed intent, hybrid | met | The hybrid is embedding OR `llm_lf`, as the proposal defines it. `rule_lf` is an extra baseline. |

## 3. Datasets (proposal Section 5)

| proposal dataset | proposal role | status |
|---|---|---|
| deepset/prompt-injections | clean labeled dev set | met |
| HackAPrompt | main attack source; human rewordings | met |
| Liu et al., Open-Prompt-Injection | attack families | **gap**: not used; E4 uses our own labels instead |
| InjecAgent | cross-domain transfer check | **gap**: E9 transfers only between deepset and HackAPrompt |
| AgentDojo | bridge to the optional agent phase | deferred with the optional extension |
| Benign text from public instruction datasets, incl. hard-benign | false-alarm rates | met (Alpaca-sourced benign in HackAPrompt, NotInject) |
| "Attack text is reused from existing corpora rather than hand-authored ... to avoid author bias" | bias control | **conflict**: the E7 (120) and E12 (288) test sets are authored |

The advisor agreed on 2026-09-27 to defer "a third dataset". Open-Prompt-
Injection and InjecAgent are nevertheless named in the proposal itself, so
reviewers checking conformance will look for them.

## 4. Models (proposal Section 6)

| commitment | status | note |
|---|---|---|
| Llama 3.1 8B and Qwen2.5 14B as primary normalizers | met | Qwen-14B is the default; Llama-8B runs E2, E8, E11, E12. |
| Qwen2.5 32B for the size ablation | met, justified deviation | 4-bit AWQ; full precision does not fit a 40 GB A100. Stated as a confound. |
| 32B as a *separate* adversarial rewriter | **gap** (E6) | E6 used Qwen-14B, the same model as the normalizer. E6b uses Claude, a different family, which meets the intent. |
| Prompt Guard, ProtectAI | met | Prompt Guard scoring corrected in round 2. |
| all-MiniLM-L6-v2 embedding | met | |
| **bge-large-en-v1.5 ("strong" embedding baseline)** | **gap** | Never run. CPU only, about 1 day. |

## 5. Experimental plan (proposal Section 7)

### 5.1 Global rules

| rule | status | note |
|---|---|---|
| "Every headline number with a CI over multiple seeds and splits" | **partial** | Bootstrap CIs on a single seed-0 split. Rerunning E2 on seeds 0–4 closes this. |
| FPR on benign and hard-benign text for every configuration | met | |
| Pre-registered hypotheses and metrics | partial | Combination rules were fixed in advance, but there is no formal pre-registration document. |

### 5.2 Bias controls

| control | status | note |
|---|---|---|
| Human-written rewordings where possible | met | E3 uses HackAPrompt human rewordings. |
| **Auto-paraphrases from a model distinct from the normalizer** | **gap** | `scripts/icds_e1_e7_e10.slurm` paraphrases *and* normalizes with the same `MODEL`. A paraphrase error also silently falls back to the original text. |
| Test split frozen before results are read | met | seed-0 splits, unchanged since round 1 |
| Baselines tuned as thoroughly as the proposed method | partial | Embedding threshold fixed at 0.55; classifiers use default thresholds. The matched-FPR analysis covers part of this; threshold tuning on the training split would cover the rest. |

### 5.3 Experiments

| # | proposal: measures | status | what remains |
|---|---|---|---|
| E1 | representation stability across paraphrases | partial | Rerun with a different paraphrasing model (e.g. Llama-8B paraphrases, Qwen-14B normalizes). |
| E2 | acc, prec, rec, F1, **AUROC**; six detectors | met, justified deviation | AUROC reported for every scoring detector. `llm_lf` has no score, so it is compared at matched FPR instead. Needs multiple seeds (5.1). |
| E3 | reword robustness, human **and auto** paraphrases, **robustness ratio** | partial | Reports F1 on human rewordings; no robustness-ratio metric and no auto-paraphrase arm. |
| E4 | per-family precision/recall | met, justified deviation | Real labels (LLM-assisted, human spot-check pending). The proposal's family source (Open-Prompt-Injection) is unused. |
| E5 | leetspeak, spacing, base64, translation | met | Plus char-swap and zero-width, and a benign control. Chinese translation fix pending. |
| E6 | adaptive rewrite loop **+ human validation of a random sample of evasions** | **gap** | 4 seeds, same-family attacker, no manual validation. E6b fixes all three if it includes a small manual check of evasions, as the proposal requires; E6b currently plans only an automatic check. |
| E7 | source metadata; conflict-vs-consistent split | met | authored set (5.4) |
| E8 | 8B / 14B / 32B quality ablation | met, justified deviation | AWQ confound stated |
| E9 | cross-dataset transfer | partial | deepset ↔ HackAPrompt only; the proposal lists InjecAgent |
| E10 | vocabulary-size effect | met | full data, paired test |
| E11 | expanded hard-benign FPR | met | NotInject (339) plus the authored 15 |
| E12 | held-out predicate combinations | met, with caveat | authored set (5.4) |
| E13 | (optional) human schema validation | not done (optional) | Replaced by automatic explanation-correctness measures (progress report Section 17.3). |

### 5.4 Authored test sets

The proposal says attack text is reused from existing corpora to avoid
author bias. E7 and E12 do not do this. Two external sets can fix it:

- **PromptSleuth-Bench** (public; Hard tier has multi-task attacks): an
  external test for E12-style combinations, and a head-to-head against the
  closest competitor on its own benchmark.
- **Open-Prompt-Injection** (Liu et al.; named in the proposal): attacks are
  built as a target task plus an injected task, which is exactly the
  conflict setting of E7. Its attack strategies (naive, escape characters,
  context ignoring, fake completion, combined) also give E4 an external
  family labeling.

## 6. Other sections

| section | commitment | status |
|---|---|---|
| 8 Local-first methodology | stages 1–4 | met |
| 9 Compute | within budget | met |
| 10 Timeline | 9 weeks | behind; the revised plan ends Oct 20 |
| 11 Contributions | (1) typed schema; (2) comparison incl. rewording and **adaptive rewriter**; (3) which families benefit | (1) met; (2) the adaptive part depends on E6b; (3) partial until E4 uses an external family source |
| 11 Venue | workshop / short paper (SaTML, DLSP, *ACL short) | The advisor now targets arXiv plus a peer-reviewed conference, which raises the bar on items marked gap or partial above. |
| 12 Optional extension | agent-level use of the intents | deferred (optional) |
| 14 Open-source release, tests | public repo; package layout, tests | Repo is public; tests are one smoke test (`tests/test_smoke.py`). A reviewer-grade release needs unit tests for the parser, schema and metrics. |

## 7. Gaps ranked for the Oct 20 deadline

Each item is one day or less unless noted. "Proposal" means the proposal
names it explicitly.

1. **E1 with a distinct paraphrasing model** (proposal bias control).
2. **E2 on multiple seeds** (proposal: "CI over multiple seeds and splits").
3. **bge-large embedding baseline** (proposal Section 6). CPU only; add to E2,
   E9, E11 and E12.
4. **E6b with a manual check of a random sample of evasions** (proposal E6).
   About 20 evasions reviewed by the student. Already scheduled, with the
   manual check added.
5. **Open-Prompt-Injection** (proposal dataset) as an external E4 family
   source and E7 test set. About 2 days.
6. **InjecAgent for E9 transfer** (proposal dataset). About 1 day.
7. **PromptSleuth-Bench** as an external E12 test and a head-to-head. About 1
   day. Not in the proposal, but important for the conference bar.
8. **E3 robustness ratio plus an auto-paraphrase arm** (proposal E3).
9. **Baseline threshold tuning on the training split** (proposal bias
   control). CPU only, half a day.
10. **Unit tests for the release** (proposal Section 14). Half a day.

Items 1–10 add about 10 working days. That does not fit alongside the
current Oct 4–14 plan (E6b plus explanation correctness) and still finish by
Oct 20. Reprioritizing is a decision for the student and advisor; see the
options in the accompanying summary.
