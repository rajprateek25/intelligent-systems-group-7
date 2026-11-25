# Part 4 – Single Solution-Based Metaheuristics

## The task (assignment sheet, Section 4)

- Implement a single-solution metaheuristic (e.g. simulated annealing, great deluge, tabu search)
  with neighbourhood generation, acceptance criterion and cooling / control schedule.
- Flexible hyperparameters (temperature decay, tabu list size) and multiple runs for statistics.
- Record the objective per iteration and log performance for statistical analysis.

**Research questions:** influence of hyperparameters; balance of exploration and exploitation;
consistency over independent runs; comparison with plain local search on small, medium and large instances.

## Lecture background

- **VL 5 – Scheduling using iterative improvement (Verbesserungsverfahren, Metaheuristiken):**
  accepting worse solutions (simulated annealing) and using memory (tabu search) to leave local optima.

## How we implemented it

We implemented **both** simulated annealing and tabu search; both reuse the neighbourhoods, start
solutions and stopping criteria of Part 3 (`../part3_local_search/`).

| File | What it does |
|---|---|
| `simulated_annealing.py` | Metropolis acceptance; T0 calibrated per instance; geometric, linear or Lundy–Mees cooling; optional reheating |
| `tabu_search.py` | best admissible move in N5 (or N1); tabu list of move attributes; fixed or random tenure; aspiration |
| `experiment.py` | SA vs. TS vs. hill climbing (10 runs, equal evaluation budget) and the parameter studies |
| `test_part4.py` | SA returns a feasible schedule; TS finds the ft06 optimum |

**Key decisions.** T0 is set so that an average worsening move is accepted with probability `p0`
(a fixed T0 would mean different things on different instances). The tabu list stores move attributes,
not whole schedules. All metaheuristics stop on the same budget of objective evaluations
(ft06 20k, ft10 60k, abz7 120k), so they are compared fairly.

## How to test it

All commands are run from the project root (`IS_Group7/`) with the environment active
(`conda activate is-jssp-group7`). See the main [README](../README.md) for the setup.

```bash
python -m pytest -q part4_metaheuristics              # 2 tests, about 1 s
python -m jssp solve ft10 --algo simulated_annealing -p max_evals=60000 -p max_iter=60000 -p init="'SPT'" --seed 0 --plot sa_ft10.png
python -m jssp solve ft10 --algo tabu_search -p max_evals=60000 -p max_iter=10000000 -p init="'SPT'" --seed 0 --plot ts_ft10.png
python -m jssp solve ft06 --algo tabu_search -p max_evals=20000 --seed 0
```

Expected: SA **1008**, TS **957** (both identical to seed 0 in `results/part4.csv`, a few seconds each)
and TS **55** on ft06. Every stored run uses seeds 0–9 and can be reproduced the same way.

Reproduce all Part 4 numbers:

```bash
python part4_metaheuristics/experiment.py            # about 7 min on 4 cores
python part4_metaheuristics/experiment.py --analyse
```

## Results (report Section 8, 10 runs each)

| Instance | Hill climbing | SA mean | TS mean | Best known |
|---|---|---|---|---|
| ft06 | 72.0 | 58.2 | **55.0** | 55 |
| ft10 | 1017.0 | 979.3 | **958.8** | 930 |
| abz7 | 809.0 | 730.7 | **683.4** | 656 |

- TS is the best single-solution method and much more stable (variance on ft10: 36 vs. 488 for SA).
- SA freezes early with the default schedule; geometric cooling with reheating was its best variant (955.4).
- Tabu tenure ≤ 3 cycles; 6–10 works; a random tenure in [8, 14] halves the standard deviation.
- Raw results: `results/part4.*`; figures `report/figures/p4_*.pdf`; tables `report/tables/p4_*.tex`.
