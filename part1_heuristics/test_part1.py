# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 1 tests: every dispatching rule x scheme yields a feasible schedule.

Run from the project root:  python -m pytest -q part1_heuristics/test_part1.py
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


@pytest.mark.parametrize("rule", ["FIFO", "SPT", "LPT", "EDD", "MWKR", "RANDOM"])
@pytest.mark.parametrize("scheme", ["order", "nondelay", "active"])
def test_rules_feasible(rule, scheme):
    assert solve("dispatch", rule=rule, scheme=scheme).makespan >= 55


def test_mwkr_nondelay_value():
    # value reported in the report (Table "core makespan") and in README
    assert solve("dispatch", rule="MWKR", scheme="nondelay").makespan == 61
