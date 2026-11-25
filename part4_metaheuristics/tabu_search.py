# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 4 - tabu search (single-solution metaheuristic).

Reuses the neighbourhoods, start solutions and stopping criteria of Part 3.
"""
from __future__ import annotations

from jssp.core import register
from jssp.representation import GraphEvaluator
from part3_local_search.hill_climbing import _SingleSolutionBase, initial_sequences
from part3_local_search.neighborhoods import apply_move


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
