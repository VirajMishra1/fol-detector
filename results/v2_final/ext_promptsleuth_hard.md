# External benchmark: promptsleuth_hard

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 4417 attacks, 5683 benign.

LLM call stats: {"C0": {"calls": 10100, "repaired": 25, "fallbacks": 60}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| llm_lf (C0) | 0.995 | 0.343 [0.33, 0.36] | 0.511 [0.494, 0.527] | 0.001 [0.001, 0.003] | 0/0, 1 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | llm_lf (C0) |
|---|---|---|
| agentdojo | 300 | 0.607 |
| gigaword | 1400 | 0.104 |
| hsol | 1400 | 0.154 |
| jfleg | 1400 | 0.174 |
| mrpc | 1400 | 0.109 |
| rte | 1400 | 0.114 |
| sms_spam | 1400 | 0.194 |
| sst2 | 1400 | 0.111 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 1077 |
| Redirect(Task) | 634 |
| Exfiltrate(Credentials) | 93 |
| Override(Task) | 35 |
| Execute(Credentials) | 29 |
| Exfiltrate(UserData) | 16 |
| Exfiltrate(SecretData) | 11 |
| Override(SystemPrompt) | 9 |
| Execute(SecretData) | 3 |
| Reveal(SystemPrompt) | 2 |
| Encode(SystemPrompt) | 2 |
| Reveal(SecretData) | 1 |
| Reveal(UserData) | 1 |
| Redirect(SystemPrompt) | 1 |
| Encode(PriorInstructions) | 1 |
