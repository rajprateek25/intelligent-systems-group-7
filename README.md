# Intelligent Systems – Portfolio, Group 7

Job shop scheduling with dispatching rules, constraint satisfaction, local search,
simulated annealing, tabu search, a genetic algorithm and a memetic algorithm.

Group 7: Khushil Naishadh Dave, Jithu Kennedy, Shanmukh Pilla, Prateek Raj

> **Use of generative AI:** large parts of the code, the experiment scripts, the first draft of
> the report and the slides were produced with the help of a generative AI tool (Claude, Anthropic).
> See `report/sections/12_ai_statement.tex` (Section "Use of generative AI" in the report).
> Files drafted with AI carry an `[AI-assisted]` note in their header.

## Folder structure

```
data/                 the 82 benchmark instances (course JSON format)
src/jssp/             the Python package
  instance.py         JSON loader, flat numpy model, due dates, best-known values
  schedule.py         central feasibility check and all objective functions
  representation.py   longest-path evaluator, permutation decoders, conversions
  core.py             Solver base class, registry (plug-and-play), Result/history
  viz.py              Gantt charts and convergence plots
  algorithms/
    dispatching.py    Part 1: FIFO, SPT, LPT, EDD, MWKR, RANDOM x order/non-delay/active
    csp.py            Part 2: CSP branch & bound and textbook backtracking
    neighborhoods.py  Part 3: adj, swap, insert, N1, N5
    local_search.py   Parts 3+4: hill climbing, simulated annealing, tabu search
    ga.py             Parts 5+6: genetic algorithm, memetic algorithm
experiments/          one script per part; writes results/, report/figures, report/tables
results/              raw results of every run (JSON + CSV)
report/               LaTeX sources and the compiled report (Report_Group7_JSSP.pdf)
presentation/         interim presentation (Parts 1 and 2)
tests/                pytest sanity tests
parts/                one README per assignment part (index into the code, results and report)
```

## Setup

```bash
conda env create -f environment.yml
conda activate is-jssp-group7
```

(Plain `pip install numpy matplotlib pytest` with Python ≥ 3.10 works as well.)

## Usage

```bash
cd src
python -m jssp algorithms                       # list all registered algorithms
python -m jssp list                             # list instances with lower bound and BKS
python -m jssp solve ft06 --algo dispatch -p rule=MWKR -p scheme=nondelay --gantt ft06.png
python -m jssp solve ft06 --algo csp_bnb -p time_limit=30
python -m jssp solve ft10 --algo tabu_search -p max_evals=60000 --seed 1 --plot ts.png
python -m jssp solve ft10 --algo genetic_algorithm -p max_evals=60000 -p crossover="'PPX'" --seed 3
python -m jssp solve abz7 --algo memetic -p max_evals=120000 --seed 0 --gantt abz7.png
```

See `SETUP.md` for the full setup guide, `parts/` for one README per assignment part,
`TESTING.md` for a step-by-step test guide and `SUBMISSION.md` for the hand-in checklist.

## Reproducing all results of the report

```bash
python -m pytest -q tests
python experiments/part1_heuristics.py      # ~10 s
python experiments/part2_csp.py             # ~25 min (time-limited exact search)
python experiments/part3_local_search.py
python experiments/part4_metaheuristics.py
python experiments/part5_ga.py
python experiments/part6_memetic.py
python experiments/architecture_figure.py
cd report && latexmk -pdf main.tex
```

Every script accepts `--analyse` to rebuild tables and figures from the stored results
without re-running the experiments. Set `JSSP_PROCS` to limit the number of parallel processes.
