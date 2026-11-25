<!-- Index file for this part. The code itself lives in src/jssp and experiments/; nothing was moved so all commands keep working. -->

# Part 6 (optional) – Hybrid Metaheuristic: Memetic Algorithm

## What the assignment asks

- Chosen extension: hybrid metaheuristics (GA + tabu search, Lamarckian learning).
- Motivation, model, findings, comparison with the baselines at equal evaluation budget.

## Where it is implemented

- `src/jssp/algorithms/ga.py` – memetic (reuses the GA and the tabu search of Part 4)

## Try it (from `src/`)

```bash
cd src
python -m jssp solve abz7 --algo memetic -p max_evals=120000 --seed 0 --gantt abz7.png
```

## Reproduce the report numbers (from the project root)

```bash
python experiments/part6_memetic.py            # full run, about 3 minutes on 4 cores
python experiments/part6_memetic.py --analyse  # only rebuild tables/figures from stored results
```

## Outputs

- Raw results: `results/part6.{csv,json}, results/part6_memetic.log`
- Figures and tables: `report/figures/p6_*.pdf, report/tables/p6_*.tex`
- Report: Section 10 (design decisions, results and the answers to the research questions)
