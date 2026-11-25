# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Draws the architecture diagram used in the report (Fig. 1)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from jssp.experiments import FIGS

boxes = {  # name: (x, y, w, h, text, colour)
    "cli": (0.0, 4.2, 2.6, 0.8, "CLI  (python -m jssp)", "#dfe7f3"),
    "exp": (3.0, 4.2, 3.4, 0.8, "partN_*/experiment.py\n(parallel runs, tables, figures)", "#dfe7f3"),
    "reg": (1.2, 3.0, 4.0, 0.8, "core.py: Solver base class, registry,\nmake_solver(), Result + history", "#fbe5c8"),
    "alg": (0.0, 1.4, 6.4, 1.2, "", "#e4f1e1"),
    "inst": (7.0, 3.0, 2.8, 0.8, "instance.py\nJSON loader, flat arrays,\ndue dates, BKS", "#eeeeee"),
    "rep": (7.0, 1.6, 2.8, 0.9, "representation.py\nlongest-path evaluator,\ndecoders, conversions", "#eeeeee"),
    "sch": (7.0, 0.2, 2.8, 0.9, "schedule.py\nfeasibility check,\nall objective values", "#eeeeee"),
    "viz": (0.0, 0.2, 2.6, 0.8, "viz.py: Gantt,\nconvergence plots", "#dfe7f3"),
}
algs = ["part 1\ndispatching", "part 2\nCSP", "part 3\nneighb., HC", "part 4\nSA, TS", "parts 5+6\nGA, memetic"]
fig, ax = plt.subplots(figsize=(9, 4.6))
for k, (x, y, w, h, t, c) in boxes.items():
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc=c, ec="#555555", lw=0.8))
    if t:
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=7.5)
ax.text(0.1, 2.45, "part folders  (each solver registers itself with @register)", fontsize=7.5, va="center")
for i, a in enumerate(algs):
    x = 0.15 + i * 1.25
    ax.add_patch(FancyBboxPatch((x, 1.5), 1.1, 0.75, boxstyle="round,pad=0.02", fc="white", ec="#777777", lw=0.6))
    ax.text(x + 0.55, 1.875, a, ha="center", va="center", fontsize=6.8)


def arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", lw=0.8, color="#444"))


arrow(1.3, 4.2, 2.4, 3.8)
arrow(4.7, 4.2, 4.0, 3.8)
arrow(3.2, 3.0, 3.2, 2.6)
arrow(6.4, 2.0, 7.0, 2.05)
arrow(6.4, 1.7, 7.0, 0.7)
arrow(5.2, 3.4, 7.0, 3.4)
arrow(8.4, 1.6, 8.4, 1.1)
arrow(1.3, 1.4, 1.3, 1.0)
arrow(8.4, 3.0, 8.4, 2.5)
ax.set_xlim(-0.1, 10)
ax.set_ylim(0, 5.1)
ax.axis("off")
plt.savefig(FIGS / "architecture.pdf")
