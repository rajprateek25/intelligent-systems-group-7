# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 4 tests: simulated annealing and tabu search.

Run from the project root:  python -m pytest -q part4_metaheuristics/test_part4.py
"""
from pathlib import Path

from jssp import check_feasible, find_instance, load_instance, make_solver

ROOT = Path(__file__).resolve().parents[1]
FT06 = load_instance(find_instance("ft06", ROOT / "data"))   # 6 jobs x 6 machines, optimum 55


def solve(algo, **params):
    res = make_solver(algo, seed=0, **params).solve(FT06)
    assert not check_feasible(res.schedule), "schedule violates a hard constraint"
    return res


def test_simulated_annealing_feasible():
    assert solve("simulated_annealing", max_iter=2000).makespan >= 55


def test_tabu_search_finds_optimum():
    assert solve("tabu_search", max_evals=20000).makespan == 55
