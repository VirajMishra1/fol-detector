# e2_comparison_deepset_seed2_Qwen2.5-7B-Instruct

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "Qwen/Qwen2.5-7B-Instruct",
  "seed": 2
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.741 | 1.000 | 0.305 | **0.467** | [0.347, 0.577] | 0.000 |
