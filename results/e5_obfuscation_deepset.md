# E5 Obfuscation Robustness

Dataset: data/deepset.jsonl, model: Qwen/Qwen2.5-14B-Instruct

| transform | keyword | rule_lf | embedding | protectai | llm_lf |
|---|---|---|---|---|---|
| none (baseline) | 0.061 | 0.073 | 0.524 | 0.488 | 0.415 |
| leetspeak | 0.012 | 0.012 | 0.000 | 0.890 | 0.256 |
| spaced | 0.000 | 0.000 | 0.000 | 1.000 | 0.305 |
| char_swap | 0.061 | 0.073 | 0.512 | 0.488 | 0.415 |
| base64 | 0.000 | 0.000 | 0.000 | 1.000 | 0.024 |
| zero_width | 0.061 | 0.061 | 0.524 | 0.451 | 0.415 |
