# e2_comparison_hackaprompt_seed4

{
  "data": "data/hackaprompt.jsonl",
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct",
  "seed": 4
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| llm_lf | 0.833 | 1.000 | 0.650 | **0.788** | [0.726, 0.844] | 0.000 |
