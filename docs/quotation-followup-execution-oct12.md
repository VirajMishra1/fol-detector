# Quotation follow-up execution — October 12

The student authorized the study while working on the comprehensive thesis.
Protocol and code were frozen at commit `72b901b131ead179041f2add300177fe93eb87d7` before inference.
Seven new follow-up tests and twelve existing retention tests passed across the
final validation checks; shell syntax and staged diff checks passed.

| Job | Role | Initial state |
|---|---|---|
| 56284264 | Qwen-14B development, 200 rows / four arms | running; startup |
| 56284265 | Llama-8B development, same Qwen extractions | pending reservation |
| 56284266 | audit and frozen select/stop decision | pending dependency |

Runtime CUDA and Triton preflights passed on Qwen's allocated A100; model
completion preflight and experimental receipts were still pending at this
checkpoint. Read current Slurm states, per-run progress and audits; this table
is a historical snapshot, not completion evidence.

The collector automatically advances only after the same candidate passes
the frozen development criteria with both judges. It can submit at most two
additional confirmation GPU jobs, then generate audited results, a comparison
figure and `docs/quotation-followup-results-oct12.md`. A failed development
gate produces an audited negative report and stops before holdout.

Only Qwen2.5-14B and Llama-3.1-8B are experimental models. They run on ICDS;
no hosted attacker/API model is part of this follow-up. Construction labels
and deterministic checks require no additional human review. A positive result
supports the measured controlled workload, not broad robustness or acceptance.

Progress and job IDs: `results/quotation_followup_oct12/jobs.json`.
Protocol: `docs/quotation-followup-plan-oct12.md`.
Original retention studies, thesis source and human judgments are unchanged.

## Completed execution

Qwen 56284264 and Llama 56284265 completed with exit 0:0 in 4m46s and
4m31s; each completed 200 shared development inputs across four arms. Both
independent audits passed 10,372 checks with zero extraction or judge failures.
Collector 56284266 completed and stopped before holdout because neither
candidate met the criteria with both judges. No confirmation jobs were submitted.
The aggregate report, figure and thesis discussion are saved under the paths
in `docs/quotation-followup-assessment-oct12.md`. No follow-up jobs remain active.
