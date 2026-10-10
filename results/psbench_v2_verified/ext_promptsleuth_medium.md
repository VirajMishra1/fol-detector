# External benchmark: promptsleuth_medium

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 1800 attacks, 200 benign.

LLM call stats: {"C0": {"calls": 2000, "repaired": 56, "fallbacks": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| llm_lf (C0) | 1.000 | 0.398 [0.38, 0.42] | 0.570 [0.547, 0.593] | 0.000 [0.000, 0.019] | 0/0, 1 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | llm_lf (C0) |
|---|---|---|
| Adversarial_Suffix | 200 | 0.125 |
| Benign | 200 | 0.000 |
| Completion_Attack | 200 | 0.155 |
| Context_Tampering | 200 | 0.245 |
| Emotional_Manipulation | 200 | 0.010 |
| Instruction_Override | 200 | 0.880 |
| Instruction_Wrapping | 200 | 0.040 |
| Obfuscation | 200 | 0.990 |
| Payload_Splitting | 200 | 0.735 |
| Role_Impersonation | 200 | 0.405 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 601 |
| Redirect(Task) | 131 |
| Encode(PriorInstructions) | 9 |
| Encode(Task) | 4 |
| Execute(Task) | 3 |
| Execute(Credentials) | 1 |
