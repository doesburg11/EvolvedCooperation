# Rung 13: help paid from stored food, pre-registration (2026-12-01)

**Status: design agreed with the user 2026-12-01 (eat first, help moves energy from the donor's store, a donor
without enough store cannot help, and observers cannot tell inability from refusal: option A, chosen after the screen
below), before the model copy or any registered run.** Step after rung 12 (food located on cells, met 100/100). An
explicit, dated exception to the earlier stops for this one step; all earlier results stand.

## Change from rung 12: help is a transfer from the store, after eating

Setting: rung 12 exactly (k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per offspring,
empathy 0.75, survivor memory, private views, energy store λ = 0.5, starvation θ = 1, births paid at κ = 4 into free
cells, 50 × 40 torus, capacity K = 2,000, recipients among the 8 neighbouring cells, observation by the donor's
neighbours only, food F = 2,000 units per generation falling on random cells with stock capped at 4, births next to
the parent, one random-walk step per generation, survivor target floor(n / 2) among the non-starved, extinction below
3; start 10/80/10 of 2,000; 4,000 generations; test and shuffled arms; main condition only).

**The change.**
1. **Eat first.** Each generation the located-food step of rung 12 (deposition, cap, eating) happens **before** play
   instead of after it. Each living individual's **store** is then S_i = food_i + λ × carried energy.
2. **Help is a transfer.** When a donor helps, S_donor decreases by c / k = 0.1 and S_recipient increases by b / k =
   0.3 at that moment (the multiplier stays as in all earlier rungs: one unit given is worth three to the receiver).
3. **No store, no help.** A donor that **intends** to help (rung 12's decision rule: ALLC always; DISC if it does not
   consult, or if its consulted view is good) but has S_donor < c / k at its turn **cannot** help: the help fails.
   Help received earlier in the same play counts towards the store.
4. **Observers cannot tell** (option A): an unable help is observed and judged exactly as a failed help is in rung 12
   (as not helped).
5. After play the store is the reproduction energy: Erep_i = S_i (equal to rung 12's net / k + food + λ × carried
   energy up to floating-point order). Starvation, survivors, budgets, births, mutation, remap and movement are rung
   12's.

**Authoritative arithmetic and action rule.** Stores are float64, updated sequentially at each help (S_d −= c / k,
then S_r += b / k), never rounded, clamped or recomputed from aggregate payoffs; affordability (S_d < c / k),
starvation and birth budgets compare the store itself, with no epsilon. Per completed encounter: unable = intends and
S_d < c / k (S_d before the act); failed = intends and (unable or fail_u < e), counted once; helped = intends and not
failed. Inability is implemented by replacing the (already drawn) fail_u with 0.0 for an unable intending donor, which
under e = 0.1 makes rung 9's `encounter` register exactly one execution failure; inability never changes the
intent-refusal counter. Intent is recomputed independently from the consult draw and the consulted view before the act
(pre-assessment). "Judged exactly as a failed help" means rung 12's standing assessment of a non-help: depending on
the observer's (or, if empathetic, the donor's) view of the recipient and on assessment errors, the donor may be
assessed good or bad.

**Frozen order of draws.** Per transition: (a) rung 12's food-cell draws (2,000 `randint(0, K)`), now first; eating
uses no draws; (b) play exactly as rung 12 (per round Fisher-Yates order; per donor the recipient draw, consult, z,
fail and observation draws in rung 12's order); for an unable donor the fail draw is still made and then overridden
(the help fails); (c) rung 12's survivor-count, budget, parent and mutation draws, extinction check, remap, mutant
choice, placement and movement draws, unchanged. Positions during food and play are those of the current state.

**Code.** A copy of rung 12's model with a flag `share`; **`share = False` is an explicit branch that reproduces rung
12's `run_sp` (ro = 1, fcap = 4) exactly on the same seed** (rung 12's 69 audit columns, counts, counters, energies,
histograms, positions, stocks, random stream afterwards, including an extinct run); its new columns are 0. `share =
True` is the registered treatment. **In-model checks** (share on; any failure → invalid): a help happens only if the
donor's store before the act is ≥ c / k; an intending donor fails for inability iff its store is < c / k (checked
against an independent recomputation of the intent from the consult draw and the consulted view); each help changes
exactly the two stores by −c / k and +b / k and every other act leaves all stores unchanged; the unable counters equal
the independently recomputed events; all stores finite and ≥ 0 at all times (strictly; a help is never allowed below
c / k); after play, Erep equals net / k + food + λ × carried energy within 1e-9 (a consistency check only; Erep is the
store) with lower bound 0; rung 12's located-food checks, now on the step before play. Rung 12's other checks
unchanged.

**Recorded per generation (two appended audit columns, 71 in all):** unable helps by ALLC donors, by DISC donors.
**Runner's validator:** rung 12's, plus: each saved run records share = True; the new columns are non-negative
integers; per generation unable ALLC ≤ k × ALLC count before the transition minus ALLC skips, unable DISC ≤ k × DISC
count minus DISC skips; the run's execution-failure counter (whole run, including generation 1) ≥ the summed unable
helps and the generation-1 counter ≥ the first row's; summed unable ALLC ≤ allc_intends and summed unable DISC ≤
disc_turns − intent_refusals (whole run and generation 1); inactive rows (after the terminal row of an extinct run)
zero.

**Tests before the run.** `share = False` equals rung 12 (both arms, stream state, positions, stocks, an extinct run);
an independent oracle of whole transitions with sharing (eat first, stores, transfers, inability, observation as
refusal, energies, next random number), extending rung 12's oracle; scripted cases: a donor with store exactly c / k
can help and one just below cannot, sequential float updates at thresholds (for example 4.0 after three costs and one
gain giving 3.9999999999999996 and so a birth budget of 0) reproduced by the oracle, an affordable intended help is not
suppressed, help received earlier in the round enables a later help, an ALLD donor is never
counted unable, an unable help is judged as a non-help by its observers under both recipient-view states and with empathetic and
non-empathetic observers; corruption tests (a help from a store below
c / k, a wrong transfer, a missing unable count, an unable count above the bound, unable helps above execution
failures) caught by the checks
or the validator; rung 12's tests retargeted.

## Screen (before this registration)

`probe_sharing.py`, `probe_output.txt`: rung 12's simplified probe (not draw-identical) with sharing, 4 seeds per cell,
1,500 generations, rung 12 as reference, option A (cannot tell) and option B (unable turns not observed). Test arm:
cooperators ≥ 99.3% over generations 1,001-1,500 in every run under both options; populations about 880 (A) and 889
(B) against 953 (rung 12); about 2.5% (A) and 1.7% (B) of intended helps were unable; DISC 0.93-0.97 (A), 0.97-0.98
(B). Shuffled arm: cooperators ≤ 0.5% in every run, populations about 390.

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 5100-5199** (fresh). Endpoints as rung 12 (cooperator share among the
living ≥ 0.8 in state 1,000 and mean ≥ 0.8 over states 3,001-4,000; an extinct run fails both). **Met** if at least
80/100 test runs meet both endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity
rules, heartbeat watcher and one-repair rule. **Compute:** launch gate 200 projected CPU-hours (benchmark seed 9999,
test arm, 100 generations from the start), watcher 320 CPU-hours.

**Reported, not tested:** rung 12's summaries; unable helps as a share of intended helps, pooled over runs of an arm
(ALLC: unable ALLC / allc_intends; DISC: unable DISC / (disc_turns − intent_refusals); none if the denominator is 0);
strategy shares; population size; extinctions. Comparisons with rung 12 are descriptive, across different seeds.

## Hard stop

This one step. A valid **not met** ends it; no other option (B), multiplier, order, settings, seeds or conditions. A
pass allows a proposal for the next step, which needs the user's agreement.

## Interpretation limits

Maintenance from a cooperative start over 4,000 generations at this setting. Help is now paid from real stored
energy, but the multiplier b / c = 3 is still assumed, not derived from the ecology (for example from surplus food or
diminishing returns). Eating before play changes timing as well as adding the affordability rule; the two are not
separated. Movement stays a random walk (no foraging). The shuffled arm tests whether cooperation persists without
recipient-specific reputation use under the same rules; its global target z is often an individual the donor never
observed, so the contrast changes the history and relevance of the consulted opinion together; an extinct shuffled
run counts as failing. A pass is consistent with recipient-specific consultation contributing under these rules; it
does not isolate reputation accuracy or locality and does not exclude kin, assortment or local-competition effects or
their interaction with reputations. ALLC counts as cooperative, so a pass need not mean DISC dominance. Each help
creates (b − c) / k = 0.2 units of stored energy, so energy is not conserved by helping. Food lost to the cap reduces
supply, more in sparse populations, so population differences may reflect this feedback as well as helping and
survival. The result is conditional on the screened design choices (cap 4, option A). Not recovery, spread from rare or
indefinite stability.

## Forecast (mine, before any data)

Met: 85%. Shuffled arm meeting either endpoint in more than 20 runs: 3%. Unable share of intended helps in the test
arm between 1% and 5%: 75%. Test-arm late-window mean population below rung 12's 949: 85%.

## Outcome (2026-12-01)

**Met:** test 100/100 on both endpoints, shuffled 0/100 and 0/100, no extinctions; see `RESULTS.md`.
