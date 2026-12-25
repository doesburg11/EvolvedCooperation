# Rung 20a: results

## Closing decision (2026-12-26)

**Stopped before registration**, as rungs 19a and 19b were: the pilot was to show whether a band of
relatedness exists where work arises with choice and not without it. It showed none.

- **Prediction (proposal, 2026-12-25):** pilot shows a band ~25%; level 3 from it ~10%. Level 3 means cooperation rises
  from a rare start above a control.
- **Outcome:** no band. Inside the predicted range no run rose. Where work did rise (r about 0.25), it rose in the
  controls too.

One attempt (hard stop): no other team sizes, catches, success curves or densities without the user's approval.

## 1. Calibration (before any evolving run)

**Relatedness against dispersal** (`calib_kin.py`; the work gene neutral, started uniform at random). r is the regression
of the mean G of a leader's candidates on the leader's G, within each state, pooled over states 2,000-12,000, 3 seeds:

| pdisp | 0 | 0.25 | 0.5 | 0.75 | 0.9 | 1.0 |
|---|---|---|---|---|---|---|
| r | 0.47 | 0.25 | 0.13 | 0.05 | 0.01 | −0.01 |

A first version pooled the raw sums over all states. It gave r about 0.97 everywhere, because the drift of the mean
over time counted as covariance; the within-state slope fixed it (tested).

**Gain** (`calib_gain.py`; pure worlds, mutation off, 3 seeds):
- at a catch of 10 times the cost, a world of strict workers fills all 320 cells, against 97-99 shirkers (+225% to
  +231%, as in rung 17c);
- at 6 times the cost there is no gain at all: the workers' world falls to the shirkers' size.

The setting of 10 is from the Allee check's band (n 4, h 2, a 4, V 10).

## 2. Pilots (exploratory; seeds 20000-20003 and 20100-20105, not reusable for a registration)

From all shirkers (genes (0, 0), views all good), mutation 0.001 with step 0.05, an immigrant every 200 states
(D0 = (0, 0) and half-shirker, alternating), rung 17c's measures: w = 1,000-state window mean of mean G; first rise
w ≥ 0.5; established w ≥ 0.9.

Pilot 1 (200,000 states, 4 seeds): work was established only at pdisp 0, in 1 of 4 T runs; none elsewhere.

Pilot 2 (600,000 states, rung 17c's length, 6 seeds; 72 runs, about 10 minutes on 14 cores):

| pdisp | r in the runs (while G < 0.1) | T: first rise / established / held | X | NC |
|---|---|---|---|---|
| 0 | 0.25 | 3 / 2 / 2 of 6 | 3 / 0 / 0 (two end at 0.72, 0.79) | 3 / 0 / 0 (two end at 0.80, n 320) |
| 0.15 | 0.16 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 0.25 | 0.12 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 0.35 | 0.10 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

In the band, peak w was 0.10-0.49, alike in the three arms. Relatedness measured in the evolving runs was about half the
neutral calibration's at the same pdisp (0.25 against 0.47 at pdisp 0), so the band corresponds to pdisp of about 0.1 to
0.3 here. Pilot 2 covered it at 0.15 and 0.25.

## 3. Checks

- `team=None`, `pdisp=0` reproduce rung 17i exactly.
- Shirkers never work or catch; the energy created equals successes × catch / k; teams never exceed 4.
- No turning away without choice; strict workers turn shirkers away; dispersal tiers; validation; the within-state slope.
- 10 tests pass.
- Codex (gpt-reserve, medium, 2026-12-26) found no bug in `play_team`, the dispersal or the slope.
  - Its one material finding, misindexed kin columns, assumed 7 gene-state columns. The model has 6 (`NGS = 6`): the
    printed row has 17 columns, with the population in column 9 and the two slopes in 14 and 15. The layout is now
    written out and checked in `team_run.py`.
  - Its wording point was taken: the result is "consistent with kin structure mattering more than choice", not "kin did
    it".

## 4. What it suggests (a reading, not a test)

- **Teams are small while workers are rare.** In a world of shirkers about 97 of 320 cells are occupied, and a hunt had
  2.1-2.3 members on average. The Allee check had assumed 4 to 8 predators present.
- **A rough recalculation fits.** With two present, the same payoff model gives a strict rare worker a negative
  expected payoff at r 0.16 (−0.10 per hunt) and a positive one near r 0.21 (+0.07 at 0.25). That is roughly where work
  started rising here. This is after the fact, and the calculation does not explain why the no-choice arm rose too at
  0.25.
- **At r 0.25 the controls rose as well**, so the pattern is consistent with kin structure mattering more than choice by
  standing (check 8 of the PredPreyGrass entry checks would fail). It does not separate the two.
- **For the team-hunt design**, in this world, the band between "relatives too few" and "relatives alone suffice" was
  not found. That removes the remaining route the paper check had left for unrelated or weakly related rare workers.
