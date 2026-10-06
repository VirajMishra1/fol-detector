# e2_comparison_deepset_seed1_Llama-3.1-8B-Instruct

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "meta-llama/Llama-3.1-8B-Instruct",
  "seed": 1
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.823 | 1.000 | 0.524 | **0.688** | [0.585, 0.770] | 0.000 |
