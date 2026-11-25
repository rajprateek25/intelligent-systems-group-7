# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Registers every solver: one import per assignment part.

The solvers live in the part folders (part1_heuristics/ ... part6_memetic/) next to
their experiments and tests; this file is the only place that lists them.
The project root must be on the Python path (it is when you run from the root).
"""
import part1_heuristics.dispatching  # noqa: F401  Part 1: dispatching rules
import part2_csp.csp  # noqa: F401  Part 2: CSP solvers
import part3_local_search.hill_climbing  # noqa: F401  Part 3: hill climbing
import part4_metaheuristics.simulated_annealing  # noqa: F401  Part 4: SA
import part4_metaheuristics.tabu_search  # noqa: F401  Part 4: TS
import part5_genetic_algorithm.genetic_algorithm  # noqa: F401  Part 5: GA
import part6_memetic.memetic  # noqa: F401  Part 6: memetic algorithm
