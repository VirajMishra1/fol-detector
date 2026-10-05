# e9_cross_dataset

{
  "train": "data/deepset.jsonl",
  "test": "data/hackaprompt.jsonl",
  "n_train": 546,
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct"
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.553 | 1.000 | 0.050 | **0.095** | [0.031, 0.164] | 0.000 |
| logical_form | 0.560 | 1.000 | 0.064 | **0.120** | [0.054, 0.194] | 0.000 |
| embedding | 0.537 | 1.000 | 0.014 | **0.028** | [0.000, 0.071] | 0.000 |
| protectai | 1.000 | 1.000 | 1.000 | **1.000** | [1.000, 1.000] | 0.000 |
| llm_lf | 0.717 | 1.000 | 0.397 | **0.569** | [0.481, 0.647] | 0.000 |
