# Rung 12: food located on cells, pre-registration (2026-12-01)

**Status: design agreed with the user 2026-12-01 (food falls on random cells, stock per cell capped at 4, the
occupant eats its cell's stock; cap chosen after the screen below), before the model copy or any registered run.**
Step after rung 11 (local observation, met 100/100). An explicit, dated exception to the earlier stops for this one
step; all earlier results stand.

## Change from rung 11: food lies on cells

Setting: rung 11 exactly (k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per offspring,
empathy 0.75, survivor memory, private views, energy store λ = 0.5, starvation θ = 1, births paid at κ = 4 into free
cells, 50 × 40 torus with at most one individual per cell, capacity K = 2,000, recipients among the 8 neighbouring
cells, observation by the donor's neighbours only (R_obs = 1), births next to the parent, one random-walk step per
generation, survivor target floor(n / 2) among the non-starved, extinction below 3; start 10/80/10 of 2,000; 4,000
generations; test and shuffled arms; main condition only).

**The change:** in rung 11 each of the F = 2,000 food units per generation goes to a uniformly random living
individual. In rung 12 every cell holds a **food stock** (an integer, 0 at the start, at most **4**). Each generation,
at the point where rung 11 draws its food (after play, before the energy update): the 2,000 units fall one at a time,
each on a uniformly random cell (`randint(0, 2000)`, cells of the whole grid, occupied or not); a unit landing on a
cell whose stock is already 4 is **lost**, otherwise the stock rises by 1. Then every living individual, in ascending
individual index, eats the whole stock of its own cell (food_i = stock; stock set to 0). Positions are those of the
current state (after the previous transition's movement; no movement happens during play or food). Stocks persist
across generations and through the transition (cells do not change; births, deaths and movement do not touch stocks).
Food enters energy exactly as in rung 11 (Erep = net / k + food_i + λ × carried energy). After an extinct transition
nothing further is drawn.

**Frozen order of draws.** Rung 11's, with rung 11's food draws (2,000 `randint(0, n)`) replaced by 2,000
`randint(0, 2000)` cell draws in the same place; eating uses no random numbers. All other draws unchanged and in rung
11's order.

**Code.** A copy of rung 11's model with a stock cap parameter `fcap`; **`fcap = 0` is an explicit branch that calls
rung 11's food code (`draw_food`, `check_food`) unchanged and reproduces rung 11's `run_sp` (with ro = 1) exactly on
the same seed** (rung 11's 66 audit columns, counts, counters, energies, histograms, positions, random stream
afterwards, including runs that go extinct); in that branch the new columns record (0 lost, F eaten, 0 stock) on
active rows and zeros on inactive rows. `fcap = 4` is the registered treatment. "Other draws unchanged" means
unchanged algorithms and conditional order; with fcap = 4 the trajectories, and so the later draws, differ from rung
11's.

**In-model checks** (fcap > 0; any failure → invalid), with B[c] the stock of cell c before deposition, H[c] the number
of the F draws that hit c and D[c] the stock just before eating: D[c] = min(fcap, B[c] + H[c]) for every cell; lost =
Σ_c max(0, B[c] + H[c] − fcap); food_i = D[pos_i] for every living i; after eating, occupied cells hold 0 and every
other cell holds D[c]; all stocks integers in [0, fcap]; the whole stock array (indexed by fixed cell) is unchanged
by the remap, births, deaths and movement (checked by comparing the array before and after the transition's spatial
step). Rung 11's other checks unchanged; rung 9's food check (total F) is replaced in this branch by these checks.

**Recorded per generation (three appended audit columns, 69 in all):** units lost to the cap, units eaten, total
stock after eating. **Runner's validator:** rung 11's, plus: each saved run records fcap = 4; the new columns are
non-negative integers. On every active transition g (rows 0 .. n_act − 1, including the terminal row of an extinct
run), with n(g) the population before the transition (rung 11's counts[g, 2], equal to audit column 47), previous
stock P = 0 for g = 0 and otherwise the preceding row's stock: 0 ≤ lost ≤ F; eaten ≤ min(4 × n(g), F + P); food per
strategy (rung 7's columns, with rung 11's non-negativity and absent-strategy checks) sums to eaten and each is ≤ 4 ×
that strategy's count before the transition; stock ≤ 4 × (2,000 − n(g)); stock = P + F − lost − eaten. Rows after the
terminal row of an extinct run are inactive: all three columns 0, and the recurrence is not applied across them (the
terminal stock may be non-zero; it is not counted as lost). Rung 9's rule "food per strategy sums to F" becomes this
rule.

**Tests before the run.** `fcap = 0` equals rung 11 (both arms, stream state, positions, and a forced-extinction case);
an independent oracle of whole transitions with located food that compares the complete stock array after the food
step and after each transition (cell draws, cap, losses, eating, persistence, energies, next random number), extending
rung 11's oracle, including an extinct run; scripted cases: a unit on a full cell is lost, an empty cell accumulates
over generations up to the cap, an individual arriving on a stocked cell eats the whole stock, persistence through
two transitions; corruption tests (stock above the cap, a food count different from the cell stock, stock moved
between empty cells with totals kept, stock reset between generations, a conservation break, food per strategy not
matching the eaten column, a non-zero inactive row) caught by the checks or the validator; rung 11's tests
retargeted.

## Screen (before this registration)

`probe_located_food.py`, `probe_output.txt`: rung 11's simplified probe (not draw-identical) with located food, 4
seeds per cell, 1,500 generations, caps 2, 4, none and rung 11's food as reference. Cap 1 (100-generation check) and
cap 2: all runs extinct in both arms; a proposed explanation (not separately shown) is too little reproductive energy
when at most 1 or 2 units can be eaten per generation. These caps were excluded, so the result is conditional on the
screened choice of cap 4. Cap 4: test arm cooperators ≥ 99.7% over generations 1,001-1,500,
population about 957, 14% of the fallen food lost to the cap; shuffled arm cooperators ≤ 0.5%, population about 391,
47% lost, skipped turns about 16%. No cap: close to rung 11 (populations about 1,100 / 640, nothing lost).

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 5000-5099** (fresh). Endpoints as rung 11 (cooperator share among the
living ≥ 0.8 in state 1,000 and mean ≥ 0.8 over states 3,001-4,000; an extinct run fails both). **Met** if at least
80/100 test runs meet both endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity
rules, heartbeat watcher and one-repair rule. **Compute:** launch gate 200 projected CPU-hours (benchmark seed 9999,
test arm, 100 generations from the start), watcher 320 CPU-hours.

**Reported, not tested:** rung 11's summaries; food lost to the cap, food eaten and standing stock; mean food per
strategy; strategy shares (ALLC, DISC, ALLD); population size; extinctions. Comparisons with rung 11 are descriptive,
across different seeds.

## Hard stop

This one step. A valid **not met** ends it; no other cap, food amount, food rule, settings, seeds or conditions. A
pass allows a proposal for the next step, which needs the user's agreement.

## Interpretation limits

Maintenance from a cooperative start over 4,000 generations at this setting. Movement stays a random walk: individuals
do not seek food, so food location adds local scarcity and competition but no foraging behaviour. Help is still an
abstract payoff (b to the recipient, c from the donor), not a transfer of food. Food lost to the cap reduces the total
supply, more in sparse populations; population differences between arms may reflect this supply feedback alongside
changes in helping, survival and reproduction. The shuffled arm tests whether cooperation persists without
recipient-specific reputation use under the same spatial, observation and food rules; its global target z is often an
individual the donor never observed (still at the initial good view), whereas the actual recipient is local and more
likely observed, so the contrast changes the history and relevance of the consulted opinion together. An extinct
shuffled run counts as failing, so a pass supports maintenance under recipient-specific consultation relative to this
control, including any demographic collapse of the control. A pass supports a contribution of recipient-specific
consultation under these rules; it does not isolate reputation accuracy or locality, and does not exclude kin,
assortment or local-competition effects or their interaction with reputations. ALLC counts as cooperative, so a pass
need not mean DISC dominance. Not recovery, spread from rare or indefinite stability.

## Forecast (mine, before any data)

Met: 85%. Shuffled arm meeting either endpoint in more than 20 runs: 3%. Any test-arm extinction: 5%. Test-arm
late-window mean population below 1,000: 80%.

## Outcome (2026-12-01)

**Met:** test 100/100 on both endpoints, shuffled 0/100 and 0/100, no extinctions; see `RESULTS.md`.
