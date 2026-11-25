<!-- Index file for this part. The code itself lives in src/jssp and experiments/; nothing was moved so all commands keep working. -->

# Part 3 – Improvement Heuristics

## What the assignment asks

- Neighbourhood structures (adjacent swap, swap, insert, N1, N5).
- Hill climbing / iterative improvement with configurable stopping criteria.
- Start from a Part 1 heuristic and plot convergence (quality vs. iterations).

## Where it is implemented

- `src/jssp/algorithms/neighborhoods.py` – adj, swap, insert, N1, N5
- `src/jssp/algorithms/local_search.py` – hill_climbing (best/first improvement, patience, max_iter)
- `src/jssp/representation.py` – longest-path evaluator used by every move

## Try it (from `src/`)

```bash
cd src
python -m jssp solve ft10 --algo hill_climbing -p neighborhood="'N1'" -p init="'SPT'" --plot hc_ft10.png
```

## Reproduce the report numbers (from the project root)

```bash
python experiments/part3_local_search.py            # full run, about 2 minutes on 4 cores
python experiments/part3_local_search.py --analyse  # only rebuild tables/figures from stored results
```

## Outputs

- Raw results: `results/part3.{csv,json}, results/part3_local_search.log`
- Figures and tables: `report/figures/p3_*.pdf, report/tables/p3_*.tex`
- Report: Section 7 (design decisions, results and the answers to the research questions)
