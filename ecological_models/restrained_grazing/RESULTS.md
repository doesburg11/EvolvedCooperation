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
