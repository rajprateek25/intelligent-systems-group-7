# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Parts 3 and 4 - improvement heuristics and single-solution metaheuristics.

All three algorithms share
  * the machine-sequence representation and the longest-path evaluator,
  * the neighbourhoods of ``neighborhoods.py``,
  * a constructive start solution (hybridisation with Part 1),
  * the same stopping criteria (iterations, evaluations, patience, time).
"""
from __future__ import annotations

import math
import time

import numpy as np

from ..core import Solver, make_solver, register
from ..representation import GraphEvaluator, PermutationDecoder, random_chromosome
from ..schedule import Schedule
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


# ===========================================================================
@register("simulated_annealing")
class SimulatedAnnealing(_SingleSolutionBase):
    """Simulated annealing with configurable control schedule.

    T0          initial temperature; "auto" = chosen such that an average
                worsening move is accepted with probability ``p0``.
    cooling     "geometric": T <- alpha*T every ``epoch`` iterations
                "linear"   : T decreases linearly to t_min over max_iter
                "lundy"    : Lundy & Mees  T <- T / (1 + beta*T)
    reheat      if > 0: after ``reheat`` iterations without new best,
                T is reset to T0/2 (helps on large instances).
    """

    def __init__(self, T0="auto", p0=0.5, alpha=0.98, epoch=None, t_min=0.1,
                 cooling="geometric", reheat=0, **kw):
        kw.setdefault("neighborhood", "N1")
        super().__init__(T0=T0, p0=p0, alpha=alpha, epoch=epoch, t_min=t_min,
                         cooling=cooling, reheat=reheat, **kw)
        self.T0, self.p0, self.alpha, self.epoch = T0, p0, alpha, epoch
        self.t_min, self.cooling, self.reheat = t_min, cooling, reheat

    def _random_neighbour(self, seqs, head, mprev):
        if self.nb in CRITICAL:
            moves, _ = critical_moves(self.ev, seqs, self.nb, (head, mprev))
            if not moves:
                return None
            return moves[int(self.rng.integers(len(moves)))]
        return sample_moves(seqs, self.nb, self.rng, 1)[0]

    def _auto_t0(self, seqs, head, mprev, cur):
        deltas = []
        for _ in range(50):
            mv = self._random_neighbour(seqs, head, mprev)
            if mv is None:
                break
            v = self.ev.makespan(apply_move(seqs, mv))
            if v is not None and v > cur:
                deltas.append(v - cur)
        avg = np.mean(deltas) if deltas else 1.0
        return -avg / math.log(self.p0)

    def _solve(self, inst):
        self.ev = ev = GraphEvaluator(inst)
        seqs = initial_sequences(inst, self.init, self.rng)
        head, _, mprev, _ = ev.heads(seqs)
        cur = max(h + d for h, d in zip(head, ev.dur))
        best, best_seqs = cur, seqs
        T0 = self._auto_t0(seqs, head, mprev, cur) if self.T0 == "auto" else float(self.T0)
        T = T0
        epoch = self.epoch or max(1, inst.n_ops // 2)
        beta = (T0 - self.t_min) / (self.max_iter * T0 * self.t_min) if self.cooling == "lundy" else 0
        it = since = accepted = worse_acc = infeasible = 0
        self.log(0, ev.n_evals, cur, best)
        self.temps = []
        while True:
            reason = self._stop(it, since)
            if reason:
                break
            it += 1
            mv = self._random_neighbour(seqs, head, mprev)
            if mv is None:
                reason = "no_moves (optimal)"
                break
            cand = apply_move(seqs, mv)
            h2, _, mp2, _ = ev.heads(cand)
            if h2 is None:
                infeasible += 1
            else:
                val = max(a + d for a, d in zip(h2, ev.dur))
                delta = val - cur
                if delta <= 0 or self.rng.random() < math.exp(-delta / max(T, 1e-9)):
                    accepted += 1
                    worse_acc += delta > 0
                    seqs, head, mprev, cur = cand, h2, mp2, val
                    if cur < best:
                        best, best_seqs, since = cur, seqs, 0
                    else:
                        since += 1
                else:
                    since += 1
            # control schedule
            if self.cooling == "geometric":
                if it % epoch == 0:
                    T = max(self.t_min, T * self.alpha)
            elif self.cooling == "linear":
                T = max(self.t_min, T0 - (T0 - self.t_min) * it / self.max_iter)
            else:
                T = T / (1 + beta * T)
            if self.reheat and since and since % self.reheat == 0:
                T = T0 / 2
            if it % 10 == 0:
                self.log(it, ev.n_evals, cur, best)
                self.temps.append((it, T))
        self.log(it, ev.n_evals, cur, best)
        self.extra.update(stop_reason=reason, iterations=it, evaluations=ev.n_evals,
                          accepted=accepted, worse_accepted=worse_acc, T0=T0,
                          infeasible_moves=infeasible, temperatures=self.temps)
        return ev.to_schedule(best_seqs)


# ===========================================================================
@register("tabu_search")
class TabuSearch(_SingleSolutionBase):
    """Tabu search on N5/N1 (best admissible move each iteration).

    tenure      int, or (lo, hi) for a random tenure per move (dynamic list)
    aspiration  a tabu move is allowed if it yields a new best solution
    Tabu attribute: after swapping (a, b) the reverse swap (b, a) is tabu.
    """

    def __init__(self, tenure=(8, 14), **kw):
        kw.setdefault("neighborhood", "N5")
        super().__init__(tenure=tenure, **kw)
        self.tenure = tenure

    def _tenure(self):
        if isinstance(self.tenure, (tuple, list)):
            return int(self.rng.integers(self.tenure[0], self.tenure[1] + 1))
        return int(self.tenure)

    def _solve(self, inst):
        self.ev = ev = GraphEvaluator(inst)
        seqs = initial_sequences(inst, self.init, self.rng)
        return ev.to_schedule(self.search(inst, seqs))

    def search(self, inst, seqs):
        """Run tabu search from ``seqs``; returns the best sequences found.

        Kept as a separate method so the memetic algorithm can reuse it.
        """
        ev = self.ev
        head, _, mprev, _ = ev.heads(seqs)
        cur = max(h + d for h, d in zip(head, ev.dur))
        best, best_seqs = cur, seqs
        tabu = {}
        it = since = 0
        lb = inst.lower_bound
        self.log(0, ev.n_evals, cur, best)
        reason = None
        while True:
            reason = self._stop(it, since)
            if reason:
                break
            if best <= lb:
                reason = "lower_bound_reached"
                break
            it += 1
            moves = self._neighbours(seqs, (head, mprev), 0)
            if not moves:
                reason = "no_moves (optimal)"
                break
            cands = []
            for mv in moves:
                _, k, i, j = mv
                a, b = seqs[k][i], seqs[k][j]
                cand = apply_move(seqs, mv)
                h2, _, mp2, _ = ev.heads(cand)
                if h2 is None:
                    continue
                val = max(x + d for x, d in zip(h2, ev.dur))
                is_tabu = tabu.get((a, b), 0) > it
                if not is_tabu or val < best:          # aspiration criterion
                    cands.append((val, (a, b), cand, h2, mp2))
            if not cands:   # all moves tabu: take a random one (Nowicki & Smutnicki)
                mv = moves[int(self.rng.integers(len(moves)))]
                _, k, i, j = mv
                cand = apply_move(seqs, mv)
                h2, _, mp2, _ = ev.heads(cand)
                if h2 is None:
                    continue
                val = max(x + d for x, d in zip(h2, ev.dur))
                cands = [(val, (seqs[k][i], seqs[k][j]), cand, h2, mp2)]
            val, (a, b), seqs, head, mprev = min(cands, key=lambda c: c[0])
            tabu[(b, a)] = it + self._tenure()          # forbid restoring a before b
            cur = val
            if cur < best:
                best, best_seqs, since = cur, seqs, 0
            else:
                since += 1
            self.log(it, ev.n_evals, cur, best)
        self.extra.update(stop_reason=reason, iterations=it, evaluations=ev.n_evals)
        return best_seqs
