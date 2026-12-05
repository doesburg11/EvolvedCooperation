# Rung 11a theory screen: who meets whom on a grid (2026-12-05)

Script: `theory.py` in this folder; output: `theory_output.txt`. Run from the repo root with
`./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11a_grid.theory`
(about 5 min on 16 processes). Revised the same day after a Codex review (gpt-6.1-sol, medium; summary at the end).

**The planned change** (ladder plan, rung 11a): individuals live on a grid and meet whoever is near, so partner
persistence is no longer a parameter; offspring are placed at random (global births); food stays random over the
living (local grass is rung 12). Built on rung 10 (met 2026-12-05). Rung 9b stays deferred (its re-screen and
pilot on rung 10, 2026-12-05), so gifts still create energy (b = 1.5, c = 0.5) and rung 10's upkeep u = 3 stays.

**What was simulated:** positions, pairs and partner memory only (no energy, strategies or gifts), at fixed N with
rung 10's turnover (independent random deaths with an expected count of 8 per step, each replaced by a newborn at a
random cell with an empty memory). Candidate
rules: an L × L torus, any number of individuals per cell; each step every individual moves with probability m one
cell to a random von Neumann neighbour, independently of its partner; then a pair of the previous step stays
together if both members are alive and still within Chebyshev distance 1 (same cell or one of the 8 around it)
("keep"); free individuals, in random order, each pair with a random free individual within distance 1 (none:
unpaired this step). Variant "rematch": no pair is kept (the spatial counterpart of rung 10's p0 arm). Memory is
rung 6b's (M = 5, least recently met forgotten first, kept pairs refresh, records of the dead deleted). 6,000
steps, measured after 1,000; one seed per setting; L = 30, 40, 60; N = 480, 1,000, 1,530, 2,000 (rung 10's
populations: control 482, test 1,532, p0 1,726); m = 0 to 1.

## Points

1. **The share of pairs kept varies mainly with m** (pairs whose members are both alive; across the L and N
   screened it differs by at most 0.005 at m = 0.2 and 0.007 at m = 0.5; the screen does not show independence from
   L or N):

   | m | 0.01 | 0.02 | 0.05 | 0.1 | 0.2 | 0.5 | 1 |
   | --- | --- | --- | --- | --- | --- | --- | --- |
   | Kept (at L = 30) | 0.994 | 0.988 | 0.970 | 0.941 | 0.886 | 0.739 | 0.564 |
   | Mean partnership length (steps, L = 30, N = 1,530, deaths included) | | | | 14.6 | 8.1 | 3.7 | 2.3 |

   A move by one member breaks the pair only if it takes it out of the partner's 3 × 3 block, so a pair survives
   more moves than the move probability alone suggests. At m = 0.2 the share kept (0.881-0.886) is comparable to
   rung 10's persistence draw w = 0.9. Partnership lengths are not matched: at L = 30 and N = 1,530 the mean
   completed partnership lasts 8.1 steps, against about 9.2 pair-steps per new pair in rung 10's test arm (paired
   individual-steps divided by twice the new pairs), so about 12% shorter. In the rematch variant the screen ends
   every pair at the next matching, even when the same two individuals pair again at once, so its "length" of 1
   and "kept" of 0 are bookkeeping, not consecutive contact; the rung reports same-dyad contact spells instead.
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
   The intact-memory rule reads the recipient's own past act toward the donor; this screen cannot establish the
   exclusion of other mechanisms required by condition 2. The screen has no actions, so it cannot say whether more
   re-meeting makes the shuffled control stronger or weaker (its redirect reads come from the same remembered set).
   In the rematch variant re-meeting includes immediate re-pairing with the previous partner.
4. **What the screen does not show:** strategies, energy, gifts, population size following food (the unpaired
   share changes the gift income, and through it N), deaths that depend on stores, and arm-specific turnover. The
   screen contains no strategies and cannot test assortment. In the full model, local interactions and
   store-dependent survival may produce assortment despite global births and strategy-independent movement. One
   realization per setting.

## What it means for the rung

- **Movement m = 0.2 and L = 30** (900 cells; densities of about 0.5 per cell in the control and 1.7 in the test
  arm): pairs are kept at a rate comparable to rung 10's (partnerships about 12% shorter); L = 30 is the smallest
  grid screened and leaves the fewest unpaired (about 4% test, 13% control). Retention, re-meeting and unpaired
  exposure change together; these are pragmatic choices, not a demonstrated equivalence to rung 10.
- **The spatial counterpart of the p0 arm** ("rematch": no pair kept, a new random neighbour every step) still
  meets remembered partners often (0.17-0.54 of new pairs at L = 30, immediate re-pairings included), unlike rung
  10's p0 arm (0.003), and its unpaired share differs slightly from the keep rule (N = 480: 11.9% against 12.8%).
  It is reported, not registered, as before.
- **Network reciprocity:** global births remove parent-local placement, but they do not close network reciprocity
  (local interactions and store-dependent survival can still produce assortment). The shuffled control carries the
  definition; the rung reports assortment, and a passing result is reported as consistent with direct reciprocity.
- **Mobile defectors** (Dugatkin & Wilson 1991; Enquist & Leimar 1993): strategy-dependent movement is excluded.
  Whether strategy-independent movement permits exploitation before retaliation is not tested by this screen.

## Codex review (2026-12-05, gpt-6.1-sol, medium)

Pairing, memory, re-meeting and the tables checked (selected settings rerun; all 192 rows parsed). Fixed: retention
varies by up to 0.005-0.007 across settings (not 0.003); partnerships are about 12% shorter than rung 10's, not
matched; the rematch variant's length and kept values are bookkeeping; "condition 2 holds" and the claims that
clustering can arise only from deaths and that the mobile-defector risk is absent narrowed; turnover described as
independent deaths with an expected count of 8.
