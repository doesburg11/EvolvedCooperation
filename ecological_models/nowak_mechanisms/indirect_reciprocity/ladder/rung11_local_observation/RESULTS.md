# Rung 11: local observation, results (2026-12-01)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-12-01 before the model copy or any registered run; commit
c21170e). Code commit 5885fbb. Rung 10's setting, except that only the occupants of the donor's 8 neighbouring cells
(other than the recipient) can observe an encounter, each with probability 0.5. Seeds 4900-4999, 100 test and 100
shuffled runs, 4,000 generations. The runner returned MET only after `validate()` succeeded (the final log line reads
"rung 10:", a label left over in the copied runner's print statement; the summary file and verdict are rung 11's).
CPU 7.5 hours (projected 6.5; launch gate 200; watcher 320); wall time 17 minutes. Summary: `results.json`; run
log and per-run records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |
| Extinct runs | 0 | 0 |

## Reported, not tested

| | Test | Shuffled |
| --- | --- | --- |
| Mean cooperator share over the late window | 0.996 | 0.003 |
| Mean ALLC / DISC / ALLD over the late window | 0.196 / 0.800 / 0.004 | 0.002 / 0.002 / 0.997 |
| Test runs with late-window DISC below 0.8 (range across runs) | 47/100 (0.46-0.99) | |
| Candidate observers / observers per encounter | 3.75 / 1.87 | 2.04 / 1.02 |
| Population size, mean over the late window (smallest after the start) | 1,101 (987) | 612 (574) |
| Donor turns skipped (no occupied neighbour) | 0.75% | 6.1% |
| Offspring placed at distance 1 / at distance 2 / elsewhere | 98.7% / 1.3% / 0.06% | 99.8% / 0.15% / 0.03% |
| Moves per individual per generation | 0.95 | 0.99 |
| Assortment, late window: cooperator share among neighbours of cooperators / of defectors | 0.997 / 0.91 | 0.07 / 0.003 |
| Good share of carried views (survivor pairs, all generations) about ALLC / DISC / ALLD | 0.999 / 0.999 / 0.997 | 0.999 / 0.999 / 0.997 |
| Starved share, ALLC / DISC / ALLD | 0.03 / 0.03 / 0.04 | 0.08 / 0.07 / 0.03 |
| Mean births per individual-generation, ALLC / DISC / ALLD | 0.50 / 0.50 / 0.43 | 0.43 / 0.45 / 0.50 |
| Share of capacity empty (mean) | 0.45 | 0.69 |
| Runs dropping below 0.8 after generation 1,000 | 0 | 100 |

`moves_per_individual` uses the corrected denominator (post-transition population, column 55), unlike rung 10's
runner.

Comparison with rung 10 (descriptive, different seeds): late-window ALLC 0.20 against 0.14, DISC 0.80 against 0.86,
ALLD 0.004 against 0.003 (`../rung10_movement/RESULTS.md`); population about 1,100 in both; observers per encounter
1.9 against about 546 with global observation in the rung 11 screen (`probe_output.txt`).

**Reading (hedged).** With fewer than two observers per encounter, every test run met both endpoints and every
shuffled run was below the 0.8 criterion at generation 1,000. Nearly all views carried by survivors were good, including
views about ALLD (0.997); this is consistent with a role for the few local observers, who are also the individuals
most likely to meet the donor, but view coverage was not measured and the experiment does not test that mechanism. Unconditional cooperators rose further than in rung 10, and in 47 test runs DISC was
below 0.8 over the late window (lowest 0.46); a larger ALLC share could make cooperation more vulnerable to ALLD over
longer times, which these 4,000 generations do not show. A pass supports a contribution of recipient-specific
consultation under these initialization and information rules; it does not isolate reputation accuracy or the value
of locality, and does not exclude kin or assortment effects or their interaction with reputations.

**Forecasts (made before data).** Met: 85% (met). Shuffled arm passing either endpoint in more than 20 runs: 5% (no).
Test-arm late-window mean DISC below 0.9: 55% (yes, 0.80).

**Limits.** Maintenance from a cooperative start over 4,000 generations at this setting (encounter and observation
radius 1, random-walk movement, food not located in space). Synchronous generations; fixed strategies, not learned
behaviour. Not recovery, spread from rare or indefinite stability.

**What follows (pre-registration).** A pass allows a proposal for the next step; it needs the user's agreement.
