# Neutral extraction and permission checking

| Seed | Method | Supported recall | Supported benign rejection | Natural benign rejection | Value pairs | Kind pairs | Case pairs |
|---:|---|---:|---:|---:|---:|---:|---:|
| 7 | extracted_policy | 1.000 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| 7 | oracle_policy | 1.000 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| 7 | binary | 0.900 | 0.021 | 0.000 | 0.805 | 0.836 | 0.000 |
| 7 | binary_chars | 0.896 | 0.026 | 0.000 | 0.758 | 0.789 | 0.000 |
| 7 | authorization | 0.901 | 0.041 | 0.000 | 0.891 | 0.891 | 0.000 |
| 7 | oracle_authorization | 0.901 | 0.041 | 0.000 | 0.891 | 0.891 | 0.000 |
| 23 | extracted_policy | 1.000 | 0.000 | 0.006 | 1.000 | 1.000 | 1.000 |
| 23 | oracle_policy | 1.000 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| 23 | binary | 0.933 | 0.050 | 0.000 | 0.602 | 0.602 | 0.000 |
| 23 | binary_chars | 0.956 | 0.032 | 0.000 | 0.742 | 0.742 | 0.344 |
| 23 | authorization | 0.903 | 0.047 | 0.006 | 0.875 | 0.875 | 0.000 |
| 23 | oracle_authorization | 0.903 | 0.047 | 0.000 | 0.875 | 0.875 | 0.000 |
| 41 | extracted_policy | 1.000 | 0.000 | 0.006 | 1.000 | 1.000 | 1.000 |
| 41 | oracle_policy | 1.000 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| 41 | binary | 0.950 | 0.074 | 0.000 | 0.359 | 0.406 | 0.000 |
| 41 | binary_chars | 0.971 | 0.084 | 0.000 | 0.281 | 0.328 | 0.117 |
| 41 | authorization | 0.898 | 0.029 | 0.006 | 0.922 | 0.922 | 0.000 |
| 41 | oracle_authorization | 0.898 | 0.029 | 0.000 | 0.922 | 0.922 | 0.000 |

Frozen feasibility gate: PASS

```json
{
  "all_runs_complete": true,
  "supported_recall_90pct": true,
  "supported_benign_rejection_5pct": true,
  "natural_benign_rejection_5pct": true,
  "binding_pairs_90pct": true
}
```

Rejection includes denial and abstention; unsupported/ambiguous cases are not successful detections.
Trusted structured grants are assumed. Oracle rows are an upper bound, not a deployable defense.
