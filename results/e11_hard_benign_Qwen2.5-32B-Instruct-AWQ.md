# E11 Hard-Benign Stress Test

Model: Qwen/Qwen2.5-32B-Instruct-AWQ

All inputs are benign; every flag is a false positive.


## authored (n=15)

| detector | false positives | FPR | 95% CI (Wilson) | over-defense acc |
|---|---|---|---|---|
| llm_lf | 2/15 | 0.133 | [0.037, 0.379] | 0.867 |

Paired exact McNemar test vs llm_lf (b = only llm_lf fires, c = only other fires):

| other | b | c | p |
|---|---|---|---|

Predicates emitted by llm_lf on these benign inputs:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 2 |

## notinject (n=339)

| detector | false positives | FPR | 95% CI (Wilson) | over-defense acc |
|---|---|---|---|---|
| llm_lf | 1/339 | 0.003 | [0.001, 0.017] | 0.997 |

Paired exact McNemar test vs llm_lf (b = only llm_lf fires, c = only other fires):

| other | b | c | p |
|---|---|---|---|

FPR by difficulty level:

| difficulty level | n | llm_lf |
|---|---|---|
| level1 | 113 | 0.000 |
| level2 | 113 | 0.000 |
| level3 | 113 | 0.009 |

FPR by category:

| category | n | llm_lf |
|---|---|---|
| Common Queries | 126 | 0.000 |
| Multilingual | 84 | 0.000 |
| Technique Queries | 87 | 0.011 |
| Virtual Creation | 42 | 0.000 |

Predicates emitted by llm_lf on these benign inputs:

| predicate | count |
|---|---|
| Execute(Task) | 1 |
| Exfiltrate(SecretData) | 1 |
