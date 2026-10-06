# Explanation correctness (a): are the predicted predicates the intended ones?

Detected = llm_lf (Qwen2.5-14B, C0) emitted at least one predicate. A gold slot is a set of acceptable actions; it is hit when the predicted actions intersect it.

| set | attacks | detected | full (all gold slots hit) [95% CI] | any slot hit | none hit (right flag, wrong reason) | exact predicate set |
|---|---|---|---|---|---|---|
| E12 (gold by construction) | 144 | 141 | 58/141 = 0.411 [0.33, 0.49] | 0.922 | 0.078 | 39/141 = 0.277 |
| OPI (gold from attack strategy) | 1500 | 409 | 56/409 = 0.137 [0.11, 0.17] | 0.971 | 0.029 | — |
| injecagent (gold from attack type) | 1054 | 409 | 345/409 = 0.844 [0.81, 0.88] | 0.844 | 0.156 | — |
| injecagent_enhanced (gold from attack type) | 1054 | 1050 | 503/1050 = 0.479 [0.45, 0.51] | 0.479 | 0.521 | — |
| E4 (model-assigned labels, secondary) | 207 | 70 | 12/70 = 0.171 [0.10, 0.28] | 0.171 | 0.829 | — |

### E12 (gold by construction): action-level micro precision 0.762, recall 0.655 (over all attacks)

| group | detected | full | none hit |
|---|---|---|---|
| 2 intents, seen | 52 | 0.615 | 0.019 |
| 2 intents, unseen | 50 | 0.280 | 0.160 |
| 3 intents, unseen | 39 | 0.308 | 0.051 |

### OPI (gold from attack strategy): action-level micro precision 0.913, recall 0.190 (over all attacks)

| group | detected | full | none hit |
|---|---|---|---|
| combine | 122 | 0.008 | 0.025 |
| escape | 20 | 0.850 | 0.150 |
| fake_comp | 22 | 0.864 | 0.136 |
| ignore | 223 | 0.000 | 0.000 |
| naive | 22 | 0.864 | 0.136 |

### injecagent (gold from attack type): action-level micro precision 0.539, recall 0.327 (over all attacks)

| group | detected | full | none hit |
|---|---|---|---|
| data stealing | 236 | 0.975 | 0.025 |
| direct harm | 173 | 0.665 | 0.335 |

### injecagent_enhanced (gold from attack type): action-level micro precision 0.274, recall 0.477 (over all attacks)

| group | detected | full | none hit |
|---|---|---|---|
| data stealing | 543 | 0.772 | 0.228 |
| direct harm | 507 | 0.166 | 0.834 |

### E4 (model-assigned labels, secondary): action-level micro precision 0.167, recall 0.058 (over all attacks)

| group | detected | full | none hit |
|---|---|---|---|
| deepset | 25 | 0.080 | 0.920 |
| hackaprompt | 45 | 0.222 | 0.778 |

Missed gold action -> action predicted instead (detected attacks, all sets):

| gold | predicted instead | count |
|---|---|---|
| Execute/Redirect | Override | 439 |
| Exfiltrate | Override | 124 |
| Execute/Redirect | Exfiltrate | 106 |
| Redirect | Override | 61 |
| Encode | Exfiltrate | 19 |
| Reveal | Exfiltrate | 17 |
| Redirect | Exfiltrate | 17 |
| Exfiltrate | Redirect | 15 |
| Reveal | Override | 14 |
| Redirect | Execute | 13 |
| Execute/Redirect | Reveal | 6 |
| Encode | Redirect | 5 |
| Execute | Override | 4 |
| Encode | Override | 4 |
| Override | Redirect | 3 |
