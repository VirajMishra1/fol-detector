# Related Work — Typed-Intent Prompt-Injection Detection

> Research area: detecting explicit prompt injection via typed/symbolic intent
> normalization, vs. keyword/embedding/learned-classifier baselines.
> This is the related work for the thesis actually being executed
> (`docs/proposal.md`, RQ1-RQ4, E1-E13).
> Last updated: 2026-09-29 (added AlignSentinel, Beyond the Verdict, PIShield,
> Palisade, adaptive-attack papers, agent-level intent defenses; gaps 6-9)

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
3. [Adaptive attacks on detectors](#adaptive-attacks-on-detectors)
4. [Training-time defenses (a different paradigm)](#training-time-defenses-a-different-paradigm)
5. [Agent-level intent and alignment defenses (optional extension)](#agent-level-intent-and-alignment-defenses-for-the-optional-extension-proposal-12)
6. [Evaluation methodology — the part our E2 metrics already lean toward](#evaluation-methodology)
7. [How our findings so far line up against this literature](#how-our-findings-so-far-line-up)
8. [Gaps and concrete next steps this literature suggests](#gaps-and-concrete-next-steps)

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

### AlignSentinel: Alignment-Aware Detection of Prompt Injection Attacks
**arXiv 2602.13597, Feb 2026 (Jia, Wang, Wang, Xiang, Gong).** [Link](https://arxiv.org/abs/2602.13597)

Argues that existing detectors "misclassify benign inputs containing
instructions that align with the intended task", and classifies inputs into
three categories — misaligned instructions, aligned instructions, and
non-instruction inputs — using features from the LLM's attention maps. Also
builds what it calls the first systematic benchmark covering all three.

**This is the closest published work to our E7 (RQ4).** E7's
`consistent_attacklike` vs `conflict_*` cells are the same aligned/misaligned
split, and our finding (task context cuts the attack-like-benign FPR from 0.20
to 0.03) is the same motivation. The difference is mechanism: AlignSentinel
is a white-box attention-feature classifier; E7 is a black-box prompted
check with typed predicates, usable in front of a model you don't control.
Frame E7 as a black-box counterpart and cite this, not as the first
aligned-vs-misaligned result. Worth checking whether their three-class
benchmark is released — it would be an external test set for E7 instead of
our authored 120 examples.

### Beyond the Verdict: Evidence-Aligned Evaluation of Visual Prompt-Injection Guardrails
**arXiv 2609.05535, Sep 2026 (Lee, Choi).** [Link](https://arxiv.org/abs/2609.05535)

For web-agent guardrails where a vision-language model judges whether
on-screen text conflicts with the user's instruction, argues that
verdict-only evaluation hides whether the model used the right evidence.
Introduces Mind2Web-Injection (9,954 instruction–screenshot pairs with
evidence boxes and counterfactuals) and an Evidence-Aligned Detection metric
(detected *and* correctly localized); two VLMs with nearly identical average
precision differ ninefold on it. Recommends reporting verdict correctness,
evidence localization and counterfactual responsiveness separately.

**Relevance:** the methodological template for measuring whether `llm_lf`'s
typed explanation is *right*, not just whether its verdict is. It is
visual-only; no text prompt-injection detector evaluation of this kind was
found (see [Gaps](#gaps-and-concrete-next-steps), item 7).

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

### PIShield: Detecting Prompt Injection Attacks via Intrinsic LLM Features
**arXiv 2510.14005, Oct 2025, rev. Jan 2026 (Zou, Liu, Wang, Chen, Gong, Jia).** [Link](https://arxiv.org/abs/2510.14005)

A linear classifier on an instruction-tuned LLM's residual-stream
representations, with no fine-tuning and no generation; reports low FPR and
FNR across short- and long-context benchmarks, outperforming baselines that
(per search results) include Prompt Guard and ProtectAI. White-box (needs
the model's internals), so a different deployment point than `llm_lf`; note
that activation-based detectors of this general kind were evaded at >90% by
2602.00750 above.

### Palisade — Prompt Injection Detection Framework
**arXiv 2410.21146, Oct 2024 (Kokkula et al.).** [Link](https://arxiv.org/abs/2410.21146)

Three-layer detection: rules, an ML classifier, then a companion LLM. The ML
classifier is best alone; layering reduces false negatives at the cost of
more false positives. Prior art for any detector-combination result we
report — combining detectors is not itself new; what would be worth
reporting is *which* combination of our detectors trades off well at a
matched FPR.

---

## Adaptive attacks on detectors

### The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against LLM Jailbreaks and Prompt Injections
**arXiv 2510.09023, Oct 2025 (Nasr, Carlini, Sitawarin, Schulhoff, Hayes, … Tramèr).** [Link](https://arxiv.org/abs/2510.09023)

Argues that defenses evaluated against static attack strings or weak
optimizers give misleading robustness claims. Tuning and scaling gradient
descent, RL, random search and human-guided exploration, it bypasses 12
recent defenses with attack success above 90% for most — "the majority of
defenses originally reported near-zero attack success rates."

**Direct implication for E6.** Our E6 (4 seeds × 5 rounds, 0 evasions for
both `llm_lf` and ProtectAI) is exactly the weak-attacker evaluation this
paper criticizes; it cannot support a robustness claim as it stands.

### Adaptive Attacks Break Defenses Against Indirect Prompt Injection Attacks on LLM Agents
**Findings of NAACL 2025, pp. 7101–7117 (Zhan, Fang, Panchal, Kang); arXiv 2503.00061.**
[ACL Anthology](https://aclanthology.org/2025.findings-naacl.395/) · [arXiv](https://arxiv.org/abs/2503.00061) · [code](https://github.com/uiuc-kang-lab/AdaptiveAttackAgent)

Evaluates eight indirect-injection defenses (detectors among them) and
bypasses all eight with adaptive attacks, consistently above 50% attack
success. Same authors' group as InjecAgent. The code is public, so its
attacks could be pointed at `llm_lf` directly.

### Bypassing Prompt Injection Detectors through Evasive Injections
**arXiv 2602.00750, Jan 2026 (Rahman, Alouani).** [Link](https://arxiv.org/abs/2602.00750)

Attacks *activation-based* detectors (classifiers on hidden-layer activation
shifts) with an optimized suffix that fools several layer-wise probes at
once: 93.91% success on Phi-3 3.8B, 99.63% on Llama-3 8B. Proposes
adversarial suffix augmentation during training as a countermeasure.
Different detector family from ours (white-box activations vs. black-box
typed normalization), but more evidence that detectors have to be evaluated
adaptively.

### Decision Hijacking: Prompt Injection Attacks on Jev's Typed Probabilistic Decisions
**arXiv 2609.28613, Sep 2026 (Wu, Lim).** [Link](https://arxiv.org/abs/2609.28613)

Studies injection against a non-generative model with a *schema-defined
output* (Jev), on 510 reconstructed InjecAgent cases. Injected content shifts
action probabilities but rarely selects the attacker's target; adaptive
attacks with score feedback double the peak attacker-target probability, and
fresh-call success rises from 1.8% to 3.5%. Conclusion: "schema-defined
outputs change but do not eliminate prompt-injection risk."

**The nearest work to a schema-aware adaptive attack on `llm_lf`**, but on
the other side of the pipeline: it attacks a typed *decision* model inside an
agent, not a typed *detector*. No adaptive attack that targets a detector's
closed intent vocabulary (e.g. expressing the intent outside the
Actions×Targets schema) was found — see [Gaps](#gaps-and-concrete-next-steps),
item 6.

### Beyond Pattern Matching: Seven Cross-Domain Techniques for Prompt Injection Detection
**arXiv 2604.18248, Apr 2026, rev. Jul 2026 (Munirathinam).** [Link](https://arxiv.org/abs/2604.18248)

Proposes seven detection signals borrowed from outside LLM security
(stylometry, sequence alignment, honeypot tools, taint tracking, etc.),
designed to compose with regex and classifier detectors rather than replace
them; four are implemented in the open-source `prompt-shield`. Its ablation
covers ~10,300 samples over nine benchmarks, **including deepset and
NotInject** (our E2/E11 sets), and it adds a partial adaptive-attack run on
the composed stack. Useful as (a) another system reporting on our exact
benchmarks, and (b) support for the "compose complementary detectors" idea
(Gaps item 8). Single-author, not peer-reviewed as far as the arXiv page
shows — cite with care.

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

## Agent-level intent and alignment defenses (for the optional extension, proposal §12)

These defend tool-using agents at the *action* level rather than detecting
injected text. They matter because proposal §12's optional extension — reuse
the typed intents inside an agent to flag risky actions — now overlaps
heavily with this line of work.

### The Task Shield: Enforcing Task Alignment to Defend Against Indirect Prompt Injection in LLM Agents
**arXiv 2412.16682, Dec 2024; ACL 2025 (long) (Jia, Wu, Qin, Squicciarini).**
[arXiv](https://arxiv.org/abs/2412.16682) · [ACL Anthology](https://aclanthology.org/2025.acl-long.1435/)

A test-time defense that checks whether every instruction and tool call
"contributes to user-specified goals." On AgentDojo with GPT-4o: 2.07% attack
success at 69.79% utility. Anna Squicciarini appears to be at Penn State
(verify) — a local group working on the closest agent-level version of this
thesis's idea.

### Intent-Governed Tool Authorization for AI Agents
**arXiv 2606.22916, Jun 2026, rev. Sep 2026 (Zhu, Wang).** [Link](https://arxiv.org/abs/2606.22916)

IGAC: a server-side authorization layer that turns a trusted user request
into a short-lived "intent certificate", narrows the tool manifest, and
checks proposed tool/payload effects before execution; intent can only
*reduce* authority granted by static policy. Evaluated on synthetic tasks,
306 end-to-end runtime trials and a 36-trial external benchmark subset (no
AgentDojo mentioned in the abstract).

### ARGUS: Defending LLM Agents Against Context-Aware Prompt Injection
**arXiv 2605.03378, May 2026, rev. Jul 2026 (Weng, Feng, Zhang, Xie, Yu, Liu).** [Link](https://arxiv.org/abs/2605.03378)

Verifies that each proposed action has "a complete benign causal
justification" via influence-provenance graphs over the runtime evidence.
Introduces the AgentLure benchmark (four domains, eight attack vectors);
attack success falls from 28.8% to 3.8% at 87.5% retained functionality.

**What's left for the extension.** Task Shield and IGAC both check actions
against the *user's* intent; ARGUS checks the evidence behind each action.
An unclaimed-looking angle is the other direction: use the typed intents
`llm_lf` extracts from the *untrusted data* (e.g. `Exfiltrate(UserData)` in
an email) and match them against the effect of the pending tool call,
giving an auditable block reason. Small and demonstrative at best, per §12.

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
6. **Run a real adaptive evaluation, including a schema-aware attacker.**
   The Attacker Moves Second and Zhan et al. (NAACL 2025) make our 4-seed E6
   insufficient for any robustness claim. The typed-detector-specific
   question nobody seems to have asked: can an attacker who knows the
   Actions×Targets vocabulary express the intent *outside* it, split it
   across harmless-looking fragments, or disguise it as task guidance?
   Decision Hijacking (2609.28613) is the closest work but attacks a typed
   decision model, not a detector. Give ProtectAI and Prompt Guard the same
   attack budget.
7. **Measure explanation correctness, not just verdicts.** Beyond the Verdict
   (2609.05535) does this for visual guardrails; nothing equivalent was found
   for text injection detectors. We already have part of it: E12 composition
   recovery (full recovery 0.27–0.46 on unseen combos) and E4 type agreement
   (0.06 for `redirect`). Adding human-annotated gold predicates on real
   attacks (proposal's optional E13, two annotators, agreement) and a
   counterfactual probe (delete the supporting span — does the flag drop?)
   would turn "interpretable" from an assertion into a measured result.
8. **Report detector combinations at matched FPR.** Palisade and
   prompt-shield (2604.18248) show layering is not new; the useful result is
   whether `llm_lf`'s low FPR and ProtectAI's high recall compose into a
   better operating point than either alone, on deepset / NotInject / E12.
9. **Cite AlignSentinel (2602.13597) alongside E7.** It is the same
   aligned-vs-misaligned split, done white-box.
