# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 4 - simulated annealing (single-solution metaheuristic).

Reuses the neighbourhoods, start solutions and stopping criteria of Part 3.
"""
from __future__ import annotations

import math

import numpy as np

from jssp.core import register
from jssp.representation import GraphEvaluator
from part3_local_search.hill_climbing import _SingleSolutionBase, initial_sequences
from part3_local_search.neighborhoods import CRITICAL, apply_move, critical_moves, sample_moves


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
