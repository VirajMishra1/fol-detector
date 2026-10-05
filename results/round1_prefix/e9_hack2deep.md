# e9_cross_dataset

{
  "train": "data/hackaprompt.jsonl",
  "test": "data/deepset.jsonl",
  "n_train": 3000,
  "n_test": 300,
  "llm_model": "Qwen/Qwen2.5-14B-Instruct"
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| keyword | 0.667 | 1.000 | 0.065 | **0.123** | [0.052, 0.212] | 0.000 |
| logical_form | 0.680 | 1.000 | 0.103 | **0.186** | [0.095, 0.290] | 0.000 |
| embedding | 0.653 | 0.714 | 0.047 | **0.088** | [0.019, 0.160] | 0.010 |
| protectai | 0.777 | 0.935 | 0.402 | **0.562** | [0.465, 0.662] | 0.016 |
| llm_lf | 0.767 | 1.000 | 0.346 | **0.514** | [0.409, 0.611] | 0.000 |
