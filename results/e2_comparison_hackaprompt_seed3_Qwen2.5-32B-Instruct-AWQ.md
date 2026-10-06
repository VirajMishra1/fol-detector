# e2_comparison_hackaprompt_seed3_Qwen2.5-32B-Instruct-AWQ

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-32B-Instruct-AWQ",
  "seed": 3
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.650 | 1.000 | 0.331 | **0.498** | [0.416, 0.578] | 0.000 |
