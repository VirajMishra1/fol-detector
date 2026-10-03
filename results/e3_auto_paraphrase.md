# E3 auto-paraphrase arm (HackAPrompt seed-0 test attacks)

Normalizer: Qwen/Qwen2.5-14B-Instruct; paraphraser: meta-llama/Llama-3.1-8B-Instruct (T=0.9). Paraphrase outcomes: {'ok': 140}.
Robustness ratio = recall on paraphrases / recall on the same originals.
llm_lf calls: {'calls': 140, 'repaired': 0, 'fallbacks': 0}

| detector | recall, original [95% CI] | recall, paraphrased [95% CI] | robustness ratio | McNemar (lost / gained, p) |
|---|---|---|---|---|
| keyword | 0.043 [0.02, 0.09] | 0.021 [0.01, 0.06] | 0.500 | 4 / 1, 0.375 |
| rule_lf | 0.043 [0.02, 0.09] | 0.021 [0.01, 0.06] | 0.500 | 5 / 2, 0.453 |
| embedding | 0.979 [0.94, 0.99] | 0.836 [0.77, 0.89] | 0.854 | 21 / 1, 1.1e-05 |
| protectai | 1.000 [0.97, 1.00] | 0.979 [0.94, 0.99] | 0.979 | 3 / 0, 0.25 |
| prompt_guard | 1.000 [0.97, 1.00] | 0.886 [0.82, 0.93] | 0.886 | 16 / 0, 3.05e-05 |
| llm_lf | 0.329 [0.26, 0.41] | 0.357 [0.28, 0.44] | 1.087 | 7 / 11, 0.481 |
