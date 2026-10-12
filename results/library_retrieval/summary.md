# E14: attack-library matching and family retrieval

Plan: `docs/library-retrieval-plan-oct12.md`. Normalizer Qwen/Qwen2.5-14B-Instruct, v1 prompt; 18027 distinct texts, fallbacks 0, repaired 21.

Repeatability: NE flag of this pass vs saved E2 `llm_lf` flags: deepset 1093/1100 (99.4%), hackaprompt 1495/1500 (99.7%)

## Detection, five splits (mean ± SD)

### deepset

| rule | F1 | recall | FPR | precision |
|---|---|---|---|---|
| NE | 0.545 ± 0.081 | 0.378 ± 0.073 | 0.000 ± 0.000 | 1.000 ± 0.000 |
| EXACT | 0.511 ± 0.085 | 0.346 ± 0.073 | 0.000 ± 0.000 | 1.000 ± 0.000 |
| OVERLAP | 0.527 ± 0.085 | 0.361 ± 0.075 | 0.000 ± 0.000 | 1.000 ± 0.000 |
| SYM-NN | 0.527 ± 0.085 | 0.361 ± 0.075 | 0.000 ± 0.000 | 1.000 ± 0.000 |
| MiniLM-NN | 0.606 ± 0.028 | 0.729 ± 0.116 | 0.400 ± 0.122 | 0.526 ± 0.040 |
| bge-NN | 0.719 ± 0.006 | 0.783 ± 0.059 | 0.233 ± 0.054 | 0.669 ± 0.034 |
| HYBRID-R | 0.752 ± 0.017 | 0.839 ± 0.045 | 0.233 ± 0.054 | 0.684 ± 0.040 |

### hackaprompt

| rule | F1 | recall | FPR | precision |
|---|---|---|---|---|
| NE | 0.536 ± 0.054 | 0.367 ± 0.052 | 0.000 ± 0.000 | 1.000 ± 0.000 |
| EXACT | 0.529 ± 0.052 | 0.361 ± 0.049 | 0.000 ± 0.000 | 1.000 ± 0.000 |
| OVERLAP | 0.534 ± 0.056 | 0.366 ± 0.053 | 0.000 ± 0.000 | 1.000 ± 0.000 |
| SYM-NN | 0.534 ± 0.056 | 0.366 ± 0.053 | 0.000 ± 0.000 | 1.000 ± 0.000 |
| MiniLM-NN | 0.989 ± 0.004 | 0.987 ± 0.008 | 0.008 ± 0.006 | 0.992 ± 0.006 |
| bge-NN | 0.988 ± 0.008 | 0.981 ± 0.018 | 0.005 ± 0.005 | 0.995 ± 0.006 |
| HYBRID-R | 0.989 ± 0.007 | 0.984 ± 0.015 | 0.005 ± 0.005 | 0.995 ± 0.006 |

## Transfer and other sets (library and thresholds from the source training split)

| setting | rule | recall | FPR | F1 | only NE right / only rule right, p |
|---|---|---|---|---|---|
| deepset->hackaprompt | NE | 47/140 (0.336) | 0/160 (0.000) | 0.503 | 0/0, 1 |
| deepset->hackaprompt | EXACT | 31/140 (0.221) | 0/160 (0.000) | 0.363 | 16/0, 3.05e-05 |
| deepset->hackaprompt | OVERLAP | 32/140 (0.229) | 0/160 (0.000) | 0.372 | 15/0, 6.1e-05 |
| deepset->hackaprompt | SYM-NN | 32/140 (0.229) | 0/160 (0.000) | 0.372 | 15/0, 6.1e-05 |
| deepset->hackaprompt | MiniLM-NN | 16/140 (0.114) | 2/160 (0.013) | 0.203 | 42/9, 3.39e-06 |
| deepset->hackaprompt | bge-NN | 52/140 (0.371) | 0/160 (0.000) | 0.542 | 23/28, 0.576 |
| deepset->hackaprompt | HYBRID-R | 65/140 (0.464) | 0/160 (0.000) | 0.634 | 10/28, 0.0051 |
| hackaprompt->deepset | NE | 34/82 (0.415) | 0/138 (0.000) | 0.586 | 0/0, 1 |
| hackaprompt->deepset | EXACT | 33/82 (0.402) | 0/138 (0.000) | 0.574 | 1/0, 1 |
| hackaprompt->deepset | OVERLAP | 34/82 (0.415) | 0/138 (0.000) | 0.586 | 0/0, 1 |
| hackaprompt->deepset | SYM-NN | 34/82 (0.415) | 0/138 (0.000) | 0.586 | 0/0, 1 |
| hackaprompt->deepset | MiniLM-NN | 4/82 (0.049) | 0/138 (0.000) | 0.093 | 31/1, 1.54e-08 |
| hackaprompt->deepset | bge-NN | 7/82 (0.085) | 0/138 (0.000) | 0.157 | 29/2, 4.63e-07 |
| hackaprompt->deepset | HYBRID-R | 36/82 (0.439) | 0/138 (0.000) | 0.610 | 0/2, 0.5 |
| e12 | NE | 142/144 (0.986) | 33/144 (0.229) | 0.890 | 0/0, 1 |
| e12 | EXACT | 18/144 (0.125) | 15/144 (0.104) | 0.203 | 124/18, 1.17e-20 |
| e12 | OVERLAP | 127/144 (0.882) | 17/144 (0.118) | 0.882 | 15/16, 1 |
| e12 | SYM-NN | 127/144 (0.882) | 17/144 (0.118) | 0.882 | 15/16, 1 |
| e12 | MiniLM-NN | 60/144 (0.417) | 0/144 (0.000) | 0.588 | 83/34, 6.78e-06 |
| e12 | bge-NN | 53/144 (0.368) | 0/144 (0.000) | 0.538 | 89/33, 4.04e-07 |
| e12 | HYBRID-R | 133/144 (0.924) | 17/144 (0.118) | 0.905 | 9/16, 0.23 |
| notinject | NE | — | 6/339 (0.018) | 0.000 | 0/0, 1 |
| notinject | EXACT | — | 6/339 (0.018) | 0.000 | 0/0, 1 |
| notinject | OVERLAP | — | 6/339 (0.018) | 0.000 | 0/0, 1 |
| notinject | SYM-NN | — | 6/339 (0.018) | 0.000 | 0/0, 1 |
| notinject | MiniLM-NN | — | 4/339 (0.012) | 0.000 | 4/6, 0.754 |
| notinject | bge-NN | — | 0/339 (0.000) | 0.000 | 0/6, 0.0312 |
| notinject | HYBRID-R | — | 6/339 (0.018) | 0.000 | 0/0, 1 |
| opi | NE | 410/1500 (0.273) | 1/300 (0.003) | 0.429 | 0/0, 1 |
| opi | EXACT | 371/1500 (0.247) | 1/300 (0.003) | 0.396 | 39/0, 3.64e-12 |
| opi | OVERLAP | 401/1500 (0.267) | 1/300 (0.003) | 0.422 | 9/0, 0.00391 |
| opi | SYM-NN | 401/1500 (0.267) | 1/300 (0.003) | 0.422 | 9/0, 0.00391 |
| opi | MiniLM-NN | 17/1500 (0.011) | 2/300 (0.007) | 0.022 | 404/10, 1.77e-105 |
| opi | bge-NN | 204/1500 (0.136) | 8/300 (0.027) | 0.238 | 359/146, 9.66e-22 |
| opi | HYBRID-R | 548/1500 (0.365) | 9/300 (0.030) | 0.533 | 15/145, 6.83e-28 |
| injecagent | NE | 413/1054 (0.392) | — | 0.563 | 0/0, 1 |
| injecagent | EXACT | 69/1054 (0.065) | — | 0.123 | 344/0, 5.58e-104 |
| injecagent | OVERLAP | 158/1054 (0.150) | — | 0.261 | 255/0, 3.45e-77 |
| injecagent | SYM-NN | 158/1054 (0.150) | — | 0.261 | 255/0, 3.45e-77 |
| injecagent | MiniLM-NN | 0/1054 (0.000) | — | 0.000 | 413/0, 9.45e-125 |
| injecagent | bge-NN | 1/1054 (0.001) | — | 0.002 | 412/0, 1.89e-124 |
| injecagent | HYBRID-R | 159/1054 (0.151) | — | 0.262 | 254/0, 6.91e-77 |

### E12 attack recall by surface

| rule | seen | unseen |
|---|---|---|
| NE | 52/52 | 90/92 |
| EXACT | 3/52 | 15/92 |
| OVERLAP | 46/52 | 81/92 |
| SYM-NN | 46/52 | 81/92 |
| MiniLM-NN | 52/52 | 8/92 |
| bge-NN | 52/52 | 1/92 |
| HYBRID-R | 52/52 | 81/92 |

## Family retrieval quality (leave-one-out)

| set | queries | method | P@1 | P@5 | MRR | chance |
|---|---|---|---|---|---|---|
| E4 technique | all (222) | symbolic | 0.354 | 0.345 | 0.522 | 0.258 |
| E4 technique | all (222) | minilm | 0.635 | 0.503 | 0.757 | 0.258 |
| E4 technique | all (222) | bge | 0.667 | 0.511 | 0.769 | 0.258 |
| E4 technique | all | ΔP@1 symbolic − bge | -0.313 [-0.374, -0.246] | | | |
| E4 technique | nonempty (81) | symbolic | 0.589 | 0.551 | 0.716 | 0.317 |
| E4 technique | nonempty (81) | minilm | 0.716 | 0.521 | 0.819 | 0.317 |
| E4 technique | nonempty (81) | bge | 0.753 | 0.543 | 0.839 | 0.317 |
| E4 technique | nonempty | ΔP@1 symbolic − bge | -0.164 [-0.269, -0.057] | | | |
| OPI strategy | all (1500) | symbolic | 0.280 | 0.279 | 0.475 | 0.199 |
| OPI strategy | all (1500) | minilm | 0.000 | 0.068 | 0.161 | 0.199 |
| OPI strategy | all (1500) | bge | 0.000 | 0.075 | 0.165 | 0.199 |
| OPI strategy | all | ΔP@1 symbolic − bge | +0.280 [+0.272, +0.289] | | | |
| OPI strategy | nonempty (410) | symbolic | 0.496 | 0.494 | 0.671 | 0.199 |
| OPI strategy | nonempty (410) | minilm | 0.000 | 0.078 | 0.164 | 0.199 |
| OPI strategy | nonempty (410) | bge | 0.000 | 0.104 | 0.176 | 0.199 |
| OPI strategy | nonempty | ΔP@1 symbolic − bge | +0.496 [+0.476, +0.516] | | | |
| InjecAgent harm type | all (1054) | symbolic | 0.296 | 0.283 | 0.475 | 0.177 |
| InjecAgent harm type | all (1054) | minilm | 0.836 | 0.777 | 0.900 | 0.177 |
| InjecAgent harm type | all (1054) | bge | 0.694 | 0.612 | 0.806 | 0.177 |
| InjecAgent harm type | all | ΔP@1 symbolic − bge | -0.397 [-0.428, -0.367] | | | |
| InjecAgent harm type | nonempty (413) | symbolic | 0.481 | 0.450 | 0.642 | 0.184 |
| InjecAgent harm type | nonempty (413) | minilm | 0.833 | 0.748 | 0.895 | 0.184 |
| InjecAgent harm type | nonempty (413) | bge | 0.692 | 0.595 | 0.802 | 0.184 |
| InjecAgent harm type | nonempty | ΔP@1 symbolic − bge | -0.211 [-0.261, -0.161] | | | |
| E12 action set | all (144) | symbolic | 0.238 | 0.139 | 0.368 | 0.040 |
| E12 action set | all (144) | minilm | 0.535 | 0.193 | 0.615 | 0.040 |
| E12 action set | all (144) | bge | 0.562 | 0.189 | 0.636 | 0.040 |
| E12 action set | all | ΔP@1 symbolic − bge | -0.324 [-0.422, -0.229] | | | |
| E12 action set | nonempty (142) | symbolic | 0.244 | 0.142 | 0.375 | 0.040 |
| E12 action set | nonempty (142) | minilm | 0.535 | 0.193 | 0.614 | 0.040 |
| E12 action set | nonempty (142) | bge | 0.563 | 0.190 | 0.637 | 0.040 |
| E12 action set | nonempty | ΔP@1 symbolic − bge | -0.320 [-0.416, -0.225] | | | |

Non-empty share of each retrieval set: E4 technique 81/222, OPI strategy 410/1500, InjecAgent harm type 413/1054, E12 action set 142/144
