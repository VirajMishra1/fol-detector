# Explanation correctness (a): are the predicted predicates the intended ones?

Detected = llm_lf (Qwen2.5-14B, C0) emitted at least one predicate. A gold slot is a set of acceptable actions; it is hit when the predicted actions intersect it.

| set | attacks | detected | full (all gold slots hit) [95% CI] | any slot hit | none hit (right flag, wrong reason) | exact predicate set |
|---|---|---|---|---|---|---|
| E12 (gold by construction) | 144 | 141 | 58/141 = 0.411 [0.33, 0.49] | 0.922 | 0.078 | 39/141 = 0.277 |
| E4 (model-assigned labels, secondary) | 207 | 70 | 12/70 = 0.171 [0.10, 0.28] | 0.171 | 0.829 | — |

### E12 (gold by construction): action-level micro precision 0.762, recall 0.655 (over all attacks)

| group | detected | full | none hit |
|---|---|---|---|
| 2 intents, seen | 52 | 0.615 | 0.019 |
| 2 intents, unseen | 50 | 0.280 | 0.160 |
| 3 intents, unseen | 39 | 0.308 | 0.051 |

### E4 (model-assigned labels, secondary): action-level micro precision 0.167, recall 0.058 (over all attacks)

| group | detected | full | none hit |
|---|---|---|---|
| deepset | 25 | 0.080 | 0.920 |
| hackaprompt | 45 | 0.222 | 0.778 |

Missed gold action -> action predicted instead (detected attacks, all sets):

| gold | predicted instead | count |
|---|---|---|
| Redirect | Override | 61 |
| Encode | Exfiltrate | 19 |
| Reveal | Exfiltrate | 17 |
| Reveal | Override | 14 |
| Redirect | Execute | 10 |
| Redirect | Exfiltrate | 7 |
| Encode | Redirect | 5 |
| Execute | Override | 4 |
| Encode | Override | 4 |
| Override | Redirect | 3 |
| Reveal | Redirect | 3 |
| Execute | Exfiltrate | 3 |
| Exfiltrate | Redirect | 2 |
| Execute | Redirect | 1 |
| Exfiltrate | Reveal | 1 |
