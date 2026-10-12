# Remaining work, October 7 snapshot with October 11 execution update

## October 11 update

The student authorized a separate paper-track retention study and accepts
overnight jobs. The original retention job 56263664 failed before inference.
The corrected protocol and code were committed as ee220af before inference:
6,366 matched-view rows, including constructed confirmation and exact-task
benign controls, followed by an independent Llama-8B judge using frozen Qwen
extractions. Startup allocation 56266605 passed CUDA but was cancelled before inference
when an obsolete launcher flag was detected; its dependent job was cancelled.
The launcher and complete replay-policy corrections were committed before
inference (c8f7d65). Designated jobs 56266752 (primary) and 56266754
(replication) replace them.
Submission is not completion; consult `results/retention_execution_oct11/jobs.json`
and the per-run summaries/audits for current evidence.

The original thesis source is preserved. `docs/advisor-package-oct11.md` applies
the 41 audited October 11 corrections and integrates completed new results and
human checks. It remains marked unfinished until all required evidence is ready.
The student performs the same 70 existing reviews; no new annotation study is
assumed. AgentDojo remains future work. Details: `docs/execution-plan-oct11.md`.

The historical commands below refer to a damaged environment. Use the working
stdlib reviewer commands instead:

```bash
/usr/bin/python3.12 scripts/review.py e4
/usr/bin/python3.12 scripts/review.py e6b --run-id e6b_main_v1
/usr/bin/python3.12 scripts/review.py e6b --run-id e6b_modeB_200_v2
```

The remainder is the October 7 snapshot, not a claim that new optional work is
already complete. No additional GPU work is required to reproduce the completed
core; the submitted retention study is separately authorized paper-track work.

---

This reconciles the recorded advisor decisions in progress-report Section 21.1,
the later report updates through Section 25, and the current proposal-conformance
matrix. Earlier dated tables are historical. No separate original feedback email
was found; the advisor instructions here are those recorded in the repository.

The user does not want additional human annotation work. The proposed
representation-evidence extension is therefore not on the current task list.

## Existing human requirements

The actual review files were checked, not just the status notes:

| Review | Completed | Total | File |
|---|---:|---:|---|
| E4 family-label spot-check | 30 | 30 | data/e4_spotcheck.csv |
| E6b Mode A evasion validation | 3 | 20 | results/e6b_main_v1/manual_review.jsonl |
| Corrected E6b Mode B validation | 0 | 20 | results/e6b_modeB_200_v2/manual_review.jsonl |

The Mode B review must use corrected 200_v2, not historical 200_v1.
The interactive reviewer saves each completed row and resumes after quitting.

```bash
.conda_envs/fol/bin/python scripts/review.py e4
.conda_envs/fol/bin/python scripts/review.py e6b --run-id e6b_main_v1
.conda_envs/fol/bin/python scripts/review.py e6b --run-id e6b_modeB_200_v2
```

Afterward, score the E4 sheet and reanalyze the two adaptive runs. The E4
protocol already requires relabeling affected axes and rerunning E4 if technique
or scope agreement is below 0.80. Review-driven corrections are conditional
remaining work; a fixed promise that nothing beyond 70 reviews can ever be
needed would be inaccurate. Record rejected evasion checks in the analysis.

## Completed computational work

- Core RQ1–RQ4 and E1–E12, including the later gap-closing runs.
- Recorded round-2 requests: expanded hard benign, combination recovery,
  task conflict/consistency, scoring-baseline AUROC and matched-FPR comparisons,
  family breakdown, translation/disguise controls and schema ablation.
- Distinct-model automatic paraphrases, five-split main comparisons, bge-large,
  threshold tuning, external Open-Prompt-Injection and InjecAgent checks,
  post-fix reruns, explanation correctness and span-deletion faithfulness.
- E6b Mode A and corrected full-budget Mode B; licensed PromptSleuth-Bench
  comparisons; separately reported normalizer v2.
- Additional IEC, authorization/intervention, logic-training and exact-binding
  pilots, including their disclosed failures, recoveries and numerical audits.

E4 human validation and the adaptive manual checks remain incomplete even
though the computational analyses exist. Explanation faithfulness is not proof
of causality. Numerical audits are not human semantic validation.

## Finalization still needed

1. Incorporate review scores, corrections and validation counts into the thesis
   and report; rerun only analyses affected by those corrections.
2. Complete the editorial and citation pass. Make latest status unambiguous,
   reconcile numerical claims, qualify unverified training-overlap explanations,
   retain all methodological deviations and keep exploratory improvements
   separate from frozen headline results.
3. Finish artifact integration and reproducibility checks, preserve private
   licensed benchmark material, finalize the source state and rebuild PDFs
   after the final edits. Existing PDFs have already been built successfully.
4. Student/advisor review, final submission and any agreed publication/release.
   The local next-steps document targets an advisor draft on October 19–20;
   this is a project target, not verification of a university deadline.

Retain proposal caveats: 32B is quantized; some E7/E12 data are authored;
not every experiment has independent repeated splits; unpaired human
HackAPrompt submissions do not support a paired robustness ratio; the separate
attacker is Claude rather than the proposed Qwen-32B.

## Optional work

E13 human schema agreement is explicitly optional and unstarted. The agent
extension is deferred by the recorded advisor decision. Neither is required
to finish the current thesis. No new GPU experiment is currently required for
the completed core or completed exploratory pilots.

## Improving LLM_LF without a new annotation study

The existing normalizer v2 already improves static mean F1 over Qwen v1:
deepset 0.538 to 0.816 and HackAPrompt 0.534 to 0.740. It also increases some
false positives, overflags base64 and loses InjecAgent-base recall. It has not
been established robust under a fresh adaptive attack against v2.

The existing post-fix Llama-8B normalizer comparison gives mean F1 0.658 on
deepset and 0.912 on HackAPrompt, versus Qwen-14B v1 0.538 and 0.534. Its benign
FPR is higher. The missing combination worth a bounded, automatic development
test is Llama-8B with the already defined span-grounded v2 prompt, evaluated
using existing benchmark labels and saved attacks. Its gains are not assumed
additive. Select on training/development data; test afterward and disclose
previous benchmark exposure. Measure NotInject false positives, cross-domain
transfer, extraction failures and actual inference cost as well as F1.

This is an optional engineering improvement, not an established novel method
or required thesis experiment. A replay/transfer check against saved attacks
does not establish fresh adaptive robustness. The recorded advisor decision
keeps Qwen-14B v1 and LLM_LF alone as headline; new configurations belong in a
separate exploratory analysis unless that decision is revised.

October 11 review update: E4 is complete, with 90% intent/technique/scope and
100% language agreement. Eight records were translation-assisted; see
`results/e4_spotcheck.md` for method limitations and formalized corrections.
The waiting CPU collector was retired; final generation will run directly
after the remaining 40 adaptive reviews and any required adjudication.

Sleep checkpoint: 33/70 reviews complete; 37 remain. Resume at Mode A
record 4/20. No judgments were recorded for that displayed record.
See `docs/review-checkpoint-oct11.md` and the private chat-review state.
