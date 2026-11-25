# Submission and presentation checklist

Based on the assignment sheet ([`assignment/`](assignment/)) and the answers from Cem Yesil.

## Key dates

| What | When |
|---|---|
| Interim presentation (10 min) | 07.12.2026 |
| Final submission on Stud.IP | 28.02.2027 |

## What to hand in

Upload everything to the **group folder in Stud.IP**. No repository is needed for the submission.
Text documents must be **PDF**.

- [ ] `report/Report_Group7_JSSP.pdf` – the report (30–35 pages without the appendix)
- [ ] The whole project folder as a zip: code (`jssp/`, `part*/`), `environment.yml`, `data/`,
      results (`part*/results/`), report sources and this documentation

Build the zip without the Git folder (from the folder above `IS_Group7`):

```bash
zip -r IS_Group7.zip IS_Group7 -x 'IS_Group7/.git/*' '*/__pycache__/*' '*.DS_Store' '*/.pytest_cache/*'
```

## Report: what the sheet requires

- [ ] Group number and all member names on the title page
- [ ] Design: data structures, models, assumptions, limitations (Section 2)
- [ ] Implementation: system architecture (Section 3)
- [ ] Evaluation setup: instances, parameters, conditions (Section 4)
- [ ] Benchmarks of every algorithm on a small, medium and large instance (ft06, ft10, abz7)
- [ ] 10 runs per stochastic algorithm with min, max, mean and variance
- [ ] Comparison of performance and convergence, interpretation, strengths and weaknesses (Section 11)
- [ ] Answers to the research questions of every part (Sections 5–10)
- [ ] Scientific style, pseudocode instead of code listings, focus on the "why"
- [ ] AI-use statement complete and truthful, including the contribution table (Section 13) –
      **the red placeholders are still empty**
- [ ] Every reference in `report/references.bib` checked
- [ ] Page count within 30–35 pages (currently about 29 before the appendix)

## Code: what the sheet requires

- [ ] Python with `environment.yml`
- [ ] Clean, commented code
- [ ] No heuristic or metaheuristic libraries (only numpy, matplotlib, pytest)
- [ ] numpy vectorisation where sensible
- [ ] `python -m pytest -q` passes

## Interim presentation (07.12.2026, 10 minutes)

- Show progress, first results and plans; at least Part 3 should be finished.
- A live demo is optional; `python -m jssp solve ft06 --algo csp_bnb --gantt ft06.png` runs in under a second.
- Files: `presentation/Interim_Presentation_Group7.pptx` and `.pdf`.
- Every member should be able to explain each algorithm and design decision (the oral part will test this).
