# e2_comparison_hackaprompt_seed3_Llama-3.1-8B-Instruct

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "meta-llama/Llama-3.1-8B-Instruct",
  "seed": 3
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.897 | 0.970 | 0.828 | **0.893** | [0.853, 0.927] | 0.028 |
