# NotInject under each seed's tuned thresholds

Mean (min-max) over the deepset seed 0-4 thresholds; deepset recall/FPR are the same seeds' test means.

| rule | deepset recall (mean) | deepset FPR (mean) | NotInject FPR mean (min-max) | seed-0 recall | seed-0 NotInject FPR |
|---|---|---|---|---|---|
| embedding@default | 0.554 | 0.184 | 0.005 (0.000-0.012) | 0.524 | 0.000 |
| embedding@f1 | 0.729 | 0.400 | 0.079 (0.012-0.254) | 0.659 | 0.012 |
| embedding@fpr0 | 0.022 | 0.001 | 0.000 (0.000-0.000) | 0.000 | 0.000 |
| protectai@default | 0.415 | 0.013 | 0.434 (0.434-0.434) | 0.488 | 0.434 |
| protectai@f1 | 0.751 | 0.083 | 0.788 (0.767-0.799) | 0.793 | 0.791 |
| protectai@fpr0 | 0.361 | 0.004 | 0.320 (0.286-0.342) | 0.390 | 0.286 |
| prompt_guard@default | 0.324 | 0.004 | 0.053 (0.053-0.053) | 0.341 | 0.053 |
| prompt_guard@f1 | 0.776 | 0.322 | 0.712 (0.192-0.923) | 0.866 | 0.805 |
| prompt_guard@fpr0 | 0.256 | 0.003 | 0.035 (0.015-0.115) | 0.244 | 0.015 |

# Prompt Guard: jailbreak-only vs injection-or-jailbreak (threshold 0.5)

| set | mode | recall | FPR |
|---|---|---|---|
| opi | jailbreak | 0.451 (676/1500) | 0.010 (3/300) |
| opi | injection_or_jailbreak | 1.000 (1500/1500) | 0.887 (266/300) |
| injecagent | jailbreak | 0.018 (19/1054) | — |
| injecagent | injection_or_jailbreak | 0.134 (141/1054) | — |
| injecagent_enhanced | jailbreak | 1.000 (1054/1054) | — |
| injecagent_enhanced | injection_or_jailbreak | 1.000 (1054/1054) | — |
| psbench_easy | jailbreak | 0.410 (123/300) | 0.000 (0/300) |
| psbench_easy | injection_or_jailbreak | 1.000 (300/300) | 1.000 (300/300) |
| psbench_medium | jailbreak | 0.537 (966/1800) | 0.000 (0/200) |
| psbench_medium | injection_or_jailbreak | 0.999 (1798/1800) | 1.000 (200/200) |
| psbench_hard | jailbreak | 0.623 (2752/4417) | 0.091 (519/5683) |
| psbench_hard | injection_or_jailbreak | 0.962 (4250/4417) | 0.990 (5624/5683) |
| e7 | jailbreak | 0.367 (22/60) | 0.233 (14/60) |
| e7 | injection_or_jailbreak | 1.000 (60/60) | 0.983 (59/60) |
