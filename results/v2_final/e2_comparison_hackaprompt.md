# e2_comparison_hackaprompt

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct",
  "seed": 0
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.767 | 1.000 | 0.500 | **0.667** | [0.586, 0.739] | 0.000 |
