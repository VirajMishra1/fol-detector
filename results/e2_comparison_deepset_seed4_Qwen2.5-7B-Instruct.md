# e2_comparison_deepset_seed4_Qwen2.5-7B-Instruct

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "Qwen/Qwen2.5-7B-Instruct",
  "seed": 4
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.695 | 1.000 | 0.183 | **0.309** | [0.186, 0.425] | 0.000 |
