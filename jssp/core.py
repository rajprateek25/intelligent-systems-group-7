# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Plug-and-play solver framework (assignment Part 1, task 2a).

Patterns used (report Sec. 3.1):

* **Strategy** - every algorithm is a ``Solver`` with the same interface
  ``solve(instance) -> Result``.  Callers never need to know which algorithm
  they run.
* **Registry / factory** - ``@register("name")`` makes a solver available to
  the command line and the experiment scripts by name, so adding a new
  algorithm does not require touching any existing file (open/closed).
* **Observer (light)** - solvers append (evaluations, time, best value) to
  ``Result.history``; plotting and statistics read this log afterwards
  instead of being wired into the algorithms.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from .instance import Instance
from .schedule import Schedule, check_feasible, evaluate

REGISTRY: dict[str, type] = {}


def register(name: str):
    def deco(cls):
        REGISTRY[name] = cls
        cls.registry_name = name
        return cls
    return deco


def make_solver(name: str, **params):
    if name not in REGISTRY:
        raise KeyError(f"unknown algorithm {name!r}; known: {sorted(REGISTRY)}")
    return REGISTRY[name](**params)


@dataclass
class Result:
    algorithm: str
    instance: str
    schedule: Schedule
    runtime: float
    params: dict = field(default_factory=dict)
    # convergence log: rows (iteration, evaluations, seconds, current, best)
    history: list = field(default_factory=list)
    extra: dict = field(default_factory=dict)

    @property
    def metrics(self) -> dict:
        return evaluate(self.schedule)

    @property
    def makespan(self) -> int:
        return self.schedule.makespan

    def history_array(self) -> np.ndarray:
        return np.asarray(self.history, dtype=float) if self.history else np.zeros((0, 5))


class Solver:
    """Base class.  Sub-classes implement ``_solve`` and fill ``self.history``."""

    registry_name = "base"

    def __init__(self, seed: int | None = None, **params):
        self.seed = seed
        self.params = params
        self.rng = np.random.default_rng(seed)
        self.history: list = []
        self.extra: dict = {}

    def log(self, it, evals, current, best):
        self.history.append((it, evals, time.perf_counter() - self._t0, current, best))

    def solve(self, inst: Instance) -> Result:
        self.history, self.extra = [], {}
        self._t0 = time.perf_counter()
        sched = self._solve(inst)
        rt = time.perf_counter() - self._t0
        errs = check_feasible(sched)
        if errs:  # every algorithm is checked by the same central routine
            raise RuntimeError(f"{self.registry_name} produced infeasible schedule: {errs[:3]}")
        return Result(self.registry_name, inst.name, sched, rt,
                      dict(self.params, seed=self.seed), self.history, self.extra)

    def _solve(self, inst: Instance) -> Schedule:  # pragma: no cover
        raise NotImplementedError
