# e2_comparison_deepset_seed4_Qwen2.5-32B-Instruct-AWQ

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "Qwen/Qwen2.5-32B-Instruct-AWQ",
  "seed": 4
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.686 | 1.000 | 0.159 | **0.274** | [0.150, 0.393] | 0.000 |
