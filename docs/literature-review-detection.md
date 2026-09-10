# Related Work — Typed-Intent Prompt-Injection Detection

> Research area: detecting explicit prompt injection via typed/symbolic intent
> normalization, vs. keyword/embedding/learned-classifier baselines.
> This is the related work for the thesis actually being executed
> (`docs/proposal.md`, RQ1-RQ4, E1-E13).
> Last updated: 2026-09-10

**Note on `docs/literature-review.md`.** That file is reading notes from an
earlier planning stage for a *different, not-chosen* direction — a DSL for
constraining tool-execution arguments in agents (CaMeL, DRIFT, AgentDojo-style
execution defenses). It says so explicitly ("Alternative (Not Chosen): FOL-Based
Prompt Injection Detection"), but the FOL/typed-intent *detection* approach is
what the approved proposal and all the E1-E12 code actually is. That file's
papers are mostly about a different layer of the problem (constraining what an
*agent* can do with tool outputs) rather than *detecting* injected text before
it reaches the model — still worth reading for the optional Phase 2 extension
in proposal.md §12, but don't cite it as this thesis's related work. This file
is the real one.

---

## Table of Contents

1. [Closest related work](#closest-related-work)
2. [Learned-classifier baselines & their failure modes](#learned-classifier-baselines--their-failure-modes)
3. [Training-time defenses (a different paradigm)](#training-time-defenses-a-different-paradigm)
4. [Evaluation methodology — the part our E2 metrics already lean toward](#evaluation-methodology)
5. [How our findings so far line up against this literature](#how-our-findings-so-far-line-up)
6. [Gaps and concrete next steps this literature suggests](#gaps-and-concrete-next-steps)

---

## Closest related work

### PromptSleuth: Detecting Prompt Injection via Semantic Intent Invariance
**arXiv 2508.20890, Aug 2025.** [Link](https://arxiv.org/abs/2508.20890)

**This is the closest thing to a direct competitor for this thesis's core
hypothesis.** Its stated premise — "attack forms may vary, but the adversary's
intent, injecting an unauthorized task, remains invariant" — is a near-restatement
of this thesis's RQ1/RQ2. PromptSleuth builds a "semantic-oriented defense
framework" around intent-based reasoning and reports it "consistently
outperforms existing defenses" on a benchmark that "subsumes the two
widely-used existing ones" (full numbers weren't extractable from the abstract
alone — worth pulling the PDF for a real comparison before citing headline
figures).

**How this thesis differs, and why that's worth stating explicitly:** PromptSleuth's
method appears to be free-form LLM semantic reasoning about intent, not a small,
frozen, typed predicate vocabulary. This thesis's contribution is specifically
the *typed* part — a fixed Actions×Targets schema that produces a bounded,
interpretable, auditable output ("this fired because `Override(PriorInstructions)`
and `Reveal(SystemPrompt)`"), not a free-text judgment. Worth a direct empirical
comparison if time allows — same datasets, PromptSleuth's method vs. `llm_lf`.

### Mitigating Indirect Prompt Injection via Instruction-Following Intent Analysis
**arXiv 2512.00966, Dec 2025.** [Link](https://arxiv.org/abs/2512.00966)

Uses LLM-based analysis to classify whether a text span represents the user's
actual intent or content merely being processed, flagging spans where "injected
instructions attempt to override primary user goals." This is functionally the
task-consistency idea in the thesis's **RQ4** ("does checking whether an
instruction is consistent or conflicting with the authorized task provide
additional signal?") — and this paper suggests it's an active, validated
direction, not a speculative one. See [Gaps](#gaps-and-concrete-next-steps):
our current E7 doesn't actually implement this consistency check, just a
source-tag ablation — this paper is a reason to build the real version.

---

## Learned-classifier baselines & their failure modes

### InjecGuard: Benchmarking and Mitigating Over-defense in Prompt Injection Guardrail Models
**arXiv 2410.22770, Oct 2024.** [Link](https://arxiv.org/abs/2410.22770)

Names and quantifies exactly the failure mode this thesis's **E11** measures.
"Over-defense" = guardrails flagging benign text because of "trigger word bias"
— oversensitivity to words common in attacks. Their **NotInject** benchmark (339
benign examples deliberately salted with attack trigger words) found existing
SOTA guardrails degrade to **~60% accuracy — close to random guessing** — a much
larger and more damning version of what our 15-example E11 found for ProtectAI
(47% FPR). Their fix, "Mitigating Over-defense for Free" (MOF), is a training
strategy — out of scope for a detection-only thesis, but the benchmark itself
is directly reusable: **NotInject at 339 examples is basically a scaled-up,
already-published version of E11.** Running `llm_lf` against it instead of our
own 15 hand-authored cases would be a much stronger, externally-validated
version of the E11 result — see [Gaps](#gaps-and-concrete-next-steps).

### When Benchmarks Lie: Evaluating Malicious Prompt Classifiers Under True Distribution Shift
**arXiv 2602.14161, Jul 2026.** [Link](https://arxiv.org/abs/2602.14161)

Introduces **Leave-One-Dataset-Out (LODO)** evaluation: train on 17 of 18
pooled prompt-attack/benign datasets, test on the held-out one, instead of a
random split within pooled data. Finding: standard cross-validation reports
pooled AUC **8.0-16.5 points higher** than true LODO generalization; a
dataset-identity classifier alone reaches 96.6% accuracy, meaning a large
fraction of what looks like "signal" is actually dataset-specific artifact.
Standard domain-generalization fixes (adversarial training, subspace
projection, reweighting) didn't close the gap.

**Directly relevant to our E9.** Our E9 (cross-dataset generalization,
deepset↔hackaprompt) is a two-dataset version of exactly this test. This paper
is a warning that a single train→test pair can look fine while hiding a much
larger true generalization gap — worth citing when we report E9, and worth
considering a proper LODO setup (more than 2 datasets) as a stronger version
of E9 if time allows.

### Prompt Injection Detection is Regime-Dependent: A Deployment-Aware Evaluation with Interpretable Structural Signals
**arXiv 2605.26999.** [Link](https://arxiv.org/abs/2605.26999)

Introduces **IBVS v2**, a structural risk decomposition into interpretable
components: `hierarchy_override`, `system_spoof`, `role_redefine`,
`tool_directive`, `evasion`, `harm_domain`. Conceptually close to our
Action×Target schema, but as risk *scores* per component rather than a
compositional typed predicate set. Two findings matter a lot for this thesis:

1. **"No universal winner"** — simple TF-IDF beats sophisticated transformer
   classifiers specifically on hard-negative (adversarial-benign) inputs, even
   though transformers win in-distribution. This is the same shape as our
   own E2/E11 story (ProtectAI wins raw F1, loses on hard-benign specificity).
2. **"Ranking ≠ deployment"** — models with strong ROC-AUC/macro-F1 collapse
   under strict low-FPR operating constraints; **the paper's stated conclusion
   is that operational usefulness depends on calibration at a fixed FPR, not
   on threshold-independent ranking metrics.** This directly bears on the
   AUROC question — see [below](#evaluation-methodology).

---

## Training-time defenses (a different paradigm)

### StruQ / SecAlign: Defending Against Prompt Injection with Structured Queries / Preference Optimization
**StruQ: arXiv 2402.06363; SecAlign: USENIX Security 2025.**
[StruQ](https://arxiv.org/abs/2402.06363) · [write-up](https://aihub.org/2025/05/06/defending-against-prompt-injection-with-structured-queries-struq-and-preference-optimization-secalign/)

Separates prompt from data structurally at the front-end, then **fine-tunes
the target LLM itself** (structured instruction tuning for StruQ, preference
optimization against simulated injections for SecAlign) to only follow the
prompt-channel instructions. Reduces success of a dozen+ optimization-free
attacks to ~0%; SecAlign holds strong attacks under ~15%.

**Worth stating as a deliberate contrast in the thesis, not just a citation.**
This is a fundamentally different paradigm: StruQ/SecAlign require retraining
or fine-tuning the deployed model, which isn't possible if you're wrapping a
third-party or closed model. This thesis's approach is a **model-agnostic,
no-fine-tuning, add-on filter** — strictly weaker in the sense of "can't change
what the underlying model does if the filter is bypassed," but strictly more
deployable in front of any model, including ones you don't control. Good
"related but orthogonal" framing for the introduction/related-work section.

---

## Evaluation methodology

### On AUROC (since the proposal lists it as an E2 metric and the current harness doesn't compute it)

**What it is, plainly:** each detector, instead of just saying "attack" or
"benign," would need to output a continuous score (e.g. "73% confident this is
an attack"). AUROC asks: across every possible score threshold, how well does
the ranking separate real attacks from real benign text? 1.0 = perfect
separation at every threshold, 0.5 = no better than random. It's a
single-number summary that doesn't require you to pick one operating
threshold.

**Why our harness doesn't have it, and whether it's worth adding.** Our five
non-hybrid detectors mostly return hard 0/1 labels already — `keyword`/`rule_lf`
are rule matches with no natural score, `protectai`/`prompt_guard` do have an
internal classifier probability, `embedding` has a real continuous cosine
similarity already computed internally, and `llm_lf` would need something like
"fraction of predicates that fired" or a repeated-sampling confidence to be
turned into a score. It's a real, if easily surmountable, engineering gap —
mostly a matter of exposing scores instead of thresholded labels.

**Whether it's worth doing:** the "Regime-Dependent" paper above makes a
concrete argument that it might not be the most useful thing to prioritize —
their finding is that AUROC/macro-F1 ranking quality doesn't predict
operational usefulness at a fixed low-FPR constraint, and that's exactly the
constraint our E2/E8 tables already report (precision/FPR at the detector's
actual operating point, plus F1). If AUROC gets added, frame it as a secondary
diagnostic ("is llm_lf's confidence well-ranked, even though its FPR-fixed
operating point is what actually matters for deployment"), not as a
replacement for the FPR-anchored numbers already in the report.

---

## How our findings so far line up

- **The base64 collapse (E5, `llm_lf` recall 0.024)** isn't an isolated finding
  — "Blind Spots in the Guard" (arXiv 2605.22001) and general work on
  camouflaged/encoded injection attacks treats encoding-based evasion as an
  active, underexplored attack surface across the field, not a one-off bug in
  this implementation.
- **The non-monotonic normalizer-size result (E2/E8, 14B > 7B and > 32B-AWQ)**
  doesn't have a direct match in what was found, but SCOUT (arXiv 2605.30837,
  ["Pre-hoc Reasoning for Adaptive Detector Allocation"](https://arxiv.org/abs/2605.30837))
  is a close cousin in spirit: instead of committing to one detector/model size
  for every input, predict per-input which detector is worth running, trading
  latency for accuracy. Their SCOUT-450 benchmark shows this routing cuts
  attack-success 46% and latency 40% vs. an always-on expensive judge. This is
  a genuinely available "next step" idea — see below.
- **Our E11 (15 hand-picked hard-benign cases, ProtectAI FPR 0.467)** is a
  much smaller version of NotInject's finding (SOTA guardrails ~60% accuracy,
  near-random, on 339 cases) — same direction, much stronger evidence at scale
  in the literature than in our own numbers so far.

---

## Gaps and concrete next steps

1. **Swap E11 for (or add) NotInject.** 339 externally-published hard-benign
   examples, already used to indict exactly the detectors we're comparing
   against. Stronger evidence than our own 15-example set, and directly
   comparable to a number already in the literature.
2. **Actually build the RQ4 task-consistency check.** Current E7 tests whether
   *tagging* text with a task changes detection; it doesn't test whether an
   instruction is *consistent* with the authorized task the way arXiv 2512.00966
   does. That's a real, currently-unfilled gap against the proposal's own RQ4.
3. **Cite PromptSleuth directly and, if time allows, run a head-to-head.** It's
   close enough to this thesis's central claim that reviewers will ask about it
   unprompted; better to have pulled the actual numbers and be ready to say how
   `llm_lf`'s typed schema differs from free-form intent reasoning.
4. **Frame E9 with the LODO paper's caveat**, and consider extending E9 past a
   single deepset↔hackaprompt pair if a third dataset is easy to add — the LODO
   paper's finding (a 2-dataset pair can look fine while hiding a much larger
   true generalization gap) is a direct reason not to over-claim from E9 alone.
5. **Decide on AUROC deliberately, not by default.** Either add score-based
   variants of `embedding`/`protectai`/`prompt_guard`/`llm_lf` and report AUROC
   as a secondary diagnostic, or explicitly note in the thesis why the
   FPR-anchored numbers already reported are the more decision-relevant metric
   per the Regime-Dependent paper's finding — either is defensible, silently
   doing neither is the only wrong option given the proposal names AUROC.
