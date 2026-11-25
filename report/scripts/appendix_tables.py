# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Appendix table: best makespan of every rule (non-delay scheme) on all 82 instances."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

import numpy as np
from jssp.experiments import TABLES, instance, load

from jssp import BKS

R = load("part1")
d = {}
for r in R:
    d.setdefault((r["instance"], r["params"]["rule"], r["params"]["scheme"]), []).append(r["makespan"])
names = sorted({r["instance"] for r in R}, key=lambda n: (n.rstrip("0123456789"), int(n[len(n.rstrip("0123456789")):])))
rules = ["FIFO", "SPT", "LPT", "EDD", "MWKR", "RANDOM"]
lines = [r"\begin{longtable}{llrr" + "r" * len(rules) + "}",
         r"\caption{Makespan of all rules (non-delay scheme; RANDOM: mean of 10 runs) on all instances.}\label{tab:p1all}\\",
         r"\toprule", "Inst. & Size & LB & BKS & " + " & ".join(rules) + r" \\", r"\midrule\endhead",
         r"\bottomrule\endfoot"]
for n in names:
    inst = instance(n)
    vals = [np.mean(d[(n, r, "nondelay")]) for r in rules]
    best = min(vals[:-1])
    cells = [(r"\textbf{%d}" % v if v == best else "%d" % v) if i < 5 else "%.1f" % v for i, v in enumerate(vals)]
    lines.append(f"{n} & {inst.n_jobs}$\\times${inst.n_machines} & {inst.lower_bound} & {BKS[n]} & " + " & ".join(cells) + r" \\")
lines.append(r"\end{longtable}")
(TABLES / "p1_all.tex").write_text("\n".join(lines) + "\n")
