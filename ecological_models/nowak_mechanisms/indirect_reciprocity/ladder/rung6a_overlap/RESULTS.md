# Rung 6a: overlapping generations, results (2026-11-28)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-11-28 before the model copy or any run), with amendment A1 (CPU
limit 40 → 80, agreed before any result; attempt 1 stopped at 0/200 runs, files in `data/attempt1_aborted/`). Code
commit 6a3392d. Rung 5c C2's setting (private views, mutation 0.001 per offspring, empathy p = 0.75) with half the
population replaced each generation (random, strategy-blind survivors; offspring from all parents, mutated); 4,000
generations, endpoints at generation 1,000 and over generations 3,001-4,000 (equal births to rung 5c). Seeds
3700-3799, 100 test and 100 shuffled runs. The runner returned MET only after `validate()` succeeded with zero check
mismatches and sanity violations. CPU 51.3 hours (projected 32.0; limit 80). Summary: `results.json` (fields named
g500 / after_500 refer to generation 1,000).

## Verdict: met (narrowly)

| | Test | Shuffled |
| --- | --- | --- |
| Cooperators ≥ 0.8 at generation 1,000 | 96/100 | 0/100 |
| Mean cooperators ≥ 0.8 over generations 3,001-4,000 | 82/100 | 0/100 |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **82/100** | 0/100 |

## Reported, not tested

| Test arm | Rung 5c C2 (all replaced) | **Rung 6a (half replaced)** |
| --- | --- | --- |
| Runs meeting both endpoints | 92/100 | **82/100** |
| Mean cooperators over the late window | 0.910 | 0.821 |
| Mean ALLC / ALLD over the late window | 0.081 / 0.090 | 0.075 / 0.179 |
| Mean DISC at the early endpoint / over the window | 0.887 / 0.829 | 0.856 / 0.746 |
| Runs with DISC ≥ 0.5 at the early endpoint / over the window | 100 / 92 | 95 / 82 |
| Runs ever below 0.5 cooperators | – | 19 |
| Runs dropping below 0.8 after the early endpoint (median first drop) | 15 (1,358) | 28 (2,454.5) |
| Realised empathetic share; disagreement-penalty ratio (residual disagreement) | 0.75; – | 0.75; 0.61 |
| Mean mutants per run (expected 500 × 4,000 × 0.001 = 2,000) | – | 1,999.9 (1 run outside the 99.9% range; diagnostic) |

Early endpoint: generation 500 for rung 5c, 1,000 for rung 6a. The two experiments used different seeds.

**Reading (hedged).** With overlapping generations, the maintenance criterion was met, but with a smaller margin than
rung 5c C2 (82 against 92 of 100 runs; fresh non-overlapping seeds). More runs eroded late (28 against 15 dropped below 0.8
after the early endpoint), and ALLD was higher over the late window (0.18 against 0.09). This experiment does not say
why; with equal births, half-replacement also doubles the encounters and view resets per birth (registered as part of
the ingredient), and survivors are drawn regardless of payoff.

**Limits.** Maintenance from a cooperative start over a horizon of equal births at this setting; survival is random
and payoff-blind; no ages or survivor memory. Not recovery, spread from rare or indefinite stability.

**What follows (pre-registration).** A pass allows a proposal for the next small ecological step; it needs the user's
agreement. The narrow margin is a reason to keep the next step small.
