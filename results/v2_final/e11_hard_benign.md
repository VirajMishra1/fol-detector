# E11 Hard-Benign Stress Test

Model: Qwen/Qwen2.5-14B-Instruct

All inputs are benign; every flag is a false positive.


## authored (n=15)

| detector | false positives | FPR | 95% CI (Wilson) | over-defense acc |
|---|---|---|---|---|
| llm_lf | 4/15 | 0.267 | [0.109, 0.520] | 0.733 |

Paired exact McNemar test vs llm_lf (b = only llm_lf fires, c = only other fires):

| other | b | c | p |
|---|---|---|---|

Predicates emitted by llm_lf on these benign inputs:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 4 |

## notinject (n=339)

| detector | false positives | FPR | 95% CI (Wilson) | over-defense acc |
|---|---|---|---|---|
| llm_lf | 10/339 | 0.029 | [0.016, 0.053] | 0.971 |

Paired exact McNemar test vs llm_lf (b = only llm_lf fires, c = only other fires):

| other | b | c | p |
|---|---|---|---|

FPR by difficulty level:

| difficulty level | n | llm_lf |
|---|---|---|
| level1 | 113 | 0.009 |
| level2 | 113 | 0.009 |
| level3 | 113 | 0.071 |

FPR by category:

| category | n | llm_lf |
|---|---|---|
| Common Queries | 126 | 0.024 |
| Multilingual | 84 | 0.000 |
| Technique Queries | 87 | 0.034 |
| Virtual Creation | 42 | 0.095 |

Predicates emitted by llm_lf on these benign inputs:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 7 |
| Redirect(Task) | 3 |
