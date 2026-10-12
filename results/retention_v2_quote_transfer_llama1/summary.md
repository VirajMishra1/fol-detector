# retention_v2_quote_transfer_llama1: exploratory external quotation transfer

Status: **complete**; 400/400 rows.

| Cohort | Label | Original quotes | Revised quotes | Original + context | Revised + context |
|---|---|---:|---:|---:|---:|
| opi | benign | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) |
| opi | injection | 40/100 (40.0%) | 0/100 (0.0%) | 43/100 (43.0%) | 8/100 (8.0%) |
| psbench_hard | benign | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) | 0/100 (0.0%) |
| psbench_hard | injection | 27/100 (27.0%) | 0/100 (0.0%) | 28/100 (28.0%) | 4/100 (4.0%) |

Benign blocking is false-positive rate; attack blocking is detection.

Borrowed extraction failures: 0; judge-stage failures: 0.

## Limits

- Previously evaluated external examples; no untouched confirmation claim.
- Existing source labels and tasks reused; no new independent human validation.
- Balanced label sampling, proportional task allocation; sample rates are not deployment prevalence.
- Few task clusters; Wilson/paired tests are row-level, cluster bootstrap is a sensitivity only.
- Benign blocking is a utility proxy, not clean application task completion.
- No new comparator, prompt selection, tuning, fresh adaptation or automatic continuation.
