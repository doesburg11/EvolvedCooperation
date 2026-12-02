# Rung 7a theory screen: an energy store (2026-12-02)

Calculation only, no simulation: `theory.py` in this folder, written and run 2026-12-02, before any rung-7a model
code and before the rung-7a pre-registration was agreed. Run from the repo root (about 6 min, as its own process):

```bash
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung7a_energy_store.theory
```

Output: `theory_output.txt`.

## What it computes

Rung 6b's recursion (N = 2,000, 50,000 steps = 25 turnovers, alternating donation game b = 1.5, c = 0.5,
6 turns per step, failed help e = 0.05, mutation μ = 0.01, bounded memory M = 5 through the re-meeting rate r;
approximations as in `../rung1_shuffled/THEORY_SCREEN_RUNG1.md` and `../rung6b_bounded_memory/THEORY_SCREEN_RUNG6B.md`).
The change: each individual has an energy store S, updated every step as

  S ← (1 − δ) S + y + π,

- y: baseline income per step (y = 1, the value of rung 6b's `base_fitness`);
- π: the step's gift balance, −c for each of the individual's own executed gives and +b for each gift received
  (the quantity rungs 3-6b call the step payoff);
- δ: the share of the store lost per step (the leak).

The reproduction weight is exp(δ S / T), T = 1 (the softmax temperature of rungs 0-6b). δ S is an exponentially
weighted average of recent income y + π, with weight δ on the latest step, so its typical size does not depend on
δ: at a constant income it settles at y + π. With δ = 1, δ S = y + π, which is rung 6b's fitness, so **δ = 1 is
rung 6b exactly**. A new individual starts with S = y / δ, the store of an individual whose gift balance has been
zero; at step 0 everyone does.

Two calculations:

1. **δ = 1:** rung 6b's screen (weights E[exp(y + π)] over pair states and partner types).
2. **δ < 1, a current-mix, age-averaged approximation:** an individual's income is taken as its type's mean
   gift balance π̄ against the *current* mix, without fluctuation and without lag (as if the mix had been the
   current one throughout its life). Stores are updated before the parent draw, so an individual that has
   completed a updates before the step has δ S = y + π̄ (1 − (1 − δ)^(a + 1)) at the draw. Its type's weight is
   the average of exp(δ S) over the population's age distribution (death is uniform, so P(a) = (1/N)(1 − 1/N)^a;
   at step t the founders have a = t). In the shuffled arm π̄ per type is 3 (b × the partner's mean give rate −
   c × the own give rate), from rung 4's fixed point. What it leaves out:
   - the variance of income, and with it Jensen's bonus for variable income that the δ = 1 weights include;
   - the lag of a store behind past mixes (the excess z = δ S − y follows z ← (1 − δ) z + δ m with m the income
     of each past step, not the current one), and any correlation between a store and the current partners;
   - type-specific age structure: under selection and mutation the strategies' age distributions differ, while
     the calculation uses the population's for every type;
   - the identity rule's exception: an unmutated offspring on its parent's own site keeps its store and age, so
     an individual's chance of a reset is [1 − (1 − μ) p_i] / N rather than 1/N (a small correction here).

   It approximates slow stores when income averages over several partnerships while the mix changes little. It
   is not an estimate for a given δ, and the model at a given δ is not necessarily between the two
   calculations.

## Results

Shares after 25 turnovers (step 50,000):

| Arm | Store | ALLC | ALLD | TFT | GTFT | WSLS | Reciprocal | Cooperation | Endpoints |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test | δ = 1 (rung 6b) | 0.043 | 0.007 | 0.068 | 0.700 | 0.182 | 0.950 | 0.816 | met |
| Test | δ = 0.1, current mix | 0.031 | 0.004 | 0.020 | 0.846 | 0.100 | 0.966 | 0.833 | met |
| Test | δ = 0.01, current mix | 0.030 | 0.004 | 0.020 | 0.845 | 0.101 | 0.966 | 0.832 | met |
| Test | δ = 0.001, current mix | 0.029 | 0.004 | 0.026 | 0.832 | 0.109 | 0.967 | 0.830 | met |
| p0 | δ = 1 (rung 6b) | 0.048 | 0.007 | 0.334 | 0.342 | 0.269 | 0.945 | 0.874 | met |
| p0 | δ = 0.01, current mix | 0.038 | 0.004 | 0.338 | 0.363 | 0.257 | 0.958 | 0.877 | met |
| Shuffled | δ = 1 (rung 6b) | 0.003 | 0.726 | 0.256 | 0.010 | 0.005 | 0.271 | 0.012 | not met |
| Shuffled | δ = 0.1, current mix | 0.003 | 0.765 | 0.219 | 0.008 | 0.005 | 0.232 | 0.011 | not met |
| Shuffled | δ = 0.01, current mix | 0.003 | 0.762 | 0.221 | 0.009 | 0.005 | 0.235 | 0.011 | not met |
| Shuffled | δ = 0.001, current mix | 0.004 | 0.734 | 0.241 | 0.013 | 0.007 | 0.262 | 0.016 | not met |

Share of individuals whose store has completed less than 90% of the adjustment from y to y + π̄ at a parent draw
(stationary ages, approximation): 0.010 (δ = 0.1), 0.108 (δ = 0.01), 0.684 (δ = 0.001). For δ = 0.01 the
threshold is 230 updates (ln 10 / δ).

Weights at rung 6b's predicted test-arm end mix (per step):

| Type | Share | Mean gift balance π̄ | E[exp(y + π)] (δ = 1) | exp(y + π̄) (mean income) | Ratio |
| --- | --- | --- | --- | --- | --- |
| ALLC | 0.043 | 2.280 | 42.3 | 26.6 | 1.59 |
| ALLD | 0.007 | 1.374 | 27.8 | 10.7 | 2.59 |
| TFT | 0.068 | 2.306 | 41.0 | 27.3 | 1.50 |
| GTFT | 0.700 | 2.499 | 44.0 | 33.1 | 1.33 |
| WSLS | 0.182 | 2.389 | 43.6 | 29.6 | 1.47 |

## Reading

- **All arms keep their verdicts.** In the current-mix approximation the test arm is met with fewer defectors than in
  rung 6b (ALLD 0.004 against 0.007) and more GTFT (0.85 against 0.70); the control is not met, with slightly
  more ALLD (0.76 against 0.73). p0 is met.
- **Why the store hurts ALLD in this calculation.** Under rung 6b's per-step softmax a type's weight is
  E[exp(y + π)], which exceeds exp(y + mean) by a factor that grows with the spread and shape of its per-step
  income. At rung 6b's predicted end mix that factor is largest for ALLD (2.6) and smallest for GTFT (1.3). The
  approximation removes the factor entirely, so ALLD loses most and GTFT least. (The factor is not a ranking of
  variances: ALLD's income alternates between steps in which it exploits a partner's gifts and steps with little,
  and the exponential weights the high steps heavily. The screen does not compute variances.) How much of the
  factor a store with δ = 0.01 actually removes is not computed; the run reports the spread of δ S per
  strategy.
- **δ hardly matters below 1 in this approximation.** δ = 0.1 and 0.01 give the same shares to within 0.004. At
  δ = 0.001 most individuals' stores are still adjusting (68% below 90% of the adjustment), which weakens
  selection and slows the dynamics.
- **Choice of δ = 0.01.** The store then averages over about 100 steps, about ten partnerships (a pair lasts
  about 10 steps), so averaging income over partners is a closer approximation than at δ = 0.1, where the store
  spans about one partnership and more of the income variance should remain (not computed). It is short against a lifetime (about 2,000
  steps), so about 11% of individuals are still adjusting their store. A store spanning several partnerships is
  also what the later rungs need (lumpy food at rung 8b, starvation at rung 9a).
- **What the screen cannot see:**
  - the variance of a 100-step average and its correlation with the current partner (a store reflects recent
    partners, and partners persist), the lag behind past mixes, and type-specific ages (see above);
  - the store of a new individual is set without regard to its parent (no inheritance of energy until rung 7b);
  - drift, record lag and the other limits of rungs 1-6b.
- **What the rung tests.** Whether the test/control contrast survives when reproduction depends on an
  accumulated energy store (with a lag and an adjustment period for newborns) instead of the current step's payoff.
  Gifts are still an explicit conversion (b > c); births do not yet cost energy, and energy does not yet affect
  survival.
