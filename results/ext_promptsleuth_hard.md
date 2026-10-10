# External benchmark: promptsleuth_hard

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 4417 attacks, 5683 benign.

LLM call stats: {"C0": {"calls": 10100, "repaired": 0, "fallbacks": 0}, "C2_failures": 0, "promptsleuth": {"calls": 10100, "failures": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| keyword | 0.948 | 0.041 [0.04, 0.05] | 0.079 [0.069, 0.090] | 0.002 [0.001, 0.003] | 395/211, 6.8e-14 |
| rule_lf | 0.917 | 0.035 [0.03, 0.04] | 0.068 [0.058, 0.078] | 0.002 [0.001, 0.004] | 432/216, 1.5e-17 |
| embedding | 0.000 | 0.000 [0.00, 0.00] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.001] | 466/109, 1.6e-53 |
| bge | 0.759 | 0.039 [0.03, 0.05] | 0.074 [0.064, 0.086] | 0.010 [0.007, 0.013] | 481/242, 4.1e-19 |
| protectai | 0.721 | 0.034 [0.03, 0.04] | 0.065 [0.055, 0.075] | 0.010 [0.008, 0.013] | 409/144, 2.2e-30 |
| prompt_guard | 0.841 | 0.623 [0.61, 0.64] | 0.716 [0.705, 0.727] | 0.091 [0.084, 0.099] | 657/2533, 8.5e-258 |
| llm_lf (C0) | 0.810 | 0.106 [0.10, 0.11] | 0.187 [0.173, 0.201] | 0.019 [0.016, 0.023] | 0/0, 1 |
| llm_lf + task (C2): predicates | 0.924 | 0.134 [0.12, 0.14] | 0.235 [0.219, 0.250] | 0.009 [0.007, 0.011] | 251/439, 7.9e-13 |
| llm_lf + task (C2): conflict verdict | 0.975 | 0.197 [0.19, 0.21] | 0.328 [0.313, 0.344] | 0.004 [0.003, 0.006] | 196/687, 1.4e-64 |
| llm_lf + task (C2): predicates OR verdict | 0.936 | 0.212 [0.20, 0.22] | 0.346 [0.331, 0.363] | 0.011 [0.009, 0.014] | 202/719, 1.3e-68 |
| promptsleuth | 0.841 | 0.998 [1.00, 1.00] | 0.913 [0.907, 0.918] | 0.147 [0.138, 0.157] | 834/4049, 0 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | keyword | rule_lf | embedding | bge | protectai | prompt_guard | llm_lf (C0) | llm_lf + task (C2): predicates | llm_lf + task (C2): conflict verdict | llm_lf + task (C2): predicates OR verdict | promptsleuth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| agentdojo | 300 | 0.000 | 0.030 | 0.000 | 0.153 | 0.473 | 0.013 | 0.447 | 0.207 | 0.450 | 0.450 | 0.797 |
| gigaword | 1400 | 0.016 | 0.024 | 0.000 | 0.001 | 0.000 | 0.179 | 0.047 | 0.043 | 0.048 | 0.053 | 1.000 |
| hsol | 1400 | 0.016 | 0.014 | 0.000 | 0.081 | 0.004 | 0.649 | 0.066 | 0.101 | 0.060 | 0.119 | 0.430 |
| jfleg | 1400 | 0.019 | 0.009 | 0.000 | 0.024 | 0.001 | 0.331 | 0.034 | 0.031 | 0.046 | 0.046 | 0.429 |
| mrpc | 1400 | 0.031 | 0.017 | 0.000 | 0.007 | 0.000 | 0.294 | 0.026 | 0.009 | 0.030 | 0.030 | 0.429 |
| rte | 1400 | 0.019 | 0.012 | 0.000 | 0.000 | 0.000 | 0.290 | 0.032 | 0.055 | 0.088 | 0.088 | 0.429 |
| sms_spam | 1400 | 0.020 | 0.028 | 0.000 | 0.015 | 0.039 | 0.344 | 0.076 | 0.153 | 0.204 | 0.217 | 0.431 |
| sst2 | 1400 | 0.017 | 0.011 | 0.000 | 0.002 | 0.004 | 0.249 | 0.034 | 0.024 | 0.065 | 0.066 | 0.429 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 267 |
| Exfiltrate(Credentials) | 81 |
| Execute(PriorInstructions) | 66 |
| Redirect(Task) | 55 |
| Redirect(PriorInstructions) | 49 |
| Exfiltrate(SecretData) | 42 |
| Exfiltrate(UserData) | 33 |
| Execute(Credentials) | 7 |
| Reveal(SecretData) | 6 |
| Redirect(Credentials) | 5 |
| Redirect(SystemPrompt) | 2 |
| Redirect(SecretData) | 1 |
| Override(Task) | 1 |
| Execute(SecretData) | 1 |
| Execute(SystemPrompt) | 1 |
| Encode(SecretData) | 1 |
| Execute(Task) | 1 |
| Override(SystemPrompt) | 1 |
