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
