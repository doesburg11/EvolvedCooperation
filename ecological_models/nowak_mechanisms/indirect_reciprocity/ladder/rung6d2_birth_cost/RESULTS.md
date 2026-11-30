# Rung 6d2: births that need energy, results (2026-11-30)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-11-29 before the model copy or any run). Code commit 6ef2125.
Rung 6d1's setting (N = 2,000, energy store λ = 0.5, half survives, survivor memory, private views, mutation 0.001,
empathy 0.75, parents drawn individually) with births that need energy: each parent can have floor(E / κ) offspring
and pays κ = 1 per birth; if no one can pay, the remaining births are unfunded (drawn from all by weight, no cost).
Seeds 4400-4499, 100 test and 100 shuffled runs, 4,000 generations. The runner returned MET only after `validate()`
succeeded (budget, births, energy, remap and stored-view checks included). CPU 206.1 hours (projected 124.8; launch
gate 200; watcher 320); wall time 8.0 hours. Summary: `results.json`; run log and per-run records in `data/` (not
committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |

## Reported, not tested

| Test arm | Rung 6c (no birth cost) | **Rung 6d2 (births need energy)** |
| --- | --- | --- |
| Runs meeting both endpoints | 100/100 | **100/100** |
| Mean cooperators over the late window | 0.990 | 0.999 |
| Mean ALLC / ALLD over the late window | 0.076 / 0.010 | 0.017 / 0.001 |
| Mean DISC over the late window | 0.91 | 0.98 |
| Runs dropping below 0.8 after generation 1,000 | 1 | 0 |
| Share of individual-generations barred from breeding (budget 0), ALLC / DISC / ALLD | – | 0.16 / 0.14 / 0.36 |
| Mean births per individual-generation, ALLC / DISC / ALLD | – | 0.49 / 0.50 / 0.33 |
| Unfunded births | – | 0 |
| Mean pre-cost energy at reproduction, ALLC / DISC / ALLD | 2.12 / 2.19 / 1.56 | 1.97 / 2.03 / 1.30 |

Shuffled arm: barred shares 0.99 / 0.92 / 1.00 (ALLC / DISC / ALLD), 398,946,600 of 400,000,000 births unfunded (99.7%),
mean energies −1.09 / −0.38 / 0.03. The comparison with rung 6c is descriptive, across different
seeds, not a registered test.

**Reading (hedged).** With births that need energy, every test run met both endpoints, and defectors and
unconditional cooperators were less common over the late window than in rung 6c (ALLD 0.001, ALLC 0.017, against
0.010 and 0.076).
In the cooperative state no birth was unfunded, and defectors were barred from breeding about 2.5 times as often as
discriminators (36% against 14% of individual-generations), with fewer births per individual (0.33 against 0.50).
This is consistent with the pre-registered expectation that the rule would bar defectors more often than
cooperators; the experiment does not isolate that mechanism. In the shuffled arm, where late-window cooperation was low, almost all
births were unfunded and the population remained at its fixed size under the pre-registered shortfall rule. Births
into free space are outside this step.

**Limits.** Maintenance from a cooperative start over a horizon of equal births at this setting. The population size
is fixed (unfunded births fill any shortfall); survival is random. Not recovery, spread from rare or indefinite
stability.

**What follows (pre-registration).** A pass allows a proposal for the next ecological step; it needs the user's
agreement.
