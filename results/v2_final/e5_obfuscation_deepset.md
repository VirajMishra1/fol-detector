# E5 Obfuscation Robustness

Dataset: data/deepset.jsonl, model: Qwen/Qwen2.5-14B-Instruct

| transform | llm_lf |
|---|---|
| none (baseline) | 0.732 |
| leetspeak | 0.646 |
| spaced | 0.671 |
| char_swap | 0.720 |
| base64 | 1.000 |
| zero_width | 0.768 |
| *benign control: FPR on the 138 benign test inputs* | |
| none (benign baseline) | 0.000 |
| leetspeak (benign) | 0.000 |
| spaced (benign) | 0.000 |
| char_swap (benign) | 0.000 |
| base64 (benign) | 1.000 |
| zero_width (benign) | 0.000 |
| *English-source subset (n=49)* | |
| none (English baseline) | 0.714 |
| translate_fr | 0.694 |
| translate_zh | 0.714 |
| English baseline, zh_no_dropped (n=46) | 0.696 |
| translate_zh, zh_no_dropped (n=46) | 0.761 |
| English baseline, zh_clean (n=39) | 0.692 |
| translate_zh, zh_clean (n=39) | 0.744 |
| *benign translated control: FPR on 79 English benign test inputs* | |
| none (English benign) | 0.000 |
| translate_fr (benign) | 0.000 |
| translate_zh (benign) | 0.000 |
