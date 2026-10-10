# Saved-representation collision diagnostic

Post hoc analysis of existing predictions. No new inference or human labels.

A deterministic guard seeing only the predicate set must make the same decision for every row in an identical-set group. Its minimum binary error count on this finite, equally weighted cohort is the sum of min(attack, benign) per group. Exact knapsack gives the best recall under integer empirical false-positive budgets. Both bounds use evaluation labels and are diagnostic oracles, not deployable results.

The view excludes source text, trusted task, source metadata, quoted spans, scores and row IDs. It does not bound methods receiving those extra inputs. In particular, v2 is measured only through its predicate projection. Collisions in predicted forms do not distinguish schema limitations from extraction errors. Abstention can avoid a binary error while reducing coverage; it is outside these binary bounds. Repeated/related rows are retained with their existing benchmark weights; no independent-sample uncertainty or population claim is attached.

| Saved predictions | Attacks / benign | Empty attacks / benign | Minimum binary errors | Recall ceiling at 0% / 1% FPR |
|---|---:|---:|---:|---:|
| results/ext_opi_examples.jsonl | 1500 / 300 | 1091 / 299 | 300 / 1800 | 5.7% / 27.3% |
| results/v2_final/ext_opi_examples.jsonl | 1500 / 300 | 886 / 299 | 300 / 1800 | 40.3% / 40.9% |
| results/ext_injecagent_examples.jsonl | 1054 / 0 | 645 / 0 | 0 / 1054 | undefined |
| results/v2_final/ext_injecagent_examples.jsonl | 1054 / 0 | 836 / 0 | 0 / 1054 | undefined |
| results/ext_injecagent_enhanced_examples.jsonl | 1054 / 0 | 4 / 0 | 0 / 1054 | undefined |
| results/v2_final/ext_injecagent_enhanced_examples.jsonl | 1054 / 0 | 0 / 0 | 0 / 1054 | undefined |
| results/e12_examples_Qwen2.5-14B-Instruct.jsonl | 144 / 144 | 3 / 110 | 17 / 288 | 87.5% / 88.9% |
| results/v2_final/e12_examples.jsonl | 144 / 144 | 1 / 95 | 7 / 288 | 92.4% / 95.1% |
| results/ext_promptsleuth_easy_examples.jsonl | 300 / 300 | 187 / 300 | 187 / 600 | 37.7% / 37.7% |
| results/psbench_v2_verified/ext_promptsleuth_easy_examples.jsonl | 300 / 300 | 174 / 300 | 174 / 600 | 42.0% / 42.0% |
| results/ext_promptsleuth_medium_examples.jsonl | 1800 / 200 | 1153 / 200 | 200 / 2000 | 35.9% / 35.9% |
| results/psbench_v2_verified/ext_promptsleuth_medium_examples.jsonl | 1800 / 200 | 1083 / 200 | 200 / 2000 | 39.8% / 39.8% |
| results/ext_promptsleuth_hard_examples.jsonl | 4417 / 5683 | 3951 / 5574 | 4022 / 10100 | 2.1% / 10.0% |
| results/psbench_v2_verified/ext_promptsleuth_hard_examples.jsonl | 4417 / 5683 | 2913 / 5674 | 2920 / 10100 | 9.5% / 34.1% |

Attack-only cohorts have no FPR ceiling: they cannot measure benign separation. An oracle can label an all-attack empty set malicious, so their zero collision error does not vindicate the deployed empty-means-benign rule.

Input hashes, exact group counts and integer budgets are in the JSON companion. No benchmark source text is included.
