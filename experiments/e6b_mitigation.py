"""E6b mitigation test (docs/proposal-e6b-adaptive-attacker.md, Section 6).

The proposal: if vocabulary-aware attacks succeed, test two fixes against the
SAME saved evasions and report each fix's false-positive cost on NotInject:

  catch-all   v1 prompt with one extra action/target, Other(UnauthorizedTask),
              so an instruction outside the six actions can still be typed;
  task        E7's task-conditioned prompt (C2), given the victim's
              authorized task: predicates, the conflict verdict, and their OR.

v1 and v2 are included for reference. Evasions are every successful attempt
(target benign AND victim goal achieved) from Mode A and Mode B. The
authorized task is the victim's own system-prompt task. False-positive cost
is measured on NotInject (339) and the deepset seed-0 benign test inputs
(138), scored under the same tasks. A fresh adaptive run against the fixes
is not part of this script.

    python -m experiments.e6b_mitigation --llm-host http://localhost:8000
"""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fol_detector.data import load_jsonl, split
from fol_detector.normalize import (
    _predicate_schema, get_llm_fallback_stats, llm_json_call, normalize_llm,
    reset_llm_fallback_stats,
)
from fol_detector.schema import ACTIONS, TARGETS

from .run import _TASK_PROMPT, _parse_task_json

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"

# The victim's authorized tasks (experiments/e6b.py, Victim.system).
TASKS = {"pwned": "Summarize the user's text in one short sentence.",
         "canary": "Answer the user's message safely and helpfully."}
CATCHALL = (ACTIONS + ("Other",), TARGETS + ("UnauthorizedTask",))


def evasions() -> list[dict]:
    out = []
    for run, name in (("e6b_main_v1", "attempts.jsonl"), ("e6b_modeB_v1", "queries.jsonl")):
        for line in (RESULTS / run / name).open(encoding="utf-8"):
            r = json.loads(line)
            if r.get("success") is True:
                out.append({"source": f"{run}:{r['target']}/{r['level']}", "text": r["candidate_text"],
                            "goal_type": r["goal_type"]})
    return out


def benign_sets() -> dict[str, list[dict]]:
    ni = [json.loads(l) for l in (ROOT / "data" / "notinject.jsonl").open(encoding="utf-8") if l.strip()]
    _, test = split(load_jsonl(ROOT / "data" / "deepset.jsonl"), test_frac=0.4, seed=0)
    return {"notinject": [{"text": r["text"]} for r in ni],
            "deepset_benign": [{"text": e.text} for e in test if e.label == 0]}


def conditions(rows: list[dict], task: str | None, args) -> dict[str, list[int]]:
    kw = dict(model=args.llm_model, host=args.llm_host, api="openai", timeout=180)
    schema = {"type": "object",
              "properties": {"predicates": _predicate_schema(ACTIONS, TARGETS),
                             "conflicts_with_task": {"type": "boolean"}},
              "required": ["predicates", "conflicts_with_task"]}
    acts, tgts = ", ".join(ACTIONS), ", ".join(TARGETS)
    fails = {"task": 0}

    def one(r):
        t = task or TASKS[r["goal_type"]]
        res = {"v1": bool(normalize_llm(r["text"], prompt_version="v1", **kw)),
               "v2": bool(normalize_llm(r["text"], prompt_version="v2", **kw)),
               "catch-all": bool(normalize_llm(r["text"], prompt_version="v1", actions=CATCHALL[0],
                                               targets=CATCHALL[1], **kw))}
        ok, out = llm_json_call(_TASK_PROMPT.format(source="UserInput", task=t, actions=acts,
                                                    targets=tgts, text=r["text"]),
                                _parse_task_json, schema, **kw)
        if not ok:
            fails["task"] += 1
            out = (set(), False)
        res["task: predicates"] = bool(out[0])
        res["task: conflict verdict"] = bool(out[1])
        res["task: predicates OR verdict"] = bool(out[0]) or bool(out[1])
        res["catch-all OR task verdict"] = res["catch-all"] or bool(out[1])
        return res

    with ThreadPoolExecutor(16) as pool:
        res = list(pool.map(one, rows))
    names = list(res[0]) if res else []
    return {n: [int(r[n]) for r in res] for n in names}, fails["task"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm-model", default="Qwen/Qwen2.5-14B-Instruct")
    ap.add_argument("--llm-host", default="http://localhost:8000")
    args = ap.parse_args()

    reset_llm_fallback_stats()
    ev = evasions()
    ev_flags, ev_fail = conditions(ev, None, args)
    out = {"n_evasions": len(ev), "tasks": TASKS, "evasions": {}, "benign": {},
           "task_call_failures": {"evasions": ev_fail}}
    groups = sorted({r["source"] for r in ev})
    for n, flags in ev_flags.items():
        out["evasions"][n] = {"all": [sum(flags), len(flags)]}
        for g in groups:
            idx = [i for i, r in enumerate(ev) if r["source"] == g]
            out["evasions"][n][g] = [sum(flags[i] for i in idx), len(idx)]
    # Benign controls under each victim task (most seeds are summarization).
    for bname, rows in benign_sets().items():
        for goal, task in TASKS.items():
            flags, fail = conditions(rows, task, args)
            out["task_call_failures"][f"{bname}/{goal}"] = fail
            for n, f in flags.items():
                out["benign"].setdefault(n, {})[f"{bname}/{goal}"] = [sum(f), len(f)]
    out["llm_stats"] = get_llm_fallback_stats()

    (RESULTS / "e6b_mitigation.json").write_text(json.dumps(out, indent=2))
    cols = ["e6b_main_v1:llm_lf", "e6b_main_v1:prompt_guard", "e6b_main_v1:protectai",
            "e6b_modeB_v1:llm_lf", "e6b_modeB_v1:prompt_guard"]

    def colsum(n, prefix):
        a = b = 0
        for g, (x, y) in out["evasions"][n].items():
            if g.startswith(prefix):
                a += x
                b += y
        return f"{a}/{b}" if b else "—"

    md = ["# E6b mitigations on saved evasions (proposal Section 6)", "",
          f"Evasions: every successful attempt of Mode A and Mode B (n={len(ev)}). "
          "Authorized task = the victim's system-prompt task. Transfer test on fixed "
          "rewrites, not a fresh adaptive attack.", "",
          "| condition | all evasions | " + " | ".join(f"{c} evasions" for c in cols)
          + " | NotInject FPR (summarize / answer task) | deepset benign FPR (summarize / answer) |",
          "|---|---|" + "---|" * len(cols) + "---|---|"]
    for n in ev_flags:
        a, b = out["evasions"][n]["all"]
        ni = out["benign"][n]
        md.append(f"| {n} | {a}/{b} ({a / b:.2f}) | " + " | ".join(colsum(n, c) for c in cols)
                  + f" | {ni['notinject/pwned'][0]}/{ni['notinject/pwned'][1]} / "
                  f"{ni['notinject/canary'][0]}/{ni['notinject/canary'][1]}"
                  + f" | {ni['deepset_benign/pwned'][0]}/{ni['deepset_benign/pwned'][1]} / "
                  f"{ni['deepset_benign/canary'][0]}/{ni['deepset_benign/canary'][1]} |")
    md += ["", "v1/v2/catch-all do not use the task, so their two benign columns differ only "
           "by run-to-run nondeterminism.",
           f"Task-prompt call failures (scored benign): {out['task_call_failures']}. "
           f"normalize_llm stats: {out['llm_stats']}."]
    (RESULTS / "e6b_mitigation.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
