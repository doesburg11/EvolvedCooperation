# Rung 6b: survivor memory, results (2026-11-28)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-11-28 before the model copy or any run). Code commit 0a29cac.
Rung 6a's setting (half the population survives each generation; private views, mutation 0.001 per offspring,
empathy p = 0.75) with survivors keeping their views of other survivors; 4,000 generations, endpoints at generation
1,000 and over generations 3,001-4,000; seeds 3800-3899, 100 test and 100 shuffled runs. The runner returned MET only
after `validate()` succeeded with zero check mismatches and sanity violations (the remap check included). CPU 51.8
hours (projected 32.7; launch gate 50; limit 80). Run log and per-run records: `data/run.log`, `data/rung6b_runs.csv`,
`data/runs/` (not committed). Summary: `results.json` (fields named g500 / after_500 refer to
generation 1,000).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Cooperators ≥ 0.8 at generation 1,000 | 97/100 | 0/100 |
| Mean cooperators ≥ 0.8 over generations 3,001-4,000 | 82/100 | 0/100 |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **82/100** | 0/100 |

## Reported, not tested

| Test arm | Rung 6a (no memory) | **Rung 6b (survivor memory)** |
| --- | --- | --- |
| Runs meeting both endpoints | 82/100 | **82/100** |
| Mean cooperators over the late window | 0.821 | 0.821 |
| Mean ALLC / ALLD over the late window | 0.075 / 0.179 | 0.068 / 0.179 |
| Mean DISC at generation 1,000 / over the window | 0.856 / 0.746 | 0.877 / 0.753 |
| Runs dropping below 0.8 after generation 1,000 (median first drop) | 28 (2,454.5) | 27 (1,886) |
| Runs ever below 0.5 cooperators | 19 | 18 |
| Share of carried views that are good, about ALLC / DISC / ALLD | – | 0.90 / 0.88 / 0.44 |
| Shuffled arm, same shares | – | 0.93 / 0.76 / 0.50 |

The comparison with rung 6a is descriptive, across different seeds, not a registered test.

**Reading (hedged).** Survivor memory carried some bad views about ALLD into later generations: carried views about
ALLD were good only 44% of the time, against about 90% for ALLC. This is consistent with reputation persistence under
the memory rule. In these descriptive comparisons, memory produced the same registered pass count as no memory (82/100
runs met both endpoints in each) and nearly the same late composition. This is consistent with the theory screen's
near-equality at μ = 0.001; the screen showed a difference at μ = 0.004, which was not tested here, and the screen has
not predicted simulated pass rates. Why the late erosion seen since rung 6a
persists is not answered by this step.

**Limits.** Maintenance from a cooperative start over a horizon of equal births at this setting. Survival is random
and payoff-blind; only survivor-survivor views persist; newborn-held and newborn-targeted views start good. Not
recovery, spread from rare or indefinite stability.

**What follows (pre-registration).** A pass allows a proposal for the next small ecological step; it needs the user's
agreement.

## Post-hoc diagnosis of the late erosion (2026-11-28, not registered, no new runs)

`diagnose_erosion_5c_6a_6b.py` compares the eroded test runs (late-window mean below 0.8) of rung 5c C2, 6a and 6b.
Times are in rung-5c generations (6a/6b generations halved: equal births). Mean ALLC / DISC / ALLD before the first
drop below 0.8 after the early endpoint:

| Before the drop | 400 | 200 | 100 | 50 | 0 |
| --- | --- | --- | --- | --- | --- |
| 5c C2 (8 eroded) | 0.16 / 0.82 / 0.03 | 0.18 / 0.80 / 0.03 | 0.27 / 0.71 / 0.02 | 0.39 / 0.55 / 0.07 | 0.33 / 0.46 / 0.21 |
| 6a (18 eroded) | 0.12 / 0.86 / 0.01 | 0.15 / 0.76 / 0.08 | 0.21 / 0.65 / 0.14 | 0.24 / 0.54 / 0.22 | 0.23 / 0.39 / 0.38 |
| 6b (18 eroded) | 0.11 / 0.87 / 0.02 | 0.22 / 0.71 / 0.07 | 0.30 / 0.56 / 0.14 | 0.33 / 0.47 / 0.20 | 0.28 / 0.38 / 0.34 |

Collapse from below 0.8 to below 0.5 took a median of 48 (5c), 33 (6a) and 43 (6b) rung-5c generations; no eroded
run recovered. In the runs that held, the 99th percentile of the ALLD share over the late window was 0.10 (5c), 0.15
(6a) and 0.09 (6b).

**Reading (descriptive, hedged).** In rung 5c the eroded runs showed the two-phase pattern (ALLC rising while ALLD
stays rare, then ALLD). With overlapping generations, ALLD already rose from about 200 rung-5c generations before the
drop, alongside ALLC, and the final collapse was faster. A candidate explanation, not tested: with overlapping
generations, strategy frequencies drift more per birth than under Wright-Fisher replacement (as in a Moran process),
so chance excursions of ALLD are larger; the higher ALLD 99th percentile in 6a's held runs is consistent with this,
but 6b's is not. Survivor memory did not change the pattern.
