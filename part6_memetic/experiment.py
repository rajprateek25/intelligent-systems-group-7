# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 6 (optional) experiments: memetic algorithm (GA + tabu search).

Question: does combining the global search of the GA with the strong local
search of Part 4 beat both components at the *same* number of objective
evaluations (GA decodings + tabu search longest-path evaluations)?
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # project root

import json

import numpy as np
from jssp.experiments import BUDGET, CORE, FIGS, SEEDS, TABLES, fmt, latex_table, load, run_tasks, save, stats

from jssp import BKS
from jssp.viz import convergence, resample


def ma(nm, **kw):
    return dict({"generations": 10 ** 6, "max_evals": BUDGET[nm]}, **kw)


def run():
    T = []
    for nm in CORE.values():
        for s in SEEDS:
            T.append(("memetic", ma(nm), nm, s, "main/MA"))
    for s in SEEDS:
        for p in [0.1, 0.3, 1.0]:
            for L in [20, 100, 500]:
                if (p, L) != (0.3, 100):
                    T.append(("memetic", ma("ft10", p_ls=p, ls_iter=L), "ft10", s, f"par/{p}/{L}"))
    recs = run_tasks(T, desc="part6")
    save(recs, "part6")
    return recs


def analyse(recs):
    by = {}
    for src in (recs, load("part4"), load("part5")):
        for r in src:
            by.setdefault((r["tag"], r["instance"]), []).append(r)

    rows = []
    for nm in CORE.values():
        for tag, lab in [("main/GA", "GA"), ("a/TS", "TS"), ("main/MA", "Memetic")]:
            s = stats([r["makespan"] for r in by[(tag, nm)]])
            t = np.mean([r["runtime"] for r in by[(tag, nm)]])
            hits = sum(r["makespan"] <= BKS[nm] for r in by[(tag, nm)])
            rows.append([nm if lab == "GA" else "", lab, int(s["min"]), int(s["max"]), fmt(s["mean"]),
                         fmt(s["var"]), fmt(100 * (s["mean"] / BKS[nm] - 1), 2), f"{hits}/10", fmt(t, 1)])
        rows.append("midrule")
    rows.pop()
    latex_table(TABLES / "p6_main.tex", ["Inst.", "Alg.", "min", "max", "mean", "var", "gap \\%", "BKS hit",
                                         "time [s]"], rows,
                caption="Memetic algorithm ($P=30$, 30\\% of the children improved by 100 tabu iterations) vs.\\ "
                        "its two components, equal evaluation budget, 10 runs.", label="tab:p6main",
                align="llrrrrrrr", fontsize="\\footnotesize")

    rows = []
    for p in [0.1, 0.3, 1.0]:
        row = [p]
        for L in [20, 100, 500]:
            tag = "main/MA" if (p, L) == (0.3, 100) else f"par/{p}/{L}"
            v = [r["makespan"] for r in by[(tag, "ft10")]]
            row.append(f"{np.mean(v):.1f} $\\pm$ {np.std(v, ddof=1):.1f}")
        rows.append(row)
    latex_table(TABLES / "p6_params.tex", ["$p_{LS}$ \\textbackslash{} TS iterations", "20", "100", "500"], rows,
                caption="Memetic algorithm on ft10: share of improved children vs.\\ depth of the local search.",
                label="tab:p6par", align="lrrr")

    for nm in ["ft10", "abz7"]:
        grid = np.linspace(500, BUDGET[nm], 300)
        curves, band = {}, {}
        for tag, lab in [("main/GA", "GA"), ("a/TS", "TS"), ("main/MA", "Memetic")]:
            ys = np.array([resample(np.asarray(r["history"]), 1, 4, grid) for r in by[(tag, nm)]])
            curves[lab] = (grid, np.median(ys, axis=0))
            band[lab] = (grid, ys.min(axis=0), ys.max(axis=0))
        convergence(curves, FIGS / f"p6_convergence_{nm}.pdf", xlabel="objective evaluations",
                    title=f"{nm}: GA vs. TS vs. memetic (median, range of 10 runs)", ref=BKS[nm], band=band,
                    logx=True)

    summ = {f"{t}|{n}": stats([r["makespan"] for r in v]) for (t, n), v in by.items()
            if t.startswith(("main/MA", "par/"))}
    (TABLES / "p6_summary.json").write_text(json.dumps(summ, indent=0, default=float))
    for k in sorted(summ):
        print(k, {a: round(b, 1) for a, b in summ[k].items()})


if __name__ == "__main__":
    analyse(load("part6") if "--analyse" in sys.argv else run())
