# Rung 17c: helping by reputation arising from no helping at all, results

**Status: RUNNING (launched 2026-12-22).** Pre-registration: [`PREREGISTRATION.md`](PREREGISTRATION.md), approved by the
user on 2026-12-22. No outcome has been seen yet.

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


## Verdict

To be added.
