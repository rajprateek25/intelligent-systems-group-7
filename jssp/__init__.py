# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""JSSP toolkit of Group 7 (Intelligent Systems, WiSe 2026/27)."""
from .instance import Instance, load_instance, find_instance, list_instances, BKS  # noqa: F401
from .schedule import Schedule, evaluate, check_feasible  # noqa: F401
from .core import make_solver, REGISTRY, Result  # noqa: F401
from . import algorithms  # noqa: F401  (registers all solvers)
