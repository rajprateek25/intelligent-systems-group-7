# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 1 - constructive heuristics (priority / dispatching rules).

A constructive heuristic = *priority rule* x *schedule generation scheme*.
We separate the two because the lecture (VL03) presents several
decomposition strategies, and we wanted to know how much of a heuristic's
quality comes from the rule and how much from the scheme.

Rules (smaller key = higher priority, ties broken by job id):
    FIFO  - op whose job has waited longest in the queue (earliest ready time)
    SPT   - shortest processing time of the operation
    LPT   - longest processing time (control rule, expected to be bad)
    EDD   - earliest due date of the job (due dates are generated, see instance.py)
    MWKR  - most work remaining in the job (classic makespan rule, our addition)
    RANDOM- uniformly random choice (baseline)

Schemes:
    order    - order-based decomposition (VL03): sort *jobs* by the rule,
               then insert each job completely (all its ops) into the
               earliest fitting machine gaps.
    nondelay - time-based (Giffler-Thompson non-delay): never leave a machine
               idle if an op could start; choose among the ops that can start
               earliest.
    active   - Giffler-Thompson active scheme: conflict set = ops on the
               machine of the earliest-completing op that could start before
               that completion time.  Generates active schedules only.
"""
from __future__ import annotations

from bisect import bisect_left

import numpy as np

from jssp.core import Solver, register
from jssp.instance import Instance
from jssp.schedule import Schedule

RULES = ("FIFO", "SPT", "LPT", "EDD", "MWKR", "RANDOM")
SCHEMES = ("order", "nondelay", "active")


def _rule_key(rule, ops, jobs, job_ready, inst, remaining, rng):
    """Vectorised priority key for a set of candidate operations."""
    if rule == "FIFO":
        return job_ready[jobs]
    if rule == "SPT":
        return inst.dur[ops]
    if rule == "LPT":
        return -inst.dur[ops]
    if rule == "EDD":
        return inst.due[jobs]
    if rule == "MWKR":
        return -remaining[jobs]
    if rule == "RANDOM":
        return rng.random(len(ops))
    raise ValueError(rule)


@register("dispatch")
class Dispatcher(Solver):
    """Priority dispatching rule combined with a schedule generation scheme."""

    def __init__(self, rule="SPT", scheme="active", seed=None):
        super().__init__(seed=seed, rule=rule, scheme=scheme)
        assert rule in RULES and scheme in SCHEMES
        self.rule, self.scheme = rule, scheme

    # ------------------------------------------------------------------
    def _solve(self, inst: Instance) -> Schedule:
        if self.scheme == "order":
            return self._order_based(inst)
        return self._giffler_thompson(inst, active=(self.scheme == "active"))

    def _giffler_thompson(self, inst, active):
        n = inst.n_jobs
        nxt = inst.job_first[:-1].copy()       # next unscheduled op per job
        last = inst.job_first[1:]
        job_ready = np.zeros(n, dtype=int)
        m_ready = np.zeros(inst.n_machines, dtype=int)
        remaining = inst.job_work.copy()        # work left per job
        start = np.zeros(inst.n_ops, dtype=int)
        for step in range(inst.n_ops):
            jobs = np.flatnonzero(nxt < last)
            ops = nxt[jobs]
            mach = inst.machine[ops]
            est = np.maximum(job_ready[jobs], m_ready[mach])
            if active:
                ect = est + inst.dur[ops]
                k = int(np.argmin(ect))
                # '| k' keeps the op itself in the set when its duration is 0
                conflict = ((mach == mach[k]) & (est < ect[k])) | (np.arange(len(ops)) == k)
            else:
                conflict = est == est.min()
            c = np.flatnonzero(conflict)
            key = _rule_key(self.rule, ops[c], jobs[c], job_ready, inst, remaining, self.rng)
            pick = c[np.lexsort((jobs[c], key))[0]]
            j, o, m = jobs[pick], ops[pick], mach[pick]
            start[o] = est[pick]
            job_ready[j] = m_ready[m] = est[pick] + inst.dur[o]
            remaining[j] -= inst.dur[o]
            nxt[j] += 1
            self.log(step, step + 1, int(job_ready.max()), int(job_ready.max()))
        return Schedule(inst, start)

    def _order_based(self, inst):
        """Schedule complete jobs one after another (ISIS-style, VL03)."""
        jobs = np.arange(inst.n_jobs)
        zeros = np.zeros(inst.n_jobs, dtype=int)
        if self.rule == "FIFO":       # job list order of the file
            key = jobs
        elif self.rule in ("SPT", "LPT"):  # total processing time of the job
            key = inst.job_work if self.rule == "SPT" else -inst.job_work
        elif self.rule == "MWKR":
            key = -inst.job_work
        else:
            key = _rule_key(self.rule, inst.job_first[:-1], jobs, zeros, inst, inst.job_work, self.rng)
        order = jobs[np.lexsort((jobs, key))]
        m_st = [[] for _ in range(inst.n_machines)]
        m_en = [[] for _ in range(inst.n_machines)]
        start = np.zeros(inst.n_ops, dtype=int)
        for j in order:
            ready = 0
            for o in inst.job_ops(j):
                m, d = inst.machine[o], int(inst.dur[o])
                st, en = m_st[m], m_en[m]
                i = bisect_left(en, ready + 1)
                prev = en[i - 1] if i > 0 else 0
                s = None
                while i < len(st):
                    cand = max(ready, prev)
                    if cand + d <= st[i]:
                        s = cand
                        break
                    prev = en[i]
                    i += 1
                if s is None:
                    s, i = max(ready, prev), len(st)
                st.insert(i, s)
                en.insert(i, s + d)
                start[o] = s
                ready = s + d
        return Schedule(inst, start)
