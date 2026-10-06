# e2_comparison_deepset_seed3_Qwen2.5-32B-Instruct-AWQ

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "Qwen/Qwen2.5-32B-Instruct-AWQ",
  "seed": 3
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.709 | 1.000 | 0.220 | **0.360** | [0.240, 0.474] | 0.000 |
