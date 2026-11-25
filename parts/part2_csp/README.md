<!-- Index file for this part. The code itself lives in src/jssp and experiments/; nothing was moved so all commands keep working. -->

# Part 2 – Constraint Satisfaction Scheduling

## What the assignment asks

- CSP formulation: one variable per operation (start time), precedence and resource constraints, objective.
- Solver with configurable search strategies (variable/value ordering, propagation).
- Reuse the JSON format, the visualisation and the central objective evaluation.

## Where it is implemented

- `src/jssp/algorithms/csp.py` – csp_textbook (plain backtracking, MRV, forward checking) and csp_bnb (branch & bound over active schedules, propagation none/fc/full, value orders lex/SPT/MWKR/minslack)

## Try it (from `src/`)

```bash
cd src
python -m jssp solve ft06 --algo csp_bnb -p time_limit=30
python -m jssp solve ft06 --algo csp_bnb -p propagation="'fc'" -p value_order="'MWKR'" -p time_limit=30
python -m jssp solve ft10 --algo csp_bnb -p time_limit=60
```

## Reproduce the report numbers (from the project root)

```bash
python experiments/part2_csp.py            # full run, about 25 minutes on 4 cores (time-limited exact search)
python experiments/part2_csp.py --analyse  # only rebuild tables/figures from stored results
```

## Outputs

- Raw results: `results/part2.{csv,json,log}`
- Figures and tables: `report/figures/p2_*.pdf, report/tables/p2_*.tex`
- Report: Section 6 (design decisions, results and the answers to the research questions)
