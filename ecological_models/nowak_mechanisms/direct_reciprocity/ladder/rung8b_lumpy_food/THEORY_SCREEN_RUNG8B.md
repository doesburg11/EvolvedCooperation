# Rung 8b theory screen: lumpy food (2026-12-03)

Script: `theory.py` in this folder; output: `theory_output.txt`. Run from the repo root with
`./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8b_lumpy_food.theory`.

**The change.** Rung 8a deals out F = 2,000 food units per step one by one to random individuals. Rung 8b deals out
the same F as K = F / L catches of L units, each to a random individual (with replacement). An individual's food in
a step is L × Binomial(K, 1/N): mean 1 as before, variance L (1 − 1/N). L = 1 is rung 8a exactly.

## Points

1. **Size of the effect on the store (a stationary AR(1) benchmark: independent steps, no births or costs).** The
   food adds a variance of δ / (2 − δ) × Var(food) to δS: 0.005 at L = 1 (rung 8a), 0.10 at L = 20 and 0.25 at
   L = 50 (standard deviations of 7, 32 and 50 store units, against κ = 100). Under an independent, additive,
   normal approximation and without eligibility, the softmax gives every type the same factor exp(Var / 2) (1.05
   at L = 20), which cancels between types. Real catches are discrete and skewed, and eligibility and costs couple
   stores to births, so this only sets the scale.
2. **Choice of L = 20, an approximate scale from the PPG model.** In `cooperative_hunting` prey start with about 1.1
   energy (`initial_prey_energy_mean`; a catch yields the prey's current energy, which varies), a predator pays
   0.053 per step in upkeep and needs 4.8 to reproduce: a catch is roughly 21 steps of upkeep and a birth roughly
   4.4 catches. With L = 20 a catch is 20 steps of mean income and a birth (κ = 100) is 5 catches. L = 50 is shown
   for sensitivity.
3. **Time without food.** At L = 20 an individual gets no catch for 20 steps with probability 0.37 and for 50 steps
   with probability 0.08; without food and gifts its store falls from κ to 82 in 20 steps and to 61 in 50. A
   newborn starts at κ and, without gifts, is barred from its first step without a catch. A single first catch
   restores eligibility if it comes within 22 steps (100 × 0.99^t + 20 ≥ 100), which happens with probability
   about 0.67; otherwise it needs a second catch.
4. **Store-only simulation**, as in rung 8a's screen, now calibrated on rung 8a's measured end mixes and last-step
   gift balances (barred share over the measured window / births per individual-step × N):

   | Arm | L | ALLC | ALLD | TFT | GTFT | WSLS |
   | --- | --- | --- | --- | --- | --- | --- |
   | Control | 1 | 1.00 / 0.00 | 0.49 / 1.01 | 0.55 / 0.93 | 1.00 / 0.01 | 1.00 / 0.00 |
   | Control | 1, measured in rung 8a | 1.00 | 0.54 | 0.58 | 0.99 | 1.00 |
   | Control | 20 | 1.00 / 0.00 | 0.56 / 1.01 | 0.57 / 0.98 | 0.86 / 0.33 | 0.98 / 0.03 |
   | Control | 50 | 0.98 / 0.05 | 0.57 / 1.01 | 0.58 / 1.00 | 0.78 / 0.42 | 0.91 / 0.15 |
   | Unconditional | 1 | 1.00 / 0.00 | 0.19 / 1.00 | 0.11 / 1.19 | 0.30 / 0.89 | 0.97 / 0.04 |
   | Unconditional | 1, measured in rung 8a | 0.88 | 0.49 | 0.47 | 0.78 | 0.83 |
   | Unconditional | 20 | 0.97 / 0.04 | 0.45 / 1.00 | 0.35 / 1.19 | 0.49 / 0.91 | 0.75 / 0.43 |
   | Test | 1 | 0.0001 / 0.98 | 0.0004 / 0.31 | 0.0001 / 0.89 | 0.0000 / 1.01 | 0.0000 / 0.98 |
   | Test | 20 | 0.0001 / 0.96 | 0.003 / 0.29 | 0.0001 / 0.86 | 0.0001 / 1.01 | 0.0000 / 0.99 |
   | Test | 50 | 0.0001 / 0.93 | 0.006 / 0.34 | 0.0001 / 0.90 | 0.0001 / 1.01 | 0.0001 / 0.98 |

   - Calibration: at L = 1 the simulation is close to rung 8a's measured control (ALLD 0.49 against 0.54, TFT 0.55
     against 0.58), but not to its unconditional arm (ALLD 0.19 against 0.49): that arm's averages mix 4 recovered
     runs with 96 that were not, so its average gift balances describe no single run. The unconditional lines are
     therefore shown only for direction.
   - Test arm: practically nobody is barred at any L (at most 0.006 for ALLD at L = 50), and the birth rates per
     type change by at most about 0.04 at L = 20 and 0.05 across L = 1, 20, 50 (simulated estimates, no uncertainty
     reported).
   - Control: with lumpy food, the giving types whose average gift balance is negative (GTFT −0.35, WSLS −0.74 per
     step) are sometimes lifted above κ by a catch, so they reproduce at all (GTFT 0.01 → 0.33, WSLS 0.00 → 0.03
     at L = 20); TFT's birth rate comes close to ALLD's (0.98 against 1.01).
   - Not represented, as in rung 8a's screen: partners, memory, mutation and selection between types.

## What it means for the rung

- **Test and p0 arms:** expected practically where rung 8a left them; the reciprocators sit far above the line and
  lumpy food does not change their mean income.
- **Control:** expected to fail its endpoints again (cooperation stays near zero), with a further small loosening
  for the giving types (GTFT and WSLS reproduce somewhat, TFT about as often as ALLD); by how much the final shares
  move, the screen does not predict.
- **Unconditional arm (reported):** no prediction. The screen fixes the mix, so it cannot model a recovery, and its
  calibration fails for this arm. That lumpy food might bring more recoveries than in rung 8a (rung 8a's addendum:
  recoveries began with nearly neutral TFT growth) is a conjecture.
- **What lumpy food does not do here:** gifts still create energy (b > c) and are not tied to the recipient's
  state, and survival does not depend on energy. The benefit of sharing that lumpy food could create (risk pooling,
  see the README's open idea) needs starvation (rung 9a) and conserved transfers (rung 9b). Rung 8b adds the food
  structure those rungs need, and records the joint distribution of donor and recipient stores at each gift for
  the later screen.
