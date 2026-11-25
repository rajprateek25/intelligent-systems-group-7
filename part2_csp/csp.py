# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Part 2 - Constraint satisfaction scheduling.

Formulation (report Sec. 5.1)
    variables     s_o  (start time of every operation o)
    domains       D_o = [est_o, lst_o]  (integers; stored as bounds)
    constraints   precedence   s_o + p_o <= s_next(o)                (same job)
                  resource     s_a + p_a <= s_b  OR  s_b + p_b <= s_a (same machine)
                  deadline     s_o + p_o <= D                        (objective as constraint)
    objective     minimise D (= makespan) by solving a sequence of CSPs with
                  decreasing D  -> branch & bound.

Two solvers are implemented on purpose:

``csp_textbook``  - the lecture algorithm taken literally: backtracking over
    the variables, values tried from the smallest domain value upwards,
    optional forward checking / bounds propagation, MRV variable ordering.
    It is exact, but has no knowledge about scheduling.

``csp_bnb``       - the same CSP, but the search is restricted to *active*
    schedules (a dominance rule: some optimal schedule is always active).  At
    every node the variable to assign is taken from the Giffler-Thompson
    conflict set and its value is its earliest start; the value ordering
    inside the conflict set and the strength of propagation are configurable.

Comparing the two shows how much a domain-specific search space reduction is
worth compared with generic propagation.
"""
from __future__ import annotations

import sys
import time

import numpy as np

from jssp.core import Solver, make_solver, register
from jssp.instance import Instance
from jssp.schedule import Schedule

sys.setrecursionlimit(100000)


class _Timeout(Exception):
    pass


def _heuristic_ub(inst):
    """Best of a few dispatching rules: a cheap first incumbent."""
    best = None
    for rule in ("MWKR", "SPT", "FIFO"):
        r = make_solver("dispatch", rule=rule, scheme="nondelay").solve(inst)
        if best is None or r.makespan < best.makespan:
            best = r
    return best.schedule


# ===========================================================================
@register("csp_bnb")
class CSPBranchAndBound(Solver):
    """CSP branch & bound over start times with propagation and configurable ordering."""

    VALUE_ORDERS = ("lex", "SPT", "MWKR", "minslack")
    PROPAGATION = ("none", "fc", "full")

    def __init__(self, value_order="MWKR", propagation="full", time_limit=60.0,
                 node_limit=None, use_heuristic_ub=True, seed=None):
        super().__init__(seed=seed, value_order=value_order, propagation=propagation,
                         time_limit=time_limit, node_limit=node_limit,
                         use_heuristic_ub=use_heuristic_ub)
        assert value_order in self.VALUE_ORDERS and propagation in self.PROPAGATION
        self.value_order, self.prop = value_order, propagation
        self.time_limit, self.node_limit = time_limit, node_limit
        self.use_heuristic_ub = use_heuristic_ub

    def _solve(self, inst: Instance) -> Schedule:
        self.inst = inst
        n, m = inst.n_jobs, inst.n_machines
        # offset of each op inside its job (sum of durations of earlier ops)
        self.pre = np.zeros(inst.n_ops, dtype=int)
        for j in range(n):
            ops = np.arange(inst.job_first[j], inst.job_first[j + 1])
            self.pre[ops] = np.concatenate(([0], np.cumsum(inst.dur[ops])[:-1]))
        self.tail = inst.tails()
        self.nodes = 0
        self.deadline = time.perf_counter() + self.time_limit

        if self.use_heuristic_ub:
            self.best = _heuristic_ub(inst)
            self.ub = self.best.makespan
        else:
            self.best, self.ub = None, 10 ** 9
        self.log(0, 0, self.ub, self.ub)

        st = dict(nxt=inst.job_first[:-1].copy(), job_ready=np.zeros(n, dtype=int),
                  m_ready=np.zeros(m, dtype=int), start=np.zeros(inst.n_ops, dtype=int),
                  rem_job=inst.job_work.copy(), rem_mach=inst.machine_work.copy())
        try:
            self._dfs(st, 0)
            self.extra["optimal"] = True
        except _Timeout:
            self.extra["optimal"] = False
        self.extra["nodes"] = self.nodes
        self.extra["lower_bound"] = inst.lower_bound
        return self.best

    # ---------------------------------------------------------------- bounds
    def _lower_bound(self, st):
        inst = self.inst
        last = inst.job_first[1:]
        open_ = st["nxt"] < last
        if not open_.any():
            return int(st["job_ready"].max())
        lb = int(st["m_ready"].max())
        if self.prop == "none":                    # only the partial makespan
            return lb
        jobs = np.flatnonzero(open_)
        first = st["nxt"][jobs]
        base = np.maximum(st["job_ready"][jobs], st["m_ready"][inst.machine[first]])
        lb = max(lb, int((base + st["rem_job"][jobs]).max()))      # job bound (FC)
        if self.prop == "full":                     # one-machine relaxation
            j_of = inst.job_of
            unsched = inst.pos_of >= (st["nxt"] - inst.job_first[:-1])[j_of]
            ops = np.flatnonzero(unsched)
            jb = np.zeros(inst.n_jobs, dtype=int)
            jb[jobs] = base
            est = jb[j_of[ops]] + self.pre[ops] - self.pre[st["nxt"][j_of[ops]]]
            mach = inst.machine[ops]
            big = 10 ** 9
            min_est = np.full(inst.n_machines, big)
            min_tail = np.full(inst.n_machines, big)
            np.minimum.at(min_est, mach, est)
            np.minimum.at(min_tail, mach, self.tail[ops])
            has = min_est < big
            mlb = np.maximum(min_est[has], st["m_ready"][has]) + st["rem_mach"][has] + min_tail[has]
            if mlb.size:
                lb = max(lb, int(mlb.max()))
        return lb

    # ---------------------------------------------------------------- search
    def _dfs(self, st, depth):
        self.nodes += 1
        if self.nodes % 256 == 0 and time.perf_counter() > self.deadline:
            raise _Timeout
        if self.node_limit and self.nodes > self.node_limit:
            raise _Timeout
        inst = self.inst
        if depth == inst.n_ops:                     # complete assignment
            cmax = int(st["job_ready"].max())
            if cmax < self.ub:
                self.ub = cmax
                self.best = Schedule(inst, st["start"].copy())
                self.log(self.nodes, self.nodes, cmax, cmax)
            return
        if self._lower_bound(st) >= self.ub:         # domain wipe-out w.r.t. deadline ub-1
            return

        # Giffler-Thompson conflict set = the variables we may assign next
        jobs = np.flatnonzero(st["nxt"] < inst.job_first[1:])
        ops = st["nxt"][jobs]
        mach = inst.machine[ops]
        est = np.maximum(st["job_ready"][jobs], st["m_ready"][mach])
        ect = est + inst.dur[ops]
        k = int(np.argmin(ect))
        c = np.flatnonzero(((mach == mach[k]) & (est < ect[k])) | (np.arange(len(ops)) == k))
        # value ordering: which op of the conflict set goes first
        if self.value_order == "lex":
            key = jobs[c]
        elif self.value_order == "SPT":
            key = inst.dur[ops[c]]
        elif self.value_order == "MWKR":
            key = -st["rem_job"][jobs[c]]
        else:  # minslack: most urgent op (largest est + remaining work) first
            key = -(est[c] + st["rem_job"][jobs[c]])
        for i in c[np.lexsort((jobs[c], key))]:
            j, o, mm, s = jobs[i], ops[i], mach[i], int(est[i])
            d = int(inst.dur[o])
            if s + d + self.tail[o] >= self.ub:       # forward check of the deadline
                if self.prop != "none":
                    continue
            # assign + remember old values for undo
            old = (st["job_ready"][j], st["m_ready"][mm])
            st["start"][o] = s
            st["job_ready"][j] = st["m_ready"][mm] = s + d
            st["nxt"][j] += 1
            st["rem_job"][j] -= d
            st["rem_mach"][mm] -= d
            self._dfs(st, depth + 1)
            st["nxt"][j] -= 1
            st["rem_job"][j] += d
            st["rem_mach"][mm] += d
            st["job_ready"][j], st["m_ready"][mm] = old


# ===========================================================================
@register("csp_textbook")
class CSPTextbook(Solver):
    """Plain backtracking over start-time variables (lecture VL04 algorithm)."""

    def __init__(self, var_order="mrv", propagation="fc", time_limit=60.0, seed=None):
        super().__init__(seed=seed, var_order=var_order, propagation=propagation,
                         time_limit=time_limit)
        assert var_order in ("mrv", "static") and propagation in ("none", "fc")
        self.var_order, self.prop, self.time_limit = var_order, propagation, time_limit

    def _solve(self, inst):
        self.inst = inst
        self.nodes = 0
        self.deadline = time.perf_counter() + self.time_limit
        self.jprev = inst.prev_in_job.tolist()
        self.jnext = inst.next_in_job.tolist()
        self.dur = inst.dur.tolist()
        self.mach = inst.machine.tolist()
        self.tail = inst.tails().tolist()
        self.on_machine = [np.flatnonzero(inst.machine == k).tolist() for k in range(inst.n_machines)]
        # static order: by position in job, then job id (a topological order)
        self.static = np.lexsort((inst.job_of, inst.pos_of)).tolist()

        best = _heuristic_ub(inst)
        self.log(0, 0, best.makespan, best.makespan)
        D = best.makespan - 1
        self.extra["optimal"] = False
        try:
            while D >= inst.lower_bound:            # sequence of decision CSPs
                sol = self._decide(D)
                if sol is None:                     # proven: no schedule with Cmax <= D
                    self.extra["optimal"] = True
                    break
                best = Schedule(inst, np.asarray(sol))
                self.log(self.nodes, self.nodes, best.makespan, best.makespan)
                D = best.makespan - 1
            else:
                self.extra["optimal"] = True        # reached the trivial lower bound
        except _Timeout:
            pass
        self.extra["nodes"] = self.nodes
        return best

    # ------------------------------------------------------------------
    def _decide(self, D):
        n = self.inst.n_ops
        if self.prop == "fc":
            est = [0] * n
            for o in self.static:   # heads along the job chain
                p = self.jprev[o]
                est[o] = est[p] + self.dur[p] if p >= 0 else 0
            lst = [D - self.dur[o] - self.tail[o] for o in range(n)]
        else:                       # no propagation: only the unary deadline
            est = [0] * n
            lst = [D - self.dur[o] for o in range(n)]
        if any(e > l for e, l in zip(est, lst)):
            return None
        val = [None] * n
        return self._bt(val, est, lst, 0)

    def _consistent(self, o, v, val):
        d = self.dur[o]
        p, q = self.jprev[o], self.jnext[o]
        if p >= 0 and val[p] is not None and val[p] + self.dur[p] > v:
            return False, None
        if q >= 0 and val[q] is not None and v + d > val[q]:
            return False, None
        for x in self.on_machine[self.mach[o]]:
            if x != o and val[x] is not None and v < val[x] + self.dur[x] and val[x] < v + d:
                return False, val[x] + self.dur[x]  # next value worth trying
        return True, None

    def _bt(self, val, est, lst, depth):
        self.nodes += 1
        if self.nodes % 512 == 0 and time.perf_counter() > self.deadline:
            raise _Timeout
        if depth == len(val):
            return list(val)
        # variable ordering
        if self.var_order == "mrv":
            o = min((x for x in range(len(val)) if val[x] is None),
                    key=lambda x: (lst[x] - est[x], est[x]))
        else:
            o = next(x for x in self.static if val[x] is None)
        v = est[o]
        while v <= lst[o]:                         # value ordering: ascending
            ok, jump = self._consistent(o, v, val)
            if not ok:
                v = jump if jump is not None and jump > v else v + 1
                continue
            val[o] = v
            if self.prop == "fc":
                ne, nl = list(est), list(lst)
                ne[o] = nl[o] = v
                if self._propagate(ne, nl, val):
                    r = self._bt(val, ne, nl, depth + 1)
                    if r is not None:
                        return r
            else:
                r = self._bt(val, est, lst, depth + 1)
                if r is not None:
                    return r
            val[o] = None
            v += 1
        return None

    def _propagate(self, est, lst, val):
        """Bounds propagation to a fixpoint; False on a domain wipe-out."""
        dur, jp, jn = self.dur, self.jprev, self.jnext
        changed = True
        while changed:
            changed = False
            for o in self.static:                 # forward: heads
                p = jp[o]
                if p >= 0 and est[p] + dur[p] > est[o]:
                    est[o] = est[p] + dur[p]
                    changed = True
            for o in reversed(self.static):       # backward: latest starts
                q = jn[o]
                if q >= 0 and lst[q] - dur[o] < lst[o]:
                    lst[o] = lst[q] - dur[o]
                    changed = True
            # machine constraints against *assigned* operations
            for ops in self.on_machine:
                fixed = [(val[x], val[x] + dur[x]) for x in ops if val[x] is not None]
                for x in ops:
                    if val[x] is not None:
                        continue
                    d = dur[x]
                    for a, b in fixed:
                        if est[x] < b and est[x] + d > a:   # earliest start collides
                            est[x] = b
                            changed = True
                        if lst[x] < b and lst[x] + d > a:   # latest start collides
                            lst[x] = a - d
                            changed = True
                    if est[x] > lst[x]:
                        return False
            if any(e > l for e, l in zip(est, lst)):
                return False
        return True
