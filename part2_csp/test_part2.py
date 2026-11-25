# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 2 tests: the CSP solvers are exact on ft06.

Run from the project root:  python -m pytest -q part2_csp/test_part2.py
"""
from pathlib import Path

from jssp import check_feasible, find_instance, load_instance, make_solver

ROOT = Path(__file__).resolve().parents[1]
FT06 = load_instance(find_instance("ft06", ROOT / "data"))   # 6 jobs x 6 machines, optimum 55


def solve(algo, **params):
    res = make_solver(algo, seed=0, **params).solve(FT06)
    assert not check_feasible(res.schedule), "schedule violates a hard constraint"
    return res


def test_bnb_proves_optimum():
    res = solve("csp_bnb", time_limit=30)
    assert res.makespan == 55 and res.extra["optimal"]


def test_textbook_solver_feasible():
    assert solve("csp_textbook", time_limit=5).makespan >= 55
