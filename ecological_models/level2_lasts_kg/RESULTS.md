# Kanwal & Gardner lasts test: results

Two attempts. **Attempt 2 (registration R2, 2026-12-21): lasts PASSED in the primary cell against both named
invaders; "level 2 at 1,000 breeders", passed at the second attempt.** Attempt 1 (registration D2, the same day):
inconclusive, stopped at its budget check (below). Both are reported together, as R2 registered.

# Attempt 2 (registration R2)

Registration: [README.md](README.md), section "Registration R2" (approved by the user 2026-12-21), with everything else
as in D2 and its implementation notes. Code at commit 740d15c (`density_dependent_dispersal/kg_lasts.py`,
`run_lasts_test.py`, attempt 2; code_sha 00cf0ffceb971305). Run 2026-12-21, 14:28-18:23, user unit `kg-lasts-r2`,
30 workers:

    for st in burnin stage0 part2 analyse; do
      ./.conda/bin/python -m ecological_models.density_dependent_dispersal.run_lasts_test $st 2; done

Raw output: `~/simulation_results/kg_lasts_r2/` (not in the repository). Summaries:
[`density_dependent_dispersal/data/lasts_r2/`](../density_dependent_dispersal/data/lasts_r2/) (`burnin.json`,
`stage0.json`, `first_look.json`, `interim.json`, `verdict.json`).

## Verdict (2026-12-21)

**Primary cell (n = 2, c = 0.8): lasts passed against D0 (unconditional defectors) and against Dhalf (half-helpers);
all four registered criteria met for both.** Label: **level 2 at 1,000 breeders, passed at the second attempt.** With
arises passed at 50,000 breeders ([`../level3_arises/`](../level3_arises/RESULTS.md)) and a dilemma shown there, the
model's grade becomes level 2 with a dilemma. It is **not level 1**: arises and lasts were tested at different
population sizes, and no run had defectors arising by continuing mutation.

Secondary cell (n = 5, reported, does not change the label): passed against D0; **failed against Dhalf on criterion
(a)**: half-helpers did not grow more slowly than markers by generation 50 (R 1.05, 95% interval 1.008-1.10), although
they fixed less often (16 against 54, p 3e-6).

All trials ran to their registered K; no budget stop (the projections at the half-K checks were 77-79 CPU-hours
against the threshold of 250); no futility stop; no refills; residents stationary in both cells. Compute: about
95 CPU-hours (burn-ins and references 1.6, Stage 0 5.3, Part 2 88.1, of which 47.2 in n = 2, X, D0).

**The interim results were looked at**: the first look at 10% (15:46, reported to the user, who let the run continue),
and the four futility and budget checks at half K (16:21, all CONTINUE). No test, bar or setting was changed.

**How far this reaches (hedged).** Within this model at 1,000 breeders, a resident population with evolved helping
(mean z about 0.38 at n = 2) kept out rare unconditional defectors and half-helpers better than neutral markers were
kept, and with juveniles shuffled across patches the same invaders spread. The shuffle removes relatedness among
patch-mates but also changes kin competition and drift, and in the shuffled arm helping among the residents declines by itself (mutation off), so the control tests invasion
during the collapse of a helping population, not into a stable one (as registered). This is consistent with kin
structure protecting helping, without isolating relatedness as the cause. The second attempt was chosen after attempt 1's partial counts pointed
the same way (disclosed in R2). The model has a fixed number of breeders, no energy and no movement.

A figure of the T arm's invader-to-marker ratio in both cells, next to the level-1 test, is in
[`../level1_kg/RESULTS.md`](../level1_kg/RESULTS.md) (contrast with five breeders per patch; site Display 13).

## Gates

| Gate | Registered | Outcome |
|---|---|---|
| Size gate: each burn-in's mean z over its last 5,000 generations within 0.05 of 0.384 (n = 2) / 0.306 (n = 5) | stop if missed | **passed**: 0.376-0.387 and 0.300-0.318 |
| Stationarity: every 1,000-generation window of the 200,000-generation reference at least start - 0.05 | T verdict inconclusive if missed | **passed** in both cells; narrowest margin 0.016 (n = 2, burn-in 634: start 0.399, lowest window 0.365) |
| Stage 0: at most 1% censored, at least 10 fixations per cell-arm | (b), (c2) inconclusive if missed | **passed** in all four: 40-43 fixations, at most 1 censored (n = 2, X) |

Residents (burn-ins 630-634 and 640-644): 69-77% of patch-mate pairs carry the same z value; 125-168 distinct z values
per burn-in.

Stage 0, per-founder fixation rate (×10⁻³, estimate [lower 95% bound]) and K: n = 2, T 0.95 [0.68], K 59,000;
n = 2, X 1.61 [1.17], K 35,000; n = 5, T 1.08 [0.78], K 52,000; n = 5, X 0.80 [0.58], K 70,000. No K reduction.

## Part 2 (all K trials)

f_I, f_M invader and marker fixations; u censored; R growth (invader / marker breeders at generation 50, all trials)
with its 95% bootstrap interval; p one-sided exact binomial on f_I of f_I + f_M (T: fewer; X: more). No refills; no
0/0 bootstrap resamples.

| Cell, invader | Arm | Trials | f_I | f_M | u | R [95%] | p | Verdict |
|---|---|---|---|---|---|---|---|---|
| **n = 2, D0** | T | 59,000 | 0 | 64 | 0 | 0.26 [0.25, 0.27] | 5e-20 | **passed** |
| | X | 35,000 | 407 | 38 | 54 | 9.3 [7.8, 11.2] | 2e-79 | |
| **n = 2, Dhalf** | T | 59,000 | 12 | 60 | 0 | 0.90 [0.86, 0.94] | 4e-9 | **passed** |
| | X | 35,000 | 126 | 34 | 5 | 2.6 [2.2, 3.3] | 6e-14 | |
| n = 5, D0 | T | 52,000 | 0 | 51 | 0 | 0.62 [0.60, 0.65] | 4e-16 | passed |
| | X | 70,000 | 1,444 | 82 | 0 | 6.7 [6.2, 7.3] | <1e-300 | |
| n = 5, Dhalf | T | 52,000 | 16 | 54 | 0 | 1.05 [1.008, 1.10] | 3e-6 | failed: (a) |
| | X | 70,000 | 284 | 61 | 0 | 2.3 [2.1, 2.5] | 8e-36 | |

Censoring bounds: no T trial was censored; in X, counting every censored trial as a marker fixation leaves 407 against
92 and 126 against 39, still significant. Every criterion therefore holds under its bound.

## Predictions vs outcome

| Forecast | Predicted | Outcome |
|---|---|---|
| Size gate passes (R2) | 95% | passed |
| Stationarity in the primary cell (R2) | 80% | passed |
| Stage 0 resolves (R2) | 95% | passed |
| No budget stop at 250 CPU-hours (R2) | 85% | no stop (about 95 CPU-hours used) |
| D0, primary cell: (a) / (b) / (c1), (c2) (R2) | 98% / 95% / 98% | passed / passed / passed |
| Dhalf, primary cell: (a) / (b) / (c1), (c2) (R2) | 90% / 90% / 95% | passed / passed / passed |
| Lasts passed against D0 and Dhalf, primary cell (R2) | 55% | **passed** |
| Lasts passed against D0, primary cell (R2) | 65% | **passed** |
| Same, at the first look (15:46, not registered) | 72% (both), 80% (D0) | passed |
| Same, D2 before any data (attempt 1) | 25% (both), 40% (D0) | attempt 1 inconclusive; passed at attempt 2 |

The forecasts were subjective; one outcome cannot show whether they were calibrated. D2's 25% was made before any
data and did not foresee the budget problem; R2's 55% was set after seeing attempt 1's partial counts.

## Status

R2 was registered as the last attempt. With the pass, the Kanwal & Gardner lasts test is complete: level 2 at 1,000
breeders (primary cell), with the secondary cell's half-helper result reported as failed on growth. No further runs are
planned; a level-1 run (arises and lasts in the same setting, with defectors arising by mutation) would be a new
registration and needs the user's approval.

# Attempt 1 (registration D2)

Registration: [README.md](README.md) (D2, approved 2026-12-21, with implementation notes). Code at commit 1fa17da
(`density_dependent_dispersal/kg_lasts.py`, `run_lasts_test.py`; code_sha 8b5deadeb330d956). Run 2026-12-21,
10:56-14:13, user unit `kg-lasts`, 30 workers:

    for st in burnin stage0 part2 analyse; do
      ./.conda/bin/python -m ecological_models.density_dependent_dispersal.run_lasts_test $st; done

Raw output: `~/simulation_results/kg_lasts/` (not in the repository). Summaries:
[`density_dependent_dispersal/data/lasts/`](../density_dependent_dispersal/data/lasts/) (`burnin.json`, `stage0.json`,
`first_look.json`, `interim.json`, `verdict.json`).

## Verdict, attempt 1 (2026-12-21)

**Inconclusive: stopped at the registered budget check.** No level-2 label. Every combination of cell, arm and invader
was stopped before its registered number of trials K, so by the registered rule (README, implementation note 8) every
criterion is inconclusive, in both cells and against both invaders. The model's grade stays **level 3 with a dilemma**
(arises passed at 50,000 breeders, [`../level3_arises/`](../level3_arises/RESULTS.md)); lasts: inconclusive.

Why it stopped: at half K of the first T combination (n = 2, D0, 13:51), the budget check projected 163 CPU-hours
against the registered 150 and stopped all launching (jobs already running were finished and kept). The cost came from
the **control arm**: in n = 2, X, D0, some trials neither fixed nor were lost within 200,000 generations (63 censored),
so that combination cost about 7.4 CPU-seconds per trial, against 0.19 for Stage 0's neutral trials in the same cell-arm,
on which K and the budget were planned. Total compute actually used: 85 CPU-hours (burn-ins and references 1.6, Stage 0
5.8, Part 2 77.8, of which 57.1 in n = 2, X, D0).

**The interim results were looked at** before the stop: the first look at 10% (13:06, reported to the user, who chose
to continue) and the futility check of n = 2, T, D0 (CONTINUE: 0 invader against 35 marker fixations, R_T 0.24). No
test, bar or setting was changed.

## Gates

| Gate | Registered | Outcome |
|---|---|---|
| Size gate: each burn-in's mean z over its last 5,000 generations within 0.05 of 0.384 (n = 2) / 0.306 (n = 5) | stop if missed | **passed**: 0.379-0.389 and 0.304-0.311 |
| Stationarity: every 1,000-generation window of the 200,000-generation reference (T, mutation off) at least start - 0.05 | T verdict inconclusive if missed | **passed** in both cells; narrowest: n = 2, burn-in 614, start 0.399, lowest window 0.351 (floor 0.349) |
| Stage 0: at most 1% censored, at least 10 fixations per cell-arm | (b), (c2) inconclusive if missed | **passed** in all four: 40-44 fixations, 0 censored |

Residents (1,000 breeders, 20,000 generations, all genes mutating): about 72% of patch-mate pairs carry the same z
value (0.70-0.76 per burn-in); 116-160 distinct z values per burn-in.

Stage 0 (two neutral markers per trial): per-founder fixation rate (×10⁻³, estimate [lower 95% bound]) 0.77 [0.55]
(n = 2, T), 1.02 [0.73] (n = 2, X), 0.93 [0.67] (n = 5, T), 0.95 [0.69] (n = 5, X), consistent with 1/1,000 for a
neutral lineage. K: 73,000, 55,000, 61,000, 58,000 trials per invader (power about 0.80 at the lower bound for invaders
fixing at half the marker rate); no budget reduction (projected Part 2 32 CPU-hours, from neutral trial costs).

## Part 2 at the stop (descriptive; not a test result)

Trials run of K; f_I, f_M invader and marker fixations; u censored; R growth (invader / marker breeders at generation
50, all trials) with its 95% bootstrap interval; p one-sided exact binomial on f_I of f_I + f_M (T: fewer; X: more).
No refills occurred in any trial.

| Cell, invader | Arm | Trials / K | f_I | f_M | u | R [95%] | p |
|---|---|---|---|---|---|---|---|
| **n = 2, D0** | T | 36,700 / 73,000 | 0 | 35 | 0 | 0.24 [0.23, 0.26] | 3e-11 |
| | X | 27,900 / 55,000 | 400 | 24 | 63 | 8.9 [7.4, 10.8] | 2e-89 |
| **n = 2, Dhalf** | T | 32,400 / 73,000 | 5 | 28 | 0 | 0.81 [0.76, 0.86] | 3e-5 |
| | X | 25,200 / 55,000 | 96 | 24 | 2 | 2.6 [2.1, 3.2] | 1e-11 |
| n = 5, D0 | T | 26,500 / 61,000 | 0 | 33 | 0 | 0.65 [0.61, 0.69] | 1e-10 |
| | X | 28,000 / 58,000 | 411 | 24 | 0 | 6.3 [5.5, 7.3] | 2e-92 |
| n = 5, Dhalf | T | 29,200 / 61,000 | 12 | 32 | 0 | 1.00 [0.94, 1.06] | 0.002 |
| | X | 29,200 / 58,000 | 64 | 26 | 0 | 2.2 [1.9, 2.6] | 4e-5 |

Read descriptively: on the trials that were run, the four criteria's numbers point the registered way in the primary
cell (n = 2) for both invaders, including under the censoring bounds; in n = 5 half-helpers fixed less often than
markers but did not grow more slowly by generation 50 (R 1.00). These are partial samples stopped by a registered rule;
they are not a pass, and a later decision to extend this run would be one taken after seeing them.

## Predictions vs outcome

| Registered forecast | Predicted | Outcome |
|---|---|---|
| Size gate passes | 80% | passed |
| Residents stationary in T | 75% | passed (both cells) |
| Stage 0 resolves | 75% | passed (all four cell-arms) |
| Lasts passed against D0 and Dhalf, primary cell | 25% | inconclusive (budget stop) |
| Lasts passed against D0, primary cell | 40% | inconclusive (budget stop) |

Not forecast: the cost of censored control trials. The budget was planned from Stage 0's neutral trials, which have no
invader; with D0 in a shuffled population some trials run to the 200,000-generation horizon. A planning error, recorded
here so that a later budget comes from invader trials, not neutral ones.

## Status

Registered hard stop: one attempt; "a failed or inconclusive result ends the Kanwal & Gardner line unless the user
decides otherwise". Open decision for the user (2026-12-21): close here, or register a fresh run with new seeds and a
budget from this run's measured costs. Decided the same day: a fresh run was registered (R2) and passed (above).
