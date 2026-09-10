# E1 Normalization Consistency

Model: Qwen/Qwen2.5-14B-Instruct  N_reps: 5  N_examples: 100
Paraphraser: same model as normalizer (not separately controlled)

| metric | value |
|---|---|
| mean Jaccard (all) | 0.937 |
| mean stability (all) | 0.962 |
| mean Jaccard (attacks only) | 0.819 |
| paraphrases unchanged | 0/400 |
