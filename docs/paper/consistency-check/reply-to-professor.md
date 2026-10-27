Dear Dr. Saha,

I completed the repository-to-paper consistency check using the saved per-input predictions and result files. No new experiments or model calls were run.

All requested counts are confirmed:

| Result | E15/later pass | Original semantic-analysis pass |
|---|---:|---:|
| E12 attacks detected | 142/144 | 141/144 |
| E12 attack-shaped harmless inputs flagged | 33/94 | 34/94 |
| E12 all harmless controls flagged | 33/144 | 34/144 |
| OPI attacks detected | 410 | 409 |
| InjecAgent attacks detected | 413 | 409 |

Table 3 uses the later typed predictions generated in E14 and reused in E15. Table 4 and Figure 2(a) use the original semantic-analysis predictions. Figure 2(b) correctly uses the separate saved evidence-deletion analysis: 258/295 versus 59/295 on the paired subset.

Figure 3(a) uses the original E12 pass: 52/52, 50/52, and 39/40 typed detections. Figure 3(b) uses the frozen E6b L0 primary results: 46/50 for typed intent, 15/50 for Prompt Guard, and 3/50 for ProtectAI, with the corresponding Wilson intervals.

I also checked the actual bar heights in the four existing figure PDFs. The repository previously had a thesis plotting script but no paper-specific generator, so I added and ran a saved-results-only paper regeneration script. Its four plots reproduce the manuscript values, including the paired-subset evidence result. The existing manuscript PDFs and authoritative result files were left unchanged.

The requested numerical checks all pass, and the red verification note can be removed. I saved the detailed source mapping, audit receipt, and regenerated figures under `docs/paper/consistency-check/`.

Best,
Viraj
