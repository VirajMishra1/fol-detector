# e2_comparison_deepset_seed3

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct",
  "seed": 3
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.886 | 1.000 | 0.695 | **0.820** | [0.750, 0.886] | 0.000 |
