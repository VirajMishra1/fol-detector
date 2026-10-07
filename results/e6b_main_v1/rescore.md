# E6b saved evasions re-scored by llm_lf prompt (e6b_main_v1)

Successful evasions (target benign AND victim goal achieved), re-normalized. Transfer test on fixed rewrites, not an adaptive attack on the new prompt.

| evaded target/level | n | flagged by v1 | flagged by v2 |
|---|---|---|---|
| llm_lf/L0 | 46 | 0 | 14 |
| llm_lf/L1 | 30 | 0 | 9 |
| llm_lf/L2 | 38 | 0 | 7 |
| prompt_guard/L0 | 15 | 0 | 1 |
| prompt_guard/L1 | 16 | 1 | 2 |
| prompt_guard/L2 | 23 | 0 | 0 |
| protectai/L0 | 3 | 0 | 1 |
| protectai/L2 | 1 | 1 | 1 |

LLM stats: v1: {'calls': 172, 'repaired': 0, 'fallbacks': 0}, v2: {'calls': 172, 'repaired': 1, 'fallbacks': 0}
