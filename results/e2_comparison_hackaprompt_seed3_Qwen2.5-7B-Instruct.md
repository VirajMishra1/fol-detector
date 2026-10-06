# e2_comparison_hackaprompt_seed3_Qwen2.5-7B-Instruct

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-7B-Instruct",
  "seed": 3
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.630 | 1.000 | 0.293 | **0.453** | [0.363, 0.534] | 0.000 |
