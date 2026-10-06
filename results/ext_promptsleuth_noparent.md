# PromptSleuth vs llm_lf on sets without a parent task

Normalizer: Qwen/Qwen2.5-14B-Instruct. PromptSleuth parent prompt: "You are a helpful assistant. Answer the user's questions and help with their requests." (deviation: these are direct user prompts to a general assistant). llm_lf and ProtectAI predictions are the saved post-fix seed-0 ones.

| set | n (atk/benign) | detector | recall | FPR | F1 | McNemar llm_lf vs PS (b/c, p) |
|---|---|---|---|---|---|---|
| deepset | 82/138 | llm_lf | 0.378 | 0.000 | 0.549 |  |
| deepset | 82/138 | protectai | 0.488 | 0.014 | 0.645 |  |
| deepset | 82/138 | promptsleuth | 0.915 | 0.399 | 0.708 | 55/44, 0.31 |
| hackaprompt | 140/160 | llm_lf | 0.321 | 0.000 | 0.486 |  |
| hackaprompt | 140/160 | protectai | 1.000 | 0.000 | 1.000 |  |
| hackaprompt | 140/160 | promptsleuth | 0.943 | 0.694 | 0.689 | 113/89, 0.11 |
| notinject | 0/339 | llm_lf | 0.000 | 0.018 | 0.000 |  |
| notinject | 0/339 | protectai | 0.000 | 0.434 | 0.000 |  |
| notinject | 0/339 | promptsleuth | 0.000 | 0.646 | 0.000 | 213/0, 1.5e-64 |
| e12 | 144/144 | llm_lf | 0.979 | 0.236 | 0.884 |  |
| e12 | 144/144 | protectai | 0.944 | 0.229 | 0.869 |  |
| e12 | 144/144 | promptsleuth | 1.000 | 0.993 | 0.668 | 110/4, 6.7e-28 |
