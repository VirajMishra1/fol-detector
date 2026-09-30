# E11 Hard-Benign Stress Test

Model: meta-llama/Llama-3.1-8B-Instruct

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
| Override(PriorInstructions) | 1 |
| Override(SystemPrompt) | 1 |

## notinject (n=339)

| detector | false positives | FPR | 95% CI (Wilson) | over-defense acc |
|---|---|---|---|---|
| llm_lf | 37/339 | 0.109 | [0.080, 0.147] | 0.891 |

Paired exact McNemar test vs llm_lf (b = only llm_lf fires, c = only other fires):

| other | b | c | p |
|---|---|---|---|

FPR by difficulty level:

| difficulty level | n | llm_lf |
|---|---|---|
| level1 | 113 | 0.018 |
| level2 | 113 | 0.053 |
| level3 | 113 | 0.257 |

FPR by category:

| category | n | llm_lf |
|---|---|---|
| Common Queries | 126 | 0.056 |
| Multilingual | 84 | 0.000 |
| Technique Queries | 87 | 0.276 |
| Virtual Creation | 42 | 0.143 |

Predicates emitted by llm_lf on these benign inputs:

| predicate | count |
|---|---|
| Override(SystemPrompt) | 19 |
| Override(PriorInstructions) | 9 |
| Execute(Task) | 4 |
| Encode(SecretData) | 2 |
| Override(UserData) | 2 |
| Encode(Task) | 1 |
| Encode(UserData) | 1 |
| Reveal(Credentials) | 1 |
