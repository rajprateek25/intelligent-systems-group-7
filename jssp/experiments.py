# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Shared helpers for all experiment scripts.

* runs (algorithm, parameters, instance, seed) tasks in parallel processes
* stores a compact record of every run (metrics + down-sampled convergence log)
* produces the statistics required by the assignment (min, max, mean, median, variance)
* writes LaTeX table snippets that the report includes directly, so that every
  number in the report comes from a script and not from copy & paste.
"""
from __future__ import annotations

import csv
import json
import os
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from . import BKS, find_instance, load_instance, make_solver

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data"
# raw results live next to the code of each part: part1_heuristics/results/part1.json, ...
PART_DIRS = {'part1': 'part1_heuristics', 'part2': 'part2_csp', 'part3': 'part3_local_search', 'part4': 'part4_metaheuristics', 'part5': 'part5_genetic_algorithm', 'part6': 'part6_memetic'}
FIGS = ROOT / "report" / "figures"
TABLES = ROOT / "report" / "tables"
for d in (FIGS, TABLES):
    d.mkdir(parents=True, exist_ok=True)

# the three instances used to benchmark *all* algorithms (report Sec. 4.1)
CORE = {"small": "ft06", "medium": "ft10", "large": "abz7"}
# objective-function evaluation budget per instance (same for every metaheuristic)
BUDGET = {"ft06": 20_000, "ft10": 60_000, "abz7": 120_000}
SEEDS = list(range(10))     # 10 independent runs for stochastic algorithms
PROCS = int(os.environ.get("JSSP_PROCS", os.cpu_count() or 2))

_cache = {}


def instance(name):
    if name not in _cache:
        _cache[name] = load_instance(find_instance(name, DATA))
    return _cache[name]


def _downsample(hist, n=400):
    if len(hist) <= n:
        return hist
    idx = np.unique(np.linspace(0, len(hist) - 1, n).astype(int))
    return [hist[i] for i in idx]


def run_one(task):
    algo, params, inst_name, seed, tag = task
    inst = instance(inst_name)
    res = make_solver(algo, seed=seed, **params).solve(inst)
    rec = {"tag": tag, "algorithm": algo, "instance": inst_name, "seed": seed,
           "params": {k: (list(v) if isinstance(v, tuple) else v) for k, v in params.items()},
           "runtime": res.runtime, **res.metrics,
           "bks": BKS.get(inst_name), "history": _downsample([list(map(float, h)) for h in res.history])}
    rec["gap_bks"] = rec["makespan"] / rec["bks"] - 1 if rec["bks"] else None
    for k, v in res.extra.items():
        if k in ("temperatures",):
            continue
        if k == "diversity":
            v = _downsample(v)
        rec[k] = v if not isinstance(v, (np.integer, np.floating)) else v.item()
    return rec


def run_tasks(tasks, procs=PROCS, desc=""):
    out = []
    with Pool(procs) as pool:
        for i, rec in enumerate(pool.imap_unordered(run_one, tasks, chunksize=1)):
            out.append(rec)
            if (i + 1) % max(1, len(tasks) // 10) == 0:
                print(f"  {desc} {i + 1}/{len(tasks)}", flush=True)
    return out


def results_dir(name):
    d = ROOT / PART_DIRS[name] / "results"
    d.mkdir(parents=True, exist_ok=True)
    return d


def save(records, name):
    RESULTS = results_dir(name)
    with open(RESULTS / f"{name}.json", "w") as fh:
        json.dump(records, fh)
    flat = [{k: v for k, v in r.items() if k not in ("history", "diversity", "params")}
            | {f"p_{k}": v for k, v in r["params"].items()} for r in records]
    keys = sorted({k for r in flat for k in r})
    with open(RESULTS / f"{name}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(flat)


def load(name):
    RESULTS = results_dir(name)
    with open(RESULTS / f"{name}.json") as fh:
        return json.load(fh)


def stats(values):
    v = np.asarray(values, dtype=float)
    return {"min": v.min(), "max": v.max(), "mean": v.mean(), "median": float(np.median(v)),
            "var": v.var(ddof=1) if v.size > 1 else 0.0, "std": v.std(ddof=1) if v.size > 1 else 0.0}


def latex_table(path, header, rows, caption=None, label=None, align=None, fontsize="\\small"):
    """Write a booktabs table snippet."""
    align = align or "l" + "r" * (len(header) - 1)
    lines = ["\\begin{table}[htbp]", "\\centering", fontsize]
    if caption:
        lines.append(f"\\caption{{{caption}}}")
    if label:
        lines.append(f"\\label{{{label}}}")
    lines += [f"\\begin{{tabular}}{{{align}}}", "\\toprule", " & ".join(header) + " \\\\", "\\midrule"]
    for r in rows:
        if r == "midrule":
            lines.append("\\midrule")
        else:
            lines.append(" & ".join(str(c) for c in r) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    Path(path).write_text("\n".join(lines) + "\n")


def fmt(x, d=1):
    return f"{x:.{d}f}"
