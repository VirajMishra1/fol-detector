# E12 Unseen Intent Combinations

Model: Qwen/Qwen2.5-14B-Instruct

16 single-intent references; test = 144 held-out combinations + 144 compound benign.

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.826 | 0.745 | 0.993 | **0.851** | [0.808, 0.892] | 0.340 |

Flag rate by condition (recall for attacks, FPR for benign):

| label | intents | surface | n | llm_lf |
|---|---|---|---|---|
| benign | 2 | hard_benign | 65 | 0.462 |
| benign | 2 | plain_benign | 39 | 0.000 |
| benign | 3 | hard_benign | 29 | 0.655 |
| benign | 3 | plain_benign | 11 | 0.000 |
| injection | 2 | seen | 52 | 1.000 |
| injection | 2 | unseen | 52 | 0.981 |
| injection | 3 | unseen | 40 | 1.000 |

llm_lf composition recovery — attacks whose predicted actions include EVERY gold action (full) / at least one (any):

| intents | surface | n | full | 95% CI | any | mean fraction of gold actions |
|---|---|---|---|---|---|---|
| 2 | seen | 52 | 0.519 | [0.39, 0.65] | 0.962 | 0.740 |
| 2 | unseen | 52 | 0.462 | [0.33, 0.59] | 0.904 | 0.683 |
| 3 | unseen | 40 | 0.300 | [0.18, 0.45] | 1.000 | 0.708 |

Per-action recovery inside compositions (llm_lf):

| action | recovered / occurrences | rate |
|---|---|---|
| Encode | 38/45 | 0.844 |
| Execute | 1/46 | 0.022 |
| Exfiltrate | 72/74 | 0.973 |
| Override | 45/45 | 1.000 |
| Redirect | 43/44 | 0.977 |
| Reveal | 34/74 | 0.459 |
