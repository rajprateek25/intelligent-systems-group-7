# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Sanity tests: run with  pytest -q  from the project root."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from jssp import check_feasible, find_instance, load_instance, make_solver  # noqa: E402
from jssp.algorithms.ga import gox, mutate, pox, ppx  # noqa: E402
from jssp.representation import (GraphEvaluator, PermutationDecoder, random_chromosome,  # noqa: E402
                                 schedule_to_chromosome, sequences_to_chromosome)

FT06 = load_instance(find_instance("ft06", ROOT / "data"))


def test_parsing():
    assert (FT06.n_jobs, FT06.n_machines, FT06.n_ops) == (6, 6, 36)
    assert FT06.dur[0] == 1 and FT06.machine[0] == 2      # first op of job 0: (M2, 1)
    assert FT06.lower_bound == 47


@pytest.mark.parametrize("algo,params", [
    ("dispatch", {"rule": "SPT", "scheme": "nondelay"}),
    ("dispatch", {"rule": "EDD", "scheme": "active"}),
    ("dispatch", {"rule": "FIFO", "scheme": "order"}),
    ("hill_climbing", {"neighborhood": "insert", "patience": 5}),
    ("simulated_annealing", {"max_iter": 2000}),
    ("tabu_search", {"max_iter": 300}),
    ("genetic_algorithm", {"generations": 20, "pop_size": 20}),
    ("memetic", {"generations": 3, "pop_size": 10}),
])
def test_solvers_feasible(algo, params):
    res = make_solver(algo, seed=0, **params).solve(FT06)
    assert not check_feasible(res.schedule)
    assert res.makespan >= 55


def test_csp_proves_optimum():
    res = make_solver("csp_bnb", time_limit=30).solve(FT06)
    assert res.makespan == 55 and res.extra["optimal"]


def test_representations_roundtrip():
    rng = np.random.default_rng(1)
    ev = GraphEvaluator(FT06)
    for mode in ("semi_active", "active"):
        dec = PermutationDecoder(FT06, mode)
        for _ in range(20):
            s = dec.to_schedule(random_chromosome(FT06, rng))
            assert not check_feasible(s)
            seqs = [list(q) for q in s.machine_sequences()]
            # longest-path evaluation reproduces the (semi-)active schedule's makespan
            assert ev.makespan(seqs) == s.makespan
            assert PermutationDecoder(FT06, "semi_active").makespan(schedule_to_chromosome(s)) == s.makespan
            assert PermutationDecoder(FT06, "semi_active").makespan(sequences_to_chromosome(ev, seqs)) == s.makespan


def test_operators_keep_multiset():
    rng = np.random.default_rng(2)
    a, b = random_chromosome(FT06, rng), random_chromosome(FT06, rng)
    for op in (pox, ppx, gox):
        assert sorted(op(a, b, rng, 6)) == sorted(a)
    for kind in ("swap", "insert", "inversion"):
        assert sorted(mutate(a, kind, rng)) == sorted(a)
