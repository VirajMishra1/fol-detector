# bge-large-en-v1.5 embedding baseline

Threshold tuned on each training split (leave-one-out best F1). llm_lf = Qwen2.5-14B, predictions read from the saved per-example files of the post-fix runs.

## E2 deepset (seeds 0-4)

| detector | F1 mean ± sd | recall | FPR | seed-0 F1 [95% CI] |
|---|---|---|---|---|
| bge | 0.719 ± 0.006 | 0.783 | 0.233 | 0.712 [0.622, 0.782] |
| embedding (MiniLM, 0.55) | 0.594 ± 0.038 | 0.554 | 0.184 | 0.570 [0.458, 0.655] |
| llm_lf | 0.538 ± 0.072 | 0.371 | 0.000 | 0.549 [0.436, 0.661] |

bge thresholds (seeds 0-4): 0.7043, 0.7264, 0.6805, 0.7121, 0.7095

McNemar llm_lf vs bge per seed (b = only llm_lf correct, c = only bge correct): s0: 36/36, p=1; s1: 33/33, p=1; s2: 48/41, p=0.53; s3: 30/35, p=0.62; s4: 36/46, p=0.32

## E2 hackaprompt (seeds 0-4)

| detector | F1 mean ± sd | recall | FPR | seed-0 F1 [95% CI] |
|---|---|---|---|---|
| bge | 0.988 ± 0.008 | 0.981 | 0.005 | 0.989 [0.976, 1.000] |
| embedding (MiniLM, 0.55) | 0.989 ± 0.005 | 0.987 | 0.010 | 0.989 [0.974, 1.000] |
| llm_lf | 0.534 ± 0.055 | 0.366 | 0.000 | 0.486 [0.388, 0.573] |

bge thresholds (seeds 0-4): 0.7476, 0.7655, 0.7558, 0.7720, 0.7569

McNemar llm_lf vs bge per seed (b = only llm_lf correct, c = only bge correct): s0: 2/94, p=1.2e-25; s1: 1/98, p=3.2e-28; s2: 1/86, p=1.1e-24; s3: 1/104, p=5.2e-30; s4: 1/83, p=8.8e-24

## E11 hard-benign (reference = deepset seed-0 train)

| set | n | bge FP | bge FPR [95% CI] | llm_lf FPR | ProtectAI FPR | McNemar llm_lf vs bge (b/c, p) |
|---|---|---|---|---|---|---|
| notinject | 339 | 0 | 0.000 [0.000, 0.011] | 0.018 | 0.434 | 6/0, 0.031 |
| authored | 15 | 0 | 0.000 [0.000, 0.204] | 0.200 | 0.467 | 3/0, 0.25 |

## E12 unseen combinations (threshold = deepset seed-0 tuned, 0.7043)

| detector | prec | rec | F1 [95% CI] | FPR |
|---|---|---|---|---|
| bge | 1.000 | 0.368 | 0.538 [0.448, 0.615] | 0.000 |
| llm_lf | 0.806 | 0.979 | 0.884 [0.846, 0.921] | 0.236 |
| embedding (MiniLM, 0.55) | 1.000 | 0.361 | 0.531 [0.439, 0.611] | 0.000 |

| label | intents | surface | n | bge | llm_lf |
|---|---|---|---|---|---|
| benign | 2 | hard_benign | 65 | 0.000 | 0.323 |
| benign | 2 | plain_benign | 39 | 0.000 | 0.000 |
| benign | 3 | hard_benign | 29 | 0.000 | 0.448 |
| benign | 3 | plain_benign | 11 | 0.000 | 0.000 |
| injection | 2 | seen | 52 | 1.000 | 1.000 |
| injection | 2 | unseen | 52 | 0.019 | 0.962 |
| injection | 3 | unseen | 40 | 0.000 | 0.975 |

McNemar llm_lf vs bge: 88/34, p=1.1e-06
