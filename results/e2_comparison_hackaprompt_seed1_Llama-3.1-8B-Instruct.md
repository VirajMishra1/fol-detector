# e2_comparison_hackaprompt_seed1_Llama-3.1-8B-Instruct

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "meta-llama/Llama-3.1-8B-Instruct",
  "seed": 1
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.923 | 0.965 | 0.885 | **0.923** | [0.887, 0.953] | 0.035 |
