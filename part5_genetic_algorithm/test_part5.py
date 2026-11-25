# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 5 tests: GA operators never need repair, the GA returns feasible schedules.

Run from the project root:  python -m pytest -q part5_genetic_algorithm/test_part5.py
"""
from pathlib import Path

import numpy as np
import pytest

from jssp import check_feasible, find_instance, load_instance, make_solver

ROOT = Path(__file__).resolve().parents[1]
FT06 = load_instance(find_instance("ft06", ROOT / "data"))   # 6 jobs x 6 machines, optimum 55


def solve(algo, **params):
    res = make_solver(algo, seed=0, **params).solve(FT06)
    assert not check_feasible(res.schedule), "schedule violates a hard constraint"
    return res


def test_operators_keep_multiset():
    from jssp.representation import random_chromosome
    from part5_genetic_algorithm.genetic_algorithm import gox, mutate, pox, ppx
    rng = np.random.default_rng(2)
    a, b = random_chromosome(FT06, rng), random_chromosome(FT06, rng)
    for op in (pox, ppx, gox):
        assert sorted(op(a, b, rng, 6)) == sorted(a)
    for kind in ("swap", "insert", "inversion"):
        assert sorted(mutate(a, kind, rng)) == sorted(a)


@pytest.mark.parametrize("crossover", ["POX", "PPX", "GOX"])
def test_ga_feasible(crossover):
    assert solve("genetic_algorithm", generations=20, pop_size=20, crossover=crossover).makespan >= 55
