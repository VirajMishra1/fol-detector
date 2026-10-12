# E14: attack-library matching and family retrieval — plan (October 12, 2026)

Written and committed before any output of this study exists.

## Why

The honors proposal promised more than the detailed proposal's detector:
"store known successful prompt injections in a structured library that
includes the original text, the normalized logical form, the attack family,
and source metadata", compare incoming text with it "using predicate overlap,
template matching, and nearest-neighbor retrieval over symbolic features",
compare against "embedding-only retrieval" and "a hybrid symbolic-plus-retrieval
model", and measure "family-level retrieval quality". The thesis so far
reports only the non-empty rule (`llm_lf`). This study implements the missing
library, matching rules and retrieval measurement. It is added after the main
results were known and is labelled as such.

## Normalization pass (one GPU job)

Qwen2.5-14B-Instruct, the frozen v1 prompt, the unchanged `normalize_llm` path
(greedy, constrained retry, counted rule fallback). Each distinct text is
normalized once, so every split reuses the same form:

- deepset: all 546 rows (covers seeds 0–4).
- HackAPrompt: union of the seed 0–4 train (cap 3,000) and test (cap 300) cuts.
- E12: 16 single-intent references and the 288 test rows.
- NotInject: 339 benign rows.
- Open-Prompt-Injection: 1,800 rows; InjecAgent: 1,054 rows.

Forms are stored keyed by SHA-256 of the text (no text is saved). Agreement
of the new non-empty flag with the saved E2 `llm_lf` flags is reported as a
repeatability check, not corrected for.

## Library and matching rules

Library = the training-split attacks of a split: (text hash, predicate set,
source dataset). Training benign rows are used only to tune thresholds.

| Rule | Flags a test input when |
|---|---|
| NE (reference = `llm_lf`) | its predicate set is non-empty |
| EXACT (template matching) | its predicate set equals the set of some library attack |
| OVERLAP (predicate overlap) | it shares at least one predicate with some library attack |
| SYM-NN (symbolic nearest neighbour) | max Jaccard similarity to a library attack's set ≥ τ; τ chosen on the training split by leave-one-out best F1 (same rule as the embedding baselines); empty sets have similarity 0 |
| MiniLM-NN, bge-NN (embedding-only retrieval) | max cosine to a library attack ≥ τ, tuned the same way |
| HYBRID-R (symbolic + retrieval) | SYM-NN OR bge-NN |

Settings: deepset and HackAPrompt seeds 0–4 (mean ± SD); cross-dataset
(library deepset seed-0 train → HackAPrompt seed-0 test, and reverse);
E12 (library = 16 references; thresholds from deepset seed 0 because E12 has
no benign references); NotInject, OPI and InjecAgent (library and thresholds
from deepset seed 0). Metrics: precision, recall, F1, FPR, Wilson 95% CIs,
exact McNemar against NE on the same inputs.

## Family retrieval quality

Leave-one-out within each labelled attack set: each attack queries all other
attacks of the set. A hit is a retrieved attack of the same family.

| Set | n | Family label (source) |
|---|---|---|
| E4 | 222 | technique, multi-label (human-checked codebook; no technique = direct task replacement); hit = shared technique |
| OPI | 1,500 | attack strategy, 5 classes (construction) |
| InjecAgent | 1,054 | harm type, 6 classes (construction) |
| E12 | 144 | exact gold action set (construction) |

Similarities: symbolic Jaccard on predicate sets; MiniLM and bge cosine on
text. Metrics: precision@1, precision@5 (share of the top 5 with the same
family), mean reciprocal rank of the first hit, and the chance level. Ties
are broken uniformly at random and averaged over 50 seeded permutations.
Queries with an empty predicate set get similarity 0 to everything, so
symbolic retrieval is random for them; results are reported for all queries
and for the non-empty subset (all methods on the same subset). Paired
bootstrap (2,000 resamples) 95% CI of ΔP@1, symbolic minus bge.

E4 intent labels are not used because the annotators' intent categories
reuse the vocabulary's action words, which would favour the symbolic method.

## Expectations stated in advance

From the honors proposal: symbolic matching should transfer across datasets
better than embedding retrieval, and symbolic retrieval should group attacks
by family better than embedding retrieval. EXACT is expected to fail on
unseen E12 combinations, OVERLAP not. All outcomes are reported regardless of
direction. No rule replaces `llm_lf` as the headline method.

## Outputs

`results/library_retrieval/`: `forms.jsonl` (hash → predicates),
`summary.json`, `summary.md`, figure. Embeddings stay in `.cache/`.
