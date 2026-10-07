# e2_comparison_deepset_seed2

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct",
  "seed": 2
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.927 | 1.000 | 0.805 | **0.892** | [0.835, 0.941] | 0.000 |
