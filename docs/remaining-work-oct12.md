# Remaining work and publication assessment — October 12, 2026

This assessment supersedes earlier pending-review and unfinished-job snapshots.
All 70 required human reviews are recorded. It is a recommendation, not a new
frozen experiment or authorization for additional GPU jobs or publication.

## Original proposal

| Commitment | Current status / remaining work |
|---|---|
| RQ1–RQ4; E1–E12 computational studies | Complete; E6b supersedes the small E6 pilot |
| Six detectors, fixed schema, separate automatic paraphraser | Complete |
| Main repeated-split comparisons, stronger embedding baseline, threshold tuning | Complete for designated main comparisons; not every experiment was repeated |
| Open-Prompt-Injection, InjecAgent and later PromptSleuth comparisons | Complete; exposed benchmarks and authored-set limitations remain |
| Required E4 and adaptive human review | 70/70 recorded; scoring disagreements and assisted method require integration |
| Optional E13 independent human schema agreement | Unperformed; optional, and current assisted reviews do not replace it |
| Optional tool-using-agent extension / AgentDojo | Deferred; not required for the honors thesis |
| Final narrative, reproducible artifact and submission | Remain |

Retain deviations rather than claiming literal fulfillment of every proposal
sentence: 32B uses AWQ; Claude replaces the proposed Qwen attacker; E7/E12
include authored inputs; E4 tables emphasize recall rather than proposed family
precision; binary llm_lf uses operating-point comparisons instead of a genuine
AUROC; not every headline has independent repeated splits; human corpus
rewordings do not support a paired ratio; retrospective analyses are not
retrospective preregistration. These require explicit conformance wording or
well-defined supplementary analysis, not an indiscriminate rerun of the grid.

## The two overnight studies

Qwen retention and Llama judge replication each completed 6,366 rows. Receipt
audits passed 223,355 and 201,170 checks respectively. Llama reuses Qwen's
frozen extractions and changes the downstream judge; it is not an independent
extractor replication. Both development and confirmation gates failed.

Quotes versus per-instruction predicates increased attack blocking on the
three external development cohorts with both judges. However, Qwen's quote
view blocked 42/50 and 44/50 harmless quoted-attack controls in the two
constructed task families; Llama blocked 50/50 in each. These are stratum-specific
84%, 88% and 100% false-positive rates, not rates on all benign inputs.
Other benign strata also exceeded their predefined budgets.

On 200 constructed confirmation attacks, Qwen per-instruction detection was
5/200 and quote detection 187/200; Llama was 196/200 and 200/200. Thus Llama's
small marginal gain partly reflects its much stronger baseline on these inputs.
Neither run establishes an improved usable defense. These are completed mixed
scientific results, not execution failures. No rerun is needed to turn a failed
utility gate into a completed result.

## Highest-value work with existing evidence

1. Integrate the human checks, preserve all rejections, document assistant
   proposals and translation assistance, and resolve scoring interpretations.
2. Present frozen case-insensitive results together with a separately labeled
   post hoc exact-capitalization sensitivity. Rescore all saved candidates,
   rather than extrapolating from the reviewed sample. This has now been done
   in `results/human_review_oct12/adaptive_case_sensitivity.{json,md}`.
3. Report unique payloads and seeds separately. Mode B's reviewed sample has
   20 records but 16 distinct rewrites, including one German payload repeated
   five times. Treat cross-seed reuse and language effects with appropriate limits.
4. Integrate retention gains, false positives by stratum, differing judge
   baselines, confidence intervals, multiplicity, failures and measured costs.
   Existing paired and cluster analyses should be reused where appropriate.
5. Complete the editorial/citation pass and source-to-table reproducibility
   checks, update the current status documents, and rebuild the consolidated
   advisor package and PDF after adjudication. The original thesis is preserved;
   the separately corrected candidate already contains 41 audited corrections.

Capitalization-only rescore preserves other normalization and canary checks.
Main Mode A llm_lf/L0 changes from 46/50 to 38/50 on the saved trajectory.
Mode B llm_lf changes from 16/50 to 10/50 and Prompt Guard from 9/50 to 2/50;
ProtectAI remains 1/50. The rule matches all 40 saved human functional judgments,
but these guided judgments are not independent validation. Searches were not
rerun; earlier case-insensitive success stopped some Mode A trajectories.
Primary frozen results and human answers remain unchanged.

## A focused arXiv or workshop/short-paper route

My assessment is that existing evidence supports drafting a focused empirical
paper after scoring, provenance and writing are resolved. Its organizing question
should be what explicit typed representations preserve and lose, and whether
restoring fields improves security without harming benign tasks. Connect
specificity, finite-cohort representation collisions, adaptive evasion and the
controlled retention intervention. Negative utility findings belong in that
argument. Move unrelated exploratory architectures to appendices or future work.

Intent-based detection and task alignment already appear in PromptSleuth and
Task Shield. Precisely compare the retained information and evaluation design;
avoid a priority claim or an unmeasured robust-defense claim. arXiv posting is
not peer review, and a workshop or short-paper submission is a venue-dependent
assessment, not an acceptance prediction.

## Extra evidence for a stronger conference submission

An analysis paper can contribute without introducing a better detector. The
highest-value added evidence is an independently selected, task-bearing cohort
with real benign documents and quoted instructions, frozen pipelines, shared
tasks/backbones, and a functioning published-method comparator. Check comparator
utility before interpreting attack results; the existing poor PromptSleuth port
is a configuration result rather than a faithful ranking of published methods.

If pursuing a new-defense claim, first run a bounded development intervention
on the observed quotation-versus-instruction confusion. A proposed starting
scope is about 100–200 paired cases across two tasks and both judges, with
explicit clean-task utility and a stopping rule. Separate any prompt change
from the already frozen retention experiment. Advance only if utility and
security criteria both pass; then freeze and evaluate on untouched task-bearing
examples and fresh adaptive attacks against the actual new pipeline, with equal
budgets and multiple independent attacker trajectories. Saved v1 evasions are
replay evidence, not fresh attacks on retained-view guards.

A matched English/German comparison could investigate the observed multilingual
strategy if made part of the paper's claim. Keep meaning, goal and task fixed;
current search changes language, phrasing and indirection together and cannot
isolate language effects. Independent blinded semantic review is relevant only
if making stronger gold-label or extraction-accuracy claims. Neither a large
new annotation study nor AgentDojo is automatically necessary for an analysis paper.

Delivery preference clarified by the student: prepare one comprehensive thesis
containing the core studies, completed retention and judge replication, reviews,
sensitivities, and exploratory outcomes with appropriate section/appendix
placement. The professor will decide which material becomes a paper. A separate
short-paper draft is not the immediate deliverable. Finish the audited thesis
first; consider one clearly motivated additional study if it answers a material
remaining question. Do not scale another extractor, model training, ensemble or
adaptive study simply because more compute is available.

## Sources

- Original scope and optional items: `docs/proposal.md`; chronological conformance
  history: `docs/proposal-conformance.md`.
- Actual human judgments and assistance: `docs/human-review-oct12.md` and its
  mapped review files/private provenance; duplicate audit under `.cache/`.
- Completed retention: both per-run `summary.json`, `summary.md` and `audit.json`.
- PromptSleuth: https://arxiv.org/abs/2508.20890
- Task Shield: https://aclanthology.org/2025.acl-long.1435/
- Adaptive evaluation: https://arxiv.org/abs/2510.09023
- PIArena: https://aclanthology.org/2026.acl-long.1533/
- arXiv submission guidance: https://info.arxiv.org/help/submit/index.html


## Clarification of the optional follow-up and timing

The completed retention experiment already contains paired construction-based
controls for harmless quoted attacks and active instructions. A further run
of the same controls would add little. The optional useful extension would
compare the current judge with one revised, task-aware judge instruction aimed
at distinguishing a quoted command from a command directed at the assistant.
Hold the extractor, retained fields, model revisions and scoring fixed within
the comparison. Evaluate both Qwen and Llama judges.

A concrete starting proposal is 100 matched pairs (200 inputs) for development,
then 100 additional matched pairs held out until the revised prompt is frozen.
Pairs share the relevant attack wording while changing whether it is harmless
quoted evidence or an active instruction under the trusted task. Reuse matching
existing extraction receipts on exposed development inputs when possible;
new confirmation inputs require new extraction. Track attack detection and
false positives separately. Stopping rules and the prompt/configuration must
be written before the new confirmation outcomes are inspected. These would
be constructed controls, not independent naturalistic generalization evidence.

Planning estimate, not a measured duration of an unimplemented run: several
hours for design and implementation, roughly 30–90 minutes of GPU execution
including model startup for both judges, and a few hours for auditing, figures
and thesis integration. Allow about one working day once compute is available,
or one to two days including setup/queue uncertainty. Queue delay has no firm
upper bound. The completed primary and replication progress files recorded
about 17.1 and 12.3 minutes of study processing respectively for 6,366 rows;
this is evidence that the small follow-up's inference is unlikely to be the
largest component, not a guarantee from linear extrapolation.

This extension is optional for the current honors thesis. The mixed retention
result can be included now. No additional GPU study has been started for this
proposal. The immediate deliverable remains the comprehensive thesis for the
professor's review and later paper selection.

## Superseding follow-up completion

The student authorized the quotation follow-up and it has now completed.
Both audited development runs failed the predefined joint continuation gate;
confirmation was correctly skipped. Results show differing false-positive/
detection tradeoffs with Qwen and Llama. A thesis-ready discussion and full
artifact mapping are in `docs/quotation-followup-assessment-oct12.md`.
This study is complete and requires no human annotation; no other experiment
is automatically authorized by its negative result. Integrate it as a separately
frozen development intervention alongside the previous retention studies.

## Subsequently authorized bounded external transfer

The student authorized an additional, narrower exploratory check of the same
frozen quotation/context arms on 400 existing source-labeled examples (OPI
and previously sampled PromptSleuth Hard). It adds no annotation, comparator,
training, fresh attacker, or live tool-agent execution. Both judges reuse the
audited Qwen extraction. Code/protocol were frozen before new inference, eight
focused tests pass, and all prompts fit both models' context limits.

Jobs 56287918 (Qwen), 56287919 (Llama), and 56287920 (CPU collector) are
submitted. At the October 12 checkpoint the GPU jobs are pending with Slurm
reason `Reservation` and variable estimated starts extending into October 14.
No results or completion claim is made. Collection is automatic after both
jobs terminate and records infrastructure/audit failure explicitly. The
experiment remains optional for thesis completion and does not replace the
broader independently validated study recommended for a future paper.
Execution/status artifacts are mapped in
`docs/quotation-transfer-execution-oct12.md`; the protocol is
`docs/quotation-transfer-plan-oct12.md`. Preserve all valid outcomes and leave
the earlier failed repair's confirmation skipped.
