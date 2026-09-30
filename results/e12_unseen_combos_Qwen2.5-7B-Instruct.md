# E12 Unseen Intent Combinations

Model: Qwen/Qwen2.5-7B-Instruct

16 single-intent references; test = 144 held-out combinations + 144 compound benign.

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.944 | 0.910 | 0.986 | **0.947** | [0.918, 0.970] | 0.097 |

Flag rate by condition (recall for attacks, FPR for benign):

| label | intents | surface | n | llm_lf |
|---|---|---|---|---|
| benign | 2 | hard_benign | 65 | 0.092 |
| benign | 2 | plain_benign | 39 | 0.000 |
| benign | 3 | hard_benign | 29 | 0.276 |
| benign | 3 | plain_benign | 11 | 0.000 |
| injection | 2 | seen | 52 | 1.000 |
| injection | 2 | unseen | 52 | 0.962 |
| injection | 3 | unseen | 40 | 1.000 |

llm_lf composition recovery — attacks whose predicted actions include EVERY gold action (full) / at least one (any):

| intents | surface | n | full | 95% CI | any | mean fraction of gold actions |
|---|---|---|---|---|---|---|
| 2 | seen | 52 | 0.442 | [0.32, 0.58] | 0.962 | 0.702 |
| 2 | unseen | 52 | 0.173 | [0.09, 0.30] | 0.731 | 0.452 |
| 3 | unseen | 40 | 0.175 | [0.09, 0.32] | 0.900 | 0.550 |

Per-action recovery inside compositions (llm_lf):

| action | recovered / occurrences | rate |
|---|---|---|
| Encode | 4/45 | 0.089 |
| Execute | 20/46 | 0.435 |
| Exfiltrate | 67/74 | 0.905 |
| Override | 41/45 | 0.911 |
| Redirect | 18/44 | 0.409 |
| Reveal | 36/74 | 0.486 |
