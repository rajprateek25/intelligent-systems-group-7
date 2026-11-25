# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Overall comparison table of all methods on the three core instances (report Sec. 11)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

import numpy as np
from jssp.experiments import CORE, TABLES, latex_table, load

from jssp import BKS

rows_src = []
p1 = load("part1")
p2 = load("part2")
by = {}
for name in ("part3", "part4", "part5", "part6"):
    for r in load(name):
        by.setdefault((name, r["tag"], r["instance"]), []).append(r)


def best_rule(nm):
    v = [(r["makespan"], r["params"]["rule"]) for r in p1 if r["instance"] == nm
         and r["params"]["scheme"] == "nondelay" and r["params"]["rule"] != "RANDOM"]
    return min(v)


methods = [("Best dispatching rule (non-delay)", None),
           ("CSP branch \\& bound (time limit)", None),
           ("Hill climbing, N1 from SPT", ("part3", "a/N1/SPT")),
           ("Simulated annealing (N1)", ("part4", "a/SA")),
           ("Tabu search (N5)", ("part4", "a/TS")),
           ("Genetic algorithm", ("part5", "main/GA")),
           ("Memetic algorithm", ("part6", "main/MA"))]
rows = []
for lab, key in methods:
    row = [lab]
    for nm in CORE.values():
        if key is None and lab.startswith("Best"):
            v, rule = best_rule(nm)
            row += [f"{v} ({rule})", f"{100 * (v / BKS[nm] - 1):.1f}"]
        elif key is None:
            tag = "bnb/full/MWKR" if nm == "ft06" else "any/MWKR"
            r = next(x for x in p2 if x["tag"] == tag and x["instance"] == nm)
            row += [str(r["makespan"]) + ("$^*$" if r.get("optimal") else ""), f"{100 * (r['makespan'] / BKS[nm] - 1):.1f}"]
        else:
            v = [r["makespan"] for r in by[(key[0], key[1], nm)]]
            row += [f"{np.mean(v):.1f}", f"{100 * (np.mean(v) / BKS[nm] - 1):.1f}"]
    rows.append(row)
latex_table(TABLES / "overall.tex", ["Method", "ft06", "gap\\%", "ft10", "gap\\%", "abz7", "gap\\%"], rows,
            caption="All methods on the core instances (stochastic methods: mean of 10 runs at the evaluation budget). "
                    "$^*$ proven optimal. BKS: 55 / 930 / 656.", label="tab:overall", align="lrrrrrr",
            fontsize="\\footnotesize")
print(open(TABLES / "overall.tex").read())
