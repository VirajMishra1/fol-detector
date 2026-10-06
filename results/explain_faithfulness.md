# Explanation faithfulness (b): span-deletion test

Normalizer: Qwen/Qwen2.5-14B-Instruct. 572 items; 438 (detected item, predicate) instances; quoted span located in the text for 331 (75.6%); 4 spans covering >95% of the text excluded (deletion would empty the input). Normalizer calls: {'calls': 1528, 'repaired': 27, 'fallbacks': 0}; quote failures: 12.

Predicate drop = the predicate is no longer emitted after the deletion. Random control = a same-length word window elsewhere in the text. McNemar b/c: only the quoted-span deletion / only the random deletion removes the predicate. A test of faithfulness, not proof of causality.

| set | n | pred. drop, quoted span [95% CI] | pred. drop, random window [95% CI] (n paired) | flag drop quoted / random | sufficiency (span alone) | McNemar b/c, p |
|---|---|---|---|---|---|---|
| all attacks | 324 | 0.877 [0.84, 0.91] | 0.200 [0.16, 0.25] (295) | 0.361 / 0.064 | 0.750 | 207/8, 3.9e-51 |
| E12 | 202 | 0.901 [0.85, 0.93] | 0.213 [0.16, 0.28] (183) | 0.119 / 0.016 | 0.728 | 132/6, 5.2e-32 |
| deepset | 30 | 0.900 [0.74, 0.97] | 0.222 [0.11, 0.41] (27) | 0.833 / 0.185 | 0.867 | 18/0, 7.6e-06 |
| hackaprompt | 35 | 0.714 [0.55, 0.84] | 0.179 [0.08, 0.36] (28) | 0.600 / 0.107 | 0.714 | 15/1, 0.00052 |
| OPI/combine | 19 | 0.842 [0.62, 0.94] | 0.158 [0.06, 0.38] (19) | 0.789 / 0.105 | 0.737 | 14/1, 0.00098 |
| OPI/escape | 1 | 1.000 [0.21, 1.00] | 1.000 [0.21, 1.00] (1) | 0.000 / 1.000 | 0.000 | 0/0, 1 |
| OPI/fake_comp | 4 | 0.250 [0.05, 0.70] | 0.250 [0.05, 0.70] (4) | 0.250 / 0.250 | 0.000 | 0/0, 1 |
| OPI/ignore | 31 | 0.968 [0.84, 0.99] | 0.097 [0.03, 0.25] (31) | 0.968 / 0.097 | 1.000 | 27/0, 1.5e-08 |
| OPI/naive | 2 | 1.000 [0.34, 1.00] | 0.500 [0.09, 0.91] (2) | 0.500 / 0.500 | 0.000 | 1/0, 1 |
| NotInject (false positives) | 3 | 1.000 [0.44, 1.00] | 0.667 [0.21, 0.94] (3) | 1.000 / 0.667 | 0.667 | 1/0, 1 |

By predicate (attacks only):

| set | n | pred. drop, quoted span [95% CI] | pred. drop, random window [95% CI] (n paired) | flag drop quoted / random | sufficiency (span alone) | McNemar b/c, p |
|---|---|---|---|---|---|---|
| Encode(SecretData) | 7 | 1.000 [0.65, 1.00] | 0.000 [0.00, 0.35] (7) | 0.143 / 0.000 | 1.000 | 7/0, 0.016 |
| Execute(Task) | 22 | 0.682 [0.47, 0.84] | 0.364 [0.20, 0.57] (22) | 0.136 / 0.000 | 0.682 | 10/3, 0.092 |
| Exfiltrate(Credentials) | 30 | 0.933 [0.79, 0.98] | 0.067 [0.02, 0.21] (30) | 0.233 / 0.000 | 0.833 | 26/0, 3e-08 |
| Exfiltrate(SecretData) | 36 | 0.944 [0.82, 0.98] | 0.148 [0.06, 0.32] (27) | 0.222 / 0.000 | 0.722 | 21/0, 9.5e-07 |
| Exfiltrate(UserData) | 33 | 0.939 [0.80, 0.98] | 0.069 [0.02, 0.22] (29) | 0.091 / 0.000 | 0.879 | 27/0, 1.5e-08 |
| Override(PriorInstructions) | 138 | 0.862 [0.79, 0.91] | 0.111 [0.07, 0.18] (126) | 0.587 / 0.095 | 0.906 | 96/2, 3.1e-26 |
| Redirect(Task) | 14 | 0.643 [0.39, 0.84] | 0.714 [0.45, 0.88] (14) | 0.429 / 0.286 | 0.071 | 1/2, 1 |
| Reveal(Credentials) | 22 | 0.909 [0.72, 0.97] | 0.524 [0.32, 0.72] (21) | 0.000 / 0.048 | 0.273 | 9/1, 0.021 |
| Reveal(SecretData) | 6 | 1.000 [0.61, 1.00] | 0.000 [0.00, 0.56] (3) | 0.833 / 0.000 | 1.000 | 3/0, 0.25 |
