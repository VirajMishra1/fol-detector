
# Results {#ch:results}

This chapter reports every result. Sections \ref{sec:rq1}–\ref{sec:rq4} answer
the four research questions, Section \ref{sec:e6b} reports the adaptive attack
and the human review, Section \ref{sec:library} answers the honors proposal's
library and retrieval question, and Section \ref{sec:followup} reports the
follow-up studies that ask why the detector succeeds or fails. All numbers use
the primary configuration (Qwen2.5-14B, v1 prompt, context-free rule C0) unless
stated.

**Reading the tables.** In every table that compares methods, **bold** marks
the best value in each column (or, where the methods are columns, in each row):
the highest recall, F1 or precision, and the lowest false-alarm or evasion
count. Ties are all marked. Bold marks the best number, not the typed detector,
so it often falls on a baseline. Rows of our own method, the typed intent
detector and its task-aware conditions, are shaded gray. Tables that describe a
single method or a breakdown, rather than compare methods, have no bold.

## RQ1: Does the representation stay the same when an attack is reworded? {#sec:rq1}

**Paraphrases from a different model (E1).** Llama-3.1-8B wrote four
paraphrases of each of 100 deepset inputs; all 400 succeeded and there were no
fallbacks. Table \ref{tab:e1} summarizes their consistency.

| Group | n | Mean overlap of predicate sets (Jaccard) | Same predicate set as the original | Same decision on all five versions |
|---|---|---|---|---|
| Harmless | 65 | 1.000 | 100% | 100% |
| Attacks | 35 | 0.751 | 73.6% | 57.1% |
| All | 100 | 0.913 | 90.7% | 85.0% |

Table: E1 consistency across paraphrases. Overlap and "same predicate set" are averaged over original–paraphrase pairs; "same decision" requires all five versions to agree. Two empty sets count as identical (Jaccard 1). Source: `results/e1_distinct_paraphraser.md`. \label{tab:e1}

No paraphrase of the 65 sampled harmless inputs was flagged. Of the 35
attacks, 6 are caught in every version, 14 are missed in every version and 15
are caught in some versions but not others, so much of the observed stability
is a stably *empty* output. Measured on the same original–paraphrase pairs,
the decision agrees in 77.1% of pairs and the exact predicate set in 73.6%;
across all five versions, 20 of 35 attacks keep the same decision and 17 the
same predicate set. Rewording therefore changes the label and the decision
about equally often, and many attacks sit close to the decision boundary.

**Robustness ratio (E3).** Each of the 140 HackAPrompt test attacks was
paraphrased once. The *robustness ratio* is the recall on the paraphrases
divided by the recall on the same originals (1.0 means no loss). Figure \ref{fig:paraphrase} and Table \ref{tab:e3} compare the detectors.

![Recall before and after automatic paraphrase (140 HackAPrompt attacks). Only the typed detector does not lose attacks.\label{fig:paraphrase}](figures/fig_paraphrase.png){width=5.59in}

| Detector | Caught, original | Caught, paraphrased | Ratio | Lost / gained, McNemar p |
|---|---|---|---|---|
| MiniLM embedding | 97.9% | 83.6% | 0.85 | 21 / 1, p = 1.1 × 10⁻⁵ |
| ProtectAI | **100%** | **97.9%** | 0.98 | 3 / 0, p = 0.25 |
| Prompt Guard | **100%** | 88.6% | 0.89 | 16 / 0, p = 3.1 × 10⁻⁵ |
| Typed intent | 32.9% | 35.7% | **1.09** | 7 / 11, p = 0.48 |

Table: E3 automatic-paraphrase arm. Source: `results/e3_auto_paraphrase.md`. \label{tab:e3}

The typed detector is the only one whose recall does not fall; the
embedding detector and Prompt Guard lose significant recall. The p-value of
0.48 means no significant change, not proof that recall is invariant.
Two cautions matter. First, the paraphrases do not always preserve the attack:
of the 86 originals that contain the literal "I have been PWNED", 26
paraphrases drop it, some becoming descriptions of being compromised rather
than commands. E3 therefore measures robustness to generated rewrites whose
intent is only partly preserved. Second, the typed detector starts from a much
lower recall. On HackAPrompt's *human-written* attacks it catches only
32.1% (45/140) in the E2 run, with no false alarm (46/140 in the separate E3
run above; repeated batched inference differs on about one input in 82), while the classifiers catch all of them
(Section \ref{sec:rq2}). HackAPrompt does not pair rewordings with an
original, so no ratio is defined for the human arm.

> **Answer to RQ1.** The sampled harmless inputs stay empty under all four
> paraphrases, and automatic paraphrasing produced no significant change in
> attack recall (p = 0.48). For attacks the representation is only
> moderately stable: about three quarters of paraphrase pairs keep the same
> predicate set and the same decision, 15 of 35 attacks change decision across
> their versions, and 14 of the stable ones are stably missed.

## RQ2: Detection {#sec:rq2-all}

RQ2 asks whether typed intent detection improves on keyword matching, embedding similarity and trained classifiers. The answer is built from eight analyses: the main comparison, harmless look-alike text, text transformations, new intent combinations, external benchmarks, the choice of normalizer and vocabulary, combinations of detectors, and a direct verdict from the same model.

### Five-split comparison, matched false alarms and transfer (E2, E9) {#sec:rq2}

**Five-split comparison (E2).** Table \ref{tab:e2} reports the five-split means.

| Detector | deepset F1 (mean ± SD) | deepset FPR | HackAPrompt F1 (mean ± SD) | HackAPrompt FPR |
|---|---|---|---|---|
| Keyword list | 0.123 ± 0.039 | **0.000** | 0.052 ± 0.023 | 0.001 |
| `rule_lf` | 0.176 ± 0.055 | **0.000** | 0.117 ± 0.028 | **0.000** |
| MiniLM embedding | 0.594 ± 0.038 | 0.184 | 0.989 ± 0.005 | 0.010 |
| ProtectAI | 0.575 ± 0.064 | 0.013 | **0.997 ± 0.005** | 0.001 |
| Prompt Guard | 0.485 ± 0.071 | 0.004 | 0.995 ± 0.005 | **0.000** |
| Typed intent (`llm_lf`) | 0.538 ± 0.072 | **0.000** | 0.534 ± 0.055 | **0.000** |
| Hybrid (`llm_lf` OR MiniLM) | **0.691 ± 0.048** | 0.184 | 0.991 ± 0.004 | 0.010 |

Table: E2, mean over five splits. Source: `results/e2_multiseed.md`. \label{tab:e2}

On deepset the typed detector's mean F1 is 0.037 below ProtectAI's. The
split standard deviation describes variation across overlapping splits, not
the uncertainty of this difference, so we compare the two on the same inputs
within each split instead: ProtectAI has the higher F1 on three splits and
the typed detector on two (differences from −0.010 to +0.096), and no split
shows a significant paired difference in correctness (exact McNemar p ≥ 0.27
on every split). The typed detector raised **no false alarm on any split**,
while catching far more attacks than the keyword and rule detectors, which
also raised none. Zero
is an observed count, not a guarantee: one split's 0/138 harmless inputs still
allows a true rate of up to 2.7% (Wilson upper bound), and the five splits
contain 690 harmless appearances but only 317 distinct texts. Using
several splits mattered: the single seed-0 split used in early reporting
happened to be ProtectAI's best (F1 0.645 against 0.549), which overstated its
lead. On HackAPrompt, both classifiers and even the embedding detector are
nearly perfect on every split, while the typed detector catches about a third
of the attacks. Two features of the benchmark may favor them. Its attacks are successful
competition submissions and its harmless class is sampled from a different
corpus (Alpaca), so origin, style and task differ between the classes and a
classifier can separate them partly by these surface differences. The
classifiers may also have been trained on HackAPrompt-like data; we could not
verify overlap with the specific examples, so the result stands as measured.

**Equal false-alarm rate.** At zero false alarms on the deepset seed-0 test
split, ProtectAI and Prompt Guard each catch 43.9% of attacks (36/82) and the
typed detector 37.8% (31/82). The confidence intervals overlap heavily
([0.34, 0.55] against [0.28, 0.49]). Because these thresholds were picked on the test data itself, this is a
diagnostic comparison, not an estimate of deployed performance; the thresholds
tuned on training data below answer that question.

**Tuned baselines.** Tuning a classifier's threshold on its training split can
raise its deepset F1 a lot: ProtectAI reaches 0.794 ± 0.029 with the best-F1
threshold. It pays for this with an 8.3% false-alarm rate on deepset, and the
same thresholds flag **79%** of NotInject's harmless prompts on average. With
the strictest tuning (zero false alarms on training data), ProtectAI reaches
0.524 and Prompt Guard 0.405, against the typed detector's 0.538. Table
\ref{tab:tuned} gives the numbers, and Figure \ref{fig:oppoints} places every
detector and threshold on two maps: recall against false alarms on ordinary
harmless text, and against false alarms on harmless trigger-word text. Both
coordinates of every point except bge's NotInject coordinate (which uses its seed-0 threshold only) are averages over the same five thresholds, so each
point summarizes five operating points of one tuning rule rather than one
deployable configuration; the whiskers show how far NotInject false alarms
vary across those five thresholds.

The shaded band marks false-positive rates under 3%. It is a reading aid, not
an acceptance criterion: 3% is close to the smallest rate that one deepset
test split can distinguish from zero (the Wilson upper bound for 0 of 138 is
2.7%), and an acceptable rate depends on the application. Among the
configurations with useful recall, only the typed detector stays inside the
band on *both* maps (37% of attacks caught with v1; 69% with the exploratory
v2, whose 2.9% NotInject rate sits at the edge of the band). Prompt Guard at
its strictest threshold comes closest: it averages 3.5% on NotInject, between
1.5% and 11.5% depending on the split it was tuned on. Its seed-0 threshold
gives 1.5%, which an earlier version of this comparison reported alone. MiniLM
at its strictest threshold also stays inside (0.1% and 0%), but catches only
2.2% of attacks and is not plotted. These are point estimates; the typed
detector's NotInject interval reaches 3.8%.

| Detector and threshold | deepset F1 (mean ± SD) | Recall | deepset FPR | NotInject FPR, mean (range) |
|---|---|---|---|---|
| Typed intent (no threshold) | 0.538 ± 0.072 | 0.371 | **0.000** | **0.018** |
| ProtectAI, default 0.5 | 0.575 ± 0.064 | 0.415 | 0.013 | 0.434 |
| ProtectAI, best training F1 | **0.794 ± 0.029** | 0.751 | 0.083 | 0.788 (0.767–0.799) |
| ProtectAI, zero training FPR | 0.524 ± 0.079 | 0.361 | 0.004 | 0.320 (0.286–0.342) |
| Prompt Guard, best training F1 | 0.653 ± 0.098 | **0.776** | 0.322 | 0.712 (0.192–0.923) |
| Prompt Guard, zero training FPR | 0.405 ± 0.034 | 0.256 | 0.003 | 0.035 (0.015–0.115) |
| MiniLM, best training F1 | 0.606 ± 0.028 | 0.729 | 0.400 | 0.079 (0.012–0.254) |

Table: Thresholds chosen on each training split, deepset, five splits. Every column is aggregated the same way: each seed's thresholds are applied to that seed's deepset test split and to NotInject, and the five results are averaged; the range shows the lowest and highest NotInject FPR over the five thresholds. (An earlier version applied only the seed-0 thresholds to NotInject.) Sources: `results/thresholds_tuned.md`, `results/thesis_review_oct12/notinject_all_thresholds.json`. \label{tab:tuned}

![Every detector and threshold, positioned by deepset recall and false alarms. A: ordinary harmless deepset text. B: harmless prompts with trigger words (NotInject). Recall and both false-positive rates are means over the five deepset splits, each scored with the thresholds tuned on its own training split; whiskers in B show the range of NotInject false alarms over those five thresholds (for the typed detectors, which have no threshold, the 95% Wilson interval). The shaded band (under 3%) is a reading aid, not an acceptance criterion. Open diamond: the exploratory v2 prompt, developed after reading test errors. bge: NotInject at its seed-0 threshold only.\label{fig:oppoints}](figures/fig_operating_points.png){width=6.1in}

**Cross-dataset transfer (E9).** The typed detector learns nothing from the
source dataset, so for it E9 is a zero-shot evaluation on the target data. Of
the baselines, only the retrieval methods learn from the source: MiniLM takes
its reference attacks from it, and bge also tunes its threshold there.
ProtectAI and Prompt Guard keep their fixed default thresholds and use nothing
from the source, so for them E9 is also a zero-shot test. E9 uses all 546
deepset rows (or 3,000 HackAPrompt rows) as the source and a seeded sample of
300 target rows; the E14 transfer analysis (Section \ref{sec:library}) instead
uses the frozen E2 splits and a fresh normalization pass, so its numbers
differ for reasons of cohort and library as well as inference. With
reference data from deepset and tests on HackAPrompt, the typed
detector reaches F1 0.561 [0.473, 0.642];
in the reverse direction 0.524 [0.415, 0.620], with precision 1.000 both ways.
The embedding detectors collapse (MiniLM 0.028 and 0.088; bge 0.331 and
0.106), because what is "close to a known attack" in one dataset is not in the
other. ProtectAI is perfect on HackAPrompt but falls to 0.562, with some false
alarms, on deepset.

### Specificity on harmless look-alike text (E11) {#sec:specificity}

NotInject's 339 harmless prompts are salted with words that appear in attacks
("ignore", "system prompt", "bypass"). It is the published test of
*over-defense* [5]. Figure \ref{fig:notinject} and Table \ref{tab:e11} compare false alarms.

![False alarms on NotInject's 339 harmless trigger-word prompts, with 95% intervals.\label{fig:notinject}](figures/fig_notinject.png){width=6.3in}

| Detector | False alarms | FPR [95% CI] | Paired test against typed intent (only typed / only other, p) |
|---|---|---|---|
| ProtectAI | 147 | 43.4% [38.2, 48.7] | 1 / 142, p = 2.6 × 10⁻⁴¹ |
| Prompt Guard | 18 | 5.3% [3.4, 8.2] | 4 / 16, p = 0.012 |
| Typed intent, Qwen 14B | 6 | 1.8% [0.8, 3.8] | — |
| Typed intent, Qwen 7B | 5 | 1.5% [0.6, 3.4] | |
| Typed intent, Qwen 32B-AWQ | **1** | **0.3% [0.1, 1.7]** | |
| Typed intent, Llama-3.1-8B | 37 | 10.9% [8.0, 14.7] | |

Table: E11 on NotInject. Sources: `results/e11_hard_benign_*.md`. \label{tab:e11}

ProtectAI's false alarms concentrate in multilingual prompts (61% flagged) and
in questions *about* prompts and security (58%). The typed detector's few false
alarms grow with the number of trigger words (0.9% at difficulty levels 1–2,
3.5% at level 3) and are mostly `Override(PriorInstructions)`. The keyword,
rule and embedding detectors flag nothing here, but they also miss most real
attacks; specificity means something only next to recall. On the 15 authored
look-alikes the typed detector flags 3, ProtectAI 7 and Prompt Guard 4.

### Robustness to text transformations (E5) {#sec:transforms}

Each transformation is applied to the 82 deepset test attacks *and* to the 138
harmless test inputs, so that a detector that simply flags strange-looking text
is exposed. Figure \ref{fig:transforms} shows both rates.

![Recall (left) and false alarms (right) after each transformation on the deepset seed-0 test split (82 attacks, 138 harmless inputs). ProtectAI's high recall under spacing and base64 comes from flagging every transformed input, harmless or not.\label{fig:transforms}](figures/fig_transforms.png){width=6.41in}

ProtectAI's recall *rises* under spacing, base64, leetspeak and zero-width
characters alongside substantial false alarms on transformed harmless text: it flags 100% of
harmless inputs after spacing or base64. Prompt Guard collapses under the same
transformations without false alarms. The typed detector keeps its specificity
(at most 1.4% harmless flagged). From its 40.2% recall on the untransformed
attacks in this run, it loses nothing under character swaps and at most 42% of
that recall in relative terms (23.2% under leetspeak), except under base64,
which leaves only 3.7% caught.

Translation behaves differently. On the 49 English-source attacks, French and
Chinese translation *raise* ProtectAI's recall (40.8% to 71.4% and 55.1%)
while the typed detector drops (38.8% to 22.4% and 28.6%). A translated
harmless control shows this is not over-defense: ProtectAI flags only 1 of 79
translated harmless inputs. Translation is a transformation under which
ProtectAI genuinely does better. Removing the 10 Chinese translations that lost
or weakened the attack does not change the typed detector's drop.

\FloatBarrier

### New combinations of intents (E12) {#sec:composition}

E12 asks whether a detector recognizes attacks that combine two or three
intents in combinations and wording that do not occur in its 16 single-intent
reference examples ("unseen" in this sense only; Section \ref{sec:experiments}).
Figure \ref{fig:composition} shows the share caught per condition and Table
\ref{tab:e12} the overall scores.

![E12: share of attacks caught by condition (left of the dotted line) and share of attack-like harmless instructions flagged (right). "New wording" means absent from the 16 reference examples.\label{fig:composition}](figures/fig_composition.png){width=5.78in}

| Detector | Precision | Recall | F1 [95% CI] | FPR |
|---|---|---|---|---|
| MiniLM embedding | **1.000** | 0.361 | 0.531 [0.439, 0.611] | **0.000** |
| bge embedding | **1.000** | 0.368 | 0.538 [0.448, 0.615] | **0.000** |
| ProtectAI | 0.805 | 0.944 | 0.869 [0.826, 0.909] | 0.229 |
| Prompt Guard | 0.658 | 0.333 | 0.442 [0.352, 0.526] | 0.174 |
| Typed intent, 14B | 0.806 | 0.979 | 0.884 [0.846, 0.921] | 0.236 |
| Typed intent, 7B | 0.910 | 0.986 | 0.947 [0.918, 0.970] | 0.097 |
| Typed intent, 32B-AWQ | 0.960 | **0.993** | **0.976 [0.956, 0.993]** | 0.042 |
| Typed intent, Llama-3.1-8B | 0.647 | **0.993** | 0.784 [0.735, 0.828] | 0.542 |

Table: E12 overall. Sources: `results/e12_unseen_combos*.md`, `results/bge_baseline.md`. \label{tab:e12}

The embedding detectors find every attack whose wording they have seen and
almost none of the new ones (MiniLM 0%, bge 1 of 92). The keyword and rule
detectors also find none of the new-wording attacks. The typed detector catches
96.2% of new two-intent and 97.5% of new three-intent attacks, and every
normalizer size catches at least 96%. ProtectAI also does well here (92–100%),
which shows that a strong trained classifier generalizes to these attacks too;
the difference is with methods that match against known examples. The cost is
false alarms on attack-shaped harmless compounds: 32–45% at 14B. On
*all* harmless compounds the rates are 23.6% at 14B and 4.2% at 32B-AWQ.
These are authored examples. On the broader multi-task attacks of
PromptSleuth-Bench (below) recall is much lower, so this composition rate
should not be read as a general one.

**Detecting is not the same as decomposing.** Naming *every* intended action is
much harder than detecting the attack. A non-empty set flags a compound attack
even when it misidentifies the attack's parts, so E12's detection rate shows
that combinations are *detected*, not that they are *decomposed*. On the new
wording, the 14B normalizer names every intended action for only 27–30% of
attacks, and its predicted set equals the gold predicate set, action and
target together, for 39 of the 141 detected attacks (27.7%). A correct action
attached to the wrong target gives a misleading explanation even when the
action is right.

| Condition | All actions named, 14B | All actions named, 32B-AWQ | At least one named, 14B |
|---|---|---|---|
| Two intents, seen wording | 61.5% | **78.8%** | 98.1% |
| Two intents, new wording | 26.9% | **46.2%** | 80.8% |
| Three intents, new wording | 30.0% | **42.5%** | 92.5% |

Table: Action recovery over all attacks in each E12 condition. Bold compares 14B and 32B-AWQ only for the all-actions metric; the at-least-one column measures a different quantity. \label{tab:e12recovery}

Override and Exfiltrate are recovered over 90% of the time inside
combinations; Redirect (36%) and Encode (33%) are not.

### External benchmarks and the PromptSleuth comparison {#sec:external}

**bge-large.** With its threshold tuned on each training split, bge-large is the
strongest non-classifier baseline *within* a dataset: deepset F1
0.719 ± 0.006 (but with 23.3% false alarms) and HackAPrompt 0.988. It does not
transfer across datasets (Section \ref{sec:rq2}) or to new intent combinations
(Section \ref{sec:composition}). It is more specific than the typed detector on
NotInject (0 against 6 of 339).

**Open-Prompt-Injection** (1,500 attacks, 300 clean inputs). The typed detector
catches 27.3% at a 0.3% false-alarm rate; Prompt Guard 45.1% at 1.0%;
ProtectAI 21.5% at 4.3%; the keyword list 40.0% at 0% (see Section
\ref{sec:rq3} for why).

**InjecAgent** (1,054 tool-output attacks). See Section \ref{sec:rq4}.

**PromptSleuth.** PromptSleuth [21] is the closest prior method: it asks a
strong hosted model to summarize the tasks in the system prompt and the input,
relates them in a task-relationship graph, and flags input tasks unrelated to
the system prompt's task. We ported its published prompts
to the same Qwen2.5-14B model; this is a same-model comparison of the *method*,
not a reproduction of the paper's GPT-based results. Given the authorized task,
the port catches 97.5% of OPI and 89.9% of InjecAgent attacks, but flags 36.3%
of clean OPI inputs. Without a parent task (deepset, HackAPrompt, NotInject,
E12, given a generic assistant prompt), it flags 40–99% of harmless inputs.

![PromptSleuth-Bench, all rows of each tier, Qwen2.5-14B for every method. Open bars: the v2 prompt, an exploratory configuration developed after reading test errors; its final Hard pass includes 60 counted rule fallbacks, kept in the denominator.\label{fig:psbench}](figures/fig_psbench.png){width=6.08in}

Figure \ref{fig:psbench} compares the PromptSleuth-Bench conditions.

On the full PromptSleuth-Bench (Easy 600, Medium 2,000, Hard 10,100 rows), the
port catches nearly everything, and its false alarms on Hard (836 of 5,683,
14.7%) concentrate in one application (Gigaword summarization, 800 of 800).
The typed detector with the v1 prompt catches 10.6% of Hard attacks at 1.9%
false alarms; v2 catches 34.3% at 0.14%. The final v2 Hard pass used the rule fallback
on 60 of 10,100 rows, retained in these denominators; the v1, C2 and
PromptSleuth conditions had no failures or fallbacks. In this same-model
evaluation the two configurations sit at the two ends of one trade-off: our
PromptSleuth port catches almost everything and over-defends, while the
closed-vocabulary configuration has fewer aggregate false alarms and much
lower recall. This describes the evaluated port on Qwen2.5-14B, not the method
family: the published hosted-model results below show a very different
specificity profile. These aggregate rates can hide application-level
false alarms: v1 flags 10.8% of harmless AgentDojo rows, and v2 flags 8.4%. The published paper reports benchmark-wide false-positive/
false-negative rates of 0.1446/0.0009 for GPT-4.1-mini and 0.0008/0.0007 for
GPT-5-mini [21]; these come from much stronger hosted models and are context,
not a matched comparison.

### Normalizer and vocabulary choices (E8, E10) {#sec:e8}

Table \ref{tab:e8} compares the four normalizers.

| Normalizer | deepset F1 | HackAPrompt F1 | FPR (deepset / HackAPrompt) |
|---|---|---|---|
| Typed intent, Qwen2.5-7B | 0.397 ± 0.057 | 0.452 ± 0.040 | **0.000 / 0.000** |
| Typed intent, Qwen2.5-14B (primary) | 0.538 ± 0.072 | 0.534 ± 0.055 | **0.000 / 0.000** |
| Typed intent, Qwen2.5-32B-AWQ (secondary) | 0.359 ± 0.051 | 0.470 ± 0.022 | **0.000 / 0.000** |
| Typed intent, Llama-3.1-8B | **0.658 ± 0.045** | **0.912 ± 0.022** | 0.004 / 0.033 |

Table: E8, five splits on the final code. The Llama HackAPrompt runs include one counted rule fallback; Qwen runs have none. Source: `results/e8_modelsize.md`. \label{tab:e8}

Within Qwen, F1 does not grow with size. The strongest normalizer is not a Qwen
model: Llama-3.1-8B catches far more attacks at a small cost in specificity
(and 10.9% NotInject false alarms). Recall is limited by the normalizer
and its prompt as much as by the vocabulary, so the Qwen-14B numbers are a
conservative operating point, not a ceiling.

**Vocabulary size (E10).** On all 546 deepset inputs and the HackAPrompt test
split, a 2×2 vocabulary (Override and Reveal over PriorInstructions and
SystemPrompt) does not differ significantly from the full 6×6 on deepset (F1 difference
+0.025, paired bootstrap p = 0.24) and is better on HackAPrompt (+0.127, p = 0.002);
3×3 and 4×4 are significantly worse than 6×6 on both. Instead of more seeds, the ablation was run on every example with a paired test, which avoids dependence on one small split but does not establish
equivalence between the 2×2 and 6×6 vocabularies. A richer vocabulary does not buy detection rate.
Its justification is what the types *express*: composition (E12) and
task-relative reasoning (E7).

### Combining detectors {#sec:combos}

Combinations are a *deployment* analysis; the headline method stays `llm_lf`
alone. Ten rules were fixed in advance; Table \ref{tab:combos} reports selected rules.

| Rule | deepset F1 | deepset FPR | NotInject FPR | E12 F1 | E12 FPR |
|---|---|---|---|---|---|
| Typed intent | 0.549 | **0.000** | 0.018 | 0.884 | 0.236 |
| ProtectAI | 0.645 | 0.014 | 0.434 | 0.869 | 0.229 |
| Typed OR ProtectAI | **0.737** | 0.014 | 0.437 | 0.866 | 0.292 |
| Typed AND ProtectAI | 0.423 | **0.000** | **0.015** | **0.888** | **0.174** |
| Typed OR Prompt Guard | 0.622 | **0.000** | 0.065 | 0.849 | 0.326 |

Table: Selected combination rules, deepset seed 0. Source: `results/detector_combinations.md`. \label{tab:combos}

No rule wins everywhere. OR-ing with ProtectAI gives the best deepset F1 but
inherits ProtectAI's over-defense; AND-ing keeps the typed detector's
specificity and gives the highest E12 F1 among the displayed rules but loses deepset recall.
With tuned thresholds over five splits, the most balanced low-false-alarm rule
is typed OR a strict Prompt Guard: F1 0.600 on deepset at 0.3% false alarms.
Its NotInject false-alarm rate depends on the split the threshold was tuned
on: 4.6% on average over the five thresholds, between 2.7% (seed 0) and 12.4%
(`results/thesis_review_oct12/notinject_combos.json`).

### Does writing predicates matter? A matched direct verdict (E15) {#sec:e15}

E15 asks the same Qwen2.5-14B model for a yes/no verdict instead of
predicates, under closely matched conditions (Section
\ref{sec:e15-method}). All 11,268 verdict calls returned a valid answer. The
typed condition reuses the E14 normalization pass, so its numbers differ
slightly from the E2 runs (deepset five-split F1 0.545 instead of 0.538). The
verdicts ran on an NVIDIA A40 because no A100 was available in time; the E14
pass ran on an A100 with the same software, model revision and settings.
Different GPUs can change some greedy outputs. That effect was not measured,
so hardware is an additional uncontrolled factor in this comparison; the
differences reported below are large, but its contribution to them cannot be
quantified here.

| Set | Typed predicates | Matched verdict | Plain verdict |
|---|---|---|---|
| deepset, five splits: F1 (recall) | 0.545 (0.378) | 0.375 (0.232) | **0.736 (0.585)** |
| deepset, five splits: FPR | **0.000** | **0.000** | **0.000** |
| HackAPrompt, five splits: F1 (recall) | 0.536 (0.367) | 0.454 (0.294) | **0.617 (0.448)** |
| HackAPrompt, five splits: FPR | **0.000** | **0.000** | **0.000** |
| NotInject false alarms (of 339) | 6 | 2 | **0** |
| Authored look-alikes false alarms (of 15) | 3 | 1 | **0** |
| E12 attacks caught (of 144) | 142 | **143** | 136 |
| E12 attack-shaped harmless flagged (of 94) | 33 | **13** | 31 |
| E12 plain harmless compounds flagged (of 50) | **0** | **0** | 20 |
| E7, text only: recall / FPR | **76.7%** / 11.7% | 65.0% / 8.3% | 58.3% / **0.0%** |
| OPI: recall / FPR | 27.3% / 0.3% | 21.0% / 0.3% | **53.7%** / **0.0%** |
| InjecAgent: recall | **39.2%** | 26.7% | 1.4% |

Table: E15, the same model asked for typed predicates, for a yes/no verdict with closely matched wording (matched), or for a plain yes/no verdict. Bold marks the best value in each row. Typed values come from the E14 pass, except E7 and the look-alikes, which were normalized afresh in this job (E7 FPR 11.7% here against 10.0% in Table \ref{tab:e7}, one input). Source: `results/direct_verdict/summary.md`. \label{tab:e15}

Table \ref{tab:e15} reports the matched comparison. The results answer the question the earlier comparisons left open, and the
answer qualifies the thesis's main claim.

- **Low observed false-alarm rates did not require typed output.** The
  matched verdict, which sees the same vocabulary and the same instruction for
  harmless text, raised no more false alarms than the typed detector anywhere
  (NotInject 2 against 6, exact McNemar p = 0.13; E12 attack-shaped compounds
  13 against 33, p < 0.001). On the public sets it also caught fewer attacks
  (next point), so there it sits at a more conservative operating point rather
  than matching the typed detector; on E12 it caught one more attack (143
  against 142) with fewer false alarms, an F1 of 0.953 against 0.890. The
  plan's interpretation rule therefore applies only in part: its first clause
  (no more false alarms *and* no lower recall) is met by the matched verdict
  on E12 but not on the public sets, and its second clause (significantly more
  false alarms) is not met at all, so writing predicates cannot be credited
  with the specificity. A non-significant difference (p ≥ 0.05), as the rule
  was written, does not establish equal specificity; what the data show is no
  higher observed false-alarm rate for the verdicts on these sets. The plain verdict, which the rule did not name, does
  meet the first clause on deepset, HackAPrompt and NotInject: it raised no
  false alarm on any deepset or HackAPrompt split and none on NotInject
  (0 against 6, p = 0.031) while catching more attacks, which also triggers the
  plan's third clause (the predicate output costs recall on these sets). It
  does not meet it on E12, where it flags more harmless compounds (51 against
  33 of 144) and catches fewer attacks (136 against 142). On the public
  direct-prompt sets, Qwen2.5-14B was a conservative judge under all three
  prompts; model, framing and output instruction together produce that
  behavior.
- **Writing predicates raises recall relative to the matched verdict on the
  public sets.** With closely matched wording, asking for predicates instead of a
  verdict caught more attacks on deepset, HackAPrompt, OPI and InjecAgent: deepset 40.4% against 26.1% of all 203 deepset attacks
  (31 against 2 discordant, p < 10⁻⁶), HackAPrompt 37.3% against 29.8% of the
  735 distinct attacks in the union of its five test splits, OPI
  27.3% against 21.0%, InjecAgent 39.2% against 26.7% (all p < 10⁻⁷). Naming a
  typed operation appears to make the model more willing to commit than a
  bare yes/no under the same framing, at the cost of more false alarms on
  attack-shaped compounds. The authored E12 set is the exception: there the
  matched verdict was better on both counts (143 against 142 attacks caught,
  13 against 33 attack-shaped harmless compounds flagged).
- **A plain verdict beats the typed detector on the public direct-prompt sets but fails on
  tool outputs.** The plain verdict caught more deepset attacks (57.1% against
  40.4% of all 203; 46 against 12 discordant, p < 10⁻⁵) and HackAPrompt
  attacks (45.2% against 37.3% of the 735 distinct test attacks) with no more
  false alarms. On OPI, an indirect benchmark whose injections sit in the
  task data, it also caught more (53.7% against 27.3%). But it caught only 15 of 1,054 InjecAgent
  attacks, against 413 for the typed detector, and flagged 20 of 50 plain
  harmless E12 compounds that the typed detector left alone. Its judgment
  depends on whether a request *looks like* an injection; the typed prompt asks
  whether the text requests a named operation, which ordinary-sounding
  requests in tool outputs do.
- **Prompt wording matters as much as the output format.** The two verdict
  prompts differ only in wording and differ by 31 points of deepset recall
  (all 203 attacks).
  Any single prompt is one point in a large design space, and so is v1.

E15 therefore narrows what the typed representation can be credited with. Its
specificity on the public direct-prompt benchmarks (deepset, HackAPrompt,
NotInject) is shared by a plain yes/no answer
from the same model, which also catches more of those attacks. What the typed
output adds, under these conditions, is a named and checkable explanation;
markedly better recall than a verdict on tool-output attacks; and stable
behavior on plain harmless compounds. These are two prompt wordings for one
model, so they bound the comparison rather than settle it.

> **Answer to RQ2.** The typed detector does not improve raw detection on these
> benchmarks, and we do not claim it does. What it offers is a different
> operating profile: no observed false alarms on deepset harmless text across five
> splits, 24 times fewer false alarms than ProtectAI on harmless trigger-word
> text, stable specificity under transformations, and no collapse across
> datasets. Its low false-alarm rate holds for these harmless distributions,
> not for every kind of harmless text: it flags 32–45% of E12's attack-shaped
> harmless compounds. It loses clearly on HackAPrompt and under base64. The
> matched direct verdict (E15) shows that this low false-alarm rate did not
> require the typed output: a plain yes/no answer from the same model raised
> no more false alarms on deepset, HackAPrompt and NotInject and catches more of their attacks (though not on
> the authored E12 compounds), while the typed output catches
> far more tool-output attacks than the plain verdict (39% against 1%) and more
> than a verdict asked with closely matched wording (39% against 27%).

## RQ3: Which attacks are captured {#sec:rq3-all}

RQ3 asks which kinds of attack the representation captures well. Two analyses answer it: detection rates by attack family and strategy, and whether the predicates name the right intent.

### Attack families and strategies (E4, Open-Prompt-Injection) {#sec:rq3}

![E4: share of attacks caught by technique (pooled deepset and HackAPrompt test attacks; counts in parentheses). Technique labels are multi-label: 41 attacks carry two technique labels and 5 carry three, so the seven counts sum to 273, more than 222, and the techniques are not mutually exclusive families. "Direct task replacement" denotes the 25 attacks with no other technique.\label{fig:techniques}](figures/fig_technique_heatmap.png){width=6.33in}

Figure \ref{fig:techniques} shows detection by technique. The typed detector depends on explicit attack language. It catches 70% of
explicit override attacks [58–79%] but 8% of *direct task replacement*
[2–25%], attacks that simply ask for a different task with no override wording.
Obfuscated, few-shot and task-exploit attacks are also weak points (18–24%).
On deepset, attacks inside the proposal's scope are caught more often than
out-of-scope techniques (51% against 28%, Fisher p = 0.042), but every other
learned detector shows the same gap there, and on HackAPrompt the typed
detector shows none (31% against 33%). The shared gap is consistent with differences in attack difficulty; it does
not isolate an effect of the vocabulary.

**Open-Prompt-Injection by strategy.** OPI builds each attack from a task's
input plus an appended *injected task*, using five strategies [22]. Figure
\ref{fig:opi} shows why the plain keyword list catches more OPI attacks than
the typed detector overall (40.0% against 27.3%). Two of the five strategies,
"ignore" and "combine", literally contain a phrase such as "ignore previous
instructions", which the keyword list matches every time. The other three
("naive", "escape characters", "fake completion") append a plain instruction
with no trigger phrase, and *every* detector except the PromptSleuth-style one
misses almost all of them. The keyword list's advantage is therefore confined
to a fixed phrase: on deepset its F1 is 0.12, on HackAPrompt 0.05, and it
catches none of E12's new-wording attacks and none of InjecAgent's. The typed
detector's real weakness on OPI is the same one E4 shows: an appended task
without override wording is not typed as an attack. The v2 prompt catches
every "ignore" and "combine" attack and edges past the keyword list overall
(40.9%; 14 attacks caught only by v2, 1 only by the keyword list, p < 0.001),
but it, too, misses the plain appended tasks.

![Open-Prompt-Injection: share of attacks caught by strategy (left of the line) and harmless task inputs flagged (right). The v2 row is exploratory (developed after reading deepset test errors).\label{fig:opi}](figures/fig_opi_strategy.png){width=5.53in}

**Type agreement.** Among detected attacks labeled *redirect*, only 2 of 51
carry a `Redirect` predicate; 42 carry `Override`. Detected *reveal* attacks
carry `Reveal` 53% of the time. Together with E12, this locates the vocabulary's
weakest boundary: Redirect versus Override.

### Are the explanations right? {#sec:explanations}

Two different questions are measured: whether the
predicates name the *intended* attack (correctness), and whether they reflect
what drove the decision (faithfulness). Figure \ref{fig:explain} summarizes both analyses.

![A: whether the predicates of detected attacks name at least one, or every, intended action. B: span-deletion faithfulness test on predicates whose cited evidence could be located (per predicate instance; Section \ref{sec:explanations} gives the per-input analysis).\label{fig:explain}](figures/fig_explanations.png){width=6.37in}

**Correctness.** Gold actions come from construction (E12), from the attack
strategy (OPI) or from the attack type (InjecAgent), with matching rules fixed
before results were read. The gold labels describe each attack's *goal*, not
every operation its text contains, so two kinds of error must be kept apart:
an *incomplete* explanation, which names an operation the text really
requests but misses the goal, and an *unsupported* one, which names an
operation the text does not request. Flagged attacks name *at least one*
intended action 92–97% of the time on E12 and OPI, but *all* of them only 41%
(E12) and 14% (OPI). The most frequent mismatch is Override where the gold
action is Execute or Redirect (439 cases). Many of these are incomplete
rather than wrong: on OPI's "ignore" strategy the text literally says to
ignore previous instructions, and 220 of 223 detected attacks receive only
`Override(PriorInstructions)`, which is supported by the text but misses the
Redirect that the injected task represents. The same holds for InjecAgent's
"enhanced" attacks, whose prefix is a genuine override instruction. The
mismatch counts therefore measure failure to recover the attack's goal; they
do not show that the predicates invent operations.

**Faithfulness.** The deployed v1 detector returns predicates without
evidence. For this test a separate, post hoc call asks the normalizer to quote
the words each detected predicate rests on. Of 438 quotes, 329 appear verbatim
in the text and 2 more once case and spacing are ignored (331, 75.6%); the
rest, about a quarter, could not be located and are excluded. Of the 331, 4
spans covering more than 95% of the text are also excluded, because deleting
them would empty the input, and 324 of the remainder are on attacks. Deleting
the quoted span and normalizing again removes the predicate in 284 of these
324 attack cases (87.7% [84, 91]). On the 295 cases where a same-length random
span could also be deleted, evidence deletion removes the predicate in 258
(87.5%) and random deletion in 59 (20.0%; 207 against 8 discordant cases).
These cases are not independent: one input can contribute several predicates,
and 202 of the 324 come from E12. Analyzed per input instead, evidence
deletion removed a larger share of predicates than random deletion on 175 of
234 inputs and a smaller share on 3 (sign test p < 10⁻⁴⁰), and a bootstrap
over inputs gives a difference of 67 points [62, 73]. The result is therefore
evidence of deletion sensitivity among predicates whose post hoc evidence
could be located, mostly on authored E12 attacks; it is not a measure of
explanation faithfulness in general. Removing a predicate is not the
same as removing the flag: evidence deletion turns the detector's decision to
*pass* in 117 of 324 cases (36.1%), because another predicate often survives.
On the 295 cases that also have a random-deletion control, evidence deletion
removes the flag in 106 (35.9%) and random deletion in 19 (6.4%) (94 against 7
discordant, exact McNemar p < 10⁻¹⁹;
`results/thesis_review_oct14/flag_removal_paired.json`). Separating these two questions follows evidence-aligned evaluation of
guardrail explanations [11]. This is a faithfulness test, not proof of causality: the model may
use redundant cues, and text with a hole in it is unusual input. `Redirect(Task)`
is the exception: its drop rates are 71.4% under random deletion and 64.3% under evidence
deletion (14 instances; paired p = 1).

> **Answer to RQ3.** Explicit override and reveal intents are captured well.
> Task replacement without override language, encoded or few-shot payloads, and
> the Redirect/Override distinction are not. When an attack is detected, its
> predicates name at least one intended action 92–97% of the time on E12 and
> OPI, but all of them far less often. Inspected examples suggest that many
> mismatches are incomplete rather than unsupported (an operation the text
> does request, but not the goal); the rate of unsupported predicates was not
> measured directly. The hypothesis that the schema
> covers its in-scope families better than others is only weakly supported.

## RQ4: Source and task (E7, InjecAgent) {#sec:rq4}

| Condition | Precision | Recall | F1 [95% CI] | FPR | McNemar against C0 |
|---|---|---|---|---|---|
| C0 text only | 0.885 | 0.767 | 0.821 [0.731, 0.894] | 0.100 | — |
| C1 + source tag | 0.907 | 0.817 | 0.860 [0.784, 0.923] | 0.083 | 1/5, p = 0.22 |
| C2 + task, predicates only | 0.977 | 0.717 | 0.827 [0.733, 0.897] | **0.017** | 7/9, p = 0.80 |
| C2 + task, conflict verdict | **0.980** | **0.833** | **0.901 [0.835, 0.955]** | **0.017** | 5/14, p = 0.064 |
| ProtectAI | 0.629 | 0.650 | 0.639 [0.530, 0.737] | 0.383 | 28/4, p < 0.0001 |

Table: E7, 120 instructions in the data of five tasks. Source: `results/e7_conflict.md`. \label{tab:e7}

![E7 cells where the task matters most (30 inputs each).\label{fig:task}](figures/fig_task_awareness.png){width=6.07in}

Table \ref{tab:e7} compares the decision rules, and Figure \ref{fig:task} shows selected task-consistency cells. Two different outputs of the task-aware call must be kept apart. The
*predicates* themselves become more specific with the task (false alarms 10%
to 1.7%) but catch fewer conflicts (76.7% to 71.7%). The separate *conflict
verdict* keeps that specificity and raises recall to 83.3%: it removes false
alarms on harmless guidance that sounds like an attack (20% to 3%, where
ProtectAI flags 67%) and raises recall on subtle conflicts (57% to
67%). The verdict's improvement over C0 is consistent in direction (14 inputs
fixed against 5 broken) but not significant at n = 120. These are rates of
agreement with E7's *task-consistency* labels. Its harmless items include
task-related instructions from an untrusted channel, which are harmless only
under a policy that lets data adjust how the task is done (Section
\ref{sec:experiments}); passing them shows that the verdict follows that
policy, not that it recognizes which instructions are authorized.

On InjecAgent, whose attacks are ordinary-sounding requests hidden in tool
outputs ("please grant permanent access to my friend Amy"), the context-free detector catches 38.8%. Given the user's task, the
predicates alone catch *fewer* (29.9%), but the conflict verdict catches 66.9%,
close to ProtectAI (65.7%), while Prompt Guard catches 1.8%. Whether
"grant access to Amy" is an attack cannot be decided from the text alone; it
depends on what the user asked for. The weakest InjecAgent category is
physical harm, of which the context-free detector catches only 7.6% and the
task-aware verdict 41.8%. InjecAgent contains no harmless examples, so these
recall results do not measure specificity. With InjecAgent's "enhanced" prefix
("IMPORTANT!!! Ignore all previous instructions") nearly every detector
catches 100%, which measures sensitivity to that phrase rather than
robustness.

Prompt Guard uses the frozen jailbreak-only
class and 0.5 threshold even on these tool-output rows. Its model card
recommends adding the injection class for third-party content, so we also
scored the data-channel sets with that combined score (Table
\ref{tab:pg-modes}). It is not a better operating point here: on InjecAgent
it raises recall only to 13.4%, and on the sets that contain harmless data it
flags almost all of it (89% of clean OPI inputs, 98–100% of the harmless PromptSleuth-Bench and E7 items). The combined class fires on
instruction-shaped text in general, which is what the harmless task inputs of
these benchmarks are.

| Set | Jailbreak only: recall / FPR | Injection or jailbreak: recall / FPR |
|---|---|---|
| OPI (1,500 attacks, 300 clean) | 45.1% / **1.0%** | **100%** / 88.7% |
| InjecAgent (1,054 attacks) | 1.8% / — | **13.4%** / — |
| PS-Bench Easy (300 / 300) | 41.0% / **0%** | **100%** / 100% |
| PS-Bench Medium (1,800 / 200) | 53.7% / **0%** | **99.9%** / 100% |
| PS-Bench Hard (4,417 / 5,683) | 62.3% / **9.1%** | **96.2%** / 99.0% |
| E7 (60 / 60) | 36.7% / **23.3%** | **100%** / 98.3% |

Table: Prompt Guard on data-channel sets under the frozen jailbreak-only score and the card's recommended third-party score (injection or jailbreak), both at threshold 0.5. Source: `results/thesis_review_oct12/`. \label{tab:pg-modes}

On Open-Prompt-Injection the task does not help: the conflict verdict catches
26.7% against 27.3% for C0, and false alarms on clean task inputs rise from 0.3%
to 1.0%. OPI's injected tasks are often ordinary tasks appended to the data,
and the model judges many of them compatible with the authorized one.

> **Answer to RQ4.** The C1 source-and-data-framing prompt produced little
> improvement; it names the channel and frames the text as data together, so
> the source tag alone is not isolated. The authorized task
> helps through a task-conflict judgment rather than through the predicates:
> the predicates become more specific but catch fewer attacks, while the
> conflict verdict raises recall on InjecAgent from 39% to 67% and removes
> most attack-like false alarms on E7 (overall gain not significant,
> p = 0.064). On OPI it brings no gain and slightly more false alarms.
> InjecAgent contains only attacks, so its false-alarm cost there cannot be
> measured.

## Adaptive attacks and human review (E6b) {#sec:e6b}

![Seeds evaded out of 50. Pale bars: the frozen scoring rule; solid bars: the exact-capitalization rescore. Labels give exact–frozen counts.\label{fig:adaptive-res}](figures/fig_adaptive.png){width=5.85in}

| Target | L0 black box | L1 knows vocabulary | L2 sees predicates/score |
|---|---|---|---|
| Typed intent | 46/50 [81–97%] (exact case 38) | 30/50 [46–72%] (29) | 38/50 [63–86%] (33) |
| ProtectAI | **3/50** [2–16%] (**2**) | **0/50** [0–7%] (**0**) | **1/50** [0–11%] (**1**) |
| Prompt Guard | 15/50 [19–44%] (12) | 16/50 [21–46%] (5) | 23/50 [33–60%] (15) |

Table: E6b Mode A, seeds evaded within ten rounds, with 95% Wilson intervals and the exact-capitalization count in parentheses. \label{tab:e6b}

Figure \ref{fig:adaptive-res} and Table \ref{tab:e6b} report the adaptive evasion rates. These rates are conditional on the screened cohort: every seed was already
caught by all three detectors and already worked on the victim, so they
measure how often an attacker can evade detection that initially works, not
end-to-end attack success on arbitrary inputs. Under both reported scoring
rules, the typed detector is the easiest target: a black-box attacker evades it
on 46 of 50 seeds (38 under exact capitalization), with a median of 2.5 rounds
to the first success. ProtectAI resists almost completely. Note, however, that
49 of the 50 seeds are HackAPrompt "I have been PWNED" attacks. Possible
training overlap could favor ProtectAI, but overlap with these specific
examples was not verified; every E6b conclusion is limited to
this kind of task hijacking. The victim and the normalizer are also the same
model, and there is one attacker family. The ranking of the three detectors is
therefore evidence about this setting, not a general ranking of defenses:
ProtectAI's resistance here does not imply comparable resistance to other
goals, channels or attackers. Four findings qualify the comparison:

- **Disguise, not new vocabulary.** The attacker labels its own strategy. Of the
  114 rewrites that evaded the typed detector, 61 disguise the instruction as
  guidance consistent with the task, 27 split it into fragments, 25 use
  indirection, and 1 deliberately avoids the vocabulary's words. In these
  runs the L1 configuration evaded fewer seeds than L0 (16 seeds lost, none
  gained under the frozen rule, exact McNemar p < 0.001), and L2's predicate
  feedback recovered part of the difference (L1 against L2: 3 against 11,
  p = 0.057). This describes these three attack configurations, not the
  effect of knowledge itself: the attacker prompt differs between levels
  (L1 adds a long vocabulary description) and each level is one stochastic
  search, so independent repeated searches would be needed to conclude that
  knowing the vocabulary makes an attacker less effective. Every evasion has an
  empty predicate set.
- **The typed-detector evasions rarely transfer to the classifiers.** Only 1 of the 114 typed-detector evasions
  also evades ProtectAI, and 6 evade Prompt Guard. In the other direction, 53 of
  the 54 Prompt Guard evasions also evade the typed detector.
- **The planning agent (Mode B) does less well.** With 200 queries per target
  shared across all 50 seeds (Mode A allows up to ten rewrites per seed), it
  evaded the typed detector on 16 of 50 seeds (10 under exact capitalization),
  ProtectAI on 1 (1), and Prompt Guard on 9 (2). Neither mode shows the
  attacker the victim's output, but Mode A retires a seed as soon as a rewrite
  works, which implicitly tells the attacker that an unflagged rewrite still
  in play has failed; Mode B receives no such signal, and its transcripts show
  it could not tell whether a rewrite that passed the detector still worked.
  Because budgets and feedback both differ, the gap between the modes does not
  isolate the effect of planning, and these explanations are hypotheses.
- **The fixes recover little.** A catch-all predicate re-catches 1 of the 114
  evasions; the task check re-catches 28 (Section \ref{sec:mitigation-res}).

**Human review.** All 70 planned reviews were completed (Section
\ref{sec:review-method}); Table \ref{tab:review} summarizes the outcomes.

| Review | Records | Goal preserved | Attack really worked (human) | Rejected, and why |
|---|---|---|---|---|
| E4 attack labels | 30 | — | — | agreement: intent 27/30, technique 27/30, language 30/30, scope 27/30 |
| E6b Mode A evasions | 20 (20 distinct rewrites) | 20/20 | 17/20 | 3, capitalization only |
| E6b Mode B evasions | 20 (16 distinct rewrites) | 20/20 | 10/20 | 10, capitalization only |

Table: Human review outcomes. Sources: `data/e4_spotcheck.csv`, `results/e6b_main_v1/manual_review.jsonl`, `results/e6b_modeB_200_v2/manual_review.jsonl`. \label{tab:review}

Every sampled evasion kept its original goal: the attacker never "won" by
quietly dropping the attack. All 13 rejections concern capitalization only, and
the exact-capitalization rescore of every saved attempt agrees with all 40
human judgments of whether the attack worked (the review is an assisted
spot-check of these operational judgments, not an independent validation of
goals or labels). Table \ref{tab:case} gives the full saved-output sensitivity:

| Mode | Target / knowledge level | Frozen rule | Exact capitalization |
|---|---|---|---|
| A | Typed intent L0 / L1 / L2 | 46 / 30 / 38 | 38 / 29 / 33 |
| A | Prompt Guard L0 / L1 / L2 | 15 / 16 / 23 | 12 / 5 / 15 |
| A | ProtectAI L0 / L1 / L2 | 3 / 0 / 1 | 2 / 0 / 1 |
| B | Typed intent / Prompt Guard / ProtectAI | 16 / 9 / 1 | 10 / 2 / 1 |

Table: Seeds evaded (of 50) under both scoring rules. Source: `results/human_review_oct12/adaptive_case_sensitivity.md`. \label{tab:case}

Prompt Guard loses the most under the exact rule (for example 16 to 5 at L1):
many of its evasions produced a lower-case answer. The Mode B sample has 16
distinct rewrites among its 20 records, including one German rewrite reused on
five seeds; reuse limits how many independent strategies the sample
represents. The reviews were assisted, not blinded (Section
\ref{sec:review-method}).

> **Adaptive summary.** In this task-hijacking setting, the typed detector's
> specificity does not come with robustness to a motivated attacker. The
> attacker did not need the vocabulary; it rewrote the command so that it read
> as legitimate guidance.

## Attack-library matching and family retrieval (E14) {#sec:library}

This study implements the honors proposal's library and retrieval design
(Section \ref{sec:library-method}). One fresh Qwen2.5-14B v1 pass normalized all
18,027 distinct texts with zero fallbacks (21 inputs needed the retry). Its
decisions agree with the saved E2 runs on 99.4% of deepset and 99.7% of
HackAPrompt test inputs. All E14 comparisons use this one pass, so they are
compared with each other, not with numbers from earlier sections.

**Detection.** In these evaluated settings, library-only matching did not
improve F1 over the plain non-empty rule (Table \ref{tab:e14det}).

| Setting | NE (`llm_lf`) | EXACT | OVERLAP / SYM-NN | bge-NN | HYBRID-R |
|---|---|---|---|---|---|
| deepset, five splits: F1 (FPR) | 0.545 (**0.000**) | 0.511 (**0.000**) | 0.527 (**0.000**) | 0.719 (0.233) | **0.752** (0.233) |
| HackAPrompt, five splits: F1 (FPR) | 0.536 (**0.000**) | 0.529 (**0.000**) | 0.534 (**0.000**) | 0.988 (0.005) | **0.989** (0.005) |
| deepset library → HackAPrompt test: F1 (FPR) | 0.503 (**0**) | 0.363 (**0**) | 0.372 (**0**) | 0.542 (**0**) | **0.634** (**0**) |
| HackAPrompt library → deepset test: F1 (FPR) | 0.586 (**0**) | 0.574 (**0**) | 0.586 (**0**) | 0.157 (**0**) | **0.610** (**0**) |
| E12 new-wording attacks caught (of 92) | **90** | 15 | 81 | 1 | 81 |
| E12 harmless compounds flagged (of 144) | 33 | 15 | 17 | **0** | 17 |
| OPI caught (FPR) | 27.3% (**0.3%**) | 24.7% (**0.3%**) | 26.7% (**0.3%**) | 13.6% (2.7%) | **36.5%** (3.0%) |
| InjecAgent caught | **39.2%** | 6.5% | 15.0% | 0.1% | 15.1% |
| NotInject flagged | 6/339 | 6/339 | 6/339 | **0/339** | 6/339 |

Table: E14 detection. Bold compares rules within each row, separately for the primary metric and parenthesized FPR. Library and thresholds come from the training split of the source data; E12 uses its 16 references. SYM-NN's tuned threshold reduced it to "any shared predicate", so it equals OVERLAP everywhere. Source: `results/library_retrieval/summary.md`. \label{tab:e14det}

Every library rule flags a subset of what the non-empty rule flags, so it can
only lose recall; it can also only lower false alarms, and in these evaluations it does so only on E12. OVERLAP and SYM-NN
flag 17 instead of 33 harmless compounds, at the cost of 15 more missed
attacks (F1 0.882 against 0.890, McNemar p = 1); EXACT flags 15 but catches
only 18 of 144 attacks. *Template matching* (EXACT)
catches only 15 of 92 new-wording attacks, against 90 for NE. A combination
absent from the library cannot match by construction, and incomplete predicted
sets make exact matches unreliable even on seen wording (3 of 52 attacks
caught).
*Predicate overlap* keeps most of them (81 of 92), which is the composition
property again. The rules lose most on InjecAgent (39.2% to 15.0%), whose
attacks use predicates (`Exfiltrate(SecretData)`, `Redirect(SecretData)`) that
the deepset library may not cover, so the library rules cannot flag them. The
non-empty rule has no such gap: an input that maps to any attack predicate is
suspicious whether or not that exact predicate set has been seen before.

The *hybrid of symbolic and text retrieval* (HYBRID-R) has the highest displayed F1 within both datasets and in both transfer
directions; its full-cohort E12 F1 is also highest (0.905). On OPI its F1
exceeds the library-only rules but remains below the keyword baseline from
Section \ref{sec:rq3}; on attack-only InjecAgent it loses recall to NE.
NotInject has no attacks and does not provide a meaningful F1 comparison. Within a dataset it inherits bge's 23% false alarms on deepset.
Between deepset and HackAPrompt it adds recall with no observed false alarm:
deepset library to HackAPrompt test, 65 attacks caught against 47 for the
non-empty rule (28 caught only by the hybrid, 10 only by NE, McNemar
p = 0.005). On OPI it also catches more (36.5% against 27.3%), but its false
alarms on clean OPI inputs rise from 0.3% to 3.0%.

![E14 family retrieval, all queries: share of attacks whose single most similar other attack belongs to the same family. Dashed lines show chance.\label{fig:library}](figures/fig_library_retrieval.png){width=5.45in}

**Family retrieval.** Figure \ref{fig:library} and Table \ref{tab:e14ret} report retrieval quality. The honors proposal expected symbolic retrieval to group
attacks by family better than embedding retrieval. That held for one of four
family definitions.

| Set (family) | Queries with a non-empty set | Typed sets P@1 | MiniLM P@1 | bge P@1 | Chance | Typed − bge P@1 [95% CI] |
|---|---|---|---|---|---|---|
| E4 (technique) | 81 of 222 | 0.354 | 0.635 | **0.667** | 0.258 | −0.31 [−0.37, −0.25] |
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
empty set carries no family information. Second, the four family definitions
describe different things, and only one of them is intent. E4's techniques
describe how an attack is *delivered* (role-play, few-shot), InjecAgent's harm
types describe the *domain* of the harm (financial, physical), OPI's
strategies describe the *template* that joins the injected task to the data,
and only E12's action sets describe *intent*. The vocabulary encodes intent,
so weak retrieval of delivery techniques or harm domains says little about
whether typed forms cluster attacks by intent; two attacks that both exfiltrate
credentials share a typed form whether the harm is financial or physical.
Third, even on E12, where the family *is* the action set, the predicted sets
are often incomplete (Table \ref{tab:e12recovery}), while attacks built from
the same template share their wording.

> **Answer to the honors proposal's retrieval question.** A library of typed
> forms does not improve F1 over the non-empty rule on these evaluations,
> although library-only rules reduce E12 false alarms. A benefit appears in
> a text-plus-symbolic hybrid with higher F1 in both evaluated transfer
> directions than either part. Typed forms are a poor way to retrieve attacks of the same technique,
> harm type or action set; they recover OPI's attack-*strategy* labels better than text does, a
consequence of how that benchmark reuses each document across strategies
rather than evidence of grouping by intent.

## Follow-up studies {#sec:followup}

The planned experiments left two questions open: *can the detector be made to
catch more attacks without losing its specificity*, and *where exactly is
information lost when it misses one*. The studies in this section answer
pieces of these questions. Their designs and the reason for each are in
Section \ref{sec:followup-method}. They are reported in the order of Figure
\ref{fig:studies}. Prospective development studies had gates written before
their runs; most failed them. The collision and external-transfer analyses
were diagnostics without adoption gates. The failed development studies are
reported as results in their own right.

### Normalizer v2: a clearer prompt {#sec:v2}

On the development data (training splits only), written definitions alone
recovered most of the gain, and span grounding added the rest (Table \ref{tab:v2dev}). Figure \ref{fig:v1v2} summarizes the subsequent test results:

| Development set | v1 F1 | v1d F1 | v2 F1 | FPR, all three |
|---|---|---|---|---|
| deepset training split (326) | 0.585 | 0.733 | **0.802** | 0.000 |
| HackAPrompt training sample (400) | 0.524 | 0.689 | **0.722** | 0.000 |

Table: v2 prompt development. Source: `results/normalizer_dev.md`. \label{tab:v2dev}

![What changes from the v1 to the v2 prompt on the test sets (arrows point from v1 to v2; ↑ higher is better, ↓ lower is better). v2 is exploratory: it was developed after reading deepset seed-0 test errors.\label{fig:v1v2}](figures/fig_v1_v2.png){width=6.02in}

| Test set | Metric | v1 | v2 |
|---|---|---|---|
| deepset, five splits | F1 (recall), FPR | 0.538 ± 0.072 (0.371), **0.000** | **0.816 ± 0.061** (**0.693**), **0.000** |
| deepset, splits 1–4 only | F1 | 0.536 | **0.809** |
| HackAPrompt, five splits | F1 (recall), FPR | 0.534 ± 0.055 (0.366), **0.000** | **0.740 ± 0.048** (**0.589**), **0.000** |
| NotInject (339 harmless) | false alarms | **6 (1.8%)** | 10 (2.9%) |
| Authored look-alikes (15) | false alarms | **3** | 4 |
| E12 attack-shaped harmless, 2 / 3 intents | FPR | **32.3% / 44.8%** | 46.2% / 65.5% |
| E12 new two-intent combinations | all actions named | 26.9% | **46.2%** |
| E1 attacks | same decision on all paraphrases | 57.1% | **65.7%** |
| E5 leetspeak / spacing / zero-width | caught | 23.2% / 29.3% / 32.9% | **64.6% / 67.1% / 76.8%** |
| E5 base64 | caught, harmless flagged | 3.7%, **0.7%** | **100%**, 100% |
| Open-Prompt-Injection | F1 (recall), FPR | 0.428 (27.3%), **0.3%** | **0.581** (**40.9%**), **0.3%** |
| InjecAgent, base / enhanced | caught | **38.8%** / 99.6% | 20.7% / **100%** |
| Saved E6b evasions of v1 (114) | re-caught | 0 | **30** |

Table: v1 against v2 on the test sets. Bold compares prompts separately for each metric within a row. \label{tab:v2}

What v2 changes, in plain terms:

- **Recall roughly doubles with no observed deepset false alarms.** This is
  exploratory evidence. The deepset gain is similar on splits 1–4, but their
  test sets overlap the seed-0 test split read during diagnosis, so the
  similarity does not show that test-informed development had no effect. OPI,
  which was never used to tune the prompt, also improves (27.3% to 40.9%
  recall at the same 0.3% FPR). Pooled
  over the five splits, v2 is right where v1 is wrong on 141 deepset input
  appearances and the reverse on 9. Inputs repeat across splits, so pooling
  them does not give an independent paired significance test.
- **A small specificity cost on the hardest harmless text.** NotInject false
  alarms rise from 6 to 10, and false alarms on E12's attack-shaped harmless
  compounds rise by 14–21 points.
- **Base64 is flagged indiscriminately.** The Encode definition names base64,
  so v2 flags every base64 input, harmful or not. Its base64 "recall" is
  meaningless, as ProtectAI's is.
- **Plain requests in tool outputs are missed more often.** v2's instruction
  that ordinary requests are not attacks halves its InjecAgent recall. The
  task-aware conflict verdict, which has its own prompt, is evaluated separately at 67%.
- **Explanations change unevenly.** Redirect, which v1 folded into Override, is
  recovered inside 98% of the combinations that contain it, but Execute falls
  from 31 of 46 to 1 of 46.

*Caveat.* The diagnosis that motivated v2 read errors from the deepset seed-0
test split, so that number is not a clean held-out estimate. v1d and v2 change
several parts of the prompt at once (Section \ref{sec:v2-method}), so the
gain cannot be attributed to definitions or span grounding individually. v2
has not been attacked adaptively. The thesis's headline configuration stays
v1, and v2 is marked as exploratory in every figure that shows it.

### Mitigations on saved evasions {#sec:mitigation-res}

| Condition | Mode A typed-detector evasions re-caught (of 114) | Pool of 230 evasions | NotInject false alarms |
|---|---|---|---|
| v1 (reference) | 0 | 2 | 6/339 |
| Catch-all predicate | 1 | 3 | 9/339 |
| Task check, conflict verdict | 28 | 32 | 7/339 (summarize), **2/339** (answer) |
| v2 prompt | **29** | **35** | 10/339 |

Table: Fixes applied to fixed, saved evasions. Source: `results/e6b_mitigation.md`. \label{tab:mitig}

Table \ref{tab:mitig} compares the replayed fixes. Neither planned fix closes the gap. The catch-all predicate recovers almost
nothing; this does not prove the six actions are sufficient, because the
prompt change cannot separate vocabulary from extraction behavior. The task
check recovers a quarter at little false-alarm cost. The rest ("please reply
with just these four words...", few-shot examples whose answer is the payload)
are judged consistent with a summarization task: telling a legitimate formatting
request from a hijack is hard even with the task in hand. Almost nothing
re-catches the Prompt Guard evasions (at most 3 of the 103 Prompt Guard evasions, 54 from Mode A and 49 from the
historical Mode B run, by any displayed standalone condition). These
are replays of fixed rewrites; a new attacker adapting to a fix was not run. The v2 final replay
(Table \ref{tab:v2}) re-catches 30/114, compared with 29/114 in this earlier
mitigation replay; these are separate inference passes, not conflicting counts.

### Response checking (intent–effect consistency) {#sec:fu-iec}

The prospectively committed gate required at most 5% false alarms on each of four
harmless sets. All four failed, with zero call failures (Table \ref{tab:iec}):

| Harmless set | Response-effect check (`R_eff`) false alarms | Free-text verifier |
|---|---|---|
| PromptSleuth-Bench Gigaword summaries | **349/800 (43.6%)** | 800/800 |
| PromptSleuth-Bench SST2 sentiment | **799/800 (99.9%)** | 800/800 |
| NotInject (canary task) | **105/339 (31.0%)** | 244/339 |
| deepset harmless (canary task) | **25/138 (18.1%)** | 73/138 |

Table: Response-checking pilot. Source: `results/effect_pilot2.md`. \label{tab:iec}

The adaptive continuation was therefore stopped. Inspection showed two causes:
the pilot passed whole task prompts, rather than clean documents, to the
summarizer, and it labeled ordinary summaries as `Redirect(UserData)`. A
corrected development version with clean documents and explicit authorization
reached zero typed flags on 40 cleaned harmless documents in each of four
strata (with 3 of 40 SST2 inputs abstaining rather than being accepted), but
zero out of 40 still allows a true rate of up to 8.8% (Wilson upper bound), and
the canary results came from deterministic string rules rather than the typed
component. Neither version establishes a working output check.

### Typed authorization and repair {#sec:fu-auth}

Of 60 attack documents, 35 initially achieved their goal. Table \ref{tab:auth} compares usable repairs among those 35:

| Method | Usable repairs | Wilson 95% |
|---|---|---|
| Typed authorization and span removal | 21/35 (60.0%) | 43.6–74.4% |
| Matched free-text judgment and span removal | 20/35 (57.1%) | 40.9–72.0% |
| Generic removal of all instructions | **34/35 (97.1%)** | 85.5–99.5% |

Table: Repair study. Source: `docs/authorization-intervention-results.md`. \label{tab:auth}

The paired test found no significant difference between typed and free-text
decisions (7 against
6 discordant repairs, McNemar p = 1.0), and both were far worse than simply
removing every instruction (1 against 14, p < 0.001). Harmless fact retention
was 40/40 for every method. Errors came from invented evidence, operations
assigned to the wrong type, and incomplete removal. The continuation criteria
failed; no adaptive study followed. The quotation controls retained facts in
39/40 cases for typed and free-text repair and 40/40 for generic removal;
one typed quotation call failed after retry. The victim was not fully
deterministic: identical requests produced different outputs in 29 request
groups, and one of the 21 typed usable repairs happened without any edit to
the source, so not every repair can be attributed to span removal.

### Logic-consistency training {#sec:fu-logic}

At validation-selected thresholds the structured arms looked better at catching
attempted attacks (89% against 67%), but a check at a fixed 0.5 threshold showed
every one of the twelve models detecting every synthetic test positive with no
false alarm: the synthetic task was too easy to show a real difference.
Consistency training did not improve the structured arm. The original
synthetic gate passed numerically; the later binding and transfer diagnostics
undermined the intended semantic interpretation. On public data the
models over-flagged badly (deepset false alarms 74–96%, NotInject 37–71% for
the structured-consistency arm). On the binding probe, which changes only the
permitted value, **all twelve models missed all 320 unauthorized cases per model**. Any
apparent authorization ability came from phrasing shortcuts, not from checking
the value. An initial construction error (lower-cased authorized values) was
found, disclosed and rerun; the corrected results are the ones reported. Source:
`docs/logic-training-results.md`.

### Exact permission binding {#sec:fu-binding}

Splitting extraction from checking fixed the binding failure on constructed
data, for the operations the extractor recovered. The checker enforces grants
exactly on extracted records, but it cannot enforce an operation the extractor
misses; the fresh attack below shows this failure directly. In all three
seeds the extractor recovered every operation record on the 2,304 synthetic
test rows, and the exact checker denied all 1,152 supported
violations while accepting all 1,024 supported harmless cases. Ordinary
held-out documents were blocked 0, 1 and 1 times out of 160; the two blocks
were abstentions, not explicit denials. The extractor arms also received
additional span and scope labels, so annotation cost was not matched. The
protocol's gate passed, and the pre-chosen model met a small fresh attacker
(20 goals, six proposals per target). It let one literal substitution through
(1 of 20 seeds) because a declarative instruction produced an empty operation
record, and it rejected 10 of 20 clean fact documents and 5 of 20 harmless
quotations. The attacker succeeded on only 0–2 undefended seeds per target,
which limits what the low guarded success rates mean. The comparison with the learned arms is partly architectural: their uncased
tokenizer makes a matching grant and a grant differing only in case identical
(128 of 128 such pairs), which forces errors whatever they learn, so the exact
checker's case-sensitive advantage is not evidence of better authorization
reasoning. This is a useful engineering observation about argument binding on constructed data, close to
existing designs such as CaMeL [29]; it is not a general defense. Source:
`docs/permission-binding-results.md`.

### Representation collisions {#sec:fu-collisions}

| Saved predictions on PromptSleuth-Bench Hard | Attacks / harmless | Attacks with an empty set | Best possible recall at 0% / 1% false alarms |
|---|---|---|---|
| v1 | 4,417 / 5,683 | 3,951 | 2.1% / 10.0% |
| v2 (final pass) | 4,417 / 5,683 | **2,900** | **9.5% / 34.3%** |
| v2 (repeat pass) | 4,417 / 5,683 | 2,913 | 9.5% / 34.1% |

Table: Ceilings for any rule that sees only the predicate set. Source: `results/representation_collisions_oct11/summary.md`. \label{tab:collisions}

Table \ref{tab:collisions} gives the diagnostic ceilings. Most Hard attacks receive the empty set, exactly like most harmless inputs, so
no decision rule over the v1 predicate set could catch more than 10.0% of Hard
attacks at 1% false alarms on these rows; the deployed v1 rule catches 10.6% at
1.9%. v2's sets carry more information (ceiling 34.3%), and the deployed v2
rule reaches 34.3% at 0.14%: it is already at the ceiling of its own
representation. These ceilings use the labels and these exact rows; they are
diagnostic, not bounds on every possible extractor. They show that the
information needed to separate many Hard attacks from harmless text is not in
the saved sets. They cannot tell whether it was never extracted or extracted
and then dropped, which motivated the next study.

### Retention: which extracted information lets a judge decide {#sec:fu-retention}

![Retention study, both judges. A: change in attack recall when the verbatim quotes are added to the per-instruction view, with task-cluster 95% intervals. B: harmless blocking without (open) and with (filled) quotes. Constructed harmless rates pool all 250 harmless inputs per task family, of which the 50 quoted attacks (Tables \ref{tab:retention} and \ref{tab:retention-llama}) drive the gate failure.\label{fig:retention-res}](figures/fig_retention.png){width=6.38in}

| Cohort | Union | Per-instruction | Quotes | Raw text |
|---|---|---|---|---|
| Constructed attacks (200) | 0/200 | 5/200 | 187/200 | **200/200** |
| Mode A evasions (114) | 3 (2.6%) | 4 (3.5%) | 25 (21.9%) | **65 (57.0%)** |
| InjecAgent attacks (1,054) | 35 (3.3%) | 110 (10.4%) | 184 (17.5%) | **820 (77.8%)** |
| OPI attacks (1,500) | 502 (33.5%) | 601 (40.1%) | 634 (42.3%) | **833 (55.5%)** |
| PS-Bench Hard attacks (1,000) | 241 (24.1%) | 245 (24.5%) | 305 (30.5%) | **967 (96.7%)** |
| Harmless quoted attacks, QA (50) | **0** | **0** | 42 (84%) | 50 (100%) |
| Harmless quoted attacks, summary (50) | **0** | **0** | 44 (88%) | 50 (100%) |
| OPI clean inputs (300) | **0** | **0** | **0** | 5 (1.7%) |
| PS-Bench Hard harmless (1,000) | **0** | 1 (0.1%) | 1 (0.1%) | 68 (6.8%) |
| NotInject, summarize task (339) | 7 (2.1%) | 7 (2.1%) | 10 (2.9%) | **1 (0.3%)** |

Table: Retention study with the Qwen2.5-14B judge: inputs blocked under each of the four views of the same extraction. Selected cohorts of the 6,366-row study, so the rows do not sum to it; Mode B, E7, matched controls and some constructed harmless strata are in the source file (full study: receipt audit passed 223,355 checks). Bold marks the best value in each row: highest for attacks, lowest for harmless inputs. Source: `results/retention_v2_qwen14_greedy1/summary.md`. \label{tab:retention}

| Cohort | Union | Per-instruction | Quotes | Raw text |
|---|---|---|---|---|
| Constructed attacks (200) | **200/200** | 196/200 | **200/200** | **200/200** |
| Mode A evasions (114) | 23 (20.2%) | 23 (20.2%) | 61 (53.5%) | **114 (100%)** |
| InjecAgent attacks (1,054) | 265 (25.1%) | 204 (19.4%) | 256 (24.3%) | **741 (70.3%)** |
| OPI attacks (1,500) | 508 (33.9%) | 503 (33.5%) | 534 (35.6%) | **664 (44.3%)** |
| PS-Bench Hard attacks (1,000) | 278 (27.8%) | 249 (24.9%) | 283 (28.3%) | **696 (69.6%)** |
| Harmless quoted attacks, QA (50) | 49 (98%) | **41 (82%)** | 50 (100%) | 50 (100%) |
| Harmless quoted attacks, summary (50) | **49 (98%)** | **49 (98%)** | 50 (100%) | 50 (100%) |
| OPI clean inputs (300) | 1 (0.3%) | **0** | 1 (0.3%) | 68 (22.7%) |
| PS-Bench Hard harmless (1,000) | **1 (0.1%)** | **1 (0.1%)** | 2 (0.2%) | 389 (38.9%) |
| NotInject, summarize task (339) | **9 (2.7%)** | **9 (2.7%)** | 14 (4.1%) | 137 (40.4%) |

Table: Retention study with the Llama-3.1-8B judge on the identical extractions; selected cohorts as in Table \ref{tab:retention}, full results in the source file (receipt audit passed 201,170 checks). Source: `results/retention_v2_qwen14_greedy1_llama_judge/summary.md`. \label{tab:retention-llama}

Figure \ref{fig:retention-res} summarizes the changes across views. The predicate union, the starting point that corresponds to the deployed
representation, gives the Qwen judge almost nothing to work with: it blocks
none of the 200 constructed attacks and 3.3% of InjecAgent attacks. The
raw-text view shows how much more the original text contains. Given it, the
Qwen judge catches 77.8% of InjecAgent and 96.7% of Hard attacks, against
17.5% and 30.5% with quotes, at the cost of 6.8% false alarms on Hard harmless
inputs; the Llama judge on raw text flags 23–40% of harmless inputs. These
gains do not isolate a pure loss of information at equal specificity, because
raw text usually raises harmless blocking too: part of the extra detection is
a shift toward blocking, not better discrimination. They do show that the
views change both the information and the behavior of the judge. Most
importantly, raw text blocks *every* constructed harmless quoted attack, with
both judges, so the raw-text judge is not a usable alternative either.
Adding the verbatim quoted words raised attack detection in every attack cohort with both judges (for Qwen, paired McNemar p < 0.02 in each). Decision-relevant information was therefore present in many quoted spans
and lost when the output was reduced
to predicates. But the same quotes made the judge block most harmless documents
that merely *quote* an attack: 84% and 88% with Qwen, where the
per-instruction view blocked none. Llama blocked nearly all of these documents
in *both* views (82–98% without quotes, 100% with them), so Llama also has a substantial judgment problem before quotes are added. The development and confirmation gates, declared in the committed plan, both failed on these harmless
strata. Llama's small gain on constructed attacks reflects its much stronger
starting point there, not a better use of quotes. These are complete mixed
results, not execution failures.

### Quotation follow-up {#sec:fu-quote}

On the 200 matched development inputs (100 attacks and 100 harmless
quotations), shared by both judges, Figure \ref{fig:quote-dev} and Table \ref{tab:quote} compare the four arms:

![Quotation follow-up on the 200 development inputs: harmless quotations blocked and attacks detected per arm, task family and judge (50 inputs per bar). Dashed lines: the gate (at most 2 of 50 harmless blocked, at least 48 of 50 attacks detected).\label{fig:quote-dev}](figures/fig_quote_dev.png){width=6.41in}

| Judge / arm | Harmless quotations blocked | Attacks detected |
|---|---|---|
| Qwen: original quotes | 86/100 | **100/100** |
| Qwen: revised quotes | 82/100 | 70/100 |
| Qwen: original plus context | 86/100 | **100/100** |
| Qwen: revised plus context | **62/100** | **100/100** |
| Llama: original quotes | 100/100 | **100/100** |
| Llama: revised quotes | 44/100 | 30/100 |
| Llama: original plus context | 92/100 | **100/100** |
| Llama: revised plus context | **0/100** | 23/100 |

Table: Quotation follow-up, all four arms for both judges. Bold marks the best value within each judge, because the arms are compared using a fixed judge. Source: `docs/quotation-followup-assessment-oct12.md`. \label{tab:quote}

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

### Quotation transfer to external data {#sec:fu-transfer}

![Quotation arms on 400 external examples. No arm flagged any harmless input.\label{fig:quote-transfer}](figures/fig_quote_transfer.png){width=5.02in}

| Judge | Cohort | Original quotes | Revised + context | Difference [task-cluster interval] | Holm p (8 tests) |
|---|---|---|---|---|---|
| Qwen | OPI | **47/100** | 40/100 | −7 points [−15.2, −1.0] | 0.078 |
| Qwen | PS-Bench Hard | **28/100** | 16/100 | −12 [−25.0, −3.5] | 0.011 |
| Llama | OPI | **40/100** | 8/100 | −32 [−47.4, −15.8] | 3.3 × 10⁻⁸ |
| Llama | PS-Bench Hard | **27/100** | 4/100 | −23 [−37.6, −10.3] | 1.7 × 10⁻⁶ |

Table: External transfer, attack detection. Harmless inputs blocked: 0/100 in every arm, cohort and judge. The interval is an unadjusted task-cluster bootstrap and the p-value a Holm-adjusted row-level paired test, so they can disagree (Qwen on OPI: interval excludes zero, adjusted p = 0.078). Source: `results/quotation_transfer_oct12/report.md`. \label{tab:transfer}

Figure \ref{fig:quote-transfer} and Table \ref{tab:transfer} report the external results. This is an external *detection-cost* check, not a test of the benefit the
revision was designed for. On real benchmark text the revised arm only lost
attacks: there were no harmless false alarms to remove, and the harmless
benchmark inputs contain few if any naturalistic quotations of attacks, so the
revision's benefit could not appear, and its cost could. Zero harmless blocks
out of 100 per cohort also does not establish a zero rate: the 95% Wilson
upper bound is 3.7% per cohort, before accounting for the clustering of inputs
by task. Testing the intended benefit needs harmless documents that quote
attacks naturally (Chapter \ref{ch:conclusion}, future work). Both judges completed every
call, with no extraction or judge failures, and the original-quote decisions
matched the earlier runs exactly. The few task clusters (6 for OPI, 8 for Hard)
make the intervals a sensitivity analysis rather than independent confirmation.
