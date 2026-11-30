# Rung 6d2: births that need energy, pre-registration (2026-11-29)

**Outcome (2026-11-30): MET, 100/100 test against 0/100 shuffled. See `RESULTS.md`.**

**Status: agreed with the user 2026-11-29, before the model copy or any run.** Second step of option 1 (user's choice, 2026-11-29), after rung 6d1 (parents drawn
individually, met 20/20). If agreed, an explicit, dated exception to the earlier stops for this one step; all earlier
results stand.

## Change from rung 6d1: one ingredient

Setting: rung 6d1 exactly (N = 2,000, energy store λ = 0.5, half survives each generation, survivor memory, private
views, mutation 0.001, empathy 0.75, parents drawn individually; start 10/80/10; 4,000 generations; endpoints at
generation 1,000 and over generations 3,001-4,000; test and shuffled arms; main condition only). **The only change:**
births need energy, with **κ = 1**:

1. Each individual's budget is B_i = max(0, floor(E_i / κ)) births, E_i its reproduction energy (after play, as
   in rung 6c); an individual is eligible while its remaining budget is > 0.
2. Parents are drawn one offspring at a time with the frozen weights w_i = 1 + s × E_i: eligible weights only
   (ineligible weights set to 0 from the start), cumulative sums and total built in ascending index order, one
   uniform u per offspring, the parent is the first index whose cumulative weight is strictly greater than u × total
   (rounding fallback: the **last eligible** index). After each birth the parent's remaining budget drops by 1; at 0
   its weight becomes 0 and the cumulative sums and total are rebuilt.
3. **Shortfall:** if no eligible individual is left, each remaining offspring uses the original frozen weights of all
   individuals (including exhausted and initially barred ones), exactly as rung 6d1's draw, one uniform each, without
   a cost (an **unfunded birth**). Hence funded births = min(n_rep, Σ B_i) and unfunded = max(0, n_rep − Σ B_i).
4. Each funded birth deducts κ from its parent; a surviving parent carries E_i − κ × F_i (F_i its funded births;
   ≥ 0 for every parent with funded births; others keep the bound ≥ −c / (1 − λ)). The pre-cost reproduction energy
   E_i is kept for the reported energy summaries; a separate post-cost array is what the remap carries (newborns 0).
   The rule and deductions apply to every strategy, including parents that do not survive; births and costs are
   attributed to the parent's strategy before mutation.

Order, unchanged from rung 6d1: survivor counts → parent draws (funded, then any unfunded) → mutation → survivor
identities and remap.

**Code.** A copy of rung 6d1's model with the budgeted draw. **κ = 0 is an explicit branch** that calls rung 6d1's draw
unchanged, with no budgets, deductions or extra draws, and reproduces rung 6d1 exactly on the same seed (counts,
audit, counters, energies, views, births histograms and the stream afterwards). Checks (floating-point tolerance 1e-12
where arithmetic is involved): F_i ≤ B_i for every individual; Σ F_i = min(n_rep, Σ B_i); unfunded = max(0, n_rep −
Σ B_i); post-cost energy = E_i − κ F_i; survivors carry their post-cost energy, newborns 0; total births = n_rep. The
energy-transfer check compares the carried value with the post-cost energy. Funded and unfunded births are stored per
parent and per strategy. **Reported:** funded and unfunded
births per arm, the share of individuals barred (budget 0) per strategy, rung 6d1's summaries. A copy of rung 6d1's
runner with seeds 4400-4499, κ, data folder; launch gate 200, watcher 320 CPU-hours.

**Tests before the run.** κ = 0 equals rung 6d1 (counts, audit, counters, stream state); an independent reference of the
budgeted draw on scripted weights and budgets (exhaustion, rebuild, shortfall); corruption tests (a birth beyond the
budget, a wrong deduction, an unfunded birth while budget remained).

## Test and criteria

Test and shuffled arms, **100 runs each, seeds 4400-4499** (fresh). **Met** if at least 80/100 test runs meet both
endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity rules and checks, rung 6d1's
births, energy, remap and accounting checks.

**Expected (not a forecast of the pass rate):** the probe (`THEORY_SCREEN_6D2.md`) suggests the rule bars defectors
more often than cooperators in the cooperative state; there is no deterministic prediction.

## Hard stop

This one step; a valid not met ends it. A pass allows a proposal for the next ecological step, which needs the user's
agreement.

## Interpretation limits

Maintenance from a cooperative start over a horizon of equal births at this setting. The population size stays fixed
(unfunded births fill the shortfall); births into free space come later. Survival is random. Not recovery, spread from
rare or indefinite stability.

## Forecast (mine, before any data)

Met: 85%.
