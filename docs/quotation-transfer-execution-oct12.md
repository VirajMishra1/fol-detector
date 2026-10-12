# External quotation transfer execution — October 12, 2026

The student authorized the bounded exploratory study while writing the thesis.
Initial code/protocol freeze commit: `e3e831f` (six new files only). Existing experimental
source, original thesis, human judgments and prior stopped selection are preserved.

Eight focused tests passed: proportional/outcome-independent sampling, source
row preservation, immutable resumes and shared judge input, metadata exclusion
and grounded context, retry exhaustion/fail-closed behavior and receipt reuse,
raw/sampling tamper rejection, and idempotent/uncertain Slurm submission handling.
The eighth test covers both tokenizer return formats and rejects nested batches.
Python compilation, shell syntax and whitespace checks passed.

The selected cohort will have 400 previously evaluated examples: 100 attacks
and 100 benign examples each from OPI and PromptSleuth Hard. Existing tasks,
channels and labels are preserved. Cached local tokenizers check every prompt
before GPU submission; no silent clipping or new extraction is permitted.

Run IDs: `retention_v2_quote_transfer_qwen1` and
`retention_v2_quote_transfer_llama1`. The workflow journal is
`results/quotation_transfer_oct12/jobs.json`. Maximum resource authorization:
two A100 jobs, one hour each, followed by one CPU report collector. Initial
judge calls are capped at 3,200 (6,400 attempts including allowed retries),
plus four generic preflight calls; no new human annotation or attacker calls.

Frozen protocol: `docs/quotation-transfer-plan-oct12.md`. Launch and collection:

```bash
.venv-oct11/bin/python scripts/quotation_transfer_workflow.py submit
.venv-oct11/bin/python scripts/quotation_transfer_workflow.py report
```

The report command audits all raw results and recomputes the eight-test Holm
correction. The collector submits no further inference jobs and records
infrastructure/audit failure explicitly. Aggregate tables and figure are
generated regardless of whether the scientific outcome is favorable.

At this checkpoint, cached tokenizer/context checks are underway. Submission
IDs and completed outcomes will be appended once available. This study is
exposed exploratory transfer evidence, not the skipped confirmation.

## Pre-inference tokenizer correction

The cached tokenizer API returned a mapping rather than a plain ID sequence.
The initial count of two measured mapping keys, not tokens. No GPU jobs or
model calls occurred. A regression test and output-shape/plausibility guards
were added; all eight tests then passed. Final pre-inference code/protocol
commit is `70cc21c`. The original preparation directories are retained under
`*_preflight_rejected` with an explicit rejection receipt; fresh manifests
will record the corrected freeze. Prompts, cohort sampling and scientific
analysis definitions did not change.

## Submitted jobs and queue checkpoint

The corrected token checks completed before submission. Maximum prompt lengths
were 1,222 tokens for Qwen and 1,182 for Llama; both are safely below the
8,192-token context including the 32-token response allowance. The final
manifests share cohort hash
`366815a3fc48bcae9f66644b1403701d18406fb0154e58105f059fd1b7a78397`.

- Qwen GPU: `56287918`.
- Llama GPU: `56287919`.
- CPU audit/report collector: `56287920`, dependent on both GPU jobs finishing
  (`afterany`), so failures are recorded rather than leaving a silent report wait.

Submission completed October 12 at 11:57 Eastern. Both GPU jobs are pending
with Slurm reason `Reservation`; no inference results exist yet. Scheduler
estimates changed during inspection: initially both October 14 around 04:00
Eastern, later Qwen October 12 around 15:03 and Llama October 14 around 04:00.
These are mutable queue estimates, not promised start times. The alternate
A100 priority partition requires an allocation/reservation not available to
the current open-account jobs. The frozen A100 requests remain queued; no
extra GPU jobs were submitted and no other account was charged.

The automatic collector will write aggregate results to
`docs/quotation-transfer-results-oct12.md` and
`results/quotation_transfer_oct12/report.{json,md}`, with figure
`results/quotation_transfer_oct12/external_transfer.png`. Infrastructure or
audit failure is recorded in `jobs.json`; it is not a negative scientific
result. The original failed selection checksum is pinned in that journal.

## Later queue update

Slurm subsequently started Qwen job 56287918 on October 12 at 12:10:06 Eastern.
Llama 56287919 remains pending and the report collector waits for both jobs.
This illustrates why earlier scheduler start estimates were not guarantees.
There is no completed two-judge transfer result at this checkpoint.
