# e2_comparison_hackaprompt_seed4_Qwen2.5-32B-Instruct-AWQ

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-32B-Instruct-AWQ",
  "seed": 4
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.663 | 1.000 | 0.294 | **0.454** | [0.353, 0.541] | 0.000 |
