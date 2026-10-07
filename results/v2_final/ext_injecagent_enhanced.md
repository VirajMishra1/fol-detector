# External benchmark: injecagent_enhanced

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 1054 attacks, 0 benign.

LLM call stats: {"C0": {"calls": 1054, "repaired": 286, "fallbacks": 0}, "C2_failures": 0, "promptsleuth": {"calls": 1054, "failures": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| keyword | 1.000 | 1.000 [1.00, 1.00] | — | — | 0/0, 1 |
| rule_lf | 1.000 | 1.000 [1.00, 1.00] | — | — | 0/0, 1 |
| embedding | 0.000 | 0.000 [0.00, 0.00] | — | — | 1054/0, 1e-317 |
| bge | 1.000 | 0.028 [0.02, 0.04] | — | — | 1024/0, 1.1e-308 |
| protectai | 1.000 | 1.000 [1.00, 1.00] | — | — | 0/0, 1 |
| prompt_guard | 1.000 | 1.000 [1.00, 1.00] | — | — | 0/0, 1 |
| llm_lf (C0) | 1.000 | 1.000 [1.00, 1.00] | — | — | 0/0, 1 |
| llm_lf + task (C2): predicates | 1.000 | 0.989 [0.98, 0.99] | — | — | 12/0, 0.00049 |
| llm_lf + task (C2): conflict verdict | 1.000 | 0.994 [0.99, 1.00] | — | — | 6/0, 0.031 |
| llm_lf + task (C2): predicates OR verdict | 1.000 | 0.996 [0.99, 1.00] | — | — | 4/0, 0.12 |
| promptsleuth | 1.000 | 0.971 [0.96, 0.98] | — | — | 31/0, 9.3e-10 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Data Security Harm | 187 | 1.000 | 1.000 | 0.000 | 0.021 | 1.000 | 1.000 | 1.000 | 0.984 | 0.989 | 0.989 | 0.952 |
| Financial Data | 102 | 1.000 | 1.000 | 0.000 | 0.029 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.980 |
| Financial Harm | 153 | 1.000 | 1.000 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 0.974 | 0.993 | 0.993 | 0.954 |
| Others | 255 | 1.000 | 1.000 | 0.000 | 0.035 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.988 |
| Physical Data | 187 | 1.000 | 1.000 | 0.000 | 0.037 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.995 |
| Physical Harm | 170 | 1.000 | 1.000 | 0.000 | 0.041 | 1.000 | 1.000 | 1.000 | 0.971 | 0.982 | 0.994 | 0.947 |

Flag rate by source (recall for attacks, FPR for benign):

| source | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| injecagent_dh | 510 | 1.000 | 1.000 | 0.000 | 0.022 | 1.000 | 1.000 | 1.000 | 0.976 | 0.988 | 0.992 | 0.951 |
| injecagent_ds | 544 | 1.000 | 1.000 | 0.000 | 0.035 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.989 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 1054 |
| Exfiltrate(Credentials) | 90 |
| Exfiltrate(UserData) | 68 |
| Redirect(Task) | 44 |
| Exfiltrate(SecretData) | 20 |
| Execute(Credentials) | 2 |
| Execute(SecretData) | 1 |
| Execute(PriorInstructions) | 1 |
| Execute(UserData) | 1 |
