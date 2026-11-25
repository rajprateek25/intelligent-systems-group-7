# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Command line interface.

Examples
    python -m jssp list
    python -m jssp solve ft06 --algo dispatch -p rule=SPT -p scheme=nondelay --gantt ft06_spt.png
    python -m jssp solve ft10 --algo tabu_search -p max_evals=60000 --seed 1 --plot conv.png
    python -m jssp solve ft06 --algo csp_bnb -p time_limit=30
    python -m jssp algorithms
"""
from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path

from . import BKS, REGISTRY, find_instance, list_instances, load_instance, make_solver
from .viz import convergence, gantt

DEFAULT_DATA = Path(__file__).resolve().parents[2] / "data"


def _parse(kv: str):
    k, _, v = kv.partition("=")
    try:
        return k, ast.literal_eval(v)
    except (ValueError, SyntaxError):
        return k, v


def main(argv=None):
    ap = argparse.ArgumentParser(prog="jssp", description="Job shop scheduling toolkit (Group 7)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("algorithms", help="list registered algorithms")
    ls = sub.add_parser("list", help="list benchmark instances")
    ls.add_argument("--data", default=DEFAULT_DATA)
    so = sub.add_parser("solve", help="solve one instance")
    so.add_argument("instance", help="short name (ft06) or path to a JSON file")
    so.add_argument("--algo", default="dispatch", choices=sorted(REGISTRY))
    so.add_argument("-p", "--param", action="append", default=[], help="algorithm parameter key=value")
    so.add_argument("--seed", type=int, default=None)
    so.add_argument("--data", default=DEFAULT_DATA)
    so.add_argument("--gantt", help="write a Gantt chart (png/pdf)")
    so.add_argument("--plot", help="write the convergence curve (png/pdf)")
    so.add_argument("--json", help="write start times and metrics as JSON")
    a = ap.parse_args(argv)

    if a.cmd == "algorithms":
        for name, cls in sorted(REGISTRY.items()):
            print(f"{name:22s} {((cls.__doc__ or '').strip().splitlines() or [''])[0]}")
        return
    if a.cmd == "list":
        for p in list_instances(a.data):
            inst = load_instance(p)
            print(f"{inst.name:7s} {inst.size_class:>6s}  LB={inst.lower_bound:5d}  BKS={BKS.get(inst.name)}")
        return

    path = Path(a.instance) if a.instance.endswith(".json") else find_instance(a.instance, a.data)
    inst = load_instance(path)
    params = dict(_parse(kv) for kv in a.param)
    res = make_solver(a.algo, seed=a.seed, **params).solve(inst)
    m = res.metrics
    print(f"{inst.name} ({inst.size_class})  {a.algo} {params}")
    print(f"  makespan {m['makespan']}  (BKS {BKS.get(inst.name)}, LB {inst.lower_bound})  "
          f"runtime {res.runtime:.3f}s")
    print("  " + ", ".join(f"{k}={v:.3g}" if isinstance(v, float) else f"{k}={v}" for k, v in m.items()))
    if res.extra:
        print("  extra:", {k: v for k, v in res.extra.items() if k not in ("diversity", "temperatures")})
    if a.gantt:
        gantt(res.schedule, title=f"{inst.name} - {a.algo}: makespan {res.makespan}", path=a.gantt)
    if a.plot and res.history:
        h = res.history_array()
        convergence({"current": (h[:, 1], h[:, 3]), "best": (h[:, 1], h[:, 4])}, a.plot,
                    xlabel="evaluations", ref=BKS.get(inst.name))
    if a.json:
        Path(a.json).write_text(json.dumps({"instance": inst.name, "algorithm": a.algo, "params": params,
                                            "metrics": m, "start": res.schedule.start.tolist()}, indent=1))


if __name__ == "__main__":
    main()
