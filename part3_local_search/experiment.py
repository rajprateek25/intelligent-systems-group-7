# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 3 experiments: hill climbing = constructive start + improvement.

(a) neighbourhood x start heuristic            (strict improvement, best move)
(b) acceptance policy and stopping criterion   (strict vs. sideways, patience)
(c) best- vs first-improvement
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # project root

import json

import matplotlib.pyplot as plt
import numpy as np
from jssp.experiments import CORE, FIGS, SEEDS, TABLES, fmt, latex_table, load, run_tasks, save, stats

from jssp import BKS
from jssp.viz import resample

NBS = ["adj", "swap", "insert", "N1", "N5"]
INITS = ["FIFO", "SPT", "EDD", "MWKR", "random"]
BASE = {"strategy": "best", "max_iter": 5000, "patience": 30, "sample": 50}


def run():
    tasks = []
    for nm in CORE.values():
        for nb in NBS:
            for ini in INITS:
                for s in SEEDS:
                    tasks.append(("hill_climbing", dict(BASE, neighborhood=nb, init=ini), nm, s, f"a/{nb}/{ini}"))
        for nb in ["adj", "insert", "N1", "N5"]:
            for acc in [False, True]:
                for pat in [5, 30, 150]:
                    for s in SEEDS:
                        tasks.append(("hill_climbing", dict(BASE, neighborhood=nb, init="SPT",
                                                            accept_equal=acc, patience=pat),
                                      nm, s, f"b/{nb}/{acc}/{pat}"))
        for nb in ["insert", "N1"]:
            for s in SEEDS:
                tasks.append(("hill_climbing", dict(BASE, neighborhood=nb, init="SPT", strategy="first"),
                              nm, s, f"c/{nb}/first"))
    recs = run_tasks(tasks, desc="part3")
    save(recs, "part3")
    return recs


def analyse(recs):
    by = {}
    for r in recs:
        by.setdefault((r["tag"], r["instance"]), []).append(r)

    def ms(tag, nm):
        return [r["makespan"] for r in by[(tag, nm)]]

    # (a) table: mean makespan nb x init (per instance), + mean evaluations
    rows = []
    for nm in CORE.values():
        for nb in NBS:
            row = [nm if nb == NBS[0] else "", nb]
            for ini in INITS:
                v = ms(f"a/{nb}/{ini}", nm)
                row.append(fmt(np.mean(v), 1) if np.std(v) > 0 else str(int(v[0])))
            ev = np.mean([r["evaluations"] for ini in INITS for r in by[(f"a/{nb}/{ini}", nm)]])
            inf = np.mean([r["infeasible_moves"] / max(1, r["evaluations"])
                           for ini in INITS for r in by[(f"a/{nb}/{ini}", nm)]]) * 100
            row += [f"{ev:,.0f}".replace(",", "\\,"), fmt(inf, 1)]
            rows.append(row)
        rows.append("midrule")
    rows.pop()
    latex_table(TABLES / "p3_nb_init.tex", ["Inst.", "Nbh."] + INITS + ["evals", "infeas. \\%"], rows,
                caption="Hill climbing (best improvement, strict acceptance): final makespan for every "
                        "neighbourhood and start solution (mean of 10 runs where the result is random). "
                        "evals: mean objective evaluations; infeas.: share of evaluated moves that produced "
                        "a cyclic (infeasible) solution.",
                label="tab:p3nb", align="llrrrrrrr", fontsize="\\footnotesize")

    # (b) acceptance & patience on ft10 / abz7
    rows = []
    for nm in ["ft10", "abz7"]:
        for nb in ["adj", "insert", "N1", "N5"]:
            for acc in [False, True]:
                row = [nm if (nb == "adj" and not acc) else "", nb if not acc else "", "sideways" if acc else "strict"]
                for pat in [5, 30, 150]:
                    v = ms(f"b/{nb}/{acc}/{pat}", nm)
                    e = np.mean([r["evaluations"] for r in by[(f"b/{nb}/{acc}/{pat}", nm)]])
                    row.append(f"{np.mean(v):.0f} ({e/1000:.1f}k)")
                rows.append(row)
        rows.append("midrule")
    rows.pop()
    latex_table(TABLES / "p3_acceptance.tex",
                ["Inst.", "Nbh.", "Acceptance", "patience 5", "patience 30", "patience 150"], rows,
                caption="Acceptance policy and stopping criterion (start: SPT). Mean makespan over 10 runs "
                        "and, in brackets, mean number of evaluations.", label="tab:p3acc",
                align="lllrrr", fontsize="\\footnotesize")

    # (c) first vs best
    summ = {}
    for nm in CORE.values():
        for nb in ["insert", "N1"]:
            f, b = by[(f"c/{nb}/first", nm)], by[(f"a/{nb}/SPT", nm)]
            summ[f"{nm}/{nb}"] = {"first": [np.mean([r["makespan"] for r in f]), np.mean([r["evaluations"] for r in f])],
                                  "best": [np.mean([r["makespan"] for r in b]), np.mean([r["evaluations"] for r in b])]}

    # convergence curves on ft10 & abz7 (start SPT, median over seeds)
    for nm in ["ft10", "abz7"]:
        curves, band = {}, {}
        maxe = max(r["history"][-1][1] for nb in NBS for r in by[(f"a/{nb}/SPT", nm)])
        grid = np.linspace(1, maxe, 300)
        for nb in NBS:
            ys = np.array([resample(np.asarray(r["history"]), 1, 4, grid) for r in by[(f"a/{nb}/SPT", nm)]])
            curves[nb] = (grid, np.median(ys, axis=0))
            band[nb] = (grid, ys.min(axis=0), ys.max(axis=0))
        from jssp.viz import convergence
        convergence(curves, FIGS / f"p3_convergence_{nm}.pdf", xlabel="objective evaluations",
                    title=f"{nm}: hill climbing from SPT (median and range of 10 runs)",
                    ref=BKS[nm], band=band, logx=True)

    # boxplot final quality from random starts
    fig, axes = plt.subplots(1, 3, figsize=(9, 2.8))
    for ax, nm in zip(axes, CORE.values()):
        data = [np.array(ms(f"a/{nb}/random", nm)) / BKS[nm] for nb in NBS]
        ax.boxplot(data, tick_labels=NBS)
        ax.set_title(nm)
        ax.set_ylabel("makespan / BKS" if nm == "ft06" else "")
    plt.suptitle("Hill climbing from random start solutions (10 runs)", fontsize=9)
    plt.tight_layout()
    plt.savefig(FIGS / "p3_box_random.pdf")
    plt.close()

    # numbers for the text
    for nm in CORE.values():
        for nb in NBS:
            summ[f"a/{nm}/{nb}/random"] = stats(ms(f"a/{nb}/random", nm))
    (TABLES / "p3_summary.json").write_text(json.dumps(summ, indent=1, default=float))
    print(json.dumps(summ, indent=1, default=float)[:3000])


if __name__ == "__main__":
    analyse(load("part3") if "--analyse" in sys.argv else run())
