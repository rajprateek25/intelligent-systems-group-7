# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Central solution evaluation (assignment Part 1, task 2c).

Every algorithm, no matter how it represents solutions internally, finally
hands back a ``Schedule`` = one start time per operation.  All objective
values and the feasibility check are computed *here* and nowhere else, so
the numbers in all tables of the report are comparable by construction.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .instance import Instance


@dataclass
class Schedule:
    inst: Instance
    start: np.ndarray  # start[o] for every operation id

    @property
    def end(self) -> np.ndarray:
        return self.start + self.inst.dur

    @property
    def makespan(self) -> int:
        return int(self.end.max())

    def job_completion(self) -> np.ndarray:
        # last op of each job is at job_first[j+1]-1
        return self.end[self.inst.job_first[1:] - 1]

    def machine_sequences(self) -> list[np.ndarray]:
        """Order of operations on every machine (sorted by start time)."""
        seqs = []
        for k in range(self.inst.n_machines):
            ops = np.flatnonzero(self.inst.machine == k)
            seqs.append(ops[np.argsort(self.start[ops], kind="stable")])
        return seqs


# ---------------------------------------------------------------------------
def check_feasible(s: Schedule) -> list[str]:
    """Return a list of violated hard constraints (empty list == feasible)."""
    inst, st, en = s.inst, s.start, s.end
    errors = []
    if (st < 0).any():
        errors.append("negative start time")
    # (3) precedence inside jobs: vectorised over all consecutive pairs
    nxt = inst.next_in_job
    has = nxt >= 0
    bad = np.flatnonzero(has & (st[np.where(has, nxt, 0)] < en))
    for o in bad[:5]:
        errors.append(f"precedence violated after op {o} (job {inst.job_of[o]})")
    # (2) capacity: sort ops of each machine by start, neighbours must not overlap
    for seq in s.machine_sequences():
        ov = np.flatnonzero(st[seq[1:]] < en[seq[:-1]])
        for i in ov[:5]:
            errors.append(f"overlap on machine {inst.machine[seq[i]]}: ops {seq[i]} and {seq[i+1]}")
    # (1) every job scheduled: guaranteed by construction (one start per op)
    if st.shape[0] != inst.n_ops:
        errors.append("not all operations scheduled")
    return errors


def evaluate(s: Schedule) -> dict:
    """All objective values / KPIs used in the report."""
    inst = s.inst
    cmax = s.makespan
    comp = s.job_completion()
    due = inst.due if inst.due is not None else np.full(inst.n_jobs, cmax)
    tard = np.maximum(0, comp - due)
    busy = inst.machine_work                       # processing time per machine
    idle = cmax - busy                             # idle inside [0, Cmax]
    return {
        "makespan": cmax,
        "total_tardiness": int(tard.sum()),
        "max_tardiness": int(tard.max()),
        "n_tardy": int((tard > 0).sum()),
        "mean_flow_time": float(comp.mean()),
        "total_idle": int(idle.sum()),
        "utilisation": float(busy.sum() / (cmax * inst.n_machines)),
        # utilisation of the bottleneck machine and the spread between machines
        "util_max": float(busy.max() / cmax),
        "util_min": float(busy.min() / cmax),
        "gap_to_lb": float(cmax / inst.lower_bound - 1.0),
    }


def idle_profile(s: Schedule) -> np.ndarray:
    """Idle time of each machine *before its last operation* (internal gaps).

    Unlike ``total_idle`` this ignores the idle tail after a machine has
    finished, so it shows where a heuristic leaves holes in the schedule.
    """
    gaps = np.zeros(s.inst.n_machines, dtype=int)
    for k, seq in enumerate(s.machine_sequences()):
        gaps[k] = int((s.start[seq[1:]] - s.end[seq[:-1]]).sum() + s.start[seq[0]])
    return gaps
