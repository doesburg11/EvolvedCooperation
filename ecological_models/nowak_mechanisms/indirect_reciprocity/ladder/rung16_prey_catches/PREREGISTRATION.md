# Rung 16a: food as large catches, pre-registration (2026-12-01)

**Status: design agreed with the user 2026-12-01 (the same food total arrives as catches of S = 8 units, at most one
catch per cell; catch size chosen after the screen below), on the agreed route to PPG, before the model copy or any
registered run.** Step after rung 15 (death by starvation or background risk, met 100/100). Rung 16b (help as a 1:1
transfer) is a separate later step that needs its own agreement. An explicit, dated exception to the earlier stops for
this one step; all earlier results stand.

## Change from rung 15: food comes in catches of 8

Setting: rung 15 exactly (k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per offspring,
empathy 0.75, survivor memory, private views, energy store λ = 0.5, starvation θ = 1, background death 0.1 per step
and no survivor target, births paid at κ = 4 into free cells, 50 × 40 torus, capacity K = 2,000, recipients among the
8 neighbouring cells, observation by the donor's neighbours only, eating before play, help paid from the store with
inability judged as refusal, births next to the parent, foraging movement, extinction below 3; start 10/80/10 of
2,000; 4,000 steps; test and shuffled arms; main condition only).

**The change:** in rung 15, F = 2,000 single units fall on random cells per step and a cell's stock is capped at 4. In
rung 16a, the same attempted total arrives as **F / S = 250 catches of S = 8 units**. Each catch lands on a uniformly random
cell (`randint(0, 2000)`, in turn); if that cell's stock is 0 at that moment the stock becomes 8, otherwise the catch
is **lost** (8 units). Then, as before, every living individual in ascending index eats the whole stock of its own
cell. A cell's stock is therefore 0 or 8. Stocks persist across steps; foraging movement sees them as before (the
richest empty neighbour, now a cell holding a catch: as in rung 14, an individual still moves when every empty neighbour holds 0, uniformly among the
ties; moving and placement never eat, so a catch moved onto is eaten at the next step's eating).

**Frozen order of draws.** Rung 15's, with rung 15's 2,000 cell draws replaced by 250 cell draws `randint(0, 2000)` at
the same point; eating uses no draws. All other draws unchanged in algorithm and order.

**Code.** A copy of rung 15's model with a parameter `catch`; **`catch = 0` is an explicit branch that reproduces rung
15's `run_sp` (ro = 1, fcap = 4, share, forage, pdeath = 0.1) exactly on the same seed**. Convention: `fcap = 4` stays
set (it selects located food and is the cap of the `catch = 0` branch); with `catch > 0` the per-cell cap is the catch
size S and `fcap` is otherwise unused. The catch branch draws cells over the actual grid size K (2,000 registered;
smaller in tests) and needs F divisible by S (all 72 audit columns, counts,
counters, energies, histograms, positions, stocks, random stream afterwards, including an extinct run). `catch = 8` is
the registered treatment (requires F divisible by S). **In-model checks** (catch > 0; any failure → invalid), with
B[c] the stock before deposition, H[c] the number of catches drawn for cell c and D[c] the stock before eating: D[c] =
B[c] if B[c] > 0, else S if H[c] > 0, else 0; lost = S × Σ_c (H[c] − [B[c] = 0 and H[c] > 0]); food_i = D[pos_i];
after eating occupied cells hold 0 and the others D[c]; B, D and the post-eating stock are all 0 or S in every cell;
H is non-negative with Σ_c H[c] = F / S; the stock array unchanged by the transition's remap and movement (rung 12's
check). Rung 15's other checks unchanged; rung 12's located-food check is
replaced by this one in the catch branch. Rung 14's foraging checks unchanged. **Runner's validator:** rung 15's, with
every per-cell cap of 4 replaced by S = 8: eaten ≤ min(8 × n(g), F + previous stock), food per strategy ≤ 8 × that
strategy's count before the transition, stock ≤ 8 × (2,000 − n(g)), destination food ≤ 8 × moves (a literal 4 in
rung 15's foraging rule, not only the FCAP constant), destination food ≤ standing stock kept; plus: lost, stock, each
strategy's food and the destination-food total are multiples of 8; each saved run records catch = 8 and fcap = 4. The
runner's worker call, its compile warm-up (with a food amount divisible by 8, for example 48) and its benchmark use
the treatment branch; KAPPA = 4 and the births histogram's 4+ bin are unrelated and unchanged.

**Tests before the run.** `catch = 0` equals rung 15 (both arms, stream state, positions, stocks, an extinct run); an
independent oracle of whole transitions with catches (own deposition rule, losses, eating, persistence, foraging on
catches, next random number), extending rung 15's oracle; scripted cases: a catch on an empty cell is kept, a second
catch on the same cell in the same step is lost, a catch on a cell still holding one from earlier is lost, an
occupant eats exactly 8; a malformed starting stock (not 0 or 8) and a wrong number of catch draws are rejected; an
individual moves even when all empty neighbours hold 0; a catch moved onto is eaten only at the next step; corruption tests (a stock not 0 or 8, two catches kept on one cell, a wrong lost count, a
food count different from the cell stock, validator bounds with cap 8, a strategy food split changed by +1 / −1) caught by the checks or the validator; rung
15's tests retargeted.

## Screen (before this registration)

`probe_catches.py`, `probe_output.txt`: rung 15's simplified probe (not draw-identical), 4 seeds per cell, 1,500 steps,
rung 15's food and catch sizes 4, 8 and 16. Test arm at every size: cooperators ≥ 0.999 over steps 1,001-1,500,
population 2,000; starving share per step 1.8% (rung 15 food), 4.6% (4), 5.9% (8), 6.5% (16). Shuffled arm:
cooperators ≤ 0.3% (4), 1-4% (8), **54-61% (16)**; population about 692 (4), 612 (8), 1,130 (16); starving share 47%,
63%, 36%. Size 16 was not chosen because its shuffled control (where discriminators consult opinions about unrelated
targets) kept substantial cooperation (mostly ALLC), still below the 0.8 endpoint but weakening the contrast;
recorded as a lead for the emergence rung.

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 5400-5499** (fresh). Endpoints as rung 15 (cooperator share among the
living ≥ 0.8 in state 1,000 and mean ≥ 0.8 over states 3,001-4,000; an extinct run fails both). **Met** if at least
80/100 test runs meet both endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity
rules, heartbeat watcher and one-repair rule. **Compute:** launch gate 200 projected CPU-hours (benchmark seed 9999,
test arm, 100 steps from the start), watcher 320 CPU-hours.

**Reported, not tested:** rung 15's summaries; starving share per step; food lost (whole catches); strategy shares,
including the shuffled arm's cooperator share as a check on the screen's trend with catch size.

## Hard stop

This one step. A valid **not met** ends it; no other catch size, food total, settings, seeds or conditions. A pass
allows a proposal for rung 16b (help as a 1:1 transfer), which needs the user's agreement.

## Interpretation limits

Maintenance from a cooperative start over 4,000 steps at this setting. Catches land at random; there is no hunting
effort, no prey movement and no group hunting. The multiplier b / c = 3 is still assumed (16b removes it); each help
creates 0.2 units of stored energy. Individuals can reproduce in the step they die. The shuffled arm tests whether
cooperation persists without recipient-specific reputation use under the same rules; its global target z is often an
individual the donor never observed; an extinct shuffled run counts as failing. A pass is consistent with
recipient-specific consultation contributing under these rules; it does not isolate reputation accuracy or locality
and does not exclude kin, assortment or local-competition effects or their interaction with reputations; with lumpy
food, indiscriminate helping can partly pay through avoided starvation (the screen at size 16), so ecological benefits
of helping and reputation effects are not separated. ALLC counts as cooperative. Conditional on the screened choices
(cap 4 earlier, rung 13 and 14 options, p = 0.1, S = 8). Not recovery, spread from rare or indefinite stability.

## Forecast (mine, before any data)

Met: 80%. Shuffled arm meeting either endpoint in more than 20 runs: 8%. Shuffled late-window mean cooperator share
above 0.01: 60%. Test-arm starving share per step between 4% and 8%: 75%.

## Outcome (2026-12-02)

**Met:** test 100/100 on both endpoints, shuffled 0/100 and 0/100, no extinctions; see `RESULTS.md`.
