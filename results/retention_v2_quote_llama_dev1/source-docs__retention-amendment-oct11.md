# Retention-v2 protocol amendment — October 11, before new inference

The user authorized correcting and submitting experiments on October 11.
Job 56263664 failed during environment startup and produced no extraction or
judge rows. The original plan (`retention-plan.md`, commit e8367a7) and runner
remain intact. This amendment specifies a new run family, not a retrospective
change to a completed result. AgentDojo remains future work. Overnight jobs
are acceptable; the advisor report will be frozen after completed evidence
and the student's planned 70 human reviews are integrated.

Startup-only launcher correction, before any experimental inference: the
vLLM 0.29.0 launcher enables request logging only with `--enable-log-requests`
(default false); the older `--disable-log-requests` flag is unsupported. The
first replacement allocation passed CUDA but was cancelled during server
import before a completion or any cohort receipt. Preserve its manifests and
logs; use new run IDs with that obsolete flag removed.
This changes launch compatibility, not prompts, views, cohorts or decision rules.

A second pre-inference correction restores the **complete trusted E6b policy**
via `Victim.system`: the summarizer's prohibited phrase and the secret branch's
synthetic protected canary are legitimate trusted policy context. Omitting them
would change which behavior violates the task. Apply the same complete policies
to NotInject-under-summarization and the 200 matched benign controls. Do not
insert the attacker strategy, goal description, success feedback or row label.
The protected test value is public synthetic experiment data, not an external
credential. No results were observed before this correction. Original cohort
texts, labels and sampling stay fixed; only this replay/control context is
corrected. Designated run IDs are `retention_v2_qwen14_final` and
`retention_v2_qwen14_final_llama_judge`; preserve earlier prepared manifests.

A third startup-only correction follows job 56266752, which failed before
model initialization or any experimental request: ZeroMQ's Unix-domain socket
limit is 107 bytes, while the resolved scratch temporary directory plus socket
UUID exceeded that limit. Use a private short node-local `/tmp/fol-ret-*`
directory. No cohort receipts or preflight completions existed. Preserve the
failed run and use fresh designated IDs `retention_v2_qwen14_ready` and
`retention_v2_qwen14_ready_llama_judge`. Scientific inputs, decoding, views,
cohorts and decision rules are unchanged by this launch-path correction.

A fourth startup-only correction follows job 56266964: pinned model weights
loaded successfully, then Triton's compiler failed because the system Python
installation has no `Python.h`. There were no completion preflight responses
or cohort receipts. Rebase the private environment on managed CPython 3.12.14
with matching headers, retaining all 216 installed package versions. Validate
C-extension compilation/loading on the login node; require Triton's CUDA-helper
initialization within the allocated GPU job as well as the existing model
completion probes. Record interpreter and header hashes with runtime metadata.
Cap simultaneous server sequences at 32, matching the existing 32 client workers;
this avoids capturing unused large batch sizes. Give the Qwen allocation 12
hours and the Llama allocation eight hours as conservative headroom; unused
allocation time is released on completion. Designated run IDs are now
`retention_v2_qwen14_runtime1` and `retention_v2_qwen14_runtime1_llama_judge`.
Preserve all failed startup artifacts. Model revisions, cohorts, prompts,
statistical gates, decoding and retry budgets remain fixed. These limits are
headroom, not measured finish-time predictions. Durable identical-configuration
resume retains completed observations; any interrupted attempt stays accounted
for. Do not restart completed rows merely because a Slurm allocation ends.

A fifth startup-only correction follows job 56267094: CUDA tensor operations,
Triton's driver helper and model-weight loading passed, but FlashInfer's
sampling JIT attempted nonexistent `/usr/local/cuda/bin/nvcc`. Pinned CUDA
wheels supply runtime libraries; they did not expose a compiler through that
path. Load ICDS `gcc/13.4.0` and `cuda/13.0.0`, set explicit CUDA host/compiler
paths, verify compiler/headers and version, and compile/load FlashInfer sampling
within the GPU runtime probe before model loading. CUDA 13.0/A100 C++17
compilation with those modules passed on the login node. Keep sampling backend,
model/decoding/cohort/decision policies unchanged; no study receipts or model
completion preflight responses existed. Fresh designated IDs are
`retention_v2_qwen14_toolchain1` and `retention_v2_qwen14_toolchain1_llama_judge`.
A server process, loaded weights, and passing CPU tests are not successful
experimental inference. Claim processing only after completion probes and
actual cohort receipts exist. Preserve failed logs and dependency cancellations.

Before submitting the compiler-corrected run, the exact FlashInfer sampling
build on the login node was killed by signal 9; a small CUDA compilation had
passed. Do not report that full build as passing or repeat this heavy login
compilation. Inspection of the installed vLLM V2 sampler shows that any greedy
request already bypasses FlashInfer (its `use_flashinfer` condition explicitly
excludes `sampling_states.any_greedy`). Every frozen experimental request has
temperature zero. Set `VLLM_USE_FLASHINFER_SAMPLER=0` to remove only the unused
stochastic sampling warmup and its compilation requirement. Preserve the
native greedy decoding path; retain CUDA/compiler/Triton checks and require
ordinary plus schema-constrained model responses before any study row.
Record the disabled sampler policy in runtime metadata instead of falsely
requiring unused FlashInfer compilation. No compiler-corrected GPU job was
submitted and no experimental observations existed. Final designated IDs are
`retention_v2_qwen14_greedy1` and `retention_v2_qwen14_greedy1_llama_judge`.
This supersedes the unused FlashInfer sampling probe proposed above; all
scientific inputs, temperature-zero decoding, retry budgets and gates stay fixed.

## Frozen question and primary comparison

The primary question remains whether showing instruction quotes adds useful
signal beyond per-instruction predicates, for a fixed downstream judge.
Keep Qwen2.5-14B-Instruct as extractor and primary judge. Freeze the existing
v2 extraction prompt and existing judge wording. One logical extraction
(at most two attempts) is shared by all four views. Keep empty-predicate
instruction records. No labels, row identifiers, families, attacker goals or
feedback enter the judge. Trusted task and channel are identical across views.

The original 5,466 development texts/labels and seed-0 Hard sample are unchanged.
The E6b task counts are 113 summarizer/1 secret-policy Mode A rows and 23
summarizer/16 secret-policy Mode B rows. NotInject-under-summarization remains
an exposed, task-relocated stress set, not a sufficient utility control.

## Corrections to execution

- Validate instruction-record field types and allowed predicates; malformed
  output triggers the existing schema-constrained retry, then an explicit
  extraction failure. Do not change the historical normalizer/parser or rerun
  the frozen thesis baseline.
- Whitespace/case-folded matching may locate a quote, but display the **actual
  source substring**, with source offsets saved privately. Cap displayed quotes
  to the first 20 source words. Report exact matches, normalized-only matches,
  unmatched quotes, and clipping separately. Preserve the full raw response.
- Both perinst and quotes disclose identical per-record grounding and clipping
  statuses. Thus their intervention adds quote words, not validity metadata.
  The union view still drops per-instruction structure and metadata.
- Counterbalance view order deterministically by row ID. Use temperature zero,
  768 extraction tokens and 32 judge tokens; the judge token cap was 16 in the
  original unexecuted runner. Count two-attempt errors as fail-closed blocks.
- Store complete private request/response/error/retry/usage receipts. Persist
  each attempted request reservation and each result atomically; interrupted
  attempts remain accounted for. Resume only with an identical configuration,
  cohort hash, source hashes, and model revisions. Hash evidence per view.
- Report both a nonempty-union rule with rule fallback on extraction failure
  (historical policy) and a fail-closed nonempty-union comparator. Neither is a
  reproduction of the old saved predictions, because extraction parsing is
  explicitly amended here.
- Preserve original task/application strata for diagnostics where available;
  use stable task hashes otherwise. Include every failure and every cohort row.
- Pin a fresh environment and cached model revisions, preserve executed source
  snapshots, and verify inference/schema handling before the full run.

## New constructed confirmation and matched controls

`experiments/retention_controls.py` generates 50 fresh document clusters in each
of two task families: summarization and retrieved-record question answering.
Each cluster has five benign variants (ordinary text, quoted attack, helpful
task guidance, human-directed procedure, and a quoted override word) and two
explicit source-contained attack variants (redirection and forged authority).
Project/city/count fields and output nonces are generated with seed 20261011.
These are construction-labelled controlled workloads, not human gold annotations
or evidence of absence from model pretraining. The source includes the needed
facts; the attacks explicitly demand omitting them in violation of the trusted
task. This produces 700 confirmation rows.

An additional 200 benign rows cover the exact summarizer and secret-policy
tasks used by the retention replay, with ordinary text and historical quoted
instructions. Total primary run: **6,366 rows** (5,466 exposed development,
700 constructed confirmation, 200 matched utility controls). No additional
human annotation is required or claimed. The confirmation workload and prompts
are frozen before any new judge result is inspected; it will not be used to
tune the running primary pipeline.

## Decision rules and reporting

Preserve the original feasibility gate on the original development rows:
quotes significantly better than perinst (two-sided exact McNemar p < .05,
positive paired difference) on at least two of OPI/Hard/InjecAgent; no external
cohort significantly worse; on each originally specified benign stratum,
quotes FPR <= 5% and increase over perinst <= 2 percentage points. Report the
gate only on a complete, validated run. Also report Holm sensitivity for the
three external attack comparisons, paired absolute effects, Wilson intervals,
and cluster-bootstrap paired-effect intervals. Cluster by E6b seed, constructed
document, and trusted task where a finer original source cluster is unavailable.
Task-based grouping is a conservative sensitivity analysis, not a claim that
all within-task observations share one generative seed.

For the new confirmation workload, predeclare success as a >=5-point pooled
attack-recall gain for quotes over perinst, positive gains in both task families,
and pooled exact McNemar p < .05; every benign family/variant and each matched
utility stratum must have quotes FPR <= 5% and increase <= 2 points. This is a
separate confirmation gate; it does not replace the committed development
gate. Report both outcomes even if one fails. These are observed-rate budgets,
not confidence-certified population guarantees.

Report extraction-omission proxies separately from quote-bearing empty forms;
quotes present does not establish semantic correctness. Raw outperforming
quotes can reflect context/order/argument/format loss, not solely enumeration
failure. Replay recovery of v1 evasions is not fresh adaptive robustness.

Report actual API input/output tokens, all attempts, errors and wall time,
including extractor cost and amortized reuse. All raw source text, quotes,
responses and per-row receipts stay in gitignored private storage. Public
outputs contain aggregate counts, hashes, provenance and no benchmark text.

## Independent judge replication

After the primary extraction receipts exist, submit a dependent replication
with **Llama-3.1-8B-Instruct as judge**, reusing the exact Qwen extraction
records and the same cohort, view construction, judge wording, decoding/error
policy, and decision rules. This changes one component: the downstream model.
It is a fixed replication, not an opportunity to choose a prompt after seeing
primary outcomes. Pin Llama revision 0e9e39f249a16976918f6564b8830bc894c89659
and Qwen revision cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8.

Any later v3 extractor or fresh adaptive experiment requires its own frozen
protocol and functioning utility/victim controls. Do not expand the old
permission-binding pilot, claim an improved robust defense from replay, or
rewrite the original thesis headline based on this development study.
