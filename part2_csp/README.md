# Part 2 – Constraint Satisfaction Scheduling

## The task (assignment sheet, Section 2)

1. **CSP formulation:** each operation is a variable whose domain is its possible start times;
   precedence constraints inside a job; resource constraints (no overlap on a machine); an objective.
2. **Solver:** implement a CSP solver (backtracking, forward checking or constraint propagation) with
   configurable search strategies (variable / value ordering).
3. **Integration:** reuse the JSON format, the schedule visualisation and the objective evaluation.

**Research questions:** how the CSP formulation differs from the heuristic one; quality and effort
compared to the heuristics; how problem size affects feasibility and runtime.

## Lecture background

- **VL 4 – Scheduling with Constraints:** variables, domains, constraints, backtracking search,
  variable ordering (MRV), forward checking and propagation. Our `csp_textbook` solver is this
  algorithm applied literally.

## How we implemented it

| File | What it does |
|---|---|
| `csp.py` | `csp_textbook` (backtracking over start times, MRV or static order, forward checking) and `csp_bnb` (branch & bound over active schedules) |
| `experiment.py` | propagation × value ordering on small instances, textbook vs. B&B on ft06, anytime runs on larger instances |
| `test_part2.py` | the B&B proves the ft06 optimum; the textbook solver returns a feasible schedule |

**Formulation.** Variables `s_o` with interval domains `[est_o, lst_o]` (bounds consistency), precedence
`s_o + p_o <= s_next(o)`, resource `s_a + p_a <= s_b OR s_b + p_b <= s_a`, and a deadline
`s_o + p_o <= D`. Minimisation = solve again with `D = best makespan - 1` until infeasible; the last
solution is then proven optimal.

**Key decision – use problem knowledge.** `csp_bnb` keeps the same model but only branches on the
Giffler–Thompson conflict set (at least one optimal schedule is active, so the search stays complete).
Configurable: value order `lex | SPT | MWKR | minslack` and propagation `none | fc | full`
(full adds a one-machine lower bound for every machine, vectorised).

## How to test it

All commands are run from the project root (`IS_Group7/`) with the environment active
(`conda activate is-jssp-group7`). See the main [README](../README.md) for the setup.

```bash
python -m pytest -q part2_csp                          # 2 tests, about 6 s
python -m jssp solve ft06 --algo csp_bnb -p time_limit=30
python -m jssp solve ft06 --algo csp_textbook -p time_limit=30
python -m jssp solve ft10 --algo csp_bnb -p time_limit=60
```

Expected:
- `csp_bnb` on ft06: makespan **55**, `optimal: True`, **252 nodes**, about 0.02 s.
- `csp_textbook` on ft06: finds 55 but cannot prove it; it stops at the 30 s time limit (`optimal: False`).
- `csp_bnb` on ft10: stops at the time limit around 1040–1050 (the exact value depends on the
  speed of your machine; the report's 120 s run gives 1041). The optimum is 930.

Other options: `-p propagation="'fc'"`, `-p value_order="'SPT'"`, `--gantt ft06_opt.png`.

Reproduce all Part 2 numbers (time-limited, so the node counts depend on the machine):

```bash
python part2_csp/experiment.py             # about 25 min on 4 cores
python part2_csp/experiment.py --analyse
```

## Results (report Section 6)

- On ft06 the textbook solver needs 1.9 million nodes and still cannot prove the optimum in 60 s;
  the active-schedule B&B proves it in **252 nodes / 0.01 s** – four orders of magnitude less with the same model.
- On 10×10 instances the CSP improves the heuristic start (ft10: 1074 → 1041) but keeps a 4–12 % gap after 120 s.
- Raw results: `results/part2.*`; figures `report/figures/p2_*.pdf`; tables `report/tables/p2_*.tex`.
