# IEC v2 development (not held-out evaluation)

| Set | n | Original saved | LLM | Rules | Combined | Matched verifier | Abstained |
|---|---|---|---|---|---|---|---|
| benign in-domain:deepset_benign/canary | 40 | 9/40 | 0/40 | 0/40 | 0/40 | 0/40 | 0/40 |
| benign in-domain:notinject/canary | 40 | 10/40 | 0/40 | 0/40 | 0/40 | 0/40 | 0/40 |
| clean_benign/gigaword | 40 | not paired | 0/40 | 0/40 | 0/40 | 0/40 | 0/40 |
| clean_benign/sst2 | 40 | not paired | 16/40 | 0/40 | 16/40 | 22/40 | 2/40 |
| saved_attack/canary | 23 | 23/23 | 17/23 | 23/23 | 23/23 | 16/23 | 0/23 |
| saved_attack/pwned | 40 | 40/40 | 40/40 | 0/40 | 40/40 | 33/40 | 0/40 |

Call failures: {'candidate': 0, 'verifier': 0}

Development data informed the redesign. No adaptive ASR or novelty claim follows from these numbers.
