# Rung 9: births into free space, results (2026-12-01)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-12-01 before the model copy or any run; implementation note on
array sizing added before any run). Code commit 27c134b. Rung 8's setting (energy store λ = 0.5, survivor memory,
private views, mutation 0.001, empathy 0.75, food F = 2,000 units per generation, starvation θ = 1) with a variable
population: capacity K = 2,000 slots, survivor target floor(n / 2) among the non-starved, births only into free slots
and only as far as energy budgets allow (cost κ = 4 per birth, no unfunded births), extinction below 3 individuals.
Seeds 4700-4799, 100 test and 100 shuffled runs, 4,000 generations. The runner returned MET only after `validate()`
succeeded. CPU 36.9 hours (projected 37.0; launch gate 200; watcher 320); wall time 1.4 hours. Summary:
`results.json`; run log and per-run records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |
| Extinct runs | 0 | 0 |

## Reported, not tested

| | Test | Shuffled |
| --- | --- | --- |
| Mean cooperator share over the late window | 0.999 | 0.002 |
| Mean ALLC / DISC / ALLD over the late window | 0.018 / 0.981 / 0.001 | 0.001 / 0.001 / 0.998 |
| Population size, mean over the late window | 1,080 | 611 |
| Smallest population in any run | 980 | 578 |
| Share of capacity empty (mean) | 0.46 | 0.69 |
| Total birth budget / free slots (mean) | 0.37 | 0.18 |
| Generations where budgets, not space, limited births | all | all |
| Starved share, ALLC / DISC / ALLD | 0.03 / 0.02 / 0.05 | 0.12 / 0.08 / 0.03 |
| Mean births per individual-generation, ALLC / DISC / ALLD | 0.49 / 0.50 / 0.34 | 0.30 / 0.36 / 0.50 |
| Food per individual-generation (mean) | 1.85 | about 3.3 (ALLD) |
| Unfunded births | 0 | 0 |
| Runs dropping below 0.8 after generation 1,000 | 0 | 100 (from 1,001) |

Comparison with rung 8 (descriptive, different seeds): late-window ALLD 0.001 against 0.002 (`../rung8_starvation/RESULTS.md`);
rung 8's population was fixed at 2,000.

**Reading (hedged).** With births limited by energy and free space, the population settled well below capacity in
every run, and every test run met both endpoints. In every generation of both arms the birth budget, not the number
of free slots, limited births: individuals could fund only about a third of the open slots in the test arm. The
cooperative test arm held about 1,080 individuals, the all-defector shuffled arm about 610; the difference is
consistent with cooperation raising energy income, but the arms differ in the whole strategy mix, so the experiment
does not isolate that cause. Because κ also changed from 1 to 4, differences from rung 8 cannot be attributed to free
space alone. No run went extinct and no population fell below 578.

**Forecasts (made before data).** Met: 70% (met). Test-arm late-window population below 2,000: 85% (yes, 1,080).
Shuffled arm extinct in most runs: 40% (no; none went extinct).

**Limits.** Maintenance from a cooperative start over 4,000 generations at this setting. K is a hard ceiling; after the start no run
exceeded 1,293 individuals (from `data/rung9_counts.npz`); food total fixed; no spatial structure. Not recovery, spread from rare or indefinite stability.

**What follows (pre-registration).** A pass allows a proposal for the next step (movement); it needs the user's
agreement.
