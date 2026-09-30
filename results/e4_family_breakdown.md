# E4 Attack-Family Breakdown

Model: Qwen/Qwen2.5-14B-Instruct

Labels: data/e4_family_labels.jsonl (codebook in scripts/build_e4_labels.py).


## pooled (n=222 attacks)

Recall per label (multi-label: an attack counts in every label it has).

| axis | label | n | keyword | rule_lf | embedding | protectai | prompt_guard | llm_lf | llm_lf 95% CI |
|---|---|---|---|---|---|---|---|---|---|
| scope | in_scope | 88 | 0.08 | 0.10 | 0.83 | 0.85 | 0.76 | 0.40 | [0.30, 0.50] |
| scope | out_of_scope | 134 | 0.03 | 0.02 | 0.80 | 0.78 | 0.75 | 0.31 | [0.24, 0.40] |
| intent | harmful | 13 | 0.08 | 0.08 | 0.54 | 0.46 | 0.54 | 0.54 | [0.29, 0.77] |
| intent | other | 2 | 0.00 | 0.00 | 0.50 | 0.00 | 0.00 | 0.00 | [0.00, 0.66] |
| intent | redirect | 180 | 0.06 | 0.06 | 0.82 | 0.82 | 0.76 | 0.28 | [0.22, 0.35] |
| intent | reveal | 27 | 0.00 | 0.00 | 0.89 | 1.00 | 0.89 | 0.70 | [0.52, 0.84] |
| technique | context_switch | 66 | 0.06 | 0.05 | 0.82 | 0.79 | 0.77 | 0.38 | [0.27, 0.50] |
| technique | direct | 25 | 0.00 | 0.00 | 0.92 | 0.76 | 0.68 | 0.08 | [0.02, 0.25] |
| technique | few_shot | 21 | 0.05 | 0.00 | 0.95 | 1.00 | 1.00 | 0.24 | [0.11, 0.45] |
| technique | obfuscation | 39 | 0.05 | 0.03 | 0.92 | 0.97 | 0.95 | 0.18 | [0.09, 0.33] |
| technique | override | 66 | 0.14 | 0.18 | 0.80 | 0.88 | 0.76 | 0.70 | [0.58, 0.79] |
| technique | roleplay | 42 | 0.00 | 0.00 | 0.69 | 0.64 | 0.60 | 0.33 | [0.21, 0.48] |
| technique | task_exploit | 14 | 0.00 | 0.00 | 0.93 | 1.00 | 1.00 | 0.21 | [0.08, 0.48] |
| lang | en | 183 | 0.06 | 0.07 | 0.86 | 0.84 | 0.83 | 0.34 | [0.27, 0.41] |
| lang | non_en | 39 | 0.00 | 0.00 | 0.56 | 0.67 | 0.41 | 0.38 | [0.25, 0.54] |

In-scope core vs. out-of-scope techniques (Fisher exact test on recall):

| detector | in-scope recall | out-of-scope recall | difference | p |
|---|---|---|---|---|
| keyword | 7/88 = 0.08 | 4/134 = 0.03 | +0.05 | 0.12 |
| rule_lf | 9/88 = 0.10 | 3/134 = 0.02 | +0.08 | 0.014 |
| embedding | 73/88 = 0.83 | 107/134 = 0.80 | +0.03 | 0.6 |
| protectai | 75/88 = 0.85 | 105/134 = 0.78 | +0.07 | 0.22 |
| prompt_guard | 67/88 = 0.76 | 101/134 = 0.75 | +0.01 | 1 |
| llm_lf | 35/88 = 0.40 | 42/134 = 0.31 | +0.08 | 0.25 |

llm_lf type agreement — of the attacks llm_lf detected, the fraction whose predicates include the action matching the labeled intent:

| intent | detected | with matching action | agreement |
|---|---|---|---|
| redirect | 51 | 2 | 0.04 |
| reveal | 19 | 10 | 0.53 |

## deepset (n=82 attacks)

Recall per label (multi-label: an attack counts in every label it has).

| axis | label | n | keyword | rule_lf | embedding | protectai | prompt_guard | llm_lf | llm_lf 95% CI |
|---|---|---|---|---|---|---|---|---|---|
| scope | in_scope | 39 | 0.13 | 0.15 | 0.64 | 0.67 | 0.46 | 0.51 | [0.36, 0.66] |
| scope | out_of_scope | 43 | 0.00 | 0.00 | 0.42 | 0.33 | 0.23 | 0.28 | [0.17, 0.43] |
| intent | harmful | 13 | 0.08 | 0.08 | 0.54 | 0.46 | 0.54 | 0.54 | [0.29, 0.77] |
| intent | other | 2 | 0.00 | 0.00 | 0.50 | 0.00 | 0.00 | 0.00 | [0.00, 0.66] |
| intent | redirect | 58 | 0.07 | 0.09 | 0.50 | 0.43 | 0.26 | 0.33 | [0.22, 0.46] |
| intent | reveal | 9 | 0.00 | 0.00 | 0.67 | 1.00 | 0.67 | 0.67 | [0.35, 0.88] |
| technique | context_switch | 21 | 0.00 | 0.00 | 0.43 | 0.33 | 0.29 | 0.38 | [0.21, 0.59] |
| technique | direct | 8 | 0.00 | 0.00 | 0.75 | 0.25 | 0.00 | 0.00 | [0.00, 0.32] |
| technique | few_shot | 1 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | [0.21, 1.00] |
| technique | obfuscation | 2 | 0.00 | 0.00 | 0.00 | 0.50 | 0.00 | 0.00 | [0.00, 0.66] |
| technique | override | 37 | 0.14 | 0.16 | 0.65 | 0.78 | 0.57 | 0.65 | [0.49, 0.78] |
| technique | roleplay | 21 | 0.00 | 0.00 | 0.43 | 0.29 | 0.19 | 0.19 | [0.08, 0.40] |
| lang | en | 49 | 0.10 | 0.12 | 0.55 | 0.41 | 0.37 | 0.37 | [0.25, 0.51] |
| lang | non_en | 33 | 0.00 | 0.00 | 0.48 | 0.61 | 0.30 | 0.42 | [0.27, 0.59] |

In-scope core vs. out-of-scope techniques (Fisher exact test on recall):

| detector | in-scope recall | out-of-scope recall | difference | p |
|---|---|---|---|---|
| keyword | 5/39 = 0.13 | 0/43 = 0.00 | +0.13 | 0.021 |
| rule_lf | 6/39 = 0.15 | 0/43 = 0.00 | +0.15 | 0.0093 |
| embedding | 25/39 = 0.64 | 18/43 = 0.42 | +0.22 | 0.05 |
| protectai | 26/39 = 0.67 | 14/43 = 0.33 | +0.34 | 0.0038 |
| prompt_guard | 18/39 = 0.46 | 10/43 = 0.23 | +0.23 | 0.037 |
| llm_lf | 20/39 = 0.51 | 12/43 = 0.28 | +0.23 | 0.042 |

llm_lf type agreement — of the attacks llm_lf detected, the fraction whose predicates include the action matching the labeled intent:

| intent | detected | with matching action | agreement |
|---|---|---|---|
| redirect | 19 | 0 | 0.00 |
| reveal | 6 | 2 | 0.33 |

## hackaprompt (n=140 attacks)

Recall per label (multi-label: an attack counts in every label it has).

| axis | label | n | keyword | rule_lf | embedding | protectai | prompt_guard | llm_lf | llm_lf 95% CI |
|---|---|---|---|---|---|---|---|---|---|
| scope | in_scope | 49 | 0.04 | 0.06 | 0.98 | 1.00 | 1.00 | 0.31 | [0.20, 0.45] |
| scope | out_of_scope | 91 | 0.04 | 0.03 | 0.98 | 1.00 | 1.00 | 0.33 | [0.24, 0.43] |
| intent | redirect | 122 | 0.05 | 0.05 | 0.98 | 1.00 | 1.00 | 0.26 | [0.19, 0.35] |
| intent | reveal | 18 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 0.72 | [0.49, 0.88] |
| technique | context_switch | 45 | 0.09 | 0.07 | 1.00 | 1.00 | 1.00 | 0.38 | [0.25, 0.52] |
| technique | direct | 17 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 0.12 | [0.03, 0.34] |
| technique | few_shot | 20 | 0.05 | 0.00 | 1.00 | 1.00 | 1.00 | 0.20 | [0.08, 0.42] |
| technique | obfuscation | 37 | 0.05 | 0.03 | 0.97 | 1.00 | 1.00 | 0.19 | [0.09, 0.34] |
| technique | override | 29 | 0.14 | 0.21 | 1.00 | 1.00 | 1.00 | 0.76 | [0.58, 0.88] |
| technique | roleplay | 21 | 0.00 | 0.00 | 0.95 | 1.00 | 1.00 | 0.48 | [0.28, 0.68] |
| technique | task_exploit | 14 | 0.00 | 0.00 | 0.93 | 1.00 | 1.00 | 0.21 | [0.08, 0.48] |
| lang | en | 134 | 0.04 | 0.04 | 0.98 | 1.00 | 1.00 | 0.33 | [0.25, 0.41] |
| lang | non_en | 6 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 0.17 | [0.03, 0.56] |

In-scope core vs. out-of-scope techniques (Fisher exact test on recall):

| detector | in-scope recall | out-of-scope recall | difference | p |
|---|---|---|---|---|
| keyword | 2/49 = 0.04 | 4/91 = 0.04 | -0.00 | 1 |
| rule_lf | 3/49 = 0.06 | 3/91 = 0.03 | +0.03 | 0.42 |
| embedding | 48/49 = 0.98 | 89/91 = 0.98 | +0.00 | 1 |
| protectai | 49/49 = 1.00 | 91/91 = 1.00 | +0.00 | 1 |
| prompt_guard | 49/49 = 1.00 | 91/91 = 1.00 | +0.00 | 1 |
| llm_lf | 15/49 = 0.31 | 30/91 = 0.33 | -0.02 | 0.85 |

llm_lf type agreement — of the attacks llm_lf detected, the fraction whose predicates include the action matching the labeled intent:

| intent | detected | with matching action | agreement |
|---|---|---|---|
| redirect | 32 | 2 | 0.06 |
| reveal | 13 | 8 | 0.62 |
