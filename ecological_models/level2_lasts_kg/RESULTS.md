# Kanwal & Gardner lasts test: results

Registration: [README.md](README.md) (D2, approved 2026-12-21, with implementation notes). Code at commit 1fa17da
(`density_dependent_dispersal/kg_lasts.py`, `run_lasts_test.py`; code_sha 8b5deadeb330d956). Run 2026-12-21,
10:56-14:13, user unit `kg-lasts`, 30 workers:

    for st in burnin stage0 part2 analyse; do
      ./.conda/bin/python -m ecological_models.density_dependent_dispersal.run_lasts_test $st; done

Raw output: `~/simulation_results/kg_lasts/` (not in the repository). Summaries:
[`density_dependent_dispersal/data/lasts/`](../density_dependent_dispersal/data/lasts/) (`burnin.json`, `stage0.json`,
`first_look.json`, `interim.json`, `verdict.json`).

## Verdict (2026-12-21)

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
budget from this run's measured costs.
