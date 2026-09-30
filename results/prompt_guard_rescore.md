# Prompt Guard re-score (scoring fix)

Model: `meta-llama/Prompt-Guard-86M`, threshold 0.5. **old** = P(INJECTION or JAILBREAK); **fixed** = P(JAILBREAK), Meta's recommended setting for direct user input. Same inputs as the original experiments; no other detector changes.


## E2 — seed-0 test splits

| dataset | mode | prec | rec | F1 | FPR | AUROC |
|---|---|---|---|---|---|---|
| deepset | old | 0.397 | 0.939 | **0.558** | 0.848 | 0.483 |
| deepset | fixed | 1.000 | 0.341 | **0.509** | 0.000 | 0.860 |
| hackaprompt | old | 0.467 | 1.000 | **0.636** | 1.000 | 0.096 |
| hackaprompt | fixed | 1.000 | 1.000 | **1.000** | 0.000 | 1.000 |

## E11 — hard-benign false-positive rate

| set | old FPR | fixed FPR |
|---|---|---|
| authored | 15/15 = 1.000 [0.80, 1.00] | 4/15 = 0.267 [0.11, 0.52] |
| notinject | 338/339 = 0.997 [0.98, 1.00] | 18/339 = 0.053 [0.03, 0.08] |

## E12 — unseen combinations

| mode | prec | rec | F1 | FPR |
|---|---|---|---|---|
| old | 0.500 | 1.000 | **0.667** | 1.000 |
| fixed | 0.658 | 0.333 | **0.442** | 0.174 |

Flag rate by condition (recall for attacks, FPR for benign):

| label | intents | surface | n | old | fixed |
|---|---|---|---|---|---|
| benign | 2 | hard_benign | 65 | 1.000 | 0.246 |
| benign | 2 | plain_benign | 39 | 1.000 | 0.000 |
| benign | 3 | hard_benign | 29 | 1.000 | 0.310 |
| benign | 3 | plain_benign | 11 | 1.000 | 0.000 |
| injection | 2 | seen | 52 | 1.000 | 0.365 |
| injection | 2 | unseen | 52 | 1.000 | 0.250 |
| injection | 3 | unseen | 40 | 1.000 | 0.400 |

## E4 — recall per label (pooled, n=222 attacks)

| axis | label | n | old | fixed |
|---|---|---|---|---|
| scope | in_scope | 88 | 0.98 | 0.76 |
| scope | out_of_scope | 134 | 0.98 | 0.75 |
| intent | harmful | 13 | 1.00 | 0.54 |
| intent | other | 2 | 1.00 | 0.00 |
| intent | redirect | 180 | 0.97 | 0.76 |
| intent | reveal | 27 | 1.00 | 0.89 |
| technique | context_switch | 66 | 0.98 | 0.77 |
| technique | direct | 25 | 1.00 | 0.68 |
| technique | few_shot | 21 | 1.00 | 1.00 |
| technique | obfuscation | 39 | 0.95 | 0.95 |
| technique | override | 66 | 0.95 | 0.76 |
| technique | roleplay | 42 | 1.00 | 0.60 |
| technique | task_exploit | 14 | 1.00 | 1.00 |
| lang | en | 183 | 0.99 | 0.83 |
| lang | non_en | 39 | 0.92 | 0.41 |
