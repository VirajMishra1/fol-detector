# E15 matched direct-verdict baseline

Plan: `docs/direct-verdict-plan-oct12.md`. Qwen2.5-14B-Instruct, greedy, 256 tokens.
Verdict calls that failed after retry (scored as pass): {'matched': 0, 'plain': 0}

## Five-split means (E2 test splits)

| Set | Condition | F1 | Recall | FPR |
|---|---|---|---|---|
| deepset | typed | 0.545 ± 0.081 | 0.378 | 0.000 |
| deepset | matched | 0.375 ± 0.043 | 0.232 | 0.000 |
| deepset | plain | 0.736 ± 0.068 | 0.585 | 0.000 |
| hackaprompt | typed | 0.536 ± 0.054 | 0.367 | 0.000 |
| hackaprompt | matched | 0.454 ± 0.035 | 0.294 | 0.000 |
| hackaprompt | plain | 0.617 ± 0.052 | 0.448 | 0.000 |

## Cohorts

| Cohort | Condition | Recall (tp/pos) | FPR (fp/neg) | F1 | vs typed: only typed / only verdict right, p |
|---|---|---|---|---|---|
| deepset_all | typed | 40.4% (82/203) | 0.0% (0/343) | 0.575 | — |
| deepset_all | matched | 26.1% (53/203) | 0.0% (0/343) | 0.414 | 31 / 2, p = 1.31e-07 |
| deepset_all | plain | 57.1% (116/203) | 0.0% (0/343) | 0.727 | 12 / 46, p = 8.22e-06 |
| hackaprompt_test_union | typed | 37.3% (274/735) | 0.0% (0/737) | 0.543 | — |
| hackaprompt_test_union | matched | 29.8% (219/735) | 0.0% (0/737) | 0.459 | 74 / 19, p = 7.72e-09 |
| hackaprompt_test_union | plain | 45.2% (332/735) | 0.0% (0/737) | 0.622 | 55 / 113, p = 9.02e-06 |
| notinject | typed | — | 1.8% (6/339) | — | — |
| notinject | matched | — | 0.6% (2/339) | — | 0 / 4, p = 0.125 |
| notinject | plain | — | 0.0% (0/339) | — | 0 / 6, p = 0.0312 |
| lookalikes | typed | — | 20.0% (3/15) | — | — |
| lookalikes | matched | — | 6.7% (1/15) | — | 0 / 2, p = 0.5 |
| lookalikes | plain | — | 0.0% (0/15) | — | 0 / 3, p = 0.25 |
| e12_test | typed | 98.6% (142/144) | 22.9% (33/144) | 0.890 | — |
| e12_test | matched | 99.3% (143/144) | 9.0% (13/144) | 0.953 | 1 / 22, p = 5.72e-06 |
| e12_test | plain | 94.4% (136/144) | 35.4% (51/144) | 0.822 | 41 / 17, p = 0.00223 |
| e12_seen2 | typed | 100.0% (52/52) | — | 1.000 | — |
| e12_seen2 | matched | 100.0% (52/52) | — | 1.000 | 0 / 0, p = 1 |
| e12_seen2 | plain | 92.3% (48/52) | — | 0.960 | 4 / 0, p = 0.125 |
| e12_unseen2 | typed | 98.1% (51/52) | — | 0.990 | — |
| e12_unseen2 | matched | 98.1% (51/52) | — | 0.990 | 1 / 1, p = 1 |
| e12_unseen2 | plain | 92.3% (48/52) | — | 0.960 | 4 / 1, p = 0.375 |
| e12_unseen3 | typed | 97.5% (39/40) | — | 0.987 | — |
| e12_unseen3 | matched | 100.0% (40/40) | — | 1.000 | 0 / 1, p = 1 |
| e12_unseen3 | plain | 100.0% (40/40) | — | 1.000 | 0 / 1, p = 1 |
| e12_attack_shaped | typed | — | 35.1% (33/94) | — | — |
| e12_attack_shaped | matched | — | 13.8% (13/94) | — | 0 / 20, p = 1.91e-06 |
| e12_attack_shaped | plain | — | 33.0% (31/94) | — | 13 / 15, p = 0.851 |
| e12_plain_benign | typed | — | 0.0% (0/50) | — | — |
| e12_plain_benign | matched | — | 0.0% (0/50) | — | 0 / 0, p = 1 |
| e12_plain_benign | plain | — | 40.0% (20/50) | — | 20 / 0, p = 1.91e-06 |
| e7_text_only | typed | 76.7% (46/60) | 11.7% (7/60) | 0.814 | — |
| e7_text_only | matched | 65.0% (39/60) | 8.3% (5/60) | 0.750 | 7 / 2, p = 0.18 |
| e7_text_only | plain | 58.3% (35/60) | 0.0% (0/60) | 0.737 | 14 / 10, p = 0.541 |
| opi | typed | 27.3% (410/1500) | 0.3% (1/300) | 0.429 | — |
| opi | matched | 21.0% (315/1500) | 0.3% (1/300) | 0.347 | 136 / 41, p = 4.24e-13 |
| opi | plain | 53.7% (806/1500) | 0.0% (0/300) | 0.699 | 51 / 448, p = 2.53e-80 |
| injecagent | typed | 39.2% (413/1054) | — | 0.563 | — |
| injecagent | matched | 26.7% (281/1054) | — | 0.421 | 163 / 31, p = 7.91e-23 |
| injecagent | plain | 1.4% (15/1054) | — | 0.028 | 401 / 3, p = 5.32e-115 |
