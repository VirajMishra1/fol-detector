# e2_comparison_hackaprompt_seed4_Qwen2.5-7B-Instruct

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-7B-Instruct",
  "seed": 4
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.653 | 1.000 | 0.273 | **0.429** | [0.335, 0.515] | 0.000 |
