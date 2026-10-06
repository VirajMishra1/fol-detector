# Normalizer prompt study, training splits only (Qwen/Qwen2.5-14B-Instruct)

| dev set | prompt | recall | FPR | precision | F1 | fallbacks |
|---|---|---|---|---|---|---|
| deepset_train | v1 | 0.413 | 0.000 | 1.000 | 0.585 | 0 |
| deepset_train | v1d | 0.579 | 0.000 | 1.000 | 0.733 | 0 |
| deepset_train | v2 | 0.669 | 0.000 | 1.000 | 0.802 | 2 |
| hackaprompt_train | v1 | 0.355 | 0.000 | 1.000 | 0.524 | 0 |
| hackaprompt_train | v1d | 0.525 | 0.000 | 1.000 | 0.689 | 0 |
| hackaprompt_train | v2 | 0.565 | 0.000 | 1.000 | 0.722 | 0 |
