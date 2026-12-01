# Direct Reciprocity Ladder: Results

Every outcome of the ladder, in dated sections. Plan and pre-registrations: [`README.md`](README.md).

## Rung 0: reproduce the Moran base (2026-11-30)

- **Pre-registration:** `README.md`, section "Rung 0", agreed 2026-11-30 and committed in `58523b6` before the
  runner existed. Runner committed in `07ae7d3` before it was run.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung0_base.run`
  from the repo root, at commit `07ae7d3` (46 s on 16 processes).
- **Raw output:** `rung0_base/data/rung0_replicates.csv` (not committed, as on the other ladders; each row
  records the commit).
- **Result: met.** All three endpoints were met in **100/100** runs (registered bar 95). In every run the final
  history entry had cooperation 1.000, reciprocal share 1.000 and ALLD 0.000: ALLD was lost in all 100 seeds.
- **Exact reproduction:** for all 100 seeds, the four compared fields (final cooperation, reciprocal share, ALLD
  share, success flag) equal the recorded 2026-05-02 file
  (`moran_models/.../well_mixed/data/direct_reciprocity_stability_vs_invasion_20260502_202922_replicates.csv`);
  0 mismatches.
- **What it shows:** the base still behaves as recorded. It is not yet direct reciprocity by the ladder's
  definition, because there is no control that removes the personal history (rung 1).

## Rung 1 theory screen (2026-11-30)

Not a result against a criterion: a calculation before any rung-1 model code. See
`rung1_shuffled/THEORY_SCREEN_RUNG1.md`. Predicted at step 5,000 (deterministic, no drift): test arm met, shuffled
control not met (ALLD 0.936), p0 arm met. Reviewed by Codex twice (full review, then one targeted re-review);
all findings fixed.

## Rung 1: shuffled-memory control (2026-12-01)

- **Pre-registration:** `README.md`, section "Rung 1", agreed 2026-12-01 and committed in `d4687f0` before any
  rung-1 model code. Control, runner and tests committed in `d30504b`; tests added and the pre-run clean-tree
  check widened after the Codex review in `042ccc3`. The run was made at `042ccc3` (clean tree for the ladder and
  the base model).
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung1_shuffled.run`
  from the repo root (158 s on 16 processes, machine shared with another job). Seeds 100-199, three arms.
- **Raw output:** `rung1_shuffled/data/rung1_replicates.csv` (not committed; each row records the commit).
- **Result: met.** Final history entry, all three endpoints:

| Arm | Runs meeting endpoints | Mean final cooperation | Mean reciprocal share | Mean ALLD share |
| --- | --- | --- | --- | --- |
| Test (rung 0 unchanged) | **100/100** (bar ≥ 80) | 1.000 | 1.000 | 0.000 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.000 | 0.007 | 0.993 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 0.997 | 0.998 | 0.002 |

- **Details:**
  - Test: ALLD was lost in all 100 runs.
  - Shuffled: ALLD reached fixation in 78 runs and was at least 0.89 in every run. Cooperation averaged 0.007
    after the 20% burn-in, so the collapse is early, as the theory screen predicted (below 0.60 by about step 50
    there). On average 5.3% of reciprocal reads fell back on the default because the actor had met no one else.
  - p0: ALLD was lost in 97 runs. The lowest final cooperation was 0.74 and the highest ALLD share 0.195.
- **Against the theory screen:** all three directions as predicted (test maintained, control collapses, p0
  maintained). The control's collapse is deeper than the deterministic screen's ALLD 0.936.
- **What it shows:** in this model, maintenance depends on each individual's own history with the partner it is
  playing. When the same records are read against a random other met partner, cooperation collapses. That meets
  the ladder's definition of direct reciprocity at rung-0 settings. The p0 arm shows that persistence across
  steps is not needed here: repeated rounds within a step and kept records of former partners are enough. Rung 3
  must therefore state turns per step and whether former partners' records are kept.
- **Codex review of the code (2026-12-01, gpt-6.1-sol, medium), before the run:** no correctness defect. Codex
  checked the copied game loop against the base class by AST comparison, and checked round visibility, the exact
  shuffle stream and that the main random stream stays untouched. Two non-blocking points, both acted on before
  the run: the clean-tree check covered only the rung folder (now also the ladder README and the base model), and
  tests were missing for round timing, the three replacement branches and real shuffle draws (added; 10 tests
  pass).
