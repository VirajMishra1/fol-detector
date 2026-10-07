# e2_comparison_deepset_seed1

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct",
  "seed": 1
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.873 | 1.000 | 0.659 | **0.794** | [0.717, 0.863] | 0.000 |
