# e2_comparison_hackaprompt_seed2

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct",
  "seed": 2
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.810 | 1.000 | 0.637 | **0.778** | [0.720, 0.833] | 0.000 |
