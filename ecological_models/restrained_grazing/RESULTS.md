# Restrained grazing: results

## 1. Step 1: Pepper & Smuts (2000) replication: **REPLICATED** (2026-12-12)

Registered in [PREREG.md](PREREG.md) (commit 92d568b, before the run; revised after a Codex review). Run at commit
92d568b, `.conda/bin/python -m ecological_models.restrained_grazing.run step1 --out
ecological_models/restrained_grazing/data/step1`, 4,060 runs on 30 workers in 0.4 minutes. Raw output:
[data/step1/](data/step1/) (`runs.csv`, `series.npz` for T2, T3 and the uniform mixed arm, `verdict.json`,
`tables.txt`).

**Scope (as registered):** a qualitative reproduction of the workshop paper's frequency patterns (Tables 2 and 3,
Figures 1 and 2) under the reconstruction R1-R9. The paper's Price decomposition (between-patch selection
outweighing within-patch selection) was not measured, and the book chapter was not available.

### Verdict against each criterion

| Criterion | Bar | Result | Met |
| --- | --- | --- | --- |
| C1 uniform world, mixed: restraint lost | low in ≥ 90% of non-extinct runs and ≥ 15 of 20 | low in 16 of 16 non-extinct runs (4 total extinctions) | yes |
| C2 uniform world, pure restrained persist | ≥ 18 of 20 survive | 20 of 20 | yes |
| C3 Table 2, source-fixed cells | ≥ 16 of 23 fixed | 23 of 23 | yes |
| C4 Table 2, source-lost cells | ≥ 49 of 61 lost | 59 of 61 | yes |
| C5 Table 3, source-fixed cells | ≥ 11 of 16 fixed | 16 of 16 | yes |
| C6 Table 3, source-lost cells | ≥ 55 of 68 lost | 67 of 68 | yes |
| C7 random placement narrows the region | high seeds in the 7 differing cells: T3 < T2 | 6 against 67 | yes |

Cell classes over 10 seeds each (`1` fixed, `0` lost, `*` extinct cell, `m` mixed; rows patch width w = 1-10,
columns gap width g = 1-10):

```
          T2 (offspring next to parent)       T3 (offspring at a random cell)
w1   0 * * * * * * * * *                   0 * * * * * * * * *
w2   0 0 0 * * * * * * *                   0 0 0 * * * * * * *
w3   0 0 1 1 1 1 1 1 1 1                   0 0 1 1 1 1 1 1 1 1
w4   0 0 0 1 1 1 1 1 1 1                   0 0 0 1 1 1 1 1 1 1
w5   0 0 0 0 m 1 1 1 1 1                   0 0 0 0 0 0 0 0 m 1
w6   0 0 0 0 0 0 0 1 1 1                   0 0 0 0 0 0 0 0 0 0
w7   0 0 0 0 0 0 0 0 0 1                   0 0 0 0 0 0 0 0 0 0
w8-w10 all 0                               all 0
```

Against the source: Table 2 differs in two cells (w = 5, g = 5 mixed instead of lost; w = 7, g = 10 fixed instead of
lost); Table 3 differs in one (w = 5, g = 9 mixed, where the source shows 0.1). The extinct cells agree with the
source's asterisks in all 100 cells of both tables. In the fixed cells the unrestrained type was gone by step
10,000 in every high seed (true fixation).

### Reported, not judged

- **Uniform world:** pure restrained populations persisted in 20 of 20 runs (mean 102 foragers over the last 1,000
  steps); pure unrestrained populations in 4 of 20 (mean 20 among the 4 survivors), matching the source's "usually" extinct.
- **Viability flag (pure-D extinction ≥ 3 of 5):** 19 of the 24 fixed T2 cells and 7 of the 16 fixed T3 cells carry
  the flag; in most of them pure unrestrained populations died out in all 5 seeds. In those cells, restraint
  winning may owe something to over-grazers persisting poorly on their own (5 seeds do not establish that).
- **Fixed cells where pure unrestrained populations persisted (5 of 5 seeds):** T2: (w, g) = (3, 3), (3, 4),
  (4, 4), (4, 5), (5, 6); T3: (3, 3), (3, 4), (3, 5), (4, 4), (4, 5), (4, 6), (4, 7), (4, 8), (5, 10). Here
  restraint displaced over-grazers that can live on their own, including with offspring placed at random (kin
  association off). Alone, over-grazers held about 18-39 foragers in these worlds, restrainers about 124-139.
- Runtime: about 0.1-0.3 s per run in every arm.

### Prediction vs outcome

| Prediction (PREREG.md) | Outcome |
| --- | --- |
| Step 1 REPLICATED ~55% | REPLICATED (all 7 criteria) |

### Decision

Step 1 is met. Step 2 (the goal test: over-grazers arising by mutation, restraint common and rare, random placement
as the kin-off arm, the uniform world as the mechanism-off control, a neutral reference) needs the user's approval.
The cells listed above, where restraint fixed while pure over-grazer populations persisted, are the candidates for
it; the flagged cells raise a viability concern and would be left out conservatively (the flag does not explain why
over-grazers disappear in mixed populations).

## 2. Step 2: over-grazers arising by mutation: level 2 **MET**, level 1 **MET** (2026-12-12)

Registered in [PREREG_STEP2.md](PREREG_STEP2.md) (commit 3070890, before the run; rewritten after a Codex review
and tightened after a second). Run at commit 3070890, `.conda/bin/python -m ecological_models.restrained_grazing.run
step2 --out ecological_models/restrained_grazing/data/step2`, 1,080 tasks on 30 workers in 1.4 minutes. Raw output:
[data/step2/](data/step2/) (`trials.csv`, `maintenance_runs.csv`, `maintenance_series.npz`, `verdict.json`).

**Scope (as registered):** the named invader is an unconditional over-grazer (takes 99%); the world is one cell
(patch width 4, gap 5, the paper's Figure 3 cell) and the registered horizons. This model has two fixed types and no
other cheaters; a MET does not imply a general ESS.

### Validity

All passed: every trial arm had 40 of 40 burn-ins alive and at most 4 of 2,000 trials unresolved (V1); the
label-only neutral arms fixed at 0.0055-0.048, inside 0.25/N-4/N (V2); the wide-patch control had no extinctions
(V3).

### Part A: single-mutant introductions (2,000 per arm, 40 burn-ins × 50)

| Arm | Offspring next to parent: fixed (ρ) | Offspring placed at random: fixed (ρ) | Resident N (near / random) |
| --- | --- | --- | --- |
| Over-grazer into restrainers (D_P) | 0 (0) | 0 (0) | 126 / 127 |
| Neutral label into restrainers (D_N) | 18 (0.009) | 11 (0.0055) | 126 / 126 |
| Over-grazer into restrainers, wide patches (D_W) | 1,960 (0.98) | 1,959 (0.98) | 123 / 122 |
| Neutral label, wide patches (D_NW) | 15 (0.0075) | 20 (0.010) | 124 / 123 |
| Restrainer into over-grazers (R_P) | 846 (0.42) | 510 (0.26) | 21 / 33 |
| Neutral label into over-grazers (R_N) | 96 (0.048) | 61 (0.031) | 21 / 32 |

An introduced over-grazer's line was lost after a mean of 182 steps (random placement 210), against about 1,900
(1,200) for a neutral label. Burn-in permutation tests (10,000 permutations): every registered comparison p ≤ 0.0011.

### Part B: recurrent mutation (μ = 0.01, 100,000 steps, 20 runs per arm and start)

| Arm | Start | Kept over-grazers down | Takeover | Mean D share (long-run) | Mean population |
| --- | --- | --- | --- | --- | --- |
| M_P near | common / rare | 20 / 20 | 0 / 0 | 0.008 / 0.008 | 122 |
| M_P random | common / rare | 20 / 20 | 0 / 0 | 0.010 / 0.010 | 122 |
| M_W near (control) | common / rare | 0 / 0 | 20 / 20 | 0.99 / 0.99 | 31 |
| M_W random (control) | common / rare | 0 / 0 | 20 / 20 | 0.99 / 0.99 | 33 |
| M_N near (neutral, reported) | common / rare | 1 / 1 | 0 / 0 | 0.44 / 0.52 | 126 |
| M_N random (neutral, reported) | common / rare | 5 / 2 | 2 / 2 | 0.39 / 0.51 | 126 |

### Verdicts against each criterion

| Criterion | Offspring next to parent | Offspring placed at random |
| --- | --- | --- |
| I2: ρ(D_P) < ρ(D_N) | 0 vs 0.009, p = 0.0001 | 0 vs 0.0055, p = 0.0011 |
| M2: M_P common keeps over-grazers down ≥ 15/20 | 20/20 | 20/20 |
| C: ρ(D_W) > ρ(D_NW), and M_W common takeover ≥ 15/20 | 0.98 vs 0.0075, p = 0.0001; 20/20 | 0.98 vs 0.010, p = 0.0001; 20/20 |
| **Level 2** | **MET** | **MET** |
| I1a: ρ(R_P) > ρ(R_N), and > 1/N | 0.42 vs 0.048, p = 0.0001; 1/N = 0.047 | 0.26 vs 0.031, p = 0.0001; 1/N = 0.031 |
| I1b: ρ(R_P) > ρ(D_P) | 0.42 vs 0, p = 0.0001 | 0.26 vs 0, p = 0.0001 |
| M1: M_P rare keeps over-grazers down ≥ 15/20 | 20/20 | 20/20 |
| **Level 1** | **MET** | **MET** |

### Descriptive (registered as reported)

- The other step-1 cells where over-grazers were viable alone, (3, 3), (3, 4) and (4, 4), kept over-grazers down
  in 20 of 20 runs from both starts and both placements (mean D share 0.005-0.07). With μ = 0.05 the D share was
  about 0.05-0.06, still 20 of 20.
- In the uniform world over-grazers took over in all runs that did not die out (common start 20 of 20 at about
  20 foragers; rare start 16 of 20 extinct).

### Post-hoc check, not registered: does over-grazing pay inside a patch?

The verdicts above do not show whether restraint is costly to the individual (a dilemma) or simply pays (mutual
benefit, the easy case in PredPreyGrass/CLAUDE.md section 1). A check written after the run
([analysis/within_patch.py](analysis/within_patch.py), output `data/step2/within_patch_posthoc.json`) replays the
registered trials for 1,000 steps with individual ids and compares the switched forager with the foragers sharing its
patch at the switch (they may move apart later): own offspring born after the switch, up to each horizon, focal minus
patch-mate mean (95% interval, burn-ins resampled). Replay check: in the 10,581 trials whose registered stop falls
within 1,000 steps, the replay stops at the same step with the same outcome; in the other 1,419 it does not stop
early (0 mismatches). Only trials where the focal forager had patch-mates count: about 1,500 of 2,000 in the arms
among restrainers, and 310 of 2,000 for a restrainer among over-grazers (most over-grazer patches hold one forager).
Codex's review found that the first version stored at most 8 birth times per forager; the numbers below are from
the corrected version (a test covers the case).

| Focal against its patch-mates | by step 100 | by step 300 | by step 1,000 |
| --- | --- | --- | --- |
| Over-grazer among restrainers, next to parent | +0.33 [0.29, 0.36] | +0.25 [0.20, 0.29] | +0.08 [0.02, 0.14] |
| Over-grazer among restrainers, random placement | +0.30 [0.27, 0.33] | +0.11 [0.05, 0.18] | −0.15 [−0.23, −0.05] |
| Neutral label among restrainers (method check) | +0.01 | +0.01 | −0.04 (all intervals include 0) |
| Over-grazer, wide patches | +1.9 | +4.0 | +4.5 |
| Restrainer among over-grazers, next to parent | +0.03 [−0.08, 0.15] | +0.32 [0.07, 0.61] | +0.69 [0.33, 1.08] |

Reading, hedged: over its first few hundred steps an over-grazer has more offspring than the restrainers it shared
a patch with, consistent with a short-run temptation to over-graze, as Pepper & Smuts report for selection within
patches. By step 1,000 the edge is smaller (offspring next to the parent, still above zero) or reversed (random
placement), and no over-grazer line established. One plausible explanation is that an over-grazer exhausts the
plants it and its descendants then depend on; this check does not isolate the cause. A restrainer among
over-grazers has more offspring than its patch-mates over 300 to 1,000 steps, which is consistent with a direct
gain for restraint in that direction, but the check covers only 310 trials and does not separate a direct benefit
from the spatial mechanism itself. So whether this world poses a real dilemma (a lasting cost of restraint to the
individual) is not settled: the comparisons depend on the horizon and on offspring placement, and lifetime
reproduction was not measured.

### Prediction vs outcome

| Prediction (PREREG_STEP2.md) | Outcome |
| --- | --- |
| Batch valid ~80% | Valid |
| Level 2, next to parent ~35% | MET |
| Level 2, random placement ~30% | MET |
| Level 1, next to parent ~10% | MET |
| Level 1, random placement ~8% | MET |

All five predicted events happened. One batch with shared data cannot show calibration, but it leans towards the
estimates having been too low here, unlike in most earlier lines.

### Decision

Step 2 meets both registered levels in this cell, for the named invader, with offspring next to the parent and placed
at random. The post-hoc check leaves open whether restraint carries a lasting individual cost here, i.e. whether
this is a dilemma solved by a mechanism or closer to mutual benefit. Next steps need the user: (a) a registered test
of the dilemma itself (lifetime reproduction of over-grazers against restrained patch-mates, with a control) before
any claim of cooperation that overcomes a cost; (b) a port towards PredPreyGrass (grass in patches, gatherer
predators, heritable or learned restraint).

## 3. Step 3: is there a dilemma? **SHORT_RUN_TEMPTATION** in both placements (2026-12-12)

Registered in [PREREG_STEP3.md](PREREG_STEP3.md) (commit 7c3474c, before the run; revised after a Codex review).
Run at 7c3474c, `.conda/bin/python -m ecological_models.restrained_grazing.dilemma --out
ecological_models/restrained_grazing/data/step3`, 16:17-16:22, 4.9 minutes on 30 cores. Raw output:
[data/step3/](data/step3/) (`price_runs.json`, `lifetime_trials.json`, `verdict.json`). Cell: patch width 4, gap 5.

### Validity

All passed in both placements: the neutral-label Price parts include 0 (V1), the neutral-label patch-mate
difference includes 0 (V2), and no focal forager or patch-mate was still alive at step 5,000; 37 to 40 of 40
burn-ins were alive in every arm (V3).

### Part P: Price decomposition (100 runs per arm, 20 restrained + 20 over-grazers to start)

Summed selection differentials on over-grazing per run, mean and 95% interval (runs resampled). Positive favours
over-grazers.

| Arm, window | Next to parent: within patches | between patches | Random placement: within | between |
| --- | --- | --- | --- | --- |
| Primary, T = 10 (registered) | **+0.120 [0.110, 0.131]** | **−0.226 [−0.248, −0.202]** | **+0.300 [0.275, 0.325]** | **−0.603 [−0.633, −0.573]** |
| Primary, T = 100 | +0.031 [0.020, 0.043] | −0.297 [−0.317, −0.277] | +0.053 [0.040, 0.066] | −0.541 [−0.580, −0.502] |
| Primary, T = 1,000 | +0.015 [0.005, 0.024] | −0.130 [−0.146, −0.114] | +0.011 [0.001, 0.021] | −0.120 [−0.135, −0.104] |
| Neutral label, T = 10 | +0.006 [−0.029, 0.039] | −0.026 [−0.068, 0.015] | −0.002 [−0.034, 0.030] | −0.052 [−0.110, 0.007] |
| Wide patches, T = 10 | +0.566 [0.532, 0.602] | −0.015 [−0.039, 0.008] | +0.652 [0.599, 0.708] | −0.100 [−0.143, −0.060] |
| Equilibrium with mutation, T = 10 (20 runs) | +1.50 [1.43, 1.56] | −2.19 [−2.28, −2.10] | +2.36 [2.28, 2.45] | −3.94 [−4.07, −3.83] |
| Equilibrium with mutation, T = 1,000 | −0.028 [−0.043, −0.014] | −0.296 [−0.322, −0.269] | −0.067 [−0.083, −0.051] | −0.423 [−0.463, −0.385] |

Over-grazers were gone in every primary run (on average after about 79 windows of 10 steps next to the parent, 98
with random placement) and took over every wide-patch run. The pattern Pepper & Smuts report, selection within
patches for over-grazers and between patches for restraint, holds here at short windows. At 1,000-step windows the
within-patch part shrinks to near 0 in the mixed starts and turns negative at equilibrium.

### Part L: lifetime offspring (40 burn-ins × 50 trials per arm)

Own births from the switch until death (none was still alive at step 5,000). "Self": the switched forager minus the
same forager in the unswitched run from the same state and seed (registered). "Patch-mates": the switched forager
minus the mean of the foragers on its patch at the switch (reported).

| Arm | Self, next to parent | Patch-mates, next to parent | Self, random placement | Patch-mates, random placement |
| --- | --- | --- | --- | --- |
| Over-grazer into restrainers | **−0.60 [−0.67, −0.53]** | +0.06 [0.01, 0.12] | **−0.78 [−0.88, −0.68]** | −0.17 [−0.27, −0.08] |
| Neutral label | 0 (by construction) | −0.00 [−0.11, 0.11] | 0 | −0.09 [−0.24, 0.06] |
| Over-grazer, wide patches | +3.23 [3.13, 3.33] | +4.35 [4.27, 4.43] | +4.83 [4.69, 4.98] | +5.96 [5.83, 6.09] |
| Restrainer into over-grazers | +1.01 [0.87, 1.16] | +0.92 [0.61, 1.27] (285 trials) | +1.07 [0.91, 1.25] | +0.41 [0.17, 0.64] (131 trials) |
| Neutral label among over-grazers | 0 | +0.04 [−0.19, 0.27] | 0 | −0.10 [−0.26, 0.05] |

### Verdicts

| Criterion | Next to parent | Random placement |
| --- | --- | --- |
| P1: within-patch part above 0 | met | met |
| P2: between-patch part below 0 | met | met |
| C1: switching to over-grazing raises own lifetime offspring | not met | not met |
| C0: ... at or below 0 | met | met |
| L1 / L0 (patch-mates, reported) | L1 | L0 |
| Restraint pays a lone forager among over-grazers (reported) | yes | yes |
| **Verdict** | **SHORT_RUN_TEMPTATION** | **SHORT_RUN_TEMPTATION** |

### Reading (hedged)

In mixed patches, over-grazers out-reproduce restrainers over short windows, and this within-patch selection is
outweighed by selection between patches, as Pepper & Smuts argued. But a forager that switches to over-grazing ends
its life with fewer offspring than it would have had by staying restrained (about 0.6 to 0.8 fewer), and a forager
among over-grazers gains about one offspring by switching to restraint. On these small patches, then, restraint
pays the individual over its life. One possible explanation is that the short-run gain from over-grazing is
outweighed by the depletion of the patch that the over-grazer itself goes on using; the test does not separate this
from other spatial effects. With offspring next to the parent, an over-grazer still ends slightly
ahead of its patch-mates (+0.06), consistent with over-grazing harming the patch-mates more than itself, not with a
gain to itself. In wide patches over-grazing pays the individual (+3.2 to +4.8), so the payoff of restraint is
associated with the patch size; this run does not isolate why.

For the goal this places step 2's level 2 result (rare over-grazers selected out) and level 1 result (rare
restraint spreads while over-grazers keep arising) closer to the easy case in PredPreyGrass/CLAUDE.md: restraint
here carries no lasting cost to the restrainer, and over a lifetime it is a gain to it. Selection within mixed
patches still favours over-grazers in the short run, so a dilemma resolved by the patch structure is not excluded;
the registered verdict is SHORT_RUN_TEMPTATION, not NO_DILEMMA. The test was made
with the patch structure in place; it cannot say whether some other world would make restraint costly yet keep it.

### Prediction vs outcome

| Prediction (PREREG_STEP3.md) | Outcome |
| --- | --- |
| Batch valid ~85% | Valid |
| P1 ~85% (each placement) | Met, both |
| P2 ~90% (each placement) | Met, both |
| C1 next to parent ~45% | Not met (C0 met) |
| C1 random placement ~15% | Not met (C0 met) |
| DILEMMA next to parent ~40% | No |
| DILEMMA random placement ~12% | No |

### Decision

The registered verdict is SHORT_RUN_TEMPTATION in both placements: restraint carries no lasting individual cost on
the small patches where it was maintained. The line's results stand as replicated and maintained; they are closer to
the easy case (restraint pays the restrainer over its life) than to cooperation that overcomes a lasting cost,
although within-patch selection favours over-grazers in the short run. A world in which restraint stays costly to
the individual over its life (for example more grazers sharing each patch) would be needed for the goal proper; that
is a new step and needs the user. The approved PredPreyGrass screen (next) registers the same lifetime test, so it
can tell whether PredPreyGrass grass poses a dilemma.

## 4. Step 4: a setting where restraint stays costly: **LEVEL 2 WITH A DILEMMA MET** in 1 of 2 candidates; level 1 with a dilemma **NOT MET** (2026-12-12)

**Limit found in step 5 (section 5):** this holds for the named invader (99% of a plant) only; over-grazers taking 60-90%
invade and take over in the same setting.

Level 2: once restraint is common, rare over-grazers are selected out. Level 1: restraint starting rare spreads and
persists while over-grazers keep arising. Registered in [PREREG_STEP4.md](PREREG_STEP4.md) (commit a5f68ee, before the
run; revised after a Codex review). Both stages were run at a5f68ee on 16 workers: `costly map` (18:43-19:06, 4,960
tasks) and `costly confirm` (19:06-19:30, 1,080 tasks); commands in PREREG_STEP4.md. Raw output:
[data/step4/](data/step4/) (`map/` and `confirm/`: `results.jsonl.gz`, `verdict.json`).

A **dilemma** here means that, among restrainers, switching to over-grazing (i) raises the forager's own remaining
lifetime births, (ii) puts it ahead of its patch-mates and (iii) lowers the patch-mates' births.

### Stage A: map (exploratory)

Own lifetime births gained by switching to over-grazing among restrainers (mean; `D` = dilemma by the registered
rule), then the runs out of 10 (common start) in which over-grazers were kept down:

| Energy cost, offspring | Patch width | gap 4 | gap 6 | gap 8 | gap 10 |
| --- | --- | --- | --- | --- | --- |
| 2, next to parent | 4 | +0.03, 10 | −0.84, 10 | −0.81, 10 | −0.74, 10 |
| | 5 | +2.85 D, 0 | **+0.66 D, 10** | +0.09, 10 | −0.16, 10 |
| | 6 | +3.56 D, 0 | +1.86 D, 0 | +0.75 D, 8 | +0.49 D, 10 |
| | 7 | +4.21 D, 0 | +2.82 D, 0 | +1.35 D, 0 | +1.08 D, 2 |
| | 8 | +3.77 D, 0 | +3.02 D, 0 | +1.92 D, 0 | +1.25 D, 0 |
| 2, random | 4 | −0.06, 10 | −0.98, 10 | −1.47, 10 | −2.34, 10 |
| | 5 | +3.36 D, 0 | +1.94 D, 0 | +0.32, 0 | −0.26, 9 |
| | 6 | +4.43 D, 0 | +4.35 D, 0 | +3.87 D, 0 | +2.79 D, 0 |
| | 7 | +5.26 D, 0 | +5.09 D, 0 | +5.28 D, 0 | +4.60 D, 0 |
| | 8 | +4.84 D, 0 | +4.77 D, 0 | +4.90 D, 0 | +5.33 D, 0 |
| 1, next to parent | 4 | −0.27, 10 | −0.81, 10 | −0.85, 10 | −0.79, 10 |
| | 5 | +3.69 D, 0 | +1.58 D, 7 | +0.15, 10 | −0.11, 10 |
| | 6 | +4.08 D, 0 | +3.08 D, 0 | +1.62 D, 0 | +0.70 D, 0 |
| | 7 | +4.79 D, 0 | +4.06 D, 0 | +2.58 D, 0 | +1.60 D, 0 |
| | 8 | +4.20 D, 0 | +3.69 D, 0 | +2.91 D, 0 | +1.96 D, 0 |
| 1, random | 4 | +0.03, 10 | −1.10, 10 | −1.14, 10 | −1.74, 10 |
| | 5 | +3.97 D, 0 | +2.98 D, 0 | **+1.40 D, 9** | +0.13, 10 |
| | 6 | +4.44 D, 0 | +4.92 D, 0 | +3.78 D, 0 | +3.46 D, 0 |
| | 7 | +5.33 D, 0 | +6.08 D, 0 | +5.29 D, 0 | +5.09 D, 0 |
| | 8 | +4.89 D, 0 | +5.19 D, 0 | +5.38 D, 0 | +5.00 D, 0 |

- 57 of 80 settings posed a dilemma. Restraint was kept (≥ 8 of 10 runs) in 4 of those 57, and in 22 of the 23 others.
- Of the 4, two were not candidates because over-grazers died out on their own: (w, g) = (6, 8) with 1 of 20
  over-grazer populations alive, and (6, 10) with 0 of 20 (both cost 2, next to the parent). The other two (bold)
  went to stage B. The wide-patch control showed takeover in 10 of 10 runs for every setting.
- So the two regions overlap only in a narrow band; restraint was kept (≥ 8 of 10) in no setting where
  over-grazing paid more than about 1.4 extra births.

### Stage B: confirmation (fresh seeds; tests at p < 0.005, intervals 97.5%)

Validity: every check passed in both candidates (no censoring, no trial ending in extinction, at most 12 of 6,000
trials unresolved in any arm).

| | Candidate 1: w = 5, g = 6, cost 2, next to parent | Candidate 2: w = 5, g = 8, cost 1, random placement |
| --- | --- | --- |
| Over-grazing, own lifetime births | +0.64 [0.53, 0.74] | +1.18 [0.96, 1.40] |
| ... ahead of patch-mates | +1.35 [1.26, 1.44] | +1.78 [1.49, 2.06] |
| ... change in patch-mates' births | −0.78 [−0.83, −0.72] | −0.46 [−0.57, −0.35] |
| The same three in breeding offspring | +0.25 [0.18, 0.31], +0.58 [0.53, 0.63], −0.37 [−0.40, −0.33] | +0.64 [0.54, 0.74], +0.91 [0.80, 1.03], −0.18 [−0.22, −0.14] |
| **Dilemma** | **YES** | **YES** |
| Over-grazer populations alive alone | 38 of 40 | 40 of 40 |
| Single over-grazer fixed (neutral label) | 0 of 6,000 (39), p = 0.0001 | 53 of 6,000 (35), p = 0.98 |
| Over-grazers kept down, common start | 20 of 20 (mean share 0.06) | 19 of 20 (0.18) |
| Control w = 10: single over-grazer fixed (neutral); takeover | 98% (0.5%); 20 of 20 | 96% (0.3%); 20 of 20 |
| **Level 2** | **MET** | **NOT MET** |
| Single restrainer fixed (neutral label; mean 1/N) | 28% (4.2%; 4.2%), p = 0.0001 | 14% (2.0%; 1.7%), p = 0.0001 |
| Over-grazers kept down, rare start | 20 of 20 (0.06) | 19 of 20 (0.19) |
| Level 1 | MET | MET |
| Restraint among over-grazers, own lifetime births | +0.46 [0.34, 0.57] | +0.62 [0.44, 0.78] |
| **Level 2 with a dilemma** | **MET** | **NOT MET** |
| **Level 1 with a dilemma** | **NOT MET** (restraint pays the rare restrainer) | **NOT MET** (same) |

### Reading (hedged)

- **Candidate 1** meets the registered primary outcome. A forager that over-grazes there has more offspring over its
  remaining life, also counting only offspring that breed, and its patch-mates have fewer; yet all 6,000 single
  over-grazers introduced into restrained populations died out, and over-grazers stayed at about 6% with one birth in
  100 mutating. In wide patches the same invaders took over. This is consistent with the patch structure maintaining
  restraint against a cost to the individual.
- **What keeps it** is not isolated. The gain is counted in a forager's own births and breeding offspring; the line
  still dies out, so the loss falls later or on others. One comparison from the map bears on this: in the same
  setting with only offspring placement changed to random, restraint was kept in 0 of 10 runs and over-grazers took
  over in 9. That is consistent with offspring staying near their parent (relatives sharing the damage) being
  needed here, but it is exploratory, and random placement also tripled the private gain from over-grazing.
- **Candidate 2** shows over-grazers held to a minority, not selected out: 1,818 of 6,000 introduced lines reached
  half the population at some point, lost lines lasted about 29,000 steps on average, and fixation was not below
  neutral. The maintenance runs alone (19 of 20) would have hidden this.
- **Level 1** was met by its spread tests in both, but a lone forager among over-grazers gains by switching to restraint.
  In that direction it is the easy case, so this does not show costly cooperation spreading from rare. The payoff
  depends on who is around: over-grazing pays among restrainers, restraint pays among over-grazers.
- **Scope:** one named invader (an unconditional over-grazer taking 99%), fixed rules without learning, and a narrow
  band of settings. In the adjacent settings of the map either the dilemma, the maintenance or the viability of
  over-grazers on their own failed. Candidate 1 was selected from 80 settings, but confirmed on fresh seeds. The
  cost was measured for a rare over-grazer, not at every frequency.

### Prediction vs outcome

| Prediction (PREREG_STEP4.md) | Outcome |
| --- | --- |
| At least one dilemma setting ~90% | Yes (57 of 80) |
| At least one candidate ~40% | Yes (2) |
| Level 2 with a dilemma, given a candidate ~55% (overall ~22%) | MET (1 of 2) |
| Level 1 with a dilemma, given a candidate ~15% (overall ~6%) | Not met |
| Batch valid ~80% | Valid |

### Decision

The step's hard stop applies. The line now has one registered setting in which costly restraint, once common, is
maintained against over-grazers (level 2 with a dilemma). Spread from rare with a cost to the rare restrainer (level 1
with a dilemma) is not shown. Open, and needing the user: a registered test of what maintains restraint in candidate 1
(offspring placement), and whether the result survives other invaders (intermediate harvest rates).

## 5. Step 5: what keeps costly restraint, and against whom? Offspring staying in the parent's patch **NEEDED**; level 2 against milder over-grazers **NOT MET** (2026-12-12)

Level 2: once restraint is common, rare over-grazers are selected out. Registered in
[PREREG_STEP5.md](PREREG_STEP5.md) (commit a08f778, before the run; revised after a Codex review). Run at a08f778 on 20
workers, 19:51-20:11, 2,520 tasks (command in PREREG_STEP5.md). Raw output: [data/step5/](data/step5/)
(`results.jsonl.gz`, `verdict.json`). World: step 4's candidate 1 (patch width 5, gap 6).

**This narrows step 4.** Its "level 2 with a dilemma" holds for the one invader it named, an over-grazer taking 99% of a
plant. Against over-grazers taking 60-90% restraint at 50% is not stable.

### Part K: does restraint need offspring to stay in their parent's patch?

All validity checks passed. Over-grazer = 99%; 10,000 introductions and 20 maintenance runs per placement.

| Newborn goes | Patch-mate assortment (neutral label) | Single over-grazer fixed (neutral) | Over-grazers kept down / took over | Own lifetime births gained by over-grazing | Reading |
| --- | --- | --- | --- | --- | --- |
| next to its parent | 0.185 [0.182, 0.188] | 0% (0.50%) | 20 / 0 of 20 | +0.71 [0.62, 0.80] | RESISTS |
| swapped within the patch | 0.187 [0.184, 0.191] | 0% (0.74%) | 20 / 0 | +0.51 [0.44, 0.59] | RESISTS |
| swapped between patches | −0.011 [−0.012, −0.010] | 82% (0.72%) | 0 / 20 | +1.69 [1.57, 1.81] | TAKES OVER |
| at a random cell | −0.006 [−0.007, −0.005] | 75% (0.60%) | 0 / 18 | +1.80 [1.67, 1.92] | TAKES OVER |

**Verdict K: NEEDED.** In every comparison of fixation with the neutral label p = 0.0001. Fewer than 0.1% of newborns
landed on the wrong side of a swap. Resident populations were about the same (136-137) in all four placements.

### Part I: milder over-grazers (offspring next to the parent)

| Invader takes | Own lifetime births gained | Change in patch-mates' births | Dilemma | Fixed (neutral 0.50%) | Took over, world | Took over, wide control | Population after takeover |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 60% | +3.74 [3.55, 3.94] | −0.62 | YES | 92% | 20 of 20 | 20 of 20 | 120 |
| 70% | +4.09 [3.90, 4.28] | −0.85 | YES | 95% | 20 of 20 | 20 of 20 | 104 |
| 80% | +3.60 [3.43, 3.77] | −0.87 | YES | 95% | 20 of 20 | 20 of 20 | 87 |
| 90% | +2.80 [2.65, 2.96] | −0.84 | YES | 94% | 20 of 20 | 20 of 20 | 66 |
| 99% (part K) | +0.71 [0.62, 0.80] | −0.62 | YES | 0% | 0 of 20 | 20 of 20 | 115 (kept out) |

**Verdict I: NOT MET**, against all four.

### Part E (reported, not judged): the harvest rate as an evolving trait

| World | Mean rate, last third (from 50% / from 90%; 10 runs each) | Population |
| --- | --- | --- |
| Patch width 5, offspring next to the parent | 85.6% / 85.6% | 75 |
| ... newborns swapped between patches | 88.6% / 88.4% | 68 |
| Patch width 10, offspring next to the parent | 92.9% / 93.2% | 75 / 74 |

Both starts converge, and the middle and last thirds agree within 0.3 points. Populations are not comparable between
widths (625 against 900 plants).

### Reading (hedged)

- **What kept the 99% over-grazer out** depended on offspring staying in their parent's patch: exchanging newborns
  between patches removed the protection, the same exchange within patches did not. This is consistent with relatives
  bearing the damage (kin selection). The exchange also moves recruits between patches and more than doubled
  over-grazing's private gain, so relatedness itself is not isolated.
- **Restraint at 50% is not stable.** Harvesting 60-90% pays the individual three to four births, and such types spread
  from a single forager nearly every time. The 99% harvester is an unusually weak invader: it gains far less,
  consistent with exhausting the plants that it and its offspring then use.
- **Evolution settles at about 86%**, where the population is 75 against 137 at 50%. The evolved
  rate is only a little lower with offspring in their parent's patch (86%) than with newborns exchanged (88-89%) or in
  wide patches (93%). The commons is mostly lost.
- **Steps 2 and 4 should be read with this limit:** they tested two fixed types, 50% and 99%. Step 2's cell (width 4,
  gap 5) was not tested against milder over-grazers.

### Prediction vs outcome

| Prediction (PREREG_STEP5.md) | Outcome |
| --- | --- |
| Part K valid ~80% | Valid |
| NEEDED ~65%, NOT NEEDED ~10%, UNRESOLVED ~25% | NEEDED |
| Part I valid ~85% | Valid |
| Level 2 against all four ~30% | NOT MET (0 of 4) |
| ... against 90% ~80%, against 60% ~35% | Both not met |

The estimate for the 90% over-grazer was far too high: it assumed that what keeps out 99% also keeps out 90%.

### Decision

The hard stop applies. In this world costly restraint is not evolutionarily stable once milder over-grazers can arise.
Any later test of restraint, including in PredPreyGrass, needs a range of invaders or an evolving trait, not two fixed
types.
