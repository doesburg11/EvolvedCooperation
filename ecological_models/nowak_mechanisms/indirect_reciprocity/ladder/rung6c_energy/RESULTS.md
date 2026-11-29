# Rung 6c: an energy store, results (2026-11-29)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-11-29 before the model copy or any run). Code commit 4eb9af0.
Rung 6b at N = 2,000 (half survives each generation, survivor memory, private views, mutation 0.001 per offspring,
empathy p = 0.75) with an energy store: energy at reproduction = this generation's payoff + 0.5 × the survivor's
previous energy (newborns 0); reproduction weights 1 + s × energy. Seeds 4200-4299, 100 test and 100 shuffled runs,
4,000 generations. The runner returned MET only after `validate()` succeeded with zero check mismatches and sanity
violations (energy and remap checks included). CPU 204.7 hours (projected 126.9; launch gate 200; watcher 320); wall
time 7.9 hours. Summary: `results.json`; run log and per-run records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Cooperators ≥ 0.8 at generation 1,000 | 100/100 | 0/100 |
| Mean cooperators ≥ 0.8 over generations 3,001-4,000 | 100/100 | 0/100 |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 |

## Reported, not tested

| Test arm | Rung 6b, N = 2,000 (no energy) | **Rung 6c (energy store)** |
| --- | --- | --- |
| Runs meeting both endpoints | 98/100 | **100/100** |
| Mean cooperators over the late window | 0.967 | 0.990 |
| Mean ALLC / ALLD over the late window | 0.085 / 0.033 | 0.076 / 0.010 |
| Mean DISC over the late window | 0.88 | 0.91 |
| Runs dropping below 0.8 after generation 1,000 | 3 | 1 |
| Runs ever below 0.5 cooperators | 2 | 0 |
| Carried views about ALLD that are good | 0.29 | 0.15 |
| Mean energy at reproduction ALLC / DISC / ALLD | – | 2.12 / 2.19 / 1.56 |
| Shuffled arm: mean energy ALLC / DISC / ALLD | – | −0.73 / 0.33 / 0.05 |

The comparison with rung 6b at N = 2,000 is descriptive, across different seeds, not a registered test.

**Reading (hedged).** In the energy-store test arm, all 100 runs met both registered cooperator-fraction endpoints,
and defectors were rarer late in the runs than without it (0.010 against 0.033 of the population). Discriminators
carried the most reproduction energy and defectors the least (2.19 against 1.56); this pattern is compatible with the
store weighting recent and carried payoffs, but the experiment does not identify that mechanism. In the shuffled arm,
where the link between a donor's record and its recipient was disrupted, defectors dominated late in the runs and
cooperators' mean energy was low or negative. This is consistent with the theory screen (a small gain at μ = 0.001).

**Limits.** Maintenance from a cooperative start over a horizon of equal births at this setting. Energy only changes
reproduction weights; survival is random and independent of energy, and births do not cost energy yet. Not recovery,
spread from rare or indefinite stability.

**What follows (pre-registration).** A pass allows a proposal for the next small ecological step (for example, births
that need energy); it needs the user's agreement.
