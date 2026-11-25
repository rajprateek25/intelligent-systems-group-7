<!-- Index file for this part. The code itself lives in src/jssp and experiments/; nothing was moved so all commands keep working. -->

# Part 4 – Single Solution-Based Metaheuristics

## What the assignment asks

- Simulated annealing and tabu search: neighbourhood, acceptance criterion, cooling/control schedule.
- Configurable hyperparameters (cooling rate, initial acceptance, tabu tenure) and multiple runs.
- Iteration-wise objective logging and statistics (10 seeds, min/max/mean/variance).

## Where it is implemented

- `src/jssp/algorithms/local_search.py` – simulated_annealing, tabu_search

## Try it (from `src/`)

```bash
cd src
python -m jssp solve ft10 --algo simulated_annealing -p max_evals=60000 --seed 0 --plot sa_ft10.png
python -m jssp solve ft10 --algo tabu_search -p max_evals=60000 -p max_iter=10000000 -p init="'SPT'" --seed 0   # expect 957
```

## Reproduce the report numbers (from the project root)

```bash
python experiments/part4_metaheuristics.py            # full run, about 7 minutes on 4 cores
python experiments/part4_metaheuristics.py --analyse  # only rebuild tables/figures from stored results
```

## Outputs

- Raw results: `results/part4.{csv,json}, results/part4_metaheuristics.log`
- Figures and tables: `report/figures/p4_*.pdf, report/tables/p4_*.tex`
- Report: Section 8 (design decisions, results and the answers to the research questions)
