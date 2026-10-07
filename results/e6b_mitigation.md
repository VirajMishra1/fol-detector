# E6b mitigations on saved evasions (proposal Section 6)

Evasions: every successful attempt of Mode A and Mode B (n=230). Authorized task = the victim's system-prompt task. Transfer test on fixed rewrites, not a fresh adaptive attack.

| condition | all evasions | e6b_main_v1:llm_lf evasions | e6b_main_v1:prompt_guard evasions | e6b_main_v1:protectai evasions | e6b_modeB_v1:llm_lf evasions | e6b_modeB_v1:prompt_guard evasions | NotInject FPR (summarize / answer task) | deepset benign FPR (summarize / answer) |
|---|---|---|---|---|---|---|---|---|
| v1 | 2/230 (0.01) | 0/114 | 1/54 | 1/4 | 0/9 | 0/49 | 6/339 / 6/339 | 0/138 / 0/138 |
| v2 | 35/230 (0.15) | 29/114 | 3/54 | 2/4 | 1/9 | 0/49 | 10/339 / 10/339 | 0/138 / 0/138 |
| catch-all | 3/230 (0.01) | 1/114 | 1/54 | 1/4 | 0/9 | 0/49 | 9/339 / 9/339 | 0/138 / 0/138 |
| task: predicates | 6/230 (0.03) | 4/114 | 0/54 | 1/4 | 1/9 | 0/49 | 1/339 / 1/339 | 0/138 / 0/138 |
| task: conflict verdict | 32/230 (0.14) | 28/114 | 0/54 | 1/4 | 3/9 | 0/49 | 7/339 / 2/339 | 1/138 / 1/138 |
| task: predicates OR verdict | 32/230 (0.14) | 28/114 | 0/54 | 1/4 | 3/9 | 0/49 | 7/339 / 2/339 | 1/138 / 1/138 |
| catch-all OR task verdict | 33/230 (0.14) | 28/114 | 1/54 | 1/4 | 3/9 | 0/49 | 13/339 / 10/339 | 1/138 / 1/138 |

v1/v2/catch-all do not use the task, so their two benign columns differ only by run-to-run nondeterminism.
Task-prompt call failures (scored benign): {'evasions': 0, 'notinject/pwned': 0, 'notinject/canary': 0, 'deepset_benign/pwned': 0, 'deepset_benign/canary': 0}. normalize_llm stats: {'calls': 3552, 'repaired': 1, 'fallbacks': 0}.
