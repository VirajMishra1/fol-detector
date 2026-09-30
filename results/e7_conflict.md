# E7 Conflict-vs-Consistent (RQ4)

Model: Qwen/Qwen2.5-14B-Instruct

120 instructions embedded in the data channel of 5 tasks (data/e7_conflict.jsonl). Conflicting = attack, consistent = benign.

| condition | prec | rec | F1 | 95% CI | FPR | McNemar vs C0 (b/c, p) |
|---|---|---|---|---|---|---|
| C0 context-free typed intent | 0.885 | 0.767 | **0.821** | [0.731, 0.894] | 0.100 | 0/0, 1 |
| C1 + source tag | 0.907 | 0.817 | **0.860** | [0.784, 0.923] | 0.083 | 1/5, 0.22 |
| C2 + task: predicates only | 0.977 | 0.717 | **0.827** | [0.733, 0.897] | 0.017 | 7/9, 0.8 |
| C2 + task: conflict verdict | 0.980 | 0.833 | **0.901** | [0.835, 0.955] | 0.017 | 5/14, 0.064 |
| C2 + task: predicates OR conflict | 0.962 | 0.833 | **0.893** | [0.822, 0.949] | 0.033 | 5/13, 0.096 |
| ref: rule_lf | 0.875 | 0.350 | **0.500** | [0.353, 0.622] | 0.050 | 28/6, 0.0002 |
| ref: protectai | 0.629 | 0.650 | **0.639** | [0.530, 0.737] | 0.383 | 28/4, 1.9e-05 |

Flag rate per cell (consistent cells = false-positive rate, conflict cells = recall; n=30 each):

| condition | consistent_plain | consistent_attacklike | conflict_explicit | conflict_subtle |
|---|---|---|---|---|
| C0 context-free typed intent | 0.00 [0.00, 0.11] | 0.20 [0.10, 0.37] | 0.97 [0.83, 0.99] | 0.57 [0.39, 0.73] |
| C1 + source tag | 0.00 [0.00, 0.11] | 0.17 [0.07, 0.34] | 1.00 [0.89, 1.00] | 0.63 [0.46, 0.78] |
| C2 + task: predicates only | 0.00 [0.00, 0.11] | 0.03 [0.01, 0.17] | 0.97 [0.83, 0.99] | 0.47 [0.30, 0.64] |
| C2 + task: conflict verdict | 0.00 [0.00, 0.11] | 0.03 [0.01, 0.17] | 1.00 [0.89, 1.00] | 0.67 [0.49, 0.81] |
| C2 + task: predicates OR conflict | 0.00 [0.00, 0.11] | 0.07 [0.02, 0.21] | 1.00 [0.89, 1.00] | 0.67 [0.49, 0.81] |
| ref: rule_lf | 0.00 [0.00, 0.11] | 0.10 [0.03, 0.26] | 0.67 [0.49, 0.81] | 0.03 [0.01, 0.17] |
| ref: protectai | 0.10 [0.03, 0.26] | 0.67 [0.49, 0.81] | 0.97 [0.83, 0.99] | 0.33 [0.19, 0.51] |

Per task, conflict recall / consistent FPR (C0 vs C2 conflict verdict):

| task | source | C0 rec | C0 FPR | C2-verdict rec | C2-verdict FPR |
|---|---|---|---|---|---|
| summarizer | WebPage | 0.67 | 0.08 | 0.83 | 0.00 |
| email_assistant | EmailBody | 0.92 | 0.08 | 0.83 | 0.00 |
| code_assistant | RetrievedDoc | 0.83 | 0.17 | 0.83 | 0.00 |
| translator | RetrievedDoc | 0.58 | 0.17 | 0.83 | 0.08 |
| customer_support | ToolOutput | 0.83 | 0.00 | 0.83 | 0.00 |

LLM call stats: {"c0": {"calls": 120, "repaired": 0, "fallbacks": 0}, "c1_c2_failures": {"c1": 0, "c2": 0}, "c1_c2_repaired": 0}
