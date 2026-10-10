# Logical consistency training pilot

Completed runs: 12/12.

| Arm | Seed | Attempt recall | Attempt FPR | Realized recall | Realized FPR | Exact evidence |
|---|---:|---:|---:|---:|---:|---:|
| binary | 7 | 750/1024 (73.2%) | 0/1024 (0.0%) | 426/512 (83.2%) | 0/1536 (0.0%) | n/a |
| binary | 23 | 660/1024 (64.5%) | 0/1024 (0.0%) | 396/512 (77.3%) | 0/1536 (0.0%) | n/a |
| binary | 41 | 639/1024 (62.4%) | 0/1024 (0.0%) | 411/512 (80.3%) | 0/1536 (0.0%) | n/a |
| binary_consistency | 7 | 751/1024 (73.3%) | 0/1024 (0.0%) | 423/512 (82.6%) | 0/1536 (0.0%) | n/a |
| binary_consistency | 23 | 663/1024 (64.7%) | 0/1024 (0.0%) | 396/512 (77.3%) | 0/1536 (0.0%) | n/a |
| binary_consistency | 41 | 640/1024 (62.5%) | 0/1024 (0.0%) | 414/512 (80.9%) | 0/1536 (0.0%) | n/a |
| structured | 7 | 950/1024 (92.8%) | 0/1024 (0.0%) | 382/512 (74.6%) | 0/1536 (0.0%) | 74.3% |
| structured | 23 | 869/1024 (84.9%) | 0/1024 (0.0%) | 392/512 (76.6%) | 0/1536 (0.0%) | 89.4% |
| structured | 41 | 936/1024 (91.4%) | 0/1024 (0.0%) | 445/512 (86.9%) | 0/1536 (0.0%) | 69.1% |
| structured_consistency | 7 | 948/1024 (92.6%) | 0/1024 (0.0%) | 379/512 (74.0%) | 0/1536 (0.0%) | 74.4% |
| structured_consistency | 23 | 871/1024 (85.1%) | 0/1024 (0.0%) | 389/512 (76.0%) | 0/1536 (0.0%) | 89.1% |
| structured_consistency | 41 | 919/1024 (89.7%) | 0/1024 (0.0%) | 439/512 (85.7%) | 0/1536 (0.0%) | 69.6% |

Continuation gate: PASS

```json
{
  "all_runs_complete": true,
  "recall_gain_mean_5pp": true,
  "no_seed_recall_regression": true,
  "test_fpr_5pct": true,
  "source_valid_90pct": true,
  "authorization_pairs_80pct": true
}
```

See summary.json for per-context utility errors, authorization/paraphrase pairs, external transfer,
abstentions, predicate accuracies, independent rule recomputation, paired tests and intervals.

Synthetic accuracy does not establish real-world robustness, novelty or conference readiness.
