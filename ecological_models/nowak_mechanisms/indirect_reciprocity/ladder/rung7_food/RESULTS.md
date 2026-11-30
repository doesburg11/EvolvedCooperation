# Rung 7: food from the environment, results (2026-11-30)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-11-30 before the model copy or any run; amendment A1 to a
sampling-test statistic before any run). Code commit ec167a3. Rung 6d2's setting (N = 2,000, energy store λ = 0.5,
half survives, survivor memory, private views, mutation 0.001, empathy 0.75, births that need energy κ = 1) with food:
each generation 2,000 food units (f = 1 per individual on average), each worth 1 energy, go one at a time to random
individuals. Seeds 4500-4599, 100 test and 100 shuffled runs, 4,000 generations. The runner returned MET only after
`validate()` succeeded (food, budget, births, energy, remap and stored-view checks included). CPU 207.9 hours
(projected 123.9; launch gate 200; watcher 320); wall time 8.0 hours. Summary: `results.json`; run log and per-run
records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |

## Reported, not tested

| Test arm | Rung 6d2 (no food) | **Rung 7 (food f = 1)** |
| --- | --- | --- |
| Runs meeting both endpoints | 100/100 | **100/100** |
| Mean cooperators over the late window | 0.999 | 0.996 |
| Mean ALLC / ALLD over the late window | 0.017 / 0.001 | 0.039 / 0.004 |
| Mean DISC over the late window | 0.98 | 0.96 |
| Runs dropping below 0.8 after generation 1,000 | 0 | 0 |
| Share of individual-generations barred from breeding (budget 0), ALLC / DISC / ALLD | 0.16 / 0.14 / 0.36 | 0.05 / 0.05 / 0.10 |
| Mean births per individual-generation, ALLC / DISC / ALLD | 0.49 / 0.50 / 0.33 | 0.49 / 0.50 / 0.44 |
| Unfunded births | 0 | 0 |
| Mean pre-cost energy at reproduction, ALLC / DISC / ALLD | 1.97 / 2.03 / 1.30 | 3.30 / 3.37 / 2.65 |
| Mean food per individual-generation, ALLC / DISC / ALLD | – | 1.00 / 1.00 / 1.00 |

Shuffled arm: barred shares 0.58 / 0.29 / 0.34 (ALLC / DISC / ALLD; rung 6d2: 0.99 / 0.92 / 1.00), no unfunded
births (rung 6d2: 99.7% unfunded), mean energies 0.81 / 1.96 / 1.18. The comparison with rung 6d2 is descriptive,
across different seeds, not a registered test. Forecast check: the barred ALLD share was lower than rung 6d2's 0.36
(0.10), as forecast.

**Reading (hedged).** With strategy-blind food added to the energy, every test run met both endpoints. Defectors and
unconditional cooperators were somewhat more common over the late window than in rung 6d2 (ALLD 0.004 against 0.001,
ALLC 0.039 against 0.017), but stayed rare. Fewer individuals were barred from breeding than in rung 6d2
(defectors 10% of the time against 36%), and the observed gap in births between defectors and discriminators was
narrower (0.44 against 0.50, previously 0.33 against 0.50). This is consistent with the theory screen's expectation
that strategy-blind income may weaken selection against defectors; the experiment does not isolate that mechanism.
In the shuffled arm no unfunded births were observed, so the fixed-size fallback was not used there either.

**Limits.** Maintenance from a cooperative start over a horizon of equal births at this setting. The population size
is fixed, so the food total does not yet limit population size; survival is random (no starvation). Not recovery,
spread from rare or indefinite stability.

**What follows (pre-registration).** A pass allows a proposal for the next ecological step; it needs the user's
agreement.
