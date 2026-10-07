# e2_comparison_hackaprompt_seed1

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct",
  "seed": 1
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.780 | 1.000 | 0.577 | **0.732** | [0.669, 0.791] | 0.000 |
