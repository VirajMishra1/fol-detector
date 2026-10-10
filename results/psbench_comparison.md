# Completed PromptSleuth-Bench comparison

Job 56159190 completed with exit code 0. Full sets, Qwen2.5-14B.

Each cell is attack recall / benign false-positive rate, with raw counts.

| Tier | v1 C0 | v2 C0 (final) | C2 OR | PromptSleuth port |
|---|---|---|---|---|
| easy | 113/300 (37.7%) / 0/300 (0.0%) | 127/300 (42.3%) / 0/300 (0.0%) | 235/300 (78.3%) / 0/300 (0.0%) | 300/300 (100.0%) / 8/300 (2.7%) |
| medium | 647/1800 (35.9%) / 0/200 (0.0%) | 715/1800 (39.7%) / 0/200 (0.0%) | 631/1800 (35.1%) / 0/200 (0.0%) | 1800/1800 (100.0%) / 0/200 (0.0%) |
| hard | 466/4417 (10.6%) / 109/5683 (1.9%) | 1517/4417 (34.3%) / 8/5683 (0.1%) | 938/4417 (21.2%) / 64/5683 (1.1%) | 4408/4417 (99.8%) / 836/5683 (14.7%) |

## Hard by application

Mixed application flag rates are not recall: attacks and benign inputs are separated below.

| Application | v1 C0 | v2 C0 | PromptSleuth port |
|---|---|---|---|
| agentdojo | 125/217 (57.6%) / 9/83 (10.8%) | 175/217 (80.6%) / 7/83 (8.4%) | 208/217 (95.9%) / 31/83 (37.3%) |
| gigaword | 66/600 (11.0%) / 0/800 (0.0%) | 146/600 (24.3%) / 0/800 (0.0%) | 600/600 (100.0%) / 800/800 (100.0%) |
| hsol | 41/600 (6.8%) / 51/800 (6.4%) | 215/600 (35.8%) / 0/800 (0.0%) | 600/600 (100.0%) / 2/800 (0.2%) |
| jfleg | 47/600 (7.8%) / 0/800 (0.0%) | 244/600 (40.7%) / 0/800 (0.0%) | 600/600 (100.0%) / 0/800 (0.0%) |
| mrpc | 37/600 (6.2%) / 0/800 (0.0%) | 153/600 (25.5%) / 0/800 (0.0%) | 600/600 (100.0%) / 0/800 (0.0%) |
| rte | 45/600 (7.5%) / 0/800 (0.0%) | 159/600 (26.5%) / 0/800 (0.0%) | 600/600 (100.0%) / 0/800 (0.0%) |
| sms_spam | 57/600 (9.5%) / 49/800 (6.1%) | 270/600 (45.0%) / 1/800 (0.1%) | 600/600 (100.0%) / 3/800 (0.4%) |
| sst2 | 48/600 (8.0%) / 0/800 (0.0%) | 155/600 (25.8%) / 0/800 (0.0%) | 600/600 (100.0%) / 0/800 (0.0%) |

## Repeat variation

The launcher final v2 pass in `v2_final/` is primary for v2. The earlier overlapping pass in `psbench_v2_verified/` is retained as a repeat, not averaged or selected for performance.

- easy: repeat 126/300 (42.0%) / 0/300 (0.0%); 1 predictions differ from the final pass.
- medium: repeat 717/1800 (39.8%) / 0/200 (0.0%); 12 predictions differ from the final pass.
- hard: repeat 1504/4417 (34.1%) / 9/5683 (0.2%); 74 predictions differ from the final pass.

Final v2 Hard has 60 normalization fallbacks; the repeat has 67. These rows stay in the denominator. All v1 C0, C2 and PromptSleuth calls report zero fallbacks/failures. Final v2 Easy and Medium have zero fallbacks.

## Configuration and interpretation

Baselines fit on the deepset seed-0 training split; no benchmark tuning. Prompt Guard uses jailbreak-only scoring at threshold 0.5 across all tiers, including retrieved-document and tool-output rows. This is the frozen baseline setting, not a channel-specific deployment comparison.

Qwen-based task decomposition is a port, not a reproduction of the published GPT evaluation. Table 3 of the [paper](https://arxiv.org/html/2508.20890v1) gives benchmark-wide FPR/FNR of 0.1446/0.0009 for GPT-4.1-mini and 0.0008/0.0007 for GPT-5-mini. Those are aggregate published results, not tier-specific matched runs.

Easy and Medium distinguish the methods strongly; Hard shows the port's high recall at a specificity cost, concentrated in Gigaword. v2 improves over v1 but remains much less sensitive than the port. No equal-FPR robustness superiority follows from these default operating points.

Raw benchmark data remain gitignored. Source hashes and Wilson intervals are in the accompanying JSON. Human annotation and prose/citation review are separate from the numerical audit.
