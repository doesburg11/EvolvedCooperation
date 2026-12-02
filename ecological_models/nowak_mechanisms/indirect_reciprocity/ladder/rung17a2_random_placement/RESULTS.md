# Rung 17a2: evolving help probabilities with offspring placed in random order, results (2026-12-02)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-12-02 before the model change or any registered run; commit
f21d380). Code commits 76552cb, c882772. Rung 17a's setting (heritable g and b, σ = 0.05, μ = 0.001), except that each
step's offspring are placed in a uniformly random order instead of the frozen layout order (offspring of the ALLD-,
then ALLC-, then DISC-founder lineage). Seeds 5600-5699, 100 test and 100 shuffled runs, 4,000 steps. The runner
returned MET only after `validate()` succeeded. CPU 23.4 hours (100 × 760 s test + 100 × 82 s shuffled; projected
21.2 at launch; launch gate 200; watcher 320); wall time 51 minutes. Summary: `results.json`; run log and per-run
records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |
| Extinct runs | 0 | 0 |

## Registered descriptive estimand and reported values

| | Test | Shuffled | Rung 17a test (layout order, seeds 5500-5599) |
| --- | --- | --- | --- |
| Late-window unconditional share (equal weight, extinct = 0) | **0.000** | 0.000 | 0.299 |
| Mean g over the late window | 0.9995 | 0.091 | 0.999 |
| Mean b over the late window | 0.003 | 0.039 | 0.30 |
| Mean b at step 4,000 (largest run); runs below 0.1 | 0.003 (0.015); 100/100 | 0.043 (0.26); 89/100 | 0.30; 0/100 |
| Classes, late window: discriminator / unconditional / defector | 1.000 / 0 / 0 | 0 / 0 / 1.000 | 0.701 / 0.299 / 0 |
| Unconditional share at steps 0 / 30 / 100 / 300 / 1,000 (first 20 test runs) | 0.10 / 0.085 / 0.064 / 0.029 / 0.005 | | rising to about 0.30 |
| Population, late window mean (smallest) | 2,000 (769) | 608 (447) | 2,000 (771) |

**Reading (hedged).** With offspring placed in random order, every test run met both endpoints and no shuffled run met
either, as in rung 17a. Unlike rung 17a, the unconditional class fell to 0 in every test run: in the first 20 test runs it declined from 0.10
to about 0.005 by step 1,000 and was 0 over the late window, and mean b at step 4,000 was below 0.1 in all 100 runs
(rung 17a: 0/100). The two rungs differ in placement order and seeds only (not paired), so this descriptively
supports the screen-level finding that the frozen placement order contributed to rung 17a's (and probably rung 16a's)
unconditional share; it does not quantify that contribution exactly. Under these rules, the fall of help towards
recipients seen as bad is consistent with selection against it, from a start near the old strategy corners. A pass is consistent with recipient-specific
consultation contributing; it does not isolate reputation accuracy or locality, and does not exclude kin, assortment
or local-competition effects.

**Forecasts (made before data).** Met: 85% (met). Shuffled arm meeting either endpoint in more than 20 runs: 5% (no).
Late-window unconditional share below 0.1: 70% (yes, 0.000). Mean b at step 4,000 below 0.1 in at least 90 runs: 55%
(yes, 100/100).

**Limits.** As rung 17a: maintenance from a cooperative start, small mutation steps from the old strategy corners,
q = 0.8 fixed, b / c = 3 assumed, no lifetime learning. Not recovery, emergence of discrimination from none, spread
from rare or indefinite stability. Earlier rungs 10-16a used the layout order; their verdicts are unaffected, but
their strategy-share reports (ALLC) may carry the same placement effect.

**What follows.** Rung 17b (lifetime learning by imitation) on this model; its screen needs the user's go-ahead.
