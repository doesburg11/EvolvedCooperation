# Rung 14: foraging movement, pre-registration (2026-12-01)

**Status: design agreed with the user 2026-12-01 (move to the empty neighbouring cell with the most food, ties at
random; movement stays compulsory: option A), on the agreed route to PPG, before the model copy or any registered
run.** Step after rung 13 (help paid from stored food, met 100/100) and the side check of spread from rare (screen
only). An explicit, dated exception to the earlier stops for this one step; all earlier results stand.

## Change from rung 13: individuals step towards food

Setting: rung 13 exactly (k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per offspring,
empathy 0.75, survivor memory, private views, energy store λ = 0.5, starvation θ = 1, births paid at κ = 4 into free
cells, 50 × 40 torus, capacity K = 2,000, recipients among the 8 neighbouring cells, observation by the donor's
neighbours only, food F = 2,000 units per generation on random cells with stock capped at 4, eating before play, help
paid from the store with inability judged as refusal, births next to the parent, survivor target floor(n / 2) among
the non-starved, extinction below 3; start 10/80/10 of 2,000; 4,000 generations; test and shuffled arms; main
condition only).

**The change:** in rung 13's movement step every individual, in one uniform random order, steps to a uniformly chosen
empty cell among its 8 neighbours (stays if all are occupied). In rung 14, in the same order, each individual steps to
an empty neighbouring cell holding the **most food**; if several empty neighbours share that maximum (including when
all hold 0), one of them is chosen uniformly. It stays only if all 8 neighbours are occupied. Individuals see the stock
of their 8 neighbouring cells only. Stocks are those standing at movement time (after this generation's eating;
movement does not change stocks, nobody eats while moving).

**Frozen order of draws.** Rung 13's, with the movement step changed only in its candidate set: one Fisher-Yates order
of the n(g + 1) individuals (unchanged), then per individual the empty neighbours enumerated row-major (unchanged
enumeration), reduced to those whose stock equals the maximum stock among them, and one `randint` over that list
(numba's `randint(0, 1)` consumes no number, as in earlier rungs). Emptiness is evaluated just before each move.

**Code.** A copy of rung 13's model with a flag `forage`; **`forage = False` is an explicit branch that reproduces
rung 13's `run_sp` (ro = 1, fcap = 4, share = True) exactly on the same seed** (rung 13's 71 audit columns, counts,
counters, energies, histograms, positions, stocks, random stream afterwards, including an extinct run); its new column
is 0. `forage = True` is the registered treatment. **In-model checks** (forage on; any failure → invalid): each move
goes to an empty neighbouring cell whose stock equals the maximum stock over the mover's empty neighbouring cells at
that moment, and a stay happens only when all 8 neighbours are occupied; this is checked before the grid changes by an
independent re-enumeration of all 8 neighbours (emptiness and maximum recomputed, not taken from the candidate list),
for moves and stays alike; the per-generation destination-food total equals an independent sum of the stock at the
actual destinations; movement sees the persistent cell-indexed stock array after this generation's eating (not the
pre-eating stocks); the stock array is unchanged by movement (rung 12's whole-transition stock check). Rung 13's other checks unchanged. **Recorded per generation (one appended audit column,
72 in all):** total stock at the cells moved to (sum over moves). **Runner's validator:** rung 13's, plus: each saved
run records forage = True; the new column is a non-negative integer, ≤ 4 × moves, and ≤ the standing stock after
eating (rung 12's stock column) of that transition; 0 on rows without moves and on inactive rows.

**Tests before the run.** `forage = False` equals rung 13 (both arms, stream state, positions, stocks, an extinct
run); an independent oracle of whole transitions with foraging, extending rung 13's oracle (own maximum-stock
candidate rule), comparing the exact positions, the destination-food column and the next random number; scripted cases: a single richest neighbour is chosen without a draw; with several
positive maxima the exact cell chosen is the one at index randint(0, number of maxima) in row-major (dy, dx) order,
including ties across the wrap-around, and the random stream continues as expected; post-eating stocks (not pre-eating)
decide the winner; all-zero neighbourhoods behave like rung 13's random step, occupied rich cells are not
chosen, wrap-around at the grid edges, emptiness updated by earlier movers; corruption tests (a move to a poorer empty
cell, a stay with an empty neighbour, the destination-food column above its bounds, and a positive column replaced by
0) caught by the checks or the
validator; rung 13's tests retargeted.

## Screen (before this registration)

`probe_forage.py`, `probe_output.txt`: rung 13's simplified probe (not draw-identical) with foraging, 4 seeds per cell,
1,500 generations, rung 13's random step as reference. Test arm: cooperators ≥ 99.3% over generations 1,001-1,500 in
every run, population about 1,000 (random step about 887), about 1 unit of food at the cell moved to per move. Shuffled
arm: cooperators ≤ 0.2% in every run, population about 581 (random step about 388), about 2.3 units per move. A
100-generation check showed cooperators more often next to defectors with foraging (cooperator share around defectors
0.76 against 0.32, one seed).

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 5200-5299** (fresh). Endpoints as rung 13 (cooperator share among the
living ≥ 0.8 in state 1,000 and mean ≥ 0.8 over states 3,001-4,000; an extinct run fails both). **Met** if at least
80/100 test runs meet both endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity
rules, heartbeat watcher and one-repair rule. **Compute:** launch gate 200 projected CPU-hours (benchmark seed 9999,
test arm, 100 generations from the start), watcher 320 CPU-hours.

**Reported, not tested:** rung 13's summaries; food at the cells moved to per move; assortment; strategy shares;
population size; extinctions. Comparisons with rung 13 are descriptive, across different seeds.

## Hard stop

This one step. A valid **not met** ends it; no other movement rule, vision range, settings, seeds or conditions. A
pass allows a proposal for the next step on the agreed route (death when energy runs out), which needs the user's
agreement.

## Interpretation limits

Maintenance from a cooperative start over 4,000 generations at this setting. Movement is a fixed rule, the same for all
strategies, not a choice or learned behaviour; it changes who meets whom and how much food is found together. The
shuffled arm tests whether cooperation persists without recipient-specific reputation use under the same rules; its
global target z is often an individual the donor never observed, so the contrast changes the history and relevance
of the consulted opinion together; an extinct shuffled run counts as failing. A pass is consistent with
recipient-specific consultation contributing under these rules; it does not isolate reputation accuracy or locality
and does not exclude kin, assortment or local-competition effects or their interaction with reputations. ALLC counts
as cooperative. The multiplier b / c = 3 is still assumed; each help creates 0.2 units of stored energy. Food lost to
the cap reduces supply, more in sparse populations, so population differences may reflect this feedback. Destination
food is stock found by movers, not food eaten (a mover may die before the next eating). There is no registered
random-movement control in this rung; comparisons with rung 13 are descriptive. The result is conditional on the
screened design choices (cap 4, option A of rung 13, option A here). Not recovery,
spread from rare (a screen after rung 13 found no spread from 20% or less) or indefinite stability.

## Forecast (mine, before any data)

Met: 85%. Shuffled arm meeting either endpoint in more than 20 runs: 3%. Test-arm late-window mean population above
rung 13's 884: 90%. Test-arm late-window cooperator share among neighbours of defectors above rung 13's 0.89: 60%.

## Outcome (2026-12-01)

**Met:** test 100/100 on both endpoints, shuffled 0/100 and 0/100, no extinctions; see `RESULTS.md`.
