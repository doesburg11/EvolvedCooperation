# Rung 6d1: parents drawn individually, pre-registration (2026-11-29)

**Outcome (2026-11-29): MET (regression check), 20/20 test against 0/20 shuffled. See `RESULTS.md`.**

**Status: agreed with the user 2026-11-29, before the model copy or any run.** First of two steps towards births that cost energy (user's choice, 2026-11-29, after
the rung 6d theory screen `../rung6d_birth_cost/THEORY_SCREEN_BIRTH_COST.md`). If agreed, an explicit, dated
exception to the earlier stops for this one step; all earlier results stand.

## Change from rung 6c: one ingredient (the sampling of parents)

Setting: rung 6c exactly (N = 2,000, energy store λ = 0.5, half the population survives each generation, survivor
memory, private views, mutation 0.001 per offspring, empathy 0.75, start 10/80/10, 4,000 generations, endpoints at
generation 1,000 and over generations 3,001-4,000, test and shuffled arms, main condition only). **The only change:**
the 1,000 offspring of a generation are drawn **parent by parent, with replacement**: the weights 1 + s × energy
are frozen for the whole reproduction; cumulative sums are built once over the current generation's indices in order
(blocks ALLD, ALLC, DISC); for each offspring in turn one uniform u in [0, 1) is drawn from the seeded stream and the
parent is the first index whose cumulative weight is strictly greater than u × total (the last index if rounding
leaves none). An offspring has its parent's strategy before mutation; mutation then acts on the offspring counts
exactly as before. Full order: play → energy and weights → survivor counts (`draw_survivors`) → the 1,000 parent
uniforms → `mutate_detail` → survivor identities and remap (survivors keep their energy, newborns 0). Births change
neither energies nor weights in this step.

**Why it is one step.** Summed by strategy, the parent-by-parent draw is a multinomial with the same strategy
probabilities as rung 6c's sequential binomials (each strategy's summed weight over the total), so the transition law
of the existing state is unchanged, apart from floating-point implementation differences; seeded trajectories
differ. It is a sampling refactor that prepares step 6d2, not a new ecological mechanism. What is new is that each individual's number of offspring (births) is known;
step 6d2 (a birth cost) needs it. Births carry no consequence in this step.

**Code.** A copy of rung 6c's model (`rung6d1_parents/model.py`) with the parent draw and a per-individual births
array; the audit's offspring columns are filled from the drawn parents. **In-model checks** every generation: births
are non-negative integers summing to 1,000; the pre-mutation offspring counts per strategy (audit columns 0-2) equal
the summed births of that strategy's parents; every parent index belongs to the current generation. **Saved:** per
run and generation, the births histogram per strategy (individuals with 0, 1, 2, 3 and 4 or more births) and the
maximum, validated (integer, non-negative, histograms summing to the strategy's individuals, births consistent with
the offspring columns where determinable); summaries over individual-generations including zeros, with
per-strategy denominators and undefined for absent strategies. **Reported:** the distribution of births per individual per
generation (mean, share with 0, 1, 2 and 3 or more births, maximum), per strategy, and the mean births per individual
per strategy. A copy of rung 6c's runner with seeds 4300-4319 and its own data folder; CPU limits 40 / 64 (a fifth of rung 6c's,
for a fifth of the runs).

**Tests before the run.** The aggregated draw is statistically equivalent to rung 6c's (frozen sampling test, seed
31, 20,000 draws of 1,000 offspring from 30 individuals with heterogeneous weights within strategies (frozen list in
the test file), 10 ALLD, 8 ALLC, 12 DISC: per-strategy means within 0.5%, variances within 5% and covariances within
5% of the multinomial values, for the new and the old draw; plus single-strategy and absent-strategy cases); a
scripted draw-order test (the stream is left at the same point as 1,000 uniforms after survivor counts), CDF
boundaries and an exact small case; an exact small case (4 individuals, known weights, inverse-cdf
on given uniforms); births sum and attribution; corruption tests (a birth moved to another strategy, a missing birth);
energy, remap and memory behaviour unchanged (rung 6c's tests retargeted, apart from exact-equality tests against rung
6c, which cannot hold because the draws differ).

## Test and criteria

**Size (user's choice, 2026-11-29): a small regression check**, test and shuffled arms, **20 runs each, seeds
4300-4319** (fresh). **Met** if at least 16/20 test runs meet both endpoints and the shuffled arm meets each endpoint
in at most 4/20 (the ladder's 80% / 20% proportions). Rung 5a's validity rules and in-model checks,
rung 6c's energy, accounting and remap checks; launch gate 40, watcher 64 CPU-hours (about 1.5 hours).

**Interpretation.** The ladder rule is used here as a **maintenance regression criterion**: it checks that the new
sampling still meets the rule at this setting; it cannot establish sampling equivalence (the tests do that) and a
failure alone would not show that individual parenthood changes cooperation.

## Hard stop

This one step. A valid **not met** ends option 1. With 20 runs per arm this is a coarse check; a pass allows the second step, 6d2 (a parent pays κ per offspring,
with a rule that a parent must hold enough energy), which needs its own theory screen, pre-registration and the user's
agreement.

## Forecast (mine, before any data)

Met: 95% (rung 6c: 100/100).
