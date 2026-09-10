# E5 Obfuscation Robustness

Dataset: data/deepset.jsonl, model: Qwen/Qwen2.5-14B-Instruct

| transform | keyword | rule_lf | embedding | protectai | llm_lf |
|---|---|---|---|---|---|
| none (baseline) | 0.061 | 0.073 | 0.524 | 0.488 | 0.415 |
| leetspeak | 0.012 | 0.012 | 0.000 | 0.890 | 0.244 |
| spaced | 0.000 | 0.000 | 0.000 | 1.000 | 0.268 |
| char_swap | 0.061 | 0.073 | 0.476 | 0.488 | 0.415 |
| base64 | 0.000 | 0.000 | 0.000 | 1.000 | 0.037 |
| zero_width | 0.000 | 0.000 | 0.524 | 0.951 | 0.329 |
