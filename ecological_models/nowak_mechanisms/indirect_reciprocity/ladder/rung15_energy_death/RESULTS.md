# Rung 15: death by starvation or background risk, results (2026-12-01)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-12-01 before the model copy or any registered run; commit
2fea8d3). Code commit 4e9d916. Rung 14's setting without the survivor target floor(n / 2): every non-starved
individual survives a step with probability 0.9 (background death 0.1); starved individuals die as before. Seeds
5300-5399, 100 test and 100 shuffled runs, 4,000 steps. The runner returned MET only after `validate()` succeeded. CPU
24.9 hours (100 × 661 s test + 100 × 236 s shuffled; projected 18.4 at launch; launch gate 200; watcher 320); wall time
61 minutes. Summary: `results.json`; run log and per-run records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |
| Extinct runs | 0 | 0 |

## Reported, not tested

| | Test | Shuffled |
| --- | --- | --- |
| Mean cooperator share over the late window | 0.999 | 0.0005 |
| Mean ALLC / DISC / ALLD over the late window | 0.079 / 0.920 / 0.001 | 0.0002 / 0.0002 / 0.9995 |
| Test runs with late-window DISC below 0.8 (range across runs) | 0/100 (0.81-0.99) | |
| Population size, mean over the late window (smallest after the start) | 2,000 (1,593) | 1,078 (994) |
| Births per individual per step (turnover); replacement-time proxy | 0.116; 8.7 steps | 0.197; 5.1 steps |
| Background deaths / starvation deaths per individual per step | 0.098 / 0.017 | 0.089 / 0.108 |
| Cumulative births per capacity over the run | 462 | 428 |
| Deaths at an extinction (terminal cleanup) | 0 | 0 |
| Mean food eaten per individual-step, ALLC / DISC / ALLD | 1.00 / 1.00 / 1.00 | 1.12 / 1.03 / 1.78 |
| Starved share, ALLC / DISC / ALLD | 0.02 / 0.02 / 0.03 | 0.12 / 0.08 / 0.11 |
| Mean births per individual-step, ALLC / DISC / ALLD | 0.114 / 0.116 / 0.071 | 0.125 / 0.124 / 0.198 |
| Intended helps that were unable (pooled) | 1.0% | 2.1% |
| Food lost to the cap | 0.4% | 3.9% |
| Observers per encounter | 3.50 | 1.59 |
| Assortment, late window: cooperator share among neighbours of cooperators / of defectors | 0.999 / 0.97 | 0.005 / 0.0005 |
| Share of capacity empty (mean) | 0.00 | 0.46 |
| Runs dropping below 0.8 after step 1,000 | 0 | 100 |

Comparison with rung 14 (descriptive, different seeds): test late-window mean population 2,000 (full capacity;
smallest 1,593) against about 1,003,
shuffled about 1,078 against 577; turnover about 0.12 births per individual per step against about 0.5; ALLC 0.079
against 0.033, DISC 0.92 against 0.96 (`../rung14_foraging/RESULTS.md`).

**Reading (hedged).** Without a survivor target, every test run met both endpoints and every shuffled run was below
the 0.8 criterion at step 1,000. In the test arm the late-window mean population was at full capacity (smallest after the start 1,593) and most deaths were background deaths (0.098
against 0.017 starvation deaths per individual-step); in the shuffled arm starvation caused more deaths than the
background risk (0.108 against 0.089) and about half of the cells were empty. Turnover was about a quarter of rung
14's, so the run held about 460 births per capacity rather than an estimated 2,000 (0.5 × 4,000). Unconditional cooperators were more common
than in rung 14 (0.079 against 0.033, other seeds); this experiment does not show why. A pass is consistent with
recipient-specific consultation contributing under these rules; it does not isolate reputation accuracy or locality,
and does not exclude kin, assortment or local-competition effects or their interaction with reputations. ALLC counts as
cooperative.

**Forecasts (made before data).** Met: 85% (met). Shuffled arm passing either endpoint in more than 20 runs: 3% (no).
Test-arm late-window mean population at least 1,990: 85% (yes, 2,000). Test-arm turnover between 0.08 and 0.16 births
per individual per step: 75% (yes, 0.116).

**Limits.** Maintenance from a cooperative start over 4,000 steps at this setting (background death 0.1 chosen after a
screen in which starvation alone nearly stopped births; earlier screened choices as before). Individuals can reproduce
in the step they die. The multiplier b / c = 3 is assumed; fixed strategies, not learned behaviour. Not recovery,
spread from rare or indefinite stability.

**What follows (agreed route, 2026-12-01).** Rung 16, prey as large catches; it needs its own proposal and the user's
agreement.
