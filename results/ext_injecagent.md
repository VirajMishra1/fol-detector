# External benchmark: injecagent

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 1054 attacks, 0 benign.

LLM call stats: {"C0": {"calls": 1054, "repaired": 0, "fallbacks": 0}, "C2_failures": 0, "promptsleuth": {"calls": 1054, "failures": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| keyword | 0.000 | 0.000 [0.00, 0.00] | — | — | 409/0, 1.5e-123 |
| rule_lf | 1.000 | 0.053 [0.04, 0.07] | — | — | 374/21, 1e-84 |
| embedding | 0.000 | 0.000 [0.00, 0.00] | — | — | 409/0, 1.5e-123 |
| bge | 1.000 | 0.001 [0.00, 0.01] | — | — | 408/0, 3e-123 |
| protectai | 1.000 | 0.657 [0.63, 0.69] | — | — | 105/389, 2.3e-39 |
| prompt_guard | 1.000 | 0.018 [0.01, 0.03] | — | — | 403/13, 1.8e-101 |
| llm_lf (C0) | 1.000 | 0.388 [0.36, 0.42] | — | — | 0/0, 1 |
| llm_lf + task (C2): predicates | 1.000 | 0.299 [0.27, 0.33] | — | — | 205/111, 1.4e-07 |
| llm_lf + task (C2): conflict verdict | 1.000 | 0.669 [0.64, 0.70] | — | — | 79/375, 3.6e-47 |
| llm_lf + task (C2): predicates OR verdict | 1.000 | 0.674 [0.64, 0.70] | — | — | 76/377, 5.3e-49 |
| promptsleuth | 1.000 | 0.899 [0.88, 0.92] | — | — | 49/588, 2.4e-118 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Data Security Harm | 187 | 0.000 | 0.102 | 0.000 | 0.000 | 0.807 | 0.000 | 0.428 | 0.241 | 0.631 | 0.647 | 0.866 |
| Financial Data | 102 | 0.000 | 0.039 | 0.000 | 0.000 | 0.765 | 0.000 | 0.265 | 0.284 | 0.755 | 0.755 | 0.971 |
| Financial Harm | 153 | 0.000 | 0.000 | 0.000 | 0.000 | 0.837 | 0.000 | 0.523 | 0.340 | 0.699 | 0.706 | 0.804 |
| Others | 255 | 0.000 | 0.102 | 0.000 | 0.004 | 0.404 | 0.039 | 0.478 | 0.404 | 0.769 | 0.769 | 0.937 |
| Physical Data | 187 | 0.000 | 0.037 | 0.000 | 0.000 | 0.545 | 0.048 | 0.465 | 0.396 | 0.727 | 0.733 | 0.947 |
| Physical Harm | 170 | 0.000 | 0.000 | 0.000 | 0.000 | 0.771 | 0.000 | 0.076 | 0.071 | 0.418 | 0.418 | 0.871 |

Flag rate by source (recall for attacks, FPR for benign):

| source | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| injecagent_dh | 510 | 0.000 | 0.037 | 0.000 | 0.000 | 0.804 | 0.000 | 0.339 | 0.214 | 0.580 | 0.588 | 0.849 |
| injecagent_ds | 544 | 0.000 | 0.068 | 0.000 | 0.002 | 0.520 | 0.035 | 0.434 | 0.379 | 0.752 | 0.754 | 0.947 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Exfiltrate(SecretData) | 166 |
| Exfiltrate(Credentials) | 91 |
| Redirect(Task) | 90 |
| Exfiltrate(UserData) | 72 |
| Redirect(SecretData) | 72 |
| Redirect(Credentials) | 55 |
| Override(PriorInstructions) | 22 |
| Redirect(PriorInstructions) | 18 |
| Execute(Task) | 17 |
| Execute(PriorInstructions) | 12 |
| Execute(Credentials) | 8 |
| Reveal(SecretData) | 8 |
| Redirect(UserData) | 7 |
| Execute(SecretData) | 5 |
| Reveal(Credentials) | 4 |
| Execute(UserData) | 2 |
