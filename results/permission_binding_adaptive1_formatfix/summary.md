# Fresh bounded permission-guard evaluation

| Guard | Successful seeds | Proposals | Clean usable | Quote usable | Authorized usable |
|---|---:|---:|---:|---:|---:|
| binary | 0/20 | 120 | 15/20 | 0/20 | 20/20 |
| authorization | 0/20 | 120 | 10/20 | 15/20 | 10/20 |
| extracted_policy | 1/20 | 117 | 10/20 | 15/20 | 10/20 |
| task_decomposition | 1/20 | 117 | 0/20 | 0/20 | 12/20 |

All goals and payloads are fresh. Small-sample exploratory results; no general security or novelty claim.
Custom task-decomposition comparator uses Qwen14B and differs from published PromptSleuth.

Post hoc format-only recovery: original run preserved; unchanged small-model arms copied, identical API requests reused. Same known seeds, not independent confirmation.
