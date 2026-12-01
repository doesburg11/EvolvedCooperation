# Rung 10: movement in space, results (2026-12-01)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-12-01 before the model copy or any registered run; implementation
note on single-candidate draws added before any run). Code commits 500a3e3 and bebca60 (data folder only). Rung 9's
setting on a 50 × 40 wrap-around grid: a donor's recipient is drawn among the occupied 8 neighbouring cells (turn
skipped if none), observation stays global, offspring are placed next to the parent, and every individual takes one
random step per generation. Seeds 4800-4899, 100 test and 100 shuffled runs, 4,000 generations. The runner returned
MET only after `validate()` succeeded. CPU 37.9 hours (projected 37.6; launch gate 200; watcher 320); wall time 1.4
hours. Summary: `results.json`; run log and per-run records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |
| Extinct runs | 0 | 0 |

## Reported, not tested

| | Test | Shuffled |
| --- | --- | --- |
| Mean cooperator share over the late window | 0.997 | 0.004 |
| Mean ALLC / DISC / ALLD over the late window | 0.141 / 0.856 / 0.003 | 0.002 / 0.002 / 0.996 |
| Population size, mean over the late window | 1,098 | 611 |
| Smallest / largest population after the start | 976 / 1,276 | 577 / 1,266 |
| Donor turns skipped (no occupied neighbour) | 0.8% | 6.0% |
| Offspring placed within 1 cell / within 2 / elsewhere | 98.7% / 1.2% / 0.06% | 99.8% / 0.16% / 0.02% |
| Moves per individual per generation | 0.95 | 0.99 |
| Assortment, late window: cooperator share among neighbours of cooperators / of defectors | 0.997 / 0.93 | 0.09 / 0.003 |
| Starved share, ALLC / DISC / ALLD | 0.03 / 0.03 / 0.04 | 0.08 / 0.06 / 0.03 |
| Mean births per individual-generation, ALLC / DISC / ALLD | 0.50 / 0.50 / 0.41 | 0.41 / 0.47 / 0.50 |
| Share of capacity empty (mean) | 0.45 | 0.69 |
| Runs dropping below 0.8 after generation 1,000 | 0 | 100 (from 1,001) |

**Correction to `results.json`.** Its `moves_per_individual` (6.93 test, 357 shuffled) divides by the wrong audit
column (post-transition ALLC count instead of the post-transition population, column 55). The values in the table
above are recomputed from the stored audits (`data/rung10_counts.npz`): moves divided by post-transition population
summed over active transitions. The quantity is reported only, not tested; the verdict and the validator are
unaffected.

Comparison with rung 9 (descriptive, different seeds): late-window ALLC 0.14 against 0.018 and DISC 0.86 against
0.98 (`../rung9_free_space/RESULTS.md`); population about 1,100 against 1,080.

**Reading (hedged).** With encounters limited to neighbours and individuals moving, every test run met both endpoints
and every shuffled run was below the 0.8 criterion at generation 1,000, as in rung 9. Unconditional cooperators were more common
than in rung 9 (14% against 2%, other seeds); one possible reading is that ALLC may face little selection disadvantage
when neighbours are mostly cooperative, but this experiment does not test that. In the shuffled arm, the few remaining
cooperators sat among other cooperators slightly more than defectors did (0.09 against 0.003), but the full spatial
setting did not maintain cooperation in the shuffled arm. A pass supports a contribution of
recipient-specific reputations in this spatial model; it does not exclude kin or assortment effects or their
interaction with reputations.

**Forecasts (made before data).** Met: 85% (met). Shuffled arm passing either endpoint in more than 20 runs: 5% (no).
Test-arm late-window mean DISC below 0.9: 30% (yes, 0.86).

**Limits.** Maintenance from a cooperative start over 4,000 generations at this setting (R = 1, global observation,
random-walk movement, food not located in space). Synchronous generations; fixed strategies, not learned behaviour.
Not recovery, spread from rare or indefinite stability.

**What follows (pre-registration).** A pass allows a proposal for the next step; it needs the user's agreement.
