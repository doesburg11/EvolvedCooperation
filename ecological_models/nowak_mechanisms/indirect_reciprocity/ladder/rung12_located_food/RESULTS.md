# Rung 12: food located on cells, results (2026-12-01)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-12-01 before the model copy or any registered run; commit
3951bc2). Code commit 71824fc. Rung 11's setting, except that the 2,000 food units per generation fall on random
cells, each cell's stock is capped at 4 (units above are lost), stocks persist, and each living individual eats its own
cell's whole stock. Seeds 5000-5099, 100 test and 100 shuffled runs, 4,000 generations. The runner returned MET only
after `validate()` succeeded. CPU 4.5 hours (projected 4.1; launch gate 200; watcher 320); wall time 13 minutes.
Summary: `results.json`; run log and per-run records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |
| Extinct runs | 0 | 0 |

## Reported, not tested

| | Test | Shuffled |
| --- | --- | --- |
| Mean cooperator share over the late window | 0.997 | 0.002 |
| Mean ALLC / DISC / ALLD over the late window | 0.029 / 0.969 / 0.003 | 0.001 / 0.001 / 0.998 |
| Test runs with late-window DISC below 0.8 (range across runs) | 0/100 (0.91-0.99) | |
| Population size, mean over the late window (smallest after the start) | 949 (750) | 390 (306) |
| Food lost to the cap / eaten (share of the 2,000 units) | 14% / 86% | 47% / 53% |
| Mean standing stock on the grid (units) | 1,893 | 4,547 |
| Mean food eaten per individual-generation, ALLC / DISC / ALLD | 1.78 / 1.81 / 1.93 | 2.27 / 1.89 / 2.70 |
| Starved share, ALLC / DISC / ALLD | 0.05 / 0.04 / 0.06 | 0.12 / 0.10 / 0.09 |
| Mean births per individual-generation, ALLC / DISC / ALLD | 0.49 / 0.50 / 0.41 | 0.36 / 0.38 / 0.50 |
| Observers per encounter | 1.39 | 0.51 |
| Donor turns skipped (no occupied neighbour) | 0.8% | 16.6% |
| Moves per individual per generation | 1.00 | 1.00 |
| Assortment, late window: cooperator share among neighbours of cooperators / of defectors | 0.998 / 0.92 | 0.10 / 0.002 |
| Share of capacity empty (mean) | 0.53 | 0.80 |
| Runs dropping below 0.8 after generation 1,000 | 0 | 100 |

Comparison with rung 11 (descriptive, different seeds): late-window ALLC 0.03 against 0.20, DISC 0.97 against 0.80,
ALLD 0.003 against 0.004 (`../rung11_local_observation/RESULTS.md`); population about 950 against 1,100 (test) and
390 against 610 (shuffled).

**Reading (hedged).** With food lying on cells and capped stocks, every test run met both endpoints and every shuffled
run was below the 0.8 criterion at generation 1,000. Populations were smaller than in rung 11, more so in the shuffled
arm, which lost almost half the food to cells already at the cap (80% of its cells were empty on average). The rise of unconditional cooperators seen
in rungs 10 and 11 did not appear here (ALLC 0.03, and no test run with DISC below 0.8); this experiment does not show
why, and the comparison is across different seeds and settings. Defectors in the test arm ate slightly more per
individual than cooperators (1.93 against 1.81) yet had fewer births (0.41 against 0.50). The pass is consistent
with recipient-specific consultation contributing under these rules; it does not isolate reputation accuracy or
locality, and does not exclude kin, assortment or local-competition effects or their interaction with reputations.
ALLC counts as cooperative.

**Forecasts (made before data).** Met: 85% (met). Shuffled arm passing either endpoint in more than 20 runs: 3% (no).
Any test-arm extinction: 5% (no). Test-arm late-window mean population below 1,000: 80% (yes, 949).

**Limits.** Maintenance from a cooperative start over 4,000 generations at this setting (cap 4 chosen after a screen
in which caps 1 and 2 went extinct; random-walk movement, no foraging; help is an abstract payoff, not shared food).
Synchronous generations; fixed strategies, not learned behaviour. Not recovery, spread from rare or indefinite
stability.

**What follows (pre-registration).** A pass allows a proposal for the next step; it needs the user's agreement.
