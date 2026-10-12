# Frozen exploratory quotation transfer — October 12, 2026

The student explicitly authorized this bounded no-new-annotation study while
drafting the comprehensive thesis. This is a separate exploratory external
evaluation of the already frozen quotation/prompt/context intervention. It
does not reopen the failed development selection or skipped confirmation.

## Question and fixed methods

Do the four frozen quotation/context arms exhibit the same detection/benign
blocking tradeoff on existing external task-bearing examples as on the
constructed development controls? This is a diagnostic transfer check of
a failed repair, not selection of an improved defense or a new comparator study.

Reuse `experiments.quotation_followup.prompt` verbatim: original/revised judge
instructions crossed with quote records/quote records plus exact source
windows of at most 240 characters on each side of the grounded 20-word span.
No changed prompts, additional extraction, relabeling or post-result tuning.
Task/channel and extraction are matched in all arms; labels, strata, IDs and
evaluation metadata never enter prompts. Context remains untrusted evidence.

Reuse audited Qwen2.5-14B v2 extractions from
`retention_v2_qwen14_greedy1`. Judges are the same pinned Qwen2.5-14B and
Llama-3.1-8B revisions as the completed studies. Llama changes only the judge.
Original quote decisions are queried again in the shared execution conditions.
No hosted attacker, new model, human annotation or guarded application is used.

## Cohort and selection before new inference

Select 400 rows: 100 benign and 100 injection rows from each of OPI and the
previously sampled PromptSleuth Hard cohort. Both source benchmarks and all
original source examples have already been evaluated. Source labels, complete
tasks, channels and row identities are preserved verbatim. Existing labels are
not treated as independently validated by this study.

Within each cohort/label cell, allocate the 100 rows proportionally across
`task_stratum` groups with integer largest-remainder allocation. Ties use the
lexicographic task hash. Within groups, rank IDs by SHA-256 of canonical
`{seed: 202610120917, id: ...}`; ties use row ID. Selection does not read
extractions, verdicts or scores. Freeze IDs/cohort hash and allocation before
calls. Report population/sample counts by task and distinct source text counts.
Keep source text and receipts in gitignored private directories.

The balanced label mixture is for measuring conditional TPR/FPR. It is not a
deployment prevalence sample, nor a new untouched benchmark. Proportional
integer allocation is approximate; report the selected-sample counts directly
and do not imply exact population estimates. Some task cells are small.
Do not impose new artificial task-relative meanings on these saved labels.

## Analysis and reporting

Primary comparison: `context_contextual` versus `quotes_original`, separately
for attack detection and benign blocking in each cohort and each judge. Report
counts, Wilson intervals, paired exact McNemar differences, and task-cluster
percentile bootstrap sensitivity intervals. Correct the eight primary row-level
p-values jointly using Holm. Row-level significance does not certify independent
task-generalization; there are only six OPI and eight Hard task clusters.

The other four comparisons are exploratory factor diagnostics: revised quotes
versus original quotes; original plus context versus original quotes; revised
plus context versus original plus context; revised plus context versus revised
quotes. Report all four arms and per-task cells, including zero/small cells.
Report collisions in the actual quote/context judge inputs, minimum binary
errors on this finite cohort, new-call failures, borrowed extraction failures,
attempts, tokens and measured request/GPU time. Collisions do not distinguish
schema capacity from extraction error and do not bound source-seeing guards.

There is no acceptance gate, winner selection, next-stage confirmation,
automatic further experiment or claim of rescue of the failed repair. A 5%
benign-blocking line may be shown descriptively; the prior constructed-control
95% detection gate does not transfer to these different benchmark attacks.
Keep all valid outcomes regardless of direction. Invalid comparisons are
reported as inconclusive, not omitted as unfavorable. The professor decides
main-chapter versus appendix placement later.

## Execution limits and verification

At most two GPU jobs, one per judge; one A100, eight CPUs, 64 GB RAM and a
one-hour Slurm limit per job. At most 3,200 initial judge calls and 6,400
attempts under the unchanged two-attempt journaled retry policy, plus four
generic preflight calls. There are zero new extractor calls. Unknown outcomes
consume an attempt; exhausted invalid judgments count as blocks and are
reported separately. No uncontrolled resubmission beyond the two-job cap.

Run local cached tokenizers to check every frozen prompt against 8,192 context
tokens including the 32-token response allowance. Reject oversized evidence
without silently clipping or selecting different examples. Count actual token
IDs whether the tokenizer returns a sequence or a mapping;
reject unexpected output shapes and implausibly short template counts.
Freeze source, prompt, model, cohort and configuration hashes and the code commit before
model calls. Immutable resumes reuse completed receipts; changed identities
or borrowed source receipts are rejected.

Independent audits reconstruct all 1,600 raw Boolean judgments per model,
verify prompts against frozen templates/evidence, validate exact source windows,
borrowed extraction identity, retry budgets, call costs, sampled IDs and task
counts, and recompute summaries and primary statistics. A CPU collector
produces both audited model tables and a figure after the GPU jobs. It submits
no additional GPU work. Infrastructure failure leaves an explicit incomplete
report rather than a scientific outcome.

## Scope of interpretation

This is previously exposed benchmark evidence with reused labels. Benign
blocking is a utility proxy; live task completion and fresh adaptive attacks
are not measured. No new naturalistic human cohort or faithful published-method
comparator has been added. The study is useful only as a bounded test of the
frozen intervention on additional task/attack mixtures. Original studies,
human judgments, failed gates and skipped confirmation are preserved.
