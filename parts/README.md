# Assignment parts at a glance

One folder per part of the assignment sheet. Each README says what the part asks for,
which files implement it, how to try it, how to reproduce the report numbers and where
the results end up. The code is shared between parts (for example, the GA of Part 5 is
reused by Part 6), so it stays in `src/jssp/` and is only referenced from here.

| Part | Folder | Code | Experiment script | Report section |
|---|---|---|---|---|
| 1 Simple heuristics | [part1_heuristics](part1_heuristics/) | `algorithms/dispatching.py` + core modules | `experiments/part1_heuristics.py` | 5 |
| 2 CSP | [part2_csp](part2_csp/) | `algorithms/csp.py` | `experiments/part2_csp.py` | 6 |
| 3 Improvement heuristics | [part3_local_search](part3_local_search/) | `algorithms/neighborhoods.py`, `local_search.py` | `experiments/part3_local_search.py` | 7 |
| 4 Single-solution metaheuristics | [part4_metaheuristics](part4_metaheuristics/) | `algorithms/local_search.py` | `experiments/part4_metaheuristics.py` | 8 |
| 5 Genetic algorithm | [part5_ga](part5_ga/) | `algorithms/ga.py` | `experiments/part5_ga.py` | 9 |
| 6 Memetic algorithm (optional) | [part6_memetic](part6_memetic/) | `algorithms/ga.py` | `experiments/part6_memetic.py` | 10 |

The general aspects the sheet requires (design, architecture, evaluation setup,
benchmarks, discussion) are in report Sections 2, 3, 4 and 11.
