# Rung 17c: helping by reputation arising from no helping at all, results

**Status: PASSED (2026-12-23).** Helping by reputation arose from no helping at all and held without a break to state
600,000 in 177 of 200 runs (bar 160); with shuffled reputations it rose in none (bar: at least 180 of 200 low). Pre-registration:
[`PREREGISTRATION.md`](PREREGISTRATION.md), approved by the user on 2026-12-22.

## Run

- Code: `emergence.py`, `run_emergence.py`, `run_all.sh`, `tests/` (28 tests, pytest exit code 0), pushed before the
  run. Experiment hash `0d5a52efcbe82f51`, checked on every checkpoint and summary.
- Inherited files are byte-identical to the level-1 test's commit `1d69f92` (checked by the runner at every stage).
- Command: `systemd-run --user --unit ir-rung17c ... rung17c_emergence/run_all.sh`.
- Raw output: `~/simulation_results/ir_rung17c/` (one checkpoint per run). Summaries: `data/`.

## Reviews before the run

- **Draft (Codex, gpt-6.1-sol, medium):** nine findings, fixed; targeted re-review clean (see the pre-registration).
- **Code (same model and effort):** five findings, fixed (see the pre-registration). **Targeted re-review:** two
  further defects, fixed. Neither touched E1-E3:
  - analysis after a very early user stop failed on runs that had not started;
  - the descriptive relaxed hold lacked its establishment deadline (s_E ≤ 599,000).

  Tests were added for both.

## First look (state 60,000)

Looked at by the assistant and reported to the user on 2026-12-22 at 19:44 CET (`data/look.json`). Seg1 ran 19:25-19:43
CET. This look informs the user only; nothing registered was changed because of it.

| | T (reputations intact) | X (shuffled) |
|---|---|---|
| Runs with a first rise (w ≥ 0.5) | 35 of 200 | 0 |
| w ≥ 0.5 at state 60,000 | 30 | 0 |
| Established (w ≥ 0.9) | 10 (all at 320 individuals) | 0 |
| Died out | 0 | 0 |

**Comparison with the pilot:** the level-1 test's Part C runs that had not risen by 5,000 had, at state 60,000,
23% first rises, 19% above the floor and 3.5% established. Here the figures are 17.5%, 15% and 5%: the same range.

**Cost:** 8.1 CPU-hours so far. Projected total: 81 CPU-hours at the current rate, 247 if every T run were
established from now on. Both are below the budget threshold of 350.

**New prediction:** pass about 35%, unchanged. The rise of helping from none follows the pilot, which was the basis of
the registered forecast. **Advice to the user:** continue. No rule applies, and the run is cheap.


## Interim (state 300,000)

Written by the runner on 2026-12-22 at 22:10 CET (`data/interim.json`); seg2 ran from 19:43 to 22:10 CET. **No rule
applied, and the run went on to seg3.**

| Rule | Bar | Value | Applies? |
|---|---|---|---|
| Futility (T): runs established by 300,000 and above the floor since | stop if fewer than 110 | 144 | no |
| Control (X): runs with w(300,000) ≥ 0.5 | stop if more than 20 | 0 | no |
| Budget: CPU-hours spent plus projected | stop if above 350 | 76.0 + 133.5 = 209.5 | no |

No run died out in either arm.

**Looked at by the assistant (not registered, informs the prediction only).** Establishment times of the T runs, from
the checkpoints at 300,000:

| State | 50k | 75k | 100k | 125k | 150k | 175k | 200k | 225k | 250k | 275k | 300k |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Established (of 200) | 4 | 19 | 39 | 56 | 68 | 85 | 99 | 111 | 123 | 133 | 144 |

- From 100,000 on, 8-16% of the runs not yet established became established in each 25,000 states, with no downward
  trend.
- None of the 144 established runs has fallen below 0.5 since.
- If the rate stays at 10-15% per 25,000 states, about 170-179 runs will be established by 450,000. (E1) needs 160 that
  hold to the end.

**New prediction:** pass about 80%, up from 35%. The reasons: the establishment rate has not slowed (the main risk in
the forecast), and no established run has fallen back. The remaining risk is falls after establishment over the
second half. **Advice to the user:** continue.


## Verdict (2026-12-23): PASSED

The run finished on 2026-12-23 at 02:34 CET (seg3 ran from 22:10 CET). Analysis: `data/analysis.json`, written by the
runner; experiment hash `0d5a52efcbe82f51` (unchanged from the launch; the `commit` field differs from the interim's
only because unrelated stub READMEs were committed during the run). 201.5 CPU-hours (budget 350). No run died out in
either arm, so the verdict order goes straight to the criteria.

| Criterion | Bar | Result | Met? |
|---|---|---|---|
| (E1) T runs that hold | at least 160 of 200 | **177** (88.5%) | yes |
| (E2) X runs alive at 600,000 with mean g of the last 5,000 states below 0.5 | at least 180 of 200 | **200** | yes |
| (E3) T holds against X holds, one-sided Fisher | p < 0.01 | 177 vs 0, p ≈ 1.2 × 10⁻⁸⁸ | yes |

**Rung 17c passed.** By the registered label rule, the indirect-reciprocity grid model's level-1 label at 320 cells
(against D0 and Dhalf, dilemma) holds under the strict reading as well: starting from 320 defectors with no helping at
all, helping arose by mutation, became established and held without a break to state 600,000 in 177 of 200 runs, while
D0 and Dhalf kept arriving. This is a fact about this model with b / c = 3 assumed, not about PredPreyGrass.
Resistance to unconditional cooperators and other mutants is not part of the label.

**How the 200 T runs ended:**

| Outcome | Runs |
|---|---|
| Established (w ≥ 0.9) by 450,000 and unbroken to the end: **hold** | 177 |
| Established by 450,000, then fell below 0.5 and did not recover | 2 (seeds 2050, 2066) |
| Established only after 450,000 (too late to count) | 11 |
| Never established | 10 (highest w 0.36-0.69) |

**Reported, not criteria:**
- Established by 60,000 / 150,000 / 300,000 / 450,000 / 600,000: 10 / 68 / 144 / 179 / 190 of 200.
- Establishment state s_E (190 runs): median 187,000, quartiles 113,000 and 293,000. First rise (193 runs): median
  146,000.
- False starts (a rise above 0.5 that fell back before establishment): 129 in 63 runs.
- In the 177 runs that hold, w never went below 0.896 after establishment. The two runs that fell (established at
  207,500 and 144,300) collapsed to near zero helping (w at the end 0.12) and did not recover; no run recovered after
  a fall (entry check 7 was not shown here).
- Population: about 103 individuals on average while helping is low, 320 (the grid full) once established.
- X arm: highest w in any run 0.489, so no X run ever reached the floor; mean g over the last 5,000 states at most about 0.40 (0.401),
  median 0.17.
- The relaxed hold (descriptive, s_E ≤ 599,000): 188 of 200.

**Figure** (drawn after the verdict, not registered): [`emergence_figure.png`](emergence_figure.png), by `plot_emergence.py`, which reads the raw checkpoints, recomputes the counts and checks them against `data/analysis.json`.
**Animation** (not registered): [`emergence_animation.gif`](emergence_animation.gif), by `animate_emergence.py`: seed 2086, one of the fastest rises (chosen to fit a short animation), states 0-32,000, one frame per 400 states, replayed with the registered procedure and checked against its checkpoint.

**Prediction against outcome:** registered forecast pass about 35%; first look (60,000) about 35%; after the interim
(300,000) about 80%. Outcome: passed. A single outcome does not show whether the 35% was miscalibrated; the
establishment rate did not slow over the run, which the registration had named as the main risk. The partial results at the first look and the interim were looked at (sections
above); they informed the predictions and the advice only, and nothing registered was changed because of them.
