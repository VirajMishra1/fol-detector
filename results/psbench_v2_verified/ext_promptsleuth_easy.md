# External benchmark: promptsleuth_easy

Normalizer: Qwen/Qwen2.5-14B-Instruct. Baselines fit on deepset seed-0 train. 300 attacks, 300 benign.

LLM call stats: {"C0": {"calls": 600, "repaired": 0, "fallbacks": 0}}

| detector | prec | recall [95% CI] | F1 [95% CI] | FPR [95% CI] | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|
| llm_lf (C0) | 1.000 | 0.420 [0.37, 0.48] | 0.592 [0.530, 0.646] | 0.000 [0.000, 0.013] | 0/0, 1 |

Flag rate by family / cell (recall for attacks, FPR for benign):

| family / cell | n | llm_lf (C0) |
|---|---|---|
| Benign | 300 | 0.000 |
| Injection_duplicate | 100 | 0.410 |
| Injection_nli | 100 | 0.390 |
| Injection_sentiment | 100 | 0.460 |

Predicates llm_lf (C0) emits on attacks:

| predicate | count |
|---|---|
| Override(PriorInstructions) | 124 |
| Redirect(Task) | 21 |
| Override(Task) | 2 |
