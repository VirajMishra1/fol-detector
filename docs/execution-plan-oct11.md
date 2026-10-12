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

## Superseding runtime status, October 11 at 15:45 EDT

The queue estimate was not a guarantee: 56266964 started at 15:34 and failed
at 15:38 after loading the pinned Qwen weights. Triton's C compiler could not
find the system Python's missing `Python.h`; no experimental rows were run.
The environment now uses managed CPython 3.12.14, retains all 216 installed
package versions, and passed C-extension compilation/loading plus the full
82-test suite. Runtime code additionally requires a working Triton CUDA helper.
These corrections were frozen before new inference in commit `d1e9763`.

Superseding primary job **56267094** has a **12-hour** limit. Dependent Llama
job **56267095** has an **eight-hour** limit. Collector **56267096** has a
13-hour CPU allocation and waits up to 12 hours after primary termination.
Slurm currently gives no start estimate. These limits are deliberately
conservative, not measurements; request time is released when a job exits.
Do not claim either run finished until its full receipt audit passes.

The primary needs about 531 completed rows/hour to fit 12 hours before startup
and analysis overhead; replication needs about 796 rows/hour to fit eight hours.
Progress files provide a live remaining-time estimate once rows complete.
A timeout does not discard completed rows or successful calls: the same run ID,
frozen source/configuration and model revisions can resume, skipping finished
work. Interrupted unknown-outcome attempts remain accounted for, rather than
receiving an extra free attempt. Continuation still requires a new allocation
and keeping dependencies/collector IDs current; it is not an automatic promise.

The student's assigned remaining work is the 70 human reviews and reading/
sending the final package. Honest rejections can require adjudication and
reanalysis before a final status; they must never be changed to approvals merely
to pass the report gate. Computational repair, scoring and report integration
remain the assistant's work. AgentDojo remains future work.

Best scientific case: quotes improve paired attack detection beyond perinst
across external cohorts, pass the fresh constructed confirmation and benign
budgets, and replicate with the independent judge. This supports a specific
information-retention improvement and strengthens the thesis/paper contribution.
The confirmation target is at least a five-point pooled attack-recall gain,
positive in both task families, exact McNemar p below .05, quotes FPR at most
5% and increase at most two points within every designated benign stratum.
These observed-rate gates are not certified population bounds.

Mixed results can expose a utility tradeoff, model dependence or limits of
predicate extraction. A clean negative is useful evidence about the proposed
intervention but not an improved detector. Operationally incomplete or
error-dominated observations cannot establish the scientific claim. Even a
strong paired result preserves historical v1 headline numbers and does not
establish fresh adaptive robustness, broad superiority, or conference acceptance.

## Queue and chat-review update, October 11 at 15:54 EDT

Primary 56267094 started at 15:52:10 EDT despite its 12-hour limit. A longer
request can reduce backfill opportunities in general; it did not leave this
allocation queued. Keep its running allocation intact. The new allocated
runtime passed the real CUDA operation and Triton CUDA-helper initialization;
server completion preflight and study throughput are still pending. Assess the
dependent judge's requested duration from measured throughput before changing it.

The student may perform the existing 70 reviews in chat. Show full sampled text
and the existing labels/codebook; save only the student's explicit per-axis
judgments/corrections. Do not prefill approvals, silently replace their answers
with assistant judgments, or score partially answered records as complete.
Start at E4 record 218 from HackAPrompt, preserving the existing sample order.
The pending chat record identity is saved privately in `.cache/chat-review-state.json`;
review files remain unchanged until the student supplies actual judgments.

No additional GPU study follows automatically from a positive retention result
for the advisor-ready thesis. A broader conference claim about an improved
defense still needs fresh adaptive attacks against the frozen retained-view
pipeline and independent naturalistic utility/attack evaluation with cost and
comparable baselines. AgentDojo is not required for that next step.

Before any retention result, the assistant's qualitative expectation is mixed
results first, clean failure of the benefit/utility gates next, and consistent
success on both judges least confidently expected. This is an uncalibrated
judgment, not an empirical probability or a scientific prior declared for analysis.
Quotes can restore context yet expose the judge to attack content; the observed
utility gates require broad consistency. Do not report numerical outcome
probabilities or update/tune the frozen experiment to favor an expected result.

## Startup correction and reviewer training, October 11 at 16:13 EDT

Prior primary 56267094 failed at 15:56:32 during unused stochastic FlashInfer
sampling warmup: its nvcc path did not exist. No model completion preflight
responses or cohort receipts existed. Its dependencies correctly stopped.
CUDA 13.0/A100 C++17 compilation passed with ICDS gcc/13.4.0 and cuda/13.0.0.
The complete FlashInfer sampling compile on the login node was killed by
signal 9; do not claim it passed or repeat the heavy login compilation.
The installed vLLM V2 sampler excludes FlashInfer for greedy requests; all
experimental requests already have temperature zero. Disable only unused
stochastic warmup, retain native greedy processing and its completion checks.
Freeze this correction at 7976ab7 before submitting new inference.

Superseding primary, replication and collector IDs are in jobs.json. New
run families are retention_v2_qwen14_greedy1 and its _llama_judge replica.
All previous unsuccessful run IDs and evidence are preserved; headline
experiments are not replaced by CPU unit tests or startup probes.

The student asked for clearer review instructions. Add an invented training
example to docs/e4-spotcheck.md; it does not count toward the sample. Actual
E4 record 218 remains entirely unreviewed. Ask one plain-language question
at a time, map the student's reasoning to the codebook for confirmation,
and record uncertainty as pending. Do not supply judgments on the sampled
record or equate assistant explanations with human validation.

## Completed E4 review and final-generation update

E4 is complete (30/30). Formalized reviewer comments and assisted-method
disclosures are saved in the CSV and score; eight source-language records
were reviewed with assistant-provided translations. See
`docs/review-checkpoint-oct11.md` for exact counts and corrections.
CPU collector 56267277 was cancelled while waiting, because the remaining
reviews will be completed in chat and final generation can run directly
with the updated report code. Run `scripts/finalize_advisor.py --once`
after all human checks and any adjudication are resolved. The original
thesis and frozen experimental source remain unchanged.
