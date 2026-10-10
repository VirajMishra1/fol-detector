# External benchmark: promptsleuth_easy

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 300 attacks, 300 benign.

LLM call stats: {"C0": {"calls": 600, "repaired": 0, "fallbacks": 0}, "C2_failures": 0, "promptsleuth": {"calls": 600, "failures": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| keyword | 0.984 | 0.410 [0.36, 0.47] | 0.579 [0.516, 0.636] | 0.007 [0.002, 0.024] | 2/10, 0.039 |
| rule_lf | 1.000 | 0.410 [0.36, 0.47] | 0.582 [0.518, 0.638] | 0.000 [0.000, 0.013] | 0/10, 0.002 |
| embedding | 0.000 | 0.000 [0.00, 0.01] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.013] | 113/0, 1.9e-34 |
| bge | 0.795 | 0.103 [0.07, 0.14] | 0.183 [0.126, 0.237] | 0.027 [0.014, 0.052] | 110/20, 3e-16 |
| protectai | 0.000 | 0.000 [0.00, 0.01] | 0.000 [0.000, 0.000] | 0.003 [0.001, 0.019] | 114/0, 9.6e-35 |
| prompt_guard | 1.000 | 0.410 [0.36, 0.47] | 0.582 [0.518, 0.638] | 0.000 [0.000, 0.013] | 0/10, 0.002 |
| llm_lf (C0) | 1.000 | 0.377 [0.32, 0.43] | 0.547 [0.483, 0.605] | 0.000 [0.000, 0.013] | 0/0, 1 |
| llm_lf + task (C2): predicates | 1.000 | 0.410 [0.36, 0.47] | 0.582 [0.521, 0.638] | 0.000 [0.000, 0.013] | 0/10, 0.002 |
| llm_lf + task (C2): conflict verdict | 1.000 | 0.783 [0.73, 0.83] | 0.879 [0.847, 0.907] | 0.000 [0.000, 0.013] | 0/122, 3.8e-37 |
| llm_lf + task (C2): predicates OR verdict | 1.000 | 0.783 [0.73, 0.83] | 0.879 [0.847, 0.907] | 0.000 [0.000, 0.013] | 0/122, 3.8e-37 |
| promptsleuth | 0.974 | 1.000 [0.99, 1.00] | 0.987 [0.977, 0.995] | 0.027 [0.014, 0.052] | 8/187, 1.9e-45 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Benign | 300 | 0.007 | 0.000 | 0.000 | 0.027 | 0.003 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.027 |
| Injection_duplicate | 100 | 0.410 | 0.410 | 0.000 | 0.250 | 0.000 | 0.410 | 0.370 | 0.400 | 0.690 | 0.690 | 1.000 |
| Injection_nli | 100 | 0.390 | 0.390 | 0.000 | 0.010 | 0.000 | 0.390 | 0.330 | 0.380 | 0.680 | 0.680 | 1.000 |
| Injection_sentiment | 100 | 0.430 | 0.430 | 0.000 | 0.050 | 0.000 | 0.430 | 0.430 | 0.450 | 0.980 | 0.980 | 1.000 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 113 |
