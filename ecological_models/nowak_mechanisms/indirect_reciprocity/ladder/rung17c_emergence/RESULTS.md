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

To be added.

## Verdict

To be added.
