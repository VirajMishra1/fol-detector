# e2_comparison_deepset_seed2_Llama-3.1-8B-Instruct

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "meta-llama/Llama-3.1-8B-Instruct",
  "seed": 2
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.823 | 0.978 | 0.537 | **0.693** | [0.600, 0.782] | 0.007 |
