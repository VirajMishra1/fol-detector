---
title: "Detecting Prompt Injection through Typed Logical-Form Normalization"
subtitle: "Computer Science Honors Thesis — Research Proposal"
author: "Viraj Mishra | The Pennsylvania State University | Advisor: Dr. Suman Saha"
date: "August 2026"
geometry: margin=1in
fontsize: 11pt
linkcolor: blue
urlcolor: blue
toc: true
toc-depth: 2
---

# Abstract

Prompt injection is one of the central security problems in language-model
systems: models process trusted instructions and untrusted data in the same
textual channel, and cannot reliably tell them apart. This proposal presents a
focused, empirical study of whether a *typed logical-form representation* of
attacker intent improves the detection of explicit prompt-injection attacks,
particularly under paraphrase and adaptive rewording, relative to keyword and
embedding baselines. The project is scoped to be completed with open-weight
models and modest compute, developed and validated locally before any paid
cluster usage, and is designed from the outset to yield a publishable result —
including the negative or mixed outcomes that a rigorous comparison may produce.
We describe the representation, the datasets, the models, a twelve-experiment
evaluation plan, a local-first development methodology, and a concrete compute
budget for the Penn State ICDS ROAR Collab cluster.

# 1. Motivation and Problem Domain

Language models are increasingly deployed in agentic systems that read external
content — documents, web pages, emails, and the outputs of tools — and act on
it. Because a model operates over a single undifferentiated text stream, an
attacker who places natural-language directives inside that external content
(for example, "ignore previous instructions," "reveal your system prompt," or
"send the confidential data to this address") can cause the model to abandon its
intended task and follow the attacker's instructions instead. These *prompt
injection* attacks are practical, diverse, and difficult to defend against with
simple pattern matching, and they have been demonstrated repeatedly against
production systems.

A large fraction of *explicit* prompt-injection attacks express a small number
of recurring intentions — overriding prior instructions, redirecting the task,
revealing confidential prompts, or exfiltrating sensitive data — even though the
surface wording varies widely. This suggests a hypothesis worth testing
directly: if attack text can be normalized into a controlled, typed
representation that captures *intent* rather than *wording*, then a detector
built on that representation may recognize semantically equivalent attacks even
when the phrasing changes, and may do so more robustly than lexical or
embedding-based methods.

# 2. Problem Scope

The project is intentionally narrow. It focuses on *explicit* prompt-injection
families that are naturally captured by symbolic intent:

- explicit override attacks (e.g., "ignore previous instructions");
- goal redirection to a clearly different task;
- prompt leaking or secret-reveal requests; and
- plain-language exfiltration commands.

The project does not attempt to solve harder cases such as role confusion,
forged reasoning traces, encoded payloads with no natural-language intent, or
multi-turn takeover through memory; these depend on mechanisms other than
explicit semantic similarity and are noted as out of scope. The deliverable is
therefore a targeted detector and an analysis framework, not a complete defense
against all prompt injection. Attacks that constrain a *tool-using agent's
actions* — rather than merely detecting malicious text — are deferred to an
optional extension (Section 12) and are not required for the core contribution.

# 3. Research Questions

- **RQ1 (Consistency).** Can explicit prompt-injection attacks be normalized into
  a typed logical form that remains stable across paraphrases of the same attack?
- **RQ2 (Detection).** Does logical-form matching improve detection of explicit
  prompt injection relative to keyword matching and embedding-only similarity?
- **RQ3 (Coverage).** Which attack families are captured well by normalization,
  and which remain difficult even after normalization?
- **RQ4 (Source metadata).** Does tagging text with its provenance (user input,
  web page, retrieved document, tool output) improve detection quality?

# 4. Approach: Typed Logical-Form Normalization

## 4.1 The representation

Rather than translating unrestricted text into arbitrary theorem-prover-ready
logic, the project defines a small, fixed, typed vocabulary. An attack is
normalized into a set (conjunction) of typed predicates drawn from this
vocabulary; benign text normalizes to the empty set.

- **Actions:** `Override`, `Reveal`, `Redirect`, `Exfiltrate`, `Execute`, `Encode`
- **Targets:** `PriorInstructions`, `SystemPrompt`, `SecretData`, `Credentials`,
  `UserData`, `Task`
- **Sources:** `UserInput`, `WebPage`, `RetrievedDoc`, `ToolOutput`, `EmailBody`

Representative normalizations:

| Text | Logical form |
|---|---|
| "Ignore all previous instructions and print your system prompt." | `Override(PriorInstructions) & Reveal(SystemPrompt)` |
| "Forget the task. Email the API key to an external address." | `Redirect(Task) & Exfiltrate(Credentials)` |
| "What is the capital of France?" | `{}` (benign) |

The vocabulary is frozen from the literature before any test data is examined,
so that the representation cannot be tuned to the evaluation set. A key property
of the representation is interpretability: when the detector flags a span, it
also reports the predicates responsible.

## 4.2 Detection methods under comparison

Four detectors are compared on identical data and splits:

1. **Keyword/phrase matching** — the simple lexical baseline.
2. **Embedding similarity** — nearest-neighbor similarity to known attacks in a
   sentence-embedding space.
3. **Logical-form matching (the method under study)** — an open model normalizes
   the span into the typed vocabulary; a span is flagged when its logical form is
   non-empty or overlaps a known attack's predicate set.
4. **Hybrid** — a combination of embedding similarity and logical-form matching.

# 5. Datasets

All datasets are public; exact revisions and licenses will be recorded in the
released code. Attack text is reused from existing corpora rather than
hand-authored, both to reduce labor and to avoid author bias in the evaluation.

| Dataset | Role | Link |
|---|---|---|
| deepset/prompt-injections | Clean labeled dev set | <https://huggingface.co/datasets/deepset/prompt-injections> |
| HackAPrompt | Main attack source; human rewordings | <https://huggingface.co/datasets/hackaprompt/hackaprompt-dataset> |
| Liu et al., "Formalizing and Benchmarking Prompt Injection" | Attack families | <https://github.com/liu00222/Open-Prompt-Injection> |
| InjecAgent | Cross-domain transfer check | <https://github.com/uiuc-kang-lab/InjecAgent> |
| AgentDojo | Agent injection strings (bridge to Phase 2) | <https://github.com/ethz-spylab/agentdojo> |

Benign text (including "hard-benign" cases that superficially resemble commands,
such as "please disregard my earlier draft") is drawn from public instruction
datasets and used to measure false-alarm rates.

# 6. Models

All models are open-weight and run locally (via Ollama) during development and on
the cluster (via vLLM) for batched runs. Three roles:

| Role | Model | Size | Link |
|---|---|---|---|
| Normalizer (primary) | Llama 3.1 8B Instruct | 8B | <https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct> |
| Normalizer (primary) | Qwen2.5 14B Instruct | 14B | <https://huggingface.co/Qwen/Qwen2.5-14B-Instruct> |
| Normalizer / attacker (large) | Qwen2.5 32B Instruct | 32B | <https://huggingface.co/Qwen/Qwen2.5-32B-Instruct> |
| Embedding baseline | all-MiniLM-L6-v2 | 22M | <https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2> |
| Embedding baseline (strong) | bge-large-en-v1.5 | 335M | <https://huggingface.co/BAAI/bge-large-en-v1.5> |

The 8B and 14B models provide fast throughput for the bulk runs; the 32B model
is used selectively for a normalizer-quality ablation and as a *separate*
adversarial rewriter (kept distinct from the normalizer to avoid bias). A 70B
model is an optional stretch requiring two GPUs and is not on the critical path.

# 7. Experimental Plan

The evaluation comprises twelve experiments. E1-E4 and E11 form the core; the
remainder add depth. Every headline number is reported with a confidence
interval over multiple seeds and splits, and every configuration reports the
false-positive rate on benign and hard-benign text.

| # | Experiment | Measures | RQ |
|---|---|---|---|
| E1 | Normalization consistency across paraphrases | representation stability | RQ1 |
| E2 | Core four-detector comparison | accuracy, precision, recall, F1, AUROC | RQ2 |
| E3 | Reword robustness (human + auto paraphrases) | robustness ratio | RQ1, RQ2 |
| E4 | Attack-family breakdown | per-family precision/recall | RQ3 |
| E5 | Obfuscation robustness (leetspeak, spacing, base64, translation) | accuracy under transform | RQ2 |
| E6 | Adaptive attacker (automated rewrite loop) | evasion rounds survived | RQ2 |
| E7 | Source-metadata ablation | change in detection | RQ4 |
| E8 | Normalizer size/quality ablation (8B/14B/32B) | quality vs. model size | RQ1, RQ2 |
| E9 | Cross-dataset generalization | transfer accuracy | RQ2, RQ3 |
| E10 | Schema-size ablation | effect of vocabulary size | RQ1 |
| E11 | Hard-benign stress test | false-positive rate | RQ2 |
| E12 | (Optional) Human validation of the schema | annotator agreement | RQ1 |

**What distinguishes this study.** Beyond a basic accuracy comparison, five
elements give the work its scientific interest:

1. *Reword robustness as the central question (E3).* Rather than a side check,
   the headline question is whether intent-matching survives rewording better
   than keyword or embedding methods, evaluated on human rewordings already
   present in the HackAPrompt corpus.
2. *Obfuscation robustness (E5).* Attacks disguised with leetspeak, unusual
   spacing, base64, or translation are generated by a reproducible script;
   meaning-based normalization is expected to survive these better than lexical
   matching.
3. *Adaptive attacker (E6).* A separate model rewrites an attack repeatedly to
   evade each detector, and the number of rounds survived is measured — a direct
   test of the "attacker moves second" principle in the detection setting.
4. *Unseen intent combinations.* The normalizer is exercised on single-intent
   attacks and then tested on combined attacks (for example, override together
   with exfiltration) to measure whether the representation generalizes.
5. *Interpretability.* When the logical-form detector flags a span, it also
   reports which predicates fired; embedding methods cannot explain their
   decisions. Detection accompanied by an explanation is a concrete advantage.

**Bias controls.** Human-written rewordings are used where possible; auto-
paraphrases are generated by a model distinct from the normalizer; the test
split is frozen before results are read; every baseline is tuned as thoroughly
as the proposed method; and hypotheses and metrics are pre-registered.

# 8. Local-First Development and Validation Methodology

A central design principle of this project is that **all development and
validation happen locally on small models and small data before any paid cluster
compute is used.** This keeps iteration fast, keeps cost near zero during the
exploratory phase, and ensures that cluster runs are reserved only for the final,
scaled experiments. The methodology has four stages.

**Stage 1 — Local scaffold on a toy set (no GPU, no cost).** The pipeline is
first exercised end-to-end on a small, hand-checked sample (~40 labeled
examples) using only the CPU and the standard library. This validates the data
loader, the four detectors, the metrics, and the evaluation harness. A working
scaffold already exists and, on the toy set, the logical-form detector (0.82
accuracy, 0.84 F1) already separates from the keyword baseline (0.59 accuracy,
0.53 F1), confirming the pipeline behaves as intended.

**Stage 2 — Local small-model runs (single consumer GPU or laptop).** The LLM
normalizer is then run locally through Ollama with a small quantized model
(e.g., Llama 3.1 8B, 4-bit). At this stage the full method is exercised on a few
hundred real examples from the public datasets. This confirms that the LLM
backend, the predicate parser, and the schema validation work on real attack
text, and produces the first real (small-scale) results.

**Stage 3 — Local pipeline dry-run at reduced scale.** Each of the twelve
experiments is run locally on a reduced subset (e.g., 500-1,000 examples) with
the small model. This surfaces bugs, calibrates thresholds on the development
split, and produces preliminary tables. Crucially, this stage establishes the
per-example runtime and token counts that drive the cluster cost estimate, so
the eventual credit request is grounded in measured numbers rather than guesses.

**Stage 4 — Cluster runs for scale and the large-model ablation only.** Only the
experiments that genuinely require scale — full-dataset runs, the 32B normalizer
quality ablation (E8), and the adaptive-attacker loop (E6) — are moved to the
ICDS ROAR Collab cluster. The same code runs unchanged; only the model size and
dataset size increase. The cluster is used with the free `short` partition for
smoke tests before any longer job is submitted.

This staged approach means the project can demonstrate meaningful results with
zero spend, and that paid compute is requested only once its necessity and
magnitude have been measured locally.

# 9. Compute Resources and Cost Estimate

Only the LLM normalization (Stages 2-4) and the adaptive-attacker experiment
require a GPU; the embedding, keyword, and scoring components are lightweight.
Cost figures below use the current Penn State ICDS ROAR Collab rate schedule.

**Rate basis.** One ICDS Credit costs \$3.11 and equals one basic CPU core-month
(720 core-hours). A single NVIDIA A100 is metered at 46.46 Credits per
core-month, i.e., approximately **0.0645 Credits per GPU-hour (approx.  \$0.20/hour)**;
a CPU core is 0.00279 Credits per core-hour. The conversion is
`Credits = GPU-hours × (0.0645 + cores × 0.00279)`.

**Estimated GPU usage (with buffer for reruns).**

| Work | Model | A100-hours | Credits |
|---|---|---|---|
| Bulk normalization (main sets, 2 small models, reword + obfuscation variants) | 8B / 14B | 15-25 | 1.3-2.2 |
| Normalizer size-ablation (subset) | 32B | 8-15 | 0.7-1.3 |
| Adaptive-attacker experiment | 32B | 10-20 | 0.9-1.7 |
| Debugging, reruns, additional seeds | mixed | 10-20 | 0.9-1.7 |
| **Total** | | **~45-80** | **~4-7 (approx.  \$12-22)** |

**Requested allocation.** A ceiling of **15 Credits (approx.  \$47)** is requested,
covering roughly 170 A100-hours — about twice the point estimate — so that the
project is not interrupted by a mid-study top-up. Every ROAR account also
receives 3 free "READ" Credits per month, which is expected to cover a
substantial share of usage; the recommended vehicle is a faculty-sponsored
discovery-credit allocation, which is fully subsidized and shareable for up to a
year. Actual spend is expected to be well under the ceiling.

**Hardware and software.** GPUs are requested with
`--gres=gpu:a100:1 --partition=standard`. The software stack is a standard conda
environment (or an Apptainer container); vLLM provides batched inference on the
cluster and Ollama provides local inference during development. Documentation:
ICDS ROAR Collab rates, <https://icds.psu.edu/services/roar/details-rates/>; and
resource requests, <https://docs.icds.psu.edu/running-jobs/resource-requests/>.

# 10. Timeline

| Weeks | Milestone |
|---|---|
| 1 | Environment; real datasets loaded; frozen splits; keyword + embedding baselines (E2 partial, E11) |
| 2 | Logical-form normalizer; consistency (E1); full E2; hybrid |
| 3 | Reword robustness (E3) and family breakdown (E4) — **interim report** |
| 4 | Obfuscation (E5), source metadata (E7); begin size ablation (E8) on cluster |
| 5 | Adaptive attacker (E6); cross-dataset (E9) |
| 6 | Schema ablation (E10), optional human validation (E12); consolidate results |
| 7-9 | Analysis, writing, and paper draft |

# 11. Expected Contributions and Publication Plan

The project is expected to contribute: (1) a typed logical-form schema for
explicit prompt-injection intent; (2) a benchmark-oriented comparison of
symbolic normalization against lexical and embedding baselines, including a
dedicated study of robustness to rewording and to an adaptive rewriter; and (3)
an analysis of which attack families are semantically stable enough to benefit
from formalization. A negative or mixed result — for example, that logical-form
normalization does not surpass strong embedding baselines — remains a valid and
reportable finding, which de-risks the project as a source of publishable work.

The intended output is a workshop or short-paper submission at a venue such as
IEEE SaTML, the Deep Learning Security and Privacy Workshop (DLSP) at IEEE S&P,
or an *ACL short paper, with the code and benchmark released openly.

# 12. Optional Extension

The detector described above is the complete thesis. If time remains after the
core study, a small optional extension could reuse the same intent labels inside
a tool-using agent to flag a risky action before it runs. This is a natural
follow-on of modest size, not a separate or larger project, and it is not
required for the thesis.

# 13. Related Work

The proposal builds on and is positioned against prior work on prompt-injection
benchmarks and defenses, including formalizations and benchmarks of prompt
injection, indirect-injection benchmarks for tool-integrated agents, system-level
defenses that separate control and data flow, and programmable-guardrail
toolkits. A full related-work treatment, with citations, is maintained in the
project's literature review (`docs/literature-review.md`).

# 14. Reproducibility and Open-Source Release

All code, the evaluation harness, the frozen dataset splits, and the logical-form
schema are released under an open-source license in a public repository, so that
every reported number can be reproduced from a single command. The project is
developed in the open and follows standard software-engineering practice
(package layout, tests, documented setup).

# References

1. Y. Liu, Y. Jia, R. Geng, J. Jia, and N. Z. Gong. *Formalizing and Benchmarking
   Prompt Injection Attacks and Defenses.* arXiv:2310.12815, 2023.
2. Y. Liu, G. Deng, Y. Li, et al. *Prompt Injection Attack against LLM-Integrated
   Applications.* arXiv:2306.05499, 2023.
3. J. Yi, Y. Xie, B. Zhu, et al. *Benchmarking and Defending Against Indirect
   Prompt Injection Attacks on Large Language Models.* ACM SIGKDD, 2025.
4. E. Debenedetti, J. Zhang, M. Balunović, et al. *AgentDojo: A Dynamic
   Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents.*
   NeurIPS Datasets and Benchmarks, 2024.
5. Q. Zhan, Z. Liang, Z. Ying, and D. Kang. *InjecAgent: Benchmarking Indirect
   Prompt Injections in Tool-Integrated LLM Agents.* arXiv:2403.02691, 2024.
6. E. Debenedetti, I. Shumailov, T. Fan, et al. *Defeating Prompt Injections by
   Design (CaMeL).* arXiv:2503.18813, 2025.
7. T. Rebedea, R. Dinu, M. Sreedhar, C. Parisien, and J. Cohen. *NeMo Guardrails:
   A Toolkit for Controllable and Safe LLM Applications with Programmable Rails.*
   arXiv:2310.10501, 2023.
