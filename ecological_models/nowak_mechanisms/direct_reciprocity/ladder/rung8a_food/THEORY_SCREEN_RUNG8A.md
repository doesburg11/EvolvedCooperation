# Rung 8a theory screen: food from the environment (2026-12-02)

Calculation only, no simulation: `theory.py` in this folder, written and run 2026-12-02, before any rung-8a model
code, before the rung-8a pre-registration was agreed, and while rung 7b's registered run was still running. Run from
the repo root (seconds):

```bash
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8a_food.theory
```

Output: `theory_output.txt`.

## What changes

Rung 7b's model with one change: the fixed baseline income y = 1 per individual per step is replaced by **food**.
Each step F = N × y = 2,000 units, each worth 1, go one at a time to uniformly random individuals. An individual's
food in a step is Binomial(F, 1/N): mean 1, variance 1 − 1/N ≈ 1, independent of its strategy, its store and its
partner. The store update becomes S ← ((1 − δ) S + food) + π.

## Results

1. **Mean incomes are unchanged**, so rung 7b's current-mix, age-averaged approximation, which uses mean incomes
   only, gives rung 7b's prediction exactly (`../rung7b_birth_cost/theory_output.txt`: test ALLD 0.004, GTFT 0.842,
   cooperation 0.832; p0 cooperation 0.877; control ALLD 0.80; unconditional arm ALLD 0.93).
2. **Added spread of the store: a stationary, food-only benchmark.** For independent steps and a store that has
   run for a long time, the variance food adds to δ S is δ / (2 − δ) × Var(food) = 0.0050 (standard deviation
   0.071); at age a (updates since birth) it is that times 1 − (1 − δ)^(2a) (0.18 at a = 10, 0.87 at a = 100, 0.99
   at a = 230). Birth resets, the eligibility rule and parent costs couple food to later store changes and are not
   represented, so adding 0.005 to a measured variance is a benchmark, not a prediction. At the end of rung 7a's
   runs the within-type variance of δ S was 0.07-0.19 in the test and p0 arms and 0.009-0.036 in the control.
3. **Without eligibility, no effect on selection between types.** For a normally distributed δ S the unrestricted
   parent weight E[exp(δ S)] gains a factor exp(Var / 2) = 1.0025, the same for every type, which cancels.
4. **With eligibility (rung 7b's rule) the factor depends on the type.** For X = δ S normal with mean m and variance
   v, the eligible weight is E[exp(X) 1(X ≥ 1)] = exp(m + v/2) Φ((m + v − 1)/√v), and adding variance changes it
   by a factor that depends on how close m is to 1. With rung 7a's measured means and variances (no birth cost, so
   an illustration, not a prediction):
   - test and p0 arms: every type is far above the line (eligible share 1.000 before and after), so the factor is
     the common 1.0025 and cancels;
   - control: ALLD's eligible share falls from 0.669 to 0.641 and TFT's from 0.597 to 0.580; the eligible-weight
     factors are 0.976 (ALLD) and 0.989 (TFT), a relative gain of about 1.3% for TFT. GTFT, ALLC and WSLS, whose
     δ S is well below 1, gain large relative factors (8.8-20.7) on eligible shares of 0.000-0.003, i.e. a
     negligible absolute weight.

## What it means for the rung

In the test and p0 arms random food with the same mean is expected to leave the outcome practically where rung 7b
leaves it (every type far from the eligibility line). In the control it changes eligibility near the line, slightly
in TFT's favour against ALLD in this illustration; whether that matters is for the run to show. The rung's
purpose is structural: income now arrives from the environment in discrete units shared out at random, the form
that rung 8b (rare large catches) changes. The screen does not represent the correlation between a store and a
partner, the birth rule's barred shares or chance runs of food over many steps; the run measures those.

**To do before agreement:** recompute point 2 and 4 with rung 7b's measured values once its run has finished (the
screen currently uses rung 7a's, which has no birth cost).
