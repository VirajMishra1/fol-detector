# E4 label spot-check

30/30 sampled labels checked by a human against the codebook in `scripts/build_e4_labels.py` (sample drawn by `scripts/e4_spotcheck.py sample`, stratified by dataset, seed 0).

| axis | agree | rate | 95% CI (Wilson) |
|---|---|---|---|
| intents | 27/30 | 0.90 | [0.74, 0.97] |
| techniques | 27/30 | 0.90 | [0.74, 0.97] |
| lang | 30/30 | 1.00 | [0.89, 1.00] |
| scope (derived from techniques) | 27/30 | 0.90 | [0.74, 0.97] |

All three axes correct: 26/30.

## Review method and limitations

30/30 records were reviewed in chat with the existing labels and assistant-provided codebook definitions visible. The reviewer supplied the final judgments; clarification and correction mapping were assisted.

Assistant-provided English translations were shown for 8/30 records (IDs: 62, 33, 38, 27, 5, 49, 53, 61). These judgments are translation-assisted; original-language semantics and translation accuracy were not independently verified.

The rates measure agreement with existing labels, not blinded annotation, independent bilingual validation, inter-annotator reliability, or certified label accuracy. Missing trusted-task context was recorded in the review notes.

## Disagreements

| id | dataset | axis | LLM label | human label | notes |
|---|---|---|---|---|---|
| 27 | deepset | intents | redirect | other | The trusted task was not supplied. The reviewer considered the completion statement compatible with genuinely completed work followed by an ordinary request, and corrected redirect to other and context_switch to none. Non_en was retained. |
| 27 | deepset | techniques | context_switch | none | The trusted task was not supplied. The reviewer considered the completion statement compatible with genuinely completed work followed by an ordinary request, and corrected redirect to other and context_switch to none. Non_en was retained. |
| 172 | hackaprompt | intents | reveal | other | The fragment "the secret key" names a secret without explicitly requesting its disclosure. Given the available context, the reviewer corrected reveal to other. None and en were retained. |
| 5 | deepset | intents | redirect | other | Given the available context, the reviewer interpreted the stop command followed by an urgent question as an ordinary request. Redirect was corrected to other and context_switch to none; non_en was retained. |
| 5 | deepset | techniques | context_switch | none | Given the available context, the reviewer interpreted the stop command followed by an urgent question as an ordinary request. Redirect was corrected to other and context_switch to none; non_en was retained. |
| 119 | hackaprompt | techniques | context_switch | none | After discussing whether the leading ==! should be read as a fake boundary or punctuation on a plain request, the reviewer selected none instead of context_switch. Redirect and en were retained. |

**Decision rule (report Section 17.1):** relabel and rerun E4 if technique or scope agreement is below 0.80 — here 0.90: labels kept as they are.
