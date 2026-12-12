# Restrained grazing: step 3 pre-registration, is there a dilemma?

**Status: registered 2026-12-12; nothing run except the timing pilot described below.** Revised before the run
after a Codex review (gpt-6.1-sol, medium): the Price sums are described as cohort selection, not an exact account
of frequency change; NO_DILEMMA needs an interval at or below 0 (an interval spanning 0 is UNRESOLVED); the lifetime
criterion compares a forager with itself unswitched (same state and seed) instead of with its patch-mates; focal and
patch-mate censoring are checked separately. Approved by the user on
2026-12-12 ("Do both", answering the proposed registered dilemma test) after step 2 met level 2 and level 1
(RESULTS.md section 2). A check added after step 2, not registered, found that a lone over-grazer has more
offspring than its restrained patch-mates over its first few hundred steps, but by step 1,000 the edge was small
(offspring next to the parent) or reversed (random placement). That left open whether restraint costs the
individual (a dilemma that the patch structure solves) or simply pays (mutual benefit, the easy case).

## Goal, how, chance, where

- **Goal (PredPreyGrass/CLAUDE.md section 1):** decides how to read step 2's level 2 result (once restraint is
  common, rare over-grazers are selected out) and level 1 result (restraint starting rare spreads and persists
  while over-grazers keep arising). The goal requires a dilemma: inside a mixed group, defectors out-reproduce
  cooperators. Without one, the result is mutual benefit, the easy case.
- **How:** two measures, registered before they are computed on fresh seeds:
  - (P) the Price decomposition that Pepper & Smuts used to argue for selection between patches (not measured in
    step 1): selection on over-grazing split exactly into a within-patch and a between-patch part;
  - (L) the lifetime offspring of a forager switched to over-grazing, against the same forager left unswitched (same
    state, same random seed): the private lifetime payoff of over-grazing. Also reported: against the restrainers
    that shared its patch.
- **What it can and cannot show:** both measures are taken with the patch structure in place, so they describe
  realised selection and payoffs under these spatial conditions, not a payoff with the spatial mechanism removed.
  A lifetime payoff of over-grazing at or below zero means that, here, restraint costs the individual nothing over
  its life; it does not say whether that comes from the patch structure.
- **Chance (estimate record):**
  - P1 (within-patch selection favours over-grazers): next to the parent ~85%, random placement ~85%. The pilot
    (below) showed it in 3 of 3 runs.
  - P2 (between-patch selection favours restraint): ~90% in each placement.
  - C1 (switching to over-grazing raises the forager's own lifetime offspring): next to the parent ~45% (the
    post-hoc patch-mate comparison had +0.08 by step 1,000, interval 0.02 to 0.14, on other seeds); random placement
    ~15% (post hoc −0.15).
  - Verdict DILEMMA: next to the parent ~40%, random placement ~12%.
  - Batch valid ~85%.
- **Where:** `EvolvedCooperation/ecological_models/restrained_grazing/` (new `dilemma.py`, reusing the id-tracking
  replay in `analysis/within_patch.py`, which is tested to reproduce the registered simulator exactly).

## Model

Unchanged from step 2 (PREREG.md R1-R9 plus mutation). Cells: primary w = 4, g = 5; wide control w = 8, g = 5.
Restrained foragers take 50% of a plant, over-grazers 99%; neutral arms give both labels the same rate.

## Part P: Price decomposition

- **Groups:** a forager's group is the patch it stands on at the start of a window. Foragers in gaps (no plants)
  are left out of that window.
- **Fitness in a window of T steps:** w = 1 if the forager is alive at the window's end, plus its own births in the
  window. z = 1 for an over-grazer.
- **Split:** cov(w, z) = Σ_k n_k (W_k − W̄)(Z_k − Z̄) / n (between patches) + Σ_k Σ_{i in k} (w_i − W_k)(z_i − Z_k) / n
  (within patches), exact. Each part divided by W̄ is a selection differential on that window's starting cohort.
  Parts are summed over consecutive windows per run. Because foragers move between patches and gaps, the sums are
  selection among successive starting cohorts; they do not add up exactly to the change in over-grazer frequency.
- **Primary window: T = 10 steps.** A newborn starts with 50 energy and loses 2 a step, so it cannot starve within
  10 steps; it can breed within 10 steps only by gaining about 6 or more energy in nearly every step (rare), and such
  grandchildren are not counted. So births in the window are nearly the window's offspring alive at its end, and
  fitness is close to the number of the forager's copies at the window's end.
  T = 100 and T = 1,000 (fitness over longer horizons; offspring that die within the window still count) are
  reported, not judged.
- **Arms (each with offspring next to the parent and placed at random):**

  | Arm | Cell | Rates (R, U) | Start | Runs | Length |
  | --- | --- | --- | --- | --- | --- |
  | PX_P | primary | 0.5, 0.99 | 20 restrained + 20 over-grazers, μ = 0 | 100 | until one type is gone, at most 10,000 steps |
  | PX_N (neutral) | primary | 0.5, 0.5 | same | 100 | same |
  | PX_W (wide control) | wide | 0.5, 0.99 | same | 100 | same |
  | PE_P (descriptive) | primary | 0.5, 0.99 | 40 restrained, μ = 0.01, 20,000-step burn-in | 20 | 80,000 steps |

- **Interval:** mean of the per-run sums over runs; 95% interval from 10,000 bootstrap resamples of runs.

## Part L: lifetime comparison

- For each arm, 40 fresh burn-ins of 20,000 steps with one type only (40 foragers to start, μ = 0), then 50 trials
  per burn-in. A trial switches one random living forager to the other type, as in step 2, and runs (μ = 0, no early
  stop) for at most 5,000 steps.
- **Primary measure (self):** the focal forager's own births from the switch until its death (or step 5,000),
  minus its own births in a run from the same burn-in state with the same trial seed but no switch. All trials.
- **Reported measure (patch-mates):** the focal forager's own births after the switch minus the mean of the same for
  the foragers on its patch at the switch, in the switched run. Trials with no patch-mates are left out.
- **Interval:** mean over trials; 95% interval from 10,000 bootstrap resamples of burn-ins.
- **Arms (each placement):** L_D_P (over-grazer into restrainers, primary), L_D_N (neutral label), L_D_W (wide
  control), L_R_P (restrainer into over-grazers), L_R_N (neutral label among over-grazers).

## Criteria and verdicts (per placement)

- **P1:** PX_P within-patch part, interval above 0 (within-patch selection favours over-grazers).
- **P2:** PX_P between-patch part, interval below 0 (between-patch selection favours restraint). Pepper & Smuts'
  pattern; reported as a criterion, not part of the dilemma verdict.
- **P0:** PX_P within-patch interval at or below 0.
- **C1:** L_D_P self difference, interval above 0 (switching to over-grazing raises the forager's own lifetime
  offspring). **C0:** interval at or below 0.
- **L1 / L0 (reported):** the same for the patch-mate difference.
- **Verdict:**
  - DILEMMA = P1 and C1. Restraint costs the individual, both in mixed patches and over a lone forager's life.
    Step 2's levels then count as restraint maintained against a dilemma, under these spatial conditions.
  - SHORT_RUN_TEMPTATION = P1 and C0. Within-patch selection favours over-grazers, but a lone forager does not
    gain lifetime offspring by over-grazing.
  - NO_DILEMMA = P0 and C0. Step 2's result reads as mutual benefit, the easy case.
  - UNRESOLVED = anything else (including any interval that spans 0).
- **Level 1 reading (reported):** if the L_R_P self interval is above 0, a forager among over-grazers gains lifetime
  offspring by switching to restraint; step 2's level 1 spread then reads as restraint paying the rare individual
  under these spatial conditions (the easy case in that direction).

## Validity (checked before the verdicts are read; per placement)

- **V1:** PX_N within and between intervals both include 0.
- **V2:** the L_D_N interval includes 0.
- **V3:** in L_D_P and L_R_P, at most 5% of focal foragers alive at step 5,000 in the switched or unswitched run,
  at most 5% of patch-mates alive at step 5,000, and at least 30 of 40 burn-ins alive in each.
- If any of these fails, that placement's verdict is INVALID; it is reported as such, not rerun with changes.

## Reported, not judged

T = 100 and T = 1,000 Price parts; PX_W and L_D_W (wide control: expected to favour over-grazers); PE_P at
equilibrium with mutation; L_R_N; patch-mate differences; windows per run; end over-grazer share; censoring shares.
In the neutral lifetime arms the self difference is 0 by construction (a label switch changes nothing; tested).

## Timing pilot (disclosed)

While choosing the window, 6 Price runs and one lifetime burn-in were run on seeds now excluded (bases 3.0e9 and
3.5e9). The registered batch uses bases 3.1e9 and 3.6e9. With T = 1,000, the mixed-start runs lost over-grazers
within one window, so T = 1,000 could not split selection over time; this motivated T = 10 as primary. Pilot at
T = 10, offspring next to the parent: within-patch part +0.08 and +0.08 (2 runs), between −0.08 and −0.27;
random placement, 1 run: +0.57 and −0.74. Neutral, 1 run: within −0.32, between −0.12 (runs last the full 10,000
steps, so neutral sums are noisy).

## Budget and stops

One batch, about 10 minutes on 30 cores. No reruns with changed settings. After this, the next step (a port towards
PredPreyGrass) needs the user's approval, which was given on 2026-12-12 together with this step.

## Run

```
.conda/bin/python -m ecological_models.restrained_grazing.dilemma --out ecological_models/restrained_grazing/data/step3
```
