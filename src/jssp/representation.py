# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Solution representations and their decoders.

We use two representations (report Sec. 2.2 explains why):

1. *Machine sequences* (disjunctive-graph view) for the single-solution
   methods of Parts 3 and 4.  A solution is one permutation of operations per
   machine.  It is evaluated by a longest-path computation, and the critical
   path gives us *structure-aware* neighbourhoods (N1, N5).

2. *Operation-based permutation with repetition* ("job repetition", lecture
   VL06, example 3) for the GA of Part 5.  Every permutation decodes to a
   feasible schedule, so crossover/mutation can never produce infeasible
   children and no repair is needed.

Both are convertible into each other, which is what lets the memetic
algorithm (Part 6) improve GA children with tabu search.

The inner loops below are deliberately written on plain Python lists: they
are inherently sequential (each start time depends on the previous ones), and
element access on Python lists is ~10x faster than on numpy arrays.
"""
from __future__ import annotations

from bisect import bisect_left

import numpy as np

from .instance import Instance
from .schedule import Schedule


class GraphEvaluator:
    """Longest-path evaluation of machine sequences (one object per instance)."""

    def __init__(self, inst: Instance):
        self.inst = inst
        self.n = inst.n_ops
        self.dur = inst.dur.tolist()
        self.jnext = inst.next_in_job.tolist()
        self.jprev = inst.prev_in_job.tolist()
        self.mach = inst.machine.tolist()
        self.n_evals = 0  # counts objective function evaluations

    # ------------------------------------------------------------------
    def links(self, seqs):
        """Machine predecessor / successor of every op for given sequences."""
        mnext = [-1] * self.n
        mprev = [-1] * self.n
        for seq in seqs:
            for a, b in zip(seq[:-1], seq[1:]):
                a, b = int(a), int(b)   # numpy ints would turn the bool sums below into logical ORs
                mnext[a] = b
                mprev[b] = a
        return mprev, mnext

    def heads(self, seqs):
        """Earliest start (head) of every op; returns (heads, topo_order, mprev, mnext).

        ``heads is None`` signals a cycle, i.e. an infeasible set of sequences.
        """
        self.n_evals += 1
        dur, jnext, jprev = self.dur, self.jnext, self.jprev
        mprev, mnext = self.links(seqs)
        indeg = [int(jprev[o] >= 0) + int(mprev[o] >= 0) for o in range(self.n)]
        head = [0] * self.n
        stack = [o for o in range(self.n) if indeg[o] == 0]
        order = []
        while stack:
            o = stack.pop()
            order.append(o)
            fin = head[o] + dur[o]
            for s in (jnext[o], mnext[o]):
                if s >= 0:
                    if fin > head[s]:
                        head[s] = fin
                    indeg[s] -= 1
                    if indeg[s] == 0:
                        stack.append(s)
        if len(order) < self.n:
            return None, None, mprev, mnext
        return head, order, mprev, mnext

    def makespan(self, seqs) -> int | None:
        head, _, _, _ = self.heads(seqs)
        if head is None:
            return None
        d = self.dur
        return max(h + d[o] for o, h in enumerate(head))

    def tails(self, order, mnext):
        """Length of the longest path from the *end* of each op to the sink."""
        dur, jnext = self.dur, self.jnext
        tail = [0] * self.n
        for o in reversed(order):
            t = 0
            for s in (jnext[o], mnext[o]):
                if s >= 0 and tail[s] + dur[s] > t:
                    t = tail[s] + dur[s]
            tail[o] = t
        return tail

    def critical_path(self, head, mprev):
        """One critical path (list of ops) and its blocks.

        A *block* is a maximal run of consecutive critical ops on the same
        machine; N1/N5 moves only touch ops inside blocks (they are the only
        swaps that can shorten the makespan, see van Laarhoven et al. 1992).
        """
        dur, jprev = self.dur, self.jprev
        cmax = max(h + dur[o] for o, h in enumerate(head))
        o = max(range(self.n), key=lambda x: head[x] + dur[x])
        path = [o]
        while head[o] > 0:
            mp, jp = mprev[o], jprev[o]
            # prefer the machine predecessor so that blocks are as long as possible
            if mp >= 0 and head[mp] + dur[mp] == head[o]:
                o = mp
            elif jp >= 0 and head[jp] + dur[jp] == head[o]:
                o = jp
            else:  # cannot happen for a correct head array
                break
            path.append(o)
        path.reverse()
        blocks, cur = [], [path[0]]
        for a, b in zip(path[:-1], path[1:]):
            if mprev[b] == a:          # connected by a machine arc
                cur.append(b)
            else:
                blocks.append(cur)
                cur = [b]
        blocks.append(cur)
        return cmax, path, [b for b in blocks if len(b) > 1]

    def to_schedule(self, seqs) -> Schedule:
        head, _, _, _ = self.heads(seqs)
        if head is None:
            raise ValueError("cyclic machine sequences")
        return Schedule(self.inst, np.asarray(head, dtype=int))


# ---------------------------------------------------------------------------
# operation-based permutation with repetition (GA genotype)
# ---------------------------------------------------------------------------
class PermutationDecoder:
    """Decode a job-repetition chromosome into a schedule.

    ``semi_active``: every op starts as early as job and machine allow, but
    ops are appended to the machine in chromosome order.

    ``active`` (gap filling): an op may be inserted into an idle gap earlier
    on its machine if it fits.  This maps every chromosome to an *active*
    schedule (Bierwirth & Mattfeld 1999), which is known to contain an
    optimal schedule and shrinks the search space considerably.
    """

    def __init__(self, inst: Instance, mode: str = "active"):
        assert mode in ("active", "semi_active")
        self.inst, self.mode = inst, mode
        self.first = inst.job_first.tolist()
        self.dur = inst.dur.tolist()
        self.mach = inst.machine.tolist()
        self.n_evals = 0

    def starts(self, chrom) -> list[int]:
        self.n_evals += 1
        inst = self.inst
        nxt = self.first[:-1]            # next op index of every job
        nxt = list(nxt)
        job_ready = [0] * inst.n_jobs
        start = [0] * inst.n_ops
        dur, mach = self.dur, self.mach
        if self.mode == "semi_active":
            mready = [0] * inst.n_machines
            for j in chrom:
                o = nxt[j]
                nxt[j] += 1
                m = mach[o]
                s = job_ready[j] if job_ready[j] > mready[m] else mready[m]
                start[o] = s
                job_ready[j] = mready[m] = s + dur[o]
            return start
        # active: per machine keep sorted lists of busy intervals
        m_st = [[] for _ in range(inst.n_machines)]
        m_en = [[] for _ in range(inst.n_machines)]
        for j in chrom:
            o = nxt[j]
            nxt[j] += 1
            m, d, r = mach[o], dur[o], job_ready[j]
            st, en = m_st[m], m_en[m]
            # first gap after r that is long enough
            i = bisect_left(en, r + 1) if en else 0   # intervals that end after r
            prev_end = en[i - 1] if i > 0 else 0
            s = None
            while i < len(st):
                cand = r if r > prev_end else prev_end
                if cand + d <= st[i]:
                    s = cand
                    break
                prev_end = en[i]
                i += 1
            if s is None:
                s = r if r > prev_end else prev_end
                i = len(st)
            st.insert(i, s)
            en.insert(i, s + d)
            start[o] = s
            job_ready[j] = s + d
        return start

    def makespan(self, chrom) -> int:
        st = self.starts(chrom)
        d = self.dur
        return max(s + d[o] for o, s in enumerate(st))

    def to_schedule(self, chrom) -> Schedule:
        return Schedule(self.inst, np.asarray(self.starts(chrom), dtype=int))


def schedule_to_chromosome(s: Schedule) -> np.ndarray:
    """Job-repetition chromosome that reproduces the given schedule.

    Sorting ops by start time (ties by position in job) gives a topological
    order; replacing each op by its job id gives the chromosome.
    """
    inst = s.inst
    order = np.lexsort((inst.pos_of, s.start))
    return inst.job_of[order].copy()


def sequences_to_chromosome(ev: GraphEvaluator, seqs) -> np.ndarray:
    _, order, _, _ = ev.heads(seqs)
    return ev.inst.job_of[np.asarray(order)].copy()


def random_chromosome(inst: Instance, rng: np.random.Generator) -> np.ndarray:
    counts = np.diff(inst.job_first)
    return rng.permutation(np.repeat(np.arange(inst.n_jobs), counts))
