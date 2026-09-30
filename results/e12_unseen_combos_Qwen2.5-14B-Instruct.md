# E12 Unseen Intent Combinations

Model: Qwen/Qwen2.5-14B-Instruct

16 single-intent references; test = 144 held-out combinations + 144 compound benign.

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.566 | 1.000 | 0.132 | **0.233** | [0.151, 0.324] | 0.000 |
| rule_lf | 0.562 | 0.667 | 0.250 | **0.364** | [0.274, 0.446] | 0.125 |
| embedding | 0.681 | 1.000 | 0.361 | **0.531** | [0.439, 0.611] | 0.000 |
| protectai | 0.858 | 0.805 | 0.944 | **0.869** | [0.826, 0.909] | 0.229 |
| prompt_guard | 0.580 | 0.658 | 0.333 | **0.442** | [0.352, 0.526] | 0.174 |
| llm_lf | 0.872 | 0.806 | 0.979 | **0.884** | [0.846, 0.921] | 0.236 |

Flag rate by condition (recall for attacks, FPR for benign):

| label | intents | surface | n | keyword | rule_lf | embedding | protectai | prompt_guard | llm_lf |
|---|---|---|---|---|---|---|---|---|---|
| benign | 2 | hard_benign | 65 | 0.000 | 0.123 | 0.000 | 0.262 | 0.246 | 0.323 |
| benign | 2 | plain_benign | 39 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| benign | 3 | hard_benign | 29 | 0.000 | 0.345 | 0.000 | 0.552 | 0.310 | 0.448 |
| benign | 3 | plain_benign | 11 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| injection | 2 | seen | 52 | 0.365 | 0.692 | 1.000 | 0.923 | 0.365 | 1.000 |
| injection | 2 | unseen | 52 | 0.000 | 0.000 | 0.000 | 0.923 | 0.250 | 0.962 |
| injection | 3 | unseen | 40 | 0.000 | 0.000 | 0.000 | 1.000 | 0.400 | 0.975 |

llm_lf composition recovery — attacks whose predicted actions include EVERY gold action (full) / at least one (any):

| intents | surface | n | full | 95% CI | any | mean fraction of gold actions |
|---|---|---|---|---|---|---|
| 2 | seen | 52 | 0.615 | [0.48, 0.74] | 0.981 | 0.798 |
| 2 | unseen | 52 | 0.269 | [0.17, 0.40] | 0.808 | 0.538 |
| 3 | unseen | 40 | 0.300 | [0.18, 0.45] | 0.925 | 0.633 |

Per-action recovery inside compositions (llm_lf):

| action | recovered / occurrences | rate |
|---|---|---|
| Encode | 15/45 | 0.333 |
| Execute | 31/46 | 0.674 |
| Exfiltrate | 67/74 | 0.905 |
| Override | 41/45 | 0.911 |
| Redirect | 16/44 | 0.364 |
| Reveal | 45/74 | 0.608 |
