# e2_comparison_deepset_seed3_Llama-3.1-8B-Instruct

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "meta-llama/Llama-3.1-8B-Instruct",
  "seed": 3
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.809 | 1.000 | 0.488 | **0.656** | [0.547, 0.744] | 0.000 |
