# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Shared core tests: parsing, central feasibility check, representations.

Run from the project root:  python -m pytest -q jssp/test_core.py
"""
from pathlib import Path

import numpy as np

from jssp import check_feasible, find_instance, load_instance, make_solver

ROOT = Path(__file__).resolve().parents[1]
FT06 = load_instance(find_instance("ft06", ROOT / "data"))   # 6 jobs x 6 machines, optimum 55


def solve(algo, **params):
    res = make_solver(algo, seed=0, **params).solve(FT06)
    assert not check_feasible(res.schedule), "schedule violates a hard constraint"
    return res


def test_parsing():
    assert (FT06.n_jobs, FT06.n_machines, FT06.n_ops) == (6, 6, 36)
    assert FT06.dur[0] == 1 and FT06.machine[0] == 2      # first op of job 0: (M2, 1)
    assert FT06.lower_bound == 47


def test_all_algorithms_registered():
    from jssp import REGISTRY
    assert set(REGISTRY) == {"dispatch", "csp_bnb", "csp_textbook", "hill_climbing", "simulated_annealing",
                             "tabu_search", "genetic_algorithm", "memetic"}


def test_representations_roundtrip():
    from jssp.representation import (GraphEvaluator, PermutationDecoder, random_chromosome,
                                     schedule_to_chromosome, sequences_to_chromosome)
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
