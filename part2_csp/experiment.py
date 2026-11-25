# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 2 experiments: CSP-based scheduling.

(a) propagation strength x value ordering on small instances (exact search)
(b) textbook backtracking vs. CSP with dominance rule (ft06)
(c) anytime behaviour on medium/large instances under a time limit
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # project root

import json

import matplotlib.pyplot as plt
import numpy as np
from jssp.experiments import FIGS, TABLES, fmt, instance, latex_table, load, run_tasks, save

from jssp import BKS
from jssp.viz import gantt

SMALL = ["ft06", "la01", "la02", "la03", "la04", "la05"]
ANYTIME = ["ft10", "la16", "la17", "la18", "la19", "la20", "abz7"]
TL_SMALL, TL_ANY = 60.0, 120.0


def run():
    tasks = []
    for nm in SMALL:
        for prop in ["none", "fc", "full"]:
            for vo in ["lex", "SPT", "MWKR", "minslack"]:
                tasks.append(("csp_bnb", {"propagation": prop, "value_order": vo,
                                          "time_limit": TL_SMALL}, nm, 0, f"bnb/{prop}/{vo}"))
    for vo in ["mrv", "static"]:
        for prop in ["fc", "none"]:
            tasks.append(("csp_textbook", {"var_order": vo, "propagation": prop,
                                           "time_limit": TL_SMALL}, "ft06", 0, f"tb/{vo}/{prop}"))
    for nm in ANYTIME:
        for vo in ["MWKR", "minslack"]:
            tasks.append(("csp_bnb", {"propagation": "full", "value_order": vo,
                                      "time_limit": TL_ANY}, nm, 0, f"any/{vo}"))
    recs = run_tasks(tasks, desc="part2")
    save(recs, "part2")
    return recs


def analyse(recs):
    def get(tag, nm):
        return next(r for r in recs if r["tag"] == tag and r["instance"] == nm)

    # (a) table: nodes / time / proved optimal
    rows = []
    for prop in ["none", "fc", "full"]:
        for vo in ["lex", "SPT", "MWKR", "minslack"]:
            row = [prop if vo == "lex" else "", vo]
            for nm in SMALL:
                r = get(f"bnb/{prop}/{vo}", nm)
                mark = "" if r["optimal"] else "$^\\dagger$"
                row.append(f"{r['nodes']:,}{mark}".replace(",", "\\,") if r["optimal"]
                           else f"({r['makespan']}){mark}")
            rows.append(row)
        rows.append("midrule")
    rows.pop()
    latex_table(TABLES / "p2_nodes.tex", ["Propag.", "Value order"] + SMALL, rows,
                caption="Search nodes needed to find \\emph{and prove} the optimum "
                        f"(time limit {TL_SMALL:.0f}\\,s). $^\\dagger$: limit hit, makespan of the "
                        "best schedule found shown in brackets.",
                label="tab:p2nodes", align="llrrrrrr")

    rows = []
    for vo in ["mrv", "static"]:
        for prop in ["fc", "none"]:
            r = get(f"tb/{vo}/{prop}", "ft06")
            rows.append([vo, prop, r["makespan"], "yes" if r["optimal"] else "no",
                         f"{r['nodes']:,}".replace(",", "\\,"), fmt(r["runtime"], 1)])
    for prop in ["none", "fc", "full"]:
        r = get(f"bnb/{prop}/MWKR", "ft06")
        rows.append(["G\\&T (active)", prop, r["makespan"], "yes" if r["optimal"] else "no",
                     f"{r['nodes']:,}".replace(",", "\\,"), fmt(r["runtime"], 2)])
    latex_table(TABLES / "p2_textbook.tex",
                ["Variable choice", "Propag.", "$C_{max}$", "optimal proved", "nodes", "time [s]"], rows,
                caption="ft06: textbook backtracking over start-time variables vs.\\ the search "
                        "restricted to active schedules (value order MWKR).",
                label="tab:p2tb", align="llrrrr")

    # (c) anytime table + plot
    rows = []
    fig, ax = plt.subplots(figsize=(6, 3.2))
    for nm in ANYTIME:
        r1, r2 = get("any/MWKR", nm), get("any/minslack", nm)
        h = np.asarray(r1["history"])
        first = h[0, 3]
        rows.append([nm, instance(nm).size_class.replace("x", "$\\times$"), int(first),
                     r1["makespan"], r2["makespan"], BKS[nm],
                     fmt(100 * (min(r1["makespan"], r2["makespan"]) / BKS[nm] - 1), 1),
                     f"{r1['nodes']:,}".replace(",", "\\,"), "yes" if r1["optimal"] or r2["optimal"] else "no"])
        if nm in ("ft10", "la16", "la19", "abz7"):
            x = np.append(h[:, 2], TL_ANY)
            y = np.append(h[:, 3], h[-1, 3]) / BKS[nm]
            ax.step(np.maximum(x, 1e-3), y, where="post", label=nm)
    ax.set_xscale("log")
    ax.set_xlabel("time [s]")
    ax.set_ylabel("best makespan / BKS")
    ax.set_title("CSP branch & bound (full propagation, MWKR): anytime behaviour")
    ax.legend(frameon=False, fontsize=7)
    plt.savefig(FIGS / "p2_anytime.pdf")
    plt.close()
    latex_table(TABLES / "p2_anytime.tex",
                ["Inst.", "Size", "Start UB", "MWKR", "minslack", "BKS", "gap \\%", "nodes", "optimal"],
                rows, caption=f"CSP branch \\& bound with full propagation, time limit {TL_ANY:.0f}\\,s.",
                label="tab:p2any", align="llrrrrrrr")

    # Gantt of the proven optimum of ft06
    from jssp import make_solver
    s = make_solver("csp_bnb", propagation="full", value_order="MWKR").solve(instance("ft06")).schedule
    gantt(s, title=f"ft06, proven optimal schedule from the CSP solver ($C_{{max}}$ = {s.makespan})",
          path=FIGS / "p2_gantt_ft06_opt.pdf")

    summ = {f"{r['tag']}|{r['instance']}": [r["makespan"], r["nodes"], r["optimal"], round(r["runtime"], 2)]
            for r in recs}
    (TABLES / "p2_summary.json").write_text(json.dumps(summ, indent=0))
    for k, v in summ.items():
        print(k, v)


if __name__ == "__main__":
    analyse(load("part2") if "--analyse" in sys.argv else run())
