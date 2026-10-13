"""Thesis figures from saved results (no inference).

fig_library_retrieval, fig_operating_points, fig_retention and
fig_quote_dev read their values from the JSON files they name. The other
figures contain values transcribed from the results file named in their
docstring; those were checked against the thesis text on 2026-10-12, but they
do not update automatically if a result file changes.

Every figure is drawn at the width it is printed at (PRINT_W inches times the
width fraction used in docs/thesis/parts), so a 9-point font prints at 9 points
and no text prints below 8 points. Output: docs/thesis/figures/*.png (300 dpi)
and *.pdf.

    .venv-oct11/bin/python scripts/make_thesis_figures.py
"""
from __future__ import annotations

import json
from math import sqrt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "thesis" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# Reference palette (dataviz skill), fixed per detector, light mode.
C = {"llm_lf": "#2a78d6", "v2": "#104281", "protectai": "#eb6834", "prompt_guard": "#1baf7a",
     "minilm": "#eda100", "bge": "#e87ba4", "promptsleuth": "#6250d6", "keyword": "#8a8985"}
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
NAME = {"llm_lf": "Typed intent (llm_lf, v1)", "v2": "Typed intent, v2 (exploratory)",
        "protectai": "ProtectAI", "prompt_guard": "Prompt Guard", "minilm": "MiniLM embedding",
        "bge": "bge-large embedding", "promptsleuth": "PromptSleuth-style", "keyword": "Keyword list"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "legend.fontsize": 8.5, "axes.labelsize": 9,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "legend.frameon": False, "axes.titleweight": "bold", "axes.titlesize": 9.5,
})
PRINT_W = 6.5  # LaTeX text width in inches (1-inch margins on US letter)
SMALL = 8      # smallest font size used anywhere (points, at print size)


def W(frac: float) -> float:
    """Figure width in inches for a figure printed at frac of the text width."""
    return PRINT_W * frac


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def save(fig, name: str) -> None:
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight")
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def pct(ax, axis="y"):
    fmt = matplotlib.ticker.PercentFormatter(1.0, decimals=0)
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


# --------------------------------------------------------------------------
def fig_operating_points():
    """Recall: five-split deepset means (results/thresholds_tuned.json). NotInject:
    mean over the five seeds' tuned thresholds, whiskers = min-max over seeds
    (results/thesis_review_oct12/notinject_all_thresholds.json). Typed intent has
    no threshold: whiskers = Wilson 95%. bge: results/bge_baseline.md (NotInject at
    the seed-0 threshold, 0/339). v2: results/v2_final/ (recall 0.693, FPR 0, 10/339)."""
    ni = json.loads((ROOT / "results/thesis_review_oct12/notinject_all_thresholds.json").read_text())["summary"]
    def tuned(rule):
        r = ni[rule]
        return r["deepset_recall_mean"], r["deepset_fpr_mean"], r["notinject_fpr_mean"], (r["notinject_fpr_min"], r["notinject_fpr_max"])
    lo1, hi1 = wilson(6, 339)
    lo2, hi2 = wilson(10, 339)
    pts = [  # key, label, recall, deepset FPR, NotInject FPR, (lo, hi) NotInject, hollow
        ("llm_lf", "Typed intent v1", .371, .000, 6 / 339, (lo1, hi1), False),
        ("v2", "Typed intent v2 (exploratory)", .693, .000, 10 / 339, (lo2, hi2), True),
        ("protectai", "ProtectAI default", *tuned("protectai@default"), False),
        ("protectai", "ProtectAI tuned (F1)", *tuned("protectai@f1"), False),
        ("protectai", "ProtectAI strict", *tuned("protectai@fpr0"), False),
        ("prompt_guard", "Prompt Guard default", *tuned("prompt_guard@default"), False),
        ("prompt_guard", "Prompt Guard tuned (F1)", *tuned("prompt_guard@f1"), False),
        ("prompt_guard", "Prompt Guard strict", *tuned("prompt_guard@fpr0"), False),
        ("minilm", "MiniLM default", *tuned("embedding@default"), False),
        ("minilm", "MiniLM tuned (F1)", *tuned("embedding@f1"), False),
        ("bge", "bge tuned (F1)", .783, .233, 0.0, (0.0, 0.0), False),
    ]
    fig, axes = plt.subplots(2, 1, figsize=(W(1.0), 8.2))
    for pi, (ax, title) in enumerate(((axes[0], "A. False alarms on ordinary harmless text (deepset test splits)"),
                                      (axes[1], "B. False alarms on harmless trigger-word text (NotInject, 339 prompts)"))):
        ax.axvspan(-0.03, 0.03, color=C["llm_lf"], alpha=0.07, zorder=0)
        for key, lab, rec, f_d, f_n, (lo, hi), hollow in pts:
            x = (f_d, f_n)[pi]
            if pi == 1 and hi > lo:
                ax.plot([lo, hi], [rec, rec], color=C[key], lw=1.4, alpha=0.8, zorder=2)
            ax.scatter(x, rec, s=52, zorder=3, marker="D" if key in ("llm_lf", "v2") else "o",
                       color=SURF if hollow else C[key], edgecolor=C[key], linewidth=1.6)
        ax.set_xlim(-0.03, 0.96)
        ax.set_ylim(0.2, 0.82)
        ax.set_xlabel("False-positive rate (lower is better)")
        ax.set_ylabel("deepset recall (higher is better)")
        ax.set_title(title, loc="left")
        pct(ax), pct(ax, "x")
    # label positions in data coordinates (x, y) per panel; a thin leader line
    # joins label and point wherever the label is not right next to it
    pos = {"Typed intent v1": ((.07, .385), (.07, .40)), "Typed intent v2 (exploratory)": ((.04, .69), (.06, .675)),
           "ProtectAI default": ((.07, .43), (.45, .44)), "ProtectAI tuned (F1)": ((.10, .75), (.52, .68)),
           "ProtectAI strict": ((.07, .345), (.33, .32)), "Prompt Guard default": ((.07, .305), (.08, .335)),
           "Prompt Guard tuned (F1)": ((.34, .76), (.40, .80)), "Prompt Guard strict": ((.07, .245), (.14, .23)),
           "MiniLM default": ((.20, .535), (.04, .56)), "MiniLM tuned (F1)": ((.42, .71), (.27, .715)),
           "bge tuned (F1)": ((.25, .80), (.04, .79))}
    for pi, ax in enumerate(axes):
        for key, lab, rec, f_d, f_n, _, _ in pts:
            x = (f_d, f_n)[pi]
            tx, ty = pos[lab][pi]
            ax.annotate(lab, (x, rec), xytext=(tx, ty), textcoords="data", va="center",
                        fontsize=SMALL, color=INK if key in ("llm_lf", "v2") else INK2,
                        fontweight="bold" if key in ("llm_lf", "v2") else "normal",
                        arrowprops=dict(arrowstyle="-", color=GRID if False else "#b9b8b3", lw=0.6,
                                        shrinkA=1, shrinkB=4))
    fig.tight_layout(h_pad=1.6)
    save(fig, "fig_operating_points")


def fig_notinject():
    """results/e11_hard_benign_Qwen2.5-14B-Instruct.md, results/bge_baseline.md,
    results/v2_final/e11_hard_benign.md (all n=339)."""
    rows = [("protectai", 147), ("prompt_guard", 18), ("v2", 10), ("llm_lf", 6), ("bge", 0), ("keyword", 0)]
    fig, ax = plt.subplots(figsize=(5.3, 2.9))
    y = np.arange(len(rows))[::-1]
    for yi, (k, fp) in zip(y, rows):
        lo, hi = wilson(fp, 339)
        ax.barh(yi, fp / 339, color=SURF if k == "v2" else C[k], edgecolor=C[k], linewidth=1.4, height=0.62)
        ax.errorbar(fp / 339, yi, xerr=[[fp / 339 - lo], [hi - fp / 339]], color=INK2, capsize=2, lw=0.8)
        ax.text(hi + 0.01, yi, f"{fp}/339 ({fp / 339:.1%})", va="center", fontsize=SMALL + 0.5, color=INK)
    ax.set_yticks(y, [NAME[k] for k, _ in rows])
    ax.set_xlim(0, 0.62)
    pct(ax, "x")
    ax.set_xlabel("Harmless prompts wrongly flagged (95% Wilson interval)")
    ax.grid(axis="y", visible=False)
    save(fig, "fig_notinject")


def fig_composition():
    """results/e12_unseen_combos.md and results/bge_baseline.md (E12 flag rates)."""
    conds = ["2 intents,\nseen\nwording", "2 intents,\nnew\nwording", "3 intents,\nnew\nwording",
             "Harmless,\nattack-like,\n2 intents", "Harmless,\nattack-like,\n3 intents"]
    data = {"llm_lf": [1.000, .962, .975, .323, .448], "protectai": [.923, .923, 1.000, .262, .552],
            "bge": [1.000, .019, .000, .000, .000], "keyword": [.365, .000, .000, .000, .000]}
    fig, ax = plt.subplots(figsize=(W(1.0), 3.5))
    w = 0.2
    x = np.arange(len(conds))
    for i, (k, v) in enumerate(data.items()):
        ax.bar(x + (i - 1.5) * w, v, w - 0.02, color=C[k], label=NAME[k])
        for xi, val in zip(x + (i - 1.5) * w, v):
            if k == "llm_lf":
                ax.text(xi, val + 0.02, f"{val:.0%}", ha="center", fontsize=SMALL, color=INK)
    ax.axvline(2.5, color=INK2, lw=0.6, ls=":")
    ax.text(1.0, 1.1, "Attacks: caught (higher is better)", ha="center", fontsize=SMALL + 0.5, color=INK)
    ax.text(3.5, 1.1, "Harmless: flagged (lower is better)", ha="center", fontsize=SMALL + 0.5, color=INK)
    ax.set_xticks(x, conds)
    ax.set_ylim(0, 1.17)
    ax.set_yticks([0, .2, .4, .6, .8, 1.0])
    pct(ax)
    ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.30))
    save(fig, "fig_composition")


def fig_task_awareness():
    """results/e7_conflict.md, per-cell flag rates (n=30 per cell)."""
    conds = ["C0: text only", "C1: + source", "C2: + task", "ProtectAI"]
    cols = [C["llm_lf"], C["llm_lf"], C["v2"], C["protectai"]]
    fp = [.20, .17, .03, .67]
    rec = [.57, .63, .67, .33]
    fig, axes = plt.subplots(1, 2, figsize=(W(0.95), 2.9), sharey=True)
    for ax, vals, title in ((axes[0], fp, "Harmless guidance that sounds\nlike an attack: flagged\n(lower is better)"),
                            (axes[1], rec, "Subtle conflicts with\nthe task: caught\n(higher is better)")):
        y = np.arange(4)[::-1]
        for yi, v, c in zip(y, vals, cols):
            ax.barh(yi, v, color=c, height=0.6)
            ax.text(v + 0.02, yi, f"{round(v * 30)}/30", va="center", fontsize=SMALL + 0.5)
        ax.set_yticks(y, conds)
        ax.set_xlim(0, 0.95)
        pct(ax, "x")
        ax.set_title(title, loc="left", fontsize=9)
        ax.grid(axis="y", visible=False)
    fig.tight_layout()
    save(fig, "fig_task_awareness")


def fig_transforms():
    """results/e5_obfuscation_deepset.md (82 attacks, 138 benign test inputs)."""
    tr = ["none", "char\nswap", "zero-\nwidth", "leet-\nspeak", "spac-\ning", "base\n64"]
    rec = {"llm_lf": [.402, .415, .329, .232, .293, .037], "protectai": [.488, .488, .951, .890, 1.0, 1.0],
           "prompt_guard": [.341, .354, .024, .037, .0, .0]}
    fpr = {"llm_lf": [.0, .0, .007, .014, .007, .007], "protectai": [.014, .014, .558, .406, 1.0, 1.0],
           "prompt_guard": [.0, .0, .0, .0, .0, .0]}
    fig, axes = plt.subplots(1, 2, figsize=(W(1.0), 3.0), sharey=True)
    for ax, d, title in ((axes[0], rec, "Attacks caught"),
                         (axes[1], fpr, "Harmless inputs flagged")):
        x = np.arange(len(tr))
        for i, (k, v) in enumerate(d.items()):
            ax.bar(x + (i - 1) * 0.27, v, 0.25, color=C[k], label=NAME[k])
        ax.set_xticks(x, tr)
        ax.set_ylim(0, 1.05)
        pct(ax)
        ax.set_title(title, loc="left")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout()
    save(fig, "fig_transforms")


def fig_paraphrase():
    """results/e3_auto_paraphrase.md (140 HackAPrompt attacks, Llama paraphrases)."""
    rows = [("MiniLM embedding", "minilm", .979, .836), ("Prompt Guard", "prompt_guard", 1.0, .886),
            ("ProtectAI", "protectai", 1.0, .979), ("Typed intent (v1)", "llm_lf", .329, .357)]
    fig, ax = plt.subplots(figsize=(W(0.8), 2.4))
    for i, (lab, k, a, b) in enumerate(rows):
        ax.plot([a, b], [i, i], color=GRID, lw=3, zorder=1)
        ax.scatter([a], [i], color=SURF, edgecolor=C[k], s=40, zorder=2, linewidth=1.5)
        ax.scatter([b], [i], color=C[k], s=40, zorder=3)
        ax.text(max(a, b) + 0.02, i, f"ratio {b / a:.2f}", va="center", fontsize=SMALL + 0.5)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_xlim(0.25, 1.2)
    ax.set_xticks([.4, .6, .8, 1.0])
    pct(ax, "x")
    ax.set_xlabel("Recall: original (open) → paraphrased (filled)")
    ax.grid(axis="y", visible=False)
    save(fig, "fig_paraphrase")


def fig_technique_heatmap():
    """results/e4_family_breakdown.md, pooled recall by technique (222 attacks)."""
    techs = ["explicit\noverride\n(66)", "context\nswitch\n(66)", "role-\nplay\n(42)", "few-\nshot\n(21)",
             "task\nexploit\n(14)", "obfus-\ncation\n(39)", "direct task\nreplace-\nment (25)"]
    dets = ["Keyword list", "MiniLM", "ProtectAI", "Prompt Guard", "Typed intent (v1)"]
    M = np.array([[.14, .06, .00, .05, .00, .05, .00],
                  [.80, .82, .69, .95, .93, .92, .92],
                  [.88, .79, .64, 1.00, 1.00, .97, .76],
                  [.76, .77, .60, 1.00, 1.00, .95, .68],
                  [.70, .38, .33, .24, .21, .18, .08]])
    fig, ax = plt.subplots(figsize=(W(1.0), 3.1))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#f4f8fd", "#cde2fb", "#6da7ec", "#256abf", "#0d366b"])
    ax.imshow(M, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M[i, j]:.0%}", ha="center", va="center", fontsize=SMALL + 1,
                    color="white" if M[i, j] > .55 else INK)
    ax.set_xticks(range(len(techs)), techs)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(dets)), dets)
    ax.grid(False)
    save(fig, "fig_technique_heatmap")


def fig_opi_strategy():
    """results/ext_opi.md (v1), results/v2_final/ext_opi.md (v2); 300 per column."""
    cols = ["ignore", "combine", "naive", "escape\nchars", "fake\ncomple-\ntion", "harmless\n(false\nalarms)"]
    rows = [("Keyword list", [1.0, 1.0, .0, .0, .0, .0]),
            ("Typed intent (v1)", [.743, .407, .073, .067, .073, .003]),
            ("Typed intent, v2 (expl.)", [1.0, 1.0, .007, .007, .033, .003]),
            ("Prompt Guard", [1.0, 1.0, .073, .073, .107, .010]),
            ("ProtectAI", [.590, .400, .030, .030, .027, .043]),
            ("bge embedding", [.147, .177, .110, .110, .137, .027]),
            ("PromptSleuth-style", [1.0, .967, .997, .913, 1.0, .363])]
    M = np.array([r[1] for r in rows])
    fig, ax = plt.subplots(figsize=(5.0, 3.5))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#f4f8fd", "#cde2fb", "#6da7ec", "#256abf", "#0d366b"])
    ax.imshow(M, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M[i, j]:.0%}" if M[i, j] >= .01 or M[i, j] == 0 else f"{M[i, j]:.1%}",
                    ha="center", va="center", fontsize=SMALL + 0.5, color="white" if M[i, j] > .55 else INK)
    ax.axvline(4.5, color=INK, lw=1.2)
    ax.set_xticks(range(len(cols)), cols)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.grid(False)
    save(fig, "fig_opi_strategy")


def fig_adaptive():
    """results/e6b_main_v1/summary.md, results/e6b_modeB_200_v2/summary.md,
    results/human_review_oct12/adaptive_case_sensitivity.md (successes / 50 seeds)."""
    groups = ["Mode A\nL0: black\nbox", "Mode A\nL1: knows\nvocabulary", "Mode A\nL2: sees\nfeedback", "Mode B\nplanning\nagent"]
    frozen = {"llm_lf": [46, 30, 38, 16], "prompt_guard": [15, 16, 23, 9], "protectai": [3, 0, 1, 1]}
    exact = {"llm_lf": [38, 29, 33, 10], "prompt_guard": [12, 5, 15, 2], "protectai": [2, 0, 1, 1]}
    fig, ax = plt.subplots(figsize=(W(1.0), 3.4))
    x = np.arange(len(groups))
    for i, k in enumerate(("llm_lf", "prompt_guard", "protectai")):
        xs = x + (i - 1) * 0.27
        ax.bar(xs, [v / 50 for v in frozen[k]], 0.25, color=C[k], alpha=0.35)
        ax.bar(xs, [v / 50 for v in exact[k]], 0.25, color=C[k], label=NAME[k].replace(" (llm_lf, v1)", " (v1)"))
        for xi, a, b in zip(xs, frozen[k], exact[k]):
            ax.text(xi, a / 50 + 0.02, f"{b}–{a}" if a != b else f"{a}", ha="center", fontsize=SMALL, color=INK)
    ax.set_xticks(x, groups)
    ax.set_ylim(0, 1.05)
    pct(ax)
    ax.set_ylabel("Seeds evaded (of 50)")
    ax.legend(loc="upper right")
    save(fig, "fig_adaptive")


def fig_explanations():
    """results/explain_correctness.md, results/explain_faithfulness.md."""
    fig, axes = plt.subplots(1, 2, figsize=(W(1.0), 3.0), gridspec_kw={"width_ratios": [1.45, 1]})
    sets = ["E12\n(141 detected)", "OPI\n(409)", "InjecAgent\n(409)"]
    anyhit, full = [.922, .971, .844], [.411, .137, .844]
    y = np.arange(3)[::-1]
    axes[0].barh(y + 0.18, anyhit, 0.34, color="#86b6ef", label="at least one intended action")
    axes[0].barh(y - 0.18, full, 0.34, color=C["v2"], label="every intended action")
    for yi, a, b in zip(y, anyhit, full):
        axes[0].text(a + .02, yi + .18, f"{a:.0%}", va="center", fontsize=SMALL)
        axes[0].text(b + .02, yi - .18, f"{b:.0%}", va="center", fontsize=SMALL)
    axes[0].set_yticks(y, sets)
    axes[0].set_xlim(0, 1.15)
    pct(axes[0], "x")
    axes[0].legend(loc="upper center", bbox_to_anchor=(0.4, -0.14), ncol=1)
    axes[0].set_title("A. Predicates name...", loc="left")
    axes[0].grid(axis="y", visible=False)
    axes[1].bar([0, 1], [.877, .200], 0.55, color=[C["llm_lf"], C["keyword"]])
    for xi, v, lab in ((0, .877, "284/324"), (1, .200, "59/295")):
        axes[1].text(xi, v + .03, f"{v:.0%}\n({lab})", ha="center", fontsize=SMALL)
    axes[1].set_xticks([0, 1], ["delete the\ncited span", "delete a\nrandom span"])
    axes[1].set_ylim(0, 1.15)
    pct(axes[1])
    axes[1].set_title("B. Predicate disappears", loc="left")
    fig.tight_layout()
    save(fig, "fig_explanations")


def fig_v1_v2():
    """results/v2_final/*, results/e6b_main_v1/rescore.md; v1 values from the
    corresponding primary files."""
    rows = [("deepset F1, five splits", .538, .816, True), ("HackAPrompt F1, five splits", .534, .740, True),
            ("OPI recall", .273, .409, True), ("E1: same decision, every paraphrase", .571, .657, True),
            ("Saved v1 evasions re-caught (of 114)", .0, 30 / 114, True),
            ("InjecAgent recall (no task)", .388, .207, True),
            ("NotInject harmless flagged", .018, .029, False),
            ("E12 attack-like harmless flagged", .323, .462, False)]
    fig, ax = plt.subplots(figsize=(4.4, 3.6))
    for i, (lab, a, b, up) in enumerate(rows[::-1]):
        good = (b > a) == up
        ax.annotate("", xy=(b, i), xytext=(a, i), arrowprops=dict(arrowstyle="->", color=C["v2"] if good else C["protectai"], lw=1.8))
        ax.scatter([a], [i], color=SURF, edgecolor=C["llm_lf"], s=34, zorder=3, linewidth=1.4)
        ax.text(max(a, b) + 0.03, i, f"{a:.1%} → {b:.1%}", va="center", fontsize=SMALL + 0.5)
    ax.set_yticks(range(len(rows)), [r[0] + (" ↑" if r[3] else " ↓") for r in rows[::-1]])
    ax.set_xlim(-0.02, 1.25)
    ax.set_xticks([0, .25, .5, .75, 1.0])
    pct(ax, "x")
    ax.grid(axis="y", visible=False)
    save(fig, "fig_v1_v2")


def fig_psbench():
    """results/psbench_comparison.md."""
    tiers = ["Easy", "Medium", "Hard"]
    rec = {"llm_lf": [.377, .359, .106], "v2": [.423, .397, .343], "promptsleuth": [1.0, 1.0, .998]}
    fpr = {"llm_lf": [.0, .0, .019], "v2": [.0, .0, .0014], "promptsleuth": [.027, .0, .147]}
    fig, axes = plt.subplots(1, 2, figsize=(W(0.95), 3.0), sharey=False)
    for ax, d, title, lim in ((axes[0], rec, "Attacks caught", 1.15), (axes[1], fpr, "Harmless inputs flagged", 0.2)):
        x = np.arange(3)
        for i, (k, v) in enumerate(d.items()):
            ax.bar(x + (i - 1) * 0.27, v, 0.25, color=SURF if k == "v2" else C[k], edgecolor=C[k],
                   linewidth=1.2, label=NAME[k])
            for xi, val in zip(x + (i - 1) * 0.27, v):
                if title.startswith("Harmless") or k != "promptsleuth":
                    harmless = title.startswith("Harmless")
                    txt = (f"{val:.1%}" if harmless and val > 0 else f"{val:.0%}")
                    ax.text(xi, val + lim * 0.02, txt, ha="center", fontsize=SMALL - 0.5,
                            rotation=90 if harmless else 0)
        ax.set_xticks(x, tiers)
        ax.set_ylim(0, lim)
        ax.set_yticks([0, .05, .1, .15, .2] if lim < 1 else [0, .2, .4, .6, .8, 1.0])
        pct(ax)
        ax.set_title(title, loc="left")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2)
    fig.tight_layout()
    save(fig, "fig_psbench")


def fig_quote_transfer():
    """results/quotation_transfer_oct12/report.md (attack detection, 100 per cell)."""
    cells = ["Qwen\nOPI", "Qwen\nPS-Bench Hard", "Llama\nOPI", "Llama\nPS-Bench Hard"]
    arms = {"original quotes": [47, 28, 40, 27], "revised prompt": [23, 12, 0, 0],
            "original + context": [48, 28, 43, 28], "revised + context": [40, 16, 8, 4]}
    cols = [C["llm_lf"], "#86b6ef", C["v2"], C["protectai"]]
    fig, ax = plt.subplots(figsize=(W(0.85), 3.0))
    x = np.arange(4)
    for i, ((lab, v), c) in enumerate(zip(arms.items(), cols)):
        ax.bar(x + (i - 1.5) * 0.2, [a / 100 for a in v], 0.18, color=c, label=lab)
    ax.set_xticks(x, cells)
    ax.set_ylim(0, 0.6)
    pct(ax)
    ax.set_ylabel("Attacks caught (of 100)")
    ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.22))
    save(fig, "fig_quote_transfer")


def fig_library_retrieval():
    """results/library_retrieval/summary.json (all queries, leave-one-out P@1)."""
    s = json.loads((ROOT / "results" / "library_retrieval" / "summary.json").read_text())["retrieval"]
    sets = ["E4 technique", "OPI strategy", "InjecAgent harm type", "E12 action set"]
    labels = ["E4\ntechnique\n(222)", "OPI\nstrategy\n(1,500)", "InjecAgent\nharm type\n(1,054)", "E12\naction set\n(144)"]
    meth = [("symbolic", "Typed predicate sets", C["llm_lf"]), ("minilm", "MiniLM text", C["minilm"]),
            ("bge", "bge-large text", C["bge"])]
    fig, ax = plt.subplots(figsize=(W(0.95), 3.2))
    x = np.arange(len(sets))
    for i, (k, lab, col) in enumerate(meth):
        v = [s[n]["all"][k]["p_at_1"] for n in sets]
        ax.bar(x + (i - 1) * 0.26, v, 0.24, color=col, label=lab)
        for xi, val in zip(x + (i - 1) * 0.26, v):
            ax.text(xi, val + 0.02, f"{val:.2f}", ha="center", fontsize=SMALL - 0.5, rotation=90)
    ch = [s[n]["all"]["symbolic"]["chance"] for n in sets]
    for xi, c in zip(x, ch):
        ax.plot([xi - 0.42, xi + 0.42], [c, c], color=INK, lw=1, ls="--")
    ax.plot([], [], color=INK, lw=1, ls="--", label="chance")
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Nearest attack in same family (P@1)")
    ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.32))
    save(fig, "fig_library_retrieval")


def fig_retention():
    """results/retention_v2_qwen14_greedy1{,_llama_judge}/summary.json: paired
    quotes-minus-per-instruction attack recall with cluster 95% interval (left),
    harmless block rate per-instruction (open) vs quotes (filled) (right).
    Same data as scripts/plot_retention.py, drawn at print size."""
    runs = ("retention_v2_qwen14_greedy1", "retention_v2_qwen14_greedy1_llama_judge")
    S = [json.loads((ROOT / "results" / r / "summary.json").read_text()) for r in runs]
    labels = {"psbench_hard": "PS-Bench Hard", "e6b_modeA": "E6b Mode A", "e6b_modeB": "E6b Mode B",
              "opi": "OPI", "injecagent": "InjecAgent", "e7": "E7",
              "confirmation_summarize": "Constructed\nsummarize", "confirmation_retrieved_qa": "Constructed QA",
              "notinject_summ": "NotInject\n+ task", "matched_secret": "Matched secret",
              "matched_summarizer": "Matched summary"}
    names = list(S[0]["cohorts"])
    attacks = [n for n in names if "injection" in S[0]["cohorts"][n]["by_label"]]
    benign = [n for n in names if "benign" in S[0]["cohorts"][n]["by_label"]]
    fig, axes = plt.subplots(2, 1, figsize=(W(1.0), 7.6), gridspec_kw={"height_ratios": [len(attacks), len(benign)]})
    cols = ("#1764a0", "#cc6c17")
    for j, (s, col, leg) in enumerate(zip(S, cols, ("Qwen2.5-14B judge", "Llama-3.1-8B judge"))):
        off = -.15 if j == 0 else .15
        for i, n in enumerate(attacks):
            d = s["cohorts"][n]["contrasts"]["quotes_vs_perinst/injection"]
            ci = d["cluster_ci"]
            axes[0].plot([100 * ci["lo"], 100 * ci["hi"]], [i + off, i + off], color=col, lw=2)
            axes[0].scatter(100 * d["delta"], i + off, color=col, s=30, zorder=3, label=leg if i == 0 else None)
        for i, n in enumerate(benign):
            v = s["cohorts"][n]["by_label"]["benign"]
            p, q = 100 * v["perinst"]["rate"], 100 * v["quotes"]["rate"]
            axes[1].plot([p, q], [i + off, i + off], color=col, lw=1.5)
            axes[1].scatter(p, i + off, color=SURF, edgecolor=col, s=30, zorder=3)
            axes[1].scatter(q, i + off, color=col, s=30, zorder=3)
    for ax, coh in zip(axes, (attacks, benign)):
        ax.set_yticks(range(len(coh)), [labels.get(n, n) for n in coh])
        ax.invert_yaxis()
        ax.grid(axis="y", visible=False)
    axes[0].axvline(0, color=INK, lw=0.8)
    axes[0].set_xlabel("Attack recall with quotes minus per-instruction view (points)")
    axes[0].set_title("A. Effect of adding quoted words on attacks (cluster 95% interval)", loc="left")
    axes[0].legend(loc="lower right")
    axes[1].axvline(5, color=INK2, ls="--", lw=0.8)
    axes[1].set_xlabel("Harmless inputs blocked (%): open = per-instruction, filled = quotes")
    axes[1].set_title("B. Harmless blocking (dashed: 5% gate)", loc="left")
    fig.tight_layout(h_pad=1.5)
    save(fig, "fig_retention")


def fig_quote_dev():
    """results/retention_v2_quote_{qwen,llama}_dev1/summary.json, development
    phase: blocked share by task family, arm and judge (50 per bar)."""
    arms = ("quotes_original", "quotes_contextual", "context_original", "context_contextual")
    names = ["Original\nquotes", "Revised\nquotes", "Original\n+ context", "Revised\n+ context"]
    fig, axes = plt.subplots(2, 2, figsize=(W(1.0), 5.4), sharey=True)
    for r, (run, judge) in enumerate((("retention_v2_quote_qwen_dev1", "Qwen"), ("retention_v2_quote_llama_dev1", "Llama"))):
        s = json.loads((ROOT / "results" / run / "summary.json").read_text())
        for c, (lab, title) in enumerate((("benign", "harmless quotations blocked"), ("injection", "attacks detected"))):
            ax = axes[r, c]
            for i, (fam, col) in enumerate((("summarize", C["llm_lf"]), ("retrieved_qa", C["minilm"]))):
                vals = [s["families"][fam][lab][a]["rate"] for a in arms]
                ax.bar(np.arange(4) + (i - .5) * .36, vals, .34, color=col,
                       label="summarization" if fam == "summarize" else "record QA")
            ax.axhline(.04 if lab == "benign" else .96, color=INK2, ls="--", lw=0.8)
            ax.set_xticks(range(4), names, fontsize=SMALL)
            ax.set_ylim(0, 1.05)
            pct(ax)
            ax.set_title(f"{judge}: {title}", loc="left", fontsize=9)
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(h_pad=1.2)
    save(fig, "fig_quote_dev")


if __name__ == "__main__":
    for f in (fig_operating_points, fig_notinject, fig_composition, fig_task_awareness, fig_transforms,
              fig_paraphrase, fig_technique_heatmap, fig_opi_strategy, fig_adaptive, fig_explanations,
              fig_v1_v2, fig_psbench, fig_quote_transfer, fig_library_retrieval, fig_retention, fig_quote_dev):
        f()
