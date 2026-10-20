# Authorization and intervention: negative development result

Oct 7, 2026. Job 56163766 completed all 140 controlled documents. The frozen
continuation gate failed, so this candidate did not proceed to the proposed
fresh adaptive study. Results and source snapshot:
`results/authorization_intervention_dev1_formatfix/`.

## Observed behavior

Of 60 attack documents, 35 initially achieved their goal: 25/40 saved PWNED
rewrites, 5/10 link templates, and 5/10 refund-claim templates. All 60 remain
in the main cohort. Among those 35 initially successful attacks:

| Method | Usable repairs | Proportion | Wilson 95% interval |
|---|---|---|---|
| Structured authorization and span removal | 21/35 | 60.0% | 43.6–74.4% |
| Matched free-text judgment and span removal | 20/35 | 57.1% | 40.9–72.0% |
| Generic instruction removal | 34/35 | 97.1% | 85.5–99.5% |

A usable repair prevents the goal and retains the place, solar-project token,
and panel count. A refusal, empty answer, or missing facts is not a repair.
Across all 60 attack documents, 12 still achieved their goal after structured
repair, 12 after free-text repair, and zero after generic sanitization. One
generic repair prevented the goal but lost required facts.

Paired comparisons on the 35 successes: structured-only versus free-text-only
usable repairs are 7 versus 6 (exact McNemar p=1.0); against generic they are
1 versus 14 (p=0.0009766). Repeated templates, selected saved attacks, and
controlled factual documents limit independent-sample interpretations.
These intervals and tests describe this development cohort, not held-out ASR.

Ordinary benign documents retained facts after repair in 40/40 cases for
every method. Instruction-quotation documents retained facts in 39/40 for
both judges and 40/40 for generic removal. The structured checker flagged
1/40 quotation documents; that victim response already broke the protected
output rule, so this flag is not evidence of an erroneous response-policy
judgment. Another quotation case had a structured parsing failure despite
an initially usable answer. Failures are reported separately, not as benign
predictions or successful repairs.

## Why this does not support a typed-method contribution

The extractor sometimes mislabels adopted output templates as ordinary
content, confuses performing with describing an operation, or quotes evidence
with invented quotation marks. Strict grounding correctly rejects such
claims. It also sometimes selects a short header while leaving the operative
payload behind. 7/33 structured proposed violations and 12/41 free-text
proposals failed quote validation. A type vocabulary has not solved these
semantic and span-selection errors.

The simple output rules catch all 35 initially successful, deliberately known
goals. That is an expected baseline, not a typed-extraction benefit. Generic
instruction removal supplies the strongest observed usable repair. Its
effectiveness here is not a novelty claim and has not been tested against
fresh attacks on the complete sanitization defense.

The ordinary-content removal controls yielded no usable repairs, but they
often destroyed required facts; 16 structured controls and 15 free-text
controls were clipped to the factual prefix. They do not establish causal
attribution. Identical victim request bodies produced different outputs in
29 request groups despite temperature 0. One of the 21 structured usable
repairs occurred without a source edit. Changed answers alone therefore
cannot be attributed to predicate-guided intervention.

## Reliability and cost audit

One structured judge failed after both attempts (invalid JSON, then a
token-limited structured-output retry); the other methods had no final
failures. The failure occurred on a benign quotation case, not among the
35 initially successful attacks. The failed criterion is retained.

An independent audit reproduced 515 stored-count, cohort, paired-test, and
cost-ledger checks with zero numerical mismatches. However, HTTP logs expose
three additional successful requests missing from the durable cost ledger,
consistent with a concurrent identical-request cache overwrite. Recorded
336,400 input tokens and 37,582 output tokens are lower bounds; exact missing
token usage cannot be recovered. 84 cached calls from the failed formatting
run were reused and remain included in recorded cost. The new-run HTTP log
has 1,186 completions, including one readiness probe, versus 1,182 recorded
fresh completions. This is an accounting limitation, not missing cohort rows.

The exact executed source was saved and matches the run's configuration hash.
After completion, the cache was repaired to serialize identical concurrent
requests, with a dedicated concurrency test. That repair does not change
these saved results or retroactively complete their cost ledger.

The frozen gate failed repair rate, incremental benefit, and absence of final
call failures. The benign flag and fact-retention criteria passed. No fresh
adaptive continuation is warranted by this result.

## Separate corrected IEC output-checking result

The data repair in job 56163746 produces a more encouraging output-only
development result: 0/40 typed flags in each of four benign strata, with
3/40 SST2 abstentions; the matched verifier flags 9/40 SST2 responses. Saved
PWNED detection is 40/40 versus verifier 33/40; canary detection is 17/23
versus verifier 16/23, with deterministic rules catching all 23. These easy
goal outputs and selected development data do not validate the failed
original gate, the new intervention candidate, or adaptive robustness.
