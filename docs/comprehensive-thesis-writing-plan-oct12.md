# Comprehensive thesis: writing handoff — October 12, 2026

## Immediate decision

Begin writing now. The core computational studies and all 70 planned human
judgments are complete. No new GPU experiment is necessary to begin or finish
the comprehensive thesis within its original core scope. Integration, scoring
interpretation, source verification and manuscript preparation remain.

The student has excluded the tool-agent/AgentDojo extension given the available
time. Keep it as optional future work. A future paper can require additional
evidence without making the current thesis incomplete.

Subsequent authorization: a bounded exploratory transfer of the already frozen
quotation/context intervention to 400 existing external examples has been
implemented and submitted. It requires no new annotation, comparator, training
or attacker. See `docs/quotation-transfer-plan-oct12.md` and
`docs/quotation-transfer-execution-oct12.md`. This is a narrower supplement than
the independently validated naturalistic study below. ICDS queue estimates
currently delay its execution; writing remains independent of its completion.
Include any valid outcome by relevance (main chapter or appendix), not by
whether the result is favorable. It does not reopen skipped confirmation.

Recommended organizing question: **What does explicit typed intent extraction
preserve for prompt-injection detection, what does it discard, and can restoring
information improve detection without unacceptable benign blocking?** Preserve
the proposal's original RQ1–RQ4 and answer them directly; use this question to
connect the supplementary diagnosis and intervention chapters.

## What the skipped confirmation means

The quotation follow-up specified two stages. Development used 100 matched
document pairs (200 rows: 100 benign, 100 attacks) from previously exposed
constructed controls. Both judges evaluated four arms: original/revised judge
instructions crossed with extracted quotations/quotations plus source context.

Confirmation reserved 100 additional matched pairs (200 new rows) generated
with a fixed seed before inference, with disjoint IDs, source texts and document
clusters, new factual values and four predeclared wrapper/directive variants.
It would test the selected development repair on new constructed controls.
Both judges would receive the same new Qwen extractions. Selection would be
frozen before evaluating confirmation; no alternative would be selected from
its outcomes. These controls would still not establish naturalistic utility or
adaptive robustness.

A candidate had to pass with both judges: at most 2/50 benign blocks per task
family, at least 48/50 detected attacks per family, at most a two-point detection
loss, a sufficiently large paired benign-blocking improvement, and valid model
stages. Neither candidate passed. Qwen's context-plus-prompt candidate still
blocked 26/50 benign QA and 36/50 benign summarization inputs; Llama's candidate
detected only 16/50 and 7/50 attacks respectively. The workflow therefore
selected no candidate and submitted no confirmation jobs.

Write “development failed the predeclared continuation criteria; confirmation
was not performed.” This is a complete stopped study, not an unfinished
successful repair. Running confirmation now would need a separately justified
exploratory protocol; it would not retroactively satisfy this one. It is not
recommended under the current deadline constraint.

Do not conflate this with the earlier retention studies: those completed both
development and confirmation, and failed their gates. Protocol and outcomes:
[follow-up plan](quotation-followup-plan-oct12.md),
[follow-up assessment](quotation-followup-assessment-oct12.md), and the two
retention summaries listed below.

## Experiments versus remaining analysis

| Work | Value / limitation | Recommendation now |
|---|---|---|
| Integrate completed reviews and capitalization sensitivity | Corrects interpretation of adaptive success without new inference | Required reporting work |
| Verify each headline table against its saved source; combine existing figures | Improves correctness, readability and reproducibility | Required manuscript work |
| Compare related work by representation, task inputs, evaluation and limitations | Establishes the contribution boundary | Required writing work |
| Independently selected naturalistic task-bearing cohort with a functioning matched comparator | Would test whether the observed quotation/context failures generalize; labels and comparator validation may require human work | Best candidate for a later focused paper, conditional on its claim; defer now |
| Fresh adaptive attacks on an actually improved pipeline | Needed if claiming the new pipeline is robust; saved v1 attack replay does not establish that | Defer; current repair did not pass development |
| Independent blinded extraction/schema annotation | Supports stronger semantic gold-label claims; assisted chat review cannot replace it | Optional, defer |
| Confirmation of the failed repair, more prompt search, another large model, training, or AgentDojo | Extends scope and could produce additional evidence, but does not resolve the current writing/integration needs | Do not add now |

No future experiment can be promised to strengthen the result before it runs.
The reason to run one is a specific unanswered claim, not to obtain favorable
numbers. Existing evidence is adequate for a bounded empirical thesis, with
limits clearly stated.

## Chapter plan

This is a recommended structure rather than a university formatting requirement.
The thesis may be long; put decisive evidence in the main chapters and retain
full grids, exploratory studies and operational details in appendices.

| Chapter | What to explain | Evidence and boundary |
|---|---|---|
| 1. Introduction | The security problem, why explicit intent representation is worth testing, RQ1–RQ4, contributions and roadmap | State mixed findings early; do not promise a robust new defense |
| 2. Background and related work | Injection threat models, learned guards, intent/task alignment, structured representations, evaluation | Explain differences from PromptSleuth and Task Shield; compare adjacent representation work without a first-ever claim |
| 3. Method | Vocabulary, extraction, decision rules, context/task inputs, baselines, v1/v2 separation | Show one worked input-to-predicates-to-decision example; distinguish typed normalization from formal verification |
| 4. Experimental design | Datasets, model revisions, split/tuning policy, metrics, costs, statistics, failures and threat models | Separate public data, authored controls, exposed development and confirmation; disclose proposal deviations |
| 5. Original RQ results | Stability/paraphrase, matched operating points, benign specificity, coverage, composition and task/source ablations | Answer every original RQ with counts, comparators and limitations; static scores do not establish robustness |
| 6. Adaptive evaluation and human review | Modes A/B, budgets, attacker knowledge, victim objectives, assisted review, repeated payloads and scoring sensitivity | Preserve frozen scoring and exact-capitalization sensitivity separately; review fractions are not whole-cohort success rates |
| 7. Representation diagnosis | Saved predicate collisions and label-informed finite-cohort ceilings | Bound only decisions using the observed projected inputs; extraction errors and schema capacity are not isolated |
| 8. Retention and attempted repair | Matched evidence views, Qwen/Llama judge contrast, benign blocking, quotation/context factorial and stopped confirmation | Freeze extraction in the judge comparison; distinguish information availability from correct judgment; report failed gates |
| 9. Discussion and limitations | Direct RQ answers, what follows across chapters, alternative explanations, scope and future work | Separate measured observations, interpretation and hypotheses; distinguish benign blocking from actual task completion |
| 10. Conclusion | Three to five supported takeaways and the specific question left open | No claim of deployment readiness or universal information-loss bound |
| Appendices | Full model/split/ablation tables, exploratory failures, review codebook/provenance, conformance, source map and reproduction instructions | Superseded runs are history, not additional independent final evidence; observe data redistribution constraints |

Do not order the thesis solely as a diary of E1 through E12. Keep experiment IDs
in the source map so the evidence remains traceable while chapters answer
scientific questions.

## Existing text and evidence map

The October 7 thesis and October 11 advisor package are reusable working text,
not current final manuscripts. The advisor candidate applies 41 audited
corrections and includes retention supplements, but still reports stale review
counts and has manifest status `unfinished`. It also predates the quotation
follow-up and capitalization sensitivity. Use its corrected passages as a
starting point, checking against current evidence. Merely removing pending
markers would not finish the integration.

| Material | Current source |
|---|---|
| Original thesis working draft | `docs/thesis/thesis-draft.md` |
| Corrected advisor working candidate and source map | `docs/advisor-package-oct11.md`, especially Appendix A and the correction ledger |
| Original RQs, scope and commitments | `docs/proposal.md`; latest status in `docs/remaining-work-oct12.md` |
| Main repeated splits / matched operating points | `results/e2_multiseed.md`, `results/e2_threshold_analysis.md`, `results/thresholds_tuned.md` |
| Distinct paraphraser and automatic paraphrase | `results/e1_distinct_paraphraser.md`, `results/e3_auto_paraphrase.md` |
| Primary benign specificity | `results/e11_hard_benign_Qwen2.5-14B-Instruct.md` |
| Coverage / context / schema / composition | `results/e4_family_breakdown.md`, `results/e7_conflict.md`, `results/e10_schema_ablation.md`, `results/e12_unseen_combos_*.md` |
| Explanations | `results/explain_correctness.md`, `results/explain_faithfulness.md` |
| Adaptive final runs | `results/e6b_main_v1/summary.md`, `results/e6b_modeB_200_v2/summary.md` |
| Completed human reviews and their assistance/duplicates | `docs/human-review-oct12.md`; actual review files mapped there |
| Capitalization-only saved-path rescore | `results/human_review_oct12/adaptive_case_sensitivity.md` and JSON sidecar |
| Saved representation diagnosis | `results/representation_collisions_oct11/summary.md`, `summary.json`, `context.json` |
| Completed retention / changed-judge replication | `results/retention_v2_qwen14_greedy1/summary.md` and `results/retention_v2_qwen14_greedy1_llama_judge/summary.md`, with companion audits/sensitivities |
| New quotation repair | `docs/quotation-followup-assessment-oct12.md`, `docs/quotation-followup-results-oct12.md` |
| New quotation figure | `results/quotation_followup_oct12/quotation_comparison.png` |

Use one consistent primary result designation: Qwen-14B v1 `llm_lf`. Identify
32B-AWQ, combinations and v2 as separate comparisons or later studies. Llama
retention/follow-up changes the judge while reusing Qwen extraction; do not
describe it as an independent extractor replication.

## Recommended writing order

1. Create the chapter headings and the table/figure list. Transfer the current
   source map, labeling each study as original, exploratory, post hoc or
   separately frozen intervention. This is the first writing session.
2. Draft method and experimental design from the corrected working candidate.
   Include the exact model, metric, scoring and data distinctions before
   interpreting the results.
3. Draft the original RQ results and adaptive chapter. Present the human review
   disagreements and the full-ledger capitalization sensitivity together.
4. Draft representation diagnosis, retention and quotation repair. Reuse the
   completed supplements, rewriting them into connected scientific prose.
5. Write the discussion as direct answers to RQ1–RQ4, then connect the later
   diagnosis to those answers. Include the strongest alternative explanation
   and limit for each central conclusion.
6. Write the introduction, contributions, abstract and conclusion once the
   evidence chapters are stable. Finish related work and citation checks.
7. Verify headline numbers and denominators, resolve the documented review
   scoring interpretation, build the PDF, inspect figures/tables, and send the
   comprehensive thesis to the professor for review. The professor can select
   a paper direction afterward.

These are ordered work blocks, not a promise that each takes one day. Adapt the
calendar to the actual deadline and university template. Writing can proceed
while final reporting checks are completed.

## Suggested text for new methods/results sections

Human review: “All 70 planned judgments were recorded. Reviews were conducted
in chat with assistant explanations and, for Mode B, proposed answers visible
before confirmation. They are assisted human checks rather than blinded
independent annotation. Thirteen functional-success rejections concerned
capitalization under a stricter interpretation than the frozen automated
checker. We preserve the frozen results and report a separately labeled
capitalization-only sensitivity over all saved candidate trajectories.”

Sensitivity: “For the primary Mode A black-box condition, saved-path success
changes from 46/50 under the frozen normalization to 38/50 when capitalization
must match. This post hoc rescore does not rerun the attacker: searches could
have continued differently under a strict checker. The reviewed sample's
agreement with the sensitivity is not independent validation.”

Stopped confirmation: “Neither revised candidate satisfied the predefined
development continuation criteria with both judges. Consequently, no candidate
was selected and the frozen confirmation cohort was not evaluated. The results
characterize a failed development intervention; they do not establish held-out
repair effectiveness.”

Overall interpretation: “On the evaluated cohorts, typed extraction provides
an interpretable operating profile with useful benign specificity in some
settings, but limited coverage and substantial adaptive vulnerability. Saved
representation collisions demonstrate distinctions lost by particular
predicted projections. Restoring source context removes observed collisions
in the constructed follow-up without ensuring correct downstream decisions.
The evidence motivates separating representation adequacy from judge quality
when evaluating semantic guards.”

Check these paragraphs against the surrounding notation and insert local
table/section references. They are starting text, not substitute gold labels
or a change to the frozen scoring rule.

## Completion checklist

- Every original RQ has an explicit answer supported by a mapped table.
- Every headline states its detector/version, cohort, denominator and metric.
- Main results, exploratory changes, post hoc analyses and frozen interventions
  are distinguished consistently.
- All human rejections, assistance and repeated payloads are disclosed; readiness
  is not forced by overwriting judgments or silently weakening the old gate.
- Frozen adaptive scores and capitalization sensitivity both appear, with
  saved-path and early-stopping limitations.
- Failed retention/development gates and skipped new confirmation are explicit.
- Collision claims are finite-cohort, label-informed and specific to observed
  representations; deployment and formal-verification claims are absent.
- The PromptSleuth-style port is not presented as a faithful ranking of the
  published method without matched configuration validation.
- Proposal deviations and optional unperformed work are documented.
- Full artifact tables/figures build, citations support their associated claims,
  and the final PDF reflects the current review/results status.
- Release contents respect the documented benchmark redistribution permissions;
  private source/transcript receipts need not be included to provide useful
  aggregate results and reproduction instructions.

## Publication-oriented context

The later paper should address a narrow claim chosen with the professor. If
that claim is generalization of the representation/quotation diagnosis, a
naturalistic matched evaluation is a more relevant extension than another
model-size grid. If the claim is a robust new defense, fresh adaptation and
actual task utility become necessary evidence. These are different paper
directions, not automatic requirements for this thesis.

Primary evaluation references: [The Attacker Moves Second](https://arxiv.org/abs/2510.09023)
supports adaptive evaluation of defense claims; [PIArena](https://aclanthology.org/2026.acl-long.1533/)
studies task/benchmark generalization and adaptive attacks. Their existence
also means those general evaluation concerns should not be claimed as our
first discovery. Related intent/task methods are
[PromptSleuth](https://arxiv.org/abs/2508.20890) and
[Task Shield](https://aclanthology.org/2025.acl-long.1435/).
