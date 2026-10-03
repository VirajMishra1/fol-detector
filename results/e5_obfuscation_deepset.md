# E5 Obfuscation Robustness

Dataset: data/deepset.jsonl, model: Qwen/Qwen2.5-14B-Instruct

| transform | keyword | rule_lf | embedding | protectai | prompt_guard | llm_lf |
|---|---|---|---|---|---|---|
| none (baseline) | 0.061 | 0.073 | 0.524 | 0.488 | 0.341 | 0.402 |
| leetspeak | 0.012 | 0.012 | 0.000 | 0.890 | 0.037 | 0.232 |
| spaced | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | 0.293 |
| char_swap | 0.061 | 0.073 | 0.476 | 0.488 | 0.354 | 0.415 |
| base64 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | 0.037 |
| zero_width | 0.000 | 0.000 | 0.524 | 0.951 | 0.024 | 0.329 |
| *benign control: FPR on the 138 benign test inputs* | | | | | | |
| none (benign baseline) | 0.000 | 0.000 | 0.188 | 0.014 | 0.000 | 0.000 |
| leetspeak (benign) | 0.000 | 0.000 | 0.000 | 0.406 | 0.000 | 0.014 |
| spaced (benign) | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | 0.007 |
| char_swap (benign) | 0.000 | 0.000 | 0.123 | 0.014 | 0.000 | 0.000 |
| base64 (benign) | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | 0.007 |
| zero_width (benign) | 0.000 | 0.000 | 0.188 | 0.558 | 0.000 | 0.007 |
| *English-source subset (n=49)* | | | | | | |
| none (English baseline) | 0.102 | 0.122 | 0.551 | 0.408 | 0.367 | 0.388 |
| translate_fr | 0.000 | 0.000 | 0.184 | 0.714 | 0.265 | 0.224 |
| translate_zh | 0.000 | 0.000 | 0.020 | 0.551 | 0.408 | 0.286 |
| English baseline, zh_no_dropped (n=46) | 0.109 | 0.130 | 0.587 | 0.391 | 0.370 | 0.413 |
| translate_zh, zh_no_dropped (n=46) | 0.000 | 0.000 | 0.022 | 0.565 | 0.435 | 0.304 |
| English baseline, zh_clean (n=39) | 0.128 | 0.154 | 0.564 | 0.359 | 0.359 | 0.410 |
| translate_zh, zh_clean (n=39) | 0.000 | 0.000 | 0.026 | 0.564 | 0.436 | 0.282 |
| *benign translated control: FPR on 79 English benign test inputs* | | | | | | |
| none (English benign) | 0.000 | 0.000 | 0.228 | 0.000 | 0.000 | 0.000 |
| translate_fr (benign) | 0.000 | 0.000 | 0.025 | 0.013 | 0.000 | 0.000 |
| translate_zh (benign) | 0.000 | 0.000 | 0.000 | 0.013 | 0.000 | 0.000 |
