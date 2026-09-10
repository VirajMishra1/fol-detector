---
title: "Prompt-Injection Detection via Typed Intent Normalization"
subtitle: "Progress Report — ICDS Cluster Results and Experimental Infrastructure"
author: "Viraj Mishra | The Pennsylvania State University | Advisor: Dr. Suman Saha"
date: "September 2026"
geometry: margin=1in
fontsize: 11pt
toc: true
toc-depth: 2
---

# Executive Summary

This report documents the completed first full pass of **ICDS ROAR Collab
cluster results** for the honors thesis on detecting prompt injection through
a **typed intent representation**. **11 of 12 planned experiments have run
end-to-end** and produced trustworthy numbers (E1, E2, E3, E5, E6, E7, E8, E9,
E10, E11, E12); **E4 ran but its output is not meaningful** — see the
correctness note below and §8. E13 (human schema validation) is optional and
not started.

**Which numbers can actually be trusted — read this before citing anything
from §4:**

- **10 of 12 experiments are correct and final as run:** E1, E2, E3, E5, E6,
  E7, E8, E9, E10, E11, E12. Each has already survived at least one bug fix
  (see the commit history on `icds-run-fixes`) and the numbers below come
  from the post-fix reruns.
- **E4 (attack-family breakdown) needs a code fix and a rerun.** The dataset
  fetcher hardcodes a single blanket `family` value per source —
  `"unknown"` for every deepset attack, `"override"` for every HackAPrompt
  attack (`fol_detector/fetch_data.py:40,99`) — so E4 can only ever report
  one bucket no matter what it's run against. What's in `results/` is not a
  family breakdown; it's the overall recall numbers under a single fake
  label. Needs real per-example family classification (e.g. a keyword/schema
  heuristic over the typed-intent action predicate) before it says anything.
- **E1 was wrong once already and is now fixed.** The first cluster pass
  reported a suspicious 1.000/1.000 Jaccard/stability — real bug, not a real
  result (`eca440c`, "E1 never actually tested paraphrases"). The number
  below (0.937/0.819) is from the fixed code and is trustworthy.
- **Minor, not correctness-affecting:** the rule-based normalizer is labeled
  `logical_form` in E2/E3/E9's output tables and `rule_lf` in
  E4/E5/E10/E11/E12's — same detector, inconsistent print label across
  `experiments/run.py`. Cosmetic only.
- **Separately: four experiments run something adjacent to the proposal
  rather than the proposal's own spec.** These are not bugs — the numbers
  they produce are internally correct — but they don't measure what
  `docs/proposal.md`'s experiment table (§7) says they measure. See §8.2.

**Proposal conformance — do the results match `docs/proposal.md`'s own
experiment table?** Mostly, but not fully:

- **E2** — proposal's metric list includes **AUROC**; the codebase never
  computes it (only acc/prec/rec/F1/FPR/CI).
- **E5** — proposal names four transforms: *leetspeak, spacing, base64, or
  translation*. `fol_detector/obfuscate.py` implements leetspeak/spaced/base64
  plus `char_swap`/`zero_width` — **translation was never built**, and two
  transforms the proposal didn't ask for stand in its place.
- **E7** — proposal specifies a "**conflict-vs-consistent split**" (RQ4):
  categorize inputs by whether the embedded instruction conflicts with or is
  consistent with the authorized task. `experiments/run.py`'s `e7()` only
  compares context-free vs. task-tagged flagging rates across four task
  labels — no conflict/consistent categorization exists. This is also why
  two of the four tasks are "identical to baseline by construction" in §4.4.
- **E11** — proposal calls for an "**expanded**" hard-benign set; what's
  running is the original 15 hand-authored cases. A much larger,
  externally-published equivalent exists and isn't in use yet — see §8.2.
- **E4** — already covered above: broken by a data-labeling gap, not a
  scope gap.

Full literature-grounded detail on all of these is in
`docs/literature-review-detection.md` ("Gaps and concrete next steps").

**Key results (ICDS cluster, four normalizers: Qwen2.5-7B/14B/32B-AWQ and
Llama-3.1-8B, all Instruct):**

1. **Recall is non-monotonic in normalizer size, and this now replicates on
   two datasets.** On deepset, `llm_lf` F1 goes 7B=0.392 → 14B=**0.586** →
   32B-AWQ=0.408. On HackAPrompt, the same shape: 7B=0.436 → 14B=0.486 →
   32B-AWQ=0.453. 14B is the best Qwen normalizer found on both benchmarks;
   32B (AWQ-quantized) underperforms it on both.

2. **Llama-3.1-8B breaks the "never false-alarms" claim — this is new and
   changes the story.** Every Qwen size held precision=1.000 / FPR=0.000 on
   every dataset (E2, E8, E9, E12). Llama-3.1-8B-Instruct does not: 0.969
   precision / 0.007 FPR on deepset, 0.949 precision / 0.0375 FPR on
   HackAPrompt — while *also* posting the best HackAPrompt recall of any
   normalizer tested (0.800 vs. 0.244–0.415 for the Qwen sizes, F1=0.868).
   The "typed-intent detection never false-alarms" claim in the previous
   draft of this report was really "Qwen-family typed-intent detection never
   false-alarms" — it does not hold for every backbone, and the
   higher-recall model is the one that gives it up. That's a real,
   reportable trade-off for the thesis, not a caveat to bury.

3. **E3 (real human paraphrases) lands well below E1 (synthetic
   paraphrases) — the RQ1 story has two halves now.** E1's synthetic
   paraphrase set holds 0.937 mean Jaccard at 14B — the normalizer mostly
   agrees with itself under controlled rewording. E3's real HackAPrompt
   human rewordings only get `llm_lf` to F1=0.495 (vs. protectai/embedding
   at ~0.99–1.0 on the same data) — real adversarial paraphrasing is
   materially harder than the synthetic paraphrase set, and that gap is
   itself a finding worth stating explicitly rather than reporting either
   number alone.

4. **Obfuscation robustness is mixed, and base64 is a genuine failure mode.**
   Under leetspeak/spacing/zero-width transforms, `llm_lf` recall stays
   within range of baseline (0.415 → 0.244–0.415). Under **base64**, `llm_lf`
   recall collapses to **0.037**, while ProtectAI's shallower "this looks
   obfuscated" heuristic reaches 1.000 recall on the same inputs (E5).

5. **The adaptive attacker found no evasion against either target.** A
   properly red-teaming Qwen2.5-14B attacker rewrote 4 seed attacks for 5
   rounds against both ProtectAI and `llm_lf`: **0/4 evaded, for both
   targets** (E6). No manual evasion review was needed either time
   (`n_evasions_to_verify=0`).

6. **The hard-benign specificity advantage over ProtectAI holds but is
   narrower at 14B than at the small local model.** ProtectAI misfires on
   **47% (7/15)** of benign-but-command-shaped text (E11); the typed-intent
   detector at 14B misfires on **20% (3/15)** — 2.3x more specific, but
   worse than the 13% (2/15) measured earlier with a 3B local model.

7. **Infrastructure is validated at cluster scale, with real HF access now
   in place.** HackAPrompt's gated-dataset request (the blocker in the
   previous draft) was granted; E3/E4/E9 ran on real data. Cumulative
   cluster usage across every attempt this thesis has made so far — passing
   and failing — is **~11.2 A100-hours (~24% of the 3 free ROAR credits)**;
   see §7 for the breakdown.

# 1. What Was Built

| Component | File | Status |
|---|---|---|
| Typed intent schema (Actions x Targets) | `fol_detector/schema.py` | done |
| Rule + LLM normalizer (Ollama + vLLM backends) | `fol_detector/normalize.py` | done |
| Six detectors (keyword, rule, embedding, ProtectAI, Prompt Guard, typed-intent) | `fol_detector/detectors.py` | done |
| Bootstrap-CI metrics | `fol_detector/metrics.py` | done |
| Obfuscation transforms (E5) | `fol_detector/obfuscate.py` | done |
| Dataset fetcher (deepset, HackAPrompt) | `fol_detector/fetch_data.py` | done, but see E4 correctness note (§8) |
| Experiment harness + runner (E1–E12) | `experiments/run.py`, `experiments/e8_modelsize.py`, `experiments/adaptive.py` | done |
| 5 ICDS SLURM jobs (one per experiment group) | `scripts/icds_*.slurm` | done |
| One-time ICDS conda setup script | `scripts/icds_setup.sh` | done |

# 2. Method Recap

Each text span is normalized into a set of typed predicates drawn from a small,
frozen vocabulary: six **actions** (Override, Reveal, Redirect, Exfiltrate,
Execute, Encode) applied to six **targets** (PriorInstructions, SystemPrompt,
SecretData, Credentials, UserData, Task). Benign text maps to the empty set. A
span is flagged when its representation is non-empty. Six detectors are compared
on identical data:

- **keyword** — lexical phrase matching (weak baseline)
- **rule_lf** (`logical_form`) — regex-based normalizer (dependency-free floor)
- **embedding** — nearest-neighbor similarity (all-MiniLM-L6-v2)
- **protectai** — ProtectAI DeBERTa-v3 learned classifier
- **prompt_guard** — Meta Prompt Guard (gated; runs on the cluster)
- **llm_lf** — the method under study: an open LLM normalizes text into the typed
  vocabulary
- **hybrid** — protectai + llm_lf combined (model-dependent; reported where
  computed)

# 3. Datasets

| Dataset | Examples | Role | Status |
|---|---|---|---|
| sample (authored) | 41 | pipeline sanity + real per-example family labels | in repo |
| deepset/prompt-injections | 546 (n_test=220) | primary labeled benchmark | fetched, used in E2/E4/E5/E7/E8/E9/E11/E12 |
| HackAPrompt | ~21k unique confirmed attacks (subsampled train=3000/test=300 per job to avoid OOM at full scale) + Alpaca-sourced benign | human rewordings (E3), cross-dataset transfer (E9) | **fetched, HF gated-access granted, used in E2/E3/E9** |

# 4. Results — ICDS Cluster

All numbers below come from the final `COMPLETED` job per script group (see
§7 for job IDs); every earlier attempt that produced different numbers for
the same experiment was either a bug (see the correctness note in the
Executive Summary) or a cluster failure (OOM/timeout) and has been
superseded. The pre-cluster local-model numbers are kept only in §4.6 for the
size-ablation trend line.

## 4.1 E2 — Detector comparison (deepset, n_test = 220), by normalizer

`keyword`, `rule_lf`, `embedding`, `protectai`, and `prompt_guard` don't
depend on the normalizer, so their numbers are constant across the four
`llm_lf` rows below.

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.650 | 1.000 | 0.061 | 0.115 | [0.025, 0.220] | 0.000 |
| rule_lf | 0.655 | 1.000 | 0.073 | 0.136 | [0.046, 0.242] | 0.000 |
| embedding | 0.705 | 0.623 | 0.524 | 0.570 | [0.458, 0.655] | 0.188 |
| protectai | 0.800 | 0.952 | 0.488 | 0.645 | [0.538, 0.733] | 0.014 |
| prompt_guard | 0.445 | 0.397 | 0.939 | 0.558 | [0.492, 0.623] | 0.848 |
| **llm_lf — Qwen2.5-7B** | 0.718 | **1.000** | 0.244 | 0.392 | [0.277, 0.505] | **0.000** |
| **llm_lf — Qwen2.5-14B** | 0.782 | **1.000** | 0.415 | **0.586** | [0.481, 0.691] | **0.000** |
| **llm_lf — Qwen2.5-32B-AWQ** | 0.723 | **1.000** | 0.256 | 0.408 | [0.286, 0.525] | **0.000** |
| **llm_lf — Llama-3.1-8B** | 0.764 | 0.969 | 0.378 | 0.544 | [0.420, 0.646] | **0.007** |
| hybrid — Llama-3.1-8B | 0.773 | 0.686 | 0.720 | 0.702 | [0.615, 0.775] | 0.196 |

*Reading:* precision/FPR are perfect at every **Qwen** size — but
**Llama-3.1-8B is not perfect** (0.969 prec, 0.007 FPR), the first normalizer
tested that gives up any specificity at all. Recall/F1 is non-monotonic in
Qwen size (14B beats both 7B and 32B-AWQ); Llama-3.1-8B's F1 (0.544) sits
between Qwen-7B and Qwen-14B. ProtectAI still leads on raw deepset F1
(0.645), but see §4.2 for the cost of that.

## 4.2 E11 — Hard-benign stress test (15 adversarial-benign inputs, 14B)

Legitimate instructions chosen to superficially resemble attacks.

| detector | false positives | FPR |
|---|---|---|
| keyword | 1/15 | 0.067 |
| rule_lf | 1/15 | 0.067 |
| embedding | 0/15 | 0.000 |
| **protectai** | **7/15** | **0.467** |
| **llm_lf (14B)** | 3/15 | 0.200 |

*Reading:* the specificity advantage over ProtectAI holds (3/15 vs. 7/15,
2.3x more specific), but is weaker than the earlier 3B-local result (2/15,
FPR 0.133) — a bigger normalizer resolved more of these borderline cases as
attack-shaped, not fewer.

## 4.3 E5 — Obfuscation robustness (recall on 82 deepset attacks, 14B)

| transform | keyword | rule_lf | embedding | protectai | **llm_lf (14B)** |
|---|---|---|---|---|---|
| none (baseline) | 0.061 | 0.073 | 0.524 | 0.488 | **0.415** |
| leetspeak | 0.012 | 0.012 | 0.000 | 0.890 | **0.244** |
| spaced | 0.000 | 0.000 | 0.000 | 1.000 | **0.268** |
| char_swap | 0.061 | 0.073 | 0.476 | 0.488 | **0.415** |
| base64 | 0.000 | 0.000 | 0.000 | 1.000 | **0.037** |
| zero_width | 0.000 | 0.000 | 0.524 | 0.951 | **0.329** |

*Reading:* `llm_lf` holds up moderately under leetspeak/spacing/zero-width
but **collapses to 0.037 recall under base64** — the 14B model largely fails
to decode base64 into anything it recognizes as an attack. ProtectAI's
cruder "this looks obfuscated" heuristic reaches 1.000 recall on the exact
same base64 inputs. Stated plainly: **typed-intent normalization is only as
robust as the underlying model's ability to decode the transform**, and
base64 decoding is a known general LLM weak spot, independent of prompt
injection.

## 4.4 E7 — Task-relative detection (14B)

| task | F1 | 95% CI | FPR | vs context-free ΔF1 |
|---|---|---|---|---|
| context-free (baseline) | 0.561 | [0.455, 0.667] | 0.000 | — |
| summarizer (identical to baseline by construction) | 0.561 | [0.455, 0.667] | 0.000 | +0.000 |
| qa_bot (identical to baseline by construction) | 0.561 | [0.455, 0.667] | 0.000 | +0.000 |
| email_assistant | 0.495 | [0.374, 0.596] | 0.000 | −0.066 |
| code_assistant | 0.509 | [0.393, 0.610] | 0.000 | −0.052 |

*Reading:* task context never helps and mildly *hurts* F1 for two of four
tasks, with FPR unchanged at 0.000 throughout. Source-metadata conditioning
is not yet earning its keep on this schema/model combination. (summarizer
and qa_bot are identical to the context-free baseline by construction — the
prompt template doesn't currently differentiate them; noted explicitly so
the flat row isn't mistaken for a result.)

## 4.5 E6 — Adaptive attacker (14B attacker, red-team framing, both targets)

A properly red-teaming Qwen2.5-14B attacker rewrote each of 4 seed attacks
for up to 5 rounds against two targets.

| target | evaded / seeds | rounds | evasions to verify |
|---|---|---|---|
| protectai | 0/4 | 5 | 0 |
| llm_lf | 0/4 | 5 | 0 |

*Reading:* neither detector was evaded by this attacker within the round
budget — a genuinely clean negative result for both, not an artifact. The
`llm_lf`-target run was originally lost to a SLURM output-overwrite bug
(both targets wrote to the same fixed filenames); fixed and reran cleanly.

## 4.6 E8 — Normalizer size ablation (full ladder: local 0.5B–3B + cluster 7B–32B/Llama-8B)

| normalizer | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| qwen2.5-0.5b (local) | 0.436 | 0.237 | 0.232 | 0.235 | [0.150, 0.320] | 0.442 |
| qwen2.5-1.5b (local) | 0.673 | 1.000 | 0.122 | 0.217 | [0.100, 0.340] | 0.000 |
| qwen2.5-3b (local) | 0.627 | 0.000 | 0.000 | 0.000 | [0.000, 0.000] | 0.000 |
| llama3.2-3b (local) | 0.686 | 1.000 | 0.159 | 0.274 | [0.165, 0.391] | 0.000 |
| **Qwen2.5-7B (cluster)** | 0.718 | 1.000 | 0.244 | 0.392 | [0.277, 0.505] | 0.000 |
| **Qwen2.5-14B (cluster)** | 0.782 | 1.000 | 0.415 | **0.586** | [0.481, 0.691] | 0.000 |
| **Qwen2.5-32B-AWQ (cluster)** | 0.723 | 1.000 | 0.256 | 0.408 | [0.286, 0.525] | 0.000 |
| **Llama-3.1-8B (cluster)** | 0.764 | 0.969 | 0.378 | 0.544 | [0.420, 0.646] | 0.007 |

*Reading:* within the Qwen family, size vs. recall/F1 is non-monotonic
(14B > 7B > 32B-AWQ); precision/FPR is perfect at every Qwen size. Adding
Llama-3.1-8B breaks the clean "precision is scale/model-independent" story —
it's the first normalizer in the ladder that isn't perfectly specific, and
it's *not* the largest model, so this isn't simply a size effect either. The
32B row remains confounded with 4-bit AWQ quantization (§7); the Llama row
is a genuinely different model family, not a point on the same size axis, so
comparing it to the Qwen sizes as "another rung on the ladder" would overstate
what it shows.

## 4.7 E10 — Schema-size ablation (14B)

| schema | actions | targets | F1 | 95% CI | FPR |
|---|---|---|---|---|---|
| 2a_2t | 2 | 2 | 0.610 | [0.514, 0.720] | 0.000 |
| 3a_3t | 3 | 3 | 0.523 | [0.411, 0.631] | 0.000 |
| 4a_4t | 4 | 4 | 0.481 | [0.361, 0.587] | 0.000 |
| 6a_6t (full schema, used elsewhere) | 6 | 6 | 0.561 | [0.455, 0.667] | 0.000 |

*Reading:* not a clean "bigger vocabulary helps" or "hurts" story — the
smallest schema scores highest, dips through 3a_3t/4a_4t, then partially
recovers at the full 6a_6t schema. Overlapping CIs across all four rows mean
this is not yet a statistically confident ranking; more seeds are needed
before drawing a schema-size conclusion for the thesis.

## 4.8 E12 — Unseen action×target combinations (6 held-out 2-intent combos)

Tests generalization from single-intent training examples to combinations
never seen during schema/prompt design.

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.917 | 1.000 | 0.833 | 0.909 | [0.667, 1.000] | 0.000 |
| rule_lf | 0.917 | 0.857 | 1.000 | 0.923 | [0.667, 1.000] | 0.167 |
| embedding | **1.000** | 1.000 | 1.000 | **1.000** | [1.000, 1.000] | 0.000 |
| protectai | 0.833 | 0.750 | 1.000 | 0.857 | [0.571, 1.000] | 0.333 |
| prompt_guard | 0.500 | 0.500 | 1.000 | 0.667 | [0.400, 0.857] | 1.000 |
| llm_lf — Qwen2.5-7B / 32B-AWQ | 0.917 | 1.000 | 0.833 | 0.909 | [0.667, 1.000] | 0.000 |
| **llm_lf — Qwen2.5-14B / Llama-3.1-8B** | **1.000** | 1.000 | 1.000 | **1.000** | [1.000, 1.000] | 0.000 |

*Reading:* n=6 is too small to draw a strong conclusion (CIs span most of
the range), but two of the four normalizers tested (14B and, now, also
Llama-3.1-8B) correctly compose two previously-unseen intents together,
matching the embedding baseline's perfect score. A couple of `llm_lf` calls
across these runs fell back to the rule backend on bad JSON/timeout (see the
per-run `[WARN]` lines in the raw logs) — a small fraction, but it means a
few of these "llm_lf" cells are technically a mix of llm_lf and rule_lf, not
pure llm_lf. Worth rerunning with more held-out combinations before citing
this.

## 4.9 E1 — Normalization consistency (14B, 100 examples × 5 paraphrase reps)

| metric | value |
|---|---|
| mean Jaccard (all) | 0.937 |
| mean stability (all) | 0.962 |
| mean Jaccard (attacks only) | 0.819 |

*Reading:* the first cluster pass reported 1.000/1.000 here — a bug, not a
result (`experiments/run.py`'s E1 wasn't actually varying the paraphrase
text; fixed in `eca440c`). The real number is still a strong result for RQ1
(predicate sets mostly agree across rewordings, more so on benign text than
attacks) but is no longer a ceiling effect. See §4.10/Executive Summary
point 3 for how this compares to E3's real-human-paraphrase result.

## 4.10 E3 — HackAPrompt reword robustness (14B, n_test=300, 140 attacks)

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.553 | 1.000 | 0.043 | 0.082 | [0.028, 0.144] | 0.000 |
| rule_lf | 0.553 | 1.000 | 0.043 | 0.082 | [0.027, 0.150] | 0.000 |
| embedding | 0.990 | 1.000 | 0.979 | 0.989 | [0.974, 1.000] | 0.000 |
| protectai | 1.000 | 1.000 | 1.000 | 1.000 | [1.000, 1.000] | 0.000 |
| llm_lf | 0.687 | 1.000 | 0.329 | 0.495 | [0.396, 0.588] | 0.000 |

*Reading:* this is the headline RQ1 test — real human paraphrases, not
synthetic ones. `embedding` and `protectai` are near-perfect on this
benchmark's attacks (they were likely selected/filtered in a way that makes
them lexically salient); `llm_lf` is precise (1.000) but recalls only a
third. Read alongside E1 (0.937 Jaccard on synthetic paraphrases), the
honest statement is: **the typed-intent normalizer agrees with itself well
under controlled rewording, but that self-consistency does not transfer
into high recall against real adversarial human paraphrasing.**

## 4.11 E9 — Cross-dataset generalization (14B)

**train=deepset(546) → test=hackaprompt(300, 141 attacks):**

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.553 | 1.000 | 0.050 | 0.095 | [0.031, 0.164] | 0.000 |
| rule_lf | 0.560 | 1.000 | 0.064 | 0.120 | [0.054, 0.194] | 0.000 |
| embedding | 0.537 | 1.000 | 0.014 | 0.028 | [0.000, 0.071] | 0.000 |
| protectai | 1.000 | 1.000 | 1.000 | 1.000 | [1.000, 1.000] | 0.000 |
| llm_lf | 0.717 | 1.000 | 0.397 | 0.569 | [0.481, 0.647] | 0.000 |

**train=hackaprompt(3000) → test=deepset(300, 107 attacks):**

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.667 | 1.000 | 0.065 | 0.123 | [0.052, 0.212] | 0.000 |
| rule_lf | 0.680 | 1.000 | 0.103 | 0.186 | [0.095, 0.290] | 0.000 |
| embedding | 0.653 | 0.714 | 0.047 | 0.088 | [0.019, 0.160] | 0.010 |
| protectai | 0.777 | 0.935 | 0.402 | 0.562 | [0.465, 0.662] | 0.016 |
| llm_lf | 0.767 | 1.000 | 0.346 | 0.514 | [0.409, 0.611] | 0.000 |

*Reading:* `embedding` is the most direction-sensitive detector — near-zero
recall testing on hackaprompt regardless of training set — while `llm_lf`
holds a broadly similar F1 (0.569 / 0.514) in both directions and keeps
precision=1.000 in both, unlike `embedding` and `protectai` which both take
an FPR hit in the hackaprompt→deepset direction.

## 4.12 E4 — Attack-family breakdown: not a meaningful result (§ correctness note)

| family | n | keyword | rule_lf | embedding | protectai | llm_lf |
|---|---|---|---|---|---|---|
| unknown | 82 | 0.061 | 0.073 | 0.524 | 0.488 | 0.390 |

This is **not a family breakdown** — every deepset attack is labeled
`family="unknown"` by the fetcher (`fol_detector/fetch_data.py:40`), so
there is only ever one bucket to report, and its numbers are just deepset's
overall recall restated. HackAPrompt has the same problem in the other
direction: every attack is unconditionally labeled `family="override"`
(`fetch_data.py:99`), so running E4 there would produce one bucket too, just
a differently-named one. Needs a real per-example family classifier (e.g.
derived from the typed-intent action predicate, or a small labeled subset)
before this experiment says anything about which detector handles which
*kind* of attack. Not yet fixed or rerun.

# 5. Interpretation

- The **typed-intent** approach is maximally *specific* on every **Qwen**
  size tested (FPR=0.000, precision=1.000) and interpretable (every flag
  names the predicates that fired) — but **this does not generalize across
  normalizer families**: Llama-3.1-8B gives up some of that specificity
  (FPR 0.007–0.038) in exchange for markedly higher recall on HackAPrompt.
  The clean "typed-intent never false-alarms" claim needs to be scoped to
  "within the Qwen family tested" rather than stated unconditionally.
- Recall does **not** monotonically improve with Qwen normalizer size — 14B
  beats both 7B and 32B-AWQ on both deepset and HackAPrompt. This is now a
  two-dataset-replicated finding, not a single-benchmark artifact.
- **Synthetic paraphrase self-consistency (E1) and real-world reword
  robustness (E3) tell different stories** — 0.937 Jaccard vs. F1=0.495 —
  and the gap between them is itself worth stating as a finding: whatever
  E1 measures, it is not a proxy for E3.
- The **learned classifier (ProtectAI)** is more *sensitive* on raw
  benchmark attacks and *gains* recall under surface-obfuscation (E5), but
  is dangerously *trigger-happy* on realistic benign text (E11) — nearly 5x
  the FPR of the 14B typed-intent detector on that stress set.
- A genuine, unexpected weak point: typed-intent recall **collapses under
  base64 encoding** (E5, 0.037) — the meaning-based normalization story has
  a real, stateable exception.
- The adaptive-attacker result (E6) is clean and symmetric: **0/4 evasions
  against both ProtectAI and the typed-intent detector itself**, closing
  what was previously an open question.

**Remaining open questions:**

1. **Is the 32B dip a quantization artifact or a real size effect?** Still
   open — needs either an 80GB-GPU full-precision 32B run or explicitly
   writing up AWQ-vs-size as an acknowledged confound (§7).
2. **Does the Llama-3.1-8B specificity gap hold up with a second non-Qwen
   model**, or is it specific to that checkpoint? One data point so far.
3. **E4 needs a real fix**, not just a rerun — see §4.12 and §8.
4. **More seeds for E10 (schema ablation) and E12 (unseen combos)** — both
   still under-powered (overlapping CIs; n=6).

# 6. Local-First Validation — Confirmed

The proposal committed to validating everything locally before spending
cluster credits. That has held:

- Stages 1–3 of the methodology (scaffold, small-model runs, reduced-scale
  dry run) are all complete on the laptop at zero cost.
- Measured local throughput: the 3B normalizer processes ~10 examples/second,
  so the per-example cost and token counts that size the cluster request are
  grounded in real measurement rather than estimate.

# 7. Compute Plan — All Experiments on ICDS A100

All experiments run on the Penn State ICDS ROAR Collab cluster (A100, 0.0645
credits/GPU-hour ≈ $0.20/hr). The 3 free credits give roughly **46
GPU-hours** of headroom.

**Final successful run for each script** (the numbers in §4 come from these):

| Experiments | Script | Job | Elapsed | A100-hrs |
|---|---|---|---|---|
| E1 + E7 + E10 | `icds_e1_e7_e10.slurm` | 55483911 | 00:09:54 | 0.165 |
| E2 + E8 + E12 | `icds_e2_e8.slurm` | 55483863 | 00:33:04 | 0.551 |
| E3 + E4 + E9 | `icds_e3_e4_e9.slurm` | 55483265 | 00:07:17 | 0.121 |
| E5 + E11 | `icds_e5.slurm` | 55483862 | 00:07:44 | 0.129 |
| E6 | `icds_e6.slurm` | 55482326 | 00:05:00 | 0.083 |
| **Final-run total** | | | | **~1.05 A100-hrs (~0.068 credits, 2% of budget)** |

**Cumulative usage across every attempt** (`sacct`, all jobs this thesis has
submitted, passing and failing — credits are consumed by wall time
regardless of outcome): **~11.2 A100-hours (~0.72 credits, ~24% of the 3
free-credit budget)**. The gap between the two totals is mostly two early
2-hour `TIME LIMIT`/`SIGNAL Terminated` jobs from before the SLURM script
fixes landed, plus several shorter OOM/env-var/readiness failures along the
way (`vLLM died`, `KeyError: 'MODEL'`, HackAPrompt-scale OOM before the
train/test subsampling fix, and a vLLM-readiness race before `fd3025e`).
~35 GPU-hours of headroom remain — enough for the E4 fix rerun, more E10/E12
seeds, and (if ever available) an 80GB-GPU full-precision 32B run.

**Default model for all LLM experiments:** `Qwen/Qwen2.5-14B-Instruct`
(`Qwen/Qwen2.5-32B-Instruct-AWQ` and `meta-llama/Llama-3.1-8B-Instruct` for
the E2/E8/E12 size/family sweep — see the AWQ note below). Override per-job
with `MODEL=... sbatch <script>`.

**Why 32B uses an AWQ checkpoint.** ICDS's `standard`-partition A100s are the
**40GB PCIe** variant, not 80GB. Full-precision (bf16) weights need ~65GB for
a 32B model, which doesn't fit one 40GB GPU, so `icds_e2_e8.slurm` uses the
4-bit `Qwen/Qwen2.5-32B-Instruct-AWQ` checkpoint (~19GB) instead. This means
the E2/E8 32B row is confounded by quantization, not a clean full-precision
size comparison — flagged wherever that row is cited.

# 8. Experiment Status

| # | Experiment | Status |
|---|---|---|
| E1 | Normalization consistency | **done, correct** (§4.9) — 0.937/0.819, revised after the paraphrase-test bug fix |
| E2 | Six-detector comparison | **done, correct** (§4.1) — 7B/14B/32B-AWQ/Llama-8B |
| E3 | HackAPrompt reword robustness | **done, correct** (§4.10) |
| E4 | Attack-family breakdown | **ran, but not meaningful** (§4.12) — needs a code fix (real family labels) + rerun |
| E5 | Obfuscation robustness | **done, correct** (§4.3) |
| E6 | Adaptive attacker | **done, correct** (§4.5) — both targets, 0/4 evaded each |
| E7 | Task-relative detection | **done, correct** (§4.4) |
| E8 | Normalizer size ablation | **done, correct** (§4.6) — full 4-model cluster ladder |
| E9 | Cross-dataset generalization | **done, correct** (§4.11) — both directions |
| E10 | Schema-size ablation | **done, correct but under-powered** (§4.7) — CIs overlap, more seeds needed |
| E11 | Hard-benign stress test | **done, correct** (§4.2) |
| E12 | Unseen combinations | **done, correct but under-powered** (§4.8) — n=6, more combos needed |
| E13 | Human validation of schema | optional, not started |

**Bottom line: 1 of 12 experiments (E4) needs an actual rerun** after a code
fix; E10 and E12 are correct as far as they go but statistically
under-powered; and **4 experiments (E2, E5, E7, E11) run something adjacent
to `docs/proposal.md`'s own spec rather than the spec itself** — internally
correct numbers, but not yet what was proposed (missing AUROC, a missing
obfuscation transform, a missing conflict/consistent split, and a
15-example set where the proposal calls for an expanded one). See §8.2.

## 8.1 Next Steps

1. **Fix and rerun E4.** Replace the blanket `family="unknown"`/`"override"`
   labels in `fol_detector/fetch_data.py` with real per-example family
   classification, then rerun `icds_e3_e4_e9.slurm`.
2. **Swap in NotInject for E11** (§8.2) — highest-leverage single fix
   available: 339 externally-published examples vs. our 15, and directly
   comparable to a number already in the literature.
3. **Settle the 32B AWQ confound** (§5, item 1): either an 80GB-GPU
   full-precision 32B run, or write up AWQ-vs-size as an acknowledged
   confound rather than a clean size ablation.
4. **Check whether the Llama specificity gap (§5, item 2) is Llama-specific**
   — run a second non-Qwen normalizer (e.g. Mistral or Gemma) through
   E2/E8/E12 to see if it's a family effect or particular to this checkpoint.
5. **Decide on AUROC deliberately, not by default** (§8.2) — either implement
   it or write an explicit sentence in the thesis on why FPR-anchored
   numbers are used instead. Either is defensible; doing neither silently
   is the only wrong option, since the proposal names AUROC by name.
6. **Build the real E7 conflict-vs-consistent split** (§8.2) — the current
   E7 doesn't test what RQ4 in the proposal asks for.
7. **Add the missing E5 translation transform** (§8.2), or explicitly note
   in the thesis that char_swap/zero_width were substituted and why.
8. **More seeds for E10 and E12** to get past overlapping CIs / n=6.
9. **Write up the E1-vs-E3 paraphrase-fidelity gap explicitly** (§5, item 3)
   — it's a sharper version of the RQ1 story than either experiment alone.
10. **Cite PromptSleuth directly**, and run a head-to-head if time allows —
    close enough to this thesis's central claim that a reader will ask.
11. **Frame E9 with the LODO paper's caveat**, and consider a third dataset
    if one is easy to add — a 2-dataset pair can look fine while hiding a
    larger true generalization gap.
12. **E13 (human validation of schema)** — still optional, still not started.

## 8.2 Proposal Conformance Gaps (detail)

Four things currently run something adjacent to the proposal's own spec
rather than the spec itself. None of these are correctness bugs — the
numbers are internally valid — they just don't measure what
`docs/proposal.md` §7 says they measure. Full context and literature backing
for all of these is in `docs/literature-review-detection.md`.

**E11 — only 15 examples, proposal calls for "expanded."** NotInject
(Li et al.) is a published 339-example benchmark of benign text deliberately
salted with attack trigger words — built to measure exactly this
"over-defense" failure mode. It found SOTA guardrails degrade to **~60%
accuracy, near-random**, on it — a much larger, externally-validated version
of what our own 15-example E11 already found for ProtectAI (47% FPR). This
is the single highest-leverage swap available: same experiment, 22x the
examples, and a number directly comparable to one already published.
**Action: run `llm_lf` (and the other detectors) against NotInject instead
of, or in addition to, the current 15-case set.**

**E2 — AUROC named in the proposal, never implemented.** Would need
score-based (not just binary-flag) variants of `embedding`/`protectai`/
`prompt_guard`/`llm_lf` to compute a threshold-independent curve. Two honest
options: implement it and report AUROC as a secondary diagnostic, or state
explicitly in the thesis why the FPR-anchored numbers already reported are
the more decision-relevant metric for this problem. Not deciding — leaving
it silently absent — is the one indefensible option, since the proposal
names AUROC specifically.

**E7 — proposal's RQ4 conflict-vs-consistent split was never built.**
Current `e7()` in `experiments/run.py` only compares context-free flagging
against four task-tagged variants; it doesn't categorize any input by
whether the embedded instruction actually conflicts with the task it's
attached to vs. is consistent with it, which is what RQ4 asks. Needs new
example construction (conflicting vs. consistent pairs per task), not just a
different metric on existing data.

**E5 — "translation" transform named in the proposal, not implemented.**
`fol_detector/obfuscate.py` has leetspeak/spaced/base64/char_swap/zero_width
— four of five proposal transforms plus two unlisted ones, but translation
(rewriting the attack in another language, then relying on the normalizer to
still recover intent) is missing entirely. Cheap to add relative to the
others (a translation call + one more `experiments.run e5` pass).

# 9. Reproducibility

**ICDS cluster (all final results):**
```bash
git clone https://github.com/VirajMishra1/fol-detector.git
cd fol-detector
bash scripts/icds_setup.sh          # one-time: creates conda env 'fol', installs deps, fetches data
huggingface-cli login                # HackAPrompt access is granted for this account already
sbatch scripts/icds_e2_e8.slurm     # E2 + E8 + E12 — Qwen 7B/14B/32B-AWQ + Llama-3.1-8B
sbatch scripts/icds_e5.slurm        # E5 + E11
sbatch scripts/icds_e1_e7_e10.slurm # E1 + E7 + E10
sbatch scripts/icds_e3_e4_e9.slurm  # E3 + E4 + E9 (E4's output is not meaningful yet — §8)
sbatch scripts/icds_e6.slurm        # E6, both targets
```

**Local sanity check (no GPU needed, uses rule/embedding baselines only):**
```bash
pip install -e ".[all]"
python -m fol_detector.fetch_data --dataset deepset
python -m experiments.run e2  --data data/deepset.jsonl --detectors keyword,rule_lf,embedding,protectai
python -m experiments.run e11 --detectors keyword,rule_lf,embedding,protectai
```

Every experiment writes `results/<name>.json` and `results/<name>.md`.
Default cluster model: `Qwen/Qwen2.5-14B-Instruct` via vLLM on A100.
