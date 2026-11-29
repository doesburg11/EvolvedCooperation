# Rung 6c: an energy store, pre-registration (2026-11-29)

**Outcome (2026-11-29): MET, 100/100 test against 0/100 shuffled. See `RESULTS.md`.**

**Status: agreed with the user 2026-11-29, before the model copy or any run.** Third small ecological step, on rung 6b at N = 2,000 (met 98/100; the user chose to
stay at N = 2,000). If agreed, an explicit, dated exception to the earlier stops for this one step; all earlier
results stand.

## Change from rung 6b at N = 2,000: one ingredient

Setting: rung 6b at N = 2,000 exactly (k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per
offspring, empathy p = 0.75, half the population survives each generation at random, survivor memory, start 10% ALLC
/ 80% DISC / 10% ALLD, 4,000 generations, endpoints at generation 1,000 and over generations 3,001-4,000, test and
shuffled arms, main condition only). **The only change:** each individual carries an **energy** value.

1. At reproduction in generation g, individual i's energy is E_i(g) = net_i(g) / k + λ × E_i(g − 1), with
   **λ = 0.5**, where net_i(g) / k is its payoff this generation (rung 6b's payoff) and E_i(g − 1) is its energy at
   the previous reproduction if it is a survivor, 0 if it is a newborn. Generation 1 starts with E = 0 for everyone.
2. Reproduction weights are 1 + s × E_i(g) (rung 6b: 1 + s × net_i / k); offspring are drawn exactly as in rung 6b.
3. Survivors are chosen exactly as in rung 6b (counts, then identities, no extra draws); a survivor keeps its E_i(g)
   at its new position; every newborn starts at 0. Survival remains random and independent of energy.

**Lifecycle.** The carried energy array is initialised to 0 once in `run` (so generation 1's incoming energy is 0
and its reproduction energy is net / k); after `play` the reproduction energy is computed and used for the offspring
weights; the survivor identities are then drawn exactly as in rung 6b (counts, offspring and mutation, then
identities; no second selection), and the energy array is remapped with **the same** survivor mapping as the views
(newborns 0); the remapped array carries across heartbeat chunks.

**Bound.** Each individual has exactly k donor turns, recipients exclude self, and a successful help costs c once, so
payoff per generation ≥ −c, E ≥ −c / (1 − λ) = −2 and every weight ≥ 0.8 (s = 0.1, c = 1). The model's parameter
guard becomes: finite 0 ≤ λ < 1 and s × c / (1 − λ) < 1.

**Code.** A copy of rung 6b's model (`rung6c_energy/model.py`) with an energy array carried through `generation` and
`remap`, and λ as an argument (λ = 0 reproduces rung 6b exactly, with no extra draws; with λ = 0 the fitness expression is kept as
rung 6b's `1 + s * net / k` so the arithmetic is identical). **In-model checks** every generation, against snapshots
taken before each update: each energy equals payoff + λ × carried energy (tolerance 1e-12); after the remap, each
survivor's energy equals its old value exactly and each newborn's is 0; every energy and weight is finite and every
energy is ≥ −c / (1 − λ) − 1e-9; any failure → **invalid**. **Reported:** signed sums of reproduction energy per
strategy, stored apart from rung 6b's counters (which must be non-negative integers), with integer denominators =
individual-generations per strategy from the trajectory (`counts[:-1]`); an empty denominator gives an undefined mean.
Every row records λ and the validator checks it. A copy of rung 6b's
runner, set through an adapter as for N = 2,000, with λ = 0.5, seeds and data folder.

**Tests before the run.** λ = 0 reproduces rung 6b's `run` exactly (counts, audit and rung 6b's counters, and
the random stream's state afterwards) on the same seed, in both arms and with several chunk sizes; an independent plain-Python reference of the energy update and its transfer
through the remap on scripted cases (survivors, newborns, mutated offspring, an empty block); the bound holds in a
scripted worst case (a survivor with payoff −c every generation); corruption tests (a survivor's energy reset, a
newborn's energy carried, a wrong λ) are caught by the checks; rung 6b's other tests retargeted.

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 4200-4299** (fresh). **Met** if at least 80/100 test runs meet both
endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity rules, in-model checks,
heartbeat watcher and one-repair rule; rung 6b's accounting and remap checks. **Compute:** launch gate 200 projected
CPU-hours (benchmark seed 9999, 100 generations, N = 2,000), watcher 320 CPU-hours.

**Theory screen (mean field, λ = 0.5):** cooperators 0.991 at μ = 0.001 (rung 6b: 0.988); shuffled 0.011. Not a
pass-rate forecast.

**Reported, not tested:** rung 6b's summaries; mean energy per strategy; the comparison with rung 6b at N = 2,000
(98/100) is descriptive, across different seeds.

## Hard stop

This one step. A valid **not met** ends it; no other λ, settings, seeds or conditions. A pass allows a proposal for
the next small ecological step (for example, births that need energy), which needs the user's agreement.

## Interpretation limits

Maintenance from a cooperative start over a horizon of equal births at this setting. Energy only changes reproduction
weights; survival is still random and independent of energy, and births do not yet cost energy. Not recovery,
spread from rare or indefinite stability.

## Forecast (mine, before any data)

Met: 90%.
