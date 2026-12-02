# Rung 16a: food as large catches, results (2026-12-02)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-12-01 before the model copy or any registered run; commit
82947f1). Code commit dd3389d. Rung 15's setting, except that the food of a step arrives as 250 catches of 8 units on
random cells (a catch landing on a cell that still holds food is lost). Seeds 5400-5499, 100 test and 100 shuffled
runs, 4,000 steps. The runner returned MET only after `validate()` succeeded. CPU 22.2 hours (100 × 722 s test +
100 × 79 s shuffled; projected 37.2 at launch; launch gate 200; watcher 320); wall time 67 minutes. Summary:
`results.json`; run log and per-run records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |
| Extinct runs | 0 | 0 |

## Reported, not tested

| | Test | Shuffled |
| --- | --- | --- |
| Mean cooperator share over the late window | 0.998 | 0.029 |
| Mean ALLC / DISC / ALLD over the late window | 0.301 / 0.698 / 0.002 | 0.015 / 0.014 / 0.971 |
| Test runs with late-window DISC below 0.8 (range across runs) | 99/100 (0.61-0.80) | |
| Population size, mean over the late window (smallest after the start) | 2,000 (756) | 616 (453) |
| Births per individual per step (turnover); replacement-time proxy | 0.139; 7.2 steps | 0.666; 1.5 steps |
| Background deaths / starvation deaths per individual per step | 0.096 / 0.044 | 0.037 / 0.630 |
| Cumulative births per capacity over the run | 556 | 833 |
| Deaths at an extinction (terminal cleanup) | 0 | 0 |
| Mean food eaten per individual-step, ALLC / DISC / ALLD | 0.94 / 0.94 / 0.96 | 1.91 / 1.62 / 2.72 |
| Starved share, ALLC / DISC / ALLD | 0.04 / 0.04 / 0.09 | 0.39 / 0.34 / 0.64 |
| Mean births per individual-step, ALLC / DISC / ALLD | 0.137 / 0.140 / 0.126 | 0.42 / 0.37 / 0.68 |
| Intended helps that were unable (pooled) | 2.6% | 16.8% |
| Food lost (catch on a cell still holding food) | 6.0% | 16.5% |
| Observers per encounter | 3.50 | 1.03 |
| Assortment, late window: cooperator share among neighbours of cooperators / of defectors | 0.999 / 0.94 | 0.34 / 0.017 |
| Share of capacity empty (mean) | 0.001 | 0.69 |
| Runs dropping below 0.8 after step 1,000 | 0 | 100 |

Comparison with rung 15 (descriptive, different seeds): test late-window population 2,000 in both (smallest 756
against 1,593); starvation deaths 0.044 against 0.017 per individual-step; ALLC 0.30 against 0.079, DISC 0.70 against
0.92; shuffled population about 616 against 1,078, with starvation deaths 0.63 against 0.11 and turnover 0.67 against
0.20 (`../rung15_energy_death/RESULTS.md`).

**Reading (hedged).** With food in catches of 8, every test run met both endpoints and every shuffled run was below
the 0.8 criterion at step 1,000. The test arm again filled the grid, with more starvation than in rung 15 (separate
seeds). In the shuffled arm, where nearly everyone was a defector, starvation deaths per individual-step were about
6 times rung 15's, the population was smaller and about two thirds of the grid was empty. Unconditional cooperators
made up about 30% of the test arm (rung 15: 8%), and late-window DISC was below 0.8 in 99 of 100 test runs; ALLC counts
as cooperative, so the endpoints were met with a large ALLC share. This experiment does not show why ALLC rose. A pass
is consistent with recipient-specific consultation contributing under these rules; it does not isolate reputation
accuracy or locality, and does not exclude kin, assortment or local-competition effects or their interaction with
reputations.

**Forecasts (made before data).** Met: 80% (met). Shuffled arm meeting either endpoint in more than 20 runs: 8% (no).
Shuffled late-window mean cooperator share above 0.01: 60% (yes, 0.029). Test-arm starved share per step between 4%
and 8%: 75% (yes, about 4.4%).

**Limits.** Maintenance from a cooperative start over 4,000 steps at this setting (catch size 8 chosen after a screen;
at catch size 16 the shuffled arm kept 54-61% cooperators in the screen, untested here). Catches are food falling on
cells, not hunted prey: nobody chooses or works to catch them. The multiplier b / c = 3 is assumed; fixed strategies,
not learned behaviour. Not recovery, spread from rare or indefinite stability.

**What follows (roadmap, 2026-12-01).** Rung 16b, help as a 1:1 transfer (no multiplier); it needs its own proposal
and the user's agreement.

**Note added 2026-12-02 (after the registered 17a run; screen-level evidence).** The registered model places a
step's offspring in the frozen layout order of rung 10 (offspring of the ALLD-, then ALLC-, then DISC-founder
lineage), so on a nearly full grid DISC-lineage offspring are placed last and more often away from their parents.
Changing only this order in the screen probe (`../rung17a_evolving_help/probe_placement_order.py`,
`probe_placement_output.txt`; 3 seeds, 400 steps) changed the unconditional share at step 400 from 0.00-0.03
(below the start of 0.10) to 0.12-0.33 (above it in all three seeds, although trajectories varied), closer to the registered model. This is consistent with placement order contributing
substantially to the roughly 30% unconditional share in rungs 16a and 17a; that share should not be read as a result
about reputations or selection on b until the follow-up below. The
verdicts are unaffected (unconditional helpers count as cooperative; shuffled arms collapsed). A follow-up step with
offspring placed in random order is planned (rung 17a2).
