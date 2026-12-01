# Rung 10: movement in space, pre-registration (2026-12-01)

**Status: design agreed with the user 2026-12-01 (grid with random walk; observation stays global; encounter radius
R = 1), after the screen below and before the model copy or any registered run.** Step after rung 9 (births into
free space, met 100/100). An explicit, dated exception to the earlier stops for this one step; all earlier results
stand.

## Change from rung 9: individuals live on a grid, meet neighbours and move

Setting: rung 9 exactly (k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per offspring,
empathy 0.75, survivor memory, private views, energy store λ = 0.5, food F = 2,000 units per generation to random
living individuals, starvation θ = 1, births paid at κ = 4 into free slots, capacity K = 2,000, survivor target
floor(n / 2) among the non-starved, extinction below 3; start 10/80/10 of 2,000; 4,000 generations; test and
shuffled arms; main condition only). **The change:** the K slots become the cells of a 50 × 40 wrap-around grid
(torus), at most one individual per cell.

1. **Start.** After seeding, the 2,000 starting individuals (rung 9's block order ALLD, ALLC, DISC) get cells by one
   uniform random permutation of the 2,000 cells (the first draws of the run).
2. **Encounters by proximity.** Play is rung 9's (k rounds, each a fresh random order of all n(g) living
   individuals), except the recipient: a donor's recipient is drawn uniformly among the living individuals in the 8
   cells around the donor (Chebyshev radius R = 1). If none of those cells is occupied, the turn is **skipped**: no
   further draws for that turn, no encounter, no observation. The shuffled arm's consultation target z stays uniform
   among all other living individuals (views are global). Observation stays global: every living individual other
   than donor and recipient observes with probability o = 0.5, as in rung 9.
3. **Food, energy, starvation, survivors, budgets, births, mutation counts:** rung 9's, unchanged (non-spatial).
4. **Identities and cells of the next state.** Survivor identities as rung 9's remap; survivors keep their cells; the
   cells of everyone else are freed. Offspring: each funded birth belongs to its parent (rung 9's `births` per
   parent). Within each source strategy, the offspring are listed by parent index; the m mutants of that source
   (rung 9's mutation counts) are chosen uniformly among them by a partial Fisher-Yates (new draws after rung 9's
   mutation draws), and the first chosen go to the first-other strategy as rung 9 counts them (ALLC→DISC, DISC→ALLC,
   ALLD→ALLC), the rest to the second. Layout: blocks ALLD, ALLC, DISC; per block survivors first (rung 9's order),
   then the non-mutant offspring of that strategy by parent index, then incoming mutants (sources ALLC, DISC, ALLD,
   in their chosen order).
5. **Births next to the parent.** Offspring are placed in layout order: a uniform empty cell within radius 1 of the
   parent's cell (the parent's own cell counts if it is now empty); if none, within radius 2; if none, uniform among
   all empty cells.
6. **Movement.** Then all n(g + 1) individuals, in one uniform random order, each step to a uniformly chosen empty
   cell among their 8 neighbours, or stay if all 8 are occupied.
7. **Extinction:** rung 9's rule; no placement or movement draws at the extinct transition (checked after
   `generation_fs`, before any remap, as rung 9).

**Frozen order of draws (one transition, revised per Codex review before any code).** (a) play: per round rung 9's
Fisher-Yates order; per donor, the 8 neighbour cells are enumerated row-major (dy = −1, 0, 1; dx = −1, 0, 1; centre
skipped; coordinates mod 50 / 40); if m ≥ 1 occupied, one `randint(0, m)` picks the recipient (drawn even when m = 1),
then rung 9's consult, z, fail and mask draws; if m = 0 no draw. (b) rung 9's food, survivor-count, budget, parent and
mutation-count draws (`generation_fs`, unchanged). (c) extinction check. (d) rung 9's survivor-identity draws
(`remap_fs`). (e) mutant choice: sources in the order ALLC, DISC, ALLD; per source, a partial Fisher-Yates over that
source's offspring list as rung 9's `select_survivors` (no draw if m = 0 or m = all); the first chosen go to the
first-other strategy. (f) placement in layout order, each offspring one `randint` over the candidate list (radius 1
cells row-major from dy = dx = −1; if empty, radius 2 row-major; if empty, all empty cells in ascending cell index),
drawn even with one candidate. (g) movement: one Fisher-Yates order of the n(g + 1) individuals as play's shuffle,
then per individual one `randint` over its empty neighbours (row-major), none if all 8 are occupied. Emptiness is
evaluated just before each placement and each move. Offspring are identified by (parent's old index, ordinal 0..births
− 1); each parent's anchor is its cell in state g, kept fixed during placement even if the parent died.

**Code.** A copy of rung 9's model with a `space` flag. **space off is an explicit branch** that reproduces rung 9's
`run_fs` exactly on the same seed (counts, audit, counters, energies, histograms, random stream afterwards). **In-model
checks** (on: any failure → invalid): grid and positions are inverse maps (each living individual in exactly one
cell, each cell at most one individual); every recipient is within Chebyshev distance 1 of its donor; a turn is
skipped only if all 8 neighbouring cells are empty; each offspring's cell follows step 5 (distance ≤ 1 if any cell
within 1 was empty, else ≤ 2 if any within 2, else anywhere); each move is to an empty neighbour, and a stay only when
all 8 were occupied; survivors keep their cells (checked before movement); every funded offspring appears exactly once, with its
recorded parent; mutant counts per source and destination equal rung 9's counts.
Rung 9's other checks unchanged. The runner's validator: rung 9's, with skipped turns recorded per transition and per donor strategy (ALLC,
DISC, ALLD), and **encounters + skipped turns = k × n(g)**; every strategy exposure becomes k × count − that
strategy's skips (DISC turns, ALLC intended helps, ALLD turns); pooled encounters = sum of audited encounters;
observation bounds use actual encounters; spatial counters are 0 on inactive rows.

**Recorded per generation (appended):** skipped turns per donor strategy; offspring placed in the exclusive tiers
radius 1 / radius 2 / anywhere; moves made. Every 50 generations, assortment: for each individual with at least one
occupied neighbour cell (radius 1), the share of cooperators among those neighbours, averaged over individuals
(individual-weighted), separately for cooperator and defector focals, plus the number of isolates (excluded).

**Tests before the run.** space off equals rung 9 (both arms, stream state); an independent plain-Python oracle of
one spatial transition (recipients, skips, food, energies, survivors, births, mutant choice, placement, movement,
next random number); scripted cases for an isolated donor (skip), full neighbourhoods (no move, radius-2 and global
placement), wrap-around at the grid edges, parent's own cell reused; extinction; corruption tests (recipient at
distance 2, two individuals in one cell, a move to an occupied cell, a skip with an occupied neighbour, wrong
encounter + skip total) caught by the checks or the validator; rung 9's tests retargeted.

## Screen (before this registration)

`probe_space.py`, `probe_output.txt`: a simplified version (identity-level survivor and mutation draws, not
draw-identical), 4 seeds per cell, 1,500 generations. Global encounters reproduced rung 9's sizes (about 1,080 /
611). Shuffled arm at R = 1, 2, 4: cooperators ≤ 0.4% at generation 1,000 and over 1,001-1,500 in every run (at R = 1
about 69% at generation 100: clustering delays the collapse). Test arm at every radius ≥ 99.5% cooperative over
1,001-1,500, populations about 1,080-1,105; at R = 1 one seed had DISC 0.73 (ALLC higher). At R = 1 about 6% of
shuffled-arm turns and 0.7% of test-arm turns were skipped.

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 4800-4899** (fresh). Endpoints as rung 9 (cooperator share among the
living ≥ 0.8 in state 1,000 and mean ≥ 0.8 over states 3,001-4,000; an extinct run fails both). **Met** if at least
80/100 test runs meet both endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity
rules, heartbeat watcher and one-repair rule. **Compute:** launch gate 200 projected CPU-hours (benchmark seed 9999,
test arm, 100 generations from the start), watcher 320 CPU-hours.

**Reported, not tested:** rung 9's summaries; skipped turns; placement distances; assortment of cooperators and
defectors; population size; extinctions. Comparisons with rung 9 are descriptive, across different seeds.

## Hard stop

This one step. A valid **not met** ends it; no other radius, grid, movement rule, settings, seeds or conditions. A
pass allows a proposal for the next step, which needs the user's agreement.

## Interpretation limits

Maintenance from a cooperative start over 4,000 generations at this setting. Observation is global, so reputations
are not local; only who meets whom is. Local births and encounters can create assortment of cooperators (a kin or
viscosity route). The shuffled arm tests whether cooperation persists without recipient-specific reputation use under
the same spatial rules; a pass supports a contribution of recipient-specific reputations in this spatial model, but
does not exclude kin or assortment effects or their interaction with reputations (helping also changes survival,
density and vacancies, and so assortment). Recipients
do not observe their own encounters, so no personal-experience route exists by design. Not recovery, spread from rare
or indefinite stability.

## Forecast (mine, before any data)

Met: 85%. Shuffled arm meeting either endpoint in more than 20 runs: 5%. Test-arm late-window mean DISC below 0.9:
30%.

## Implementation note (2026-12-01, before any registered run)

Wherever the frozen order says a `randint(0, m)` is drawn "even when m = 1", the call is made, but numba's
`randint(0, 1)` returns 0 without consuming a random number (shown by `test_isolated_donor_is_skipped_without_draws`).
A one-candidate choice therefore uses no random number; the model and the independent oracle behave the same way. The
design and all other draws are unchanged.

## Outcome (2026-12-01)

**Met:** test 100/100 on both endpoints, shuffled 0/100 and 0/100, no extinctions; see `RESULTS.md`.
