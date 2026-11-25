# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 6 tests: the memetic algorithm.

Run from the project root:  python -m pytest -q part6_memetic/test_part6.py
"""
from pathlib import Path

from jssp import check_feasible, find_instance, load_instance, make_solver

ROOT = Path(__file__).resolve().parents[1]
FT06 = load_instance(find_instance("ft06", ROOT / "data"))   # 6 jobs x 6 machines, optimum 55


def solve(algo, **params):
    res = make_solver(algo, seed=0, **params).solve(FT06)
    assert not check_feasible(res.schedule), "schedule violates a hard constraint"
    return res


def test_memetic_finds_optimum():
    assert solve("memetic", max_evals=20000).makespan == 55
