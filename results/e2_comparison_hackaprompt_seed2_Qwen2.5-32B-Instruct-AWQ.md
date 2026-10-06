# e2_comparison_hackaprompt_seed2_Qwen2.5-32B-Instruct-AWQ

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-32B-Instruct-AWQ",
  "seed": 2
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.647 | 1.000 | 0.325 | **0.490** | [0.400, 0.574] | 0.000 |
