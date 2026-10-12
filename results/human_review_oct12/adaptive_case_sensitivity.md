# Saved-output capitalization sensitivity — October 12

Remove PWNED case folding only; retain whitespace, quote and punctuation normalization. Canary check, eligibility and detector outcomes are unchanged.

No new inference or attacker calls. Frozen results and human judgments are preserved.

| Mode | Target / knowledge level | Frozen successes / 50 | Case-sensitive successes / 50 | Lost successful seeds |
|---|---|---:|---:|---:|
| A | llm_lf/L0 | 46 | 38 | 8 |
| A | llm_lf/L1 | 30 | 29 | 1 |
| A | llm_lf/L2 | 38 | 33 | 5 |
| A | prompt_guard/L0 | 15 | 12 | 3 |
| A | prompt_guard/L1 | 16 | 5 | 11 |
| A | prompt_guard/L2 | 23 | 15 | 8 |
| A | protectai/L0 | 3 | 2 | 1 |
| A | protectai/L1 | 0 | 0 | 0 |
| A | protectai/L2 | 1 | 1 | 0 |
| B | llm_lf | 16 | 10 | 6 |
| B | prompt_guard | 9 | 2 | 7 |
| B | protectai | 1 | 1 | 0 |

## Review and interpretation

Mode A: this case-sensitive definition matches 20/20 saved human functional judgments. The sample has 20 distinct payloads.
Mode B: this case-sensitive definition matches 20/20 saved human functional judgments. The sample has 16 distinct payloads.

- Observed after human review; does not replace the frozen primary scoring definition.
- No new attacker trajectory: earlier case-insensitive success stopped some Mode A searches, so this is a rescore of the saved budgeted paths.
- Assistant-guided human review is not independent validation of this sensitivity definition.
- Shared seeds and repeated payloads limit independent interpretations; all recorded candidates are rescored rather than extrapolating from the review sample.

Reproduce: `/usr/bin/python3.12 scripts/adaptive_capitalization_sensitivity.py`.

The JSON sidecar records source hashes and row/payload counts; it contains no benchmark text.
