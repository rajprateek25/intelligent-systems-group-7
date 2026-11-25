# Intelligent Systems – Portfolio, Group 7

Solving the job shop scheduling problem (JSSP) with dispatching rules, constraint satisfaction,
hill climbing, simulated annealing, tabu search, a genetic algorithm and a memetic algorithm.

**Group 7:** Khushil Naishadh Dave, Jithu Kennedy, Shanmukh Pilla, Prateek Raj
**Module:** Intelligent Systems, Winter Term 2026/27, Carl von Ossietzky Universität Oldenburg
**Supervisor:** M. Sc. Cem Yesil

> **Use of generative AI:** large parts of the code, the experiment scripts, the first draft of
> the report and the slides were produced with the help of a generative AI tool (Claude, Anthropic).
> See `report/sections/12_ai_statement.tex` (Section "Use of generative AI" in the report).
> Files drafted with AI carry an `[AI-assisted]` note in their header.

## Where to find what

| You want… | Go to |
|---|---|
| the assignment sheet and a summary of what it asks | [`assignment/`](assignment/) |
| **the report** (PDF) | [`report/Report_Group7_JSSP.pdf`](report/Report_Group7_JSSP.pdf) |
| one assignment part: task, implementation, how to test, results | the part folder below |
| the interim presentation | [`presentation/`](presentation/) |
| what to hand in and when | [`SUBMISSION.md`](SUBMISSION.md) |

| Part | Folder | Algorithms | Report section |
|---|---|---|---|
| 1 Simple heuristics | [`part1_heuristics/`](part1_heuristics/) | FIFO, SPT, LPT, EDD, MWKR, RANDOM × 3 schedule generation schemes | 5 |
| 2 Constraint satisfaction | [`part2_csp/`](part2_csp/) | textbook backtracking, CSP branch & bound | 6 |
| 3 Improvement heuristics | [`part3_local_search/`](part3_local_search/) | 5 neighbourhoods, hill climbing | 7 |
| 4 Single-solution metaheuristics | [`part4_metaheuristics/`](part4_metaheuristics/) | simulated annealing, tabu search | 8 |
| 5 Population-based metaheuristics | [`part5_genetic_algorithm/`](part5_genetic_algorithm/) | genetic algorithm | 9 |
| 6 Advanced topic (optional) | [`part6_memetic/`](part6_memetic/) | memetic algorithm (GA + tabu search) | 10 |

The general aspects the sheet requires (design, architecture, evaluation setup, comparison and
discussion) are in report Sections 2, 3, 4 and 11.

## Folder structure

```
IS_Group7/
├── README.md                 this file
├── SUBMISSION.md             hand-in and presentation checklist
├── environment.yml           Conda environment (required by the assignment)
├── pytest.ini                test configuration (run pytest from this folder)
├── assignment/               Assignment.pdf + README with the requirements
├── data/                     the 82 benchmark instances (course JSON format)
├── jssp/                     shared core used by every part
│   ├── instance.py           JSON loader, numpy model, due dates, best-known values
│   ├── schedule.py           central feasibility check and all objective functions
│   ├── representation.py     longest-path evaluator, decoders, conversions
│   ├── core.py               Solver base class + registry (plug-and-play)
│   ├── algorithms.py         registers the solvers of all parts
│   ├── viz.py                Gantt charts, convergence plots
│   ├── experiments.py        helpers for the experiment scripts (parallel runs, statistics, LaTeX tables)
│   ├── __main__.py           command line: python -m jssp ...
│   └── test_core.py          tests of the shared core
├── partN_<name>/             one folder per assignment part, each with
│   ├── README.md             task, lecture background, implementation, how to test, results
│   ├── <solver>.py           the algorithm(s) of this part
│   ├── experiment.py         reproduces this part's numbers, figures and tables in the report
│   ├── test_partN.py         tests for this part
│   └── results/              raw results of every run (CSV + JSON)
├── report/                   Report_Group7_JSSP.pdf, LaTeX sources, figures/, tables/, scripts/
└── presentation/             interim presentation (PPTX + PDF)
```

**Why a shared core?** The later parts build on the earlier ones: hill climbing starts from Part 1
schedules, simulated annealing and tabu search reuse the Part 3 neighbourhoods, and the memetic
algorithm combines the Part 5 GA with the Part 4 tabu search. Instance loading, feasibility checking,
objective evaluation and plotting are the same for everyone, so they live once in `jssp/`, and every
part folder holds only its own algorithms.

## Setup (once)

Python 3.10 or newer. With Conda (recommended, matches `environment.yml`):

```bash
cd IS_Group7
conda env create -f environment.yml
conda activate is-jssp-group7
```

Without Conda: `python -m venv .venv && source .venv/bin/activate && pip install numpy matplotlib pytest`.

## How to test everything

All commands are run from the project root (`IS_Group7/`).

**1. Unit tests (about 7 seconds):**

```bash
python -m pytest -q                       # expect: 37 passed
python -m pytest -q part4_metaheuristics  # or the tests of a single part
```

They check instance parsing, that every algorithm returns a schedule that passes the central
feasibility check, that the CSP proves the ft06 optimum of 55, that the representations convert
without loss, and that the GA operators never need repair.

**2. Every algorithm once on ft06 (about 5 seconds, optimum = 55):**

```bash
python -m jssp algorithms                 # list all registered algorithms
python -m jssp list                       # list all instances with lower bound and best-known value
python -m jssp solve ft06 --algo dispatch -p rule=MWKR -p scheme=nondelay --gantt ft06.png
python -m jssp solve ft06 --algo csp_bnb -p time_limit=30
python -m jssp solve ft06 --algo hill_climbing
python -m jssp solve ft06 --algo simulated_annealing -p max_evals=20000
python -m jssp solve ft06 --algo tabu_search -p max_evals=20000
python -m jssp solve ft06 --algo genetic_algorithm -p max_evals=20000
python -m jssp solve ft06 --algo memetic -p max_evals=20000
```

| Algorithm | Makespan | Note |
|---|---|---|
| dispatch MWKR / non-delay | 61 | greedy rule, milliseconds |
| csp_bnb | 55 | `optimal: True`, 252 nodes |
| hill_climbing | 85 | default start is SPT; stops in the first local optimum |
| simulated_annealing | 57 | |
| tabu_search, genetic_algorithm, memetic | 55 | |

Open `ft06.png`: no two bars overlap on a machine and each job's operations follow its route.

**3. Spot-check a number of the report.** Every stochastic run uses seeds 0–9 and is stored in the
part's `results/` folder. Each part README gives one command that reproduces a stored run exactly,
for example tabu search on ft10, seed 0 → 957:

```bash
python -m jssp solve ft10 --algo tabu_search -p max_evals=60000 -p max_iter=10000000 -p init="'SPT'" --seed 0
```

**4. Regenerate all results (optional, about 50 minutes on 4 cores):**

```bash
python part1_heuristics/experiment.py          # 10 s
python part2_csp/experiment.py                 # 25 min (time-limited exact search)
python part3_local_search/experiment.py        # 2 min
python part4_metaheuristics/experiment.py      # 7 min
python part5_genetic_algorithm/experiment.py   # 10 min
python part6_memetic/experiment.py             # 3 min
python report/scripts/overall_table.py         # Table "all methods" of Section 11
python report/scripts/appendix_tables.py
python report/scripts/architecture_figure.py
```

Add `--analyse` to an experiment script to rebuild its tables and figures from the stored results in
seconds. `JSSP_PROCS=2` limits the number of CPU cores. Part 2 is time-limited, so its node counts
depend on the speed of the machine; all other numbers are reproduced exactly.

## Command line reference

```
python -m jssp solve <instance> --algo <name> [-p key=value ...] [--seed N]
                     [--gantt file.png] [--plot convergence.png] [--json result.json]
```

`<instance>` is a short name (`ft10`) or a path to a JSON file. String parameters need inner quotes,
for example `-p init="'SPT'"`. The parameters of each algorithm are listed in its part README and in
report Appendix B.

## Build the report

```bash
cd report
latexmk -pdf main.tex && cp main.pdf Report_Group7_JSSP.pdf
```

Tables in `report/tables/` and figures in `report/figures/` are generated by the scripts; edit the
scripts, not the generated files. Overleaf works too: upload the `report/` folder.
