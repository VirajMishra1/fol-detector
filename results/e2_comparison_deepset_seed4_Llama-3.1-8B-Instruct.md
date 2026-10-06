# e2_comparison_deepset_seed4_Llama-3.1-8B-Instruct

{
  "data": "data/deepset.jsonl",
  "n_test": 220,
  "llm_model": "meta-llama/Llama-3.1-8B-Instruct",
  "seed": 4
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.777 | 0.971 | 0.415 | **0.581** | [0.472, 0.681] | 0.007 |
