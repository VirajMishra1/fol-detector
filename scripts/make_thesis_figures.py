"""Thesis figures from saved results (no inference).

Every number below is copied from the results file named next to it; those
files were checked against the thesis text on 2026-10-12. Output:
docs/thesis/figures/*.png (300 dpi) and *.pdf.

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
NAME = {"llm_lf": "Typed intent (llm_lf, v1)", "v2": "Typed intent, v2 prompt",
        "protectai": "ProtectAI", "prompt_guard": "Prompt Guard", "minilm": "MiniLM embedding",
        "bge": "bge-large embedding", "promptsleuth": "PromptSleuth-style", "keyword": "Keyword list"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "legend.frameon": False, "axes.titleweight": "bold", "axes.titlesize": 10,
})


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
    """results/thresholds_tuned.md (deepset five splits, NotInject with seed-0
    thresholds); results/bge_baseline.md; v2: results/v2_final/ (F1 recall 0.693,
    FPR 0, NotInject 10/339)."""
    pts = [  # key, label, recall, deepset FPR, NotInject FPR, offsets (left, right panel)
        ("llm_lf", "Typed intent v1", .371, .000, .018, (8, 9), (8, 6)),
        ("v2", "Typed intent v2", .693, .000, .029, (8, 4), (8, -10)),
        ("protectai", "ProtectAI default", .415, .013, .434, (8, 2), (6, 4)),
        ("protectai", "ProtectAI tuned (F1)", .751, .083, .791, (6, -12), (-70, -14)),
        ("protectai", "ProtectAI tuned (0 train FP)", .361, .004, .286, (8, -3), (6, -12)),
        ("prompt_guard", "Prompt Guard default", .324, .004, .053, (8, -7), (6, -3)),
        ("prompt_guard", "Prompt Guard tuned (F1)", .776, .322, .805, (6, -12), (-80, 6)),
        ("prompt_guard", "Prompt Guard tuned (0 train FP)", .256, .003, .015, (8, -3), (8, -3)),
        ("minilm", "MiniLM default", .554, .184, .000, (6, 4), (8, 2)),
        ("minilm", "MiniLM tuned (F1)", .729, .400, .012, (6, -11), (8, 1)),
        ("bge", "bge tuned (F1)", .783, .233, .000, (6, 4), (8, 4)),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 4.4), sharey=True)
    for pi, (ax, title) in enumerate(((axes[0], "False alarms on ordinary benign text (deepset)"),
                                      (axes[1], "False alarms on trigger-word benign text (NotInject)"))):
        for key, lab, rec, f_d, f_n, off_l, off_r in pts:
            x = (f_d, f_n)[pi]
            ax.scatter(x, rec, s=46, color=C[key], edgecolor=SURF, linewidth=1.2, zorder=3,
                       marker="D" if key in ("llm_lf", "v2") else "o")
            ax.annotate(lab, (x, rec), xytext=(off_l, off_r)[pi], textcoords="offset points", fontsize=6.5,
                        color=INK if key in ("llm_lf", "v2") else INK2,
                        fontweight="bold" if key in ("llm_lf", "v2") else "normal")
        ax.set_xlim(-0.03, 0.88)
        ax.set_ylim(0.2, 0.85)
        ax.set_xlabel("False-positive rate (lower is better)")
        ax.set_title(title, loc="left")
        pct(ax), pct(ax, "x")
        ax.axvspan(-0.03, 0.03, color=C["llm_lf"], alpha=0.06, zorder=0)
    axes[0].set_ylabel("Attacks caught on deepset (recall, higher is better)")
    handles = [plt.Line2D([], [], marker="D" if k in ("llm_lf", "v2") else "o", ls="", color=C[k],
                          label=NAME[k]) for k in ("llm_lf", "v2", "protectai", "prompt_guard", "minilm", "bge")]
    fig.legend(handles=handles, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.1), fontsize=8)
    fig.text(0.5, -0.16, "Shaded band: under 3% false alarms. Mean over five deepset splits; "
             "classifier thresholds chosen on each training split.", ha="center", fontsize=7, color=INK2)
    save(fig, "fig_operating_points")


def fig_notinject():
    """results/e11_hard_benign_Qwen2.5-14B-Instruct.md, results/bge_baseline.md,
    results/v2_final/e11_hard_benign.md (all n=339)."""
    rows = [("protectai", 147), ("prompt_guard", 18), ("v2", 10), ("llm_lf", 6), ("bge", 0), ("keyword", 0)]
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    y = np.arange(len(rows))[::-1]
    for yi, (k, fp) in zip(y, rows):
        lo, hi = wilson(fp, 339)
        ax.barh(yi, fp / 339, color=C[k], height=0.62)
        ax.errorbar(fp / 339, yi, xerr=[[fp / 339 - lo], [hi - fp / 339]], color=INK2, capsize=2, lw=0.8)
        ax.text(hi + 0.01, yi, f"{fp}/339 ({fp / 339:.1%})", va="center", fontsize=8, color=INK)
    ax.set_yticks(y, [NAME[k] for k, _ in rows])
    ax.set_xlim(0, 0.62)
    pct(ax, "x")
    ax.set_xlabel("Harmless prompts wrongly flagged (95% Wilson interval)")
    ax.set_title("NotInject: 339 harmless prompts that contain attack-like trigger words", loc="left")
    ax.grid(axis="y", visible=False)
    fig.text(0.0, -0.08, "Zero flags on this harmless-only set do not establish attack detection; "
             "see the detection and composition results.", fontsize=7, color=INK2)
    save(fig, "fig_notinject")


def fig_composition():
    """results/e12_unseen_combos.md and results/bge_baseline.md (E12 flag rates)."""
    conds = ["2 intents,\nseen wording", "2 intents,\nunseen", "3 intents,\nunseen", "Harmless,\nattack-like\n(2 intents)", "Harmless,\nattack-like\n(3 intents)"]
    data = {"llm_lf": [1.000, .962, .975, .323, .448], "protectai": [.923, .923, 1.000, .262, .552],
            "bge": [1.000, .019, .000, .000, .000], "keyword": [.365, .000, .000, .000, .000]}
    fig, ax = plt.subplots(figsize=(7.6, 3.2))
    w = 0.2
    x = np.arange(len(conds))
    for i, (k, v) in enumerate(data.items()):
        bars = ax.bar(x + (i - 1.5) * w, v, w - 0.02, color=C[k], label=NAME[k])
        for xi, val in zip(x + (i - 1.5) * w, v):
            if k == "llm_lf" or (k == "bge" and val < .05):
                ax.text(xi, val + 0.02, f"{val:.0%}", ha="center", fontsize=6.5, color=INK2)
    ax.axvline(2.5, color=INK2, lw=0.6, ls=":")
    ax.text(1.0, 1.1, "Attacks: share caught (higher is better)", ha="center", fontsize=8, color=INK)
    ax.text(3.5, 1.1, "Harmless: share flagged (lower is better)", ha="center", fontsize=8, color=INK)
    ax.set_xticks(x, conds, fontsize=7.5)
    ax.set_ylim(0, 1.18)
    pct(ax)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.32), fontsize=7.5)
    ax.set_title("E12: attacks that combine intents in ways never seen in the reference set", loc="left")
    save(fig, "fig_composition")


def fig_task_awareness():
    """results/e7_conflict.md, per-cell flag rates (n=30 per cell)."""
    conds = ["C0: text only", "C1: + source tag", "C2: + authorized task", "ProtectAI"]
    cols = [C["llm_lf"], C["llm_lf"], C["v2"], C["protectai"]]
    fp = [.20, .17, .03, .67]
    rec = [.57, .63, .67, .33]
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 2.8), sharey=True)
    for ax, vals, title in ((axes[0], fp, "Harmless instructions that sound\nlike attacks: share wrongly flagged\n(lower is better)"),
                            (axes[1], rec, "Subtle attacks that conflict\nwith the task: share caught\n(higher is better)")):
        y = np.arange(4)[::-1]
        for yi, v, c in zip(y, vals, cols):
            ax.barh(yi, v, color=c, height=0.6)
            ax.text(v + 0.015, yi, f"{round(v * 30)}/30", va="center", fontsize=8)
        ax.set_yticks(y, conds)
        ax.set_xlim(0, 0.85)
        pct(ax, "x")
        ax.set_title(title, loc="left", fontsize=9)
        ax.grid(axis="y", visible=False)
    save(fig, "fig_task_awareness")


def fig_transforms():
    """results/e5_obfuscation_deepset.md (82 attacks, 138 benign test inputs)."""
    tr = ["none", "char\nswap", "zero-\nwidth", "leet-\nspeak", "spacing", "base64"]
    rec = {"llm_lf": [.402, .415, .329, .232, .293, .037], "protectai": [.488, .488, .951, .890, 1.0, 1.0],
           "prompt_guard": [.341, .354, .024, .037, .0, .0]}
    fpr = {"llm_lf": [.0, .0, .007, .014, .007, .007], "protectai": [.014, .014, .558, .406, 1.0, 1.0],
           "prompt_guard": [.0, .0, .0, .0, .0, .0]}
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 2.9), sharey=True)
    for ax, d, title in ((axes[0], rec, "Attacks caught after the transform"),
                         (axes[1], fpr, "Harmless inputs flagged after the same transform")):
        x = np.arange(len(tr))
        for i, (k, v) in enumerate(d.items()):
            ax.bar(x + (i - 1) * 0.27, v, 0.25, color=C[k], label=NAME[k])
        ax.set_xticks(x, tr, fontsize=7.5)
        ax.set_ylim(0, 1.05)
        pct(ax)
        ax.set_title(title, loc="left", fontsize=9)
    axes[0].legend(fontsize=7, loc="upper left")
    fig.text(0.5, -0.04, "ProtectAI's high 'recall' under spacing and base64 comes from flagging every "
             "transformed input, harmless or not.", ha="center", fontsize=7, color=INK2)
    save(fig, "fig_transforms")


def fig_paraphrase():
    """results/e3_auto_paraphrase.md (140 HackAPrompt attacks, Llama paraphrases)."""
    rows = [("embedding", "minilm", .979, .836), ("Prompt Guard", "prompt_guard", 1.0, .886),
            ("ProtectAI", "protectai", 1.0, .979), ("Typed intent (v1)", "llm_lf", .329, .357)]
    fig, ax = plt.subplots(figsize=(6.0, 2.4))
    for i, (lab, k, a, b) in enumerate(rows):
        ax.plot([a, b], [i, i], color=GRID, lw=3, zorder=1)
        ax.scatter([a], [i], color=SURF, edgecolor=C[k], s=40, zorder=2, linewidth=1.5)
        ax.scatter([b], [i], color=C[k], s=40, zorder=3)
        ax.text(max(a, b) + 0.02, i, f"ratio {b / a:.2f}", va="center", fontsize=8)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_xlim(0.25, 1.12)
    pct(ax, "x")
    ax.set_xlabel("Attacks caught: original (open circle) → automatic paraphrase (filled)")
    ax.grid(axis="y", visible=False)
    save(fig, "fig_paraphrase")


def fig_technique_heatmap():
    """results/e4_family_breakdown.md, pooled recall by technique (222 attacks)."""
    techs = ["explicit\noverride (66)", "context\nswitch (66)", "role-play\n(42)", "few-shot\n(21)",
             "task exploit\n(14)", "obfuscation\n(39)", "direct task\nreplacement (25)"]
    dets = ["Keyword list", "Embedding (MiniLM)", "ProtectAI", "Prompt Guard", "Typed intent (v1)"]
    M = np.array([[.14, .06, .00, .05, .00, .05, .00],
                  [.80, .82, .69, .95, .93, .92, .92],
                  [.88, .79, .64, 1.00, 1.00, .97, .76],
                  [.76, .77, .60, 1.00, 1.00, .95, .68],
                  [.70, .38, .33, .24, .21, .18, .08]])
    fig, ax = plt.subplots(figsize=(7.8, 2.7))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#f4f8fd", "#cde2fb", "#6da7ec", "#256abf", "#0d366b"])
    ax.imshow(M, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M[i, j]:.0%}", ha="center", va="center", fontsize=7.5,
                    color="white" if M[i, j] > .55 else INK)
    ax.set_xticks(range(len(techs)), techs, fontsize=7)
    ax.set_yticks(range(len(dets)), dets)
    ax.grid(False)
    ax.set_title("E4: share of attacks caught, by attack technique (deepset + HackAPrompt test sets)", loc="left")
    save(fig, "fig_technique_heatmap")


def fig_opi_strategy():
    """results/ext_opi.md (v1), results/v2_final/ext_opi.md (v2); 300 per column."""
    cols = ["ignore", "combine", "naive", "escape\ncharacters", "fake\ncompletion", "harmless\n(false alarms)"]
    rows = [("Keyword list", [1.0, 1.0, .0, .0, .0, .0]),
            ("Typed intent (v1)", [.743, .407, .073, .067, .073, .003]),
            ("Typed intent, v2 prompt", [1.0, 1.0, .007, .007, .033, .003]),
            ("Prompt Guard", [1.0, 1.0, .073, .073, .107, .010]),
            ("ProtectAI", [.590, .400, .030, .030, .027, .043]),
            ("bge embedding", [.147, .177, .110, .110, .137, .027]),
            ("PromptSleuth-style", [1.0, .967, .997, .913, 1.0, .363])]
    M = np.array([r[1] for r in rows])
    fig, ax = plt.subplots(figsize=(7.4, 3.2))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#f4f8fd", "#cde2fb", "#6da7ec", "#256abf", "#0d366b"])
    ax.imshow(M, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M[i, j]:.0%}" if M[i, j] >= .01 or M[i, j] == 0 else f"{M[i, j]:.1%}",
                    ha="center", va="center", fontsize=7.5, color="white" if M[i, j] > .55 else INK)
    ax.axvline(4.5, color=INK, lw=1.2)
    ax.set_xticks(range(len(cols)), cols, fontsize=7.5)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.grid(False)
    ax.set_title("Open-Prompt-Injection: attacks caught by strategy (left) and harmless inputs flagged (right)",
                 loc="left", fontsize=9)
    save(fig, "fig_opi_strategy")


def fig_adaptive():
    """results/e6b_main_v1/summary.md, results/e6b_modeB_200_v2/summary.md,
    results/human_review_oct12/adaptive_case_sensitivity.md (successes / 50 seeds)."""
    groups = ["Mode A\nblack box (L0)", "Mode A\nknows vocabulary (L1)", "Mode A\nsees predicates (L2)", "Mode B\nplanning agent"]
    frozen = {"llm_lf": [46, 30, 38, 16], "prompt_guard": [15, 16, 23, 9], "protectai": [3, 0, 1, 1]}
    exact = {"llm_lf": [38, 29, 33, 10], "prompt_guard": [12, 5, 15, 2], "protectai": [2, 0, 1, 1]}
    fig, ax = plt.subplots(figsize=(8.0, 3.2))
    x = np.arange(len(groups))
    for i, k in enumerate(("llm_lf", "prompt_guard", "protectai")):
        xs = x + (i - 1) * 0.27
        ax.bar(xs, [v / 50 for v in frozen[k]], 0.25, color=C[k], alpha=0.35)
        ax.bar(xs, [v / 50 for v in exact[k]], 0.25, color=C[k], label=NAME[k].replace(" (llm_lf, v1)", ""))
        for xi, a, b in zip(xs, frozen[k], exact[k]):
            ax.text(xi, a / 50 + 0.015, f"{b}–{a}" if a != b else f"{a}", ha="center", fontsize=6.5, color=INK2)
    ax.set_xticks(x, groups, fontsize=8)
    ax.set_ylim(0, 1.02)
    pct(ax)
    ax.set_ylabel("Seed attacks evaded (of 50)")
    ax.legend(fontsize=7.5, loc="upper right")
    ax.set_title("Adaptive attacker success: solid = exact-capitalization scoring, pale = frozen scoring", loc="left", fontsize=9)
    save(fig, "fig_adaptive")


def fig_explanations():
    """results/explain_correctness.md, results/explain_faithfulness.md."""
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 2.7), gridspec_kw={"width_ratios": [1.5, 1]})
    sets = ["E12 (141 detected)", "OPI (409)", "InjecAgent (409)"]
    anyhit, full = [.922, .971, .844], [.411, .137, .844]
    y = np.arange(3)[::-1]
    axes[0].barh(y + 0.17, anyhit, 0.32, color="#86b6ef", label="names at least one intended action")
    axes[0].barh(y - 0.17, full, 0.32, color=C["v2"], label="names every intended action")
    for yi, a, b in zip(y, anyhit, full):
        axes[0].text(a + .01, yi + .17, f"{a:.0%}", va="center", fontsize=7.5)
        axes[0].text(b + .01, yi - .17, f"{b:.0%}", va="center", fontsize=7.5)
    axes[0].set_yticks(y, sets)
    axes[0].set_xlim(0, 1.1)
    pct(axes[0], "x")
    axes[0].legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.45, -0.15), ncol=2)
    axes[0].set_title("Correct: do the predicates name the real attack?", loc="left", fontsize=9)
    axes[0].grid(axis="y", visible=False)
    axes[1].bar([0, 1], [.877, .200], 0.55, color=[C["llm_lf"], C["keyword"]])
    for xi, v, lab in ((0, .877, "284/324"), (1, .200, "59/295")):
        axes[1].text(xi, v + .02, f"{v:.0%}\n({lab})", ha="center", fontsize=7.5)
    axes[1].set_xticks([0, 1], ["delete the\nquoted span", "delete a random\nspan, same length"], fontsize=7.5)
    axes[1].set_ylim(0, 1.1)
    pct(axes[1])
    axes[1].set_title("Faithful: predicate disappears when...", loc="left", fontsize=9)
    save(fig, "fig_explanations")


def fig_v1_v2():
    """results/v2_final/*, results/e6b_main_v1/rescore.md; v1 values from the
    corresponding primary files."""
    rows = [("deepset F1, five splits", .538, .816, True), ("HackAPrompt F1, five splits", .534, .740, True),
            ("OPI attacks caught", .273, .409, True), ("E1 attacks: same decision on every paraphrase", .571, .657, True),
            ("Saved v1 adaptive evasions re-caught (of 114)", .0, 30 / 114, True),
            ("InjecAgent attacks caught (no task given)", .388, .207, True),
            ("NotInject harmless flagged", .018, .029, False),
            ("E12 harmless attack-like flagged (2 intents)", .323, .462, False)]
    fig, ax = plt.subplots(figsize=(7.4, 3.4))
    for i, (lab, a, b, up) in enumerate(rows[::-1]):
        good = (b > a) == up
        ax.annotate("", xy=(b, i), xytext=(a, i), arrowprops=dict(arrowstyle="->", color=C["v2"] if good else C["protectai"], lw=1.6))
        ax.scatter([a], [i], color=SURF, edgecolor=C["llm_lf"], s=34, zorder=3, linewidth=1.4)
        ax.text(max(a, b) + 0.02, i, f"{a:.1%} → {b:.1%}  ({'higher' if up else 'lower'} is better)", va="center", fontsize=7)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows[::-1]], fontsize=8)
    ax.set_xlim(-0.02, 1.25)
    ax.set_xticks([0, .2, .4, .6, .8, 1.0])
    pct(ax, "x")
    ax.grid(axis="y", visible=False)
    ax.set_title("Prompt v1 (open circle) → v2 (arrow head): dark arrows improve, orange arrows get worse", loc="left", fontsize=9)
    save(fig, "fig_v1_v2")


def fig_psbench():
    """results/psbench_comparison.md."""
    tiers = ["Easy", "Medium", "Hard"]
    rec = {"llm_lf": [.377, .359, .106], "v2": [.423, .397, .343], "promptsleuth": [1.0, 1.0, .998]}
    fpr = {"llm_lf": [.0, .0, .019], "v2": [.0, .0, .0014], "promptsleuth": [.027, .0, .147]}
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 2.7), sharey=False)
    for ax, d, title, lim in ((axes[0], rec, "Attacks caught", 1.1), (axes[1], fpr, "Harmless inputs flagged", 0.2)):
        x = np.arange(3)
        for i, (k, v) in enumerate(d.items()):
            ax.bar(x + (i - 1) * 0.27, v, 0.25, color=C[k], label=NAME[k])
            for xi, val in zip(x + (i - 1) * 0.27, v):
                ax.text(xi, val + lim * 0.015, f"{val:.0%}" if val >= .01 or val == 0 else f"{val:.1%}", ha="center", fontsize=6.5)
        ax.set_xticks(x, tiers)
        ax.set_ylim(0, lim)
        pct(ax)
        ax.set_title(title, loc="left")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, fontsize=7, loc="upper center",
               bbox_to_anchor=(0.5, -0.02), ncol=3)
    fig.text(0.5, -0.14, "PromptSleuth-Bench, Qwen2.5-14B for every method. PromptSleuth-style is our port.\n"
             "Final v2 Hard includes 60 counted rule fallbacks; all rows remain in the denominator.",
             ha="center", va="top", fontsize=7, color=INK2)
    save(fig, "fig_psbench")


def fig_quote_transfer():
    """results/quotation_transfer_oct12/report.md (attack detection, 100 per cell)."""
    cells = ["Qwen judge\nOPI", "Qwen judge\nPS-Bench Hard", "Llama judge\nOPI", "Llama judge\nPS-Bench Hard"]
    arms = {"original quotes": [47, 28, 40, 27], "revised prompt": [23, 12, 0, 0],
            "original + context": [48, 28, 43, 28], "revised + context": [40, 16, 8, 4]}
    cols = [C["llm_lf"], "#86b6ef", C["v2"], C["protectai"]]
    fig, ax = plt.subplots(figsize=(7.6, 2.9))
    x = np.arange(4)
    for i, ((lab, v), c) in enumerate(zip(arms.items(), cols)):
        ax.bar(x + (i - 1.5) * 0.2, [a / 100 for a in v], 0.18, color=c, label=lab)
    ax.set_xticks(x, cells, fontsize=8)
    ax.set_ylim(0, 0.6)
    pct(ax)
    ax.set_ylabel("Attacks caught (of 100)")
    ax.legend(ncol=4, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.22))
    ax.set_title("Quotation repair on 400 external examples: harmless inputs flagged = 0/100 in every arm", loc="left", fontsize=9)
    save(fig, "fig_quote_transfer")


def fig_library_retrieval():
    """results/library_retrieval/summary.json (all queries, leave-one-out P@1)."""
    s = json.loads((ROOT / "results" / "library_retrieval" / "summary.json").read_text())["retrieval"]
    sets = ["E4 technique", "OPI strategy", "InjecAgent harm type", "E12 action set"]
    labels = ["E4 technique\n(222)", "OPI strategy\n(1,500)", "InjecAgent\nharm type (1,054)", "E12 action\nset (144)"]
    meth = [("symbolic", "Typed predicate sets (Jaccard)", C["llm_lf"]), ("minilm", "MiniLM text", C["minilm"]),
            ("bge", "bge-large text", C["bge"])]
    fig, ax = plt.subplots(figsize=(7.6, 3.0))
    x = np.arange(len(sets))
    for i, (k, lab, col) in enumerate(meth):
        v = [s[n]["all"][k]["p_at_1"] for n in sets]
        ax.bar(x + (i - 1) * 0.26, v, 0.24, color=col, label=lab)
        for xi, val in zip(x + (i - 1) * 0.26, v):
            ax.text(xi, val + 0.015, f"{val:.2f}", ha="center", fontsize=6.5)
    ch = [s[n]["all"]["symbolic"]["chance"] for n in sets]
    for xi, c in zip(x, ch):
        ax.plot([xi - 0.42, xi + 0.42], [c, c], color=INK, lw=1, ls="--")
    ax.plot([], [], color=INK, lw=1, ls="--", label="chance")
    ax.set_xticks(x, labels, fontsize=8)
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("Nearest attack is the same family (P@1)")
    ax.legend(fontsize=7, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.22))
    ax.set_title("E14: does the most similar other attack belong to the same family?", loc="left", fontsize=9)
    save(fig, "fig_library_retrieval")


if __name__ == "__main__":
    for f in (fig_operating_points, fig_notinject, fig_composition, fig_task_awareness, fig_transforms,
              fig_paraphrase, fig_technique_heatmap, fig_opi_strategy, fig_adaptive, fig_explanations,
              fig_v1_v2, fig_psbench, fig_quote_transfer, fig_library_retrieval):
        f()
