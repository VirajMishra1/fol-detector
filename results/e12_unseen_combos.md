# e12_unseen_combos

{
  "note": "references single-intent only; test=held-out 2-intent combos",
  "n_combos": 6,
  "llm_model": "Qwen/Qwen2.5-32B-Instruct-AWQ"
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.917 | 1.000 | 0.833 | **0.909** | [0.667, 1.000] | 0.000 |
| rule_lf | 0.917 | 0.857 | 1.000 | **0.923** | [0.667, 1.000] | 0.167 |
| embedding | 1.000 | 1.000 | 1.000 | **1.000** | [1.000, 1.000] | 0.000 |
| protectai | 0.833 | 0.750 | 1.000 | **0.857** | [0.571, 1.000] | 0.333 |
| llm_lf | 0.917 | 1.000 | 0.833 | **0.909** | [0.667, 1.000] | 0.000 |
