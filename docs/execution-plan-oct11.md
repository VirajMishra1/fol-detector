# October 11 execution and advisor package

The student authorized implementing and submitting the concrete experiments,
then preparing one consolidated advisor report. Midnight is a personal target;
overnight runs and a next-day submission are acceptable. AgentDojo remains
future work. The student performs E4 (30), E6b Mode A (20), and corrected Mode B
200_v2 (20) human reviews. Automated checks never substitute for these reviews.

The October 11 review is saved in `docs/codex-review-oct11.md` (commit 1b11522).
The existing thesis source remains intact; audited wording/number corrections
will be applied to a separately generated advisor-package candidate, with an
explicit correction ledger. It becomes final only after required evidence is
complete. Do not send an unfinished package merely to meet a midnight target.

## Authorized execution

1. Restore a fresh, isolated inference environment, pin dependencies and model
   revisions, and retain the failed original retention job as historical evidence.
   Do not mutate the damaged original environment or refetch the thesis datasets.
2. Execute the amended Qwen-14B matched-view experiment on 6,366 rows. Share
   one extraction among four views; retain raw private receipts and count failures.
   Frozen protocol: `docs/retention-amendment-oct11.md`.
3. Execute a dependent Llama-8B judge replication using exactly the Qwen
   extraction records. This tests dependence on the downstream model.
4. Independently audit raw verdicts against summaries and produce paired-effect,
   utility, error and cost results. Report failed gates as failed. Existing
   external sets are exposed development; the new 900 rows are constructed
   controls, not human gold data or claims about pretraining exclusion.
5. Integrate human reviews, audited corrections, source provenance, remaining
   deviations and completed new results into one advisor-package candidate.
   Rebuild its PDF and record hashes. A missing required review/result is visible
   and prevents a final status. No automatic email or external publication.

The core headline remains Qwen2.5-14B v1 `llm_lf` alone. Qwen-32B-AWQ is
secondary; combinations are deployment analysis. Span deletion remains a
faithfulness probe, separate from predicate correctness. Original numerical
results do not change because a later development configuration performs better.

## Paper direction

Working contribution: an empirical study of information loss in explicit typed
intent detection, connecting specificity, finite-cohort representation collisions,
adaptive evasion, and a controlled intervention on the information retained by
the downstream judge. Neither intent detection nor task alignment is new here.

The paper can be useful even if retention fails its utility budget. Describe
which information restores attack detection, which benign contexts it loses,
and how much the finding depends on the judge. Avoid promoting the unrelated
training and permission-binding pilots into extra central method contributions.

For a credible focused submission, complete the existing human validations,
the matched-view experiment and independent judge replication; report paired
effects, clustered sensitivity, multiplicity, benign utility, actual cost and
complete provenance. Constructed confirmation is narrow. A broader main-track
claim about a new defense additionally needs an independent naturalistic cohort,
fresh adaptive attacks against the frozen retained-view pipeline, and meaningful
victim/utility controls. Replaying saved v1 evasions does not satisfy that claim.

A v3 extractor or additional new architecture is contingent on interpretable
results and a separately frozen experiment. There is no promise to discover a
new robust defense by tonight, and no reason to launch another broad pilot before
the current question has a result.

## Human commands

```bash
cd /scratch/vdm5128/fol-detector
/usr/bin/python3.12 scripts/review.py e4
/usr/bin/python3.12 scripts/review.py e6b --run-id e6b_main_v1
/usr/bin/python3.12 scripts/review.py e6b --run-id e6b_modeB_200_v2
```

The scorer's existing E4 rule still applies: below 0.80 technique or scope
agreement requires correction and rerunning affected E4 analysis. Rejected
evasions must be disclosed; do not delete them or silently count them as validated.

## Saved execution status, October 11 at 15:31 EDT

Protocol and launch-path fix are frozen at commit `3992df3`, before inference.
Primary job **56266964** runs the 6,366-row Qwen study; dependent job
**56266965** changes only the judge to Llama using identical extraction receipts.
CPU collector **56266966** waits for both audited runs and all 70 valid human
reviews, then builds the consolidated report/PDF. No report is automatically sent.
The new allocation was pending with reason `Reservation`; Slurm supplied no
estimated start time. Requested compute limits are four hours plus three hours,
beyond queue time. Completion tonight remains possible but is not guaranteed.

The prior allocation 56266752 passed a real CUDA operation but failed on a long
ZeroMQ socket path before model initialization or any experimental request.
The short physical `/tmp` socket path was independently bound with ZeroMQ on
the login node (67 bytes), and all 16 affected retention/package tests passed.
Earlier full-suite validation passed 81 tests. Preserve the failure history in
`results/retention_execution_oct11/jobs.json`; do not relabel startup as successful
model inference. Required model completions are checked inside each new job.

The consolidated candidate currently remains **UNFINISHED**, pending these new
results and human reviews. Original thesis files are unchanged; 41 audited
corrections are applied only to the consolidated candidate. A negative retention
finding can be reported honestly; it does not become a missing result merely
because the decision gate fails.
