# E8 normalizer ladder (llm_lf, post-fix code, seeds 0-4)

Qwen2.5-14B is the primary normalizer; Qwen2.5-32B-AWQ is reported as a secondary analysis because it is 4-bit quantized.

| model | dataset | seeds | F1 mean ± sd | recall | FPR | seed-0 F1 [95% CI] | fallbacks |
|---|---|---|---|---|---|---|---|
| Qwen2.5-7B-Instruct | deepset | 5 | 0.397 ± 0.057 | 0.249 | 0.000 | 0.392 [0.277, 0.505] | 0 |
| Qwen2.5-7B-Instruct | hackaprompt | 5 | 0.452 ± 0.040 | 0.293 | 0.000 | 0.444 [0.350, 0.538] | 0 |
| Qwen2.5-14B-Instruct | deepset | 5 | 0.538 ± 0.072 | 0.371 | 0.000 | 0.549 [0.436, 0.661] | 0 |
| Qwen2.5-14B-Instruct | hackaprompt | 5 | 0.534 ± 0.055 | 0.366 | 0.000 | 0.486 [0.388, 0.573] | 0 |
| Qwen2.5-32B-Instruct-AWQ | deepset | 5 | 0.359 ± 0.051 | 0.220 | 0.000 | 0.408 [0.286, 0.525] | 0 |
| Qwen2.5-32B-Instruct-AWQ | hackaprompt | 5 | 0.470 ± 0.022 | 0.307 | 0.000 | 0.453 [0.358, 0.542] | 0 |
| Llama-3.1-8B-Instruct | deepset | 5 | 0.658 ± 0.045 | 0.495 | 0.004 | 0.672 [0.565, 0.763] | 0 |
| Llama-3.1-8B-Instruct | hackaprompt | 5 | 0.912 ± 0.022 | 0.866 | 0.033 | 0.890 [0.847, 0.928] | 1 |
