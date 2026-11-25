# Part 5 – Population-Based Metaheuristics (Genetic Algorithm)

## The task (assignment sheet, Section 5)

- Implement a genetic algorithm with modular components: representation / encoding, initialisation
  (random or heuristic seeding), fitness evaluation.
- Implement and compare different crossover and mutation operators; configurable probabilities;
  optional elitism and replacement strategies.
- Plot convergence (best fitness vs. generations), measure population diversity, and compare with the
  best single-solution metaheuristic.

**Research questions:** operators; population size; crossover / mutation probabilities; selection
(tournament vs. roulette); mechanisms against premature convergence; GA vs. SA/TS; scaling with size;
number of fitness evaluations vs. quality and size.

## Lecture background

- **VL 6 – Scheduling using Evolutionary Algorithms:** encodings for scheduling, crossover and mutation,
  selection, the problem of invalid offspring. The lecture's machine-oriented recombination is close to POX.

## How we implemented it

| File | What it does |
|---|---|
| `genetic_algorithm.py` | operators (POX, PPX, GOX; swap, insert, inversion) and the `genetic_algorithm` solver |
| `../jssp/representation.py` | decoders (semi-active, active) and conversions between representations |
| `experiment.py` | operator, rate, population, selection and diversity studies on ft10; GA vs. SA/TS; scaling |
| `test_part5.py` | operators keep the gene multiset (no repair needed); GA returns feasible schedules |

**Key decisions.** Operation-based permutation with repetition: every chromosome is a feasible schedule,
so no repair or penalty is ever needed. The *active* decoder (gap filling) was the single most important
choice (55 makespan units better than semi-active). 10 % of the initial population is seeded from the
Part 1 rules. Diversity is logged per generation (fitness std, distinct genotypes, Hamming distance).

Configurable: `pop_size`, `init` (`random` / `seeded`), `decoder` (`active` / `semi_active`),
`selection` (`tournament` with `tournament_k`, or `roulette`), `crossover`, `p_crossover`, `mutation`,
`p_mutation`, `elitism`, `replacement` (`generational` / `plus`), `dedup`, `max_evals`.

## How to test it

All commands are run from the project root (`IS_Group7/`) with the environment active
(`conda activate is-jssp-group7`). See the main [README](../README.md) for the setup.

```bash
python -m pytest -q part5_genetic_algorithm           # 4 tests, about 1 s
python -m jssp solve ft10 --algo genetic_algorithm -p max_evals=60000 -p generations=1000000 --seed 0 --plot ga_ft10.png
python -m jssp solve ft06 --algo genetic_algorithm -p max_evals=20000 --seed 0
```

Expected: **947** on ft10 (identical to seed 0 of `main/GA` in `results/part5.csv`, about 6 s) and **55** on ft06.

Reproduce all Part 5 numbers:

```bash
python part5_genetic_algorithm/experiment.py            # about 10 min on 4 cores
python part5_genetic_algorithm/experiment.py --analyse
```

## Results (report Section 9)

- POX is the best crossover (964–968 on ft10); the mutation type matters much less.
- At a fixed budget, larger populations were better (P = 400: mean 957.7); P = 20 converges prematurely.
- GA vs. single-solution methods at equal evaluations: better than SA, worse than TS on ft10 (967.3 vs. 958.8)
  and abz7 (710.3 vs. 683.4), but its best ft10 run (940) beats every TS run – the motivation for Part 6.
- Raw results: `results/part5.*`; figures `report/figures/p5_*.pdf`; tables `report/tables/p5_*.tex`.
