# The assignment

`Assignment.pdf` is the official assignment sheet (Intelligent Systems, WiSe 2026/27, contact: Cem Yesil).
This page summarises what it asks for and where our submission answers it.

## Dates and form

| | |
|---|---|
| Group size | 3–4 people (we are 4) |
| Interim presentation | 07.12.2026, 10 minutes – progress, first results, plans; Part 3 should be finished |
| Submission deadline | 28.02.2027, upload to the group folder in Stud.IP |
| Exam form | portfolio: one assignment in six parts (Part 6 optional) + the interim presentation |

## General requirements

**Implementation:** Python or Java with a Conda `environment.yml` (we use Python, see `../environment.yml`);
clean, readable, commented code; standard libraries such as numpy and matplotlib are allowed, but no
dedicated heuristic or metaheuristic packages – everything implemented from first principles; use numpy
vectorisation where sensible. A GUI is not required; figures belong in the documentation. Grading is
based on what we did and *why*, the scientific process, the results and their interpretation – not on the software.

**Documentation:** German or English; 30–35 pages without the appendix; group number and member names
on the title page; no general textbook explanations, focus on our own application of the lecture;
most value on justifying important decisions. It must cover:

1. **Design** – data structures, models, assumptions, limitations → report Section 2
2. **Implementation** – system architecture → report Section 3
3. **Benchmarking** – evaluation setup; benchmarks of all algorithms on a small, medium and large
   instance; 10 runs with min, max, mean and variance for non-deterministic algorithms → report Section 4 and Sections 5–10
4. **Evaluation & discussion** – compare performance and convergence, interpret, discuss strengths
   and weaknesses → report Section 11

## The six parts

| Part | Task in one sentence | Our folder | Lecture |
|---|---|---|---|
| 1 | Load the JSON instances, design a modular architecture, implement simple constructive heuristics (FIFO, SPT, …) | [`part1_heuristics/`](../part1_heuristics/) | VL 2, VL 3 |
| 2 | Formulate the JSSP as a CSP and solve it with backtracking / propagation and configurable search strategies | [`part2_csp/`](../part2_csp/) | VL 4 |
| 3 | Define neighbourhoods and a hill climber that starts from a Part 1 heuristic; plot convergence | [`part3_local_search/`](../part3_local_search/) | VL 5 |
| 4 | Implement a single-solution metaheuristic (we did SA and TS) with configurable parameters and multiple runs | [`part4_metaheuristics/`](../part4_metaheuristics/) | VL 5 |
| 5 | Implement a modular genetic algorithm, compare operators, measure diversity, compare with Part 4 | [`part5_genetic_algorithm/`](../part5_genetic_algorithm/) | VL 6 |
| 6 (optional) | One advanced topic of our choice – we chose hybrid metaheuristics (memetic algorithm) | [`part6_memetic/`](../part6_memetic/) | VL 5, VL 6 |

Each part folder's README lists the full task and research questions of that part, how we implemented
it, how to test it and the main results.

## Answers from the supervisor (Q&A by e-mail)

- **Tool for the report:** none required; LaTeX/Overleaf recommended for group work.
- **Template:** none; cover the aspects listed above, in a *scientific* style rather than a software-engineering style.
- **Code in the report:** explain the algorithms and the reasons behind them; use pseudocode, not code listings. The research questions guide the documentation; own questions are welcome.
- **What to hand in:** everything – report, source code and all project files needed to run it (including `environment.yml`), uploaded to the Stud.IP group folder. No repository needed. Text documents as PDF.
- **Presentation:** mainly for feedback; show progress, first results and plans (ideally Part 3 finished). A live demo is optional.
