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
