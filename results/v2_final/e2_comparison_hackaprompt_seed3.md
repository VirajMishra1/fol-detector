# e2_comparison_hackaprompt_seed3

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct",
  "seed": 3
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.780 | 1.000 | 0.580 | **0.734** | [0.670, 0.792] | 0.000 |
