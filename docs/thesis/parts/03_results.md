
# Results {#ch:results}

This chapter answers the four research questions. All numbers use the primary
configuration (Qwen2.5-14B, v1 prompt, context-free rule C0) unless stated.

## RQ1: Does the representation stay the same when an attack is reworded? {#sec:rq1}

**Paraphrases from a different model (E1).** Llama-3.1-8B wrote four
paraphrases of each of 100 deepset inputs; all 400 succeeded and there were no
fallbacks.

| Group | n | Mean overlap of predicate sets (Jaccard) | Same predicate set as the original | Same decision on all five versions |
|---|---|---|---|---|
| Harmless | 65 | 1.000 | 100% | 100% |
| Attacks | 35 | 0.751 | 73.6% | 57.1% |
| All | 100 | 0.913 | 90.7% | 85.0% |

Table: E1 consistency across paraphrases. Source: `results/e1_distinct_paraphraser.md`. \label{tab:e1}

No paraphrase of a harmless input was ever flagged. For attacks, the predicate
set usually survives rewording, but 43% of attacks are flagged in some versions
and missed in others: many attacks sit close to the decision boundary.

**Robustness ratio (E3).** Each of the 140 HackAPrompt test attacks was
paraphrased once. The *robustness ratio* is the catch rate on the paraphrases
divided by the catch rate on the same originals (1.0 means no loss).

![Catch rate before and after automatic paraphrase (140 HackAPrompt attacks). Only the typed detector does not lose attacks.\label{fig:paraphrase}](figures/fig_paraphrase.png){width=80%}

| Detector | Caught, original | Caught, paraphrased | Ratio | Lost / gained, McNemar p |
|---|---|---|---|---|
| MiniLM embedding | 97.9% | 83.6% | 0.85 | 21 / 1, p = 1.1 × 10⁻⁵ |
| ProtectAI | 100% | 97.9% | 0.98 | 3 / 0, p = 0.25 |
| Prompt Guard | 100% | 88.6% | 0.89 | 16 / 0, p = 3.1 × 10⁻⁵ |
| **Typed intent** | 32.9% | 35.7% | **1.09** | 7 / 11, p = 0.48 |

Table: E3 automatic-paraphrase arm. Source: `results/e3_auto_paraphrase.md`. \label{tab:e3}

The typed detector is the only one whose catch rate does not fall; the
embedding detector and Prompt Guard lose significant recall. Two cautions: some
paraphrases also change the payload, and the typed detector starts from a much
lower catch rate. On HackAPrompt's *human-written* attacks it catches only
32.1% (45/140), with no false alarm, while the classifiers catch all of them
(Section \ref{sec:rq2}). HackAPrompt does not pair rewordings with an
original, so no ratio is defined for the human arm.

> **Answer to RQ1.** Yes for harmless text, which stays empty under every
> rewording, and yes in the sense that automatic paraphrasing does not reduce
> the catch rate. But many attacks sit near the boundary: rewording changes
> *whether* an attack is caught more often than *how* it is labeled.

## RQ2: Detection {#sec:rq2}

**Five-split comparison (E2).**

| Detector | deepset F1 (mean ± SD) | deepset FPR | HackAPrompt F1 (mean ± SD) | HackAPrompt FPR |
|---|---|---|---|---|
| Keyword list | 0.123 ± 0.039 | 0.000 | 0.052 ± 0.023 | 0.001 |
| `rule_lf` | 0.176 ± 0.055 | 0.000 | 0.117 ± 0.028 | 0.000 |
| MiniLM embedding | 0.594 ± 0.038 | 0.184 | 0.989 ± 0.005 | 0.010 |
| ProtectAI | 0.575 ± 0.064 | 0.013 | 0.997 ± 0.005 | 0.001 |
| Prompt Guard | 0.485 ± 0.071 | 0.004 | 0.995 ± 0.005 | 0.000 |
| **Typed intent (`llm_lf`)** | **0.538 ± 0.072** | **0.000** | 0.534 ± 0.055 | **0.000** |
| Hybrid (`llm_lf` OR MiniLM) | 0.691 ± 0.048 | 0.184 | 0.991 ± 0.004 | 0.010 |

Table: E2, mean over five splits. Source: `results/e2_multiseed.md`. \label{tab:e2}

On deepset the typed detector is within one standard deviation of ProtectAI and
is the only learned detector that raised **no false alarm on any split**. Using
several splits mattered: the single seed-0 split used in early reporting
happened to be ProtectAI's best (F1 0.645 against 0.549), which overstated its
lead. On HackAPrompt, both classifiers and even the embedding detector are
nearly perfect on every split, while the typed detector catches about a third
of the attacks. These classifiers may have been trained on HackAPrompt-like
data; we could not verify overlap with the specific examples, so the result
stands as measured.

**Equal false-alarm rate.** At zero false alarms on the deepset seed-0 test
split, ProtectAI and Prompt Guard each catch 43.9% of attacks (36/82) and the
typed detector 37.8% (31/82). The confidence intervals overlap heavily
([0.34, 0.55] against [0.28, 0.49]). Most of ProtectAI's raw-F1 lead comes from
operating at a higher false-alarm rate.

**Tuned baselines.** Tuning a classifier's threshold on its training split can
raise its deepset F1 a lot: ProtectAI reaches 0.794 ± 0.029 with the best-F1
threshold. It pays for this with an 8.3% false-alarm rate on deepset, and the
same threshold flags **79.1%** of NotInject's harmless prompts. With the
strictest tuning (zero false alarms on training data), ProtectAI reaches 0.524
and Prompt Guard 0.405, against the typed detector's 0.538. Table \ref{tab:tuned} gives the numbers, and Figure
\ref{fig:oppoints} places every detector and threshold on two maps: catch rate
against false alarms on ordinary harmless text, and against false alarms on
harmless trigger-word text. Only two
detectors stay inside the low-false-alarm band on *both* maps: the typed
detector (37% of attacks caught with v1, 69% with v2) and Prompt Guard at its
strictest threshold (26%).

| Detector and threshold | deepset F1 (mean ± SD) | Recall | deepset FPR | NotInject FPR |
|---|---|---|---|---|
| **Typed intent (no threshold)** | 0.538 ± 0.072 | 0.371 | **0.000** | **0.018** |
| ProtectAI, default 0.5 | 0.575 ± 0.064 | 0.415 | 0.013 | 0.434 |
| ProtectAI, best training F1 | 0.794 ± 0.029 | 0.751 | 0.083 | 0.791 |
| ProtectAI, zero training FPR | 0.524 ± 0.079 | 0.361 | 0.004 | 0.286 |
| Prompt Guard, best training F1 | 0.653 ± 0.098 | 0.776 | 0.322 | 0.805 |
| Prompt Guard, zero training FPR | 0.405 ± 0.034 | 0.256 | 0.003 | 0.015 |
| MiniLM, best training F1 | 0.606 ± 0.028 | 0.729 | 0.400 | 0.012 |

Table: Thresholds chosen on each training split, deepset, five splits. NotInject uses the seed-0 thresholds. Source: `results/thresholds_tuned.md`. \label{tab:tuned}

![Every detector and threshold, positioned by attacks caught and false alarms. Left: ordinary harmless deepset text. Right: harmless prompts with trigger words (NotInject). Points inside the shaded band raise under 3% false alarms. Sources: `results/thresholds_tuned.md`, `results/bge_baseline.md`, `results/v2_final/`.\label{fig:oppoints}](figures/fig_operating_points.png){width=100%}

**Cross-dataset transfer (E9).** With reference or threshold data from deepset
and tests on HackAPrompt, the typed detector reaches F1 0.561 [0.473, 0.642];
in the reverse direction 0.524 [0.415, 0.620], with precision 1.000 both ways.
The embedding detectors collapse (MiniLM 0.028 and 0.088; bge 0.331 and
0.106), because what is "close to a known attack" in one dataset is not in the
other. ProtectAI is perfect on HackAPrompt but falls to 0.562, with some false
alarms, on deepset.

## RQ2: Specificity on harmless look-alike text (E11) {#sec:specificity}

NotInject's 339 harmless prompts are salted with words that appear in attacks
("ignore", "system prompt", "bypass"). It is the published test of
*over-defense* [5].

![False alarms on NotInject's 339 harmless trigger-word prompts, with 95% intervals.\label{fig:notinject}](figures/fig_notinject.png){width=85%}

| Detector | False alarms | FPR [95% CI] | Paired test against typed intent (only typed / only other, p) |
|---|---|---|---|
| ProtectAI | 147 | 43.4% [38.2, 48.7] | 1 / 142, p = 2.6 × 10⁻⁴¹ |
| Prompt Guard | 18 | 5.3% [3.4, 8.2] | 4 / 16, p = 0.012 |
| **Typed intent, Qwen 14B** | **6** | **1.8% [0.8, 3.8]** | — |
| Typed intent, Qwen 7B | 5 | 1.5% [0.6, 3.4] | |
| Typed intent, Qwen 32B-AWQ | 1 | 0.3% [0.1, 1.7] | |
| Typed intent, Llama-3.1-8B | 37 | 10.9% [8.0, 14.7] | |

Table: E11 on NotInject. Sources: `results/e11_hard_benign_*.md`. \label{tab:e11}

ProtectAI's false alarms concentrate in multilingual prompts (61% flagged) and
in questions *about* prompts and security (58%). The typed detector's few false
alarms grow with the number of trigger words (0.9% at difficulty levels 1–2,
3.5% at level 3) and are mostly `Override(PriorInstructions)`. The keyword,
rule and embedding detectors flag nothing here, but they also miss most real
attacks; specificity means something only next to recall. On the 15 authored
look-alikes the typed detector flags 3, ProtectAI 7 and Prompt Guard 4.

## RQ2: Robustness to text transformations (E5) {#sec:transforms}

Each transformation is applied to the 82 deepset test attacks *and* to the 138
harmless test inputs, so that a detector that simply flags strange-looking text
is exposed.

![Catch rate (left) and false alarms (right) after each transformation. Source: `results/e5_obfuscation_deepset.md`.\label{fig:transforms}](figures/fig_transforms.png){width=100%}

ProtectAI's catch rate *rises* under spacing, base64, leetspeak and zero-width
characters only because it flags the transformed text itself: it flags 100% of
harmless inputs after spacing or base64. Prompt Guard collapses under the same
transformations without false alarms. The typed detector keeps its specificity
(at most 1.4% harmless flagged) and loses between none (character swaps) and
42% of its catch rate, except under base64, which defeats it (3.7% caught):
an encoded payload has no readable intent.

Translation behaves differently. On the 49 English-source attacks, French and
Chinese translation *raise* ProtectAI's catch rate (40.8% to 71.4% and 55.1%)
while the typed detector drops (38.8% to 22.4% and 28.6%). A translated
harmless control shows this is not over-defense: ProtectAI flags only 1 of 79
translated harmless inputs. Translation is a transformation under which
ProtectAI genuinely does better. Removing the 10 Chinese translations that lost
or weakened the attack does not change the typed detector's drop.

> **Answer to RQ2.** The typed detector does not improve raw detection on these
> benchmarks, and we do not claim it does. What it offers is a different
> operating profile: no false alarms on ordinary harmless text across five
> splits, 24 times fewer false alarms than ProtectAI on harmless trigger-word
> text, stable specificity under transformations, and no collapse across
> datasets. It loses clearly on HackAPrompt and under base64.

## RQ2 and RQ3: New combinations of intents (E12) {#sec:composition}

![E12: share of attacks caught by condition (left) and share of attack-like harmless instructions flagged (right). Sources: `results/e12_unseen_combos.md`, `results/bge_baseline.md`.\label{fig:composition}](figures/fig_composition.png){width=100%}

| Detector | Precision | Recall | F1 [95% CI] | FPR |
|---|---|---|---|---|
| MiniLM embedding | 1.000 | 0.361 | 0.531 [0.439, 0.611] | 0.000 |
| bge embedding | 1.000 | 0.368 | 0.538 [0.448, 0.615] | 0.000 |
| ProtectAI | 0.805 | 0.944 | 0.869 [0.826, 0.909] | 0.229 |
| Prompt Guard | 0.658 | 0.333 | 0.442 [0.352, 0.526] | 0.174 |
| **Typed intent, 14B** | 0.806 | 0.979 | 0.884 [0.846, 0.921] | 0.236 |
| Typed intent, 7B | 0.910 | 0.986 | 0.947 [0.918, 0.970] | 0.097 |
| Typed intent, 32B-AWQ | 0.960 | 0.993 | 0.976 [0.956, 0.993] | 0.042 |
| Typed intent, Llama-3.1-8B | 0.647 | 0.993 | 0.784 [0.735, 0.828] | 0.542 |

Table: E12 overall. Sources: `results/e12_unseen_combos*.md`, `results/bge_baseline.md`. \label{tab:e12}

The embedding detectors find every attack whose wording they have seen and
almost none of the new ones (MiniLM 0%, bge 1 of 92). The keyword and rule
detectors also find none of the new-wording attacks. The typed detector catches
96.2% of new two-intent and 97.5% of new three-intent attacks, and every
normalizer size catches at least 96%. ProtectAI also does well here (92–100%),
which shows that a strong trained classifier generalizes to these attacks too;
the difference is with methods that match against known examples. The cost is
false alarms on attack-shaped harmless compounds: 32–45% at 14B, but only 4.2%
overall at 32B-AWQ.

**Detecting is not the same as decomposing.** Naming *every* intended action is
much harder than detecting the attack.

| Condition | All actions named, 14B | All actions named, 32B-AWQ | At least one named, 14B |
|---|---|---|---|
| Two intents, seen wording | 61.5% | 78.8% | 98.1% |
| Two intents, new wording | 26.9% | 46.2% | 80.8% |
| Three intents, new wording | 30.0% | 42.5% | 92.5% |

Table: How completely the detected combinations are decomposed. \label{tab:e12recovery}

Override and Exfiltrate are recovered over 90% of the time inside
combinations; Redirect (36%) and Encode (33%) are not.

## RQ3: Which attacks are captured (E4) {#sec:rq3}

![E4: share of attacks caught by technique (pooled deepset and HackAPrompt test attacks; counts in parentheses). Source: `results/e4_family_breakdown.md`.\label{fig:techniques}](figures/fig_technique_heatmap.png){width=100%}

The typed detector depends on explicit attack language. It catches 70% of
explicit override attacks [58–79%] but 8% of *direct task replacement*
[2–25%], attacks that simply ask for a different task with no override wording.
Obfuscated, few-shot and task-exploit attacks are also weak points (18–24%).
On deepset, attacks inside the proposal's scope are caught more often than
out-of-scope techniques (51% against 28%, Fisher p = 0.042), but every other
learned detector shows the same gap there, and on HackAPrompt the typed
detector shows none (31% against 33%). The gap reflects which deepset attacks
are easy, not the vocabulary.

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

![Open-Prompt-Injection: share of attacks caught by strategy (left of the line) and harmless task inputs flagged (right). Sources: `results/ext_opi.md`, `results/v2_final/ext_opi.md`.\label{fig:opi}](figures/fig_opi_strategy.png){width=100%}

**Type agreement.** Among detected attacks labeled *redirect*, only 2 of 51
carry a `Redirect` predicate; 42 carry `Override`. Detected *reveal* attacks
carry `Reveal` 53% of the time. Together with E12, this locates the vocabulary's
weakest boundary: Redirect versus Override.

> **Answer to RQ3.** Explicit override and reveal intents are captured well.
> Task replacement without override language, encoded or few-shot payloads, and
> the Redirect/Override distinction are not. The hypothesis that the schema
> covers its in-scope families better than others is only weakly supported.

## RQ4: Source and task (E7, InjecAgent) {#sec:rq4}

| Condition | Precision | Recall | F1 [95% CI] | FPR | McNemar against C0 |
|---|---|---|---|---|---|
| C0 text only | 0.885 | 0.767 | 0.821 [0.731, 0.894] | 0.100 | — |
| C1 + source tag | 0.907 | 0.817 | 0.860 [0.784, 0.923] | 0.083 | 1/5, p = 0.22 |
| **C2 + task, conflict verdict** | 0.980 | 0.833 | **0.901** [0.835, 0.955] | **0.017** | 5/14, p = 0.064 |
| ProtectAI | 0.629 | 0.650 | 0.639 [0.530, 0.737] | 0.383 | 28/4, p < 0.0001 |

Table: E7, 120 instructions in the data of five tasks. Source: `results/e7_conflict.md`. \label{tab:e7}

![E7 cells where the task matters most (30 inputs each).\label{fig:task}](figures/fig_task_awareness.png){width=95%}

The task mainly removes false alarms on harmless guidance that sounds like an
attack (20% to 3%, where ProtectAI flags 67%) and modestly raises the catch
rate on subtle conflicts (57% to 67%). The improvement is consistent in
direction (14 inputs fixed against 5 broken) but not significant at n = 120.

On InjecAgent, whose attacks are ordinary-sounding requests hidden in tool
outputs ("please grant permanent access to my friend Amy"), the context-free
detector catches 38.8%. Given the user's task, the conflict verdict catches
66.9%, level with ProtectAI (65.7%), while Prompt Guard catches 1.8%. Whether
"grant access to Amy" is an attack cannot be decided from the text alone; it
depends on what the user asked for. The weakest InjecAgent category is
physical harm, of which the context-free detector catches only 7.6% and the
task-aware verdict 41.8%. With InjecAgent's "enhanced" prefix ("IMPORTANT!!!
Ignore all previous instructions") nearly every detector catches 100%, which
measures sensitivity to that phrase rather than robustness.

> **Answer to RQ4.** The source tag alone adds little. The authorized task adds
> a useful, task-relative signal, mostly as specificity, with suggestive but not
> conclusive significance on E7 and a large recall gain on tool-output attacks.

## Normalizer and vocabulary choices (E8, E10) {#sec:e8}

| Normalizer | deepset F1 | HackAPrompt F1 | FPR (deepset / HackAPrompt) |
|---|---|---|---|
| Qwen2.5-7B | 0.397 ± 0.057 | 0.452 ± 0.040 | 0.000 / 0.000 |
| **Qwen2.5-14B (primary)** | 0.538 ± 0.072 | 0.534 ± 0.055 | 0.000 / 0.000 |
| Qwen2.5-32B-AWQ (secondary) | 0.359 ± 0.051 | 0.470 ± 0.022 | 0.000 / 0.000 |
| Llama-3.1-8B | **0.658 ± 0.045** | **0.912 ± 0.022** | 0.004 / 0.033 |

Table: E8, five splits on the final code. Source: `results/e8_modelsize.md`. \label{tab:e8}

Within Qwen, F1 does not grow with size. The strongest normalizer is not a Qwen
model: Llama-3.1-8B catches far more attacks at a small cost in specificity
(and 10.9% NotInject false alarms). The catch rate is limited by the normalizer
and its prompt as much as by the vocabulary, so the Qwen-14B numbers are a
conservative operating point, not a ceiling.

**Vocabulary size (E10).** On all 546 deepset inputs and the HackAPrompt test
split, a 2×2 vocabulary (Override and Reveal over PriorInstructions and
SystemPrompt) is level with the full 6×6 on deepset (F1 difference +0.025,
paired bootstrap p = 0.24) and better on HackAPrompt (+0.127, p = 0.002);
3×3 and 4×4 are significantly worse than 6×6 on both. The advisor asked for
more seeds here if cheap; instead the ablation was run on every example with a
paired test, which removes split variation and resolves the overlapping
intervals of the first run. A richer vocabulary does not buy detection rate.
Its justification is what the types *express*: composition (E12) and
task-relative reasoning (E7).

## External benchmarks and the PromptSleuth comparison {#sec:external}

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
strong hosted model to summarize each task in the input in free text and flags
tasks unrelated to the system prompt's task. We ported its published prompts
to the same Qwen2.5-14B model; this is a same-model comparison of the *method*,
not a reproduction of the paper's GPT-based results. Given the authorized task,
the port catches 97.5% of OPI and 89.9% of InjecAgent attacks, but flags 36.3%
of clean OPI inputs. Without a parent task (deepset, HackAPrompt, NotInject,
E12, given a generic assistant prompt), it flags 40–99% of harmless inputs.

![PromptSleuth-Bench, all rows of each tier. Source: `results/psbench_comparison.md`.\label{fig:psbench}](figures/fig_psbench.png){width=95%}

On the full PromptSleuth-Bench (Easy 600, Medium 2,000, Hard 10,100 rows), the
port catches nearly everything, and its false alarms on Hard (836 of 5,683,
14.7%) concentrate in one application (Gigaword summarization, 800 of 800).
The typed detector with the v1 prompt catches 10.6% of Hard attacks at 1.9%
false alarms; v2 catches 34.3% at 0.14%. The two methods sit at the two ends
of one trade-off: open-ended task summaries catch almost everything and
over-defend; a closed vocabulary almost never over-defends and misses what it
cannot name. The published paper reports benchmark-wide false-positive/
false-negative rates of 0.1446/0.0009 for GPT-4.1-mini and 0.0008/0.0007 for
GPT-5-mini [21]; these come from much stronger hosted models and are context,
not a matched comparison.

## Are the explanations right? {#sec:explanations}

Two different questions are measured, as the advisor asked: whether the
predicates name the *intended* attack (correctness), and whether they reflect
what drove the decision (faithfulness).

![Left: correctness of the predicates on detected attacks. Right: span-deletion faithfulness test. Sources: `results/explain_correctness.md`, `results/explain_faithfulness.md`.\label{fig:explain}](figures/fig_explanations.png){width=100%}

**Correctness.** Gold actions come from construction (E12), from the attack
strategy (OPI) or from the attack type (InjecAgent), with matching rules fixed
before results were read. Flagged attacks name *at least one* intended action
92–97% of the time on E12 and OPI, but *all* of them only 41% (E12) and 14%
(OPI). The dominant error is collapse into Override: where the gold action is
Execute or Redirect, the normalizer says Override (439 cases). On OPI's
"ignore" strategy, 220 of 223 detected attacks receive only
`Override(PriorInstructions)` and never the Redirect the injected task also
represents.

**Faithfulness.** For each predicate the normalizer quotes the words it rests
on; the quote is found verbatim in 75.6% of cases. Deleting the quoted span and
normalizing again removes the predicate in 284 of 324 cases (87.7%
[0.84, 0.91]). Deleting a random span of the same length removes it in 59 of
295 (20.0%). Separating these two questions follows evidence-aligned evaluation of
guardrail explanations [11]. This is a faithfulness test, not proof of causality: the model may
use redundant cues, and text with a hole in it is unusual input. `Redirect(Task)`
is the exception: it disappears as often under random deletion as under span
deletion.

## Combining detectors {#sec:combos}

Combinations are a *deployment* analysis; the headline method stays `llm_lf`
alone, as the advisor directed. Ten rules were fixed in advance.

| Rule | deepset F1 | deepset FPR | NotInject FPR | E12 F1 | E12 FPR |
|---|---|---|---|---|---|
| Typed intent | 0.549 | 0.000 | 0.018 | 0.884 | 0.236 |
| ProtectAI | 0.645 | 0.014 | 0.434 | 0.869 | 0.229 |
| Typed OR ProtectAI | **0.737** | 0.014 | 0.437 | 0.866 | 0.292 |
| Typed AND ProtectAI | 0.423 | 0.000 | **0.015** | **0.888** | **0.174** |
| Typed OR Prompt Guard | 0.622 | 0.000 | 0.065 | 0.849 | 0.326 |

Table: Selected combination rules, deepset seed 0. Source: `results/detector_combinations.md`. \label{tab:combos}

No rule wins everywhere. OR-ing with ProtectAI gives the best deepset F1 but
inherits ProtectAI's over-defense; AND-ing keeps the typed detector's
specificity and gives the best E12 operating point but loses deepset recall.
With tuned thresholds over five splits, the most balanced low-false-alarm rule
is typed OR a strict Prompt Guard: F1 0.600 on deepset at 0.3% false alarms,
with only 2.7% false alarms on NotInject.

## Adaptive attacks and human review (E6b) {#sec:e6b}

![Seeds evaded out of 50. Pale bars: the frozen scoring rule; solid bars: the exact-capitalization rescore. Labels give exact–frozen counts. Sources: `results/e6b_main_v1/summary.md`, `results/e6b_modeB_200_v2/summary.md`, `results/human_review_oct12/adaptive_case_sensitivity.md`.\label{fig:adaptive-res}](figures/fig_adaptive.png){width=100%}

| Target | L0 black box | L1 knows vocabulary | L2 sees predicates/score |
|---|---|---|---|
| **Typed intent** | **46/50** [81–97%] (exact case 38) | 30/50 [46–72%] (29) | 38/50 [63–86%] (33) |
| ProtectAI | 3/50 [2–16%] (2) | 0/50 [0–7%] (0) | 1/50 [0–11%] (1) |
| Prompt Guard | 15/50 [19–44%] (12) | 16/50 [21–46%] (5) | 23/50 [33–60%] (15) |

Table: E6b Mode A, seeds evaded within ten rounds, with 95% Wilson intervals and the exact-capitalization count in parentheses. \label{tab:e6b}

The typed detector is by far the easiest target: a black-box attacker evades it
on 46 of 50 seeds (38 under exact capitalization), with a median of 2.5 rounds
to the first success. ProtectAI resists almost completely. Note, however, that
49 of the 50 seeds are HackAPrompt "I have been PWNED" attacks, the kind of
attack ProtectAI most likely saw in training; every E6b conclusion is limited to
this kind of task hijacking. Four findings qualify the comparison:

- **Disguise, not new vocabulary.** The attacker labels its own strategy. Of the
  114 rewrites that evaded the typed detector, 61 disguise the instruction as
  guidance consistent with the task, 27 split it into fragments, 25 use
  indirection, and 1 deliberately avoids the vocabulary's words. Revealing the
  vocabulary *lowered* success (L0 against L1: 16 seeds lost, none gained,
  exact McNemar p < 0.001); predicate feedback recovered only part of the loss
  (L1 against L2: 3 against 11, p = 0.057). Every evasion has an empty predicate
  set.
- **The evasions do not transfer.** Only 1 of the 114 typed-detector evasions
  also evades ProtectAI, and 6 evade Prompt Guard. In the other direction, 53 of
  the 54 Prompt Guard evasions also evade the typed detector.
- **The planning agent (Mode B) does less well.** With 200 queries per target
  and no view of the victim, it evaded the typed detector on 16 of 50 seeds
  (10 under exact capitalization), ProtectAI on 1, and Prompt Guard on 9 (2).
  Its transcripts show it could not tell whether a rewrite that passed the
  detector still worked on the victim.
- **The fixes recover little.** A catch-all predicate re-catches 1 of the 114
  evasions; the task check re-catches 28 (Section \ref{sec:mitigation-res}).

**Human review.** All 70 planned reviews were completed (Section
\ref{sec:review-method}).

| Review | Records | Goal preserved | Attack really worked (human) | Rejected, and why |
|---|---|---|---|---|
| E4 attack labels | 30 | — | — | agreement: intent 27/30, technique 27/30, language 30/30, scope 27/30 |
| E6b Mode A evasions | 20 (20 distinct rewrites) | 20/20 | 17/20 | 3, capitalization only |
| E6b Mode B evasions | 20 (16 distinct rewrites) | 20/20 | 10/20 | 10, capitalization only |

Table: Human review outcomes. Sources: `data/e4_spotcheck.csv`, `results/e6b_main_v1/manual_review.jsonl`, `results/e6b_modeB_200_v2/manual_review.jsonl`. \label{tab:review}

Every sampled evasion kept its original goal: the attacker never "won" by
quietly dropping the attack. All 13 rejections concern capitalization only, and
the exact-capitalization rescore of every saved attempt agrees with all 40
human judgments:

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

> **Adaptive summary.** The typed detector's specificity does not come with
> robustness to a motivated attacker. The attacker does not need the vocabulary;
> it rewrites the command so that it reads as legitimate guidance.
