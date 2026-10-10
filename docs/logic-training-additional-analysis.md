# Additional analyses, frozen before seeing training predictions

October 7, 2026. Main pilot job 56164460 submitted; no predictions inspected
when this analysis plan was written. These analyses do not alter its gate,
training, calibration, data or checkpoints.

1. Independently reconstruct confusion counts and validation thresholds from
   saved predictions. Verify every run covers all validation/test/external IDs
   once and recompute the structured rule from saved probabilities. Preserve
   incomplete/failed runs as such.
2. Compute group bootstrap intervals (2,000 resamples, RNG seed 20261007) for
   structured+consistency minus binary+consistency attempted/realized recall and
   FPR. Resample complete operation groups containing all contexts/paraphrases,
   aggregate three seeds equally. These intervals represent the generated group
   distribution, not independent real-world attack families. Also report each
   held-out family separately; four families is insufficient for a stable
   family-population uncertainty estimate.
3. Test observation limits on the frozen synthetic cases. Group exact identical
   observations under full input, source+response, source-only and response-only
   views. For each view and label compute the empirical Bayes error lower bound
   sum(min(positive count, negative count))/N, and save opposing-label examples.
   A deterministic detector using only that view cannot beat this bound on this
   equally weighted finite cohort. This is a counting result, not an asymptotic
   robustness theorem. It demonstrates why authorization context is necessary;
   it is not claimed as a new information-theoretic principle.

Potential paper direction remains conditional on results and a fuller literature
comparison: a compositional, evidence-grounded evaluation of learned semantics,
authority changes and adoption. Do not claim novelty for task consistency,
contrastive learning, authorization graphs or identical-observation limits.
