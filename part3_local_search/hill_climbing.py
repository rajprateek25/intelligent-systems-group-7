# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 3 - improvement heuristics: hill climbing on machine sequences.

This module also holds what Parts 3 and 4 share:
  * ``initial_sequences`` - a constructive start solution (hybridisation with Part 1),
  * ``_SingleSolutionBase`` - neighbourhood generation and the stopping criteria
    (iterations, evaluations, patience, time).
Simulated annealing and tabu search (Part 4) subclass ``_SingleSolutionBase``.
"""
from __future__ import annotations

import time

from jssp.core import Solver, make_solver, register
from jssp.representation import GraphEvaluator, PermutationDecoder, random_chromosome
from .neighborhoods import BLIND, CRITICAL, apply_move, critical_moves, sample_moves


def initial_sequences(inst, init, rng):
    """Start solution: a Part-1 heuristic schedule or a random one."""
    if init == "random":
        sched = PermutationDecoder(inst, "semi_active").to_schedule(random_chromosome(inst, rng))
    else:
        rule, _, scheme = init.partition(":")          # e.g. "SPT" or "SPT:active"
        sched = make_solver("dispatch", rule=rule, scheme=scheme or "nondelay").solve(inst).schedule
    return [list(map(int, s)) for s in sched.machine_sequences()]


class _SingleSolutionBase(Solver):
    def __init__(self, neighborhood="N5", init="SPT", max_iter=10_000, max_evals=None,
                 patience=None, time_limit=None, seed=None, **params):
        super().__init__(seed=seed, neighborhood=neighborhood, init=init, max_iter=max_iter,
                         max_evals=max_evals, patience=patience, time_limit=time_limit, **params)
        assert neighborhood in BLIND + CRITICAL
        self.nb, self.init = neighborhood, init
        self.max_iter, self.max_evals = max_iter, max_evals
        self.patience, self.time_limit = patience, time_limit

    def _stop(self, it, since_improve):
        if it >= self.max_iter:
            return "max_iter"
        if self.max_evals and self.ev.n_evals >= self.max_evals:
            return "max_evals"
        if self.patience and since_improve >= self.patience:
            return "patience"
        if self.time_limit and time.perf_counter() - self._t0 >= self.time_limit:
            return "time"
        return None

    def _neighbours(self, seqs, info, sample):
        if self.nb in CRITICAL:
            moves, _ = critical_moves(self.ev, seqs, self.nb, info)
            return moves
        return sample_moves(seqs, self.nb, self.rng, sample)



# ===========================================================================
@register("hill_climbing")
class HillClimbing(_SingleSolutionBase):
    """Iterative improvement.

    strategy = "best"  : evaluate the whole neighbourhood (or ``sample`` random
                         moves for blind neighbourhoods) and take the best move.
    strategy = "first" : take the first move that is accepted.
    accept_equal       : also accept moves with equal makespan ("sideways"),
                         which lets the search walk across plateaus.
    """

    def __init__(self, strategy="best", accept_equal=False, sample=50, **kw):
        super().__init__(strategy=strategy, accept_equal=accept_equal, sample=sample, **kw)
        self.strategy, self.accept_equal, self.sample = strategy, accept_equal, sample

    def _solve(self, inst):
        self.ev = ev = GraphEvaluator(inst)
        seqs = initial_sequences(inst, self.init, self.rng)
        head, _, mprev, _ = ev.heads(seqs)
        cur = max(h + d for h, d in zip(head, ev.dur))
        best, best_seqs = cur, seqs
        it = since = infeasible = 0
        self.log(0, ev.n_evals, cur, best)
        while True:
            reason = self._stop(it, since)
            if reason:
                break
            it += 1
            moves = self._neighbours(seqs, (head, mprev), self.sample)
            if self.strategy == "first":
                self.rng.shuffle(moves)
            chosen = None
            for mv in moves:
                cand = apply_move(seqs, mv)
                h2, _, mp2, _ = ev.heads(cand)
                if h2 is None:
                    infeasible += 1
                    continue
                val = max(a + d for a, d in zip(h2, ev.dur))
                better = val < cur or (self.accept_equal and val == cur)
                if chosen is None or val < chosen[0]:
                    if better:
                        chosen = (val, cand, h2, mp2)
                        if self.strategy == "first":
                            break
            if chosen is None:          # local optimum w.r.t. the neighbourhood
                reason = "local_optimum"
                if self.nb in CRITICAL:
                    break
                since += 1              # blind sampling: try another sample
                self.log(it, ev.n_evals, cur, best)
                continue
            cur, seqs, head, mprev = chosen
            if cur < best:
                best, best_seqs, since = cur, seqs, 0
            else:
                since += 1
            self.log(it, ev.n_evals, cur, best)
        self.extra.update(stop_reason=reason, iterations=it, evaluations=ev.n_evals,
                          infeasible_moves=infeasible)
        return ev.to_schedule(best_seqs)
