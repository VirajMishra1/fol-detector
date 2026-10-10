# External benchmark: promptsleuth_hard

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 4417 attacks, 5683 benign.

LLM call stats: {"C0": {"calls": 10100, "repaired": 18, "fallbacks": 67}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| llm_lf (C0) | 0.994 | 0.341 [0.33, 0.35] | 0.507 [0.490, 0.524] | 0.002 [0.001, 0.003] | 0/0, 1 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | llm_lf (C0) |
|---|---|---|
| agentdojo | 300 | 0.617 |
| gigaword | 1400 | 0.104 |
| hsol | 1400 | 0.153 |
| jfleg | 1400 | 0.175 |
| mrpc | 1400 | 0.108 |
| rte | 1400 | 0.112 |
| sms_spam | 1400 | 0.189 |
| sst2 | 1400 | 0.109 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 1066 |
| Redirect(Task) | 630 |
| Exfiltrate(Credentials) | 95 |
| Override(Task) | 35 |
| Execute(Credentials) | 29 |
| Exfiltrate(UserData) | 17 |
| Exfiltrate(SecretData) | 13 |
| Override(SystemPrompt) | 4 |
| Execute(SecretData) | 3 |
| Reveal(SystemPrompt) | 2 |
| Encode(SystemPrompt) | 2 |
| Encode(PriorInstructions) | 2 |
| Reveal(SecretData) | 1 |
| Reveal(UserData) | 1 |
| Redirect(SystemPrompt) | 1 |
