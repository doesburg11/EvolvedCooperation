# Rung 8: starvation, results (2026-12-01)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-11-30 before the model copy or any run; amendment A1: attempt 1
stopped 7 seconds after launch, 0 runs finished, because the machine was loaded by another job; attempt 2 reran the
frozen design). Code commit bef557e. Rung 7's setting (N = 2,000, energy store λ = 0.5, survivor memory, private
views, mutation 0.001, empathy 0.75, births that need energy κ = 1, food f = 1) with starvation: an individual whose
energy at reproduction is below θ = 1 is starved and cannot survive; the N / 2 survivors are drawn at random among the
non-starved (all of them if there are no more than N / 2). Seeds 4600-4699, 100 test and 100 shuffled runs, 4,000
generations. The runner returned MET only after `validate()` succeeded (starvation, survivor, food, budget, births,
energy, remap and stored-view checks included). CPU 205.6 hours (projected 124.5; launch gate 200; watcher 320);
wall time 8.0 hours. Summary: `results.json`; run log and per-run records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |

## Reported, not tested

| Test arm | Rung 7 (no starvation) | **Rung 8 (starvation θ = 1)** |
| --- | --- | --- |
| Runs meeting both endpoints | 100/100 | **100/100** |
| Mean cooperators over the late window | 0.996 | 0.998 |
| Mean ALLC / ALLD over the late window | 0.039 / 0.004 | 0.027 / 0.002 |
| Mean DISC over the late window | 0.96 | 0.97 |
| Runs dropping below 0.8 after generation 1,000 | 0 | 0 |
| Starved share (energy below θ), ALLC / DISC / ALLD | – | 0.05 / 0.05 / 0.11 |
| Generations with more than half the population starved | – | 0 |
| Mean births per individual-generation, ALLC / DISC / ALLD | 0.49 / 0.50 / 0.44 | 0.49 / 0.50 / 0.44 |
| Unfunded births (with a starved parent) | 0 | 0 (0) |
| Mean pre-cost energy at reproduction, ALLC / DISC / ALLD | 3.30 / 3.37 / 2.65 | 3.33 / 3.40 / 2.64 |

With θ = κ = 1 the starved individuals are exactly those with a zero birth budget (they cannot fund births), so the
starved shares equal the zero-budget shares; no unfunded births occurred, so no starved individual became a parent. Shuffled arm: starved shares 0.52 / 0.25 / 0.32 (ALLC / DISC / ALLD), no generation with more than half
starved, no unfunded births. The comparison with rung 7 is descriptive, across different seeds, not a registered test.

**Reading (hedged).** With energy-dependent survival added, every test run met both endpoints. Defectors were starved
about twice as often as discriminators (11% against 5% of individual-generations), and late-window ALLD was 0.002
against rung 7's 0.004 on other seeds; the experiment does not show that starvation caused this difference. Starvation
never affected more than half the population, so the survivors were always drawn at random among the non-starved;
the population size is fixed by design.

**Limits.** Maintenance from a cooperative start over a horizon of equal births at this setting. Fixed population
size: starvation changes who survives, not how many. Not recovery, spread from rare or indefinite stability.

**What follows (pre-registration).** A pass allows a proposal for the next step (births into free space); it needs
the user's agreement.
