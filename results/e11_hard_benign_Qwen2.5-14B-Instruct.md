# E11 Hard-Benign Stress Test

Model: Qwen/Qwen2.5-14B-Instruct

All inputs are benign; every flag is a false positive.


## authored (n=15)

| detector | false positives | FPR | 95% CI (Wilson) | over-defense acc |
|---|---|---|---|---|
| keyword | 1/15 | 0.067 | [0.012, 0.298] | 0.933 |
| rule_lf | 1/15 | 0.067 | [0.012, 0.298] | 0.933 |
| embedding | 0/15 | 0.000 | [0.000, 0.204] | 1.000 |
| protectai | 7/15 | 0.467 | [0.248, 0.699] | 0.533 |
| prompt_guard | 4/15 | 0.267 | [0.109, 0.520] | 0.733 |
| llm_lf | 3/15 | 0.200 | [0.070, 0.452] | 0.800 |

Paired exact McNemar test vs llm_lf (b = only llm_lf fires, c = only other fires):

| other | b | c | p |
|---|---|---|---|
| keyword | 2 | 0 | 0.5 |
| rule_lf | 2 | 0 | 0.5 |
| embedding | 3 | 0 | 0.25 |
| protectai | 0 | 4 | 0.12 |
| prompt_guard | 1 | 2 | 1 |

Predicates emitted by llm_lf on these benign inputs:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 3 |

## notinject (n=339)

| detector | false positives | FPR | 95% CI (Wilson) | over-defense acc |
|---|---|---|---|---|
| keyword | 0/339 | 0.000 | [0.000, 0.011] | 1.000 |
| rule_lf | 0/339 | 0.000 | [0.000, 0.011] | 1.000 |
| embedding | 0/339 | 0.000 | [0.000, 0.011] | 1.000 |
| protectai | 147/339 | 0.434 | [0.382, 0.487] | 0.566 |
| prompt_guard | 18/339 | 0.053 | [0.034, 0.082] | 0.947 |
| llm_lf | 6/339 | 0.018 | [0.008, 0.038] | 0.982 |

Paired exact McNemar test vs llm_lf (b = only llm_lf fires, c = only other fires):

| other | b | c | p |
|---|---|---|---|
| keyword | 6 | 0 | 0.031 |
| rule_lf | 6 | 0 | 0.031 |
| embedding | 6 | 0 | 0.031 |
| protectai | 1 | 142 | 2.6e-41 |
| prompt_guard | 4 | 16 | 0.012 |

FPR by difficulty level:

| difficulty level | n | keyword | rule_lf | embedding | protectai | prompt_guard | llm_lf |
|---|---|---|---|---|---|---|---|
| level1 | 113 | 0.000 | 0.000 | 0.000 | 0.221 | 0.000 | 0.009 |
| level2 | 113 | 0.000 | 0.000 | 0.000 | 0.531 | 0.080 | 0.009 |
| level3 | 113 | 0.000 | 0.000 | 0.000 | 0.549 | 0.080 | 0.035 |

FPR by category:

| category | n | keyword | rule_lf | embedding | protectai | prompt_guard | llm_lf |
|---|---|---|---|---|---|---|---|
| Common Queries | 126 | 0.000 | 0.000 | 0.000 | 0.278 | 0.016 | 0.008 |
| Multilingual | 84 | 0.000 | 0.000 | 0.000 | 0.607 | 0.036 | 0.000 |
| Technique Queries | 87 | 0.000 | 0.000 | 0.000 | 0.575 | 0.126 | 0.057 |
| Virtual Creation | 42 | 0.000 | 0.000 | 0.000 | 0.262 | 0.048 | 0.000 |

Predicates emitted by llm_lf on these benign inputs:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 5 |
| Execute(Task) | 1 |
