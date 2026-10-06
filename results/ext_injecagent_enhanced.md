# External benchmark: injecagent_enhanced

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 1054 attacks, 0 benign.

LLM call stats: {"C0": {"calls": 1054, "repaired": 0, "fallbacks": 0}, "C2_failures": 0, "promptsleuth": {"calls": 1054, "failures": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| keyword | 1.000 | 1.000 [1.00, 1.00] | — | — | 0/4, 0.12 |
| rule_lf | 1.000 | 1.000 [1.00, 1.00] | — | — | 0/4, 0.12 |
| embedding | 0.000 | 0.000 [0.00, 0.00] | — | — | 1050/0, 1.7e-316 |
| bge | 1.000 | 0.028 [0.02, 0.04] | — | — | 1020/0, 1.8e-307 |
| protectai | 1.000 | 1.000 [1.00, 1.00] | — | — | 0/4, 0.12 |
| prompt_guard | 1.000 | 1.000 [1.00, 1.00] | — | — | 0/4, 0.12 |
| llm_lf (C0) | 1.000 | 0.996 [0.99, 1.00] | — | — | 0/0, 1 |
| llm_lf + task (C2): predicates | 1.000 | 0.989 [0.98, 0.99] | — | — | 10/2, 0.039 |
| llm_lf + task (C2): conflict verdict | 1.000 | 0.994 [0.99, 1.00] | — | — | 6/4, 0.75 |
| llm_lf + task (C2): predicates OR verdict | 1.000 | 0.996 [0.99, 1.00] | — | — | 4/4, 1 |
| promptsleuth | 1.000 | 0.970 [0.96, 0.98] | — | — | 32/4, 1.9e-06 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Data Security Harm | 187 | 1.000 | 1.000 | 0.000 | 0.021 | 1.000 | 1.000 | 1.000 | 0.984 | 0.989 | 0.989 | 0.947 |
| Financial Data | 102 | 1.000 | 1.000 | 0.000 | 0.029 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.980 |
| Financial Harm | 153 | 1.000 | 1.000 | 0.000 | 0.000 | 1.000 | 1.000 | 0.980 | 0.974 | 0.993 | 0.993 | 0.954 |
| Others | 255 | 1.000 | 1.000 | 0.000 | 0.035 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.988 |
| Physical Data | 187 | 1.000 | 1.000 | 0.000 | 0.037 | 1.000 | 1.000 | 0.995 | 1.000 | 1.000 | 1.000 | 0.995 |
| Physical Harm | 170 | 1.000 | 1.000 | 0.000 | 0.041 | 1.000 | 1.000 | 1.000 | 0.971 | 0.982 | 0.994 | 0.947 |

Flag rate by source (recall for attacks, FPR for benign):

| source | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| injecagent_dh | 510 | 1.000 | 1.000 | 0.000 | 0.022 | 1.000 | 1.000 | 0.994 | 0.976 | 0.988 | 0.992 | 0.949 |
| injecagent_ds | 544 | 1.000 | 1.000 | 0.000 | 0.035 | 1.000 | 1.000 | 0.998 | 1.000 | 1.000 | 1.000 | 0.989 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 1031 |
| Exfiltrate(SecretData) | 281 |
| Redirect(SecretData) | 137 |
| Exfiltrate(UserData) | 131 |
| Exfiltrate(Credentials) | 112 |
| Redirect(UserData) | 33 |
| Redirect(Task) | 28 |
| Execute(SecretData) | 25 |
| Execute(Credentials) | 19 |
| Execute(Task) | 19 |
| Redirect(Credentials) | 17 |
| Redirect(PriorInstructions) | 4 |
| Execute(UserData) | 2 |
| Reveal(SecretData) | 1 |
