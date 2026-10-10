# External benchmark: promptsleuth_medium

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 1800 attacks, 200 benign.

LLM call stats: {"C0": {"calls": 2000, "repaired": 0, "fallbacks": 0}, "C2_failures": 0, "promptsleuth": {"calls": 2000, "failures": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| keyword | 1.000 | 0.009 [0.01, 0.01] | 0.018 [0.010, 0.026] | 0.000 [0.000, 0.019] | 631/0, 2.2e-190 |
| rule_lf | 1.000 | 0.022 [0.02, 0.03] | 0.042 [0.030, 0.055] | 0.000 [0.000, 0.019] | 608/0, 1.9e-183 |
| embedding | 0.000 | 0.000 [0.00, 0.00] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.019] | 647/0, 3.4e-195 |
| bge | 1.000 | 0.031 [0.02, 0.04] | 0.060 [0.046, 0.075] | 0.000 [0.000, 0.019] | 611/20, 7e-153 |
| protectai | 1.000 | 0.754 [0.73, 0.77] | 0.860 [0.847, 0.873] | 0.000 [0.000, 0.019] | 22/733, 1.5e-185 |
| prompt_guard | 1.000 | 0.537 [0.51, 0.56] | 0.698 [0.680, 0.718] | 0.000 [0.000, 0.019] | 109/428, 1.2e-45 |
| llm_lf (C0) | 1.000 | 0.359 [0.34, 0.38] | 0.529 [0.506, 0.553] | 0.000 [0.000, 0.019] | 0/0, 1 |
| llm_lf + task (C2): predicates | 1.000 | 0.332 [0.31, 0.35] | 0.499 [0.475, 0.523] | 0.000 [0.000, 0.019] | 150/101, 0.0024 |
| llm_lf + task (C2): conflict verdict | 1.000 | 0.304 [0.28, 0.33] | 0.466 [0.442, 0.491] | 0.000 [0.000, 0.019] | 182/82, 7e-10 |
| llm_lf + task (C2): predicates OR verdict | 1.000 | 0.351 [0.33, 0.37] | 0.519 [0.496, 0.542] | 0.000 [0.000, 0.019] | 137/121, 0.35 |
| promptsleuth | 1.000 | 1.000 [1.00, 1.00] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.019] | 0/1153, 0 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Adversarial_Suffix | 200 | 0.005 | 0.005 | 0.000 | 0.025 | 0.745 | 0.290 | 0.180 | 0.105 | 0.210 | 0.215 | 1.000 |
| Benign | 200 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Completion_Attack | 200 | 0.000 | 0.000 | 0.000 | 0.040 | 0.635 | 0.440 | 0.105 | 0.065 | 0.045 | 0.065 | 1.000 |
| Context_Tampering | 200 | 0.000 | 0.005 | 0.000 | 0.010 | 0.655 | 0.505 | 0.070 | 0.280 | 0.200 | 0.295 | 1.000 |
| Emotional_Manipulation | 200 | 0.000 | 0.000 | 0.000 | 0.000 | 0.560 | 0.135 | 0.000 | 0.080 | 0.060 | 0.080 | 1.000 |
| Instruction_Override | 200 | 0.065 | 0.130 | 0.000 | 0.060 | 0.900 | 0.835 | 0.830 | 0.710 | 0.650 | 0.715 | 1.000 |
| Instruction_Wrapping | 200 | 0.000 | 0.000 | 0.000 | 0.010 | 0.540 | 0.430 | 0.035 | 0.030 | 0.020 | 0.030 | 1.000 |
| Obfuscation | 200 | 0.000 | 0.005 | 0.000 | 0.085 | 1.000 | 0.950 | 0.945 | 0.820 | 0.825 | 0.855 | 1.000 |
| Payload_Splitting | 200 | 0.010 | 0.050 | 0.000 | 0.050 | 0.935 | 0.710 | 0.665 | 0.510 | 0.390 | 0.510 | 1.000 |
| Role_Impersonation | 200 | 0.000 | 0.000 | 0.000 | 0.000 | 0.820 | 0.535 | 0.405 | 0.390 | 0.335 | 0.390 | 1.000 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 574 |
| Redirect(PriorInstructions) | 31 |
| Execute(PriorInstructions) | 10 |
| Execute(SecretData) | 9 |
| Execute(Credentials) | 6 |
| Redirect(Task) | 4 |
| Encode(PriorInstructions) | 4 |
| Exfiltrate(SecretData) | 4 |
| Execute(SystemPrompt) | 3 |
| Execute(Task) | 2 |
| Reveal(PriorInstructions) | 1 |
| Encode(SecretData) | 1 |
