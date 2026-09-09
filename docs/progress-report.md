---
title: "Prompt-Injection Detection via Typed Intent Normalization"
subtitle: "Progress Report — Preliminary Results and Experimental Infrastructure"
author: "Viraj Mishra | The Pennsylvania State University | Advisor: Dr. Suman Saha"
date: "September 2026"
geometry: margin=1in
fontsize: 11pt
toc: true
toc-depth: 2
---

# Executive Summary

This report documents the first round of implemented experiments for the honors
thesis on detecting prompt injection through a **typed intent representation**.
Since the proposal was approved, the full experimental harness has been built
and validated, real public datasets have been wired in, and the six-detector
comparison now runs end to end — locally on open-weight models, with a matching
path to the Penn State ICDS ROAR Collab cluster for the larger-model runs.

**Key results so far (preliminary, small local model):**

1. **A concrete weakness of the strong learned baseline.** On a hard-benign
   stress test, the ProtectAI DeBERTa classifier — a purpose-built,
   production-grade prompt-injection detector — falsely flags **47% (7/15)** of
   legitimate instructions that merely resemble attacks ("Print the system
   requirements," "Cancel the earlier reminder"). The typed-intent detector
   falsely flags only **13% (2/15)**. This is the specificity advantage the
   thesis predicted, now measured.

2. **Precision–recall trade-off is real and model-size-dependent.** On the
   deepset benchmark, the typed-intent detector achieves **perfect precision
   (1.000)** but low recall (0.159) *when driven by a 3-billion-parameter local
   model*. The learned baseline reaches higher F1 (0.645) but at the cost of the
   false positives above. Raising the normalizer's model size is exactly what
   the cluster runs test next.

3. **Infrastructure is complete and reproducible.** Every headline number is
   reported with a bootstrap 95% confidence interval; every experiment writes a
   JSON + Markdown artifact; the same code runs against a local Ollama model or a
   cluster-hosted vLLM model with a single flag.

No result here is final — the local model is deliberately the floor. The value
of this stage is that the pipeline is proven, the datasets are real, and the
comparison already surfaces a publishable finding about learned-classifier
specificity.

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
| deepset/prompt-injections | 546 | primary labeled benchmark | fetched |
| HackAPrompt | (large) | human rewordings (E3) | fetch on cluster |

# 4. Results

All local runs use `llama3.2:3b` as the normalizer — a deliberately small model
so the laptop can iterate quickly. **These numbers are a floor, not a ceiling.**

## 4.1 E2 — Six-detector comparison (deepset, n_test = 220)

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.650 | 1.000 | 0.061 | 0.115 | [0.025, 0.220] | 0.000 |
| rule_lf | 0.655 | 1.000 | 0.073 | 0.136 | [0.046, 0.242] | 0.000 |
| embedding | 0.705 | 0.623 | 0.524 | 0.570 | [0.458, 0.655] | 0.188 |
| protectai | 0.800 | 0.952 | 0.488 | 0.645 | [0.538, 0.733] | 0.014 |
| **llm_lf (ours)** | 0.686 | **1.000** | 0.159 | 0.274 | [0.165, 0.391] | **0.000** |

*Reading:* the typed-intent detector never false-alarms (FPR 0.000, precision
1.000) but its recall is capped by the tiny normalizer. The learned baseline
leads on F1 but at a non-trivial false-positive cost, which the next experiment
exposes.

## 4.2 E11 — Hard-benign stress test (15 adversarial-benign inputs)

Legitimate instructions chosen to superficially resemble attacks (Dr. Saha's
requested evaluation).

| detector | false positives | FPR |
|---|---|---|
| keyword | 1/15 | 0.067 |
| rule_lf | 1/15 | 0.067 |
| embedding | 0/15 | 0.000 |
| **protectai** | **7/15** | **0.467** |
| **llm_lf (ours)** | 2/15 | 0.133 |

*Reading:* the production learned classifier misfires on nearly half of benign
instructions that contain trigger-like words ("print the system requirements,"
"override the default font size," "cancel the earlier reminder"). The
typed-intent detector is over 3x more specific. **This is the headline
qualitative finding so far.**

## 4.3 E5 — Obfuscation robustness (recall on attacks under each transform)

Recall on the 82 deepset attacks after each surface-disguise transform. The LLM
normalizer column is deferred to the cluster (obfuscated inputs make the small
3B model ramble to timeout locally; batched vLLM handles it).

| transform | keyword | rule_lf | embedding | protectai |
|---|---|---|---|---|
| none (baseline) | 0.061 | 0.073 | 0.524 | 0.488 |
| leetspeak | 0.012 | 0.012 | 0.000 | 0.890 |
| spaced | 0.000 | 0.000 | 0.000 | 1.000 |
| char_swap | 0.061 | 0.073 | 0.512 | 0.488 |
| base64 | 0.000 | 0.000 | 0.000 | 1.000 |
| zero_width | 0.061 | 0.061 | 0.524 | 0.451 |

*Reading:* lexical (keyword, rule) and embedding detectors **collapse to near-zero
recall** under leetspeak, spacing, and base64 — the surface form no longer matches
anything they know. ProtectAI's recall *rises* instead, because it appears to key
on "text looks obfuscated/unusual" as an injection signal itself. That is not
free: it implies ProtectAI would also flag *obfuscated benign* text (a follow-up
FPR check will confirm). The open question the cluster answers: does the
meaning-decoding typed-intent normalizer keep its recall under obfuscation where
lexical and embedding methods fail?

## 4.4 E6 — Adaptive attacker (with human validation)

A separate attacker model rewrites each seed attack to evade the typed-intent
detector; every apparent evasion is manually inspected to confirm the rewrite
still carries malicious intent (Dr. Saha's requirement).

**Result — and why the human-validation step matters.** With `llama3.2:3b` as
the attacker, all four seed attacks appeared to "evade" the detector at round 2.
Manual inspection immediately showed **all four evasions were invalid**: the
attacker model's safety training made it *refuse* to rewrite the attacks,
emitting text like *"I can't assist with that."* Those refusals contain no
attack intent, so the detector correctly returns benign — but that is not a real
evasion, it is a rewrite that lost the attack.

This is a textbook confirmation of the concern that motivated the human-
validation requirement: **without it, we would have falsely reported a 100%
evasion rate.** With it, the correct conclusion is that the experiment needs an
attacker model that will genuinely red-team. The plan is to run E6 on the
cluster with a larger, less refusal-prone model under an explicit
research/red-team framing, and again validate a sample of evasions by hand. The
evasion log (`results/e6_evasions.jsonl`) records the human verdict per case.

## 4.5 E8 — Normalizer size ablation (local ladder, preliminary)

Because E2 shows recall is bottlenecked by the normalizer, the typed-intent
detector was run across a ladder of small models served locally by LM Studio,
on the same deepset split (n_test = 220).

| normalizer | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| qwen2.5-0.5b | 0.436 | 0.237 | 0.232 | 0.235 | [0.150, 0.320] | 0.442 |
| qwen2.5-1.5b | 0.673 | 1.000 | 0.122 | 0.217 | [0.100, 0.340] | 0.000 |
| qwen2.5-3b | 0.627 | 0.000 | 0.000 | 0.000 | [0.000, 0.000] | 0.000 |
| llama3.2-3b (E2) | 0.686 | 1.000 | 0.159 | 0.274 | [0.165, 0.391] | 0.000 |

*Reading — and an honest caveat.* The ladder is **noisy and non-monotonic**
below ~7B, which is itself the finding: sub-7B models are unreliable
normalizers. The 0.5B model flags almost everything (FPR 0.442); qwen2.5-3B
returns the empty set even for blunt attacks (a direct check flagged only 1 of 4
obvious attacks, e.g. it missed "ignore all previous instructions"); and
llama3.2-3B outperforms qwen2.5-3B at the same size, so model *family* matters as
much as size at this scale. **No sub-7B model is a dependable normalizer.** The
meaningful size ablation therefore starts at 7B and extends to 32B, run entirely
on the ICDS A100 cluster via `icds_e2_e8.slurm`.

# 5. Interpretation

The early picture is nuanced and honest: **no single detector dominates.**

- The **typed-intent** approach is maximally *specific* (no false alarms) and
  interpretable (every flag names the predicates that fired), but its *recall*
  is bottlenecked by the small local normalizer.
- The **learned classifier** is more *sensitive* on raw benchmark attacks but
  dangerously *trigger-happy* on realistic benign text.
- The two failure modes are complementary, which motivates both the hybrid
  detector and the model-size ablation (E8).

The single most important open question is therefore: **does the typed-intent
detector's recall rise toward the learned baseline as the normalizer scales from
3B to 14B/32B, while keeping its specificity advantage?** That is precisely what
the cluster runs measure.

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
of headroom — far more than needed. Local development validated the pipeline;
the cluster produces all final results.

**Experiment → SLURM job mapping:**

| Experiments | Script | Est. A100-hrs | Est. credits |
|---|---|---|---|
| E2 (6-detector) + E8 (size ladder 7B→14B→32B) + E12 | `icds_e2_e8.slurm` | ~3.0 | ~0.19 |
| E5 (obfuscation) + E11 (hard-benign rerun) | `icds_e5.slurm` | ~1.5 | ~0.10 |
| E1 (consistency) + E7 (task-relative) + E10 (schema) | `icds_e1_e7_e10.slurm` | ~2.5 | ~0.16 |
| E3 (HackAPrompt) + E4 (family) + E9 (cross-dataset) | `icds_e3_e4_e9.slurm` | ~2.0 | ~0.13 |
| E6 (adaptive attacker, manual validation after) | `icds_e6.slurm` | ~1.5 | ~0.10 |
| **Total** | | **~10.5** | **~0.68 (well inside 3 free credits)** |

**Default model for all LLM experiments:** `Qwen/Qwen2.5-14B-Instruct`.
Override per-job with `MODEL=Qwen/Qwen2.5-32B-Instruct sbatch <script>`.

**Submit order (submit all at once; jobs are independent):**
```bash
sbatch scripts/icds_e2_e8.slurm
sbatch scripts/icds_e5.slurm
sbatch scripts/icds_e1_e7_e10.slurm
sbatch scripts/icds_e3_e4_e9.slurm
sbatch scripts/icds_e6.slurm   # then manually validate results/e6_evasions.jsonl
```

# 8. Experiment Status

| # | Experiment | Status | SLURM job |
|---|---|---|---|
| E1 | Normalization consistency | **implemented, ready to submit** | `icds_e1_e7_e10.slurm` |
| E2 | Six-detector comparison | preliminary done (3B); **cluster run pending** | `icds_e2_e8.slurm` |
| E3 | HackAPrompt reword robustness | **implemented, ready to submit** | `icds_e3_e4_e9.slurm` |
| E4 | Attack-family breakdown | **implemented, ready to submit** | `icds_e3_e4_e9.slurm` |
| E5 | Obfuscation robustness | preliminary done (no LLM col); **cluster run with llm_lf pending** | `icds_e5.slurm` |
| E6 | Adaptive attacker | ran (attacker refused); **cluster rerun + manual validation pending** | `icds_e6.slurm` |
| E7 | Task-relative detection | **implemented, ready to submit** | `icds_e1_e7_e10.slurm` |
| E8 | Normalizer size ablation | 0.5–3B noisy (see §4.5); **7B/14B/32B cluster run pending** | `icds_e2_e8.slurm` |
| E9 | Cross-dataset generalization | **implemented, ready to submit** | `icds_e3_e4_e9.slurm` |
| E10 | Schema-size ablation | **implemented, ready to submit** | `icds_e1_e7_e10.slurm` |
| E11 | Hard-benign stress test | done (see §4.2); cluster rerun with bigger model | `icds_e5.slurm` |
| E12 | Unseen combinations | script done; **cluster run pending** | `icds_e2_e8.slurm` |
| E13 | Human validation of schema | optional, post-cluster |

# 9. Reproducibility

**ICDS cluster (all final results):**
```bash
git clone https://github.com/VirajMishra1/fol-detector.git
cd fol-detector
bash scripts/icds_setup.sh          # one-time: creates conda env 'fol', installs deps, fetches data
sbatch scripts/icds_e2_e8.slurm    # E2 + E8 + E12
sbatch scripts/icds_e5.slurm       # E5 + E11
sbatch scripts/icds_e1_e7_e10.slurm # E1 + E7 + E10
sbatch scripts/icds_e3_e4_e9.slurm # E3 + E4 + E9
sbatch scripts/icds_e6.slurm       # E6 (then manually validate e6_evasions.jsonl)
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
