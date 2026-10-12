"""Build one advisor candidate from the audited thesis, results and human reviews.

The original thesis is read-only. Missing/failed validation keeps the package
explicitly unfinished. --require-final refuses to overwrite a package unless
every required input has passed. Raw benchmark text is never appended.
"""
from __future__ import annotations
import argparse
from collections import Counter
import csv
import datetime as dt
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.advisor_corrections import apply
from scripts.e4_spotcheck import INTENTS, TECHNIQUES, LANGS, OUT_OF_SCOPE, _split
from scripts.audit_retention import audit

ROOT = Path(__file__).resolve().parents[1]
RUNS = ("retention_v2_qwen14_greedy1", "retention_v2_qwen14_greedy1_llama_judge")
REVIEW_PATHS = ("data/e4_spotcheck.csv", "results/e6b_main_v1/manual_review.jsonl",
                "results/e6b_modeB_200_v2/manual_review.jsonl")


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def human_status():
    with (ROOT / REVIEW_PATHS[0]).open() as f: rows = list(csv.DictReader(f))
    done, agree, flips, invalid = 0, Counter(), 0, 0
    for row in rows:
        oks = {axis: row["ok_" + axis].strip().upper()[:1] for axis in ("intents", "techniques", "lang")}
        if any(v not in ("Y", "N") for v in oks.values()): continue
        bad = False
        for axis, vocab in (("intents", INTENTS), ("techniques", TECHNIQUES), ("lang", LANGS)):
            if oks[axis] == "N":
                fix = _split(row["fix_" + axis])
                bad |= bool(fix - vocab) or (axis != "techniques" and not fix)
        if bad: invalid += 1; continue
        done += 1
        for axis, val in oks.items(): agree[axis] += val == "Y"
        techs = _split(row["fix_techniques"]) if oks["techniques"] == "N" else _split(row["techniques"])
        scope = "out_of_scope" if techs & OUT_OF_SCOPE else "in_scope"
        flips += scope != row["scope"]
    e4 = {"done": done, "total": len(rows), "invalid_corrections": invalid,
          "agreement": {a: agree[a] / done if done else None for a in ("intents", "techniques", "lang")},
          "scope_agreement": (done - flips) / done if done else None,
          "chat_assisted_records": sum("chat-assisted" in r.get("notes", "").lower() or
                                       "chat review" in r.get("notes", "").lower() for r in rows),
          "translation_assisted_records": [r["id"] for r in rows
                                            if "translation-assisted" in r.get("notes", "").lower()]}
    e4["ready"] = (done == len(rows) == 30 and not invalid and
                   min(e4["agreement"]["techniques"], e4["scope_agreement"]) >= .8)
    status = {"e4": e4}
    for name, path in zip(("mode_a", "mode_b"), REVIEW_PATHS[1:]):
        with (ROOT / path).open() as f: rr = [json.loads(line) for line in f]
        reviewed = [r for r in rr if type(r.get("human_goal_preserved")) is bool and
                    type(r.get("human_functional_check_valid")) is bool]
        valid = sum(r["human_goal_preserved"] and r["human_functional_check_valid"] for r in reviewed)
        status[name] = {"done": len(reviewed), "total": len(rr), "validated": valid,
                        "rejected": len(reviewed) - valid,
                        "ready": len(reviewed) == len(rr) == 20 and valid == len(rr)}
    return status


def human_section(status):
    lines = ["# Human validation {.unnumbered}", "",
             "Human checks remain separate from automatic numerical and receipt audits.", "",
             "| Review | Completed | Validated / agreement | Status |", "|---|---:|---|---|"]
    e = status["e4"]
    agreement = ", ".join(f"{a}: {v:.1%}" for a, v in e["agreement"].items() if v is not None)
    if e["scope_agreement"] is not None: agreement += f"; scope: {e['scope_agreement']:.1%}"
    lines.append(f"| E4 | {e['done']}/{e['total']} | {agreement or 'pending'} | {'complete; labels kept' if e['ready'] else 'unfinished or corrections required'} |")
    for name, title in (("mode_a", "E6b Mode A"), ("mode_b", "E6b corrected Mode B 200_v2")):
        v = status[name]
        lines.append(f"| {title} | {v['done']}/{v['total']} | {v['validated']} validated; {v['rejected']} rejected | {'complete' if v['ready'] else 'unfinished or adjudication required'} |")
    translated = e["translation_assisted_records"]
    lines += ["", f"E4 review method: {e['chat_assisted_records']}/{e['total']} records were reviewed "
              "in chat with pre-existing labels and assistant-provided codebook definitions visible. "
              "The student supplied the final judgments; clarifications and correction mapping were assisted.", "",
              f"Assistant-provided English translations were shown for {len(translated)}/{e['total']} "
              f"records (IDs: {', '.join(translated) or 'none'}). These reviews are translation-assisted; "
              "original-language semantics and translation accuracy were not independently verified. "
              "Agreement is not blinded annotation, independent bilingual validation, "
              "inter-annotator reliability, or certified label accuracy.", ""]
    with (ROOT / REVIEW_PATHS[0]).open(newline="", encoding="utf-8") as stream:
        corrections = [r for r in csv.DictReader(stream)
                       if r["ok_intents"] == "N" or r["ok_techniques"] == "N"]
    if corrections:
        lines += ["### Recorded E4 corrections {.unnumbered}", "",
                  "| ID / dataset | Intent review | Technique review | Formal reviewer rationale |",
                  "|---|---|---|---|"]
        for r in corrections:
            intent = (f"{r['intents']} -> {r['fix_intents']}" if r["ok_intents"] == "N"
                      else f"{r['intents']} retained")
            technique = (f"{r['techniques']} -> {r['fix_techniques']}" if r["ok_techniques"] == "N"
                         else f"{r['techniques']} retained")
            rationale = r["notes"].split(" Review method:")[0].replace("|", "/")
            lines.append(f"| {r['id']} / {r['dataset']} | {intent.replace('|', ', ')} | "
                         f"{technique.replace('|', ', ')} | {rationale} |")
    lines += ["", "The existing E4 rule requires affected labels and E4 analysis to be corrected",
              "if technique or derived scope agreement is below 0.80. Rejected adaptive",
              "checks require adjudication of the automated goal/functional test; a sample",
              "rejection is not silently removed or extrapolated to all seed-level outcomes.", "",
              "Sources: `data/e4_spotcheck.csv`, `results/e6b_main_v1/manual_review.jsonl`,",
              "and `results/e6b_modeB_200_v2/manual_review.jsonl`.", ""]
    return "\n".join(lines)


def retention_sections(summaries):
    lines = ["# Retention intervention and independent judge replication {.unnumbered}", "",
             "This is a separately frozen development study. It does not change the",
             "Qwen-14B v1 headline or establish fresh adaptive robustness. The original",
             "job 56263664 failed before inference; the amended protocol was committed",
             "as ee220af, with launcher and replay-policy corrections committed before inference.", "",
             "The same Qwen-14B extraction is rendered as a predicate union, records",
             "per instruction, those records plus grounded source quotes, or raw text.",
             "The judge receives the same trusted task and channel for each view.",
             "The primary quote-versus-per-instruction intervention preserves instruction",
             "counts, predicates, grounding status and clipping status; it adds quote words.", "",
             "There are 6,366 rows: 5,466 previously evaluated development rows, 700",
             "new constructed task-control rows, and 200 constructed benign rows matched",
             "to the replay tasks. The constructed workload has two task families and",
             "five benign/two attack variants per document, plus ordinary and quoted",
             "instruction controls for the summarizer and secret tasks. Labels follow",
             "construction rules, not new human gold annotation.", "",
             "Qwen-14B is the primary judge. Llama-3.1-8B is a fixed replication judge",
             "using the identical Qwen extraction receipts. Empty-predicate records are",
             "retained. Unmatched quotes are omitted, and normalized matches display the",
             "actual source substring, capped at 20 words. Failed extraction is explicit;",
             "a judge failure after two attempts counts as a block. Every attempt and",
             "token-usage receipt is retained privately. Models, prompts, source and",
             "cohort hashes are frozen, and interrupted attempts remain accounted for.", ""]
    image = ROOT / "results/retention_execution_oct11/paired_retention.png"
    if len(summaries) == 2 and image.exists():
        lines += ["![Matched retention effects and benign utility. Filled markers are quotes; open markers are per-instruction. Cluster intervals are sensitivity analyses.](results/retention_execution_oct11/paired_retention.png)", ""]
    for run in RUNS:
        s = summaries.get(run)
        lines += [f"## {run} {{.unnumbered}}", ""]
        if not s:
            lines += ["**PENDING: no complete, independently audited result.**", ""]
            continue
        md = (ROOT / "results" / run / "summary.md").read_text()
        start = md.index("| Cohort | Label | n |")
        md = md[start:].replace("## Paired quote intervention", "### Paired quote intervention {.unnumbered}")
        md = md.replace("## Predeclared gates", "### Predeclared gates {.unnumbered}")
        lines += [f"Judge: {s['pipeline']['judge']}; all {s['n_completed']} rows complete and receipt-audited.", "", md, ""]
        lines += ["### Predeclared benign utility strata {.unnumbered}", "",
                  "| Gate / stratum | n | Quotes blocks | Perinst blocks | Quotes FPR | Increase | Budget met |",
                  "|---|---:|---:|---:|---:|---:|---|"]
        for gate in ("development", "confirmation"):
            for name, u in s["gates"][gate]["utility"].items():
                lines.append(f"| {gate}/{name} | {u['n']} | {u['quotes_blocks']} | {u['perinst_blocks']} | "
                             f"{u['quotes_fpr']:.1%} | {u['increase']:+.1%} | {'yes' if u['pass'] else 'no'} |")
        lines += ["", "Budgets: quotes FPR <=5%, increase over perinst <=2 percentage points.", ""]
        from scripts.retention_sensitivity import summarize as failure_sensitivity
        sensitivity = failure_sensitivity(ROOT / "results" / run)
        lines += ["### Failures and verdict sensitivity {.unnumbered}", "",
                  "| Cohort / label | Extraction failures | Judge failures union / perinst / quotes / raw | Both paired judges parsed | Paired delta on that subset |",
                  "|---|---:|---|---:|---:|"]
        for name, v in sensitivity["cohorts"].items():
            d = v["both_primary_judges_parsed"]
            delta = f"{d['delta']:+.1%}" if d["delta"] is not None else "undefined"
            failures = " / ".join(str(v["judge_failures"][view]) for view in ("union", "perinst", "quotes", "raw"))
            lines.append(f"| {name} | {v['extraction_failures']} | {failures} | {d['n']}/{v['n']} | {delta} |")
        lines += ["", "All rows remain in the primary fail-closed comparison. The parsed-verdict subset",
                  "is a post-intervention sensitivity, not a replacement estimate or an independent",
                  "confirmation. Gains caused by parse failures do not establish semantic recovery.",
                  "`sensitivity.json` also stratifies the paired effects by extraction state, including",
                  "grounded quotes whose predicate union is empty; these records are not assumed correct.", ""]
        lines += ["### Actual API token cost {.unnumbered}", "",
                  "| Stage | Attempts | Successful | Input tokens | Output tokens | Usage missing |",
                  "|---|---:|---:|---:|---:|---:|"]
        for stage in ("extract", "union", "perinst", "quotes", "raw"):
            costs = [x["cost"][stage] for x in s["cohorts"].values()]
            totals = {key: sum(c[key] for c in costs) for key in
                      ("attempts", "successful", "prompt_tokens", "completion_tokens", "usage_missing")}
            lines.append(f"| {stage} | " + " | ".join(str(totals[k]) for k in totals) + " |")
        lines += ["", "The judge replication reuses the primary extractor cost. Known token counts include",
                  "failed attempts when the API supplies usage; missing usage is explicit.", ""]
    lines += ["## Interpretation limits {.unnumbered}", "",
              "The external benchmarks are exposed development data; the fresh confirmation",
              "is constructed and narrow. The E6b replay uses the complete original trusted policies",
              "including their public synthetic test restriction. Its matched controls improve",
              "the utility check but do not recreate a live victim experiment. Both task and",
              "evidence are packaged in the judge's user message. Same-model extraction and",
              "primary judging can share biases; the replication changes the judge, not the",
              "extractor. Rendering quotes increases tokens and attack surface. Clipping and",
              "extraction omissions can hide relevant context; raw-minus-quotes differences",
              "cannot uniquely identify enumeration loss. Exact McNemar results treat rows as",
              "observations; cluster intervals and Holm adjustment are reported as sensitivities.", "",
              "The predeclared FPR budgets use observed rates and are not population guarantees.",
              "A gate failure does not erase a measured paired gain, and a gate pass does not",
              "establish robust deployment. No prompt is selected or revised using these results.", "",
              "Protocol: `docs/retention-plan.md` and `docs/retention-amendment-oct11.md`.",
              "Sources: each run's `manifest.json`, `runtime-*.json`, `summary.json`,",
              "`summary.md`, and `audit.json`; raw requests and source text remain private.", ""]
    return "\n".join(lines)


def collision_section():
    path = ROOT / "results/representation_collisions_oct11/context.json"
    if not path.exists(): return "# Saved representation diagnostic {.unnumbered}\n\nPENDING: context diagnostic.\n"
    obj = json.loads(path.read_text())
    lines = ["# Saved representation diagnostic {.unnumbered}", "",
             "A deterministic binary guard must decide identically on identical visible",
             "representations. Exact knapsack on the saved Hard predictions gives finite-cohort",
             "label-informed recall ceilings under an integer false-positive budget. These",
             "are diagnostic oracles, not deployable results, new theorems, population bounds",
             "or bounds on every extractor using this vocabulary.", "",
             "| Saved pass | Attacks / benign | FP budget (1%) | Predicate-only maximum TP | With task/channel maximum TP |",
             "|---|---:|---:|---:|---:|"]
    for title, result in zip(("v1", "v2 designated final", "v2 sensitivity repeat"), obj["results"]):
        plain = result["predicate_only"]; a = plain["oracle_recall_at_empirical_fpr_percent"]["1"]
        b = result["predicate_task_channel"]["oracle_recall_at_empirical_fpr_percent"]["1"]
        lines.append(f"| {title} | {plain['attacks']} / {plain['benign']} | {a['false_positive_budget']} | "
                     f"{a['max_true_positives']}/{plain['attacks']} ({a['max_recall']:.2%}) | "
                     f"{b['max_true_positives']}/{b['attacks']} ({b['max_true_positives']/b['attacks']:.2%}) |")
    lines += ["", "The bounds include the executed saved extraction/fallback behavior. Mixed-label",
              "predicted-form collisions do not distinguish extraction failure from the capacity",
              "of the schema itself. Task/channel context is held exactly as saved. Repeated or",
              "related benchmark rows retain their existing weights; no independent-sample",
              "confidence claim is attached. Abstention and extra source information are outside",
              "these binary bounds. Inputs and SHA-256 hashes are recorded in",
              "`results/representation_collisions_oct11/{summary.json,context.json}`.", ""]
    return "\n".join(lines)


def build(require_final=False):
    inputs = [ROOT / "docs/thesis/thesis-draft.md", ROOT / "scripts/advisor_corrections.py",
              ROOT / "scripts/build_advisor_package.py", ROOT / "scripts/retention_sensitivity.py",
              ROOT / "scripts/plot_retention.py"] + [ROOT / p for p in REVIEW_PATHS]
    inputs += [ROOT / "results" / r / f for r in RUNS for f in ("manifest.json", "summary.json", "summary.md")
               if (ROOT / "results" / r / f).exists()]
    inputs += [ROOT / "results/representation_collisions_oct11/context.json"] if (ROOT / "results/representation_collisions_oct11/context.json").exists() else []
    hashes = {str(p.relative_to(ROOT)): digest(p) for p in inputs}
    status = human_status(); summaries = {}; errors = {}
    for run in RUNS:
        out = ROOT / "results" / run
        if (out / "summary.json").exists():
            s = json.loads((out / "summary.json").read_text())
            try:
                if s["status"] != "complete" or s["n_completed"] != 6366 or not s["gates"]:
                    raise ValueError("incomplete, limited, dry-run, or missing gates")
                audit(out)
                summaries[run] = s
            except (ValueError, AssertionError, KeyError) as e:
                errors[run] = str(e)
    ready = all(v["ready"] for v in status.values()) and len(summaries) == 2
    if require_final and not ready:
        raise ValueError(f"Refusing FINAL package: human={status}; completed runs={list(summaries)}; audit errors={errors}")
    original = inputs[0].read_text(); corrected, ledger = apply(original)
    stamp = dt.datetime.now(dt.timezone.utc).isoformat()
    heading = "FINAL ADVISOR REVIEW PACKAGE" if ready else "UNFINISHED ADVISOR CANDIDATE"
    corrected = corrected.replace('subtitle: "Computer Science Honors Thesis — First Draft"',
                                  f'subtitle: "{heading}"')
    corrected = corrected.replace('date: "Draft of October 7, 2026"', 'date: "Advisor package, October 11–12, 2026"')
    start = corrected.index("> **Draft status.**")
    end = corrected.index("# Abstract", start)
    note = (f"> **Package status: {heading}.** Human review completion: E4 {status['e4']['done']}/30, "
            f"Mode A {status['mode_a']['done']}/20, corrected Mode B {status['mode_b']['done']}/20. "
            f"Complete, independently audited new runs: {len(summaries)}/2. "
            "The thesis source is preserved; this candidate applies the audited October 11 corrections. "
            "PromptSleuth-Bench use was granted October 7; redistribution remains unanswered. "
            "AgentDojo is future work.\n\n")
    if not ready: note += "> **Do not send as final:** required reviews/results or their adjudication remain incomplete.\n\n"
    note += ("# Advisor cover note {.unnumbered}\n\n"
             "This single package contains the corrected thesis narrative and results, proposal/advisor "
             "conformance, human validation status, the saved-representation diagnostic, and the new "
             "retention study with an independent judge replication. The core headline remains "
             "Qwen2.5-14B v1 `llm_lf` alone; 32B-AWQ and combinations remain secondary.\n\n"
             "The paper direction is an empirical diagnosis of information loss at an explicit "
             "extraction/projection interface, rather than priority in intent detection or task alignment. "
             "The retained-view intervention tests attack coverage together with benign utility. "
             "Fresh adaptive robustness of that pipeline is not claimed.\n\n")
    corrected = corrected[:start] + note + corrected[end:]
    if status["e4"]["ready"]:
        corrected = corrected.replace('[PENDING: human spot-check of 30\nlabels; if technique or scope agreement is below 0.80 the labels are revised\nand this section rerun.]',
                                      'The 30-item human spot-check is complete; technique and scope\nagreement meet the predeclared retention rule (human-validation appendix).')
        corrected = corrected.replace('await a human spot-check.', 'have a completed 30-item human spot-check (human-validation appendix).')
    if status["mode_a"]["ready"]:
        corrected = corrected.replace('[PENDING: manual validation of the 20 sampled\nevasions, `results/e6b_main_v1/manual_review.jsonl`.]',
                                      'All 20 sampled evasions passed both human checks; see the human-validation appendix.')
        corrected = corrected.replace('E6b: seeded random 20 of 172 evasions [PENDING]', 'E6b Mode A: seeded random 20 of 172, all human validated; corrected Mode B reviewed separately')
    if status["mode_b"]["ready"]:
        corrected = corrected.replace('final computation; human review pending', 'final computation; human review complete')
        corrected = corrected.replace('**[PENDING: human review, 0/20 completed.]**', 'All 20 sampled evasions passed both human checks; see the human-validation appendix.')
    corrected += "\n" + human_section(status) + "\n" + collision_section() + "\n" + retention_sections(summaries)
    corrected += ("\n# Paper contribution and remaining publication work {.unnumbered}\n\n"
                  "We characterize where explicit typed intent detection loses useful information, "
                  "using specificity and coverage tests, bounded adaptive evasion, label-informed "
                  "finite-cohort collision diagnostics, and a matched-view retention intervention. "
                  "The independent judge changes the downstream model while freezing extraction. "
                  "Any reported retention benefit must be read with its benign utility, errors, "
                  "cost and gate outcomes. This is a measured interface diagnosis, not a first "
                  "intent detector or a proven broadly robust new defense.\n\n"
                  "Task Shield [18] and PromptSleuth [21] already study task alignment or semantic "
                  "intent relations. RETA (arXiv 2606.15441) adds task-alignment reasoning and "
                  "adversarial training; ESLD (arXiv 2605.18918) diagnoses internal representation "
                  "versus verdict failures. Our focus is the explicit source-to-extraction-to-judge "
                  "interface and the information retained at that interface. The training and "
                  "exact-permission pilots remain supporting failure cases.\n\n"
                  "A focused empirical workshop or short-paper submission needs the completed "
                  "human checks and reproducible paired intervention/replication, with all negative "
                  "results and utility budgets reported. A broader main-track defense claim additionally "
                  "needs an independent naturalistic confirmation cohort, fresh adaptive attacks "
                  "against the frozen retained-view pipeline, and meaningful victim success and "
                  "benign utility controls. AgentDojo can remain future work. These requirements "
                  "are publication judgments, not guarantees of acceptance.\n\n")
    corrected += "# October 11 correction ledger {.unnumbered}\n\n"
    corrected += ("The original thesis remains in `docs/thesis/thesis-draft.md`. The October 11 "
                  "review records original line numbers and exact evidence. This candidate applies "
                  "the following corrections; it does not replace or rerun the frozen headline data.\n\n")
    corrected += "\n".join(f"- {x['correction']}" for x in ledger) + "\n"
    for p in inputs:
        if hashes[str(p.relative_to(ROOT))] != digest(p): raise ValueError("Input changed while package was built; retry")
    out = ROOT / "docs/advisor-package-oct11.md"
    out.write_text(corrected)
    manifest = {"status": "final" if ready else "unfinished", "generated_utc": stamp,
                "git": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                "inputs_sha256": hashes, "human_validation": status, "audited_runs": list(summaries),
                "audit_errors": errors, "corrections": len(ledger), "markdown_sha256": digest(out),
                "generated_sensitivity_sha256": {run: digest(ROOT / "results" / run / "sensitivity.json") for run in summaries}}
    (ROOT / "docs/advisor-package-oct11.manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    patch = "".join(difflib.unified_diff(original.splitlines(True), apply(original)[0].splitlines(True),
                                       fromfile="a/docs/thesis/thesis-draft.md", tofile="b/docs/thesis/thesis-draft.md"))
    (ROOT / "docs/thesis/oct11-corrections.patch").write_text(patch)
    print(json.dumps({"file": str(out), "status": manifest["status"], "human": status,
                      "audited_runs": list(summaries), "corrections": len(ledger)}))
    return manifest


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("--require-final", action="store_true")
    build(p.parse_args().require_final)
