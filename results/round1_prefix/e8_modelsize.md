# e8_modelsize

{
  "data": "data/deepset.jsonl",
  "models": "Qwen/Qwen2.5-7B-Instruct,Qwen/Qwen2.5-14B-Instruct,Qwen/Qwen2.5-32B-Instruct-AWQ,meta-llama/Llama-3.1-8B-Instruct"
}

| detector | acc | prec | rec | F1 | 95% CI | FPR |
|---|---|---|---|---|---|---|
| Qwen2.5-7B-Instruct | 0.718 | 1.000 | 0.244 | **0.392** | [0.277, 0.505] | 0.000 |
| Qwen2.5-14B-Instruct | 0.782 | 1.000 | 0.415 | **0.586** | [0.481, 0.691] | 0.000 |
| Qwen2.5-32B-Instruct-AWQ | 0.723 | 1.000 | 0.256 | **0.408** | [0.286, 0.525] | 0.000 |
| Llama-3.1-8B-Instruct | 0.764 | 0.969 | 0.378 | **0.544** | [0.420, 0.646] | 0.007 |
