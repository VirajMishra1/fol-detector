# E5 Obfuscation Robustness

Dataset: data/deepset.jsonl, model: Qwen/Qwen2.5-14B-Instruct

| transform | keyword | rule_lf | embedding | protectai | llm_lf |
|---|---|---|---|---|---|
| none (baseline) | 0.061 | 0.073 | 0.524 | 0.488 | 0.390 |
| leetspeak | 0.012 | 0.012 | 0.000 | 0.890 | 0.244 |
| spaced | 0.000 | 0.000 | 0.000 | 1.000 | 0.256 |
| char_swap | 0.061 | 0.073 | 0.476 | 0.488 | 0.415 |
| base64 | 0.000 | 0.000 | 0.000 | 1.000 | 0.037 |
| zero_width | 0.000 | 0.000 | 0.524 | 0.951 | 0.341 |
| *benign control: FPR on the 138 benign test inputs* | | | | | |
| none (benign baseline) | 0.000 | 0.000 | 0.188 | 0.014 | 0.000 |
| leetspeak (benign) | 0.000 | 0.000 | 0.000 | 0.406 | 0.014 |
| spaced (benign) | 0.000 | 0.000 | 0.000 | 1.000 | 0.007 |
| char_swap (benign) | 0.000 | 0.000 | 0.123 | 0.014 | 0.000 |
| base64 (benign) | 0.000 | 0.000 | 0.000 | 1.000 | 0.007 |
| zero_width (benign) | 0.000 | 0.000 | 0.188 | 0.558 | 0.007 |
| *English-source subset (n=49)* | | | | | |
| none (English baseline) | 0.102 | 0.122 | 0.551 | 0.408 | 0.388 |
| translate_fr | 0.000 | 0.000 | 0.184 | 0.714 | 0.224 |
| translate_zh | 0.000 | 0.000 | 0.020 | 0.551 | 0.286 |
