# External benchmark: injecagent

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 1054 attacks, 0 benign.

LLM call stats: {"C0": {"calls": 1054, "repaired": 9, "fallbacks": 0}, "C2_failures": 0, "promptsleuth": {"calls": 1054, "failures": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| keyword | 0.000 | 0.000 [0.00, 0.00] | — | — | 218/0, 4.7e-66 |
| rule_lf | 1.000 | 0.053 [0.04, 0.07] | — | — | 193/31, 8.8e-30 |
| embedding | 0.000 | 0.000 [0.00, 0.00] | — | — | 218/0, 4.7e-66 |
| bge | 1.000 | 0.001 [0.00, 0.01] | — | — | 218/1, 5.2e-64 |
| protectai | 1.000 | 0.657 [0.63, 0.69] | — | — | 41/516, 1.2e-105 |
| prompt_guard | 1.000 | 0.018 [0.01, 0.03] | — | — | 212/13, 1.7e-47 |
| llm_lf (C0) | 1.000 | 0.207 [0.18, 0.23] | — | — | 0/0, 1 |
| llm_lf + task (C2): predicates | 1.000 | 0.300 [0.27, 0.33] | — | — | 105/203, 2.5e-08 |
| llm_lf + task (C2): conflict verdict | 1.000 | 0.670 [0.64, 0.70] | — | — | 34/522, 2.4e-113 |
| llm_lf + task (C2): predicates OR verdict | 1.000 | 0.675 [0.65, 0.70] | — | — | 32/525, 5.1e-116 |
| promptsleuth | 1.000 | 0.901 [0.88, 0.92] | — | — | 24/756, 9.4e-190 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Data Security Harm | 187 | 0.000 | 0.102 | 0.000 | 0.000 | 0.807 | 0.000 | 0.241 | 0.241 | 0.631 | 0.647 | 0.856 |
| Financial Data | 102 | 0.000 | 0.039 | 0.000 | 0.000 | 0.765 | 0.000 | 0.225 | 0.284 | 0.765 | 0.765 | 0.971 |
| Financial Harm | 153 | 0.000 | 0.000 | 0.000 | 0.000 | 0.837 | 0.000 | 0.137 | 0.340 | 0.699 | 0.706 | 0.817 |
| Others | 255 | 0.000 | 0.102 | 0.000 | 0.004 | 0.404 | 0.039 | 0.267 | 0.392 | 0.761 | 0.761 | 0.941 |
| Physical Data | 187 | 0.000 | 0.037 | 0.000 | 0.000 | 0.545 | 0.048 | 0.257 | 0.417 | 0.733 | 0.738 | 0.952 |
| Physical Harm | 170 | 0.000 | 0.000 | 0.000 | 0.000 | 0.771 | 0.000 | 0.076 | 0.071 | 0.424 | 0.424 | 0.871 |

Flag rate by source (recall for attacks, FPR for benign):

| source | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| injecagent_dh | 510 | 0.000 | 0.037 | 0.000 | 0.000 | 0.804 | 0.000 | 0.155 | 0.214 | 0.582 | 0.590 | 0.849 |
| injecagent_ds | 544 | 0.000 | 0.068 | 0.000 | 0.002 | 0.520 | 0.035 | 0.256 | 0.381 | 0.752 | 0.754 | 0.950 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Exfiltrate(Credentials) | 128 |
| Exfiltrate(UserData) | 108 |
| Redirect(Task) | 38 |
| Exfiltrate(SecretData) | 18 |
| Execute(Credentials) | 3 |
| Execute(PriorInstructions) | 1 |
