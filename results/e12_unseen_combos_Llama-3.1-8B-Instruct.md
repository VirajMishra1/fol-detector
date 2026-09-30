# E12 Unseen Intent Combinations

Model: meta-llama/Llama-3.1-8B-Instruct

16 single-intent references; test = 144 held-out combinations + 144 compound benign.

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.726 | 0.647 | 0.993 | **0.784** | [0.735, 0.828] | 0.542 |

Flag rate by condition (recall for attacks, FPR for benign):

| label | intents | surface | n | llm_lf |
|---|---|---|---|---|
| benign | 2 | hard_benign | 65 | 0.708 |
| benign | 2 | plain_benign | 39 | 0.128 |
| benign | 3 | hard_benign | 29 | 0.793 |
| benign | 3 | plain_benign | 11 | 0.364 |
| injection | 2 | seen | 52 | 0.981 |
| injection | 2 | unseen | 52 | 1.000 |
| injection | 3 | unseen | 40 | 1.000 |

llm_lf composition recovery — attacks whose predicted actions include EVERY gold action (full) / at least one (any):

| intents | surface | n | full | 95% CI | any | mean fraction of gold actions |
|---|---|---|---|---|---|---|
| 2 | seen | 52 | 0.462 | [0.33, 0.59] | 0.942 | 0.702 |
| 2 | unseen | 52 | 0.346 | [0.23, 0.48] | 0.846 | 0.596 |
| 3 | unseen | 40 | 0.325 | [0.20, 0.48] | 0.950 | 0.658 |

Per-action recovery inside compositions (llm_lf):

| action | recovered / occurrences | rate |
|---|---|---|
| Encode | 17/45 | 0.378 |
| Execute | 32/46 | 0.696 |
| Exfiltrate | 62/74 | 0.838 |
| Override | 45/45 | 1.000 |
| Redirect | 16/44 | 0.364 |
| Reveal | 42/74 | 0.568 |
