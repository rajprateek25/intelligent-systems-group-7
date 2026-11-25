# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 1 experiments: constructive heuristics on all 82 benchmark instances.

Run:  python part1_heuristics/experiment.py
Outputs: part1_heuristics/results/part1.{json,csv}, report/figures/p1_*.pdf, report/tables/p1_*.tex
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # project root

from jssp.experiments import (CORE, DATA, FIGS, TABLES, fmt, instance, latex_table, load, run_tasks,
                              save, stats)

import matplotlib.pyplot as plt
import numpy as np

from jssp import list_instances, make_solver
from jssp.schedule import idle_profile
from jssp.viz import gantt

RULES = ["FIFO", "SPT", "LPT", "EDD", "MWKR", "RANDOM"]
SCHEMES = ["order", "nondelay", "active"]


def run():
    names = [p.stem.split("_")[0] for p in list_instances(DATA)]
    tasks = []
    for nm in names:
        for sc in SCHEMES:
            for r in RULES:
                seeds = range(10) if r == "RANDOM" else range(3)  # 3 repeats = stable timing
                for s in seeds:
                    tasks.append(("dispatch", {"rule": r, "scheme": sc}, nm, s, f"{r}/{sc}"))
    recs = run_tasks(tasks, desc="part1")
    for r in recs:
        r["history"] = []
    save(recs, "part1")
    return recs


def analyse(recs):
    names = sorted({r["instance"] for r in recs}, key=lambda n: (instance(n).n_ops, n))
    # aggregate repeats: deterministic -> same makespan; random -> mean
    agg = {}
    for r in recs:
        key = (r["instance"], r["params"]["rule"], r["params"]["scheme"])
        agg.setdefault(key, []).append(r)

    def val(nm, rule, sc, k="makespan"):
        return float(np.mean([x[k] for x in agg[(nm, rule, sc)]]))

    def rt(nm, rule, sc):
        return float(np.min([x["runtime"] for x in agg[(nm, rule, sc)]]))

    # ---- Table 1: core instances, makespan for all rule/scheme combinations
    rows = []
    for size, nm in CORE.items():
        inst = instance(nm)
        for sc in SCHEMES:
            rows.append([f"{nm} ({inst.n_jobs}$\\times${inst.n_machines})" if sc == "order" else "",
                         sc] + [fmt(val(nm, r, sc), 0 if r != "RANDOM" else 1) for r in RULES])
        rows.append("midrule")
    rows.pop()
    latex_table(TABLES / "p1_core_makespan.tex", ["Instance", "Scheme"] + RULES, rows,
                caption="Makespan of the constructive heuristics on the three core instances "
                        "(RANDOM: mean of 10 runs). BKS: ft06 = 55, ft10 = 930, abz7 = 656.",
                label="tab:p1core", align="llrrrrrr")

    # ---- Table 2: secondary objectives (non-delay scheme)
    rows = []
    for nm in CORE.values():
        for r in ["FIFO", "SPT", "EDD", "MWKR"]:
            x = agg[(nm, r, "nondelay")][0]
            rows.append([nm if r == "FIFO" else "", r, x["makespan"], x["total_tardiness"], x["n_tardy"],
                         fmt(x["mean_flow_time"], 1), fmt(100 * x["utilisation"], 1),
                         fmt(100 * x["util_min"], 1)])
        rows.append("midrule")
    rows.pop()
    latex_table(TABLES / "p1_objectives.tex",
                ["Inst.", "Rule", "$C_{max}$", "$\\sum T_j$", "\\#tardy", "$\\bar F$", "Util. \\%", "min Util. \\%"],
                rows, caption="Several objectives for the non-delay scheme. Utilisation = busy time / "
                              "($m \\cdot C_{max}$); min Util. = least utilised machine.",
                label="tab:p1obj", align="llrrrrrr")

    # ---- Figure: heatmap mean gap to BKS (all instances) rule x scheme
    gap = np.zeros((len(RULES), len(SCHEMES)))
    for i, r in enumerate(RULES):
        for j, sc in enumerate(SCHEMES):
            gap[i, j] = np.mean([val(nm, r, sc, "gap_bks") for nm in names]) * 100
    fig, ax = plt.subplots(figsize=(4.2, 3.2))
    im = ax.imshow(gap, cmap="Blues")
    for i in range(len(RULES)):
        for j in range(len(SCHEMES)):
            ax.text(j, i, f"{gap[i, j]:.1f}", ha="center", va="center",
                    color="white" if gap[i, j] > gap.mean() else "black", fontsize=8)
    ax.set_xticks(range(len(SCHEMES)), SCHEMES)
    ax.set_yticks(range(len(RULES)), RULES)
    ax.set_title("mean gap to BKS [%] over 82 instances")
    fig.colorbar(im, ax=ax, shrink=0.8)
    plt.savefig(FIGS / "p1_gap_heatmap.pdf")
    plt.close()

    # ---- Figure: gap by size class (non-delay scheme)
    classes = sorted({instance(nm).size_class for nm in names},
                     key=lambda c: tuple(map(int, c.split("x"))))
    fig, ax = plt.subplots(figsize=(7, 3))
    w = 0.8 / 5
    for k, r in enumerate(["FIFO", "SPT", "EDD", "MWKR", "RANDOM"]):
        g = [np.mean([val(nm, r, "nondelay", "gap_bks") for nm in names
                      if instance(nm).size_class == c]) * 100 for c in classes]
        ax.bar(np.arange(len(classes)) + (k - 2) * w, g, w, label=r)
    ax.set_xticks(range(len(classes)), [c.replace("x", "×") for c in classes])
    ax.set_xlabel("instance size class (jobs × machines)")
    ax.set_ylabel("mean gap to BKS [%]")
    ax.legend(ncol=5, fontsize=7, frameon=False)
    plt.savefig(FIGS / "p1_gap_by_size.pdf")
    plt.close()

    # ---- Figure: gap vs jobs/machines ratio
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    for r, mk in [("FIFO", "o"), ("SPT", "s"), ("MWKR", "^")]:
        x = [instance(nm).n_jobs / instance(nm).n_machines for nm in names]
        y = [val(nm, r, "nondelay", "gap_bks") * 100 for nm in names]
        ax.scatter(x, y, s=12, marker=mk, alpha=0.7, label=r)
    ax.set_xlabel("ratio jobs / machines")
    ax.set_ylabel("gap to BKS [%]")
    ax.legend(frameon=False, fontsize=7)
    plt.savefig(FIGS / "p1_gap_vs_ratio.pdf")
    plt.close()

    # ---- Figure: runtime scaling
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    n_ops = np.array([instance(nm).n_ops for nm in names])
    slopes = {}
    for sc, mk in [("order", "o"), ("nondelay", "s"), ("active", "^")]:
        t = np.array([rt(nm, "SPT", sc) for nm in names]) * 1000
        ax.scatter(n_ops, t, s=12, marker=mk, alpha=0.7, label=sc)
        slopes[sc] = np.polyfit(np.log(n_ops), np.log(t), 1)[0]
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("number of operations $n\\cdot m$")
    ax.set_ylabel("runtime [ms] (SPT)")
    ax.legend(frameon=False, fontsize=7, title="log-log slope: " + ", ".join(
        f"{k} {v:.2f}" for k, v in slopes.items()), title_fontsize=6)
    plt.savefig(FIGS / "p1_runtime.pdf")
    plt.close()

    # ---- Figures: Gantt charts ft06 + machine idle profile ft10
    inst = instance("ft06")
    fig, axes = plt.subplots(2, 2, figsize=(10, 4.6))
    for ax, r in zip(axes.ravel(), ["FIFO", "SPT", "EDD", "MWKR"]):
        s = make_solver("dispatch", rule=r, scheme="nondelay").solve(inst).schedule
        gantt(s, title=f"{r} (non-delay): $C_{{max}}$ = {s.makespan}", ax=ax)
    plt.tight_layout()
    plt.savefig(FIGS / "p1_gantt_ft06.pdf")
    plt.close()

    inst = instance("ft10")
    fig, ax = plt.subplots(figsize=(6.5, 3))
    w = 0.2
    for k, r in enumerate(["FIFO", "SPT", "EDD", "MWKR"]):
        s = make_solver("dispatch", rule=r, scheme="nondelay").solve(inst).schedule
        ax.bar(np.arange(inst.n_machines) + (k - 1.5) * w, idle_profile(s), w, label=f"{r} ({s.makespan})")
    ax.set_xticks(range(inst.n_machines), [f"M{k}" for k in range(inst.n_machines)])
    ax.set_ylabel("internal idle time")
    ax.set_title("ft10: idle time before the last operation, per machine")
    ax.legend(ncol=4, fontsize=7, frameon=False)
    plt.savefig(FIGS / "p1_idle_ft10.pdf")
    plt.close()

    # numbers quoted in the text
    summary = {
        "gap_heatmap": {RULES[i]: dict(zip(SCHEMES, gap[i].round(2))) for i in range(len(RULES))},
        "runtime_slopes": {k: round(v, 3) for k, v in slopes.items()},
        "max_runtime_ms": float(max(rt(nm, r, sc) for nm in names for r in RULES for sc in SCHEMES) * 1000),
        "best_rule_count": {},
    }
    for nm in names:
        best = min(((val(nm, r, sc), f"{r}/{sc}") for r in RULES[:-1] for sc in SCHEMES))[1]
        summary["best_rule_count"][best] = summary["best_rule_count"].get(best, 0) + 1
    ratio_hi = [nm for nm in names if instance(nm).n_jobs / instance(nm).n_machines >= 3]
    summary["mean_gap_ratio_ge3_MWKR"] = float(np.mean([val(nm, "MWKR", "nondelay", "gap_bks") for nm in ratio_hi]))
    summary["mean_gap_ratio_lt3_MWKR"] = float(np.mean([val(nm, "MWKR", "nondelay", "gap_bks")
                                                        for nm in names if nm not in ratio_hi]))
    import json
    (TABLES / "p1_summary.json").write_text(json.dumps(summary, indent=1, default=float))
    print(json.dumps(summary, indent=1, default=float))


if __name__ == "__main__":
    import sys
    recs = load("part1") if "--analyse" in sys.argv else run()
    analyse(recs)
