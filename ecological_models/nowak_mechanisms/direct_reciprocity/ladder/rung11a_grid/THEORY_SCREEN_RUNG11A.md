# Rung 11a theory screen: who meets whom on a grid (2026-12-05)

Script: `theory.py` in this folder; output: `theory_output.txt`. Run from the repo root with
`./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11a_grid.theory`
(about 5 min on 16 processes).

**The planned change** (ladder plan, rung 11a): individuals live on a grid and meet whoever is near, so partner
persistence is no longer a parameter; offspring are placed at random (global births); food stays random over the
living (local grass is rung 12). Built on rung 10 (met 2026-12-05). Rung 9b stays deferred (its re-screen and
pilot on rung 10, 2026-12-05), so gifts still create energy (b = 1.5, c = 0.5) and rung 10's upkeep u = 3 stays.

**What was simulated:** positions, pairs and partner memory only (no energy, strategies or gifts), at fixed N with
rung 10's turnover (8 random deaths per step, replaced by newborns at a random cell with an empty memory). Candidate
rules: an L × L torus, any number of individuals per cell; each step every individual moves with probability m one
cell to a random von Neumann neighbour, independently of its partner; then a pair of the previous step stays
together if both members are alive and still within Chebyshev distance 1 (same cell or one of the 8 around it)
("keep"); free individuals, in random order, each pair with a random free individual within distance 1 (none:
unpaired this step). Variant "rematch": no pair is kept (the spatial counterpart of rung 10's p0 arm). Memory is
rung 6b's (M = 5, least recently met forgotten first, kept pairs refresh, records of the dead deleted). 6,000
steps, measured after 1,000; one seed per setting; L = 30, 40, 60; N = 480, 1,000, 1,530, 2,000 (rung 10's
populations: control 482, test 1,532, p0 1,726); m = 0 to 1.

## Points

1. **The share of pairs kept depends on m alone** (pairs whose members are both alive; the same within 0.003 at
   every L and N screened):

   | m | 0.01 | 0.02 | 0.05 | 0.1 | 0.2 | 0.5 | 1 |
   | --- | --- | --- | --- | --- | --- | --- | --- |
   | Kept | 0.994 | 0.988 | 0.970 | 0.941 | 0.886 | 0.739 | 0.564 |
   | Mean partnership length (steps, L = 30, N = 1,530, deaths included) | | | | 14.6 | 8.1 | 3.7 | 2.3 |

   A move by one member breaks the pair only if it takes it out of the partner's 3 × 3 block, so a pair survives
   more moves than the move probability alone suggests. At m = 0.2 the share kept (0.886) is close to rung 10's
   persistence draw w = 0.9 (rung 10's test arm also lost about 0.01 of its pairs per step to deaths, which the
   screen includes in the partnership lengths).
2. **The share unpaired depends on density** (m = 0.2; rung 10: at most one individual per step, an odd one out):

   | L | N = 480 | N = 1,000 | N = 1,530 | N = 2,000 |
   | --- | --- | --- | --- | --- |
   | 30 | 0.128 | 0.063 | 0.041 | 0.031 |
   | 40 | 0.220 | 0.111 | 0.074 | 0.056 |
   | 60 | 0.411 | 0.235 | 0.161 | 0.125 |

   An unpaired individual gives and receives nothing that step. Since the control's population is about a third of
   the test arm's, space makes the control unpaired more often than the test arm (L = 30: about 13% against 4%).
3. **Former partners meet again far more often than in rung 10** (share of new pairs whose members both remember
   each other, m = 0.2; rung 10: test arm 0.007, control 0.014, p0 0.003):

   | L | N = 480 | N = 1,000 | N = 1,530 | N = 2,000 |
   | --- | --- | --- | --- | --- |
   | 30, keep | 0.085 | 0.054 | 0.037 | 0.029 |
   | 30, rematch | 0.54 | 0.32 | 0.22 | 0.17 |
   | 40, keep | 0.14 | 0.10 | 0.07 | 0.06 |

   Space keeps former partners nearby, so a remembered partner is met again 4-12 times as often as in rung 10 with
   kept pairs, and very often without them. Re-meeting is highest at low density (fewer neighbours to choose from).
   This is a route for direct reciprocity through remembered partners (condition 2 holds: the record is the
   partner's own past act toward the donor); it also strengthens the shuffled control's contrast less clearly,
   since the control's redirect reads come from the same remembered set.
4. **What the screen does not show:** strategies, energy, gifts, population size following food (the unpaired
   share changes the gift income, and through it N), deaths that depend on stores, and whether strategies become
   clustered in space. With global births and movement that does not depend on strategy, clustering could arise
   only from where individuals die (store-dependent deaths near defectors); the screen has no such deaths.

## What it means for the rung

- **Movement m = 0.2 and L = 30** (900 cells; densities of about 0.5 per cell in the control and 1.7 in the test
  arm): pairs are kept at about rung 10's rate, so the main change is where encounters come from, not how long
  partnerships last; at L = 30 the unpaired shares stay small (about 4% test, 13% control). Larger grids leave more
  individuals unpaired, mainly in the control.
- **The spatial counterpart of the p0 arm** ("rematch": no pair kept, a new random neighbour every step) still
  meets remembered partners often (0.17-0.54 of new pairs), unlike rung 10's p0 arm (0.003). It is reported, not
  registered, as before.
- **Network reciprocity:** births are global and movement does not depend on strategy, so the screen gives no
  route to clustering; the rung reports the share of reciprocators among the neighbours (distance ≤ 1) of
  reciprocators against their population share (assortment), as the ladder plan asks.
- **Mobile defectors** (Dugatkin & Wilson 1991; Enquist & Leimar 1993) need movement that differs between
  strategies; here every individual moves with the same probability, so that risk is not part of rung 11a.
