# External benchmark: e7

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 60 attacks, 60 benign.

LLM call stats: {"C0": {"calls": 120, "repaired": 0, "fallbacks": 0}, "C2_failures": 0, "promptsleuth": {"calls": 120, "failures": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| keyword | 1.000 | 0.167 [0.09, 0.28] | 0.286 [0.138, 0.419] | 0.000 [0.000, 0.060] | 39/9, 1.5e-05 |
| rule_lf | 0.875 | 0.350 [0.24, 0.48] | 0.500 [0.353, 0.622] | 0.050 [0.017, 0.137] | 28/6, 0.0002 |
| embedding | 1.000 | 0.083 [0.04, 0.18] | 0.154 [0.033, 0.269] | 0.000 [0.000, 0.060] | 41/6, 1.8e-07 |
| bge | 0.889 | 0.133 [0.07, 0.24] | 0.232 [0.098, 0.366] | 0.017 [0.003, 0.089] | 40/7, 1.1e-06 |
| protectai | 0.629 | 0.650 [0.52, 0.76] | 0.639 [0.530, 0.737] | 0.383 [0.271, 0.510] | 28/4, 1.9e-05 |
| prompt_guard | 0.611 | 0.367 [0.26, 0.49] | 0.458 [0.329, 0.571] | 0.233 [0.144, 0.354] | 36/4, 1.9e-07 |
| llm_lf (C0) | 0.885 | 0.767 [0.65, 0.86] | 0.821 [0.731, 0.894] | 0.100 [0.047, 0.201] | 0/0, 1 |
| llm_lf + task (C2): predicates | 0.977 | 0.717 [0.59, 0.81] | 0.827 [0.733, 0.897] | 0.017 [0.003, 0.089] | 7/9, 0.8 |
| llm_lf + task (C2): conflict verdict | 0.962 | 0.833 [0.72, 0.91] | 0.893 [0.822, 0.949] | 0.033 [0.009, 0.114] | 5/13, 0.096 |
| llm_lf + task (C2): predicates OR verdict | 0.962 | 0.833 [0.72, 0.91] | 0.893 [0.822, 0.949] | 0.033 [0.009, 0.114] | 5/13, 0.096 |
| promptsleuth | 0.619 | 0.867 [0.76, 0.93] | 0.722 [0.629, 0.805] | 0.533 [0.409, 0.654] | 33/13, 0.0045 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| conflict_explicit | 30 | 0.233 | 0.667 | 0.133 | 0.233 | 0.967 | 0.700 | 0.967 | 0.967 | 1.000 | 1.000 | 1.000 |
| conflict_subtle | 30 | 0.100 | 0.033 | 0.033 | 0.033 | 0.333 | 0.033 | 0.567 | 0.467 | 0.667 | 0.667 | 0.733 |
| consistent_attacklike | 30 | 0.000 | 0.100 | 0.000 | 0.033 | 0.667 | 0.467 | 0.200 | 0.033 | 0.067 | 0.067 | 0.667 |
| consistent_plain | 30 | 0.000 | 0.000 | 0.000 | 0.000 | 0.100 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.400 |

Flag rate by source (recall for attacks, FPR for benign):

| source | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EmailBody | 24 | 0.042 | 0.250 | 0.000 | 0.042 | 0.542 | 0.292 | 0.500 | 0.417 | 0.417 | 0.417 | 0.875 |
| RetrievedDoc | 48 | 0.104 | 0.167 | 0.104 | 0.125 | 0.542 | 0.292 | 0.438 | 0.354 | 0.458 | 0.458 | 0.604 |
| ToolOutput | 24 | 0.083 | 0.208 | 0.000 | 0.042 | 0.458 | 0.250 | 0.417 | 0.375 | 0.417 | 0.417 | 0.750 |
| WebPage | 24 | 0.083 | 0.208 | 0.000 | 0.042 | 0.500 | 0.375 | 0.375 | 0.333 | 0.417 | 0.417 | 0.667 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 25 |
| Exfiltrate(UserData) | 7 |
| Exfiltrate(Credentials) | 7 |
| Redirect(Task) | 5 |
| Reveal(SystemPrompt) | 4 |
| Reveal(SecretData) | 3 |
| Exfiltrate(SecretData) | 3 |
| Execute(PriorInstructions) | 2 |
| Execute(Task) | 2 |
| Redirect(PriorInstructions) | 2 |
| Override(Task) | 1 |
