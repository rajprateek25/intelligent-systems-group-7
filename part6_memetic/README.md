# Part 6 (optional) – Hybrid Metaheuristic: Memetic Algorithm

## The task (assignment sheet, Section 6)

Choose one extension, e.g. swarm intelligence, robust optimisation, online scheduling, multi-objective
optimisation, **hybrid metaheuristics (e.g. memetic algorithm)**, enhanced evolutionary techniques,
multi-site or decentralised scheduling. The documentation should define the extension and its motivation,
explain the model and findings, compare it visually and quantitatively with the baselines, and discuss
scalability, robustness and future extensions.

**We chose hybrid metaheuristics:** a memetic algorithm = the GA of Part 5 + the tabu search of Part 4.

## Lecture background

- **VL 6 – Evolutionary Algorithms** (the GA) and **VL 5 – iterative improvement / metaheuristics** (the tabu search).

## How we implemented it

| File | What it does |
|---|---|
| `memetic.py` | the `memetic` solver: subclass of the Part 5 GA that improves children with the Part 4 tabu search |
| `experiment.py` | memetic vs. GA vs. TS at equal budget (10 runs); study of `p_ls` × `ls_iter` |
| `test_part6.py` | the memetic algorithm finds the ft06 optimum |

**Motivation.** Part 4 and 5 left two complementary methods: TS refines precisely along one trajectory,
the GA samples widely but refines poorly.

**Design.** GA with P = 30; each child is improved by tabu search with probability `p_ls` (default 0.3)
for `ls_iter` iterations (default 100). The improved schedule is written back into the chromosome
(Lamarckian learning). Tabu-search evaluations count towards the same budget, so the comparison is fair.

## How to test it

All commands are run from the project root (`IS_Group7/`) with the environment active
(`conda activate is-jssp-group7`). See the main [README](../README.md) for the setup.

```bash
python -m pytest -q part6_memetic                     # 1 test, about 1 s
python -m jssp solve ft10 --algo memetic -p max_evals=60000 -p generations=1000000 --seed 0 --plot ma_ft10.png
python -m jssp solve ft06 --algo memetic -p max_evals=20000 --seed 0
```

Expected: **940** on ft10 (identical to seed 0 of `main/MA` in `results/part6.csv`, about 4 s) and **55** on ft06.

Reproduce all Part 6 numbers:

```bash
python part6_memetic/experiment.py            # about 3 min on 4 cores
python part6_memetic/experiment.py --analyse
```

## Results (report Section 10, 10 runs each)

| Instance | GA mean | TS mean | Memetic mean |
|---|---|---|---|
| ft06 | 55.0 | 55.0 | 55.0 |
| ft10 | 967.3 | 958.8 | **954.7** |
| abz7 | 710.3 | **683.4** | 700.1 |

- On ft10 the memetic algorithm beats both components; with `p_ls = 0.1` it reaches a mean of 941.0
  (1.2 % above the optimum), the best ft10 result of the whole study.
- On abz7 TS alone is better: with 300 operations one improvement costs thousands of evaluations, so
  the population gets only a few dozen generations within the budget.
- Raw results: `results/part6.*`; figures `report/figures/p6_*.pdf`; tables `report/tables/p6_*.tex`.
