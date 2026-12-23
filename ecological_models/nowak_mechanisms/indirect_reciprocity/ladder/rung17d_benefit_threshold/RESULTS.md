# Rung 17d: how much must help be worth? Results

**Status: RUNNING (started 2026-12-23).** Pre-registration: [`PREREGISTRATION.md`](PREREGISTRATION.md), approved by the
user on 2026-12-23 ("run the full design").

## Run

- Code: `threshold.py`, `run_threshold.py`, `run_all.sh`, `tests/` (20 tests, pytest exit code 0), pushed before the
  run. Experiment hash `699bd691a077d6f8`, checked on every checkpoint and summary.
- Inherited files are byte-identical to rung 17c's verdict commit `09f0e2c` (checked by the runner at every stage).
- Command: `systemd-run --user --unit ir-rung17d ... rung17d_benefit_threshold/run_all.sh`.
- Raw output: `~/simulation_results/ir_rung17d/` (one checkpoint per run). Summaries: `data/`.

## Reviews before the run

- **Draft (Codex, gpt-6.3-astra, medium):** four material findings, fixed; targeted re-review: two further points,
  fixed (see the pre-registration).
- **Code (same model and effort):** four material findings, fixed, including a pre-run correction of the budget rule
  (disclosed in the pre-registration, section "Budget check"). **Targeted re-review:** one further point (Part B's CPU
  time was missing from the budget total), fixed with a test.
- A smoke test ran every stage (first look, budget check, analysis) on synthetic checkpoints before the launch.
