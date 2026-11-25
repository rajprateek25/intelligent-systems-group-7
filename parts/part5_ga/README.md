<!-- Index file for this part. The code itself lives in src/jssp and experiments/; nothing was moved so all commands keep working. -->

# Part 5 – Population-Based Metaheuristics (Genetic Algorithm)

## What the assignment asks

- Modular GA: encoding, initialisation (random / heuristic-seeded), fitness evaluation.
- Several crossover (POX, PPX, GOX) and mutation (swap, insert, inversion) operators, configurable rates, elitism/replacement.
- Convergence curves, population diversity, comparison with the best single-solution metaheuristic.

## Where it is implemented

- `src/jssp/algorithms/ga.py` – genetic_algorithm

## Try it (from `src/`)

```bash
cd src
python -m jssp solve ft10 --algo genetic_algorithm -p max_evals=60000 -p crossover="'PPX'" --seed 3 --plot ga_ft10.png
```

## Reproduce the report numbers (from the project root)

```bash
python experiments/part5_ga.py            # full run, about 10 minutes on 4 cores
python experiments/part5_ga.py --analyse  # only rebuild tables/figures from stored results
```

## Outputs

- Raw results: `results/part5.{csv,json}, results/part5_ga.log`
- Figures and tables: `report/figures/p5_*.pdf, report/tables/p5_*.tex`
- Report: Section 9 (design decisions, results and the answers to the research questions)
