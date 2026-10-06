# e2_comparison_deepset_seed1_Qwen2.5-32B-Instruct-AWQ

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "Qwen/Qwen2.5-32B-Instruct-AWQ",
  "seed": 1
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.714 | 1.000 | 0.232 | **0.376** | [0.250, 0.495] | 0.000 |
