# Rung 7: food from the environment, pre-registration (2026-11-30)

**Outcome (2026-11-30): MET, 100/100 test against 0/100 shuffled. See `RESULTS.md`.**

**Status: agreed with the user 2026-11-30 (f = 1, food units to random individuals), before the model copy or any
run.** First step after the energy rungs (6d2, births that need energy, met 100/100). An explicit, dated exception to
the earlier stops for this one step; all earlier results stand.

## Change from rung 6d2: one ingredient

Setting: rung 6d2 exactly (N = 2,000, k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per
offspring, empathy p = 0.75, half survives each generation at random, survivor memory, private views, energy store
λ = 0.5, parents drawn individually, births need energy κ = 1 with rung 6d2's shortfall rule; start 10/80/10; 4,000
generations; endpoints at generation 1,000 and over generations 3,001-4,000; test and shuffled arms; main condition
only). **The only change:** each generation a fixed total of **F = f × N = 2,000 food units (f = 1)**, each worth 1
energy, is shared out:

1. After `play` and before the energy update, the F units are drawn one at a time, unit u going to individual
   `np.random.randint(0, N)` (same seeded stream, uniform, independent of strategy, energy and position). food_i is
   the number of units individual i receives (on average 1, roughly Poisson).
2. Reproduction energy becomes E_i = net_i / k + food_i + λ × carried energy (rung 6c otherwise). Weights, budgets
   (floor(E_i / κ)), the budgeted parent draw, the shortfall rule, deductions, survivors and the remap are rung 6d2's,
   applied to this E_i. Food is not stored separately; it enters the energy that survivors carry, as payoff does.
3. Order: play → food draws → energy → survivor counts → parent draws → mutation → survivor identities and remap.

**Bound.** food_i ≥ 0, so rung 6d2's bound E ≥ −c / (1 − λ) and the parameter guard are unchanged.

**Code.** A copy of rung 6d2's model with a `food` argument (total units). **food = 0 is an explicit branch** with no
draws and the original energy expression, and reproduces rung 6d2's `run` exactly on the same seed (counts, audit,
counters, energies, histograms and the random stream afterwards). **In-model checks** every generation: every food_i
is a non-negative integer and Σ food_i = F; each energy equals net / k + food + λ × carried energy (tolerance 1e-12),
finite and ≥ −c / (1 − λ) − 1e-9; rung 6d2's budget, births, transfer and remap checks; any failure → **invalid**.
**Reported** per strategy and generation (appended audit columns): food units received, so the mean food per
individual-generation per strategy can be checked against 1. A copy of rung 6d2's runner with FOOD = 2,000, seeds
4500-4599, its own data folder and attempt marker; the validator checks the food columns (non-negative, sum F per
generation) and that every row records f and F.

**Tests before the run.** food = 0 equals rung 6d2 (counts, audit, counters, energies, stream state) in both arms and
with several chunk sizes; an independent plain-Python reference of the food draw and energy update on a scripted seed;
a **generation-level oracle** (seeded, N = 50, test arm, memory on, several generations): an independent re-implementation that calls rung 6d2's `play`, then draws the F units, then applies the energy update and rung 6d2's reproduction and remap steps must match the model's food, energies, counts and views exactly, and the next random number after each generation must be equal (catches food drawn before `play`, extra draws or reseeding); a frozen sampling test (seed 31, 20,000 generations of draws, N = 50, F = 50): each individual's mean within 0.02 of 1, its variance within 5% of the multinomial value (1 − 1/N), and the Pearson correlation between individual index and mean food below 0.05 in absolute value, as is each block's (indices 0-9, 10-39, 40-49) mean within 0.01 of 1; corruption tests (a unit lost, a unit duplicated, food omitted from the energy) are caught by the in-model checks, and food given to a fixed individual (which conserves units and passes those checks) is caught by the sampling test and the oracle; rung 6d2's other tests retargeted.

## Test and criteria

Test and shuffled arms, **100 runs each, seeds 4500-4599** (fresh). **Met** if at least 80/100 test runs meet both
endpoints (cooperators ≥ 0.8 at generation 1,000 and mean cooperators ≥ 0.8 over generations 3,001-4,000) and the
shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity rules, heartbeat watcher and one-repair rule;
rung 6d2's checks. **Compute:** launch gate 200 projected CPU-hours (benchmark seed 9999, 100 generations, N = 2,000),
watcher 320 CPU-hours.

**Theory screen** (`THEORY_SCREEN_FOOD.md`, mean field, mean food only): cooperators 0.990 at μ = 0.001 with f = 1
(f = 0: 0.991); shuffled 0.012. It does not represent the birth budget or the random share. Not a pass-rate forecast.

**Reported, not tested:** rung 6d2's summaries (funded / unfunded / barred per strategy, births, energy); mean food
per strategy; the comparison with rung 6d2 (100/100, barred ALLC / DISC / ALLD 0.16 / 0.14 / 0.36) is descriptive,
across different seeds.

## Hard stop

This one step. A valid **not met** ends it; no other f, unit sizes, settings, seeds or conditions. A pass allows a
proposal for the next ecological step, which needs the user's agreement.

## Interpretation limits

Maintenance from a cooperative start over a horizon of equal births at this setting. The population size stays fixed,
so the food total does not yet limit population size; survival is still random and independent of energy (no
starvation). Not recovery, spread from rare or indefinite stability.

## Forecast (mine, before any data)

Met: 85%. Barred ALLD share lower than rung 6d2's 0.36: 90%.

## Amendment A1 (2026-11-30, before any run): sampling-test statistic

The frozen sampling test failed on its "Pearson correlation between individual index and mean food below 0.05"
criterion (observed 0.26) while every other criterion passed (maximum mean deviation 0.018, variance 3.5%, block
means within 0.004). The criterion is miscalibrated: the per-individual means have no true spread, so their
correlation with the index is noise with a standard deviation of about 1 / sqrt(50) ≈ 0.14 however many generations
are drawn. It is replaced by the **least-squares slope of mean food on index, |slope| < 5 × 10⁻⁴ per index** (about 7
standard errors; observed about 1.3 × 10⁻⁴). The other criteria, the seed and the model are unchanged. Test
specification only; no simulation of the registered design had been run.
