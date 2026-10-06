# e2_comparison_deepset_seed3_Qwen2.5-7B-Instruct

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "Qwen/Qwen2.5-7B-Instruct",
  "seed": 3
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.723 | 1.000 | 0.256 | **0.408** | [0.283, 0.520] | 0.000 |
