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

To be added.

## Interim (state 300,000)

To be added.

## Verdict

To be added.
