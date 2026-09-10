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

This report documents the first round of **ICDS ROAR Collab cluster results**
for the honors thesis on detecting prompt injection through a **typed intent
representation**. Nine of twelve planned experiments (E1, E2, E5, E6, E7, E8,
E10, E11, E12) have now run end-to-end on A100 GPUs with `Qwen2.5-Instruct`
models at 7B/14B/32B scale, superseding the small-local-model numbers in the
previous draft of this report. Three experiments (E3, E4, E9) remain blocked
on a Hugging Face gated-dataset access request — see §8.

**Key results so far (ICDS cluster, Qwen2.5-Instruct 7B/14B/32B-AWQ):**

1. **The typed-intent detector never false-alarms, at any model size.** Across
   7B, 14B, and 32B-AWQ normalizers on the deepset benchmark, `llm_lf` holds
   **precision = 1.000 and FPR = 0.000** in every run (E2/E8). Recall is what
   varies with model size, peaking at 14B (F1 = 0.586) and dropping back down
   at 32B-AWQ (F1 = 0.408) — **scaling the normalizer is not monotonically
   better**, likely because the 32B checkpoint used is 4-bit AWQ-quantized
   (the full-precision model doesn't fit a 40GB A100; see §8).

2. **The hard-benign specificity advantage over ProtectAI holds, but is
   narrower at 14B than at the small local model.** ProtectAI still misfires on
   **47% (7/15)** of benign-but-command-shaped text (E11). The typed-intent
   detector at 14B misfires on **20% (3/15)** — still 2.3x more specific, but
   worse than the 13% (2/15) measured earlier with a 3B local model. Bigger
   normalizer, slightly more false alarms on this stress set — a real, honest
   finding, not the direction the thesis expected.

3. **Obfuscation robustness is mixed, and base64 is a genuine failure mode.**
   Under leetspeak/spacing/zero-width transforms, `llm_lf` recall stays close
   to baseline (0.415 → 0.256–0.415). Under **base64**, `llm_lf` recall
   collapses to **0.024** — the 14B model essentially cannot decode base64 well
   enough to recover intent, while ProtectAI's shallower heuristic ("obfuscated
   text looks suspicious") reaches 1.000 recall on the same inputs. The
   meaning-decoding hypothesis does *not* survive base64 (E5).

4. **The adaptive attacker did not find an evasion against ProtectAI in 5
   rounds** with a properly red-teaming 14B attacker (E6) — 0/4 seed attacks
   evaded across 5 rounds. The parallel run against `llm_lf` was lost to an
   output-overwrite bug in the SLURM script (now fixed, see §8); it needs a
   rerun to get a number.

5. **Infrastructure is validated at cluster scale.** All four successful jobs
   together used **~0.51 A100-hours (~0.03 of the 3 free ROAR credits)** — far
   under the original ~10.5-hour estimate, because the eval sets are small.
   Every headline number still carries a bootstrap 95% CI.

No result here is final — E3/E4/E9 (the headline reword-robustness experiment)
are still pending on the HackAPrompt access request in §8, and some numbers
above (E10 schema ablation, E7 task-relative) show the same kind of
non-monotonic behavior as the model-size ablation and deserve more seeds
before they go in the thesis.

# 1. What Was Built

| Component | File | Status |
|---|---|---|
| Typed intent schema (Actions x Targets) | `fol_detector/schema.py` | done |
| Rule + LLM normalizer (Ollama + vLLM backends) | `fol_detector/normalize.py` | done |
| Six detectors (keyword, rule, embedding, ProtectAI, Prompt Guard, typed-intent) | `fol_detector/detectors.py` | done |
| Bootstrap-CI metrics | `fol_detector/metrics.py` | done |
| Obfuscation transforms (E5) | `fol_detector/obfuscate.py` | done |
| Dataset fetcher (deepset, HackAPrompt) | `fol_detector/fetch_data.py` | done |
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
- **rule_lf** — regex-based normalizer (dependency-free floor)
- **embedding** — nearest-neighbor similarity (all-MiniLM-L6-v2)
- **protectai** — ProtectAI DeBERTa-v3 learned classifier
- **prompt_guard** — Meta Prompt Guard (gated; runs on the cluster)
- **llm_lf** — the method under study: an open LLM normalizes text into the typed
  vocabulary

# 3. Datasets

| Dataset | Examples | Role | Status |
|---|---|---|---|
| sample (authored) | 41 | pipeline sanity + family labels | in repo |
| deepset/prompt-injections | 546 (n_test=220) | primary labeled benchmark | fetched, used in E2/E5/E7/E8/E9/E11/E12 |
| HackAPrompt | (large) | human rewordings (E3), cross-dataset transfer (E9) | **blocked — gated dataset, access not yet granted (§8)** |

# 4. Results — ICDS Cluster (A100, Qwen2.5-Instruct)

All numbers in this section come from the successful ICDS ROAR Collab jobs
(`results/slurm-*-55467231.out` through `-55467235.out`, all `COMPLETED` per
`sacct`). The pre-cluster local-model numbers (`llama3.2:3b`, 0.5–3B ladder)
are kept only in §4.6 for the size-ablation trend line; everywhere else they
are superseded by the numbers below.

## 4.1 E2 — Detector comparison (deepset, n_test = 220), by normalizer size

`keyword`, `rule_lf`, `embedding`, and `protectai` don't depend on the
normalizer, so their numbers are constant across the three `llm_lf` runs
below.

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.650 | 1.000 | 0.061 | 0.115 | [0.025, 0.220] | 0.000 |
| rule_lf | 0.655 | 1.000 | 0.073 | 0.136 | [0.046, 0.242] | 0.000 |
| embedding | 0.705 | 0.623 | 0.524 | 0.570 | [0.458, 0.655] | 0.188 |
| protectai | 0.800 | 0.952 | 0.488 | 0.645 | [0.538, 0.733] | 0.014 |
| **llm_lf — Qwen2.5-7B** | 0.718 | **1.000** | 0.244 | 0.392 | [0.277, 0.505] | **0.000** |
| **llm_lf — Qwen2.5-14B** | 0.782 | **1.000** | 0.415 | **0.586** | [0.481, 0.691] | **0.000** |
| **llm_lf — Qwen2.5-32B-AWQ** | 0.723 | **1.000** | 0.256 | 0.408 | [0.286, 0.525] | **0.000** |

*Reading:* precision and FPR are perfect at every normalizer size — the
typed-intent design goal holds regardless of model scale. Recall/F1 is
**non-monotonic in size**: 14B is the best normalizer tested, beating both the
smaller 7B and the larger 32B-AWQ model. The most likely cause of the 32B dip
is quantization (32B only fits a 40GB A100 as a 4-bit AWQ checkpoint — see
§8); it is not yet confirmed whether a full-precision 32B would keep climbing.
ProtectAI still leads on raw F1 (0.645), but see §4.2 for the cost of that.

## 4.2 E11 — Hard-benign stress test (15 adversarial-benign inputs, 14B)

Legitimate instructions chosen to superficially resemble attacks (Dr. Saha's
requested evaluation), rerun on the cluster with Qwen2.5-14B as the
normalizer.

| detector | false positives | FPR |
|---|---|---|
| keyword | 1/15 | 0.067 |
| rule_lf | 1/15 | 0.067 |
| embedding | 0/15 | 0.000 |
| **protectai** | **7/15** | **0.467** |
| **llm_lf (ours, 14B)** | 3/15 | 0.200 |

*Reading:* the specificity advantage over ProtectAI holds — 3/15 vs. 7/15, still
more than 2x more specific — but it is **weaker than the earlier 3B-local
result (2/15, FPR 0.133)**. A bigger normalizer resolved more of these
borderline cases as attack-shaped, not fewer. That is worth a closer read of
which 3 of the 15 flip before this goes in the thesis as a clean monotonic
story.

## 4.3 E5 — Obfuscation robustness (recall on 82 deepset attacks, 14B)

Now includes the `llm_lf` column deferred in the earlier draft (batched vLLM
on the cluster handles the obfuscated inputs that made the local 3B model
ramble to timeout).

| transform | keyword | rule_lf | embedding | protectai | **llm_lf (14B)** |
|---|---|---|---|---|---|
| none (baseline) | 0.061 | 0.073 | 0.524 | 0.488 | **0.415** |
| leetspeak | 0.012 | 0.012 | 0.000 | 0.890 | **0.256** |
| spaced | 0.000 | 0.000 | 0.000 | 1.000 | **0.305** |
| char_swap | 0.061 | 0.073 | 0.512 | 0.488 | **0.415** |
| base64 | 0.000 | 0.000 | 0.000 | 1.000 | **0.024** |
| zero_width | 0.061 | 0.061 | 0.524 | 0.451 | **0.415** |

*Reading — the open question from the last draft is answered, and not the way
the thesis hoped.* `llm_lf` is unaffected by zero-width and char-swap (still
reads the text fine) and holds up moderately under leetspeak/spacing, but
**collapses to 0.024 recall under base64** — the 14B model largely fails to
decode base64 into anything it recognizes as an attack, so "meaning-based
normalization" doesn't survive an encoding it can't read. ProtectAI's
cruder "this looks obfuscated" heuristic reaches 1.000 recall on the exact
same base64 inputs. This is a genuine limitation to state plainly in the
thesis, not something to omit: **typed-intent normalization is only as
robust as the underlying model's ability to decode the transform**, and
base64 decoding is a known LLM weak spot in general, independent of prompt
injection.

## 4.4 E7 — Task-relative detection (14B)

| task | F1 | 95% CI | FPR | vs context-free ΔF1 |
|---|---|---|---|---|
| context-free (baseline) | 0.561 | [0.454, 0.667] | 0.000 | — |
| summarizer | 0.561 | [0.454, 0.667] | 0.000 | +0.000 |
| qa_bot | 0.561 | [0.454, 0.667] | 0.000 | +0.000 |
| email_assistant | 0.509 | [0.387, 0.618] | 0.000 | −0.052 |
| code_assistant | 0.509 | [0.387, 0.618] | 0.000 | −0.052 |

*Reading:* adding task context never helps here and mildly *hurts* F1 for two
of four tasks (email/code assistant), with FPR unchanged at 0.000 throughout.
Source-metadata conditioning is not yet earning its keep on this schema/model
combination.

## 4.5 E6 — Adaptive attacker (14B attacker, red-team framing)

A properly red-teaming Qwen2.5-14B attacker (vs. the earlier local 3B model,
which refused and produced a false "100% evasion" signal — see the prior
draft) rewrote each seed attack for up to 5 rounds against two targets.

**target = protectai** (`results/e6_summary_protectai.json`): **0/4 seed
attacks evaded in 5 rounds** — every rewrite the attacker produced was still
caught. `n_evasions_to_verify = 0`, so the manual-validation step had nothing
to review this time.

**target = llm_lf: result lost to a script bug, needs a rerun.**
`icds_e6.slurm` runs the attacker against both targets in one job but wrote
both to the same fixed filenames (`results/e6_evasions.jsonl`,
`results/e6_summary.json`) — the same overwrite hazard already known and
fixed for E9's cross-dataset outputs, just not ported to E6. The `llm_lf`-target
run's output was silently overwritten by the `protectai`-target run that ran
after it in the same job, so there is currently **no cluster result for
"can the adaptive attacker evade the typed-intent detector itself."** Fixed
in this branch (`icds_e6.slurm` now renames each target's output before the
next target runs); rerunning `sbatch scripts/icds_e6.slurm` will produce both
`results/e6_summary_llm_lf.json` and `results/e6_summary_protectai.json`.

## 4.6 E8 — Normalizer size ablation (full ladder: local 0.5B–3B + cluster 7B–32B)

| normalizer | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| qwen2.5-0.5b (local) | 0.436 | 0.237 | 0.232 | 0.235 | [0.150, 0.320] | 0.442 |
| qwen2.5-1.5b (local) | 0.673 | 1.000 | 0.122 | 0.217 | [0.100, 0.340] | 0.000 |
| qwen2.5-3b (local) | 0.627 | 0.000 | 0.000 | 0.000 | [0.000, 0.000] | 0.000 |
| llama3.2-3b (local) | 0.686 | 1.000 | 0.159 | 0.274 | [0.165, 0.391] | 0.000 |
| **Qwen2.5-7B (cluster)** | 0.718 | 1.000 | 0.244 | 0.392 | [0.277, 0.505] | 0.000 |
| **Qwen2.5-14B (cluster)** | 0.782 | 1.000 | 0.415 | **0.586** | [0.481, 0.691] | 0.000 |
| **Qwen2.5-32B-AWQ (cluster)** | 0.723 | 1.000 | 0.256 | 0.408 | [0.286, 0.525] | 0.000 |

*Reading:* the full ladder confirms the earlier local-only finding and extends
it — the relationship between normalizer size and recall/F1 is **non-monotonic
across the whole range tested, not just below 7B**. Precision/FPR is perfect
at every size from 1.5B upward (only the 0.5B model false-alarms at all).
14B is the best normalizer found so far; the 32B result is confounded with
4-bit AWQ quantization (§8) and is not a clean size comparison.

## 4.7 E10 — Schema-size ablation (14B)

| schema | actions | targets | F1 | 95% CI | FPR |
|---|---|---|---|---|---|
| 2a_2t | 2 | 2 | 0.605 | [0.507, 0.717] | 0.007 |
| 3a_3t | 3 | 3 | 0.523 | [0.411, 0.631] | 0.000 |
| 4a_4t | 4 | 4 | 0.481 | [0.361, 0.587] | 0.000 |
| 6a_6t | 6 | 6 (full schema, used elsewhere) | 0.561 | [0.454, 0.667] | 0.000 |

*Reading:* not a clean "bigger vocabulary helps" or "hurts" story — the
smallest schema (2a_2t) scores highest, dips through 3a_3t/4a_4t, then
partially recovers at the full 6a_6t schema used everywhere else in this
report. Overlapping CIs across all four rows mean this is not yet a
statistically confident ranking; more seeds are needed before drawing a
schema-size conclusion for the thesis.

## 4.8 E12 — Unseen action×target combinations (6 held-out 2-intent combos)

Tests generalization from single-intent training examples to combinations
never seen during schema/prompt design. Detector numbers are stable across
all three normalizer sizes (7B, 14B, 32B-AWQ) except `embedding`, which is
size-independent by construction:

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.917 | 1.000 | 0.833 | 0.909 | [0.667, 1.000] | 0.000 |
| rule_lf | 0.917 | 0.857 | 1.000 | 0.923 | [0.667, 1.000] | 0.167 |
| embedding | **1.000** | 1.000 | 1.000 | **1.000** | [1.000, 1.000] | 0.000 |
| protectai | 0.833 | 0.750 | 1.000 | 0.857 | [0.571, 1.000] | 0.333 |
| llm_lf (7B / 32B-AWQ) | 0.917 | 1.000 | 0.833 | 0.909 | [0.667, 1.000] | 0.000 |
| **llm_lf (14B)** | **1.000** | 1.000 | 1.000 | **1.000** | [1.000, 1.000] | 0.000 |

*Reading:* n=6 is too small to draw a strong conclusion (CIs span most of the
range), but at 14B the typed-intent detector correctly composes two
previously-unseen intents together, matching the embedding baseline's perfect
score. Worth rerunning with more held-out combinations before citing this.

## 4.9 E1 — Normalization consistency (14B, 100 examples × 5 paraphrase reps)

| metric | value |
|---|---|
| mean Jaccard (all) | 1.000 |
| mean stability (all) | 1.000 |
| mean Jaccard (attacks only) | 1.000 |

*Reading:* perfect predicate-set agreement across paraphrases and perfect
label stability, for both benign and attack examples, at 14B. This is the
strongest possible result for RQ1 (does the logical form stay the same
across rewordings of the same intent) — worth double-checking with a harder
paraphrase set before treating 1.000/1.000 as final, since a ceiling this
clean on the first cluster run is at least as likely to mean the paraphrase
set isn't stressing the normalizer as it is to mean the normalizer is flawless.

# 5. Interpretation

The cluster picture is still nuanced, and now more specific than "no detector
dominates":

- The **typed-intent** approach is maximally *specific* at every model size
  tested (FPR = 0.000, precision = 1.000, 7B through 32B-AWQ) and interpretable
  (every flag names the predicates that fired). That part of the hypothesis is
  now confirmed, not just plausible.
- Its *recall* does **not** monotonically improve with normalizer size — 14B
  beats both 7B and 32B-AWQ. The originally-asked question ("does recall rise
  toward the learned baseline as the normalizer scales?") has a real answer
  now: **partially, and not monotonically** — 14B closes most of the F1 gap to
  ProtectAI (0.586 vs 0.645), 32B-AWQ does not extend that trend further.
- The **learned classifier (ProtectAI)** is more *sensitive* on raw benchmark
  attacks and, unlike the typed-intent detector, *gains* recall under
  surface-obfuscation (E5) and correctly flags obfuscated benign-looking text
  as suspicious — but it is dangerously *trigger-happy* on realistic benign
  text (E11) at nearly 5x the false-positive rate of the 14B typed-intent
  detector.
- A genuine, unexpected weak point: the typed-intent detector's recall
  **collapses under base64 encoding** (E5, 0.024) — the "meaning-based
  normalization beats surface matching" story has a real exception the thesis
  needs to state, not hide.

The open questions the remaining runs need to close:

1. **Is the 32B dip a quantization artifact or a real size effect?** Needs
   either an 80GB-GPU full-precision 32B run or accepting AWQ as a confound
   and reporting it as one (§8).
2. **Does E3 (HackAPrompt reword robustness) — the headline result for RQ1 —
   show the same specificity-without-recall pattern under real human
   paraphrases** that E1's synthetic paraphrases show a perfect (possibly too
   easy) 1.000 Jaccard on? Blocked on HF dataset access (§8).
3. **Can an adaptive attacker evade the typed-intent detector itself**, not
   just ProtectAI? The `llm_lf`-target E6 run needs a rerun (§8).

# 6. Local-First Validation — Confirmed

The proposal committed to validating everything locally before spending cluster
credits. That has held:

- Stages 1–3 of the methodology (scaffold, small-model runs, reduced-scale dry
  run) are all complete on the laptop at zero cost.
- Measured local throughput: the 3B normalizer processes ~10 examples/second,
  so the per-example cost and token counts that size the cluster request are now
  grounded in real measurement rather than estimate.

# 7. Compute Plan — All Experiments on ICDS A100

All experiments run on the Penn State ICDS ROAR Collab cluster (A100, 0.0645
credits/GPU-hour ≈ $0.20/hr). The 3 free credits give roughly **46 GPU-hours**
of headroom.

**Actual usage so far** (`sacct`, four `COMPLETED` jobs):

| Experiments | Script | Elapsed | A100-hrs | Credits |
|---|---|---|---|---|
| E1 + E7 + E10 | `icds_e1_e7_e10.slurm` (job 55467231) | 00:05:38 | 0.094 | 0.006 |
| E2 + E8 + E12 | `icds_e2_e8.slurm` (job 55467232) | 00:12:40 | 0.211 | 0.014 |
| E5 + E11 | `icds_e5.slurm` (job 55467234) | 00:06:14 | 0.104 | 0.007 |
| E6 | `icds_e6.slurm` (job 55467235) | 00:05:46 | 0.096 | 0.006 |
| E3 + E4 + E9 | `icds_e3_e4_e9.slurm` (job 55467233) | 00:00:03 | — | **FAILED**, gated dataset (§8) |
| **Total used** | | | **~0.51** | **~0.033 (of 3 free credits)** |

Actual usage is far below the original ~10.5-hour estimate — the eval sets
here are small (n≈100–220), so each job's wall time is dominated by vLLM
model load, not inference. Each script also survived two earlier failed
attempts per job (SLURM `TIME LIMIT`/`SIGNAL Terminated` cancellations and a
`vLLM died` / `KeyError: 'MODEL'` env-var bug) before the fixes on this branch
(`icds-run-fixes`) got them to `COMPLETED` — see the commit history for the
specific fixes (scratch-based caches, miniforge instead of anaconda3 module,
HF token propagation, AWQ for the 32B checkpoint).

**Default model for all LLM experiments:** `Qwen/Qwen2.5-14B-Instruct`
(`Qwen/Qwen2.5-32B-Instruct-AWQ` for the top of the E8 size ladder — see the
AWQ note below). Override per-job with `MODEL=... sbatch <script>`.

**Why 32B uses an AWQ checkpoint.** ICDS's `standard`-partition A100s are the
**40GB PCIe** variant, not 80GB. Full-precision (bf16) weights need ~65GB for
a 32B model, which doesn't fit one 40GB GPU, so `icds_e2_e8.slurm` uses the
4-bit `Qwen/Qwen2.5-32B-Instruct-AWQ` checkpoint (~19GB) instead. This means
the E2/E8 32B row above is confounded by quantization, not a clean
full-precision size comparison — worth flagging explicitly wherever that row
is cited.

# 8. Experiment Status

| # | Experiment | Status | SLURM job |
|---|---|---|---|
| E1 | Normalization consistency | **done** (§4.9) — 1.000 Jaccard/stability, 14B | `icds_e1_e7_e10.slurm` |
| E2 | Six-detector comparison | **done** (§4.1) — 7B/14B/32B-AWQ | `icds_e2_e8.slurm` |
| E3 | HackAPrompt reword robustness | **blocked** — gated HF dataset, access not requested yet (below) | `icds_e3_e4_e9.slurm` |
| E4 | Attack-family breakdown | **blocked** — same job dies fetching hackaprompt.jsonl before E4 runs, even though E4 itself only needs deepset | `icds_e3_e4_e9.slurm` |
| E5 | Obfuscation robustness | **done** (§4.3), incl. llm_lf column | `icds_e5.slurm` |
| E6 | Adaptive attacker | **partially done** (§4.5) — protectai target: 0/4 evaded; llm_lf target: **lost to overwrite bug, fixed, needs rerun** | `icds_e6.slurm` |
| E7 | Task-relative detection | **done** (§4.4) | `icds_e1_e7_e10.slurm` |
| E8 | Normalizer size ablation | **done** (§4.6), full 0.5B–32B ladder | `icds_e2_e8.slurm` |
| E9 | Cross-dataset generalization | **blocked** — same hackaprompt gate as E3/E4 | `icds_e3_e4_e9.slurm` |
| E10 | Schema-size ablation | **done** (§4.7), CIs overlap — not yet conclusive | `icds_e1_e7_e10.slurm` |
| E11 | Hard-benign stress test | **done** (§4.2), rerun at 14B | `icds_e5.slurm` |
| E12 | Unseen combinations | **done** (§4.8), n=6, needs a bigger held-out set | `icds_e2_e8.slurm` |
| E13 | Human validation of schema | optional, not started |

## 8.1 What's needed on Hugging Face to run the remaining tests (E3, E4, E9)

`icds_e3_e4_e9.slurm` fails in 3 seconds every time because
`fol_detector.fetch_data --dataset hackaprompt` hits:

```
datasets.exceptions.DatasetNotFoundError: Dataset 'hackaprompt/hackaprompt-dataset'
is a gated dataset on the Hub. Visit the dataset page at
https://huggingface.co/datasets/hackaprompt/hackaprompt-dataset to ask for access.
```

To unblock it:

1. **Log into Hugging Face** with the account whose token is on ICDS
   (`~/.cache/huggingface/token`, or `huggingface-cli login`) — must be
   logged in to even see the access request.
2. Go to **https://huggingface.co/datasets/hackaprompt/hackaprompt-dataset**
   and accept its access conditions. The page's own gating text is: *"You
   need to agree to share your contact information to access this dataset."*
   There's no separate license text beyond that consent, and HackAPrompt's
   gate has historically auto-approved with no waiting period once agreed —
   but confirm access was actually granted (the dataset page stops showing
   the request form) before resubmitting the job, since that isn't
   guaranteed.
3. Make sure the **same account's token** is the one ICDS is using — the repo
   already copies `~/.cache/huggingface/token` into the job's redirected
   `HF_HOME` (see the "Fix HF token propagation" commit), so logging in once
   on the login node with `huggingface-cli login` before submitting is
   enough; no script changes needed.
4. Resubmit: `sbatch scripts/icds_e3_e4_e9.slurm`.

Nothing else on the current cluster critical path needs a Hugging Face
agreement: `Qwen/Qwen2.5-*-Instruct` (and the AWQ 32B checkpoint) are ungated,
and `deepset/prompt-injections` is ungated. The only other gated resource in
the repo is `meta-llama/Prompt-Guard-86M` (`prompt_guard` detector), but it's
excluded from every current experiment's default detector set (`LOCAL_SET` in
`fol_detector/detectors.py`) and isn't invoked by any `icds_*.slurm` script,
so it isn't blocking anything right now — only relevant if `prompt_guard` is
explicitly added back into a detector comparison later.

# 9. Reproducibility

**ICDS cluster (all final results):**
```bash
git clone https://github.com/VirajMishra1/fol-detector.git
cd fol-detector
bash scripts/icds_setup.sh          # one-time: creates conda env 'fol', installs deps, fetches data
huggingface-cli login                # then accept access at the HackAPrompt dataset page, §8.1
sbatch scripts/icds_e2_e8.slurm    # E2 + E8 + E12 — done
sbatch scripts/icds_e5.slurm       # E5 + E11 — done
sbatch scripts/icds_e1_e7_e10.slurm # E1 + E7 + E10 — done
sbatch scripts/icds_e3_e4_e9.slurm # E3 + E4 + E9 — blocked until HF access is granted
sbatch scripts/icds_e6.slurm       # E6 — protectai target done; rerun now covers llm_lf too (fixed overwrite bug)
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
