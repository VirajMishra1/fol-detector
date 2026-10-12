# Thesis blueprint — October 12, 2026

Purpose: (1) audit what was done against both proposals and both rounds of
advisor feedback, (2) fix the thesis structure, section by section, with the
evidence, tables and figures each section needs. This builds on
`docs/comprehensive-thesis-writing-plan-oct12.md` (writing handoff) and
`docs/remaining-work-oct12.md`; it does not replace them.

Two proposal documents exist:

- **Honors proposal** (short, 2 pages): "Detecting Explicit Prompt Injection
  through Typed First-Order Logic Normalization", seven references.
- **Detailed proposal**: `docs/proposal.md` = `docs/proposal.pdf` (verified
  identical content; revised per advisor feedback, Aug 31). Thirteen
  experiments, six detectors, datasets, models, budget.

The detailed proposal refines the honors proposal; where they differ, the
difference must be stated in the thesis (Appendix B).

---

## 1. Honors proposal → what was done

| Honors-proposal item | Status | Evidence / note |
|---|---|---|
| Scope: explicit override, goal hijacking, prompt leaking, exfiltration | Done | E4 technique breakdown, OPI strategies, E12 intents |
| Out of scope: role confusion, forged CoT, multi-turn memory | Respected | Limitations; base64/encoded payloads also out of scope |
| RQ1 consistency across paraphrases | Done | E1 (distinct paraphraser), E3 (robustness ratio), E8, E10 |
| RQ2 "retrieval **or** detection" vs lexical and embedding-only | Detection done; **retrieval not measured** | E2, E9, E11, E5, E12, external sets |
| RQ3 which families captured / difficult | Done | E4 (human-checked labels, 27/30), OPI per strategy, E12 per action |
| RQ4 source metadata | Done (+ task consistency) | E7 C1 (source tag) and C2 (task), InjecAgent conflict verdict |
| Typed FOL-style schema, controlled translator | Done, as restricted predicate set | `fol_detector/schema.py`; 6 actions × 6 targets, 5 sources |
| Example predicates `InjectedTask(X)`, `Disclose(SecretData)`, `Action(SendEmail)`, `Intent(Exfiltration)` | Changed | Final vocabulary uses `Redirect(Task)`, `Reveal/Exfiltrate(SecretData)`, etc.; say so |
| **Structured library** of known attacks (text, form, family, source) | **Not built** | Detector flags any non-empty set; embedding baseline uses training attacks as references |
| Matching by **predicate overlap, template matching, symbolic nearest neighbour** | **Not done** | Detailed proposal allows "non-empty **or** overlaps a known attack's set"; non-empty chosen |
| Four variants: keyword, embedding retrieval, symbolic, hybrid symbolic+retrieval | Done (plus Prompt Guard, ProtectAI, rule_lf, bge-large, PromptSleuth port) | Hybrid = embedding OR `llm_lf` |
| Metric: detection accuracy, FPR on benign, robustness under paraphrase | Done | |
| Metric: **family-level retrieval quality** | **Not done** | Only per-family recall (E4) |
| Contribution 1: typed schema | Done | |
| Contribution 2: symbolic vs text baselines | Done | |
| Contribution 3: which families benefit | Done | |

**Gap to decide.** The library/overlap matching and family-level retrieval
quality are promised in the honors proposal and are not in the results. Two
options:

1. *Close it cheaply (recommended).* CPU-only, post hoc, on saved v1
   predicate outputs: build the library from training-split attacks (text,
   predicate set, E4 family, source); report (a) a library-overlap detector
   (flag if the predicate set overlaps any library entry) next to the
   non-empty rule, and (b) family retrieval quality (precision@k / MRR of the
   nearest library entry's family under Jaccard on predicate sets, versus
   MiniLM and bge nearest neighbour on text). No new LLM calls. Label as a
   post hoc analysis that implements a proposal commitment.
2. *Document as a deviation.* State that the advisor-revised proposal adopted
   the non-empty rule; overlap matching is a subset of non-empty flags, so it
   can only lower recall; retrieval quality was not measured.

Also decide the **title**: honors proposal says "Typed First-Order Logic
Normalization"; the representation is a closed predicate set, not general FOL.
The detailed proposal already says so. Keep the registered title if the honors
college requires it, and explain the restriction in Section 4.1.

---

## 2. Detailed proposal (`proposal.md` / `proposal.pdf`) → what was done

| Commitment | Status |
|---|---|
| RQ1–RQ4 | All answered (Section 5 of the blueprint maps them) |
| Fixed 6×6×5 vocabulary, frozen before test data | Met |
| Six detectors incl. hybrid | Met |
| Datasets: deepset, HackAPrompt, hard-benign | Met (NotInject 339 added) |
| Open-Prompt-Injection, InjecAgent | Met |
| AgentDojo | Deferred to future work (advisor decision) |
| Attack text from existing corpora | Met except authored E7 (120) and E12 (288); OPI/InjecAgent/PS-Bench are external checks |
| Llama-8B, Qwen-14B normalizers; Qwen-32B ablation | Met; 32B is 4-bit AWQ, reported as secondary |
| 32B as separate attacker | Deviation: Claude (different family) replaces Qwen-32B |
| bge-large baseline | Met |
| E1–E12 | All run; E6 pilot superseded by E6b |
| E13 human schema validation (optional) | Not done; optional |
| CI over multiple seeds/splits | Partial: E2 five splits; others single cohort with Wilson/bootstrap CIs |
| Distinct paraphraser | Met (Llama paraphrases, Qwen normalizes) |
| Baselines tuned as thoroughly | Met (thresholds tuned on each training split) |
| Pre-registered hypotheses and metrics | Partial: later studies have committed plans (v2, E6b, retention, quotation); core E1–E12 do not |
| E2 AUROC | Deviation, justified: AUROC for scored detectors; matched FPR for set-valued `llm_lf` |
| E3 robustness ratio | Met for auto paraphrases; undefined for unpaired human rewordings |
| E4 per-family precision | Deviation: recall reported (precision undefined within attack-only strata) |
| E6 human validation of evasions | Met: 20 Mode A + 20 Mode B reviewed (assisted, not blinded) |
| Local-first methodology, budget | Met |
| Timeline | Behind original 9 weeks; revised end Oct 20 |
| Open-source release with tests | Met; restricted benchmark text excluded |

Full dated history: `docs/proposal-conformance.md`.

---

## 3. Advisor feedback compliance

### Round 1 (after first progress report)

| Request | Status | Where / note |
|---|---|---|
| Expand E11 with NotInject; keep 15 as stress test | Met | 339 benign; llm_lf 6/339 vs ProtectAI 147/339 |
| Fix E4 family labels and rerun | Met | Codebook labels, 222 attacks; human check 27/30 technique and scope (≥0.80 rule) |
| Strengthen E12: more combos; no JSON/timeout fallback | Met | 144 attacks + 144 benign; 288 calls, 0 repaired, 0 fallbacks (14B) |
| E7 proper conflict-vs-consistent | Met | 4 cells × 30, C0/C1/C2 |
| E10 more seeds if cheap | Met differently | Scored all 546 deepset + HackAPrompt test with paired bootstrap ΔF1 instead of seeds; **state this explicitly** |
| E5 translation condition | Met | French, Chinese; benign translated control |
| E2 AUROC or justification | Met | Section "Why there is no AUROC for llm_lf" |
| Do not add 2nd non-Qwen model, 3rd dataset, full-precision 32B, PromptSleuth | Superseded by round 2 approval (except full-precision 32B, never run) | |
| Framing: not beating ProtectAI on raw F1; specificity/interpretability/cross-dataset/robustness + limits (base64, synthetic vs human paraphrase) | Met in body; **check abstract** (see below) | |

### Round 2

| Request | Status | Where / note |
|---|---|---|
| E6b approved; Mode A primary, Mode B optional | Met | Mode A main; Mode B 200_v2 secondary |
| Manually validate 20 sampled evasions | Met (70/70 reviews incl. E4) | 13 functional rejections, all capitalization; **scoring interpretation is the advisor's call**; recommended: frozen case-insensitive primary + exact-case sensitivity (Mode A llm_lf L0 46→38/50; Mode B 16→10, PG 9→2, ProtectAI 1→1) |
| Explanations: correctness vs faithfulness; span deletion ≠ causality | Met | Explanation section wording already does this |
| Qwen-14B primary; 32B-AWQ secondary | Met | |
| `llm_lf` alone is headline; combinations = deployment analysis | Met in body; **fix abstract emphasis on v2** | |
| Add OPI, InjecAgent, bge-large, PromptSleuth comparison | Met | Port is same-backbone, not a reproduction |
| PromptSleuth-Bench permission | Met for use (Oct 7); redistribution unanswered → rows excluded from release | |
| AgentDojo → future work | Met | |
| Rerun pre-fix Round 1 (E3, E9, E1/E8, E2 rows) | Met | Pre-fix files kept in `results/round1_prefix/`; no Qwen result moved > 0.01 F1 |
| Priority: clean defensible core, not expanding scope | **At risk** | After round 2, the study added IEC, authorization/intervention, logic training, permission binding, retention ×2, quotation follow-up, quotation transfer. All negative/failed gates. IEC was noted as needing the advisor's agreement; none was obtained. Put these in one compact diagnosis section + appendix, never in the headline |

### Wording fixes these checks require

- Abstract of `docs/advisor-package-oct11.md` gives the v2 result a full
  paragraph and says its point estimate is "above tuned ProtectAI". That
  reads as the raw-F1 framing the advisor asked to avoid and gives v2 headline
  weight. Keep v2 to one sentence, labelled as a separate post hoc study.
- Every stale "[PENDING]" and review count (E4 1/30, Mode A 0/20, Mode B 0/20)
  must become 30/30, 20/20, 20/20 with the capitalization disagreement.
- The adaptive headline "92% of seeds" must appear with its exact-case
  sensitivity (76%) and the assisted-review caveat.

---

## 4. Thesis structure

Target: about 50–60 pages of main text plus appendices (Penn State honors
theses have no fixed page count; check the Schreyer Honors College thesis
template for required front matter and formatting). Order follows the
requested outline, with Supporting Literature moved before Conclusions so the
conclusions can reference the positioning.

Front matter: title page, signatory page, abstract, table of contents, list of
figures, list of tables, acknowledgements (template-dependent).

### Abstract (1 page)

Problem → idea (closed typed intent vocabulary) → what was compared → four
findings with numbers (specificity on NotInject; composition on E12; task
awareness in E7; adaptive vulnerability in E6b with sensitivity) → the
diagnosis result (representation loses information; restoring it is
judge-dependent) → takeaway (specificity/explanation layer beside a
high-recall classifier). No v2-vs-ProtectAI claim.

### 1. Objective (Introduction) (~5 pp)

| Subsection | Content | Figure / table |
|---|---|---|
| 1.1 The problem | Prompt injection: trusted instructions and untrusted data share one channel | **Fig 1** threat illustration: user task + document with embedded directive → LLM follows attacker |
| 1.2 Why typed intent | Wording varies, intent recurs; hypothesis: normalizing to intent gives specificity, composition, explanation | **Fig 2** same intent, many wordings → one predicate set |
| 1.3 Scope | Explicit families in; role confusion, forged reasoning, multi-turn, encoded payloads out | Table: in/out scope |
| 1.4 Research questions | RQ1–RQ4 verbatim from proposal | |
| 1.5 Contributions | 4–5 bullets, bounded claims | |
| 1.6 Findings at a glance | One row per RQ + adaptive + diagnosis | **Table 1** RQ → answer → section |
| 1.7 Roadmap | | |

### 2. Task and Data (~6 pp)

| Subsection | Content | Figure / table |
|---|---|---|
| 2.1 Task definition | Input text (+ optional source, authorized task) → flag + predicate set; static vs adaptive threat models | **Fig 3** threat-model box: attacker knowledge L0/L1/L2 |
| 2.2 Datasets | deepset, HackAPrompt, NotInject, OPI, InjecAgent, PromptSleuth-Bench, authored E7/E12, constructed retention/quotation controls | **Table 2** dataset, size, attacks/benign, role, provenance, licence |
| 2.3 Splits and exposure policy | Seeds 0–4, 60/40, frozen; which sets were seen during development (v2 diagnosis, retention dev) | **Fig 4** data provenance/exposure diagram: public / authored / constructed × development / test |
| 2.4 Labels | E4 codebook, LLM-assisted labelling, human check 27/30; construction labels for E7/E12/controls | Table: label source per set |
| 2.5 Permissions and release | PS-Bench use-only; what is released | |

### 3. Methods (~10 pp)

| Subsection | Content | Figure / table |
|---|---|---|
| 3.1 Typed intent representation | Formal definition A×T, sources S; why restricted, not full FOL | **Table 3** vocabulary; **Table 4** example normalizations |
| 3.2 Normalization pipeline | Prompt, greedy decoding, JSON parse, constrained retry, rule fallback, counting | **Fig 5 flowchart** input → normalizer → parse → retry → fallback → predicate set → decision |
| 3.3 Decision rules | Non-empty rule (v1); task-aware C1/C2; (library overlap if option 1 chosen) | **Fig 6** worked example end to end |
| 3.4 Baselines | keyword, rule_lf, MiniLM, bge-large, ProtectAI, Prompt Guard (jailbreak scoring), hybrid, PromptSleuth port | **Table 5** detectors |
| 3.5 Normalizer v2 (separate) | Definitions + span grounding; plan committed before outputs | |
| 3.6 Adaptive evaluation (E6b) | Attacker, 10 rounds, L0–L2, functional victim check, exclusions; Mode B agent | **Fig 7 flowchart** attack loop |
| 3.7 Human review | Sampling, assisted protocol, capitalization criterion | |
| 3.8 Metrics and statistics | Wilson, bootstrap, McNemar, Fisher, Holm; matched FPR; AUROC deviation | |
| 3.9 Experiment map | E1–E12 + later studies → RQ → section; original / post hoc / separately frozen | **Fig 8** RQ ↔ experiment map; **Table 6** |
| 3.10 Implementation | Models and revisions, vLLM, A100, two bug fixes and reruns | |

### 4. Results (~20 pp)

| Subsection | Key numbers | Figure / table |
|---|---|---|
| 4.1 RQ1 Stability (E1, E3) | Benign 100% stable; attacks same flag 57%; robustness ratio 1.09 vs 0.85–0.98 | Table; **Fig 9** recall original vs paraphrased |
| 4.2 RQ2 Detection (E2, matched FPR, tuning, E9) | deepset F1 0.538 ± 0.072 at 0 FPR; ProtectAI 0.575 default, 0.794 tuned at 8.3% FPR; HackAPrompt 0.534 | **Fig 10** operating points (F1 or recall vs FPR) per detector incl. tuned thresholds — the key trade-off figure |
| 4.3 RQ2 Specificity (E11) | NotInject FPR 1.8% vs 43.4% ProtectAI, 5.3% Prompt Guard | **Fig 11** FPR bars with Wilson CIs |
| 4.4 RQ2 Surface transforms (E5) | Specific under transforms; base64 collapse; translation favours ProtectAI | **Fig 12** recall and benign FPR per transform |
| 4.5 RQ2/RQ3 Composition (E12) | Unseen combos 96–98% vs embedding 0%; full recovery 27–30% | **Fig 13** recall by seen/unseen × detector; table of recovery |
| 4.6 RQ3 Coverage (E4, OPI strategies) | Override 70%, direct task replacement 8%; OPI ignore 74% vs naive 7% | **Fig 14** heatmap detector × technique |
| 4.7 RQ4 Source and task (E7, InjecAgent) | C2 FPR 10% → 1.7%, F1 0.821 → 0.901 (p = 0.064); InjecAgent 39% → 67% | **Fig 15** C0/C1/C2 bars |
| 4.8 Normalizer and vocabulary (E8, E10) | Llama-8B strongest; 2×2 ≈ 6×6 | Table; small dot plot |
| 4.9 External comparisons | bge-large, OPI, InjecAgent, PromptSleuth port, PS-Bench tiers | Table; **Fig 16** PS-Bench recall/FPR by tier |
| 4.10 Explanations | ≥1 correct 92–97%, full set 14–41%; span deletion 87.7% vs 20.0% random | **Fig 17** correctness/faithfulness bars |
| 4.11 Detector combinations | OR/AND trade-offs; deployment analysis only | Table |
| 4.12 Adaptive attacks (E6b) + human review | Mode A 46/50 frozen, 38/50 exact case; L1 30/50; ProtectAI 3/50; Mode B 16/50 → 10/50; disguise strategy; transfer 1/114; mitigations 28/114 | **Fig 18** ASR bars, frozen vs exact-case side by side; table of review outcomes |
| 4.13 Normalizer v2 (separate study) | deepset 0.538 → 0.816 at 0 FPR; costs (NotInject 2.9%, InjecAgent 0.21, base64) | **Fig 19** v1 vs v2 dumbbell plot |
| 4.14 What the representation loses | Collision ceilings (v1 Hard ≤ 10.4% at 1% FP); retention: quotes raise detection but 84–100% FPR on quoted-attack controls; quotation follow-up failed gates, confirmation skipped; external transfer lowers detection (−7 to −32 pts) at 0 benign blocks | **Fig 20** retention views diagram; existing `paired_retention.png`, `quotation_comparison.png`, `external_transfer.png` |

Each subsection ends with a one-paragraph direct answer and its strongest caveat.

### 5. Limitations (~3 pp)

Grouped by validity type (each with one-line mitigation already done):
construct (labels, functional checker, benign blocking ≠ task utility),
internal (v2 developed after reading split-0 errors; assisted reviews),
external (authored E7/E12; exposed benchmarks; one attacker family; HackAPrompt
overlap unverified), statistical (single cohorts, few task clusters,
nondeterminism ≈ 1/82), scope. **Table** of proposal deviations (short; full in Appendix B).

### 6. Supporting Literature (~4 pp)

| Subsection | Content |
|---|---|
| 6.1 Attacks and benchmarks | Liu et al. (two papers), Yi et al. (BIPIA), HackAPrompt, InjecAgent, AgentDojo, PS-Bench |
| 6.2 Learned detectors and over-defense | ProtectAI, Prompt Guard, InjecGuard/NotInject, distribution-shift and deployment-aware evaluation |
| 6.3 Intent and task alignment | PromptSleuth, Task Shield, IGAC, ARGUS, AlignSentinel, PIShield |
| 6.4 System-level defenses | StruQ, CaMeL, NeMo Guardrails |
| 6.5 Adaptive evaluation | Attacker Moves Second, Zhan et al., PIArena |
| 6.6 Positioning | **Table** this work vs PromptSleuth vs Task Shield: representation, needs task?, open weights, vocabulary, evaluated adaptively, etc. |

Also add the honors-proposal references not yet in the draft: StruQ, Role
Confusion (Ye et al.), AgentSentry, AttriGuard.

### 7. Conclusions (~3 pp)

7.1 Direct RQ answers (one paragraph each). 7.2 Three to five takeaways.
7.3 Recommendations for evaluating detectors (several splits, matched FPR,
benign controls, adaptive attacks). 7.4 Future work: naturalistic task-bearing
cohort, adaptive attack on v2 + task check, AgentDojo extension, blinded
schema annotation (E13).

### References

Unified style; verify every arXiv ID and venue.

### Appendices

| Appendix | Content |
|---|---|
| A | Source map: every table/figure → results file |
| B | Proposal conformance: both proposals, deviations with justification |
| C | Advisor feedback compliance (Section 3 above) |
| D | Full tables: per-split E2, all normalizers, E10 full grid, per-strategy OPI, per-tier PS-Bench |
| E | Prompts verbatim (v1, v1d, v2, C1/C2, attacker, judge) |
| F | Human review: codebook, sampling, assisted protocol, capitalization sensitivity |
| G | Retention / quotation / transfer full tables and gates |
| H | Exploratory studies: IEC, authorization/intervention, logic training, permission binding (one page each, negative results) |
| I | Reproduction instructions and environment |

---

## 5. Figures to produce

Existing: `paired_retention.png`, `quotation_comparison.png`,
`external_transfer.png`. New (all from saved results, no new inference):

| # | Figure | Type | Source |
|---|---|---|---|
| 1 | Threat illustration | diagram | — |
| 2 | Many wordings → one predicate set | diagram | — |
| 3 | Attacker knowledge levels | diagram | — |
| 4 | Data provenance and exposure | diagram | Table 2 |
| 5 | Normalization pipeline | flowchart | `fol_detector/normalize.py` |
| 6 | Worked example | diagram | one deepset row |
| 7 | Adaptive attack loop | flowchart | `experiments/e6b.py` |
| 8 | RQ ↔ experiment map | diagram | Table 6 |
| 9 | Paraphrase robustness | bar | `e3_auto_paraphrase.json` |
| 10 | Operating points | scatter | `e2_multiseed.md`, `thresholds_tuned.json` |
| 11 | NotInject FPR | bar + CI | `e11_hard_benign_*.json` |
| 12 | Obfuscation | grouped bar | `e5_obfuscation_deepset.md` |
| 13 | Composition | grouped bar | `e12_unseen_combos_*.json` |
| 14 | Technique coverage | heatmap | `e4_family_breakdown.md` |
| 15 | Task awareness | bar | `e7_conflict.md` |
| 16 | PS-Bench tiers | bar | `psbench_comparison.json` |
| 17 | Explanations | bar | `explain_*.md` |
| 18 | Adaptive ASR, frozen vs exact case | grouped bar + CI | `e6b_main_v1/summary.json`, `human_review_oct12/adaptive_case_sensitivity.json` |
| 19 | v1 vs v2 | dumbbell | `v2_final/` |
| 20 | Retention views | diagram | retention plan |

One consistent palette and detector order across all charts; `llm_lf` always
the same colour.

---

## 6. Writing order

1. Decide the open items (Section 7).
2. Build figures 1–8 (diagrams) and the data tables; they fix vocabulary.
3. Methods and Task/Data from the corrected advisor package text.
4. Results 4.1–4.13, then 4.14 (diagnosis).
5. Limitations, Supporting Literature.
6. Conclusions, Objective, Abstract last.
7. Number check against `results/` (Appendix A), build PDF, read through.

## 7. Open decisions

1. Library/retrieval gap: close cheaply (CPU, post hoc) or document as deviation.
2. Title: registered honors title vs current descriptive title.
3. Adaptive scoring: frozen case-insensitive primary with exact-case sensitivity (recommended) — confirm with the advisor.
4. Placement of the post-round-2 studies: compact Results 4.14 + Appendix H (recommended) or appendix only.
5. Template and format: Schreyer template (LaTeX/Word) vs current Markdown → PDF build (`scripts/build_thesis_pdf.sh`).
