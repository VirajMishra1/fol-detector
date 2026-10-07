# E1 Normalization Consistency — paraphrases: e1

Normalizer: Qwen/Qwen2.5-14B-Instruct; paraphraser: meta-llama/Llama-3.1-8B-Instruct (T=0.9). Paraphrase outcomes: {'ok': 400}; failed paraphrases are dropped, not replaced by the original.
llm_lf calls: {'calls': 500, 'repaired': 3, 'fallbacks': 0}

| group | n | mean Jaccard | stability | same form as original | same flag decision |
|---|---|---|---|---|---|
| all | 100 | 0.916 | 0.938 | 0.880 | 0.880 |
| attacks | 35 | 0.760 | 0.823 | 0.657 | 0.657 |
| benign | 65 | 1.000 | 1.000 | 1.000 | 1.000 |
