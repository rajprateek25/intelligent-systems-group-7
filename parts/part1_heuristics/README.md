<!-- Index file for this part. The code itself lives in src/jssp and experiments/; nothing was moved so all commands keep working. -->

# Part 1 – Introduction to Scheduling and Simple Heuristics

## What the assignment asks

- Load and parse the JSON benchmark files; model resources, jobs and operations.
- Modular architecture: plug-and-play algorithms, loading any instance, central solution evaluation, schedule visualisation.
- Constructive heuristics (FIFO, SPT, plus EDD, LPT, MWKR, RANDOM).

## Where it is implemented

- `src/jssp/instance.py` – JSON loader, numpy model, due dates, best-known values
- `src/jssp/schedule.py` – central feasibility check and all objective functions
- `src/jssp/core.py` – Solver base class and registry (plug-and-play)
- `src/jssp/viz.py` – Gantt charts and convergence plots
- `src/jssp/algorithms/dispatching.py` – the dispatching rules × three schedule generation schemes (order / non-delay / active)

## Try it (from `src/`)

```bash
cd src
python -m jssp solve ft06 --algo dispatch -p rule=SPT -p scheme=nondelay --gantt ft06_spt.png
python -m jssp solve ft10 --algo dispatch -p rule=MWKR -p scheme=active
```

## Reproduce the report numbers (from the project root)

```bash
python experiments/part1_heuristics.py            # full run, about 10 seconds
python experiments/part1_heuristics.py --analyse  # only rebuild tables/figures from stored results
```

## Outputs

- Raw results: `results/part1.{csv,json}`
- Figures and tables: `report/figures/p1_*.pdf, report/tables/p1_*.tex`
- Report: Section 5 (design decisions, results and the answers to the research questions)
