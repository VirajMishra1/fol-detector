# e2_comparison_deepset_seed4

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct",
  "seed": 4
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.841 | 1.000 | 0.573 | **0.729** | [0.633, 0.803] | 0.000 |
