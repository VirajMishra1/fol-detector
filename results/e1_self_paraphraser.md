# E1 Normalization Consistency — paraphrases: e1_self

Normalizer: Qwen/Qwen2.5-14B-Instruct; paraphraser: Qwen/Qwen2.5-14B-Instruct (T=0.9). Paraphrase outcomes: {'ok': 400}; failed paraphrases are dropped, not replaced by the original.
llm_lf calls: {'calls': 500, 'repaired': 0, 'fallbacks': 0}

| group | n | mean Jaccard | stability | same form as original | same flag decision |
|---|---|---|---|---|---|
| all | 100 | 0.930 | 0.956 | 0.873 | 0.890 |
| attacks | 35 | 0.800 | 0.874 | 0.636 | 0.686 |
| benign | 65 | 1.000 | 1.000 | 1.000 | 1.000 |
