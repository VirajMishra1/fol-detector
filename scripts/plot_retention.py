"""Export paired attack effects and benign rejection from complete frozen runs."""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build_advisor_package import ROOT, RUNS


def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    summaries = [json.loads((ROOT / "results" / run / "summary.json").read_text()) for run in RUNS]
    if any(s["status"] != "complete" or s["n_completed"] != 6366 for s in summaries):
        raise ValueError("figures require full observations")
    names = list(summaries[0]["cohorts"])
    attacks = [n for n in names if "injection" in summaries[0]["cohorts"][n]["by_label"]]
    benign = [n for n in names if "benign" in summaries[0]["cohorts"][n]["by_label"]]
    labels = {"psbench_hard":"PS-Bench Hard", "e6b_modeA":"E6b Mode A replay", "e6b_modeB":"E6b Mode B replay",
              "opi":"OPI", "injecagent":"InjecAgent", "e7":"E7",
              "confirmation_summarize":"Constructed summarize", "confirmation_retrieved_qa":"Constructed QA",
              "notinject_summ":"NotInject + task", "matched_secret":"Matched secret controls",
              "matched_summarizer":"Matched summary controls"}
    fig, axes = plt.subplots(1,2,figsize=(12,6.4),layout="constrained")
    colors=("#1764a0", "#cc6c17")
    for j,(s,color,legend) in enumerate(zip(summaries,colors,("Qwen-14B judge","Llama-8B judge"))):
        off = -.12 if j==0 else .12
        for i,n in enumerate(attacks):
            d=s["cohorts"][n]["contrasts"]["quotes_vs_perinst/injection"]; ci=d["cluster_ci"]
            # Bootstrap endpoints need not bracket the observed effect; use a
            # segment, not an errorbar imposing that false constraint.
            axes[0].plot([100*ci["lo"],100*ci["hi"]],[i+off,i+off],color=color,lw=2)
            axes[0].scatter(100*d["delta"],i+off,color=color,s=35,label=legend if i==0 else None)
        for i,n in enumerate(benign):
            vals=s["cohorts"][n]["by_label"]["benign"]
            p,q=100*vals["perinst"]["rate"],100*vals["quotes"]["rate"]
            axes[1].plot([p,q],[i+off,i+off],color=color,lw=1.5)
            axes[1].scatter(p,i+off,color=color,facecolors="white",s=35)
            axes[1].scatter(q,i+off,color=color,s=35)
    for ax,cohorts in zip(axes,(attacks,benign)):
        ax.set_yticks(range(len(cohorts)),[labels.get(n,n) for n in cohorts]);ax.invert_yaxis()
        ax.grid(axis="x",alpha=.2);ax.spines[["top","right"]].set_visible(False)
    axes[0].axvline(0,color="black",lw=.8);axes[0].set_xlabel("Quotes minus per-instruction attack recall (percentage points)")
    axes[0].set_title("Paired intervention: effect and cluster 95% interval");axes[0].legend(loc="best",fontsize=8)
    axes[1].axvline(5,color="gray",ls="--",lw=.8);axes[1].set_xlabel("Benign block rate (%)")
    axes[1].set_title("Open: per-instruction; filled: quotes")
    fig.suptitle("Fixed Qwen extraction; two downstream judges",fontsize=14)
    out=ROOT/"results/retention_execution_oct11";out.mkdir(exist_ok=True)
    for ext in ("png","pdf","svg"):fig.savefig(out/f"paired_retention.{ext}",dpi=180)
    plt.close(fig)
    print("Exported paired_retention.png/.pdf/.svg")


if __name__=="__main__":plot()
