# e2_comparison_hackaprompt_seed2_Llama-3.1-8B-Instruct

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "meta-llama/Llama-3.1-8B-Instruct",
  "seed": 2
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.910 | 0.964 | 0.860 | **0.909** | [0.872, 0.941] | 0.035 |
