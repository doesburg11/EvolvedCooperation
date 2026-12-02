# Rung 8a theory screen: food from the environment (2026-12-02, revised with rung 7b's result)

`theory.py` in this folder holds a calculation plus a store-only simulation (no games, no selection between types).
It was first written and run on 2026-12-02 with rung 7a's values, while rung 7b's registered run was still running.
It was revised and rerun the same day with rung 7b's measured values, after that run. Both versions came before any
rung-8a model code and before the rung-8a pre-registration was agreed. Run from the repo root (about 1 min):

```bash
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8a_food.theory
```

Output: `theory_output.txt`.

## What changes

Rung 7b's model with one change: food replaces the fixed baseline income y = 1 per individual per step.

- Each step, F = N × y = 2,000 units, each worth 1, go one at a time to uniformly random individuals.
- An individual's food in a step is Binomial(F, 1/N): mean 1, variance 1 − 1/N ≈ 1, independent of its strategy,
  its store and its partner.
- The store update becomes S ← ((1 − δ) S + food) + π, where δ = 0.01 is the leak per step and π is the step's gift
  balance (−c = −0.5 for each own executed give, +b = +1.5 for each gift received).
- κ = 100 is the birth cost. Only individuals with S ≥ κ (δ S ≥ 1) can be drawn as parents.

## Results

1. **Mean incomes are unchanged.**
   - Rung 7b's current-mix, age-averaged approximation uses mean incomes only, so for rung 8a it gives rung 7b's
     prediction exactly.
   - For the test and p0 arms that prediction matched rung 7b's simulation to within 0.01. For the control and the
     unconditional-sharing arm it did not (point 5).
2. **The added spread of the store** (a stationary, food-only benchmark).
   - For independent steps, food adds a variance of δ / (2 − δ) × Var(food) = 0.0050 to δ S. That is a standard
     deviation of 0.071, or 7.1 units of S.
   - At age a (updates since birth) the added variance is that times 1 − (1 − δ)^(2a): 0.18 at a = 10, 0.87 at
     a = 100.
   - At the end of rung 7b the within-type variance of δ S was 0.08–0.22 in the test arm and 0.04–0.18 in p0, so
     food adds 2–12% there.
   - In the control it was 0.004–0.033, so food adds 15–130%.
3. **Without eligibility, a common factor (normal approximation).**
   - For a normal δ S the expected parent weight gains a factor exp(Var / 2) = 1.0025.
   - That factor is the same for every type, so in this approximation it cancels. It does not show that the
     process with birth costs and resets is exactly unchanged.
4. **The normal approximation fails near the eligibility line.**
   - For X = δ S, normal with mean m and variance v, the eligible weight is E[exp(X) 1(X ≥ 1)] = exp(m + v/2)
     Φ((m + v − 1)/√v).
   - Test and p0 arms: every type is far above the line, so the factor is the common 1.0025 and cancels.
   - Control, with rung 7b's end means and variances, the approximation gets the eligible shares wrong:

     | Type | Approximation | Measured in rung 7b (last 10,000 steps) |
     | --- | --- | --- |
     | ALLD | 0.43 | 0.54 |
     | TFT | 0.45 | 0.25 |

   - The first version of this screen relied on that approximation, so its control illustration (TFT +1.3% relative
     to ALLD) is withdrawn.
5. **Rung 7b had a knife-edge** (exact, in floating point; point 5 of the output).
   - κ = y / δ is exactly where the store of an individual with a zero gift balance settles.
   - A newborn starts at exactly κ. With π = 0 it stays exactly there, so it remains eligible.
   - An individual at κ that has a net loss (one give of 0.5, or paying κ) climbs back towards κ from below and
     never reaches it (checked from 99.5 and from 0): with a zero gift balance afterwards it stays barred until
     a gift lifts it to κ or above.
   - An individual at κ that receives a gift falls back towards κ from above and never drops below it: it stays
     eligible until a give or a payment takes it below κ.
   - Away from κ a single event need not change the side (a give at S = 150 leaves it eligible, a gift at S = 50
     leaves it barred), and a replacement resets the store. But in the control's ALLD world, where gift balances
     are mostly zero and stores sit at or just below κ, eligibility near the line keeps a lasting record of
     whether the last event that crossed κ was a gain or a loss.
   - TFT gives occasionally and receives little, so it ends up barred more often than ALLD, which never gives.
     This is a candidate explanation for rung 7b's control (TFT barred 0.75 against ALLD 0.46 late in the run;
     TFT 0.005 at the end against the screen's 0.19). It is post hoc and only partly checked (point 6).
   - With random food the store fluctuates around κ with a standard deviation of 7.1 units. One give (0.5) is
     0.07 standard deviations and one gift (1.5) is 0.21, and the memory of either fades within about 100 steps.
     After paying κ, the expected store is back within one standard deviation of κ after about 264 updates.
   - **Food therefore removes the knife-edge.**
6. **Store-only simulation.**
   - Set-up:
     - N = 2,000 individuals in rung 7b's end mix for the control or the unconditional arm.
     - Each step's gift balance is drawn independently: gifts received and given are Poisson counts, with
       per-type rates fitted to rung 7b's end mean and variance of the last-step gift balance. ALLD gives nothing.
       Both moments are matched only for TFT; for ALLD, ALLC, GTFT and WSLS a two-moment fit is infeasible and
       only the mean is matched (control variances: ALLD 0.030 against 0.074 measured, ALLC 0.70 against 0.04,
       GTFT 0.19 against 0.17, WSLS 0.36 against 0.24; printed in the output). The simulation therefore shows
       behaviour under these surrogate gift balances, not under the measured gift noise.
     - The store update, eligibility, the restricted softmax parent draw (with rung 7b's fallback draw from
       everyone, which never occurred) and the cost follow rung 7b.
     - A uniform death is followed by a newborn of the dead individual's type, so the mix stays fixed. There is no
       mutation, so a parent drawn as its own death site is a self-replacement: no cost, store kept, not a birth.
     - 30,000 steps, measured after 10,000; three seeds.
   - Not represented: partners (gift balances are independent across steps, while partners persist for about 10
     steps), memory, mutation and selection.

   | Arm | Income | Barred ALLD | Barred TFT | Births per individual-step × N, ALLD | Same, TFT |
   | --- | --- | --- | --- | --- | --- |
   | Control | Fixed (rung 7b) | 0.19 | 0.35 | 1.01 | 0.82 |
   | Control | Random food (rung 8a) | 0.50 | 0.49 | 1.01 | 0.95 |
   | Control | Rung 7b measured | 0.46 | 0.75 | – | – |
   | Unconditional | Fixed (rung 7b) | 0.19 | 0.61 | 1.01 | 0.40 |
   | Unconditional | Random food (rung 8a) | 0.50 | 0.59 | 1.01 | 0.91 |
   | Unconditional | Rung 7b measured | 0.42 | 0.85 | – | – |

   - **Calibration:** with fixed income the simulation reproduces the direction of rung 7b's control (TFT barred
     more often than ALLD) but not the levels; it underestimates both barred shares by 0.2–0.4. The likely causes
     are the omitted partner persistence (gifts come in runs) and the mean-only fits (ALLD's variance is 0.4 times
     the measured one). So the
     simulation shows a direction and a rough size, not a calibrated prediction.
   - **With random food** ALLD and TFT are barred about equally often (0.50 and 0.49 in the control), and TFT's birth
     rate per individual rises close to ALLD's (0.95 against 1.01, from 0.82). In the unconditional arm it rises from 0.40
     to 0.91.
   - ALLC, GTFT and WSLS stay barred (their δ S sits 0.33–1.35 below the line, about 5–19 standard deviations of the
     food spread).
   - Test arm (normal gift balances with rung 7b's end means and variances): almost nobody is barred with either income
     (at most 0.0003). Births per individual-step × N are about 1.01 for GTFT and 0.31–0.34 for ALLD, as measured in rung 7b (1.04
     and 0.36).

## What it means for the rung

- **Test and p0 arms:** expected practically where rung 7b left them. Every type is far above the eligibility line;
  in the normal approximation random food adds only a common factor there, and the store-only simulation finds
  no change in barred shares (almost none barred with either income).
- **Control and unconditional-sharing arm:** random food is expected to change them more than the first version of
  this screen said, in the opposite direction from rung 7b.
  - By removing rung 7b's knife-edge it is expected to reduce TFT's disadvantage in eligibility against ALLD; in
    the store-only simulation it removes most of it, but that simulation is not calibrated (a hypothesis for the
    run).
  - So the expected direction is more TFT and less ALLD at the end than in rung 7b: a partial return towards rung
    7a's control (ALLD 0.77, TFT 0.21).
  - The size is not predicted: the store-only simulation is not calibrated, and it fixes the mix.
  - Cooperation in the control should stay near zero (TFT defects against ALLD), so the control is still expected to
    fail its endpoints.
- **Implication for rung 7b:** rung 7b's control result (ALLD 0.987) is plausibly in part an artefact of setting κ
  exactly at the zero-gift fixed point, which rung 8a removes. This does not affect rung 7b's verdict: its test arm
  never came near the line.
- **What the screen does not represent:** the correlation between a store and a partner, chance runs of food over
  many steps, or selection between types (the store-only simulation fixes the mix). The run measures those.
