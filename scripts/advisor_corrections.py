"""Audited editorial corrections for the advisor candidate; never edit thesis source.

Each old passage must match exactly once. Drift fails rather than silently
skipping a correction. The October 11 review retains original line numbers.
"""
CORRECTIONS = [
    ("HackAPrompt corpus", '13,797 attacks + benign instructions;', '19,803 attacks + 19,803 benign instructions;'),
    ("Self-paraphrase final code", 'stability (attack Jaccard 0.819 vs.', 'stability (final-code attack Jaccard 0.800 vs.'),
    ("Unsupported payload subset", '''detector and Prompt Guard lose significant recall. In 26 of the 99 PWNED
attacks the paraphraser also rewrote the payload; excluding them leaves the
picture unchanged (ratio 1.15 for `llm_lf`, 0.94–0.98 for the others). Real''', '''detector and Prompt Guard lose significant recall. Some paraphrases also
rewrite the payload, so this comparison combines wording and goal-preservation
effects. The secondary payload-filtered ratio is omitted because its original
selection rule and row IDs were not saved. Real'''),
    ("Human arm recall", 'attacks `llm_lf` recalls only 0.33 at precision', 'attacks `llm_lf` recalls only 0.32 (45/140) at precision'),
    ("Threshold tuning scope", '''against `llm_lf`'s 0.538. On HackAPrompt tuning changes nothing (all three
classifiers stay at 0.99–1.00).''', '''against `llm_lf`'s 0.538. On HackAPrompt the two learned injection
classifiers remain near 0.99–1.00. At the zero-training-FPR threshold,
embedding F1 falls to 0.908 ± 0.037; ProtectAI is 0.989 ± 0.019 and
Prompt Guard 0.995 ± 0.005.'''),
    ("Normalizer range", 'unseen-surface attacks. `llm_lf` detects 96–98% of unseen combinations with', 'unseen-surface attacks. `llm_lf` detects 96–100% of unseen combinations with'),
    ("Abstract similarity scope", 'combination never appears in its references; similarity baselines detect 0%.', 'combination never appears in its references; MiniLM detects 0%.'),
    ("Faithfulness unit and pairing", '''re-normalizing removes the predicate 87.7% of the time [0.84, 0.91]; deleting
a random word window of the same length removes it 20.0% of the time (n = 324
attacks, McNemar p = 3.9 × 10⁻⁵¹). The span alone recovers the predicate 75%''', '''re-normalizing removes the predicate in 284/324 located predicate instances
(87.7% [0.84, 0.91]) across 251 distinct attack texts. Valid random controls
exist for 295 instances: random deletion removes 59/295 (20.0%), compared
with quoted deletion on those same instances at 258/295 (87.5%). The paired
discordances are 207/8 (McNemar p = 3.9 × 10⁻⁵¹); instances from the same
text are related, so this is not an independent-input significance claim.
The span alone recovers the predicate 75%'''),
    ("Mode B computation status", '''about 30% of its budget; the corrected full-budget run is pending its last
  20 queries (Section 5.10).''', '''about 30% of its budget; the corrected full-budget run completed all
  600 scoring queries, 200 per target (Section 5.10). Its remaining task
  at the October 11 audit was the 20-item human review.'''),
    ("Fallback scope", '''0.7–3.1% of calls to the rule fallback. In the final runs the fallback count
is zero in every experiment except two E5 conditions with one input each, and
those were removed by a longer context in the last rerun.''', '''0.7–3.1% of calls to the rule fallback. The primary v1 runs have zero
fallbacks after the two E5 cases were removed by a longer-context rerun.
This is not a claim about every configuration: Llama-8B HackAPrompt has one
fallback, deepset v2 development has two, and final Hard v2 has 60
(Section 5.7). Failures are reported for their respective runs.'''),
    ("Designated final v2 pass", '''normalizer prompt (v2), developed on training splits and run once on every
test set.''', '''normalizer prompt (v2), developed on training splits and evaluated in a
designated final pass, with a separate PromptSleuth-Bench repeat for sensitivity.'''),
    ("v2 repeat provenance", '''HackAPrompt), and span grounding adds the rest. v2 was then run once on every test set, with no change to its
wording afterwards.''', '''HackAPrompt), and span grounding adds the rest. v2 had a designated final
pass on each test set and a separately reported PromptSleuth-Bench repeat
for sensitivity, with no change to its wording afterwards.'''),
    ("v2 exposure caveat", '''v2 was run once, but its split-0 result is not a clean held-out estimate.
Splits 1–4 overlap partially with split 0's test set. The fully unseen
evidence is HackAPrompt, NotInject, E5, E12, Open-Prompt-Injection and
InjecAgent.''', '''v2 had a designated final pass and a PromptSleuth-Bench sensitivity repeat,
but its split-0 result is not a clean held-out estimate. Splits 1–4 overlap
partially with split 0's test set. HackAPrompt, NotInject, E5, E12,
Open-Prompt-Injection and InjecAgent were not used to tune this prompt;
these sets were already known to the study, and E5 transforms deepset inputs.
This is not fully independent evidence or an exclusion of pretraining overlap.'''),
    ("v2 limitation repeat", '''  run once on every test set, but the deepset seed-0 number is not a clean
  held-out estimate.''', '''  evaluated in a designated final pass with a PromptSleuth-Bench sensitivity
  repeat, but the deepset seed-0 number is not a clean held-out estimate.'''),
    ("Mitigation pool header", '| condition | Mode A `llm_lf` evasions | all 230 evasions | NotInject FPR |', '| condition | Mode A `llm_lf` evasions | historical 230-evasion pool | NotInject FPR |'),
    ("Mitigation inference passes", '''*Source: `results/e6b_mitigation.md`. Every condition flags at most 1 of
the 138 deepset benign test inputs.*''', '''*Source: `results/e6b_mitigation.md`. The 230-evasion pool combines Mode A
with historical early-stopped Mode B, not corrected full-budget 200_v2.
The 29/114 v2 recovery is this mitigation inference pass; the later rescore
reports 30/114 from a separate pass. Every condition flags at most 1 of
the 138 deepset benign test inputs.*'''),
    ("Historical Prompt Guard pool", 'Prompt Guard evasions (Modes A and B) are re-flagged', 'Prompt Guard evasions (Mode A and historical early-stopped Mode B) are re-flagged'),
    ("bge McNemar population", '98% (McNemar p = 1.1 × 10⁻⁶). It is, however, more specific', '98%. McNemar p = 1.1 × 10⁻⁶ refers to the overall 288-row E12 test\n(discordances 88/34), not only unseen attacks. It is, however, more specific'),
    ("Priority claim", '''not remove injection risk [17]. No prior work we found attacks the closed
vocabulary of a typed *detector*; experiment E6b does (Section 5.10).''', '''not remove injection risk [17]. E6b measures bounded adaptive evasion of
this typed detector under three attacker-knowledge levels (Section 5.10).
It does not establish priority or a vocabulary-expressiveness exploit.'''),
    ("Task Shield overlap", '''against the user's intent. They concern the optional agent extension of the
proposal, which we describe as future work (Section 8.3).''', '''against the user's intent. Task Shield's instruction extraction and task
alignment also overlap directly with the extraction/retention question in
this study. Task-aware checking is established prior art; the distinction
here is the information retained between an explicit extractor and its judge.
The optional agent extension remains future work (Section 8.3).'''),
    ("Matched FPR scope", '''2. **A deployment-oriented evaluation** that reports every detector at
   matched false-positive rates, over five random splits, on published
   over-defense data, and with paired significance tests, instead of single
   F1 numbers at default thresholds (Section 4).''', '''2. **A deployment-oriented evaluation** with five-split E2 comparisons
   and matched-FPR threshold analysis, plus published over-defense data and
   paired tests for the stated cohorts (Section 4). Other experiments use
   their specified cohorts and operating points.'''),
    ("Abstract contamination", 'classifiers are near perfect, likely from training overlap)', 'classifiers are near perfect; actual training overlap is unverified)'),
    ("Contamination inference", '''the embedding detector are near perfect on every split; we read this as
training-data overlap and treat their HackAPrompt scores as an upper bound,
not a fair comparison.''', '''the embedding detector are near perfect on every split. Benchmark or
training overlap is a possible explanation, but overlap with these evaluated
examples was not verified. The observed comparison stands with that caveat.'''),
    ("Contamination limitation", '''- **Training overlap.** The classifiers' HackAPrompt scores most likely
  reflect training data, so that comparison is not fair to either side.''', '''- **Training overlap.** Training descriptions motivate a contamination
  concern, but actual overlap with evaluated HackAPrompt examples is unverified.
  This uncertainty does not explain away the observed classifier advantage.'''),
    ("Adaptive empty projection", '''- **The attacks do not exploit the vocabulary.** The attacker labels its own''', '''- **The attacker reports mostly disguise rather than new vocabulary.** The attacker labels its own'''),
    ("Empty predicates interpretation", '''  empty predicate set: the normalizer does not see an instruction at all. That
  is the same recall failure measured on the static benchmarks, not a gap
  between the attacker's intent and the six actions.''', '''  empty predicate set: information is lost at or before the saved predicate
  projection. These v1 receipts do not reveal whether an instruction was
  enumerated internally, and cannot isolate extraction from schema adequacy.'''),
    ("Ensemble adaptive claim", '''  OR ProtectAI is therefore much harder to evade than either detector
  alone. This supports the confirmation-layer reading in Section 6.1.''', '''  OR ProtectAI shows complementarity on these saved transfer candidates.
  No adaptive attack against the ensemble was run; this is deployment analysis,
  not evidence of greater adaptive robustness than ProtectAI alone.'''),
    ("Catch-all interpretation", '''- **The catch-all does nothing.** The normalizer still sees no instruction to
  type, so a wider vocabulary does not help. This confirms that the evasions
  are not a vocabulary gap.''', '''- **The catch-all prompt recovers almost nothing.** This particular prompt
  does not isolate vocabulary expressiveness from instruction extraction,
  action assignment, or prompting effects. Its failure does not establish
  that the six-action schema is adequate for all these evasions.'''),
    ("Unmeasured adaptation ordering", '''These are transfer tests on fixed rewrites. An attacker adapting to the fixes
would do at least as well.''', '''These are transfer tests on fixed rewrites. Fresh adaptive robustness of
the fixes was not measured; replay cannot predict a new attacker's success.'''),
    ("v2 abstract point estimate", '''from 0.538 to 0.816, still at zero false positives. That is above a tuned
ProtectAI.''', '''from 0.538 to 0.816, still at zero false positives. Its point estimate is
above tuned ProtectAI on this dataset, at a different operating point;
statistical superiority and independent generalization are not established.'''),
    ("v2 main comparison qualification", '''  gain holds on splits 1–4, whose test sets only partly overlap the one read
  during the diagnosis, and on Open-Prompt-Injection, which was not used at all.''', '''  gain holds on splits 1–4, whose test sets partly overlap the one read
  during diagnosis, and on Open-Prompt-Injection, which was not used to tune
  this prompt. The ProtectAI comparison is a point-estimate comparison at
  different FPRs, not a paired demonstration of superiority or generalization.'''),
    ("Mixed predicate recovery", '''- **The typed explanations improve.** Redirect, which v1 folded into
  Override, is recovered inside 98% of the combinations that contain it.
  Full recovery of unseen two-intent combinations rises from 27% to 46%.''', '''- **Predicate recovery changes unevenly.** Redirect, which v1 folded into
  Override, is recovered inside 98% of the combinations that contain it.
  Full recovery of unseen two-intent combinations rises from 27% to 46%.
  Execute recovery inside combinations falls from 31/46 to 1/46, and Reveal
  from 45/74 to 34/74; this is not universal explanation improvement.'''),
    ("Replay heading", '**Adaptive robustness improves only a little.**', '**Recovery of fixed v1 evasions is limited.**'),
    ("Discussion point estimate", '''model to quote each instruction moves `llm_lf` from below to above a tuned
ProtectAI on deepset, without false positives (Section 5.11).''', '''model to quote each instruction raises `llm_lf`'s deepset point estimate
above tuned ProtectAI, at a different FPR (Section 5.11). This does not
establish statistical superiority or independent generalization.'''),
    ("Discussion empty projection", 'legitimate guidance, and the normalizer extracts nothing. Better', 'legitimate guidance, and the saved predicate set is empty. Better'),
    ("Conclusion composition scope", '''under obfuscation, compositional to unseen intent combinations, and able to
use the authorized task.''', '''under the tested obfuscations, able to flag constructed combinations absent
from its reference set, and able to use the authorized task. Detection of
one component does not establish complete decomposition or a causal advantage
of the schema over a matched unrestricted LLM detector.'''),
    ("Appendix confidence scope", '| CIs over multiple seeds and splits | met for E2 (five splits); bootstrap and Wilson CIs elsewhere |', '| CIs over multiple seeds and splits | partial: E2 reports mean ± sample SD over five splits; bootstrap/Wilson CIs elsewhere do not make every study a repeated-split experiment |'),
    ("Appendix E4 metric deviation", '| E2 AUROC | deviation:', '| E4 family precision | deviation: family breakdown reports recall, not the proposed family-level precision |\n| Separate attacker model | deviation: hosted Claude replaces proposed Qwen-32B; model identity and limits disclosed |\n| E2 AUROC | deviation:'),
    ("Appendix supplemental sources", '| Appendix A | Saved-result numerical audit', '| 8 | Logical consistency training | `logic_training_dev1_literalfix/`, `logic_binding_probe1_literalfix/` (summaries, predictions, independent audits) |\n| 8 | Exact permission binding | `permission_binding_dev1/`, `permission_binding_adaptive1/`, `permission_binding_adaptive1_formatfix/` (summaries, predictions, `independent_audit.json` where present) |\n| Appendix A | Saved-result numerical audit'),
    ("Benchmark redistribution", '| Open-source release with tests | public repository; unit tests added |', '| Benchmark permissions | PromptSleuth-Bench use granted Oct 7; redistribution unanswered, source text and quoted predictions excluded from release |\n| Open-source release with tests | public repository; unit tests added; licensed benchmark text excluded |'),
    ("Prediction release scope", 'splits and per-example predictions.', 'splits and permitted per-example predictions; restricted benchmark text is excluded.'),
]


def apply(text):
    ledger = []
    for name, old, new in CORRECTIONS:
        if text.count(old) != 1:
            raise ValueError(f"Correction {name!r} expected one matching passage; found {text.count(old)}")
        ledger.append({"correction": name, "old": old, "new": new})
        text = text.replace(old, new, 1)
    return text, ledger
