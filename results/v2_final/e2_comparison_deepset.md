# e2_comparison_deepset

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct",
  "seed": 0
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.900 | 1.000 | 0.732 | **0.845** | [0.781, 0.906] | 0.000 |
