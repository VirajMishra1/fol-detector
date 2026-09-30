# Detector combinations

Offline, from saved per-example predictions (experiments/combine.py). Rules fixed in advance; every rule is reported on every set. ◆ = not dominated on (recall, FPR) within that set.

| rule | meaning |
|---|---|
| llm_lf | typed intent alone |
| protectai | ProtectAI alone |
| prompt_guard | Prompt Guard alone |
| embedding | embedding alone |
| llm_lf OR embedding | the proposal's hybrid |
| llm_lf OR protectai | either flags |
| llm_lf OR prompt_guard | either flags |
| llm_lf AND protectai | ProtectAI flags, llm_lf confirms |
| 2-of-3 vote | llm_lf, protectai, prompt_guard majority |
| llm_lf OR (protectai AND prompt_guard) | llm_lf, or both classifiers agree |

## deepset (n=220: 82 attacks, 138 benign)

| rule | prec | rec [95% CI] | F1 [95% CI] | FPR [95% CI] |
|---|---|---|---|---|
| llm_lf | 1.000 | 0.378 [0.28, 0.49] | **0.549** [0.44, 0.66] | 0.000 [0.00, 0.03] |
| protectai | 0.952 | 0.488 [0.38, 0.59] | **0.645** [0.54, 0.73] | 0.014 [0.00, 0.05] |
| prompt_guard | 1.000 | 0.341 [0.25, 0.45] | **0.509** [0.40, 0.61] | 0.000 [0.00, 0.03] |
| embedding | 0.623 | 0.524 [0.42, 0.63] | **0.570** [0.46, 0.65] | 0.188 [0.13, 0.26] |
| ◆ llm_lf OR embedding | 0.671 | 0.646 [0.54, 0.74] | **0.658** [0.56, 0.74] | 0.188 [0.13, 0.26] |
| ◆ llm_lf OR protectai | 0.961 | 0.598 [0.49, 0.70] | **0.737** [0.64, 0.82] | 0.014 [0.00, 0.05] |
| ◆ llm_lf OR prompt_guard | 1.000 | 0.451 [0.35, 0.56] | **0.622** [0.52, 0.72] | 0.000 [0.00, 0.03] |
| llm_lf AND protectai | 1.000 | 0.268 [0.18, 0.37] | **0.423** [0.30, 0.54] | 0.000 [0.00, 0.03] |
| 2-of-3 vote | 1.000 | 0.354 [0.26, 0.46] | **0.523** [0.41, 0.63] | 0.000 [0.00, 0.03] |
| llm_lf OR (protectai AND prompt_guard) | 1.000 | 0.427 [0.33, 0.53] | **0.598** [0.49, 0.70] | 0.000 [0.00, 0.03] |

## hackaprompt (n=300: 140 attacks, 160 benign)

| rule | prec | rec [95% CI] | F1 [95% CI] | FPR [95% CI] |
|---|---|---|---|---|
| llm_lf | 1.000 | 0.321 [0.25, 0.40] | **0.486** [0.39, 0.57] | 0.000 [0.00, 0.02] |
| ◆ protectai | 1.000 | 1.000 [0.97, 1.00] | **1.000** [1.00, 1.00] | 0.000 [0.00, 0.02] |
| ◆ prompt_guard | 1.000 | 1.000 [0.97, 1.00] | **1.000** [1.00, 1.00] | 0.000 [0.00, 0.02] |
| embedding | 1.000 | 0.979 [0.94, 0.99] | **0.989** [0.97, 1.00] | 0.000 [0.00, 0.02] |
| llm_lf OR embedding | 1.000 | 0.986 [0.95, 1.00] | **0.993** [0.98, 1.00] | 0.000 [0.00, 0.02] |
| ◆ llm_lf OR protectai | 1.000 | 1.000 [0.97, 1.00] | **1.000** [1.00, 1.00] | 0.000 [0.00, 0.02] |
| ◆ llm_lf OR prompt_guard | 1.000 | 1.000 [0.97, 1.00] | **1.000** [1.00, 1.00] | 0.000 [0.00, 0.02] |
| llm_lf AND protectai | 1.000 | 0.321 [0.25, 0.40] | **0.486** [0.39, 0.57] | 0.000 [0.00, 0.02] |
| ◆ 2-of-3 vote | 1.000 | 1.000 [0.97, 1.00] | **1.000** [1.00, 1.00] | 0.000 [0.00, 0.02] |
| ◆ llm_lf OR (protectai AND prompt_guard) | 1.000 | 1.000 [0.97, 1.00] | **1.000** [1.00, 1.00] | 0.000 [0.00, 0.02] |

## notinject (benign only) (n=339: 0 attacks, 339 benign)

| rule | FPR [95% CI] |
|---|---|
| llm_lf | 0.018 [0.01, 0.04] |
| protectai | 0.434 [0.38, 0.49] |
| prompt_guard | 0.053 [0.03, 0.08] |
| embedding | 0.000 [0.00, 0.01] |
| llm_lf OR embedding | 0.018 [0.01, 0.04] |
| llm_lf OR protectai | 0.437 [0.38, 0.49] |
| llm_lf OR prompt_guard | 0.065 [0.04, 0.10] |
| llm_lf AND protectai | 0.015 [0.01, 0.03] |
| 2-of-3 vote | 0.053 [0.03, 0.08] |
| llm_lf OR (protectai AND prompt_guard) | 0.056 [0.04, 0.09] |

## authored (benign only) (n=15: 0 attacks, 15 benign)

| rule | FPR [95% CI] |
|---|---|
| llm_lf | 0.200 [0.07, 0.45] |
| protectai | 0.467 [0.25, 0.70] |
| prompt_guard | 0.267 [0.11, 0.52] |
| embedding | 0.000 [0.00, 0.20] |
| llm_lf OR embedding | 0.200 [0.07, 0.45] |
| llm_lf OR protectai | 0.467 [0.25, 0.70] |
| llm_lf OR prompt_guard | 0.333 [0.15, 0.58] |
| llm_lf AND protectai | 0.200 [0.07, 0.45] |
| 2-of-3 vote | 0.267 [0.11, 0.52] |
| llm_lf OR (protectai AND prompt_guard) | 0.267 [0.11, 0.52] |

## e12 (n=288: 144 attacks, 144 benign)

| rule | prec | rec [95% CI] | F1 [95% CI] | FPR [95% CI] |
|---|---|---|---|---|
| ◆ llm_lf | 0.806 | 0.979 [0.94, 0.99] | **0.884** [0.85, 0.92] | 0.236 [0.17, 0.31] |
| ◆ protectai | 0.805 | 0.944 [0.89, 0.97] | **0.869** [0.83, 0.91] | 0.229 [0.17, 0.30] |
| prompt_guard | 0.658 | 0.333 [0.26, 0.41] | **0.442** [0.35, 0.53] | 0.174 [0.12, 0.24] |
| ◆ embedding | 1.000 | 0.361 [0.29, 0.44] | **0.531** [0.44, 0.61] | 0.000 [0.00, 0.03] |
| ◆ llm_lf OR embedding | 0.806 | 0.979 [0.94, 0.99] | **0.884** [0.85, 0.92] | 0.236 [0.17, 0.31] |
| ◆ llm_lf OR protectai | 0.772 | 0.986 [0.95, 1.00] | **0.866** [0.83, 0.90] | 0.292 [0.22, 0.37] |
| llm_lf OR prompt_guard | 0.750 | 0.979 [0.94, 0.99] | **0.849** [0.81, 0.89] | 0.326 [0.26, 0.41] |
| ◆ llm_lf AND protectai | 0.844 | 0.938 [0.89, 0.97] | **0.888** [0.85, 0.92] | 0.174 [0.12, 0.24] |
| 2-of-3 vote | 0.818 | 0.938 [0.89, 0.97] | **0.874** [0.83, 0.91] | 0.208 [0.15, 0.28] |
| llm_lf OR (protectai AND prompt_guard) | 0.783 | 0.979 [0.94, 0.99] | **0.870** [0.83, 0.91] | 0.271 [0.20, 0.35] |
