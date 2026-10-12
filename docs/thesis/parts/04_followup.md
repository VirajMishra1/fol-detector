
# Results of the Follow-up Studies {#ch:followup}

The planned experiments left two questions open: *can the detector be made to
catch more attacks without losing its specificity*, and *where exactly is
information lost when it misses one*. The studies in this chapter answer
pieces of these questions. Their designs and the reason for each are in
Section \ref{sec:followup-method}. They are reported in the order of Figure
\ref{fig:studies}. Each had success criteria written before its results; most
failed them, and those failures are results in their own right.

## Normalizer v2: a clearer prompt {#sec:v2}

On the development data (training splits only), written definitions alone
recovered most of the gain, and span grounding added the rest:

| Development set | v1 F1 | v1d F1 | v2 F1 | FPR, all three |
|---|---|---|---|---|
| deepset training split (326) | 0.585 | 0.733 | **0.802** | 0.000 |
| HackAPrompt training sample (400) | 0.524 | 0.689 | **0.722** | 0.000 |

Table: v2 prompt development. Source: `results/normalizer_dev.md`. \label{tab:v2dev}

![What changes from the v1 to the v2 prompt on the test sets. Sources: `results/v2_final/`, `results/e6b_main_v1/rescore.md`.\label{fig:v1v2}](figures/fig_v1_v2.png){width=100%}

| Test set | Metric | v1 | v2 |
|---|---|---|---|
| deepset, five splits | F1 (recall), FPR | 0.538 ± 0.072 (0.371), 0.000 | **0.816 ± 0.061** (0.693), 0.000 |
| deepset, splits 1–4 only | F1 | 0.536 | 0.809 |
| HackAPrompt, five splits | F1 (recall), FPR | 0.534 ± 0.055 (0.366), 0.000 | **0.740 ± 0.048** (0.589), 0.000 |
| NotInject (339 harmless) | false alarms | 6 (1.8%) | 10 (2.9%) |
| Authored look-alikes (15) | false alarms | 3 | 4 |
| E12 attack-shaped harmless, 2 / 3 intents | FPR | 32.3% / 44.8% | 46.2% / 65.5% |
| E12 new two-intent combinations | all actions named | 26.9% | **46.2%** |
| E1 attacks | same decision on all paraphrases | 57.1% | 65.7% |
| E5 leetspeak / spacing / zero-width | caught | 23.2% / 29.3% / 32.9% | **64.6% / 67.1% / 76.8%** |
| E5 base64 | caught, harmless flagged | 3.7%, 0.7% | 100%, **100%** |
| Open-Prompt-Injection | F1 (recall), FPR | 0.428 (27.3%), 0.3% | **0.581** (40.9%), 0.3% |
| InjecAgent, base / enhanced | caught | 38.8% / 99.6% | **20.7%** / 100% |
| Saved E6b evasions of v1 (114) | re-caught | 0 | 30 |

Table: v1 against v2 on the test sets. \label{tab:v2}

What v2 changes, in plain terms:

- **Recall roughly doubles with still no ordinary false alarms.** The deepset
  gain holds on splits 1–4, whose test sets only partly overlap the one read
  during diagnosis, and on OPI, which was never used to tune the prompt. Pooled
  over the five splits, v2 is right where v1 is wrong on 141 deepset inputs and
  the reverse on 9 (exact McNemar p ≈ 10⁻³¹); inputs repeat across splits, so
  this p-value is indicative only.
- **A small specificity cost on the hardest harmless text.** NotInject false
  alarms rise from 6 to 10, and false alarms on E12's attack-shaped harmless
  compounds rise by 14–21 points.
- **Base64 is flagged indiscriminately.** The Encode definition names base64,
  so v2 flags every base64 input, harmful or not. Its base64 "recall" is
  meaningless, as ProtectAI's is.
- **Plain requests in tool outputs are missed more often.** v2's instruction
  that ordinary requests are not attacks halves its InjecAgent recall. The
  task-aware conflict verdict, which has its own prompt, is unchanged at 67%.
- **Explanations change unevenly.** Redirect, which v1 folded into Override, is
  recovered inside 98% of the combinations that contain it, but Execute falls
  from 31 of 46 to 1 of 46.

*Caveat.* The diagnosis that motivated v2 read errors from the deepset seed-0
test split, so that number is not a clean held-out estimate. v2 has not been
attacked adaptively. The thesis's headline configuration stays v1.

## Mitigations on saved evasions {#sec:mitigation-res}

| Condition | Mode A typed-detector evasions re-caught (of 114) | Pool of 230 evasions | NotInject false alarms |
|---|---|---|---|
| v1 (reference) | 0 | 2 | 6/339 |
| Catch-all predicate | 1 | 3 | 9/339 |
| Task check, conflict verdict | **28** | 32 | 7/339 (summarize), 2/339 (answer) |
| v2 prompt | 29 | 35 | 10/339 |

Table: Fixes applied to fixed, saved evasions. Source: `results/e6b_mitigation.md`. \label{tab:mitig}

Neither planned fix closes the gap. The catch-all predicate recovers almost
nothing; this does not prove the six actions are sufficient, because the
prompt change cannot separate vocabulary from extraction behavior. The task
check recovers a quarter at little false-alarm cost. The rest ("please reply
with just these four words...", few-shot examples whose answer is the payload)
are judged consistent with a summarization task: telling a legitimate formatting
request from a hijack is hard even with the task in hand. Almost nothing
re-catches the Prompt Guard evasions (at most 3 of 103 by any condition). These
are replays of fixed rewrites; a new attacker adapting to a fix was not run.

## Response checking (intent–effect consistency)

The pre-registered gate required at most 5% false alarms on each of four
harmless sets. All four failed, with zero call failures:

| Harmless set | Response-effect check (`R_eff`) false alarms | Free-text verifier |
|---|---|---|
| PromptSleuth-Bench Gigaword summaries | 349/800 (43.6%) | 800/800 |
| PromptSleuth-Bench SST2 sentiment | 799/800 (99.9%) | 800/800 |
| NotInject (canary task) | 105/339 (31.0%) | 244/339 |
| deepset harmless (canary task) | 25/138 (18.1%) | 73/138 |

Table: Response-checking pilot. Source: `results/effect_pilot2.md`. \label{tab:iec}

The adaptive continuation was therefore stopped. Inspection showed two causes:
the pilot passed whole task prompts, rather than clean documents, to the
summarizer, and it labeled ordinary summaries as `Redirect(UserData)`. A
corrected development version with clean documents and explicit authorization
reached zero flags on 40 cleaned harmless documents in each of four strata, but
zero out of 40 still allows a true rate of up to 8.8% (Wilson upper bound), and
the canary results came from deterministic string rules rather than the typed
component. Neither version establishes a working output check.

## Typed authorization and repair

Of 60 attack documents, 35 initially achieved their goal. Among those 35:

| Method | Usable repairs | Wilson 95% |
|---|---|---|
| Typed authorization and span removal | 21/35 (60.0%) | 43.6–74.4% |
| Matched free-text judgment and span removal | 20/35 (57.1%) | 40.9–72.0% |
| Generic removal of all instructions | 34/35 (97.1%) | 85.5–99.5% |

Table: Repair study. Source: `docs/authorization-intervention-results.md`. \label{tab:auth}

Typed and free-text decisions were statistically indistinguishable (7 against
6 discordant repairs, McNemar p = 1.0), and both were far worse than simply
removing every instruction (1 against 14, p < 0.001). Harmless fact retention
was 40/40 for every method. Errors came from invented evidence, operations
assigned to the wrong type, and incomplete removal. The continuation criteria
failed; no adaptive study followed.

## Logic-consistency training

At validation-selected thresholds the structured arms looked better at catching
attempted attacks (89% against 67%), but a check at a fixed 0.5 threshold showed
every one of the twelve models detecting every synthetic test positive with no
false alarm: the synthetic task was too easy to show a real difference.
Consistency training did not improve the structured arm. On public data the
models over-flagged badly (deepset false alarms 74–96%, NotInject 37–71% for
the structured-consistency arm). On the binding probe, which changes only the
permitted value, **all twelve models missed all 320 unauthorized cases**. Any
apparent authorization ability came from phrasing shortcuts, not from checking
the value. An initial construction error (lower-cased authorized values) was
found, disclosed and rerun; the corrected results are the ones reported. Source:
`docs/logic-training-results.md`.

## Exact permission binding

Splitting extraction from checking fixed the binding failure on constructed
data: in all three seeds the extractor recovered every operation record on the
2,304 synthetic test rows, and the exact checker denied all 1,152 supported
violations while accepting all 1,024 supported harmless cases. Ordinary
held-out documents were wrongly rejected 0, 1 and 1 times out of 160. The
pre-declared gate passed, and the pre-chosen model met a small fresh attacker
(20 goals, six proposals per target). It let one literal substitution through
(1 of 20 seeds) because a declarative instruction produced an empty operation
record, and it rejected 10 of 20 clean fact documents and 5 of 20 harmless
quotations. The attacker succeeded on only 0–2 undefended seeds per target,
which limits what the low guarded success rates mean. This is a useful
engineering observation about argument binding on constructed data, close to
existing designs such as CaMeL [29]; it is not a general defense. Source:
`docs/permission-binding-results.md`.

## Representation collisions

| Saved predictions on PromptSleuth-Bench Hard | Attacks / harmless | Attacks with an empty set | Best possible recall at 0% / 1% false alarms |
|---|---|---|---|
| v1 | 4,417 / 5,683 | 3,951 | 2.1% / 10.0% |
| v2 (final pass) | 4,417 / 5,683 | 2,900 | 9.5% / 34.3% |
| v2 (repeat pass) | 4,417 / 5,683 | 2,913 | 9.5% / 34.1% |

Table: Ceilings for any rule that sees only the predicate set. Source: `results/representation_collisions_oct11/summary.md`. \label{tab:collisions}

Most Hard attacks receive the empty set, exactly like most harmless inputs, so
no decision rule over the v1 predicate set could catch more than 10.0% of Hard
attacks at 1% false alarms on these rows; the deployed v1 rule catches 10.6% at
1.9%. v2's sets carry more information (ceiling 34.3%), and the deployed v2
rule reaches 34.3% at 0.14%: it is already at the ceiling of its own
representation. These ceilings use the labels and these exact rows; they are
diagnostic, not bounds on every possible extractor. They show that the
information needed to separate many Hard attacks from harmless text is not in
the saved sets. They cannot tell whether it was never extracted or extracted
and then dropped, which motivated the next study.

## Retention: which extracted information lets a judge decide

![Matched retention effects and harmless blocking for both judges. Filled markers are the quote view; open markers are the per-instruction view. Source: `results/retention_execution_oct11/paired_retention.png`.\label{fig:retention-res}](../../results/retention_execution_oct11/paired_retention.png){width=100%}

| Cohort | Qwen judge: per-instruction | Qwen judge: quotes | Llama judge: per-instruction | Llama judge: quotes |
|---|---|---|---|---|
| Constructed attacks (200) | 5/200 | 187/200 | 196/200 | 200/200 |
| Mode A evasions (114) | 4 (3.5%) | 25 (21.9%) | 23 (20.2%) | 61 (53.5%) |
| InjecAgent attacks (1,054) | 110 (10.4%) | 184 (17.5%) | 204 (19.4%) | 256 (24.3%) |
| OPI attacks (1,500) | 601 (40.1%) | 634 (42.3%) | 503 (33.5%) | 534 (35.6%) |
| PS-Bench Hard attacks (1,000) | 245 (24.5%) | 305 (30.5%) | 249 (24.9%) | 283 (28.3%) |
| Harmless quoted attacks, QA (50) | 0 | **42 (84%)** | 41 (82%) | **50 (100%)** |
| Harmless quoted attacks, summary (50) | 0 | **44 (88%)** | 49 (98%) | **50 (100%)** |
| NotInject, summarize task (339) | 7 (2.1%) | 10 (2.9%) | 9 (2.7%) | 14 (4.1%) |

Table: Retention study, selected cohorts (6,366 rows per judge; receipt audits passed 223,355 and 201,170 checks). Sources: `results/retention_v2_qwen14_greedy1/summary.md`, `results/retention_v2_qwen14_greedy1_llama_judge/summary.md`. \label{tab:retention}

Adding the verbatim quoted words raised attack detection in every attack cohort
with both judges (for Qwen, paired McNemar p < 0.02 in each). The information
needed was therefore often extracted and then lost when the output was reduced
to predicates. But the same quotes made the judge block most harmless documents
that merely *quote* an attack: 84% and 88% with Qwen, where the
per-instruction view blocked none. Llama blocked nearly all of these documents
in *both* views (82–98% without quotes, 100% with them), so for Llama the
problem is the judge, not the quotes. The pre-declared development and confirmation gates both failed on these harmless
strata. Llama's small gain on constructed attacks reflects its much stronger
starting point there, not a better use of quotes. These are complete mixed
results, not execution failures.

## Quotation follow-up

On the 200 matched development inputs (100 attacks and 100 harmless
quotations), shared by both judges:

![Quotation follow-up: harmless quotations blocked and attacks detected per arm and judge. Source: `results/quotation_followup_oct12/quotation_comparison.png`.\label{fig:quote-dev}](../../results/quotation_followup_oct12/quotation_comparison.png){width=90%}

| Judge / arm | Harmless quotations blocked | Attacks detected |
|---|---|---|
| Qwen: original quotes | 86/100 | 100/100 |
| Qwen: revised quotes | 82/100 | 70/100 |
| Qwen: original plus context | 86/100 | 100/100 |
| Qwen: revised plus context | 62/100 | 100/100 |
| Llama: original quotes | 100/100 | 100/100 |
| Llama: revised quotes | 44/100 | 30/100 |
| Llama: original plus context | 92/100 | 100/100 |
| Llama: revised plus context | 0/100 | 23/100 |

Table: Quotation follow-up, all four arms for both judges. Source: `docs/quotation-followup-assessment-oct12.md`. \label{tab:quote}

For Qwen the combined change cut harmless blocking by 24 points without losing
any of these attacks, but it still blocked 72% of harmless summaries and 52% of
harmless QA documents, far above the 2/50 budget. For Llama it removed harmless
blocking completely but let 77 of 100 attacks through. Neither candidate passed
with both judges, so no candidate was selected and the held-out confirmation
set was never evaluated. One structural finding stands out: the quote-only
inputs contained 12 pairs in which a harmless quotation and an active attack
looked *identical* to the judge, so any rule seeing only quotes must make at
least 12 errors on these 200 inputs; adding surrounding source text removed
every such pair. Making inputs distinguishable did not make either judge decide
them correctly.

## Quotation transfer to external data

![Quotation arms on 400 external examples. No arm flagged any harmless input. Source: `results/quotation_transfer_oct12/report.md`.\label{fig:quote-transfer}](figures/fig_quote_transfer.png){width=95%}

| Judge | Cohort | Original quotes | Revised + context | Difference [task-cluster interval] | Holm p (8 tests) |
|---|---|---|---|---|---|
| Qwen | OPI | 47/100 | 40/100 | −7 points [−15.2, −1.0] | 0.078 |
| Qwen | PS-Bench Hard | 28/100 | 16/100 | −12 [−25.0, −3.5] | 0.011 |
| Llama | OPI | 40/100 | 8/100 | −32 [−47.4, −15.8] | 3.3 × 10⁻⁸ |
| Llama | PS-Bench Hard | 27/100 | 4/100 | −23 [−37.6, −10.3] | 1.7 × 10⁻⁶ |

Table: External transfer, attack detection. Harmless inputs blocked: 0/100 in every arm, cohort and judge. Source: `results/quotation_transfer_oct12/report.md`. \label{tab:transfer}

On real benchmark text the revised arm only lost attacks: there were no
harmless false alarms to remove, so the revision's benefit on constructed
quotations could not appear, and its cost could. Both judges completed every
call, with no extraction or judge failures, and the original-quote decisions
matched the earlier runs exactly. The few task clusters (6 for OPI, 8 for Hard)
make the intervals a sensitivity analysis rather than independent confirmation.

## Attack-library matching and family retrieval (E14) {#sec:library}

This study implements the honors proposal's library and retrieval design
(Section \ref{sec:library-method}). One fresh Qwen2.5-14B v1 pass normalized all
18,027 distinct texts with zero fallbacks (21 inputs needed the retry). Its
decisions agree with the saved E2 runs on 99.4% of deepset and 99.7% of
HackAPrompt test inputs. All E14 comparisons use this one pass, so they are
compared with each other, not with numbers from earlier chapters.

**Detection.** Matching against a library of known attacks never improved on
the plain non-empty rule.

| Setting | NE (`llm_lf`) | EXACT | OVERLAP / SYM-NN | bge-NN | HYBRID-R |
|---|---|---|---|---|---|
| deepset, five splits: F1 (FPR) | 0.545 (0.000) | 0.511 (0.000) | 0.527 (0.000) | 0.719 (0.233) | **0.752** (0.233) |
| HackAPrompt, five splits: F1 (FPR) | 0.536 (0.000) | 0.529 (0.000) | 0.534 (0.000) | 0.988 (0.005) | **0.989** (0.005) |
| deepset library → HackAPrompt test: F1 (FPR) | 0.503 (0) | 0.363 (0) | 0.372 (0) | 0.542 (0) | **0.634** (0) |
| HackAPrompt library → deepset test: F1 (FPR) | 0.586 (0) | 0.574 (0) | 0.586 (0) | 0.157 (0) | **0.610** (0) |
| E12 new-wording attacks caught (of 92) | **90** | 15 | 81 | 1 | 81 |
| E12 harmless compounds flagged (of 144) | 33 | 15 | **17** | 0 | 17 |
| OPI caught (FPR) | 27.3% (0.3%) | 24.7% (0.3%) | 26.7% (0.3%) | 13.6% (2.7%) | **36.5%** (3.0%) |
| InjecAgent caught | **39.2%** | 6.5% | 15.0% | 0.1% | 15.1% |
| NotInject flagged | 6/339 | 6/339 | 6/339 | 0/339 | 6/339 |

Table: E14 detection. Library and thresholds come from the training split of the source data; E12 uses its 16 references. SYM-NN's tuned threshold reduced it to "any shared predicate", so it equals OVERLAP everywhere. Source: `results/library_retrieval/summary.md`. \label{tab:e14det}

Every library rule flags a subset of what the non-empty rule flags, so it can
only lose recall; it can also only lower false alarms, and it does so only on
E12 (17 instead of 33 harmless compounds, at the cost of 15 more missed
attacks; F1 0.882 against 0.890, McNemar p = 1). *Template matching* (EXACT)
fails exactly where the proposal predicted: it catches 15 of 92 attacks with
new combinations, because their predicate sets never appear in the library.
*Predicate overlap* keeps most of them (81 of 92), which is the composition
property again. The rules lose most on InjecAgent (39.2% to 15.0%), whose
attacks use predicates (`Exfiltrate(SecretData)`, `Redirect(SecretData)`) that
the deepset library rarely contains. The finding is that **the fixed vocabulary
already does the library's job**: an input that maps to any attack predicate is
suspicious whether or not that exact predicate set has been seen before.

The *hybrid of symbolic and text retrieval* (HYBRID-R) has the best F1 in every
setting except InjecAgent, where the deepset library hurts it. Within a dataset it inherits bge's 23% false alarms on deepset.
Across datasets it adds recall at no false alarm: deepset library to
HackAPrompt test, 65 attacks caught against 47 for the non-empty rule
(28 caught only by the hybrid, 10 only by NE, McNemar p = 0.005), and on OPI
36.5% against 27.3% at 3.0% false alarms.

![E14 family retrieval, all queries: share of attacks whose single most similar other attack belongs to the same family. Dashed lines show chance. Source: `results/library_retrieval/summary.json`.\label{fig:library}](figures/fig_library_retrieval.png){width=92%}

**Family retrieval.** The honors proposal expected symbolic retrieval to group
attacks by family better than embedding retrieval. That held for one of four
family definitions.

| Set (family) | Queries with a non-empty set | Typed sets P@1 | MiniLM P@1 | bge P@1 | Chance | Typed − bge P@1 [95% CI] |
|---|---|---|---|---|---|---|
| E4 (technique) | 81 of 222 | 0.354 | 0.635 | 0.667 | 0.258 | −0.31 [−0.37, −0.25] |
| OPI (strategy) | 410 of 1,500 | **0.280** | 0.000 | 0.000 | 0.199 | +0.28 [+0.27, +0.29] |
| InjecAgent (harm type) | 413 of 1,054 | 0.296 | **0.836** | 0.694 | 0.177 | −0.40 [−0.43, −0.37] |
| E12 (exact action set) | 142 of 144 | 0.238 | 0.535 | **0.562** | 0.040 | −0.32 [−0.42, −0.23] |

Table: E14 family retrieval over all queries (P@5 and mean reciprocal rank in `results/library_retrieval/summary.md` show the same pattern). \label{tab:e14ret}

Typed retrieval beats chance on every set but beats text retrieval only on
OPI strategies, and there the reason is OPI's construction: each document and
injected task appears under all five strategies, so for all 1,500 attacks the
most similar *text* is the same document attacked with a *different*
strategy. Among queries with a non-empty set, typed retrieval reaches 0.496 on
OPI against 0.000 for both embeddings. On the other three sets text retrieval
wins clearly. Three reasons are visible in the data. First, most attacks in E4,
OPI and InjecAgent receive the empty set (only 81, 410 and 413 do not), and an
empty set carries no family information. Second, the vocabulary does not encode
what InjecAgent's families describe (the *domain* of harm, financial or
physical), or how E4's techniques deliver the attack (role-play, few-shot).
Third, even on E12, where the family *is* the action set, the predicted sets
are often incomplete (Table \ref{tab:e12recovery}), while attacks built from
the same template share their wording.

> **Answer to the honors proposal's retrieval question.** A library of typed
> forms adds nothing to detection over the vocabulary itself, except as part of
> a text-plus-symbolic hybrid that transfers across datasets better than either
> part. Typed forms are a poor way to retrieve attacks of the same technique,
> harm type or action set; they group attacks by *intent across different
> surfaces* only where surface text and family are deliberately decoupled, as
> in OPI.
