# Rung 6d1: parents drawn individually, results (2026-11-29)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-11-29 before the model copy or any run; small regression check by
the user's choice). Code commit 726eb10. Rung 6c's setting (N = 2,000, energy store λ = 0.5, half survives, survivor
memory, private views, mutation 0.001, empathy 0.75) with offspring drawn parent by parent. Seeds 4300-4319, 20 test
and 20 shuffled runs, 4,000 generations. The runner returned MET only after `validate()` succeeded (births, energy,
remap and stored-view checks included). CPU 38.3 hours (projected 25.1; launch gate 40; watcher 64); wall time 1.8
hours. Summary: `results.json`; run log and per-run records in `data/` (not committed).

## Verdict: met (regression check)

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 16/20, shuffled ≤ 4/20 on each) | **20/20** | 0/20 and 0/20 |

| Test arm | Rung 6c (100 + 100 runs) | **Rung 6d1 (20 + 20 runs)** |
| --- | --- | --- |
| Runs meeting both endpoints | 100/100 | 20/20 |
| Mean cooperators over the late window | 0.990 | 0.991 |
| Mean ALLC / ALLD over the late window | 0.076 / 0.010 | 0.081 / 0.009 |
| Mean energy at reproduction ALLC / DISC / ALLD | 2.12 / 2.19 / 1.56 | 2.12 / 2.19 / 1.55 |

**Births per individual per generation (new, test arm).** Shares with 0 / 1 / 2 / 3 / 4+ births: ALLC 0.61 / 0.30 /
0.08 / 0.01 / 0.002, DISC 0.61 / 0.30 / 0.08 / 0.01 / 0.002, ALLD 0.62 / 0.30 / 0.07 / 0.01 / 0.001; mean births
0.50 (ALLC and DISC) and 0.48 (ALLD); the maximum in any generation was 8.

**Reading (hedged).** The new sampling met the regression criterion, and the summaries are close to rung 6c's. With
20 runs per arm this is a coarse check; the sampling equivalence rests on the tests, not on this run. The births
distribution is what step 6d2 needs: most individuals have no or one offspring per generation, about 9% have two or
more, and the most in any generation was 8.

**What follows (pre-registration).** A pass allows step 6d2 (a birth cost with an "enough energy" rule), which needs
its own theory screen, pre-registration and the user's agreement.
