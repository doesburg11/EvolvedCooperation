# Rung 9: births into free space, pre-registration (2026-12-01)

**Status: agreed with the user 2026-12-01 (κ = 4), before the model copy or any run.** Step after rung 8 (starvation, met 100/100). The user chose the
design ("births capped by energy") and the birth cost κ = 4 on 2026-12-01 after the screen below. If agreed, an
explicit, dated exception to the earlier stops for this one step; all earlier results stand.

## Change from rung 8: births only into free space, paid for by energy

Setting: rung 8 exactly (k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per offspring,
empathy 0.75, survivor memory, private views, energy store λ = 0.5, parents drawn individually by budget, food F =
2,000 units per generation, starvation θ = 1; start 10/80/10 of 2,000; 4,000 generations; test and shuffled arms;
main condition only). **The change:** the population size is no longer fixed.

1. **Capacity.** There are K = 2,000 slots. Indexing as rung 8: state 0 is the start (2,000 individuals), state g is the population after the g-th
   transition (play → food → energy → starvation → survivors → births → mutation → remap); n(g) is its size, 0 ≤ n(g)
   ≤ K. Transition g + 1 acts on state g.
   Play, food, energy and starvation are rung 8's, over the n(g) living individuals: each has k donor turns with
   recipients drawn among the other n(g) − 1 living individuals; the F = 2,000 food units go one at a time to random
   living individuals (so food per individual is 2,000 / n(g)). For n ≥ 3 rung 8's draws are unchanged (recipients may repeat
   when n ≤ k).
2. **Survivors.** Target T = floor(n(g) / 2) (T = 1,000 at n = 2,000, as rung 8). If more than T are non-starved,
   T survivors are drawn exactly as rung 8 over the non-starved counts and indices; otherwise every non-starved
   individual survives. S = survivor total.
3. **Births into free space, paid for.** Free slots V = K − S. Budgets B_i = max(0, floor(E_i / κ)) with **κ = 4** (rung 8:
   κ = 1, same clamp). Births this generation: n_rep = min(V, Σ B_i), drawn by rung 8's budgeted parent draw (weights 1 + s × E,
   a parent's weight drops to 0 when its budget is used; cost κ per birth). **Rung 8's shortfall rule is removed:**
   when budgets run out, the remaining slots stay empty; there are no unfunded births. Mutation on offspring as before.
4. **Next state.** n(g + 1) = S + n_rep. Survivor identities, views and energies are remapped as rung 8 (blocks
   ALLD, ALLC, DISC: survivors first, then offspring), now into n(g + 1) slots.
5. **Extinction.** If n(g + 1) < 3 (the shuffled arm's consultation needs a third individual), the run is
   **extinct at state g + 1**: its extinction marker x = g + 1 is recorded, every remaining individual is removed,
   states x, ..., 4,000 are stored with all counts 0, and no further transitions are played (no draws). Rows for
   transitions after x are **inactive**: all audit entries 0, exempt from the play, food and accounting checks; the
   validator checks they are exactly zero and that every row before x is active (n ≥ 3 before the transition).
   The terminal transition x is active and is validated on its **pre-cleanup** outcome, which its audit row records
   (S, births, mutation, pre-cleanup counts with n = S + n_rep ≤ 2); the stored state x is then all zeros by rule.
   Heartbeats continue to 4,000.

**Why two changes, not one.** Removing the shortfall rule alone at κ = 1 is inert: in rung 8 no birth was ever
unfunded in either arm (individuals could fund about 6 times the open slots). The screen (`probe_vacancy.py`,
`probe_output.txt`; rung 8's fixed-size model, N = 500, 4 seeds per cell, generations 501-1,500, unfunded share of
births as a stand-in for the vacancy share) gave, test / shuffled: κ 1: 0.000 / 0.000; κ 2: 0.000 / 0.43; κ 3:
0.001 / 0.78; **κ 4: 0.43 / 0.94**. Only at κ = 4 would the cooperative test arm leave slots empty. The stand-in
ignores the food feedback (fewer individuals get more food each), so real vacancies should be smaller; the screen
does not forecast population sizes or pass rates.

**Code.** A copy of rung 8's model with a `free_space` flag and capacity K (arrays sized K, the first n(g) entries
alive). **free_space off is an explicit branch** that reproduces rung 8's `run` exactly on the same seed (counts,
audit, counters, energies, food, starvation, histograms, random stream afterwards), with κ as an argument. **In-model
checks** every generation (on: any failure → invalid): 0 ≤ n ≤ K; S ≤ T when more than T are non-starved, else S =
the non-starved total; no starved survivor; n_rep = min(K − S, Σ B) exactly; funded births = births for every
individual (no unfunded births) and funded ≤ budget; for every individual that funds a birth, energy after paying ≥ 0; food units sum to F and go only to living individuals; views and energies of non-living
slots are never read (filled with a sentinel, checked); remap carries exactly S(S − 1) views. The runner's validator
checks per active transition: n(g + 1) = S + n_rep; per-strategy counts ≥ 0 summing to n (DISC derived from the
recorded n, not a fixed N); survivors ≤ previous non-starved counts; births = min(K − S, recorded Σ B); encounters
= k × n(g) (replacing rung 8's fixed N × k), run totals = k × Σ n(g) over active transitions; strategy exposures and
per-strategy denominators from the recorded n(g); rung 8's deterministic mutation-source and transfer bounds. The
binomial 99.9% mutant range (from the recorded total births) stays a **diagnostic only**, as in every rung since 4b,
never a validity gate.

**Recorded per generation (appended audit columns):** n(g), S, free slots V, Σ B, births n_rep, empty slots after
births K − n(g + 1).

**Tests before the run.** free_space off equals rung 8 (both arms, several chunk sizes, stream state); an independent
plain-Python generation oracle with variable n (counts, food, energies, views, starved flags, budgets, births, next
random number), including budgets at energies −0.1, 0, just below, at and just above κ; scripted cases where budgets run out (slots stay empty), where V < Σ B, where n shrinks
then grows, and extinction (in both arms, with an actual shuffled consultation at n = 3); the full runner →
validator → verdict path on a scripted extinction after state 1,000 (fails both endpoints) and on a valid
shrink-grow trajectory; an endpoint test with different shares in states 999/1,000/1,001 and 3,000/3,001/4,000;
corruption tests (wrong encounter total for the recorded n, a non-zero inactive row, an active row after the marker, an unfunded birth, a birth beyond V, food to an empty slot, a sentinel
read, a wrong n) caught by the checks or the validator; rung 8's other tests retargeted.

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 4700-4799** (fresh). Endpoints as before on the **share** of
cooperators (ALLC + DISC) among the living: ≥ 0.8 in state 1,000 (`counts[1000]`), and mean share ≥ 0.8 over states
3,001-4,000 inclusive (`counts[3001:4001]`). **An extinct run (marker x ≤ 4,000) fails both endpoints**, even if
x > 1,000. **Met** if at least
80/100 test runs meet both endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity
rules, in-model checks, heartbeat watcher and one-repair rule. **Compute:** launch gate 200 projected CPU-hours
(benchmark seed 9999, test arm, 100 generations from the start at n = 2,000, an upper bound since smaller
populations are cheaper), watcher 320 CPU-hours.

**Reported, not tested:** population size per arm (mean over the late window, minimum, trajectory), extinctions per
arm, share of slots empty, total budget against free slots, starved shares, births per individual, energies and food
per individual per strategy, rung 8's summaries; comparisons with rung 8 are descriptive, across different seeds.

## Hard stop

This one step. A valid **not met** ends it; no other κ, K, settings, seeds or conditions. A pass allows a proposal
for the next step (movement), which needs the user's agreement.

## Interpretation limits

Maintenance from a cooperative start over 4,000 generations at this setting. The capacity K stays a hard ceiling;
the food total F is fixed; space has no structure (anyone meets anyone). Because κ also changed, a difference from
rung 8 cannot be attributed to free space alone. Not recovery, spread from rare or indefinite stability.

## Forecast (mine, before any data)

Met: 70%. Test-arm population below 2,000 on average over the late window: 85%. Shuffled arm extinct in most runs:
40%.

## Implementation note (2026-12-01, before any run)

The free-space path keeps every per-individual array (views, energies, food, budgets, flags) sized exactly n(g),
rebuilt at each remap, instead of arrays of size K with sentinel-filled dead slots. There are then no non-living slots
to read: the sentinel checks and the "food to an empty slot" and "sentinel read" corruption tests are replaced by
checks that the views and energies have size n(g) (oracle tests) and that food goes to the n(g) living individuals
only (food is drawn over 0..n(g) − 1). The design and the random draws are unchanged.

## Outcome (2026-12-01)

**Met:** test 100/100 on both endpoints, shuffled 0/100 and 0/100, no extinctions; see `RESULTS.md`.
