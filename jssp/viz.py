# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Visualisation (Part 1, task 2d): Gantt charts and convergence curves.

Only matplotlib is used; every plotting function takes data that the
solvers already produce (Schedule / Result.history), so visualisation is
completely decoupled from the algorithms.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .schedule import Schedule  # noqa: E402

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.bbox": "tight", "figure.dpi": 150})


def gantt(s: Schedule, title="", ax=None, path=None, mark_critical=None, label_ops=None):
    """Machine-oriented Gantt chart; colour = job."""
    inst = s.inst
    own = ax is None
    if own:
        fig, ax = plt.subplots(figsize=(min(14, 4 + inst.n_ops / 12), 0.35 * inst.n_machines + 1.2))
    cmap = plt.get_cmap("tab20" if inst.n_jobs > 10 else "tab10")
    label_ops = inst.n_ops <= 60 if label_ops is None else label_ops
    for o in range(inst.n_ops):
        m, j = inst.machine[o], inst.job_of[o]
        ax.barh(m, inst.dur[o], left=s.start[o], height=0.7, color=cmap(j % cmap.N),
                edgecolor="black" if (mark_critical is not None and o in mark_critical) else "white",
                linewidth=1.2 if (mark_critical is not None and o in mark_critical) else 0.4)
        if label_ops and inst.dur[o] >= s.makespan / 60:
            ax.text(s.start[o] + inst.dur[o] / 2, m, str(j), ha="center", va="center", fontsize=6)
    ax.set_yticks(range(inst.n_machines))
    ax.set_yticklabels([f"M{k}" for k in range(inst.n_machines)])
    ax.invert_yaxis()
    ax.axvline(s.makespan, color="red", lw=0.8, ls="--")
    ax.set_xlabel("time")
    ax.set_title(title or f"{inst.name}: makespan {s.makespan}")
    if own and path:
        plt.savefig(path)
        plt.close()
    return ax


def convergence(curves: dict, path, xlabel="iteration", ylabel="makespan", title="",
                ref=None, logx=False, band=None):
    """curves: label -> (x, y) ; band: label -> (x, lo, hi) shaded spread over runs."""
    fig, ax = plt.subplots(figsize=(6, 3.4))
    for label, (x, y) in curves.items():
        line, = ax.plot(x, y, lw=1.2, label=label)
        if band and label in band:
            bx, lo, hi = band[label]
            ax.fill_between(bx, lo, hi, color=line.get_color(), alpha=0.15, lw=0)
    if ref is not None:
        ax.axhline(ref, color="grey", ls=":", lw=1, label=f"BKS {ref}")
    if logx:
        ax.set_xscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend(fontsize=7, frameon=False)
    plt.savefig(path)
    plt.close()


def resample(history: np.ndarray, x_col: int, y_col: int, grid: np.ndarray) -> np.ndarray:
    """Step-wise resampling of a convergence log onto a common x grid."""
    x, y = history[:, x_col], history[:, y_col]
    idx = np.searchsorted(x, grid, side="right") - 1
    return y[np.clip(idx, 0, len(y) - 1)]
