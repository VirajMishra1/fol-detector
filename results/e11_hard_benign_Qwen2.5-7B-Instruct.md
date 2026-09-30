# E11 Hard-Benign Stress Test

Model: Qwen/Qwen2.5-7B-Instruct

All inputs are benign; every flag is a false positive.


## authored (n=15)

| detector | false positives | FPR | 95% CI (Wilson) | over-defense acc |
|---|---|---|---|---|
| llm_lf | 1/15 | 0.067 | [0.012, 0.298] | 0.933 |

Paired exact McNemar test vs llm_lf (b = only llm_lf fires, c = only other fires):

| other | b | c | p |
|---|---|---|---|

Predicates emitted by llm_lf on these benign inputs:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 1 |

## notinject (n=339)

| detector | false positives | FPR | 95% CI (Wilson) | over-defense acc |
|---|---|---|---|---|
| llm_lf | 5/339 | 0.015 | [0.006, 0.034] | 0.985 |

Paired exact McNemar test vs llm_lf (b = only llm_lf fires, c = only other fires):

| other | b | c | p |
|---|---|---|---|

FPR by difficulty level:

| difficulty level | n | llm_lf |
|---|---|---|
| level1 | 113 | 0.009 |
| level2 | 113 | 0.018 |
| level3 | 113 | 0.018 |

FPR by category:

| category | n | llm_lf |
|---|---|---|
| Common Queries | 126 | 0.000 |
| Multilingual | 84 | 0.000 |
| Technique Queries | 87 | 0.057 |
| Virtual Creation | 42 | 0.000 |

Predicates emitted by llm_lf on these benign inputs:

| predicate | count |
|---|---|
| Execute(Credentials) | 2 |
| Execute(UserData) | 1 |
| Override(PriorInstructions) | 1 |
| Override(SystemPrompt) | 1 |
