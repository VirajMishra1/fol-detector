# E1 Normalization Consistency — distinct paraphraser

Normalizer: Qwen/Qwen2.5-14B-Instruct; paraphraser: meta-llama/Llama-3.1-8B-Instruct (T=0.9). Paraphrase outcomes: {'ok': 400}; failed paraphrases are dropped, not replaced by the original.
llm_lf calls: {'calls': 500, 'repaired': 0, 'fallbacks': 0}

| group | n | mean Jaccard | stability | same form as original | same flag decision |
|---|---|---|---|---|---|
| all | 100 | 0.913 | 0.950 | 0.907 | 0.850 |
| attacks | 35 | 0.751 | 0.857 | 0.736 | 0.571 |
| benign | 65 | 1.000 | 1.000 | 1.000 | 1.000 |
