# How to test the project yourself

Allow about 15 minutes for steps 1 to 4. Step 5 is only needed if you want to regenerate every number in the report.

## 1. Set up the environment (once)

```bash
cd IS_Group7
conda env create -f environment.yml
conda activate is-jssp-group7
```

Without conda: `pip install numpy matplotlib pytest` (Python 3.10 or newer).

## 2. Unit tests (under 5 seconds)

```bash
python -m pytest -q tests
```

Expected output: `12 passed`. The tests check:
- instance parsing
- that every algorithm returns a feasible schedule (central feasibility check)
- that the CSP proves the ft06 optimum of 55
- that the graph and permutation representations convert into each other without loss
- that the GA operators keep the gene multiset (so no repair is ever needed)

## 3. Run every algorithm once on ft06 (about 5 seconds)

```bash
cd src
python -m jssp algorithms
python -m jssp solve ft06 --algo dispatch -p rule=MWKR -p scheme=nondelay --gantt ft06.png
python -m jssp solve ft06 --algo csp_bnb -p time_limit=30
python -m jssp solve ft06 --algo hill_climbing
python -m jssp solve ft06 --algo simulated_annealing -p max_evals=20000
python -m jssp solve ft06 --algo tabu_search -p max_evals=20000
python -m jssp solve ft06 --algo genetic_algorithm -p max_evals=20000
python -m jssp solve ft06 --algo memetic -p max_evals=20000
```

What you should see (ft06 optimum = 55):

| Algorithm | Makespan | Note |
|---|---|---|
| dispatch MWKR / non-delay | 61 | greedy rule, in milliseconds |
| csp_bnb | 55 | `optimal: True`, 252 nodes |
| hill_climbing | 85 | stops in the first local optimum (random start) |
| simulated_annealing | 57 | |
| tabu_search, genetic_algorithm, memetic | 55 | |

Open `ft06.png` and check the Gantt chart by hand. No two bars overlap on a machine, and each job's operations follow its route.

## 4. Spot-check a reported number

Pick any stored run and rerun it with the same seed and parameters. The parameters of each experiment are set at the top of its script (here, `ts()` in `experiments/part4_metaheuristics.py`). For example, here is tabu search on ft10, seed 0:

```bash
python -m jssp solve ft10 --algo tabu_search -p max_evals=60000 -p max_iter=10000000 -p init="'SPT'" --seed 0
```

Expected: makespan 957, the same as the row `a/TS, ft10, seed 0` in `results/part4.csv`. All runs use seeds 0 to 9, so every number can be reproduced this way.

## 5. Regenerate everything (optional, a few hours)

```bash
python experiments/part1_heuristics.py
python experiments/part2_csp.py          # about 25 min
python experiments/part3_local_search.py
python experiments/part4_metaheuristics.py
python experiments/part5_ga.py
python experiments/part6_memetic.py
cd report && latexmk -pdf main.tex
```

`--analyse` rebuilds the tables and figures from the stored results without rerunning anything. `JSSP_PROCS=2` limits the number of CPU cores used.

## 6. Things to check by hand before submission

- [ ] Every team member can explain each algorithm and design decision in the report (the oral part will test this).
- [ ] Fill in the red placeholders in the AI-use statement and the contribution table (report Section "AI-use statement").
- [ ] Look up each reference in `report/references.bib` and confirm that it exists and says what we cite it for.
- [ ] Confirm the presentation date and length with the assignment sheet.
