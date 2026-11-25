# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 5 experiments: genetic algorithm.

All GA runs on ft10 use the same budget (60k fitness evaluations) so that
configurations with different population sizes are compared fairly.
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

SCALING = ["la01", "la16", "la21", "la26", "la31", "swv11"]
SCALE_BUDGET = 60_000


def ga(nm, **kw):
    return dict({"generations": 10 ** 6, "max_evals": BUDGET.get(nm, SCALE_BUDGET)}, **kw)


def run():
    T = []
    nm = "ft10"
    for s in SEEDS:
        for cx in ["POX", "PPX", "GOX"]:
            for mu in ["swap", "insert", "inversion"]:
                T.append(("genetic_algorithm", ga(nm, crossover=cx, mutation=mu), nm, s, f"ops/{cx}/{mu}"))
        for P in [20, 50, 100, 200, 400]:
            T.append(("genetic_algorithm", ga(nm, pop_size=P), nm, s, f"pop/{P}"))
        for pc in [0.6, 0.8, 1.0]:
            for pm in [0.05, 0.2, 0.5]:
                T.append(("genetic_algorithm", ga(nm, p_crossover=pc, p_mutation=pm), nm, s, f"rate/{pc}/{pm}"))
        for sel, k in [("tournament", 2), ("tournament", 3), ("tournament", 5), ("roulette", 0)]:
            T.append(("genetic_algorithm", ga(nm, selection=sel, tournament_k=k), nm, s, f"sel/{sel}{k or ''}"))
        for el in [0, 2, 10]:
            for dd in [False, True]:
                T.append(("genetic_algorithm", ga(nm, elitism=el, dedup=dd), nm, s, f"div/{el}/{dd}"))
        T.append(("genetic_algorithm", ga(nm, replacement="plus"), nm, s, "div/plus/True"))
        T.append(("genetic_algorithm", ga(nm, decoder="semi_active"), nm, s, "dec/semi_active"))
        T.append(("genetic_algorithm", ga(nm, init="random"), nm, s, "init/random"))
        for core in CORE.values():
            T.append(("genetic_algorithm", ga(core), core, s, "main/GA"))
    for inst in SCALING:
        for s in SEEDS[:5]:
            T.append(("genetic_algorithm", {"generations": 10 ** 6, "max_evals": SCALE_BUDGET}, inst, s, "scale/GA"))
            T.append(("tabu_search", {"max_iter": 10 ** 7, "max_evals": SCALE_BUDGET, "init": "SPT"},
                      inst, s, "scale/TS"))
    recs = run_tasks(T, desc="part5")
    save(recs, "part5")
    return recs


def analyse(recs):
    by = {}
    for r in recs:
        by.setdefault((r["tag"], r["instance"]), []).append(r)
    p4 = {}
    for r in load("part4"):
        p4.setdefault((r["tag"], r["instance"]), []).append(r)

    def ms(tag, nm="ft10", src=None):
        return [r["makespan"] for r in (src or by)[(tag, nm)]]

    def cell(tag, nm="ft10"):
        v = ms(tag, nm)
        return f"{np.mean(v):.1f} $\\pm$ {np.std(v, ddof=1):.1f}"

    # operators table
    rows = []
    for cx in ["POX", "PPX", "GOX"]:
        rows.append([cx] + [cell(f"ops/{cx}/{mu}") for mu in ["swap", "insert", "inversion"]])
    latex_table(TABLES / "p5_ops.tex", ["Crossover", "swap", "insert", "inversion"], rows,
                caption="GA on ft10: crossover $\\times$ mutation operator (mean $\\pm$ std of the final "
                        "makespan, 10 runs, 60k evaluations, $P=100$, $p_c=0.9$, $p_m=0.2$, tournament $k=3$).",
                label="tab:p5ops", align="lrrr")

    rows = []
    for pc in [0.6, 0.8, 1.0]:
        rows.append([pc] + [cell(f"rate/{pc}/{pm}") for pm in [0.05, 0.2, 0.5]])
    latex_table(TABLES / "p5_rates.tex", ["$p_c$ \\textbackslash{} $p_m$", "0.05", "0.2", "0.5"], rows,
                caption="GA on ft10: crossover and mutation probability (POX, insert).", label="tab:p5rates",
                align="lrrr")

    # misc table: population, selection, diversity, decoder, init
    def drow(lab, tag):
        rr = by[(tag, "ft10")]
        v = [r["makespan"] for r in rr]
        uniq = np.mean([r["diversity"][-1][2] for r in rr]) * 100
        ham = np.mean([r["diversity"][-1][3] for r in rr])
        gens = np.mean([r["generations"] for r in rr])
        return [lab, int(min(v)), fmt(np.mean(v)), fmt(np.std(v, ddof=1)), f"{gens:.0f}", fmt(uniq, 0), fmt(ham, 2)]

    rows = [[r"\multicolumn{7}{l}{\emph{population size}}"]]
    rows += [drow(f"$P={P}$", f"pop/{P}") for P in [20, 50, 100, 200, 400]]
    rows += ["midrule", [r"\multicolumn{7}{l}{\emph{parent selection}}"]]
    rows += [drow(lab, f"sel/{t}") for lab, t in [("tournament $k=2$", "tournament2"), ("tournament $k=3$", "tournament3"),
                                                   ("tournament $k=5$", "tournament5"), ("roulette (lin.\\ scaled)", "roulette")]]
    rows += ["midrule", [r"\multicolumn{7}{l}{\emph{elitism / duplicate removal / replacement}}"]]
    rows += [drow(f"elite {el}, dedup {'on' if dd else 'off'}", f"div/{el}/{dd}") for el in [0, 2, 10] for dd in [False, True]]
    rows += [drow("$(\\mu+\\lambda)$ unique", "div/plus/True")]
    rows += ["midrule", [r"\multicolumn{7}{l}{\emph{decoder / initialisation}}"]]
    rows += [drow("active decoder, seeded (default)", "pop/100"), drow("semi-active decoder", "dec/semi_active"),
             drow("random initialisation", "init/random")]
    latex_table(TABLES / "p5_design.tex", ["Variant", "min", "mean", "std", "gens", "distinct \\%", "Hamming"],
                rows, caption="GA design choices on ft10 (10 runs, 60k evaluations). distinct: share of "
                              "distinct genotypes in the final population; Hamming: mean normalised Hamming distance "
                              "between random pairs of the final population.", label="tab:p5design",
                align="lrrrrrr", fontsize="\\footnotesize")

    # GA vs single-solution methods on core instances
    rows = []
    for nm in CORE.values():
        for lab, src, tag in [("GA", by, "main/GA"), ("SA", p4, "a/SA"), ("TS", p4, "a/TS")]:
            s = stats(ms(tag, nm, src))
            t = np.mean([r["runtime"] for r in src[(tag, nm)]])
            rows.append([nm if lab == "GA" else "", lab, int(s["min"]), int(s["max"]), fmt(s["mean"]), fmt(s["median"]),
                         fmt(s["var"]), fmt(100 * (s["mean"] / BKS[nm] - 1), 2), fmt(t, 1)])
        rows.append("midrule")
    rows.pop()
    latex_table(TABLES / "p5_vs_single.tex",
                ["Inst.", "Alg.", "min", "max", "mean", "median", "var", "gap \\%", "time [s]"], rows,
                caption="GA vs.\\ the single-solution metaheuristics of Part 4 at the same evaluation budget "
                        "(10 runs each).", label="tab:p5vs", align="llrrrrrrr", fontsize="\\footnotesize")

    # scaling table
    rows = []
    from jssp.experiments import instance
    for nm in SCALING:
        g, t = stats(ms("scale/GA", nm)), stats(ms("scale/TS", nm))
        tg = np.mean([r["runtime"] for r in by[("scale/GA", nm)]])
        tt = np.mean([r["runtime"] for r in by[("scale/TS", nm)]])
        rows.append([nm, instance(nm).size_class.replace("x", "$\\times$"), BKS[nm],
                     fmt(g["mean"]), fmt(100 * (g["mean"] / BKS[nm] - 1), 1), fmt(tg, 1),
                     fmt(t["mean"]), fmt(100 * (t["mean"] / BKS[nm] - 1), 1), fmt(tt, 1)])
    latex_table(TABLES / "p5_scaling.tex", ["Inst.", "Size", "BKS", "GA mean", "GA gap \\%", "GA [s]",
                                            "TS mean", "TS gap \\%", "TS [s]"], rows,
                caption=f"Scaling with problem size at a fixed budget of {SCALE_BUDGET//1000}k evaluations "
                        "(5 runs each).", label="tab:p5scale", align="llrrrrrrr", fontsize="\\footnotesize")

    # figures: convergence (best & mean fitness) for population sizes
    grid = np.linspace(100, BUDGET["ft10"], 300)
    curves, band = {}, {}
    for P in [20, 100, 400]:
        ys = np.array([resample(np.asarray(r["history"]), 1, 4, grid) for r in by[(f"pop/{P}", "ft10")]])
        curves[f"P={P} best"] = (grid, np.median(ys, axis=0))
        band[f"P={P} best"] = (grid, ys.min(axis=0), ys.max(axis=0))
    convergence(curves, FIGS / "p5_pop_convergence.pdf", xlabel="fitness evaluations",
                title="GA on ft10: best makespan by population size (median, range)", ref=930, band=band)

    # diversity over generations for dedup on/off & elitism
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3))
    for tag, lab in [("div/2/False", "elite 2, no dedup"), ("div/2/True", "elite 2, dedup"),
                     ("div/10/False", "elite 10, no dedup"), ("div/plus/True", "(μ+λ) unique")]:
        r = by[(tag, "ft10")][0]
        d = np.asarray(r["diversity"])
        axes[0].plot(d[:, 0], d[:, 2] * 100, lw=1, label=lab)
        axes[1].plot(d[:, 0], d[:, 1], lw=1, label=lab)
    axes[0].set_ylabel("distinct genotypes [%]")
    axes[1].set_ylabel("std of makespan in population")
    for ax in axes:
        ax.set_xlabel("generation")
    axes[0].legend(frameon=False, fontsize=7)
    plt.suptitle("GA on ft10 (seed 0): population diversity", fontsize=9)
    plt.tight_layout()
    plt.savefig(FIGS / "p5_diversity.pdf")
    plt.close()

    # selection pressure: mean vs best fitness
    fig, ax = plt.subplots(figsize=(5, 3))
    for tag, lab in [("sel/tournament2", "tournament k=2"), ("sel/tournament5", "tournament k=5"),
                     ("sel/roulette", "roulette")]:
        h = np.asarray(by[(tag, "ft10")][0]["history"])
        line, = ax.plot(h[:, 0], h[:, 4], lw=1.2, label=f"{lab} best")
        ax.plot(h[:, 0], h[:, 3], lw=0.8, ls="--", color=line.get_color(), label=f"{lab} mean")
    ax.set_xlabel("generation")
    ax.set_ylabel("makespan")
    ax.set_ylim(900, 1300)
    ax.set_xscale("log")
    ax.legend(frameon=False, fontsize=6, ncol=2)
    ax.set_title("ft10: best (solid) and population mean (dashed)")
    plt.savefig(FIGS / "p5_selection.pdf")
    plt.close()

    # evaluations vs quality across sizes (GA)
    fig, ax = plt.subplots(figsize=(5, 3))
    grid = np.unique(np.logspace(2, np.log10(SCALE_BUDGET), 60).astype(int))
    for nm in SCALING:
        ys = np.array([resample(np.asarray(r["history"]), 1, 4, grid) for r in by[("scale/GA", nm)]])
        ax.plot(grid, (np.median(ys, axis=0) / BKS[nm] - 1) * 100, lw=1.2,
                label=f"{nm} ({instance(nm).n_ops} ops)")
    ax.set_xscale("log")
    ax.set_xlabel("fitness evaluations")
    ax.set_ylabel("gap to BKS [%] (median of 5)")
    ax.legend(frameon=False, fontsize=7)
    plt.savefig(FIGS / "p5_evals_vs_size.pdf")
    plt.close()

    summ = {f"{t}|{n}": stats(ms(t, n)) for (t, n) in by}
    (TABLES / "p5_summary.json").write_text(json.dumps(summ, indent=0, default=float))
    for k in sorted(summ):
        print(k, {a: round(b, 1) for a, b in summ[k].items()})


if __name__ == "__main__":
    analyse(load("part5") if "--analyse" in sys.argv else run())
