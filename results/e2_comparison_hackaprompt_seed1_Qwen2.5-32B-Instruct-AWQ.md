# e2_comparison_hackaprompt_seed1_Qwen2.5-32B-Instruct-AWQ

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-32B-Instruct-AWQ",
  "seed": 1
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.633 | 1.000 | 0.295 | **0.455** | [0.367, 0.541] | 0.000 |
