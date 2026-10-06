# e2_comparison_hackaprompt_seed4_Llama-3.1-8B-Instruct

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "meta-llama/Llama-3.1-8B-Instruct",
  "seed": 4
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.947 | 0.964 | 0.923 | **0.943** | [0.910, 0.969] | 0.032 |
