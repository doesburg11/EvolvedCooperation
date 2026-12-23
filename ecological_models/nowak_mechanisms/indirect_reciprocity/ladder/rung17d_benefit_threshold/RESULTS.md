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

## Part B (dilemma), registered, finished 2026-12-23 at 13:58 CET

| b / c | Discriminators' share at state 200 (mean, upper bound) | All discriminators | All defectors | Lower bound of the difference | Dilemma |
|---|---|---|---|---|---|
| 3 | 0.00, 0.00 | 320.0 | 97.0 | 222.7 | yes |
| 2.5 | 0.00, 0.00 | 320.0 | 97.0 | 222.7 | yes |
| 2 | 0.00, 0.00 | 229.2 | 97.0 | 131.3 | yes |
| 1.5 | 0.00, 0.00 | 112.0 | 97.0 | 14.5 | yes |
| 1.25 | 0.00, 0.00 | 98.4 | 97.0 | 1.1 | yes |

No run died out. Defectors win inside mixed groups at every b / c; the gain to a group of helpers shrinks from 223
individuals at 3 to about 1 at 1.25, still above zero.

## First look (Part 1 at state 60,000)

Written by the runner on 2026-12-23 at 14:13 CET (`data/look.json`); seg1 ran 13:58-14:13 CET. Looked at by the
assistant and reported to the user; it informs the user only, and nothing registered was changed because of it.

| | b / c = 2.5, T | 2.5, X | 2, T | 2, X |
|---|---|---|---|---|
| Runs with a first rise (w ≥ 0.5) | 2 of 100 | 0 | 3 of 100 | 0 |
| w ≥ 0.5 at state 60,000 | 1 | 0 | 1 | 0 |
| Established (w ≥ 0.9) | 0 | 0 | 0 | 0 |
| Died out | 0 | 0 | 0 | 0 |

For comparison, rung 17c at b / c = 3 had 35 of 200 first rises and 10 of 200 established at this point.

**Cost:** 7.1 CPU-hours for Part 1 so far; about 71 projected for Part 1 at the current rate. With Part 2 (about 60-80
expected) the total comes to about 130-150 CPU-hours, below the budget of 250.

**New prediction:** C1 supported about 80%, C2 about 93% (no new evidence on Part 2), both about 70%: unchanged.
**Advice to the user:** continue. No rule applies, and the run is cheap.
