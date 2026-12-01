# Rung 14: foraging movement, results (2026-12-01)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-12-01 before the model copy or any registered run; commit
13cc425). Code commit 2c46b1f. Rung 13's setting, except that in the movement step each individual steps to the empty
neighbouring cell with the most food (ties at random) instead of a random empty neighbour. Seeds 5200-5299, 100 test
and 100 shuffled runs, 4,000 generations. The runner returned MET only after `validate()` succeeded. CPU 7.5 hours
(100 × 189 s test + 100 × 80 s shuffled; projected 10.5 at launch; launch gate 200; watcher 320); wall time 23
minutes. Summary: `results.json`; run log and per-run records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |
| Extinct runs | 0 | 0 |

## Reported, not tested

| | Test | Shuffled |
| --- | --- | --- |
| Mean cooperator share over the late window | 0.996 | 0.002 |
| Mean ALLC / DISC / ALLD over the late window | 0.033 / 0.964 / 0.004 | 0.001 / 0.001 / 0.998 |
| Test runs with late-window DISC below 0.8 (range across runs) | 0/100 (0.86-0.99) | |
| Population size, mean over the late window (smallest after the start) | 1,003 (835) | 577 (513) |
| Food standing at the cell moved to, per move | 0.99 | 2.32 |
| Food lost to the cap | 4.9% | 13.5% |
| Intended helps that were unable (pooled) | 1.9% | 2.0% |
| Mean food eaten per individual-generation, ALLC / DISC / ALLD | 1.87 / 1.90 / 2.08 | 2.49 / 2.05 / 2.99 |
| Starved share, ALLC / DISC / ALLD | 0.04 / 0.04 / 0.04 | 0.09 / 0.07 / 0.02 |
| Mean births per individual-generation, ALLC / DISC / ALLD | 0.49 / 0.50 / 0.43 | 0.30 / 0.37 / 0.50 |
| Observers per encounter | 1.44 | 0.67 |
| Donor turns skipped (no occupied neighbour) | 0.3% | 7.2% |
| Assortment, late window: cooperator share among neighbours of cooperators / of defectors | 0.997 / 0.91 | 0.03 / 0.001 |
| Share of capacity empty (mean) | 0.50 | 0.71 |
| Runs dropping below 0.8 after generation 1,000 | 0 | 100 |

Comparison with rung 13 (descriptive, different seeds): test population about 1,003 against 884, shuffled 577 against
390; food lost to the cap 4.9% against 17% (test) and 13.5% against 47% (shuffled); ALLC 0.033 against 0.045, DISC 0.96
against 0.95; cooperator share among neighbours of defectors 0.91 against 0.89 (`../rung13_food_sharing/RESULTS.md`).

**Reading (hedged).** With individuals stepping towards food, every test run met both endpoints and every shuffled
run was below the 0.8 criterion at generation 1,000. Populations were larger than in rung 13 in both arms and much less
food was lost to full cells, which is consistent with movement reducing food accumulation on empty cells; there is no
registered random-movement control in this rung, so this comparison is descriptive. A break-up of cooperator clusters by
foraging was not evident in the measured late-window assortment (cooperators' neighbours were still 99.7%
cooperators). A pass is consistent with recipient-specific consultation contributing under these rules; it does not
isolate reputation accuracy or locality, and does not exclude kin, assortment or local-competition effects or their
interaction with reputations. ALLC counts as cooperative.

**Forecasts (made before data).** Met: 85% (met). Shuffled arm passing either endpoint in more than 20 runs: 3% (no).
Test population above rung 13's 884: 90% (yes, 1,003). Cooperator share among neighbours of defectors above rung 13's
0.89: 60% (yes, 0.91).

**Limits.** Maintenance from a cooperative start over 4,000 generations at this setting (cap 4, option A of rung 13,
option A here, all chosen after screens). Movement is a fixed rule for everyone, not a choice; the multiplier b / c = 3
is assumed; synchronous generations; fixed strategies, not learned behaviour. Not recovery, spread from rare or
indefinite stability.

**What follows (agreed route, 2026-12-01).** Rung 15, death when energy runs out (no synchronous generations); it
needs its own proposal and the user's agreement.
