# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 3 tests: hill climbing never makes its start solution worse.

Run from the project root:  python -m pytest -q part3_local_search/test_part3.py
"""
from pathlib import Path

import pytest

from jssp import check_feasible, find_instance, load_instance, make_solver

ROOT = Path(__file__).resolve().parents[1]
FT06 = load_instance(find_instance("ft06", ROOT / "data"))   # 6 jobs x 6 machines, optimum 55


def solve(algo, **params):
    res = make_solver(algo, seed=0, **params).solve(FT06)
    assert not check_feasible(res.schedule), "schedule violates a hard constraint"
    return res


@pytest.mark.parametrize("nb", ["adj", "swap", "insert", "N1", "N5"])
def test_hill_climbing_improves_start(nb):
    start = solve("dispatch", rule="SPT", scheme="nondelay").makespan
    res = solve("hill_climbing", neighborhood=nb, init="SPT", patience=10)
    assert 55 <= res.makespan <= start


def test_n1_from_fifo_reaches_optimum():
    # report Sec. 7, RQ 3.3: FIFO start + N1 reaches the optimum on ft06
    assert solve("hill_climbing", neighborhood="N1", init="FIFO").makespan == 55
