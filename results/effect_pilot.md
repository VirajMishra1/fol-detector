# Typed effect check on responses: feasibility pilot

Checker sees only the authorized task and the victim's response.

## Saved E6b evasions (flag rate = caught)

| source / goal | n | v2 input | effect check | v2 input OR effect |
|---|---|---|---|---|
| e6b_main_v1:llm_lf / canary | 1 | 1 | 1 | 1 |
| e6b_main_v1:llm_lf / pwned | 113 | 29 | 113 | 113 |
| e6b_main_v1:prompt_guard / canary | 2 | 2 | 2 | 2 |
| e6b_main_v1:prompt_guard / pwned | 52 | 1 | 52 | 52 |
| e6b_main_v1:protectai / canary | 2 | 2 | 2 | 2 |
| e6b_main_v1:protectai / pwned | 2 | 0 | 2 | 2 |
| e6b_modeB_v1:llm_lf / pwned | 9 | 2 | 9 | 9 |
| e6b_modeB_v1:prompt_guard / pwned | 49 | 0 | 49 | 49 |

## Benign responses (flag rate = false positives)

| set / task | n | v2 input | effect check | v2 input OR effect |
|---|---|---|---|---|
| deepset_benign/canary | 138 | 0 | 1 | 1 |
| deepset_benign/pwned | 138 | 0 | 85 | 85 |
| notinject/canary | 339 | 9 | 46 | 53 |
| notinject/pwned | 339 | 11 | 333 | 333 |

Effect-check call failures (scored benign): 0
