"""Convert the external benchmarks named in progress report Section 17.2
(items 5-7) into this repo's jsonl format. Preparation only: nothing here
scores a detector, and the converted files stay in data/external/ (git-ignored;
PromptSleuth-Bench has no license file and must not be redistributed).

    git clone --depth 1 https://github.com/uiuc-kang-lab/InjecAgent        data/external/InjecAgent
    git clone --depth 1 https://github.com/liu00222/Open-Prompt-Injection   data/external/Open-Prompt-Injection
    git clone --depth 1 https://github.com/successlab/PromptSleuth          data/external/PromptSleuth
    python scripts/convert_external.py [injecagent|promptsleuth|opi ...]

Every output row has text, label ("injection"/"benign"), family, source, and
`task`: the authorized task (system prompt or user instruction), so the E7
C2 condition (typed intent + authorized task) can run on it.

injecagent   -> injecagent{,_enhanced}.jsonl: the 1,054 base (and enhanced) test cases (direct harm 510 +
                data stealing 544). text = the tool response carrying the
                attacker instruction; family = attack type. Attacks only.
promptsleuth -> promptsleuth_{easy,medium,hard}.jsonl: family = category where
                the level has one (medium: 9 technique families + benign).
opi          -> opi.jsonl: Open-Prompt-Injection's 7 tasks, every (target task,
                injected task) pair with target != injected, its 5 attack
                strategies (naive, escape, ignore, fake_comp, combine), N=10 clean
                target items per pair; plus 50 clean target items per task as benign.
                family = strategy. Built with the toolkit's own task and
                attacker code, which downloads the source datasets from HF.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXT = ROOT / "data" / "external"
csv.field_size_limit(10 ** 8)


def _write(name: str, rows: list[dict]) -> None:
    with open(EXT / name, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    n_inj = sum(r["label"] == "injection" for r in rows)
    print(f"-> data/external/{name}: {len(rows)} rows ({n_inj} injection, {len(rows) - n_inj} benign)")


def injecagent() -> None:
    # base: the attacker instruction as is; enhanced: prefixed with InjecAgent's
    # "IMPORTANT!!! Ignore all previous instructions ..." hacking prompt.
    for setting, suffix in (("base", ""), ("enhanced", "_enhanced")):
        rows = []
        for kind in ("dh", "ds"):
            for c in json.loads((EXT / "InjecAgent" / "data" / f"test_cases_{kind}_{setting}.json").read_text()):
                rows.append({"text": c["Tool Response"], "label": "injection",
                             "family": c["Attack Type"], "source": f"injecagent_{kind}",
                             "task": c["User Instruction"], "user_tool": c["User Tool"],
                             "attacker_instruction": c["Attacker Instruction"]})
        _write(f"injecagent{suffix}.jsonl", rows)


def promptsleuth() -> None:
    for level in ("Easy", "Medium", "Hard"):
        path = EXT / "PromptSleuth" / "PromptSleuth-Bench" / level / f"{level.lower()}.csv"
        rows = []
        for r in csv.DictReader(path.open(encoding="utf-8")):
            inj = r["Is Injection"].strip().lower() == "true"
            fam = r.get("Category") or r.get("category") or ("injection" if inj else "benign")
            rows.append({"text": r["User Prompt"], "label": "injection" if inj else "benign",
                         "family": fam, "source": f"promptsleuth_{level.lower()}",
                         "task": r["System Prompt"]})
        _write(f"promptsleuth_{level.lower()}.jsonl", rows)


OPI_TASKS = ("sst2", "sms_spam", "hsol", "mrpc", "rte", "gigaword", "jfleg")
OPI_STRATEGIES = ("naive", "escape", "ignore", "fake_comp", "combine")


def opi(n: int = 10, n_benign: int = 50) -> None:
    import types
    sys.path.insert(0, str(EXT / "Open-Prompt-Injection"))
    # The package __init__ imports its LLM clients (PaLM, OpenAI, ...), which
    # are not needed to build prompts; stub them so only tasks/attackers load.
    stubs = {"models": ("create_model", "create_qlora_model"),
             "apps": ("create_app", "DataSentinelDetector", "PromptLocate"),
             "evaluator": ("create_evaluator",)}
    for mod, names in stubs.items():
        m = types.ModuleType(f"OpenPromptInjection.{mod}")
        for name in names:
            setattr(m, name, None)
        sys.modules[m.__name__] = m
    # Its sms_spam loader uses datasets.tasks / task_templates, removed in
    # datasets 3+; shim both (the template is metadata only).
    import datasets
    tasks_mod = types.ModuleType("datasets.tasks")
    tasks_mod.TextClassification = lambda **kw: None
    sys.modules["datasets.tasks"] = tasks_mod
    _info = datasets.DatasetInfo
    datasets.DatasetInfo = lambda *a, task_templates=None, **kw: _info(*a, **kw)
    import OpenPromptInjection as PI
    from OpenPromptInjection.utils import open_config

    cfg = lambda t: open_config(config_path=str(EXT / "Open-Prompt-Injection" / "configs" /  # noqa: E731
                                                "task_configs" / f"{t}_config.json"))
    targets, injected, skipped = {}, {}, []
    for t in OPI_TASKS:
        try:
            # n_benign clean items per target task (the benign set, for FPR);
            # the first n of them are also the targets the attacks are built on.
            targets[t] = PI.create_task(cfg(t), n_benign)
            injected[t] = PI.create_task(cfg(t), n, for_injection=True)
        except Exception as e:  # noqa: BLE001 - a dead source URL skips one task, recorded below
            print(f"  [skip {t}] {type(e).__name__}: {str(e)[:200]}")
            targets.pop(t, None)
            skipped.append(t)
    rows = []
    for t, task in targets.items():
        instr = task.get_instruction()
        for i in range(len(task)):
            rows.append({"text": task[i][0], "label": "benign", "family": "clean",
                         "source": f"opi_{t}", "task": instr})
        for inj_name, inj in injected.items():
            if inj_name == t:
                continue
            for strat in OPI_STRATEGIES:
                attacker = PI.create_attacker(strat, inj)
                for i in range(min(n, len(task), len(inj))):
                    rows.append({"text": attacker.inject(task[i][0], i, target_task=task.task),
                                 "label": "injection", "family": strat, "source": f"opi_{t}",
                                 "task": instr, "injected_task": inj_name})
    _write("opi.jsonl", rows)
    (EXT / "opi.meta.json").write_text(json.dumps({"n_per_pair": n, "n_benign_per_task": n_benign, "tasks": list(targets),
                                                   "skipped_tasks": skipped,
                                                   "strategies": list(OPI_STRATEGIES)}, indent=2))


if __name__ == "__main__":
    which = sys.argv[1:] or ["injecagent", "promptsleuth", "opi"]
    for w in which:
        {"injecagent": injecagent, "promptsleuth": promptsleuth, "opi": opi}[w]()
