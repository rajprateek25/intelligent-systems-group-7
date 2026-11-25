# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 4 experiments: simulated annealing and tabu search.

(a) SA, TS and hill climbing on the three core instances, equal evaluation budget, 10 runs
(b) SA hyper-parameters on ft10   (cooling rate, initial acceptance, schedule, neighbourhood)
(c) TS hyper-parameters on ft10   (tenure, neighbourhood)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # project root

import json

import matplotlib.pyplot as plt
import numpy as np
from jssp.experiments import BUDGET, CORE, FIGS, SEEDS, TABLES, fmt, latex_table, load, run_tasks, save, stats

from jssp import BKS
from jssp.viz import convergence, resample


def sa(nm, **kw):
    b = BUDGET[nm]
    return dict({"max_iter": b, "max_evals": b, "init": "SPT"}, **kw)


def ts(nm, **kw):
    return dict({"max_iter": 10 ** 7, "max_evals": BUDGET[nm], "init": "SPT"}, **kw)


def run():
    tasks = []
    for nm in CORE.values():
        for s in SEEDS:
            tasks.append(("simulated_annealing", sa(nm), nm, s, "a/SA"))
            tasks.append(("tabu_search", ts(nm), nm, s, "a/TS"))
            tasks.append(("hill_climbing", {"neighborhood": "N5", "init": "SPT"}, nm, s, "a/HC-N5"))
            tasks.append(("hill_climbing", {"neighborhood": "insert", "init": "SPT", "patience": 30,
                                            "max_evals": BUDGET[nm]}, nm, s, "a/HC-insert"))
    nm = "ft10"
    for s in SEEDS:
        for alpha in [0.90, 0.95, 0.98, 0.995]:
            tasks.append(("simulated_annealing", sa(nm, alpha=alpha), nm, s, f"b/alpha/{alpha}"))
        for p0 in [0.05, 0.2, 0.5, 0.9]:
            tasks.append(("simulated_annealing", sa(nm, p0=p0), nm, s, f"b/p0/{p0}"))
        for cool in ["linear", "lundy"]:
            tasks.append(("simulated_annealing", sa(nm, cooling=cool), nm, s, f"b/cool/{cool}"))
        for nb in ["N5", "adj", "insert", "swap"]:
            tasks.append(("simulated_annealing", sa(nm, neighborhood=nb), nm, s, f"b/nb/{nb}"))
        tasks.append(("simulated_annealing", sa(nm, reheat=3000), nm, s, "b/reheat/3000"))
        for ten in [1, 3, 6, 10, 20, 40]:
            tasks.append(("tabu_search", ts(nm, tenure=ten), nm, s, f"c/ten/{ten}"))
        tasks.append(("tabu_search", ts(nm, neighborhood="N1"), nm, s, "c/nb/N1"))
    recs = run_tasks(tasks, desc="part4")
    save(recs, "part4")
    return recs


def analyse(recs):
    by = {}
    for r in recs:
        by.setdefault((r["tag"], r["instance"]), []).append(r)

    def st(tag, nm, key="makespan"):
        return stats([r[key] for r in by[(tag, nm)]])

    # (a) main comparison table with min/max/mean/median/variance (assignment 3c)
    algos = [("a/HC-N5", "HC (N5)"), ("a/HC-insert", "HC (insert)"), ("a/SA", "SA (N1)"), ("a/TS", "TS (N5)")]
    rows = []
    for nm in CORE.values():
        for tag, lab in algos:
            s = st(tag, nm)
            t = st(tag, nm, "runtime")
            e = st(tag, nm, "evaluations")
            rows.append([nm if tag == algos[0][0] else "", lab, int(s["min"]), int(s["max"]), fmt(s["mean"]),
                         fmt(s["median"]), fmt(s["var"]), fmt(100 * (s["mean"] / BKS[nm] - 1), 2),
                         f"{e['mean']/1000:.1f}k", fmt(t["mean"], 2)])
        rows.append("midrule")
    rows.pop()
    latex_table(TABLES / "p4_main.tex",
                ["Inst.", "Algorithm", "min", "max", "mean", "median", "var", "gap \\%", "evals", "time [s]"],
                rows, caption="Single-solution methods, 10 runs each, start solution SPT, evaluation budget "
                              "20k / 60k / 120k (ft06 / ft10 / abz7). gap = mean makespan vs.\\ BKS.",
                label="tab:p4main", align="llrrrrrrrr", fontsize="\\footnotesize")

    # (b,c) parameter studies table
    groups = [("Cooling rate $\\alpha$", [(f"b/alpha/{a}", f"{a}") for a in [0.90, 0.95, 0.98, 0.995]]),
              ("Initial acceptance $p_0$", [(f"b/p0/{p}", f"{p}") for p in [0.05, 0.2, 0.5, 0.9]]),
              ("Control schedule", [("b/alpha/0.98", "geometric"), ("b/cool/linear", "linear"),
                                    ("b/cool/lundy", "Lundy-Mees"), ("b/reheat/3000", "geom.+reheat")]),
              ("SA neighbourhood", [("b/alpha/0.98", "N1"), ("b/nb/N5", "N5"), ("b/nb/adj", "adj"),
                                    ("b/nb/insert", "insert"), ("b/nb/swap", "swap")]),
              ("TS tenure", [(f"c/ten/{t}", str(t)) for t in [1, 3, 6, 10, 20, 40]] + [("a/TS", "U[8,14]")]),
              ("TS neighbourhood", [("a/TS", "N5"), ("c/nb/N1", "N1")])]
    rows = []
    for gname, items in groups:
        for i, (tag, lab) in enumerate(items):
            s = st(tag, "ft10")
            acc = ""
            if tag.startswith("b") or tag == "a/SA":
                rr = by[(tag, "ft10")]
                acc = fmt(100 * np.mean([r["worse_accepted"] / max(1, r["iterations"]) for r in rr]), 1)
            rows.append([gname if i == 0 else "", lab, int(s["min"]), fmt(s["mean"]), int(s["max"]),
                         fmt(s["std"]), acc])
        rows.append("midrule")
    rows.pop()
    latex_table(TABLES / "p4_params.tex", ["Parameter", "Value", "min", "mean", "max", "std",
                                           "worse acc. \\%"], rows,
                caption="Hyper-parameter study on ft10 (10 runs each, 60k evaluations). Defaults: "
                        "SA geometric, $\\alpha=0.98$, epoch $=nm/2$ iterations, $p_0=0.5$, N1; TS N5 with tenure "
                        "drawn from U[8,14]. worse acc.: share of iterations in which a worse solution was accepted.",
                label="tab:p4par", align="llrrrrr", fontsize="\\footnotesize")

    # convergence: SA current vs best + TS on ft10 (seed 0)
    nm = "ft10"
    sa0 = np.asarray(by[("a/SA", nm)][0]["history"])
    ts0 = np.asarray(by[("a/TS", nm)][0]["history"])
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    ax.plot(sa0[:, 1], sa0[:, 3], lw=0.5, alpha=0.6, label="SA current")
    ax.plot(sa0[:, 1], sa0[:, 4], lw=1.4, label="SA best")
    ax.plot(ts0[:, 1], ts0[:, 3], lw=0.5, alpha=0.6, label="TS current")
    ax.plot(ts0[:, 1], ts0[:, 4], lw=1.4, label="TS best")
    ax.axhline(BKS[nm], color="grey", ls=":", label="optimum 930")
    ax.set_xlabel("objective evaluations")
    ax.set_ylabel("makespan")
    ax.set_ylim(BKS[nm] * 0.98, BKS[nm] * 1.3)
    ax.legend(frameon=False, fontsize=7, ncol=3)
    ax.set_title("ft10, run with seed 0: current vs. best solution")
    plt.savefig(FIGS / "p4_trajectory_ft10.pdf")
    plt.close()

    # median best-so-far curves of all methods per instance
    for nm in CORE.values():
        grid = np.linspace(1, BUDGET[nm], 300)
        curves, band = {}, {}
        for tag, lab in algos:
            ys = np.array([resample(np.asarray(r["history"]), 1, 4, grid) for r in by[(tag, nm)]])
            curves[lab] = (grid, np.median(ys, axis=0))
            band[lab] = (grid, ys.min(axis=0), ys.max(axis=0))
        convergence(curves, FIGS / f"p4_convergence_{nm}.pdf", xlabel="objective evaluations",
                    title=f"{nm}: best-so-far makespan (median, range of 10 runs)", ref=BKS[nm], band=band,
                    logx=True)

    # alpha sensitivity curve
    fig, ax = plt.subplots(figsize=(4.4, 3))
    grid = np.linspace(1, BUDGET["ft10"], 300)
    for a in [0.90, 0.95, 0.98, 0.995]:
        ys = np.array([resample(np.asarray(r["history"]), 1, 3, grid) for r in by[(f"b/alpha/{a}", "ft10")]])
        ax.plot(grid, np.median(ys, axis=0), lw=1, label=f"α={a}")
    ax.axhline(930, color="grey", ls=":")
    ax.set_xlabel("objective evaluations")
    ax.set_ylabel("current makespan (median)")
    ax.set_ylim(900, 1150)
    ax.legend(frameon=False, fontsize=7)
    plt.savefig(FIGS / "p4_alpha_ft10.pdf")
    plt.close()

    summ = {f"{t}|{n}": st(t, n) for (t, n) in by}
    (TABLES / "p4_summary.json").write_text(json.dumps(summ, indent=0, default=float))
    for k in sorted(summ):
        print(k, {a: round(b, 1) for a, b in summ[k].items()})


if __name__ == "__main__":
    analyse(load("part4") if "--analyse" in sys.argv else run())
