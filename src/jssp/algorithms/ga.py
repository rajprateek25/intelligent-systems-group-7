# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 5 - Genetic algorithm (and Part 6 - memetic extension).

Representation: operation-based permutation with repetition (job ids, each
job appears once per operation).  Any permutation is a valid chromosome, so
all operators below are *closed*: no repair, no penalty functions.

Components (all exchangeable via constructor arguments):
    init        "random" | "seeded" (part of the population from Part-1 rules)
    decoder     "active" (gap filling) | "semi_active"
    selection   "tournament" (size k) | "roulette" (linear-scaled fitness)
    crossover   "POX" precedence operation crossover   (Zhang et al. 2005)
                "PPX" precedence preserving crossover  (Bierwirth et al. 1996)
                "GOX" generalised order crossover      (Bierwirth 1995)
    mutation    "swap" | "insert" | "inversion"
    replacement "generational" (+ elitism) | "plus" ((mu+lambda), unique)
    dedup       replace duplicate genotypes by random immigrants
"""
from __future__ import annotations

import time

import numpy as np

from ..core import Solver, make_solver, register
from ..representation import (GraphEvaluator, PermutationDecoder, random_chromosome,
                               schedule_to_chromosome, sequences_to_chromosome)
from ..schedule import Schedule


# ---------------------------------------------------------------- operators
def _occurrence(chrom):
    """k-th occurrence index of every gene (job j, k) -> identifies the op."""
    occ = np.zeros_like(chrom)
    counts = {}
    for i, g in enumerate(chrom.tolist()):
        c = counts.get(g, 0)
        occ[i] = c
        counts[g] = c + 1
    return occ


def pox(p1, p2, rng, n_jobs):
    """Genes of a random job subset keep their positions from p1; the
    remaining positions are filled with the other jobs' genes in p2 order."""
    subset = rng.random(n_jobs) < 0.5
    keep = subset[p1]
    child = p1.copy()
    child[~keep] = p2[~subset[p2]]
    return child


def ppx(p1, p2, rng, n_jobs):
    """Build the child left to right; a random mask says which parent donates
    the next gene (its leftmost gene not used yet).  Preserves the relative
    order of operations of both parents."""
    n = p1.size
    mask = rng.random(n) < 0.5
    a, b = p1.tolist(), p2.tolist()
    used_a = [False] * n
    used_b = [False] * n
    ia = ib = 0
    # positions of the k-th occurrence of job j in each parent
    pos_a, pos_b = {}, {}
    for arr, pos in ((a, pos_a), (b, pos_b)):
        cnt = {}
        for i, g in enumerate(arr):
            k = cnt.get(g, 0)
            pos[(g, k)] = i
            cnt[g] = k + 1
    taken = {}
    child = []
    for t in range(n):
        if mask[t]:
            while used_a[ia]:
                ia += 1
            g = a[ia]
        else:
            while used_b[ib]:
                ib += 1
            g = b[ib]
        k = taken.get(g, 0)
        taken[g] = k + 1
        child.append(g)
        used_a[pos_a[(g, k)]] = True
        used_b[pos_b[(g, k)]] = True
    return np.asarray(child)


def gox(p1, p2, rng, n_jobs):
    """Insert a substring of donor p1 into receiver p2 (and delete the same
    operations - identified by (job, occurrence) - from the receiver)."""
    n = p1.size
    i, j = sorted(rng.choice(n + 1, size=2, replace=False))
    occ1, occ2 = _occurrence(p1), _occurrence(p2)
    donor = set(zip(p1[i:j].tolist(), occ1[i:j].tolist()))
    keep = np.array([(g, o) not in donor for g, o in zip(p2.tolist(), occ2.tolist())])
    rest = p2[keep]
    ins = min(i, rest.size)
    return np.concatenate((rest[:ins], p1[i:j], rest[ins:]))


CROSSOVERS = {"POX": pox, "PPX": ppx, "GOX": gox}


def mutate(chrom, kind, rng):
    c = chrom.copy()
    n = c.size
    i, j = sorted(rng.choice(n, size=2, replace=False))
    if kind == "swap":
        c[i], c[j] = c[j], c[i]
    elif kind == "insert":
        g = c[j]
        c[i + 1:j + 1] = c[i:j]
        c[i] = g
    else:  # inversion
        c[i:j + 1] = c[i:j + 1][::-1]
    return c


# ---------------------------------------------------------------- the GA
@register("genetic_algorithm")
class GeneticAlgorithm(Solver):
    """Genetic algorithm on the operation-based permutation encoding."""

    def __init__(self, pop_size=100, generations=200, max_evals=None, time_limit=None,
                 init="seeded", seed_fraction=0.1, decoder="active",
                 selection="tournament", tournament_k=3,
                 crossover="POX", p_crossover=0.9,
                 mutation="insert", p_mutation=0.2,
                 replacement="generational", elitism=2, dedup=True,
                 stagnation=None, seed=None, **extra):
        super().__init__(seed=seed, pop_size=pop_size, generations=generations,
                         max_evals=max_evals, time_limit=time_limit, init=init,
                         seed_fraction=seed_fraction, decoder=decoder, selection=selection,
                         tournament_k=tournament_k, crossover=crossover,
                         p_crossover=p_crossover, mutation=mutation, p_mutation=p_mutation,
                         replacement=replacement, elitism=elitism, dedup=dedup,
                         stagnation=stagnation, **extra)
        self.P, self.G = pop_size, generations
        self.max_evals, self.time_limit, self.stagnation = max_evals, time_limit, stagnation
        self.init, self.seed_fraction, self.decoder_mode = init, seed_fraction, decoder
        self.selection, self.k = selection, tournament_k
        self.cx, self.pc = CROSSOVERS[crossover], p_crossover
        self.mut, self.pm = mutation, p_mutation
        self.replacement, self.elitism, self.dedup = replacement, elitism, dedup

    # --------------------------------------------------------------- helpers
    def _fitness(self, pop):
        return np.fromiter((self.dec.makespan(c) for c in pop), dtype=int, count=len(pop))

    def _initial_population(self, inst):
        pop = [random_chromosome(inst, self.rng) for _ in range(self.P)]
        if self.init == "seeded":
            n_seed = max(1, int(self.seed_fraction * self.P))
            rules = ["SPT", "MWKR", "FIFO", "EDD"] + ["RANDOM"] * n_seed
            for i, rule in enumerate(rules[:n_seed]):
                s = make_solver("dispatch", rule=rule, scheme="active",
                                seed=int(self.rng.integers(1 << 30))).solve(inst).schedule
                pop[i] = schedule_to_chromosome(s)
        return np.asarray(pop)

    def _select(self, fit, n):
        if self.selection == "tournament":
            cand = self.rng.integers(len(fit), size=(n, self.k))
            return cand[np.arange(n), np.argmin(fit[cand], axis=1)]   # vectorised tournaments
        # roulette wheel on linearly scaled fitness (minimisation!)
        w = fit.max() - fit + 1.0
        return self.rng.choice(len(fit), size=n, p=w / w.sum())

    def _diversity(self, pop, fit):
        """fitness std, share of distinct genotypes, mean normalised Hamming distance."""
        uniq = len({c.tobytes() for c in pop})
        idx = self.rng.integers(len(pop), size=(60, 2))
        ham = (pop[idx[:, 0]] != pop[idx[:, 1]]).mean()
        return float(fit.std()), uniq / len(pop), float(ham)

    def _stop(self, gen, stall):
        if gen >= self.G:
            return "generations"
        if self.max_evals and self._total_evals() >= self.max_evals:
            return "max_evals"
        if self.time_limit and time.perf_counter() - self._t0 >= self.time_limit:
            return "time"
        if self.stagnation and stall >= self.stagnation:
            return "stagnation"
        return None

    def _improve(self, child):  # hook for the memetic algorithm
        return child

    def _total_evals(self):
        return self.dec.n_evals

    # --------------------------------------------------------------- main loop
    def _solve(self, inst):
        self.inst = inst
        self.dec = PermutationDecoder(inst, self.decoder_mode)
        pop = self._initial_population(inst)
        fit = self._fitness(pop)
        b = int(np.argmin(fit))
        best, best_chrom = int(fit[b]), pop[b].copy()
        div_log = [(0, *self._diversity(pop, fit))]
        self.log(0, self._total_evals(), float(fit.mean()), best)
        gen = stall = 0
        while not (reason := self._stop(gen, stall)):
            gen += 1
            n_child = self.P - (self.elitism if self.replacement == "generational" else 0)
            parents = self._select(fit, 2 * n_child).reshape(n_child, 2)
            children = []
            for a, c in parents:
                if self.rng.random() < self.pc:
                    ch = self.cx(pop[a], pop[c], self.rng, inst.n_jobs)
                else:
                    ch = pop[a].copy()
                if self.rng.random() < self.pm:
                    ch = mutate(ch, self.mut, self.rng)
                children.append(self._improve(ch))
            children = np.asarray(children)
            cfit = self._fitness(children)
            if self.replacement == "generational":
                elite = np.argsort(fit, kind="stable")[: self.elitism]
                pop = np.concatenate((pop[elite], children))
                fit = np.concatenate((fit[elite], cfit))
            else:  # (mu + lambda): best unique individuals of parents and children
                allp = np.concatenate((pop, children))
                allf = np.concatenate((fit, cfit))
                order = np.argsort(allf, kind="stable")
                seen, keep = set(), []
                for i in order:
                    key = allp[i].tobytes()
                    if key not in seen:
                        seen.add(key)
                        keep.append(i)
                    if len(keep) == self.P:
                        break
                while len(keep) < self.P:
                    keep.append(order[len(keep)])
                pop, fit = allp[keep], allf[keep]
            if self.dedup:   # random immigrants instead of clones
                seen = set()
                for i in range(len(pop)):
                    key = pop[i].tobytes()
                    if key in seen:
                        pop[i] = random_chromosome(inst, self.rng)
                        fit[i] = self.dec.makespan(pop[i])
                    seen.add(key)
            b = int(np.argmin(fit))
            if fit[b] < best:
                best, best_chrom, stall = int(fit[b]), pop[b].copy(), 0
            else:
                stall += 1
            self.log(gen, self._total_evals(), float(fit.mean()), best)
            div_log.append((gen, *self._diversity(pop, fit)))
        self.extra.update(stop_reason=reason, generations=gen, evaluations=self._total_evals(),
                          diversity=div_log)
        return self.dec.to_schedule(best_chrom)


# ---------------------------------------------------------------- Part 6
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
        from .local_search import TabuSearch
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
