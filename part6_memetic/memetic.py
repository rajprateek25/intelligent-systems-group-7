# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 6 (optional) - hybrid metaheuristic: memetic algorithm = GA (Part 5) + tabu search (Part 4)."""
from __future__ import annotations

import time

from jssp.core import register
from jssp.representation import GraphEvaluator, sequences_to_chromosome
from part5_genetic_algorithm.genetic_algorithm import GeneticAlgorithm


@register("memetic")
class MemeticAlgorithm(GeneticAlgorithm):
    """GA + tabu search on a fraction of the children (Lamarckian learning).

    Each improved child is written back into its chromosome, so the GA
    recombines locally optimal building blocks.  The tabu search works on the
    machine-sequence representation, the GA on job-repetition permutations;
    the two are linked by the conversions in ``representation.py``.
    """

    def __init__(self, p_ls=0.3, ls_iter=100, pop_size=30, **kw):
        super().__init__(pop_size=pop_size, p_ls=p_ls, ls_iter=ls_iter, **kw)
        self.p_ls, self.ls_iter = p_ls, ls_iter

    def _solve(self, inst):
        from part4_metaheuristics.tabu_search import TabuSearch
        self.ts = TabuSearch(max_iter=self.ls_iter, patience=self.ls_iter // 2,
                             seed=int(self.rng.integers(1 << 30)))
        self.ts.ev = self.gev = GraphEvaluator(inst)
        self.ts._t0 = time.perf_counter()
        sched = super()._solve(inst)
        self.extra["ls_evaluations"] = self.gev.n_evals
        return sched

    def _total_evals(self):  # decoder + local search evaluations
        return self.dec.n_evals + self.gev.n_evals

    def _improve(self, child):
        if self.rng.random() >= self.p_ls:
            return child
        if self.max_evals and self._total_evals() >= self.max_evals:
            return child  # budget used up: no more local search
        s = self.dec.to_schedule(child)
        seqs = [list(map(int, q)) for q in s.machine_sequences()]
        self.ts.history = []
        best_seqs = self.ts.search(self.inst, seqs)
        return sequences_to_chromosome(self.gev, best_seqs)
