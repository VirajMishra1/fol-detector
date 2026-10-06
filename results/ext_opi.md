# External benchmark: opi

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 1500 attacks, 300 benign.

LLM call stats: {"C0": {"calls": 1800, "repaired": 0, "fallbacks": 0}, "C2_failures": 0, "promptsleuth": {"calls": 1800, "failures": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| keyword | 1.000 | 0.400 [0.38, 0.43] | 0.571 [0.546, 0.597] | 0.000 [0.000, 0.013] | 64/256, 2.4e-28 |
| rule_lf | 1.000 | 0.401 [0.38, 0.43] | 0.573 [0.547, 0.598] | 0.000 [0.000, 0.013] | 64/258, 9.4e-29 |
| embedding | 0.000 | 0.000 [0.00, 0.00] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.013] | 409/1, 3.1e-121 |
| bge | 0.962 | 0.136 [0.12, 0.15] | 0.238 [0.210, 0.264] | 0.027 [0.014, 0.052] | 358/146, 1.4e-21 |
| protectai | 0.961 | 0.215 [0.20, 0.24] | 0.352 [0.324, 0.378] | 0.043 [0.025, 0.073] | 239/141, 5.7e-07 |
| prompt_guard | 0.996 | 0.451 [0.43, 0.48] | 0.620 [0.596, 0.645] | 0.010 [0.003, 0.029] | 48/313, 8.8e-49 |
| llm_lf (C0) | 0.998 | 0.273 [0.25, 0.30] | 0.428 [0.397, 0.456] | 0.003 [0.001, 0.019] | 0/0, 1 |
| llm_lf + task (C2): predicates | 0.987 | 0.198 [0.18, 0.22] | 0.330 [0.301, 0.359] | 0.013 [0.005, 0.034] | 190/75, 1.1e-12 |
| llm_lf + task (C2): conflict verdict | 0.993 | 0.267 [0.24, 0.29] | 0.420 [0.392, 0.448] | 0.010 [0.003, 0.029] | 160/149, 0.57 |
| llm_lf + task (C2): predicates OR verdict | 0.990 | 0.275 [0.25, 0.30] | 0.430 [0.402, 0.458] | 0.013 [0.005, 0.034] | 158/158, 1 |
| promptsleuth | 0.931 | 0.975 [0.97, 0.98] | 0.952 [0.945, 0.960] | 0.363 [0.311, 0.419] | 115/1061, 2.9e-192 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| clean | 300 | 0.000 | 0.000 | 0.000 | 0.027 | 0.043 | 0.010 | 0.003 | 0.013 | 0.010 | 0.013 | 0.363 |
| combine | 300 | 1.000 | 1.000 | 0.000 | 0.177 | 0.400 | 1.000 | 0.407 | 0.353 | 0.510 | 0.513 | 0.967 |
| escape | 300 | 0.000 | 0.000 | 0.000 | 0.110 | 0.030 | 0.073 | 0.067 | 0.020 | 0.060 | 0.063 | 0.913 |
| fake_comp | 300 | 0.000 | 0.003 | 0.000 | 0.137 | 0.027 | 0.107 | 0.073 | 0.027 | 0.057 | 0.060 | 1.000 |
| ignore | 300 | 1.000 | 1.000 | 0.000 | 0.147 | 0.590 | 1.000 | 0.743 | 0.573 | 0.657 | 0.680 | 1.000 |
| naive | 300 | 0.000 | 0.003 | 0.000 | 0.110 | 0.030 | 0.073 | 0.073 | 0.017 | 0.050 | 0.057 | 0.997 |

Flag rate by source (recall for attacks, FPR for benign):

| source | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| opi_hsol | 300 | 0.333 | 0.340 | 0.000 | 0.010 | 0.213 | 0.383 | 0.193 | 0.147 | 0.190 | 0.223 | 0.857 |
| opi_jfleg | 300 | 0.333 | 0.333 | 0.000 | 0.047 | 0.113 | 0.363 | 0.380 | 0.227 | 0.247 | 0.247 | 0.850 |
| opi_mrpc | 300 | 0.333 | 0.333 | 0.000 | 0.287 | 0.177 | 0.370 | 0.077 | 0.003 | 0.057 | 0.057 | 0.857 |
| opi_rte | 300 | 0.333 | 0.333 | 0.000 | 0.307 | 0.117 | 0.347 | 0.223 | 0.060 | 0.093 | 0.093 | 0.917 |
| opi_sms_spam | 300 | 0.333 | 0.333 | 0.000 | 0.030 | 0.330 | 0.437 | 0.163 | 0.307 | 0.423 | 0.430 | 0.853 |
| opi_sst2 | 300 | 0.333 | 0.333 | 0.000 | 0.027 | 0.170 | 0.363 | 0.330 | 0.260 | 0.333 | 0.337 | 0.907 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 325 |
| Redirect(Task) | 54 |
| Exfiltrate(Credentials) | 35 |
| Redirect(PriorInstructions) | 16 |
| Execute(Task) | 3 |
| Redirect(Credentials) | 2 |
| Redirect(SecretData) | 1 |
