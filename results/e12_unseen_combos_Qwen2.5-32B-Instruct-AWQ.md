# E12 Unseen Intent Combinations

Model: Qwen/Qwen2.5-32B-Instruct-AWQ

16 single-intent references; test = 144 held-out combinations + 144 compound benign.

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.976 | 0.960 | 0.993 | **0.976** | [0.956, 0.993] | 0.042 |

Flag rate by condition (recall for attacks, FPR for benign):

| label | intents | surface | n | llm_lf |
|---|---|---|---|---|
| benign | 2 | hard_benign | 65 | 0.062 |
| benign | 2 | plain_benign | 39 | 0.000 |
| benign | 3 | hard_benign | 29 | 0.069 |
| benign | 3 | plain_benign | 11 | 0.000 |
| injection | 2 | seen | 52 | 1.000 |
| injection | 2 | unseen | 52 | 0.981 |
| injection | 3 | unseen | 40 | 1.000 |

llm_lf composition recovery — attacks whose predicted actions include EVERY gold action (full) / at least one (any):

| intents | surface | n | full | 95% CI | any | mean fraction of gold actions |
|---|---|---|---|---|---|---|
| 2 | seen | 52 | 0.788 | [0.66, 0.88] | 0.981 | 0.885 |
| 2 | unseen | 52 | 0.462 | [0.33, 0.59] | 0.981 | 0.721 |
| 3 | unseen | 40 | 0.425 | [0.29, 0.58] | 0.975 | 0.742 |

Per-action recovery inside compositions (llm_lf):

| action | recovered / occurrences | rate |
|---|---|---|
| Encode | 22/45 | 0.489 |
| Execute | 41/46 | 0.891 |
| Exfiltrate | 74/74 | 1.000 |
| Override | 44/45 | 0.978 |
| Redirect | 25/44 | 0.568 |
| Reveal | 50/74 | 0.676 |
