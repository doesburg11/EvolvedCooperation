# Rung 11: local observation, pre-registration (2026-12-01)

**Status: design agreed with the user 2026-12-01 (local observation; observation radius R_obs = 1, chosen after the
screen below), before the model copy or any registered run.** Step after rung 10 (movement in space, met 100/100).
An explicit, dated exception to the earlier stops for this one step; all earlier results stand.

## Change from rung 10: only neighbours of the donor can observe

Setting: rung 10 exactly (k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per offspring,
empathy 0.75, survivor memory, private views, energy store λ = 0.5, food F = 2,000 units per generation to random
living individuals, starvation θ = 1, births paid at κ = 4 into free cells, 50 × 40 torus with at most one individual
per cell, capacity K = 2,000, recipients among the 8 neighbouring cells, births next to the parent, one random-walk
step per generation, survivor target floor(n / 2) among the non-starved, extinction below 3; start 10/80/10 of 2,000;
4,000 generations; test and shuffled arms; main condition only).

**The change:** in rung 10 every living individual other than donor and recipient observes an encounter with
probability o = 0.5. In rung 11 the **candidate observers** of an encounter are the living individuals in the 8 cells
around the **donor** (Chebyshev radius R_obs = 1), excluding the recipient; each candidate observes with probability
o = 0.5. Nobody else observes. Positions are those of the current state (no movement happens during play). What an
observer does with an observation (standing, errors a, empathy 0.75, private views) is rung 10's, unchanged. The
shuffled arm's consultation target z stays rung 10's: drawn only for a consulting DISC donor in the shuffled arm,
uniform among all living individuals other than donor and recipient (`_other(n, i, j)`). Skipped turns (no occupied
neighbour) remain without observation and without further turn-specific draws, as in rung 10.

**Frozen order of draws within one encounter (replaces rung 10's observation draws only).** After rung 10's recipient,
consult, z and fail draws: the 8 cells around the donor are enumerated row-major (dy = −1, 0, 1; dx = −1, 0, 1; centre
skipped; coordinates mod 50 / 40, the same enumeration as rung 10's recipient choice); for each occupied cell whose
occupant is not the recipient, one `random()` and the occupant observes iff it is < 0.5. Then rung 10's flip loop and
empathy draws over the observers in ascending individual index, unchanged. The observed, flip and empathy masks are
cleared for every completed encounter (also one with no candidates); the geometric flip gap is drawn once per
generation's play and carried across encounters, as in rung 10; an encounter with no observers leaves it unchanged and
draws no empathy. All other draws of the transition are rung 10's, in rung 10's order.

**Code.** A copy of rung 10's model with an observation-radius parameter `ro`; **`ro = 0` is an explicit branch that
reproduces rung 10's `run_sp` exactly on the same seed**, using rung 10's global `draw_masks` unchanged (packed fair
bits) and rung 10's global checks: rung 10's 64 audit columns, counts, counters, energies, histograms, positions and
the random stream afterwards are identical; in that branch the two new columns record n(g) − 2 candidates per
encounter and the observations made. `ro = 1` is the registered local treatment, with the local checks below.
**In-model checks** (ro = 1; any failure → invalid): every observer is within Chebyshev distance 1 of the donor and is
neither donor nor recipient; for a completed encounter the candidates equal the donor's occupied neighbouring cells
minus one (the recipient), at most 7; a skipped turn has no candidates and no observations; observations ≤
candidates. Rung 10's other checks unchanged. **Recorded per generation (two appended audit columns, 66 in all):**
candidate observers and observations, summed over the generation's encounters. **Runner's validator:** rung 10's,
plus: each saved run records ro = 1 (checked with the frozen settings); the new columns are non-negative integers;
the observations column summed over generations equals the run's `observations` counter and its first row equals the
generation-1 counter; per generation observations ≤ candidates ≤ 7 × encounters, and candidates = k × Σ_i max(d_i − 1,
0) is checked in the model (d_i: occupied neighbouring cells of living individual i, fixed during play), which with the
full starting grid gives exactly 7 × encounters in generation 1; both 0 on inactive rows; rung 10's global
observation bounds become these local ones.

**Tests before the run.** `ro = 0` equals rung 10 (both arms, stream state, positions); an independent plain-Python
oracle of one transition with local observation (observer sets, flips, empathy, views, next random number), in a
layout where individual-index order differs from spatial order; consecutive encounters where the first has observers
and the next has none (no stale masks); scripted cases: a donor whose only neighbour is the recipient (no candidates,
no observation draws), a full neighbourhood (7
candidates), wrap-around at the grid edges, a distant individual never observes; corruption tests (an observer at
distance 2, an observation column that disagrees with the counter, observations above candidates) caught by the
checks or the validator; rung 10's tests retargeted.

## Screen (before this registration)

`probe_local_obs.py`, `probe_output.txt` (copied from the screen log): rung 10's simplified probe (not draw-identical)
with local observation, 4 seeds per cell, 1,500 generations, R_obs = 0 (global), 1, 2, 4. Test arm: cooperators
≥ 99.5% over generations 1,001-1,500 at every radius, populations about 1,085-1,116, no extinctions; at R_obs = 1
about 1.9 observers per encounter (global about 546), DISC share 0.68-0.97 across seeds (ALLC higher where DISC is
low). Shuffled arm: cooperators ≤ 0.5% at generation 1,000 and over 1,001-1,500 in every run at every radius. Local
runs used about 1/5 of the CPU time of global ones.

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 4900-4999** (fresh). Endpoints as rung 10 (cooperator share among the
living ≥ 0.8 in state 1,000 and mean ≥ 0.8 over states 3,001-4,000; an extinct run fails both). **Met** if at least
80/100 test runs meet both endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity
rules, heartbeat watcher and one-repair rule. **Compute:** launch gate 200 projected CPU-hours (benchmark seed 9999,
test arm, 100 generations from the start), watcher 320 CPU-hours.

**Reported, not tested:** rung 10's summaries; candidate observers and observations per encounter; strategy shares
(ALLC, DISC, ALLD); skipped turns; assortment; population size; extinctions. Comparisons with rung 10 are
descriptive, across different seeds.

## Hard stop

This one step. A valid **not met** ends it; no other observation radius, observation probability, settings, seeds or
conditions. A pass allows a proposal for the next step, which needs the user's agreement.

## Interpretation limits

Maintenance from a cooperative start over 4,000 generations at this setting. Observation is local, but the observers
are almost the same individuals who will meet the donor (encounters are local too), so this tests local information
when it is also the relevant information; it does not test gossip or information that must travel. Views stay
private, and views of individuals one has not observed stay at their initial or carried value until observed, so many
views can remain at their initial value (not measured). The shuffled arm tests whether cooperation persists without
recipient-specific reputation use under the same spatial and observation rules; its global target z is often an
individual the donor never observed (still at the initial good view), whereas the actual recipient is local and more
likely observed, so the contrast changes the history and relevance of the consulted opinion together. A pass
supports a contribution of recipient-specific consultation under these initialization and information rules; it
does not isolate reputation accuracy or the value of locality, and does not exclude kin or assortment effects or
their interaction with reputations. ALLC counts as cooperative, so a pass need not mean DISC dominance. Not recovery, spread from rare or indefinite stability.

## Forecast (mine, before any data)

Met: 85%. Shuffled arm meeting either endpoint in more than 20 runs: 5%. Test-arm late-window mean DISC below 0.9:
55%.

## Outcome (2026-12-01)

**Met:** test 100/100 on both endpoints, shuffled 0/100 and 0/100, no extinctions; see `RESULTS.md`.
