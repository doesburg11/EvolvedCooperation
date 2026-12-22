# Kanwal & Gardner level-1 test at 1,000 breeders: results

**Verdict (2026-12-22): PASSED in the primary cell (n = 2, c = 0.8). Label: "level 1 at 1,000 breeders (n = 2,
c = 0.8), dilemma"**, against D0 and Dhalf, over 200,000 generations on the registered smoothed floor; lasts passed at
the second attempt. All three parts passed, with every registered criterion: arises (A), dilemma (B), and the run with
invaders arising (C). The secondary cell (n = 5) also passed A, B and C. Its label stays below level 1 because lasts
failed there against Dhalf in R2, as registered.

This is the first entry in the project to reach level 1. It is an island model with a fixed number of breeders, no
energy and no movement. It is not a result for predators in PredPreyGrass.

## Run

Registration: [README.md](README.md), revision R1, approved by the user with the defaults on 2026-12-21. Code:
`density_dependent_dispersal/kg_level1.py` and `run_level1_test.py`, committed in 095b26a. The run used commit 678a583
(prep at 508f86d, a README-only commit; code_sha f96d7e27add930df for both). One attempt, run on 2026-12-21 from 22:02
to 2026-12-22 00:32 as user unit `kg-level1`, with 30 workers. The command:

    for st in prep stage0 main analyse; do
      ./.conda/bin/python -m ecological_models.density_dependent_dispersal.run_level1_test $st; done

Raw output is in `~/simulation_results/kg_level1/` (167 MB, not in the repository). The summaries are in
[`density_dependent_dispersal/data/level1/`](../density_dependent_dispersal/data/level1/): `prep.json`,
`stage0.json`, `first_look.json`, `first_look_c.json`, `interim.json` and `verdict.json`.

Compute: about 71 CPU-hours in all (systemd accounting), against the 200 CPU-hour budget threshold. Part A trials took
20.3 of them. There was no budget stop, no futility stop, no Part C hard failure, no crash and no refill.

**The interim results were looked at.** The user saw the first look at 10%: Part A at 22:55, and Part C's w at
generation 20,000 at 23:00. The half-K checks for Part A (22:43-22:44) and the Part C checks at generation 100,000
(23:41-23:43) all said CONTINUE. No test, bar or setting was changed.

## Figure (2026-12-22, after the verdict)

![Kanwal & Gardner level-1 test, n = 2, c = 0.8](level1_figure.png)

The primary cell (n = 2, c = 0.8), drawn from the raw output of the registered run by
[`plot_level1.py`](../density_dependent_dispersal/plot_level1.py). It only reads; no simulation was run for it. Blue: T
(patch-mates related); red: X (juveniles shuffled). A: Part A, mean descendant breeders of the helper and marker
founders, all trials. B: Part B, helper share in the 10 X runs; the group benefit is written in from the survival rule.
C: Part C, the 1,000-generation moving average of mean z in all 20 runs per arm, with the floor 0.24. D: the first
5,000 generations of C, unsmoothed. The script prints the figures it draws; they match the tables above (R at
generation 50: 5.87 in T, 0.75 in X; Part B mean share at generation 100: 0.043; the lowest moving average in any T run
after generation 5,000: 0.350). Panel C shows the moving-average part of (L1) only; the terminal 100-generation check is in the Part C table. The same image is Display 12 on the site's kin selection progress page.

**Contrast with five breeders per patch** (2026-12-22, after the verdict):

![Two against five breeders per patch](contrast_n2_n5.png)

Drawn by [`plot_contrast.py`](../density_dependent_dispersal/plot_contrast.py), read-only, from the same raw output and
from the lasts test's second attempt (`~/simulation_results/kg_lasts_r2/`, verdict in
[`../level2_lasts_kg/RESULTS.md`](../level2_lasts_kg/RESULTS.md)). Rows: n = 2 (level 1, dilemma) and n = 5 (not level
1). Columns 1-3 are Parts A, B and C of this test as above. Column 4 is the lasts test's T arm: invader-descended over
marker-descended breeders summed over all trials, generations 0-100, for D0 and Dhalf, with the registered R at
generation 50 and its interval read from `data/lasts_r2/verdict.json`; the script stops if the plotted ratio at
generation 50 differs from that R. At n = 5 the Dhalf curve stays above 1 at generation 50 (R 1.05 [1.008, 1.10]):
criterion (a) failed, although Dhalf fixed less often than markers (16 against 54). Printed values match the tables
(Part A R 2.11 and 0.92 at n = 5; Part B 0.110; lowest T moving average from generation 5,000 at n = 5: 0.266 against the
floor 0.20). The same image is Display 13 on the site.

## Gates and residents

Burn-ins: 650-654 (n = 2) and 660-664 (n = 5), 5,000 generations each at 1,000 breeders.
- No burn-in had a refill.
- b2 was above b1 in every burn-in: n = 2, mean b1 0.37-0.43 and b2 0.80-1.10; n = 5, b2 − b1 between 0.40 and
  0.75. Dispersal is therefore density-dependent, as in the authors' model.

Stage 0 resolved in all four cell-arms:

| Cell-arm | Fixations | Censored | Per-founder fixation rate ρ_M (×10⁻³, lower bound) | K |
|---|---|---|---|---|
| n = 2, T | 40 | 0 | 0.88 (0.63) | 64,000 |
| n = 2, X | 41 | 0 | 0.92 (0.66) | 61,000 |
| n = 5, T | 42 | 0 | 1.74 (1.25) | 32,000 |
| n = 5, X | 41 | 0 | 1.08 (0.78) | 52,000 |

There was no K reduction, and every arm ran to its registered K.

## Part A: arises at 1,000 breeders

Each trial starts with one helper founder (z_h = 0.384 at n = 2, 0.306 at n = 5) and one marker founder, in residents
without helping.

| Column | Meaning |
|---|---|
| f_H, f_M | helper and marker fixations |
| u | censored trials |
| R | helper-descended over marker-descended breeders at generation 50, all trials |
| [lower] | lower bound of the stratified bootstrap 95% interval |

| Cell | Arm | Trials | f_H | f_M | u | R (lower) | R_T/R_X (lower) | Criteria |
|---|---|---|---|---|---|---|---|---|
| **n = 2** | T | 64,000 | 12,215 | 47 | 0 | 5.87 (5.67) | 7.78 (6.71) | **(a), (b), (b2), (c1), (c2) passed** |
| | X | 61,000 | 0 | 74 | 2 | 0.75 (0.65) | | |
| n = 5 | T | 32,000 | 2,830 | 29 | 0 | 2.11 (2.00) | 2.28 (2.03) | (a), (b), (b2), (c1), (c2) passed |
| | X | 52,000 | 0 | 47 | 2 | 0.92 (0.83) | | |

- **(a)** The lower bound of R_T is above 1 in both cells.
- **(b)** Helpers fixed far more often than markers. p is below 10⁻³⁰⁰ at n = 2. No T trial was censored, so the
  censoring bound changes nothing.
- **(b2)** The Clopper-Pearson interval of the helper fixation rate is 0.188-0.194 at n = 2. R2's upper bounds for
  the invaders' fixation rate are 6.3 × 10⁻⁵ for D0 and 3.6 × 10⁻⁴ for Dhalf. At n = 5 the helper interval is
  0.085-0.092, against 7.1 × 10⁻⁵ and 5.0 × 10⁻⁴.
- **(c1)** In X the lower bound of R is at or below 1 in both cells. Helpers in X grew more slowly than markers
  (R 0.75 and 0.92), and none of them fixed. With rare, scattered helpers the shuffle was expected to remove their
  cost and their benefit together (as registered), so why they did worse than markers there is not isolated.
- **(c2)** The lower bound of R_T / R_X is well above 1 in both cells.
- **The pattern was the same in every burn-in.** At n = 2 the T arm's R by burn-in was 5.1-7.0 (f_H 2,299-2,554
  against f_M 7-15), and X's was 0.71-0.82 (f_H 0 in every burn-in). At n = 5, T was 1.8-2.7 and X 0.81-1.03.

**Arises at 1,000 breeders: passed** in both cells.

## Part B: dilemma at 1,000 breeders

The X arm, 100 generations, with half of all breeders helpers at the start. Seeds 700-709, mutation off.

| Cell | Helper share at generation 100 (10 runs) | Mean | Upper 95% bound | Helper patch survival | Dilemma |
|---|---|---|---|---|---|
| **n = 2** | 0.019, 0.091, 0, 0, 0.044, 0, 0, 0.274, 0, 0 | 0.043 | 0.100 | 0.618 | **yes** |
| n = 5 | 0.080, 0.190, 0.157, 0.094, 0.067, 0.068, 0.128, 0.237, 0.046, 0.037 | 0.110 | 0.151 | 0.606 | yes |

No run crashed and none had a refill. Inside mixed groups without kin structure, helpers lose ground. A patch of
helpers survives better than a patch of non-helpers (0.618 > 0.5; this follows from the survival rule).

## Part C: the run with invaders arising

Each run starts from z = 0, with the authors' mutation (m = 0.01; a mutant's z is drawn anew from U(0, 1)) and closed
refill. An exact D0 or Dhalf immigrant arrives every 200 generations, the two in turn: 500 of each per run. There were
20 runs per arm and cell, each 200,000 generations long.

w(g) is mean breeder z over generations g − 999 to g. The table gives the range over the 20 runs (lowest, median,
highest):

| Cell | Arm | Lowest w from generation 5,000 | Mean of the last 100 generations | Mean of the last 5,000 generations | Floor |
|---|---|---|---|---|---|
| **n = 2** | T | 0.350 / 0.358 / 0.362 | 0.350 / 0.382 / 0.406 | 0.379 / 0.384 / 0.395 | 0.24 |
| | X | 0.086 / 0.090 / 0.092 | 0.091 / 0.104 / 0.131 | 0.098 / 0.103 / 0.114 | |
| n = 5 | T | 0.266 / 0.276 / 0.282 | 0.291 / 0.310 / 0.339 | 0.299 / 0.307 / 0.321 | 0.20 |
| | X | 0.087 / 0.089 / 0.093 | 0.085 / 0.099 / 0.122 | 0.097 / 0.102 / 0.110 | |

- **(L1)** passed: 20 of 20 T runs held in each cell (18 needed). No T run had a dip below the floor at any
  generation from 5,000 on. Entry check 7, recovery, was therefore not exercised.
- **(L2)** passed: in all 20 X runs per cell the mean of the last 5,000 generations was below the floor (18 needed).
- **(L3)** passed: T was above X in 20 of 20 seed pairs per cell (18 needed).

Helping rose from zero to the level seen at 50,000 breeders (0.38 at n = 2) within the first 5,000 generations. It
stayed there to the end, with the named invaders arriving and low-z mutants arising throughout. Without kin structure
it settled at about 0.10, the shuffled control's level at 50,000 breeders.

**Exposure check (reported).** The immigrants did enter the population; they were not lost at once.
- In T, an immigrant lineage held breeders for a median of 2-6 generations. 23-41% lasted 10 generations or more.
- In X the median was 2-3 generations, and 13-25% lasted 10 or more.
- Some lineages lasted far longer: up to 188,001 generations for a Dhalf class in T. The class id passes to
  descendants even after their z mutates, so this measures persistence of descent, not of defecting.

**Part C passed** in both cells.

## Label

| Cell | Arises (A) | Lasts (R2) | Dilemma (B) | Run with invaders (C) | Label |
|---|---|---|---|---|---|
| **n = 2 (primary)** | passed | passed (second attempt) | yes | passed | **level 1 at 1,000 breeders, dilemma** |
| n = 5 (secondary, reported) | passed | failed against Dhalf (growth) | yes | passed | below level 1, as registered |

## How far this reaches (hedged)

Within this model at 1,000 breeders, helping that started at zero rose and stayed above the registered floor. It did
so with unconditional defectors and half-helpers immigrating every 200 generations, and with low-z mutants arising
every generation. With juveniles shuffled across patches it settled at about 0.10 instead. A single rare helper left more
descendants by generation 50 and fixed far more often than a neutral marker, and in the shuffled arm it did not. Earlier, in R2, the same named
invaders were kept out of a helping population at this size and spread under the shuffle.

The label rests on these registered measures and holds only within these limits:
- **Tested invaders only.** The label means resistance to D0 and Dhalf, the invaders named in advance. It is not a
  general stability (ESS) claim.
- **Defectors from two sources.** Exact D0 and Dhalf immigrants arrived one every 200 generations. Mutation added
  far more near-defectors: about 50 juveniles per generation with z below 0.05. The full run held with both sources present;
  their effects were not separated. A denser, clustered or kin-structured stream of the named invaders was not tested.
- **The control does not isolate relatedness.** The shuffle removes relatedness among patch-mates, but it also
  changes kin competition and drift, and with rare, scattered helpers it removes their cost and their benefit
  together. The results are consistent with kin structure protecting helping. They do not
  isolate relatedness as the cause.
- **Five resident populations per cell.** Part A's estimates and intervals are conditional on the five registered
  burn-ins per cell (resampled within each). Many trials do not make them precise for other resident histories.
- **The floor is on a moving average.** "Stayed above the floor" means the 1,000-generation moving average w(g)
  from generation 5,000 on, plus the mean of the last 100 generations; not every single generation's mean.
- **"Starting rare" here means single mutants.** Helpers arise as single mutants under the authors' mutation rate.
  That is decision 1 of the registration, approved by the user.
- **Lasts at the second attempt.** Lasts at this size passed only at its second attempt, and that attempt was
  registered after the first attempt's partial counts had been seen (disclosed in R2).
- **The secondary cell is not level 1.** At n = 5 Dhalf was not shown to grow more slowly than markers.
- **The benefit of helping is assumed, not produced by the ecology.** Help raises a patch-mate's survival through
  a fixed rule of the model, 0.5 + 0.5(1 − z)·zbar, so the benefit is set by that rule (it grows with
  the patch's mean helping, zbar), not produced by the ecology. This is the side of the
  problem that earlier lines also solved: where costly cooperation held against its control, the benefit was assumed;
  where the ecology had to produce it (food, energy, births), cooperation failed at least one registered test
  (human-cooperation-site, evidence page, "What wore the protection away"). The registration's entry check 2
  ("ecology produces the benefit: met") was therefore generous. This result completes the assumed-benefit side by
  the full test; it does not address the open problem of a benefit the ecology must produce.
- **The model.** It has a fixed number of breeders, no energy, no movement and no learning. It does not show that
  cooperation can reach level 1 among predators in PredPreyGrass, the project's target.

## Predictions vs outcome

| Event | Predicted (registered) | Outcome |
|---|---|---|
| Stage 0 resolves | 90% | resolved, all four cell-arms |
| n = 2, (a) | 90% | passed |
| n = 2, (b) | 90% | passed |
| n = 2, (b2), both invaders | 85% | passed |
| n = 2, (c1) | 80% | passed |
| n = 2, (c2) | 90% | passed |
| Arises passed at n = 2 | about 60% | passed |
| Dilemma at n = 2 | 85% | yes |
| (L1) | 80% | passed (20/20) |
| (L2) | 90% | passed (20/20) |
| (L3) | 95% | passed (20/20) |
| **Level-1 label in the primary cell** | **about 35%** | **passed** |

The chance of the label was updated during the run, without changing anything registered:
- 37% at launch;
- about 68% after the Part A first look;
- about 85% after the Part C first look.

The registered 35% was low for this outcome. Most of the shortfall was in Part A: I gave (c1) 80% and arises 60%,
and both passed with wide margins. One result does not show whether such forecasts are too low in general.

## Status

One attempt, as registered (hard stop). The Kanwal & Gardner line ends here with the grade **level 1 at 1,000
breeders (n = 2, c = 0.8), dilemma**. No further cells, sizes or invaders are planned.
