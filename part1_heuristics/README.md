# Part 1 – Introduction to Scheduling and Simple Heuristics

## The task (assignment sheet, Section 1)

1. **Data import and representation.** Load and parse the JSON benchmark files and model
   resources (machines), jobs (ordered operations) and operations (processing time, machine).
2. **System architecture.** A modular design that allows (a) plug-and-play use of different
   algorithms, (b) loading and solving any instance from JSON, (c) central evaluation of solution
   quality and (d) visualisation of schedules.
3. **Simple constructive heuristics,** at least FIFO and SPT (the research questions also name EDD).

Hard constraints: every job is scheduled, a machine processes one operation at a time, and the
operation order inside a job is kept. Objectives named in the sheet: makespan, tardiness, idle time.

**Research questions:** influence of the heuristics on quality and machine utilisation; how runtime
scales with jobs and machines; which design principles support extensibility; trends across small,
medium and large instances; whether the heuristics produce structurally different schedules.

## Lecture background

- **VL 2 – Scheduling Problems:** definitions, modelling of scheduling problems, objectives.
- **VL 3 – Scheduling with Heuristics:** the problem space as an AND/OR tree, priority rules, and the
  order-based (ISIS-style) and time-based decompositions that we implemented as schedule generation schemes.

## How we implemented it

| File | What it does |
|---|---|
| `../jssp/instance.py` | JSON loader; flat numpy arrays (machine, duration per operation); due dates; lower bound; best-known values |
| `../jssp/schedule.py` | the central feasibility check (all three hard constraints) and every objective value |
| `../jssp/core.py` | `Solver` base class + `@register` registry + `make_solver()` (plug-and-play) |
| `../jssp/viz.py` | Gantt charts and convergence plots |
| `dispatching.py` | the `dispatch` solver: 6 priority rules × 3 schedule generation schemes |
| `experiment.py` | runs every rule × scheme on all 82 instances and produces the Part 1 tables and figures |
| `test_part1.py` | tests (feasibility of all 18 combinations, a known value) |

**Key decision – rule and scheme are separate.** A dispatching heuristic answers two questions:
*which* operation is preferred (the rule: FIFO, SPT, LPT, EDD, MWKR, RANDOM) and *among which*
operations it may choose (the scheme: order-based, non-delay, active/Giffler–Thompson). We implemented
both independently, so 6 rules and 3 schemes are 9 small components instead of 18 heuristics.

```
S <- first operation of every job
while S not empty:
    est(o) <- max(job ready, machine ready) for all o in S       (vectorised)
    C <- conflict set (non-delay: earliest start; active: Giffler-Thompson rule)
    pick o in C with the smallest rule key; schedule it at est(o)
    replace o in S by its job successor
```

Due dates (needed for EDD and tardiness) are not in the benchmark files; the assumption we made is
explained in report Section 2.2.

## How to test it

All commands are run from the project root (`IS_Group7/`) with the environment active
(`conda activate is-jssp-group7`). See the main [README](../README.md) for the setup.

```bash
python -m pytest -q part1_heuristics                      # 19 tests, about 1 s
python -m jssp solve ft06 --algo dispatch -p rule=MWKR -p scheme=nondelay --gantt ft06_mwkr.png
python -m jssp solve ft06 --algo dispatch -p rule=SPT  -p scheme=nondelay
python -m jssp solve ft10 --algo dispatch -p rule=SPT  -p scheme=nondelay
python -m jssp solve abz7 --algo dispatch -p rule=MWKR -p scheme=nondelay
```

Expected makespans: **61**, **88**, **1074** and **769** (each in a few milliseconds). Open
`ft06_mwkr.png` and check by eye that no two bars overlap on a machine and each job's operations
follow its route.

Reproduce all Part 1 numbers of the report:

```bash
python part1_heuristics/experiment.py             # about 10 s; rewrites results/, figures and tables
python part1_heuristics/experiment.py --analyse   # only rebuild tables/figures from the stored results
```

## Results (report Section 5)

- The scheme matters as much as the rule: non-delay beats active for every rule except FIFO
  (SPT: 22.7 % vs 57.1 % mean gap to the best-known solution over 82 instances).
- For the makespan MWKR is the best rule (mean gap 18.8 %), followed by SPT (22.7 %). For tardiness EDD is best.
- Runtime grows practically linearly with the number of operations (at most about 10 ms).
- Raw results: `results/part1.csv` / `.json`; figures `report/figures/p1_*.pdf`; tables `report/tables/p1_*.tex`.
