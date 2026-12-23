# Rung 17c: helping by reputation arising from no helping at all

**Status: PASSED (2026-12-23).** From no helping at all, helping arose and held without a break to state 600,000 in
177 of 200 runs (bar 160); with shuffled reputations in none. The level-1 label at 320 cells therefore holds under the
strict reading as well. It reopened the closed indirect-reciprocity ladder for this one test only. Results:
[`RESULTS.md`](RESULTS.md).

**Question.** In rung 17a2's grid model at 320 cells, does helping by reputation arise from a population with **no
helping at all**, by mutation alone, become established and then hold without a break in most runs, while
unconditional defectors (D0) and half-helpers (Dhalf) keep arriving? If so, the model's level-1 label would hold under
the strict reading of "starting rare" as well, not only under the user's reading (helping held once it had risen, but
it rose in only 15% of runs).

**Design in short:**
- Part C of the level-1 test, started from 320 defectors;
- 600,000 states;
- 200 runs with reputations intact (T) and 200 with shuffled reputations (X);
- pass if at least 80% of T runs hold and at least 90% of X runs end below the floor.

There is a first look at 10% of the run and an interim kill check at half. Details, pilot disclosure and the decisions
left to the user are in [`PREREGISTRATION.md`](PREREGISTRATION.md).

**Files:**
- `PREREGISTRATION.md`: the registration. `RESULTS.md`: results.
- `emergence.py`, `run_emergence.py`, `run_all.sh`, `tests/`: the code.
- `animate_emergence.py`: an animation of one run, seed 2086, states 0-32,000, one frame per 400 states ([`emergence_animation.gif`](emergence_animation.gif)), replayed and checked against the saved run.
- `plot_emergence.py`: the figure [`emergence_figure.png`](emergence_figure.png) (reads the checkpoints only).
- `pilot_from_level1_partC.py`: the disclosed pilot, which reads the level-1 test's Part C output and runs no
  simulation.
