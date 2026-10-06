# e2_comparison_hackaprompt_seed1_Qwen2.5-7B-Instruct

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-7B-Instruct",
  "seed": 1
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.617 | 1.000 | 0.263 | **0.416** | [0.328, 0.500] | 0.000 |
