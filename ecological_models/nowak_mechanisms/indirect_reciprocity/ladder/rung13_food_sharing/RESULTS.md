# Rung 13: help paid from stored food, results (2026-12-01)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-12-01 before the model copy or any registered run; commit
3826973). Code commit d11c902. Rung 12's setting, except that individuals eat before play, a help moves c / k = 0.1
from the donor's store to the recipient as b / k = 0.3, a donor whose store is below 0.1 cannot help, and observers
cannot tell such inability from a refusal (option A). Seeds 5100-5199, 100 test and 100 shuffled runs, 4,000
generations. The runner returned MET only after `validate()` succeeded. CPU 5.1 hours (100 × 147 s test + 100 × 35 s
shuffled; projected 8.2 at launch; launch gate 200; watcher 320); wall time 16 minutes. Summary: `results.json`; run log and per-run records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |
| Extinct runs | 0 | 0 |

## Reported, not tested

| | Test | Shuffled |
| --- | --- | --- |
| Mean cooperator share over the late window | 0.996 | 0.002 |
| Mean ALLC / DISC / ALLD over the late window | 0.045 / 0.951 / 0.004 | 0.001 / 0.001 / 0.998 |
| Test runs with late-window DISC below 0.8 (range across runs) | 0/100 (0.85-0.99) | |
| Population size, mean over the late window (smallest after the start) | 884 (656) | 390 (310) |
| Intended helps that were unable (pooled; ALLC / DISC) | 2.4% (2.2% / 2.5%) | 3.4% (4.3% / 3.2%) |
| Food lost to the cap | 17% | 47% |
| Mean energy per individual-generation, ALLC / DISC / ALLD | 3.97 / 3.99 / 3.60 | 3.23 / 3.45 / 2.97 |
| Mean food eaten per individual-generation, ALLC / DISC / ALLD | 1.85 / 1.89 / 2.05 | 2.27 / 1.95 / 2.70 |
| Starved share, ALLC / DISC / ALLD | 0.05 / 0.05 / 0.06 | 0.13 / 0.10 / 0.09 |
| Mean births per individual-generation, ALLC / DISC / ALLD | 0.49 / 0.50 / 0.43 | 0.36 / 0.39 / 0.50 |
| Observers per encounter | 1.28 | 0.51 |
| Donor turns skipped (no occupied neighbour) | 1.2% | 16.6% |
| Assortment, late window: cooperator share among neighbours of cooperators / of defectors | 0.997 / 0.89 | 0.09 / 0.002 |
| Share of capacity empty (mean) | 0.56 | 0.80 |
| Runs dropping below 0.8 after generation 1,000 | 0 | 100 |

Comparison with rung 12 (descriptive, different seeds): late-window ALLC 0.045 against 0.029, DISC 0.95 against 0.97
(`../rung12_located_food/RESULTS.md`); test population about 884 against 949; shuffled about 390 in both.

**Reading (hedged).** With help paid from real stored energy, every test run met both endpoints and every shuffled
run was below the 0.8 criterion at generation 1,000. About 2.4% of intended helps in the test arm failed because the
donor had too little stored food; observers judged these as refusals, and all test runs maintained cooperation despite these failures.
The test population was smaller than in rung 12 (884 against 949); one possible reading is that donors now pay out of
the energy they need for survival and births, but this experiment does not separate that from the changed timing
(eating before play). A pass is consistent with recipient-specific consultation contributing under these rules; it
does not isolate reputation accuracy or locality, and does not exclude kin, assortment or local-competition effects
or their interaction with reputations. ALLC counts as cooperative.

**Forecasts (made before data).** Met: 85% (met). Shuffled arm passing either endpoint in more than 20 runs: 3% (no).
Unable share of intended helps in the test arm between 1% and 5%: 75% (yes, 2.4%). Test-arm late-window mean
population below rung 12's 949: 85% (yes, 884).

**Limits.** Maintenance from a cooperative start over 4,000 generations at this setting (cap 4 and option A chosen
after screens). The multiplier b / c = 3 is assumed, not derived from the ecology; each help creates 0.2 units of
stored energy. Random-walk movement, synchronous generations, fixed strategies, not learned behaviour. Not recovery,
spread from rare or indefinite stability.

**What follows (agreed route, 2026-12-01).** A side check of spread from rare on this setting, then rung 14
(foraging movement); each needs its own proposal and the user's agreement.
