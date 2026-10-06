# e2_comparison_hackaprompt_seed2_Qwen2.5-7B-Instruct

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-7B-Instruct",
  "seed": 2
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.660 | 1.000 | 0.350 | **0.519** | [0.432, 0.598] | 0.000 |
