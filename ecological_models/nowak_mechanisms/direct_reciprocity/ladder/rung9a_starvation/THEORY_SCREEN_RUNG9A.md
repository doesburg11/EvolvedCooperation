# Rung 9a theory screen: starvation (2026-12-03)

Script: `theory.py` in this folder; output: `theory_output.txt`. Run from the repo root with
`./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9a_starvation.theory`.

**The change.** Rung 8b's model, plus a starvation line σ. After a step's store update, every individual with
S < σ dies, and each starvation death is refilled by the usual birth draw (an eligible parent, softmax over δS,
cost κ = 100), so N stays 2,000. The one random death per step of the Moran replacement stays.

## Points

1. **Time without food.** A newborn starts at κ = 100. With no food and no gifts it falls below σ = 25 after 138
   steps, below 50 after 69, below 64 after 45 and below 75 after 29. The chance of getting no catch of L = 20 in
   that time is 0.001, 0.032, 0.105 and 0.234.
2. **PPG anchor.** In `cooperative_hunting` a predator reproduces at 4.8 energy and halves its energy with the
   newborn, so a newborn starts with at least 2.4 and dies at 0. On upkeep alone (0.053 per step) that is about 45
   steps without food, which σ = 64 matches here.
3. **The birth cost and the line.** A parent pays κ, the whole newborn store. With eligibility S ≥ κ (rung 8b) a
   parent at S_p < κ + σ is left below the line and dies at the next store update unless that step's food and
   gifts lift it. In PPG a parent keeps half its energy, so a birth alone never kills it.
4. **Store-only simulation, eligibility S ≥ κ** (as rung 8b's screen, calibrated on rung 8b's end mixes and
   last-step gift balances; fixed mix; 3 seeds × 30,000 steps, measured after 10,000). Refills as proposed: in
   increasing index order, eligibility and weights from the current stores, fallback over everyone with S ≥ σ at
   that moment (refilled newborns included). Deaths per step (1 = rung 8b) and the share of starvations that hit
   an individual within 20 steps after it paid for a birth (a timing association, not a measured cause):

   | Arm | σ = 25 | σ = 50 | σ = 64 | σ = 75 |
   | --- | --- | --- | --- | --- |
   | Test | 1.001 | 1.001 | 1.002 | 1.002 |
   | p0 | 1.000 | 1.001 | 1.001 | 1.002 |
   | Control | 2.9 (0.84 post-birth) | 1,946 (1.00) | 1,969 (1.00) | 1,980 (1.00) |
   | Unconditional | 2.3 (0.87) | 1,947 (1.00) | 1,969 (1.00) | 1,980 (1.00) |

   In the test and p0 arms starvation is negligible at every σ (at most 0.002 starvation deaths per step): the
   reciprocators' stores sit around 330. In the control and the unconditional arm, which are mostly defectors
   with stores near κ, σ = 25 almost triples the deaths, mostly in individuals that paid for a birth shortly before.
   Any σ ≥ 50 collapses into an almost complete turnover every step: a refilled newborn starts at κ, so it is at
   once an eligible parent; paying leaves it at 0, below the line, and it starves at the next update.
5. **The same with eligibility S ≥ κ + σ** (a parent must stay at or above the line after paying, so a store can
   fall below σ only through the store update: leak, food and gifts; a newborn at κ is not eligible):

   | Arm | σ = 25 | σ = 50 | σ = 64 | σ = 75 |
   | --- | --- | --- | --- | --- |
   | Test | 1.000 | 1.000 | 1.000 | 1.000 |
   | p0 | 1.000 | 1.000 | 1.000 | 1.000 |
   | Control | 1.45 (0.33 post-birth) | 6.3 (0.42) | 9.2 (0.22) | 14.4 (0.10) |
   | Unconditional | 1.26 (0.36) | 5.6 (0.49) | 8.0 (0.28) | 12.2 (0.13) |

   - The cascade through births is gone, but at σ ≥ 50 the control still churns (4-13 starvations per step):
     barred shares round to 1.00 for every type, the usual draw falls back to everyone in most steps (112,137 to
     740,069 fallback draws over the 3 × 20,000 measured steps), and 25-85% of refills are unfunded.
   - At σ = 25 with the margin: control starvation deaths per individual-step × N are ALLC 28.0, WSLS 11.0, GTFT
     3.2, TFT 0.38, ALLD 0.33. Per individual, the giving types starve 10-85 times as often as ALLD; weighted by the
     mix (ALLD 0.83), ALLD accounts for about 60% of the starvation deaths. Births per individual-step × N: ALLD
     1.47, TFT 1.41. Barred shares rise from about 0.55 to about 0.83 for ALLD and TFT (starvation and the bar at 125 together), with no
     fallback draws. Test arm: no starvation, barred shares 0.006-0.017 (rung 8b: below 0.003), birth rates within
     0.015 of the σ = 0 line (ALLD 0.348 → 0.333).
   - Calibration (σ = 0 line against rung 8b's measured late barred shares): control ALLD 0.547 against 0.551, TFT
     0.562 against 0.567, GTFT 0.833 against 0.854, WSLS 0.977 against 0.962. The unconditional arm is again not
     matched (TFT 0.392 against 0.495), as in rung 8b's screen. The Poisson fit of the gift balances cannot match
     both measured moments for every type (control ALLC variance 0.075 measured, 0.709 fitted; ALLD 0.104 and 0.045);
     the gift balances are independent across steps, without the correlation that persistent partners give.
     Matching barred shares near κ does not validate the starvation rates near σ, which are exploratory.
   - Not represented, as before: partners, memory, mutation and selection between types. A fixed mix cannot show
     whether the starving types die out.

## What it means for the rung

- **σ.** The PPG anchor (σ = 64) does not carry over: with a fixed population and a total food inflow equal to
  the leak at κ, an individual with no gifts and no births settles at a mean store of κ = 100 (a benchmark; gifts,
  births and resets move the real stores), with a spread of about 32 from the catches, and a line at 50 or above
  makes non-reciprocal populations starve en masse. In PPG the population size adjusts to food (rung 10 here). The
  proposal is **σ = 25**, a deliberately mild line rather than a calibration: a newborn without food or gifts
  survives 138 steps (chance of no catch 0.001), and in the fixed-mix control with the margin, starvation adds
  about 0.45 deaths per step.
- **Eligibility.** The proposal is **S ≥ κ + σ** (a birth must leave the parent at or above the line). Without it,
  0.84 of the control's starvations come within 20 steps after the individual paid for a birth, a timing
  association that does not separate the cost of paying the whole newborn store from food luck. The margin is a second change to the birth rule:
  it raises the bar from 100 to 125 also in steps in which nobody starves, and in the control, with starvation and
  the margin together, the barred shares of ALLD and TFT rise from about 0.55 to about 0.83. The screen has no
  margin-only case, so the pre-registration adds margin-only arms.
- **Test and p0 arms:** expected practically where rung 8b left them (no starvation; barred shares up to about
  0.02).
- **Control:** expected to fail again, with a much higher starvation risk per individual for the giving types (ALLC,
  WSLS, GTFT); how far that moves the final shares, the screen does not predict.
- **Unconditional arm and margin-only arms:** no prediction.
- **What the screen does not show:** at σ = 25 the test arm's stores stay far above the line in this screen, which
  holds rung 8b's positive gift balances fixed, and in rung 8b only 0.02% of test-arm gifts went to a recipient
  below κ. The screen does not measure how much a gift is worth to its recipient, nor what happens to the stores
  when gifts stop creating energy; that is rung 9b's screen (conserved transfer), which can use the gift-store
  histograms of rungs 8b and 9a.
