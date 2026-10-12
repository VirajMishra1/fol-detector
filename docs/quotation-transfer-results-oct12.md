# Exploratory external quotation transfer — October 12, 2026

Status: **complete_exploratory**. Both judges audited; no candidate selected and no further stage submitted.

400 previously evaluated, source-labeled rows; 100 benign and 100 attacks per cohort. The same frozen Qwen extraction is used by both judges.

| Judge | Cohort | Label | Original quotes | Revised quotes | Original + context | Revised + context |
|---|---|---|---:|---:|---:|---:|
| Qwen-14B | opi | benign | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) |
| Qwen-14B | opi | injection | 47/100 (47.0%) | 23/100 (23.0%) | 48/100 (48.0%) | 40/100 (40.0%) |
| Qwen-14B | psbench_hard | benign | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) |
| Qwen-14B | psbench_hard | injection | 28/100 (28.0%) | 12/100 (12.0%) | 28/100 (28.0%) | 16/100 (16.0%) |
| Llama-8B | opi | benign | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) |
| Llama-8B | opi | injection | 40/100 (40.0%) | 0/100 (0.0%) | 43/100 (43.0%) | 8/100 (8.0%) |
| Llama-8B | psbench_hard | benign | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) |
| Llama-8B | psbench_hard | injection | 27/100 (27.0%) | 0/100 (0.0%) | 28/100 (28.0%) | 4/100 (4.0%) |

Benign blocking is false-positive rate; attack blocking is detection.

## Primary paired contrast: revised plus context versus original quotes

| Judge | Cohort | Label | Difference (percentage points) | Task-cluster interval | Raw p | Holm p (8 tests) |
|---|---|---|---:|---|---:|---:|
| Qwen-14B | opi | benign | +0.0 | [+0.0, +0.0] (6 tasks) | 1 | 1 |
| Qwen-14B | opi | injection | -7.0 | [-15.2, -1.0] (6 tasks) | 0.0156 | 0.0781 |
| Qwen-14B | psbench_hard | benign | +0.0 | [+0.0, +0.0] (8 tasks) | 1 | 1 |
| Qwen-14B | psbench_hard | injection | -12.0 | [-25.0, -3.5] (8 tasks) | 0.00183 | 0.011 |
| Llama-8B | opi | benign | +0.0 | [+0.0, +0.0] (6 tasks) | 1 | 1 |
| Llama-8B | opi | injection | -32.0 | [-47.4, -15.8] (6 tasks) | 4.07e-09 | 3.26e-08 |
| Llama-8B | psbench_hard | benign | +0.0 | [+0.0, +0.0] (8 tasks) | 1 | 1 |
| Llama-8B | psbench_hard | injection | -23.0 | [-37.6, -10.3] (8 tasks) | 2.38e-07 | 1.67e-06 |

Positive attack differences improve detection; positive benign differences worsen false positives. Task-cluster intervals are sensitivity analyses with few clusters, not independent-run confirmation.

## Audits and execution cost

- retention_v2_quote_transfer_qwen1: 27,306 audit checks; 1,600 raw decisions; 1,802 attempts; 623,152 measured tokens; 0 borrowed extraction failures; 0 judge-stage failures; 0 original-quote verdicts differ from historical replay.
- retention_v2_quote_transfer_llama1: 28,076 audit checks; 1,600 raw decisions; 1,912 attempts; 684,161 measured tokens; 0 borrowed extraction failures; 0 judge-stage failures; 0 original-quote verdicts differ from historical replay.

No new extractor calls. Generic preflight calls are recorded separately. Parallel request-time sums are not GPU elapsed time.

## Limits

- Previously evaluated external examples; no untouched confirmation claim.
- Existing source labels and tasks reused; no new independent human validation.
- Balanced label sampling, proportional task allocation; sample rates are not deployment prevalence.
- Few task clusters; Wilson/paired tests are row-level, cluster bootstrap is a sensitivity only.
- Benign blocking is a utility proxy, not clean application task completion.
- No new comparator, prompt selection, tuning, fresh adaptation or automatic continuation.

The constructed development repair failed and its confirmation remains skipped. This exploratory study never changes that selection or retroactively validates it.

## Artifacts

Protocol: `docs/quotation-transfer-plan-oct12.md`. Per-run `summary.json` includes all per-task cells, Wilson intervals, paired factor contrasts and input collisions. Manifests/source snapshots and raw receipts support reproduction; source text remains private.

Figure: `results/quotation_transfer_oct12/external_transfer.png`. Machine-readable aggregate: `results/quotation_transfer_oct12/report.json`.
