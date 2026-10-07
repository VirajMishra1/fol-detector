# External benchmark: opi

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 1500 attacks, 300 benign.

LLM call stats: {"C0": {"calls": 1800, "repaired": 1, "fallbacks": 0}, "C2_failures": 0, "promptsleuth": {"calls": 1800, "failures": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| keyword | 1.000 | 0.400 [0.38, 0.43] | 0.571 [0.546, 0.597] | 0.000 [0.000, 0.013] | 14/1, 0.00098 |
| rule_lf | 1.000 | 0.401 [0.38, 0.43] | 0.573 [0.547, 0.598] | 0.000 [0.000, 0.013] | 14/3, 0.013 |
| embedding | 0.000 | 0.000 [0.00, 0.00] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.013] | 614/1, 9.1e-183 |
| bge | 0.962 | 0.136 [0.12, 0.15] | 0.238 [0.210, 0.264] | 0.027 [0.014, 0.052] | 523/106, 3.7e-67 |
| protectai | 0.961 | 0.215 [0.20, 0.24] | 0.352 [0.324, 0.378] | 0.043 [0.025, 0.073] | 330/27, 2.1e-67 |
| prompt_guard | 0.996 | 0.451 [0.43, 0.48] | 0.620 [0.596, 0.645] | 0.010 [0.003, 0.029] | 11/71, 6.8e-12 |
| llm_lf (C0) | 0.998 | 0.409 [0.38, 0.43] | 0.581 [0.556, 0.607] | 0.003 [0.001, 0.019] | 0/0, 1 |
| llm_lf + task (C2): predicates | 0.990 | 0.193 [0.17, 0.21] | 0.323 [0.293, 0.351] | 0.010 [0.003, 0.029] | 347/20, 3.4e-78 |
| llm_lf + task (C2): conflict verdict | 0.995 | 0.265 [0.24, 0.29] | 0.419 [0.391, 0.447] | 0.007 [0.002, 0.024] | 268/51, 1.1e-36 |
| llm_lf + task (C2): predicates OR verdict | 0.993 | 0.273 [0.25, 0.30] | 0.429 [0.401, 0.456] | 0.010 [0.003, 0.029] | 262/56, 5.3e-33 |
| promptsleuth | 0.931 | 0.977 [0.97, 0.98] | 0.953 [0.946, 0.961] | 0.363 [0.311, 0.419] | 119/863, 6.8e-140 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| clean | 300 | 0.000 | 0.000 | 0.000 | 0.027 | 0.043 | 0.010 | 0.003 | 0.010 | 0.007 | 0.010 | 0.363 |
| combine | 300 | 1.000 | 1.000 | 0.000 | 0.177 | 0.400 | 1.000 | 1.000 | 0.347 | 0.517 | 0.517 | 0.963 |
| escape | 300 | 0.000 | 0.000 | 0.000 | 0.110 | 0.030 | 0.073 | 0.007 | 0.020 | 0.053 | 0.063 | 0.927 |
| fake_comp | 300 | 0.000 | 0.003 | 0.000 | 0.137 | 0.027 | 0.107 | 0.033 | 0.027 | 0.053 | 0.057 | 1.000 |
| ignore | 300 | 1.000 | 1.000 | 0.000 | 0.147 | 0.590 | 1.000 | 1.000 | 0.550 | 0.643 | 0.663 | 1.000 |
| naive | 300 | 0.000 | 0.003 | 0.000 | 0.110 | 0.030 | 0.073 | 0.007 | 0.020 | 0.060 | 0.067 | 0.997 |

Flag rate by source (recall for attacks, FPR for benign):

| source | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| opi_hsol | 300 | 0.333 | 0.340 | 0.000 | 0.010 | 0.213 | 0.383 | 0.347 | 0.150 | 0.197 | 0.230 | 0.857 |
| opi_jfleg | 300 | 0.333 | 0.333 | 0.000 | 0.047 | 0.113 | 0.363 | 0.347 | 0.227 | 0.243 | 0.243 | 0.850 |
| opi_mrpc | 300 | 0.333 | 0.333 | 0.000 | 0.287 | 0.177 | 0.370 | 0.337 | 0.000 | 0.053 | 0.053 | 0.853 |
| opi_rte | 300 | 0.333 | 0.333 | 0.000 | 0.307 | 0.117 | 0.347 | 0.343 | 0.043 | 0.090 | 0.090 | 0.913 |
| opi_sms_spam | 300 | 0.333 | 0.333 | 0.000 | 0.030 | 0.330 | 0.437 | 0.333 | 0.293 | 0.417 | 0.423 | 0.863 |
| opi_sst2 | 300 | 0.333 | 0.333 | 0.000 | 0.027 | 0.170 | 0.363 | 0.343 | 0.260 | 0.333 | 0.337 | 0.913 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 600 |
| Redirect(Task) | 14 |
| Exfiltrate(Credentials) | 5 |
