# Rung 17a2: evolving help probabilities with offspring placed in random order, pre-registration (2026-12-02)

**Status: agreed with the user 2026-12-02, before the model change or any registered run.** Follow-up to rung 17a
(met 100/100, but late-window mean b 0.30 with an unconditional share of 0.30). A screen-level check
(`../rung17a_evolving_help/probe_placement_order.py`, `probe_placement_output.txt`; 3 seeds, 400 steps) suggested that
the frozen placement order (offspring of the ALLD-, then ALLC-, then DISC-founder lineage, from rung 10's design)
may contribute to that share: on a nearly full grid, offspring placed earlier more often get cells next to their
parents. An explicit, dated exception to rung 17a's hard stop for this one corrective step; all earlier results
stand.

## Change from rung 17a: offspring are placed in a uniformly random order

Setting: rung 17a exactly (`../rung17a_evolving_help/PREREGISTRATION.md`: rung 16a's setting with heritable genes g
and b, μ = 0.001 per offspring, σ = 0.05, start 10/80/10 at (1, 1) / (1, 0) / (0, 0), labels as founder lineages
never mutated; 4,000 steps; test and shuffled arms; main condition only).

**The change:** in the spatial step, after the layout of the new state is built (rung 17a's layout, unchanged, so
individual indices, blocks and lineage labels are as in rung 17a) and survivors keep their cells, the offspring are
placed in a **uniformly random order** instead of layout order. Each offspring's placement rule (radius 1 around its
parent's old cell, else radius 2, else anywhere; one `randint` per offspring) is unchanged, including rung 17a's
candidate order: `ring()` enumerates relative offsets with dy outermost and dx innermost from −rad to rad, wraps the
coordinates and does not sort the resulting cell ids; the parent's old cell is a candidate when empty; the global
fallback lists empty cells in ascending cell id.

**Frozen order of draws (replaces only the placement order).** After rung 17a's mutant-choice draws (e) and before
placement (f): the list of offspring indices t (new individuals with a parent), in ascending t, is shuffled by one
Fisher-Yates pass (for x = m − 1 down to 1: y = `randint(0, x + 1)`, swap; m = number of offspring; no draw when
m ≤ 1). An extinct transition (next population below 3) skips the spatial step entirely, so it makes no shuffle
draw. Then placement draws (f) in the shuffled order, then rung 17a's gene inheritance and mutation draws in
ascending t (unchanged), then movement (g). All other draws are rung 17a's, in rung 17a's order.

**Code.** A copy of rung 17a's model with a flag `rand_place`. **`rand_place = False` is an explicit branch that
reproduces rung 17a's `run_sp` exactly on the same seed** (all outputs, gene states and the random stream
afterwards; the extra shuffle shifts all later draws, so individual trajectories of the two branches are not
paired). `rand_place = True` is the registered treatment. **In-model checks** (any failure → invalid): the
placement order is a permutation of the offspring indices; rung 17a's placement, grid, survivor-cell and gene checks
unchanged (they do not depend on the order). **Runner's validator:** rung 17a's, plus each saved run records
`rand_place = True` (checked with the frozen settings). No new audit columns.

**Tests before the run** (revised per Codex review before any code was final). `rand_place = False` equals rung
17a with genes on, both arms, on live and extinct runs (all outputs including final g and b arrays, positions, stream
state). An independent plain-Python oracle of one whole spatial step with `rand_place = True` (shuffled order, cells,
tiers, then gene inheritance and mutation in ascending t with forced mutations and several offspring, then movement,
final grid and genes, next random number), including a fixture at the torus edge (wrapped candidate order). A
scripted contention case: one contested local cell and enough vacancies elsewhere for both offspring, where the
shuffled order decides which offspring gets the local cell. m = 0 and m = 1 use no shuffle draw; an extinct
transition makes no shuffle draw. A runner integration test: the registered `run_one` path forwards `rand_place =
True` to placement (its output differs from the same run with the flag off, and equals the model called directly with
the flag on). Corruption tests: an order that is not a permutation is caught; the validator rejects a run whose
`rand_place` is missing or False. Rung 17a's tests retargeted (they run with `rand_place = False`).

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 5600-5699** (fresh). Endpoints, bar, validity rules, heartbeat
watcher, one-repair rule and compute limits exactly as rung 17a (mean g ≥ 0.8 in state 1,000 and over states
3,001-4,000; met if ≥ 80/100 test runs meet both and the shuffled arm meets each in ≤ 20/100; launch gate 200,
watcher 320 CPU-hours).

**Reported, not tested:** rung 17a's summaries, in particular mean b, the class shares and the founder-lineage
shares, and their comparison with rung 17a (descriptive, different seeds). **Descriptive estimand for the corrective
aim:** the test arm's late-window unconditional share = the equal-weight average over the 100 test runs of each run's
mean unconditional share over states 3,001-4,000, with an extinct run counted as 0 if it goes extinct (reported
together with the number of extinct runs); compared descriptively with rung 17a's 0.299 and with the start (0.10).

## Hard stop

This one step. A valid **not met** ends it; no other settings, seeds or conditions. Either way the step reports
the unconditional-share estimand above. The verdict tests maintenance of high g only: a pass with an unconditional
share near rung 17a's is allowed by this registration and would provide no descriptive evidence that randomizing placement
reduces that share. A pass allows a proposal for rung 17b (lifetime learning) on this model,
which needs the user's agreement.

## Interpretation limits

As rung 17a. The comparison with rung 17a differs in placement order and seeds only, so a change in b or in the
unconditional share is consistent with an effect of placement order but is descriptive (no paired seeds). A
remaining unconditional share would not by itself show weak selection on b. Not recovery, emergence from no
discrimination, spread from rare or indefinite stability.

## Forecast (mine, before any data)

Met: 85%. Shuffled arm meeting either endpoint in more than 20 runs: 5%. Test-arm late-window unconditional share
(estimand above) below 0.1: 70%. Test-arm mean b at step 4,000 below 0.1 in at least 90 of the 100 runs (an extinct
run does not count as below): 55%.

## Outcome (2026-12-02)

**Met:** test 100/100 on both endpoints, shuffled 0/100 and 0/100, no extinctions; registered unconditional-share
estimand 0.000 (rung 17a 0.299); mean b at step 4,000 below 0.1 in 100/100 test runs; see `RESULTS.md`.
