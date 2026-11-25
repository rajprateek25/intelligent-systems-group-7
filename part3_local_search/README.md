# Part 3 – Improvement Heuristics

## The task (assignment sheet, Section 3)

Combine constructive heuristics with improvement heuristics:
1. **Neighbourhoods** such as swapping adjacent operations, reordering, insert moves.
2. **Local search:** hill climbing / iterative improvement with configurable stopping criteria
   (no-improvement threshold, maximum iterations).
3. **Hybridisation:** start from a Part 1 heuristic and visualise convergence (quality vs. iterations).

**Research questions:** influence of the neighbourhood; stopping criteria and acceptance (strict vs.
sideways moves); influence of the start solution (EDD vs. SPT); typical convergence patterns.

## Lecture background

- **VL 5 – Scheduling using iterative improvement:** neighbourhood operators (exchange, shift),
  the consistency check when applying an operator, hill climbing.

## How we implemented it

| File | What it does |
|---|---|
| `neighborhoods.py` | five neighbourhoods: blind `adj`, `swap`, `insert`; critical-path `N1`, `N5` |
| `hill_climbing.py` | the `hill_climbing` solver, plus what Part 4 reuses: start solutions and stopping criteria |
| `../jssp/representation.py` | longest-path evaluator on machine sequences (makespan + critical path) |
| `experiment.py` | neighbourhood × start heuristic, acceptance and stopping criteria, best vs. first improvement |
| `test_part3.py` | hill climbing never worsens the start; N1 from FIFO reaches the ft06 optimum |

**Key decision – use the critical path.** Blind moves (`swap`, `insert`) can create cycles and must be
checked; many of them are infeasible or irrelevant. `N1` swaps adjacent operations in a critical block,
`N5` only at the block borders: a move off the critical path cannot shorten it, and these swaps never
create a cycle.

Configurable: `neighborhood`, `init` (any Part 1 rule or `random`), `strategy` (`best` / `first`),
`accept_equal` (sideways moves), `max_iter`, `max_evals`, `patience`, `time_limit`.

## How to test it

All commands are run from the project root (`IS_Group7/`) with the environment active
(`conda activate is-jssp-group7`). See the main [README](../README.md) for the setup.

```bash
python -m pytest -q part3_local_search                 # 6 tests, about 1 s
python -m jssp solve ft06 --algo hill_climbing -p neighborhood="'N1'" -p init="'FIFO'"
python -m jssp solve ft10 --algo hill_climbing -p neighborhood="'N1'" -p init="'SPT'" --plot hc_ft10.png
```

Expected: **55** on ft06 (the optimum, in 36 evaluations) and **1017** on ft10 (start: SPT = 1074,
stops in a local optimum after 43 evaluations). `hc_ft10.png` shows the convergence curve.

Reproduce all Part 3 numbers:

```bash
python part3_local_search/experiment.py            # about 2 min on 4 cores
python part3_local_search/experiment.py --analyse
```

## Results (report Section 7)

- N1/N5 reach equal or better local optima than the blind neighbourhoods with 10–100× fewer evaluations;
  `swap`/`insert` waste 22–63 % of their evaluations on infeasible moves.
- The start solution dominates: SPT instead of EDD improves the final makespan by about 10 % on ft10.
- All curves: fast early improvement, then a local optimum 9–23 % above the optimum – the motivation for Part 4.
- Raw results: `results/part3.*`; figures `report/figures/p3_*.pdf`; tables `report/tables/p3_*.tex`.
