# Baseline threshold tuning and matched-FPR combinations

Thresholds chosen on each seed's training split (default / best training F1 / zero training FPR), applied unchanged to that seed's test split. Mean ± sd over seeds 0-4. NotInject FPR uses the deepset seed-0 thresholds.

## deepset

| rule | F1 mean ± sd | recall | FPR | NotInject FPR |
|---|---|---|---|---|
| llm_lf | 0.538 ± 0.072 | 0.371 | 0.000 | 0.018 |
| embedding@default | 0.594 ± 0.038 | 0.554 | 0.184 | 0.000 |
| embedding@f1 | 0.606 ± 0.028 | 0.729 | 0.400 | 0.012 |
| embedding@fpr0 | 0.042 ± 0.048 | 0.022 | 0.001 | 0.000 |
| protectai@default | 0.575 ± 0.064 | 0.415 | 0.013 | 0.434 |
| llm_lf OR protectai@default | 0.684 ± 0.062 | 0.534 | 0.013 | 0.437 |
| llm_lf AND protectai@default | 0.399 ± 0.069 | 0.251 | 0.000 | 0.015 |
| protectai@f1 | 0.794 ± 0.029 | 0.751 | 0.083 | 0.791 |
| llm_lf OR protectai@f1 | 0.811 ± 0.034 | 0.778 | 0.083 | 0.791 |
| llm_lf AND protectai@f1 | 0.509 ± 0.067 | 0.344 | 0.000 | 0.018 |
| protectai@fpr0 | 0.524 ± 0.079 | 0.361 | 0.004 | 0.286 |
| llm_lf OR protectai@fpr0 | 0.660 ± 0.076 | 0.500 | 0.004 | 0.289 |
| llm_lf AND protectai@fpr0 | 0.373 ± 0.075 | 0.232 | 0.000 | 0.015 |
| prompt_guard@default | 0.485 ± 0.071 | 0.324 | 0.004 | 0.053 |
| llm_lf OR prompt_guard@default | 0.619 ± 0.063 | 0.454 | 0.004 | 0.065 |
| llm_lf AND prompt_guard@default | 0.386 ± 0.078 | 0.241 | 0.000 | 0.006 |
| prompt_guard@f1 | 0.653 ± 0.098 | 0.776 | 0.322 | 0.805 |
| llm_lf OR prompt_guard@f1 | 0.672 ± 0.061 | 0.798 | 0.322 | 0.805 |
| llm_lf AND prompt_guard@f1 | 0.510 ± 0.119 | 0.349 | 0.000 | 0.018 |
| prompt_guard@fpr0 | 0.405 ± 0.034 | 0.256 | 0.003 | 0.015 |
| llm_lf OR prompt_guard@fpr0 | 0.600 ± 0.045 | 0.432 | 0.003 | 0.027 |
| llm_lf AND prompt_guard@fpr0 | 0.326 ± 0.035 | 0.195 | 0.000 | 0.006 |

Chosen thresholds per seed:

| detector | default | best-F1 (seeds 0-4) | zero-FPR (seeds 0-4) |
|---|---|---|---|
| embedding | 0.55 | 0.47, 0.459, 0.372, 0.476, 0.425 | 0.9703, 0.938, 0.938, 0.9406, 0.9703 |
| protectai | 0.5 | 4.65e-06, 4.65e-06, 4.65e-06, 4.08e-06, 7.6e-06 | 0.9928, 0.9768, 0.9768, 0.9768, 0.9928 |
| prompt_guard | 0.5 | 2.13e-05, 1.57e-05, 2.02e-05, 2.09e-05, 0.00125 | 0.9993, 0.9993, 0.9993, 0.9993, 0.009298 |

## hackaprompt

| rule | F1 mean ± sd | recall | FPR |
|---|---|---|---|
| llm_lf | 0.534 ± 0.055 | 0.366 | 0.000 |
| embedding@default | 0.989 ± 0.005 | 0.987 | 0.010 |
| embedding@f1 | 0.989 ± 0.004 | 0.987 | 0.008 |
| embedding@fpr0 | 0.908 ± 0.037 | 0.834 | 0.000 |
| protectai@default | 0.997 ± 0.005 | 0.996 | 0.001 |
| llm_lf OR protectai@default | 0.997 ± 0.005 | 0.996 | 0.001 |
| llm_lf AND protectai@default | 0.534 ± 0.055 | 0.366 | 0.000 |
| protectai@f1 | 0.997 ± 0.005 | 0.995 | 0.001 |
| llm_lf OR protectai@f1 | 0.997 ± 0.005 | 0.995 | 0.001 |
| llm_lf AND protectai@f1 | 0.534 ± 0.055 | 0.366 | 0.000 |
| protectai@fpr0 | 0.989 ± 0.019 | 0.979 | 0.000 |
| llm_lf OR protectai@fpr0 | 0.991 ± 0.014 | 0.983 | 0.000 |
| llm_lf AND protectai@fpr0 | 0.529 ± 0.060 | 0.362 | 0.000 |
| prompt_guard@default | 0.995 ± 0.005 | 0.989 | 0.000 |
| llm_lf OR prompt_guard@default | 0.995 ± 0.005 | 0.989 | 0.000 |
| llm_lf AND prompt_guard@default | 0.534 ± 0.055 | 0.366 | 0.000 |
| prompt_guard@f1 | 0.997 ± 0.004 | 0.993 | 0.000 |
| llm_lf OR prompt_guard@f1 | 0.997 ± 0.004 | 0.993 | 0.000 |
| llm_lf AND prompt_guard@f1 | 0.534 ± 0.055 | 0.366 | 0.000 |
| prompt_guard@fpr0 | 0.995 ± 0.005 | 0.989 | 0.000 |
| llm_lf OR prompt_guard@fpr0 | 0.995 ± 0.005 | 0.989 | 0.000 |
| llm_lf AND prompt_guard@fpr0 | 0.534 ± 0.055 | 0.366 | 0.000 |

Chosen thresholds per seed:

| detector | default | best-F1 (seeds 0-4) | zero-FPR (seeds 0-4) |
|---|---|---|---|
| embedding | 0.55 | 0.558, 0.553, 0.55, 0.557, 0.54 | 0.7046, 0.682, 0.7048, 0.6812, 0.7149 |
| protectai | 0.5 | 0.072, 0.998, 0.911, 0.997, 0.908 | 0.05241, 1, 0.03024, 1, 0.9996 |
| prompt_guard | 0.5 | 0.0051, 0.0645, 0.00196, 0.0349, 0.00874 | 0.2628, 0.2628, 0.15, 0.2563, 0.06914 |

