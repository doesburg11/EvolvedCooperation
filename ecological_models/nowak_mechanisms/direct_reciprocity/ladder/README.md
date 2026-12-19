# Direct Reciprocity Ladder: From the Moran Model to a PredPreyGrass Implementation (plan, 2026-11-30)

## Where the ladder stands, in short (2026-12-08)

- **Not reached: direct reciprocity in the PredPreyGrass world.** That was the goal, and it is not established.
- **Reached:** in the ladder's own models, cooperation was maintained with correctly matched partner records and
  collapsed with shuffled ones at every main rung from 0 to 13d, up to predators on a grid that live on prey that
  breed, move, eat grass and starve. All of these assume that a gift is worth three times its cost.
- **Three things a PredPreyGrass world asks for, and what happened to each:**
  1. *Gifts that only move food* (rung 9b): piloted three times, none kept reciprocity. The first pilot (rung 9a's model) tested gifts on need with the 3 : 1 benefit kept; only the two later pilots (rungs 10 and 13d) moved energy one to one, and both failed (corrected 2026-12-19). The benefit of a gift is still assumed.
  2. *Gifts tied to a catch* (rung 14a): gifts allowed only in the step after a catch failed in a pilot at three
     gift sizes; a window of 3 food phases failed with random births; a window of 7 held in a pilot (3 of 3
     runs per arm). The registered run was drafted and not made: a pass was predictable and would not have
     brought the goal closer.
  3. *The PredPreyGrass world itself* (goal row, tried as one port): stopped at its first screen. Births on a
     random cell were not viable there, and with births next to the parent about half of the gift turns went to
     close relatives, so reciprocity could not be told apart from help to relatives.
- **Side rung 11c is not met; the side rungs on spread from rare and on partner choice were never run.**
- **The ladder ends here (2026-12-08).** Not tried: predators that search, prey that flee, predators that learn
  to share. Any of these would be a new line with its own agreement.

Details: "Closing decision" and its addenda below; `RESULTS.md`.


**Status: plan only (2026-11-30), drafted at the user's request and revised the same day after a Codex review
(gpt-6.1-sol, medium; summary at the end). Rung 0 (reproduce the Moran base) agreed and **met** 2026-11-30
(100/100, identical to the recorded runs; `RESULTS.md`). Rung 1 (shuffled-memory control) agreed and
**met** 2026-12-01: test 100/100, shuffled control 0/100, p0 arm 100/100 (reported). Rung 2 (donation-game payoffs, b = 1.5, c = 0.5)
agreed and **met** 2026-12-01: test 100/100, shuffled control 0/100. Rung 3 (one-way, alternating acts) agreed
and **met** 2026-12-01: test 100/100, shuffled control 0/100. Rung 4 (failed help, e = 0.05) agreed and
**met** 2026-12-01: test 100/100, shuffled control 0/100; GTFT takes over the test arm (0.89). Rung 5 (mutation,
μ = 0.01) agreed and **met** 2026-12-01: test 100/100, shuffled control 0/100. Rung 6a (N = 2,000, 25 turnovers)
agreed and **met** 2026-12-01: test 100/100, shuffled control 0/100. Rung 6b (bounded memory, M = 5) agreed
and **met** 2026-12-02: test 100/100, shuffled control 0/100. Rung 7a (energy store, δ = 0.01) agreed and
**met** 2026-12-02: test 100/100, shuffled control 0/100. Rung 7b (births need energy, κ = 100) agreed and
**met** 2026-12-02: test 100/100, shuffled control 0/100; unconditional-sharing arm 0/100 (reported). Rung 8a
(random food, F = 2,000 units per step) agreed and **met** 2026-12-03: test 100/100, shuffled control 0/100;
unconditional-sharing arm 4/100 (reported). Rung 8b (lumpy food, catches of L = 20 units) agreed and **met**
2026-12-03: test 100/100, shuffled control 0/100; unconditional-sharing arm 2/100 (reported). Rung 9a
(starvation below σ = 25, birth bar κ + 25) agreed and **met** 2026-12-04: test 100/100, shuffled control 0/100;
unconditional-sharing arm 42/100 (reported). Its exploratory addendum (2026-12-04, same seeds): rung 8b's model
0/100, the higher bar alone 4/100, so most of the rise sits in the starvation contrast given the bar (+38 runs). Rung 9b (conserved transfer)
deferred 2026-12-04 after its screen. Rung 10 (population size follows food: no refills, births at S ≥ 125, upkeep 3,
fixed food) agreed 2026-12-04 and **met** 2026-12-05: test 100/100, shuffled control 0/100; N settles near 1,530
(test) and 480 (control); unconditional-sharing arm 100/100 (reported). Rung 9b re-screened and piloted on rung 10's
model 2026-12-05 (no gift rule kept reciprocity; stays deferred); rung 11a (grid with random movement, spatial
encounter package) agreed and **met** 2026-12-05: test 100/100, shuffled control 0/100, consistent with direct
reciprocity; retention 0.886, no neighbour assortment detected; rematch and unconditional-sharing arms 100/100
(reported). Rung 11b (local births, 2 × 2 with the shuffled control) agreed and **met** 2026-12-06: test 100/100
under random and under parent-cell births, shuffled control 0/100 under both on the reciprocal endpoint and on
cooperation alone, consistent with direct reciprocity under both birth rules; family-identity assortment among
partners 0.014 (test) and 0.109 (shuffled) with parent-cell births; ALLC-start arm 100/100 (reported). Rung 11c
(side rung: rung 11b's 2 × 2 at movement 0.05) agreed 2026-12-06 and **not met** 2026-12-07, as predicted from its
pilot: test 100/100 under both birth rules, shuffled control 0/100 with random births but 92/100 (cooperation
alone 96/100) with parent-cell births, so at that movement rate with parent-cell births the test cannot attribute
the cooperation specifically to intact partner-indexed memory; rungs 0-11b stand. Rung 12 (food from local renewable
grass) drafted with a pilot screen, agreed and **met** 2026-12-07, as predicted from its pilot: test 100/100 under
both birth rules, shuffled control 0/100 under both on the reciprocal endpoint and on cooperation alone, consistent
with direct reciprocity under both birth rules with food from grass; N about 1,520 (test) and 260-290 (control);
the test arms turned over slowly (about 20 turnovers in the run). Rung 13a (prey as food) drafted and agreed
2026-12-07 and **met** the same day, as predicted from its pilot: test 100/100 under both birth rules, shuffled
control 0/100 under both on the reciprocal endpoint and on cooperation alone, consistent with direct reciprocity
under both birth rules with prey as food; N about 1,400 (test) and 470-480 (control), all arms catch the 2,000
units per step; about 310 turnovers in the test arms. Rung 13b (prey that breed) drafted with a pilot screen and agreed 2026-12-07,
and **met** 2026-12-08, as predicted from its pilot: test 100/100 under both birth rules, shuffled control 0/100
under both on the reciprocal endpoint and on cooperation alone, consistent with direct reciprocity under both
birth rules with prey that breed (rate 0.3, with 5 immigrant prey per step); N about 590 (test) and 345-350
(control), prey standing about 180 and 420-430, prey caught per step about 48 and 72; about 340-350 turnovers in
the test arms. Rung 13c (prey that move) drafted with a pilot screen, agreed and **met** 2026-12-08, as predicted
from its pilot: test 100/100 under both birth rules, shuffled control 0/100 under both on the reciprocal endpoint
and on cooperation alone, consistent with direct reciprocity under both birth rules with prey that breed and
move (prey movement rate 0.2); N about 430-435 (test) and 235-250 (control), prey standing about 145 and 320,
prey caught per step about 37 and 49; about 360-380 turnovers in the test arms. Rung 13d (prey that eat grass
and starve) drafted with a pilot screen, agreed and **met** 2026-12-08, as predicted from its pilot: test 100/100
under both birth rules, shuffled control 0/100 under both on the reciprocal endpoint and on cooperation alone,
consistent with direct reciprocity under both birth rules with prey that breed, move, eat grass and starve (need
of one cell's regrowth per step); N about 555 (test) and 400-405 (control), prey standing about 145 and 350,
prey caught per step about 45 and 84, prey starved per step about 3 and 25-27; about 365-370 turnovers in the
test arms. With it the plan's "prey dynamics" is complete in its simplest form. Rung 9b (conserved transfer) piloted a third time 2026-12-08, on
rung 13d's model: no gift rule kept reciprocity (kill rule applied; stays deferred). **The ladder is closed (2026-12-08, the user's decision): rungs 0 to 13d are
met with gifts that create energy (b / c = 3); gifts that only move energy failed in both pilots that tested them (rungs 10 and 13d; a third rung-9b pilot, on rung 9a's model, kept the 3 : 1 gift; corrected 2026-12-19), so the goal row
(the PredPreyGrass implementation) is not built. Reopened the same day for the goal row with the 3 : 1 gift kept:
its encounter screen in the PredPreyGrass world was not passed, so the goal rung was not attempted and the closing
stands. See "Closing decision" below. Then continued from rung 13d one ingredient at a time, at the user's request: the pilot of
rung 14a (gifts only at a catch) stopped under its rule (with random births defectors took over at all three gift
sizes); its second attempt, a looser tie, found that a gift allowed within 7 food phases of a catch held the
pattern in a pilot (3 of 3 runs in both test arms, 0 of 3 in both shuffled arms), and that variant's
registered run was drafted and then not made, by decision. THE LADDER ENDS HERE (2026-12-08): rungs 0 to 13d met,
rung 14a piloted only, direct reciprocity not established in the PredPreyGrass world.** It is built
like the kin-selection ladder (`../../kin_selection/ladder/`) and the indirect-reciprocity ladder
(`../../indirect_reciprocity/ladder/`). It starts from a Moran model that already works and adds one ingredient
per rung. Each rung is tested against a control before the next is added.

## Why this ladder

Direct reciprocity means: help the individual who helped you. The help comes back from the **same partner** in
later encounters (Trivers 1971; Axelrod & Hamilton 1981; Nowak 2006). In this repo it is the clearest
**maintenance** mechanism and the weakest **origin** mechanism:

- The async well-mixed Moran model (`moran_models/nowak_mechanisms/direct_reciprocity/well_mixed/`) keeps a
  reciprocal majority against ALLD in 100/100 seeds (`coop_majority_no_allc`). A single TFT mutant spreads in only
  15/100.
- The threshold model (`threshold_models/direct_reciprocity_tft/`) reproduces Nowak's `w > c/b` for maintenance.
  A rare TFT declined in every cell it tested.
- The ecological model (`../direct_reciprocity_model.py`) jumps straight to energy, ages, sexual reproduction and
  partnerships in one step. Its invasion signal is weak (high-helper share +0.04, 5 seeds). It has no
  pre-registered control, so it does not show which ingredient carries or blocks reciprocity.

This ladder fills the gap between the Moran result and an ecological one. It ends in a PredPreyGrass-style world:
predators that catch prey alone, then choose whether to give part of a catch to a partner they remember.
Food sharing among unrelated partners is a setting where reciprocal relationships have been argued in animals, for
example blood sharing in vampire bats (Wilkinson 1984; Carter & Wilkinson 2013, who caution that this need not be
short-term turn-taking), and in human foragers (Gurven 2004). These studies motivate the setting; they do not
validate the last-act rules used here.

## Definition used on this ladder

A result counts as **direct reciprocity** here only if all three conditions hold:

1. **A real cost.** Each act of help costs the donor something it does not get back in that act. In the
   ecological rungs, the cost is energy the donor could have used itself. If a gift is free (for example
   surplus above an energy cap, or food that would spoil anyway), it is a by-product, not reciprocity. From
   rung 7a on, each rung reports the donor's energy given and its effect on the donor's survival and births, and
   runs a reported **unconditional-sharing arm** (everyone shares without memory) to see whether the ecology
   maintains sharing without any return.
2. **Return through the same partner's own experience.** A donor helps or refuses according to what this
   recipient previously did **to this donor**. It must not depend on third-party information (that would be
   indirect reciprocity), on relatedness or local births (kin selection), or on clustering in space (network
   reciprocity). If a rung adds structure that opens one of those routes, its control must close that route.
   Otherwise the result is reported as *consistent with* direct reciprocity.
3. **Against a control that removes the personal history.** The main control is **shuffled memory**. Wherever a
   reciprocal strategy would read its record of the current partner, it reads instead its own record of a random
   other partner it has met (exact rules in the rung-1 draft). The actor's own experience is kept; only the
   link between a record and the partner in front of it is cut. Everything else is unchanged. This is a broad
   ablation of personal dyadic state, not a clean intervention on partner identity alone (it also breaks the
   persistence of a record over time).

**Main criterion: maintenance.** The question is whether reciprocators keep cooperation against ALLD from a
common start (about 95% reciprocal). This follows Nowak's rule, which is a stability condition, and the Moran
results. Maintenance over a finite horizon shows only that, not general resistance to invasion. **Spread from
rare** is a side rung, tested only after a rung's maintenance result is met.

**Endpoints.** Each pre-registration fixes its own, starting from the Moran proof's thresholds: action cooperation
rate ≥ 0.60, reciprocal-strategy share ≥ 0.50, and ALLD share ≤ 0.25, all taken from the final history entry (in
the Moran code that entry is recorded before the last replacement).

**Pass rule** (as on the indirect-reciprocity ladder): the test arm meets all endpoints in ≥ 80/100 runs, and
the shuffled-memory control in ≤ 20/100 runs. A run that is missing or invalid means no verdict. Arms are paired
by seed, which matches the starting population only: once behaviour differs, the arms consume random numbers
differently (for example GTFT draws only after a D record), so later draws are not matched. Extra draws in one arm
(the shuffle) use a separate stream so that the test arm stays identical to the previous rung's model.

**Horizon.** From rung 6 on, the horizon is stated in population turnovers (one turnover = N replacements), not
steps: 5,000 one-birth/one-death steps are 25 turnovers at N = 200 but 2.5 at N = 2,000.

**The goal.** A PredPreyGrass-style world with grass, prey and predators on a grid. It has energy, births that
need energy, starvation and movement, and population size follows food. Predators hunt alone and share catches
with remembered partners. Joint hunting is deliberately left out, because a shared hunt is a mutual benefit
(the existing `cooperative_hunting` module) and would mix a second mechanism into the test.

## Rules carried over from the other ladders

- One ingredient per rung. Each rung has a **theory screen** before any code: a closed form or a deterministic
  recursion, no simulation. (Amended 2026-12-03: from rung 8a on, the screens also used store-only simulations of a
  fixed mix, reported as simulated estimates; this was not recorded as an exception when they were first used, and
  is allowed from now on as long as the screen states what the simulation leaves out. Extended 2026-12-05 to
  encounter-and-memory simulations without strategies or selection, first used for rung 11a.)
- Each rung is pre-registered (test, control, endpoints, seeds, arm pairing, what counts as no verdict, kill
  rule) and reviewed by Codex before any code is written.
- **At most two attempts per rung.** After a failure, take a smaller step towards the same ingredient; never
  patch the lower rungs. A second attempt gets its own pre-registration. After two failed attempts the rung gets
  a hard stop and the user decides.
- Fresh seeds per rung. Each rung lives in its own folder (`rungN_<name>/`) with a copy of the previous rung's
  model plus the one change.
- The three conditions of the definition are checked on every rung, not only at the end.
- Results go into `RESULTS.md` from the first result on, naming the code commit and full configuration. The site
  gets a "Definition and Progress" page like the other two ladders once rung 1 has a result.

## Lessons taken from the other two ladders

- **Do not let a replacement lottery fix the population size.** The kin ladder stalled at "births need free
  space": on a full lattice, every death was refilled at once, so sites stayed occupied. The indirect-reciprocity
  ladder kept a fixed population with random survival up to rung 7. Direct reciprocity needs no space for the
  mechanism to work, so this ladder moves to a **well-mixed pool whose size follows food** (rung 10) *before*
  adding space. Free space is then a question about food, not about lattice sites.
- **Population size affects reliability.** Once survivors kept memory, the indirect-reciprocity ladder got
  60/100 at N = 500, 82/100 at N = 1,000 and 98/100 at N = 2,000. This ladder registers a population-size step
  (rung 6a) instead of meeting the effect by accident.
- **Energy stores, births that need energy, and food from the environment were each passed in one step** on the
  indirect-reciprocity ladder (rungs 6c-7). The same order is used here.

## The rungs (planned; each needs its own agreement)

| Rung | Population | Ingredient added | Why this order |
| --- | --- | --- | --- |
| 0 | Fixed (async Moran, N = 200) | **Base:** reproduce `coop_majority_no_allc` from the existing code (100/100, seeds 0-99). No new code. | Working start |
| 1 | Fixed | **The control only:** shuffled memory, plus a reported arm with zero imposed pair persistence. The test arm is the rung-0 model unchanged. | The Moran result has never been compared with a control that removes the personal history. Without one it is not yet direct reciprocity by the definition. |
| 2 | Fixed | **Donation-game payoffs:** T = b, R = b − c, P = 0, S = −c with b = 1.5, c = 0.5 (TFT benchmark w > c/b = 1/3). R and S stay at 1 and −0.5, so only T changes (1.7 → 1.5) and selection strength barely moves. | Food sharing is a donation. Links the ladder to the threshold model's `w > c/b`, which is a TFT benchmark here, not an exact condition for the five-strategy, finite model. |
| 3 | Fixed | **One-way, alternating acts:** within a pair, the two take turns as donor. Memory is "the partner's last act as donor toward me". The pre-registration must define who acts first, how many turns a step has, and what WSLS evaluates (candidate: the payoff of a full donor-recipient cycle, since a single donor act always pays −c or 0, below the aspiration). | Sharing a catch is one-way and happens at different times for the two partners. The alternating game is a distinct strategic problem (Nowak & Sigmund 1994), so WSLS's robustness does not carry over automatically. |
| 4 | Fixed | **Failed help:** an intended help fails with probability e = 0.05 (C → D only; memory records the executed act). The existing code flips C ↔ D, so this is a change, not a reuse. | Ecology is noisy, and TFT is fragile under errors. |
| 5 | Fixed | **Mutation** among the five strategies (μ = 0.001; amended to 0.01 in the rung-5 pre-registration), so ALLC can drift in | ALLC opens the door to ALLD (Moran with 5% ALLC: 85/100) |
| S1 (side) | Fixed | Spread from rare (5% reciprocal foothold) on the current stack | Reported; not part of the main line |
| 6a | Fixed | **Larger population** (N = 2,000), same horizon in turnovers | See "Lessons" |
| 6b | Fixed | **Bounded memory:** each individual keeps records of at most M partners (M and the eviction rule set in the theory screen). Records are cleared when either individual is replaced; strangers get the optimistic default, as now. | Memory of everyone is unrealistic, and an N × N matrix does not scale. |
| 7a | Fixed | **Energy store:** each individual has a store, refilled by a fixed baseline income; a gift removes c from the donor's store and adds b to the recipient's (b > c is still an explicit conversion here). Reproduction weight comes from the store. | Start of the ecological block (as IR rung 6c). The conversion is made explicit so it can be removed later (rung 9b). |
| 7b | Fixed | **Births need energy** (parents drawn individually; a birth costs the parent energy) | As IR rungs 6d1-6d2 |
| 8a | Fixed | **Food from the environment:** a fixed total inflow to random individuals replaces the baseline income; gifts come out of the store | As IR rung 7 |
| 8b | Fixed | **Lumpy food:** the same mean inflow arrives as rare large packets ("catches") | What makes sharing worth having in PPG |
| 9a | Fixed | **Starvation:** death when the store falls below a threshold; each starvation death is refilled by the usual birth draw, so N stays fixed | Pairs now end by death, not only by the persistence draw |
| 9b | Fixed | **Conserved transfer** (deferred 2026-12-04 after its screen; to be screened again after rung 10): a gift moves energy one-to-one (b = c in energy). Any benefit to the recipient now comes only from its state (starvation risk, the birth threshold). The theory screen must show that giving is still costly to the donor and still a dilemma. | Removes the last imposed payoff; the dilemma must now come from the ecology. If giving turns out to be free, this rung shows by-product sharing, not reciprocity (condition 1). |
| 10 | Not fixed (well mixed) | **Population size follows food:** starvation deaths are no longer refilled; births are limited only by energy. Total food inflow is fixed (not per capita), with a maintenance cost per step, so the carrying capacity is finite. | Where the kin ladder stalled. Done without space here (see "Lessons"). Built on rung 9a (2026-12-04): births at a threshold replace the softmax draw, and the upkeep must exceed the gift surplus while gifts still create energy. **Met** 2026-12-05 (100/100, control 0/100). |
| 11a | Not fixed, space | **Grid and random movement:** individuals meet whoever is near; partner persistence is no longer a parameter. The realized re-encounter rate is measured. Offspring are placed at random (global births). | Re-encounter now comes from the ecology. Known risk: mobile defectors who move on before retaliation (Dugatkin & Wilson 1991; Enquist & Leimar 1993). Global births do not close network reciprocity, so the shuffled control carries the definition and cooperator-neighbour assortment is reported. **Met** 2026-12-05 (100/100, control 0/100; consistent with direct reciprocity). |
| 11b | Not fixed, space | **Local births** (offspring next to the parent). Registered as a 2 × 2: memory intact / shuffled × global / local births. | Opens the kin and network routes. Direct reciprocity requires that the test fails when memory is shuffled, under both birth rules. **Met** 2026-12-06 (test 100/100 and shuffled 0/100 under both birth rules; consistent with direct reciprocity). |
| 12 | Not fixed, space | **Food from local renewable grass** (grazing on the current cell, regrowth) instead of random inflow | PPG's bottom level. Agreed and **met** 2026-12-07 (`RESULTS.md`). |
| 13a | Not fixed, space | **Prey as food:** the reciprocators become predators; their food is prey that appear on the grid at a fixed rate and are caught by moving onto them (no prey births, movement or grazing). Grass is dropped for predators. | Catches become the lumpy packets of rung 8b, now from hunting. Agreed and **met** 2026-12-07 (`RESULTS.md`). |
| 13b | Not fixed, space | **Prey that breed:** new prey come from the prey standing (plus a trickle of immigrants), so predator food follows prey numbers. Prey still do not move, eat or starve. | First part of the plan's "prey dynamics" (split 2026-12-07, as the one-ingredient rule binds). Agreed 2026-12-07 and **met** 2026-12-08 (`RESULTS.md`). |
| 13c | Not fixed, space | **Prey that move:** each prey moves at random like a predator. Prey still do not flee, eat or starve. | Second part of the plan's "prey dynamics". Agreed and **met** 2026-12-08 (`RESULTS.md`). |
| 13d | Not fixed, space | **Prey that eat grass and starve:** the crowding limit on prey is replaced by food. Prey carry a store, eat grass on their cell, pay a need per step, pass half their store to an offspring and die when the store runs out. | Last part of the plan's "prey dynamics". **Met** 2026-12-08: test 100/100 under both birth rules, shuffled control 0/100 under both (E1 and E2); starvation rare in the test arms (about 3 prey per step against 45 caught). |
| 14a | Not fixed, space | **Gifts tied to a catch:** a donor turn takes place only if the donor caught a prey recently, instead of 6 turns per pair every step. | The core of "share part of a catch". Pilots 2026-12-08 (`rung14a_gifts_at_catch/SCREEN_RUNG14A.md`): only in the step after a catch, not held at three gift sizes; within 3 food phases, not held; **within 7 food phases, held in the pilot** (3/3 per arm). Pilot only: the registered run was drafted and not made (decision 2026-12-08). |
| Goal | Not fixed, space | PPG implementation: solo hunters share part of a catch with remembered partners nearby. Controls: shuffled memory × global/local births; unconditional-sharing arm reported. | Not built. The ladder was closed 2026-12-08 after rung 9b's third pilot; reopened the same day for this rung with the 3 : 1 gift kept, and **stopped at its encounter screen** (random-cell births not viable, 0 of 12 runs; with births next to the parent about half the donor turns were between close relatives). See "Closing decision". |

Rungs 0-5 are the Moran block and should take minutes each. From rung 7a on, each model is a copy of the previous
one plus the change. Rung 13 is the step most likely to need a ported or rebuilt base (as the kin ladder's
step 5 did). A candidate is the grid, grass and prey dynamics of `../../../cooperative_hunting/`, with joint
hunting switched off.

## Rung 0: reproduce the Moran base (pre-registration)

**Status: agreed with the user 2026-11-30, before the rung-0 runner was written or run.**

**What it is:** a check that the current code still gives the result the ladder starts from. No code changes.

- **Code:** `moran_models/nowak_mechanisms/direct_reciprocity/well_mixed/`, scenario `coop_majority_no_allc` of
  `utils/proof_stability_vs_invasion.py`. `RESULTS.md` will name the commit and the full configuration.
- **Settings (as in that script and its inherited async config):** N = 200; async one-birth/one-death Moran;
  global softmax parent choice with temperature 1.0; `partner_persistence_probability` 0.9; 3 rounds per pair
  per step, payoffs summed (not normalized); PD payoffs T/R/P/S = 1.7/1.0/0.0/−0.5; memory on; memory reset on
  replacement; mutation 0; 5,000 steps. Start: each individual's strategy drawn independently with
  probabilities ALLD 0.05, ALLC 0, TFT 0.32, GTFT 0.36, WSLS 0.27 (so starting counts vary by seed). Seeds 0-99.
- **Endpoints:** from the final history entry (recorded before the last replacement): action cooperation ≥ 0.60,
  reciprocal share ≥ 0.50, ALLD ≤ 0.25.
- **Met if** ≥ 95/100 runs meet all three. The recorded value is 100/100 in
  `moran_models/nowak_mechanisms/direct_reciprocity/well_mixed/data/direct_reciprocity_stability_vs_invasion_20260502_202922_summary.csv`
  (Codex re-audited all 500 replicate rows of that file and replayed seed 0 exactly with the current code).

## Rung 1: the shuffled-memory control (pre-registration)

**Status: agreed with the user 2026-12-01, before any rung-1 model code was written.** The implementation details
in the last bullet were added at agreement, also before code.

**What it is:** the first rung that can meet the ladder's definition. The test arm is rung 0 unchanged. What is
new is the control.

- **Control (shuffled memory, actor-centred):**
  - The model gets a boolean matrix `met[i, j]`: true once i and j have played at least one round. It is
    cleared in row and column when an individual is replaced, like the existing memory.
  - When a reciprocal actor i reads its record of partner j, and i has met at least one individual other than
    j, the read is redirected to a partner x drawn uniformly from those others. TFT and GTFT read
    `last_action[x, i]` (what x last did to i). WSLS reads `last_action[i, x]` and `last_payoff[i, x]` together,
    from the same interaction record.
  - If i has met no one other than j, it uses the optimistic default (C, aspiration payoff), as the test arm
    does for strangers.
  - Reads use the memory snapshot of the start of the round, as in the test arm. Updates are unchanged; only
    reads are redirected. Shuffle draws use their own random stream (this keeps the test arm unchanged; it
    does not keep later draws matched across arms, see "Pass rule").
- **Reported arm (zero imposed pair persistence):** `partner_persistence_probability` = 0, memory intact. This is
  *not* "no re-encounter": a pair still plays 3 rounds within a step, a former partner can be drawn again
  (about 1/199 per step at N = 200), and records of former partners are kept. The arm reports within-step
  repetition and returns to remembered partners.
- **Theory screen (done 2026-11-30, `rung1_shuffled/THEORY_SCREEN_RUNG1.md`, revised after Codex review):**
  deterministic recursion, no drift. At step 5,000: test arm ALLD 0.000, cooperation 1.000 (endpoints met);
  shuffled control ALLD 0.936, cooperation 0.003 (not met; cooperation below 0.60 by about step 50); p0 arm
  ALLD 0.000 (met). Under shuffling, defection spreads through the records: a D record makes TFT defect toward a
  random other individual. The p0 arm is predicted to maintain cooperation because the 3 rounds within a step
  and the kept records of former partners (about a third of meetings) already act as repeated play; if former
  partners were forgotten, ALLD would be close to neutral. The screen gives directions, not pass rates.
- **Test:** rung-0 settings, seeds 100-199, paired across arms. **Met if** the test arm meets all endpoints in
  ≥ 80/100 runs and the shuffled control in ≤ 20/100.
- **Endpoints:** as rung 0 (final history entry: cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25). The p0
  arm is reported against the same endpoints; it has no bar.
- **Implementation details (fixed at agreement):**
  - The test and p0 arms run the existing class `DirectReciprocityWellMixedAsyncModel` unchanged (p0 only sets
    `partner_persistence_probability` = 0). The control is a subclass that changes only the reads, adds `met`,
    and clears it.
  - Every read is a fresh draw: each reciprocal actor, in each round, draws its own x.
  - `met[i, j]` is set for both members when a pair plays a round and, like memory updates, becomes visible from
    the next round on. It is cleared exactly when the existing code resets memory (a replacement that changes the
    individual at the death site).
  - Shuffle stream: `numpy.random.default_rng([seed, 1])`; the main stream is the model's own, seeded as in
    rung 0.
  - A check before the run: with the redirect set to read the true partner, the subclass reproduces the base class
    step for step.

## Rung 2: donation-game payoffs (pre-registration)

**Status: agreed with the user 2026-12-01, before any rung-2 runner code was written.** **Met** (`RESULTS.md`).

**What it is:** the payoffs become a donation game. Everything else is rung 1, including the control.

- **Change:** T = b, R = b − c, P = 0, S = −c with b = 1.5, c = 0.5, so T/R/P/S = 1.5/1.0/0.0/−0.5. Only
  `temptation_payoff` changes (1.7 → 1.5). WSLS's aspiration stays at 1.0, so WSLS still stays after R and T and
  shifts after P and S.
- **Arms:** all three use the donation payoffs.
  - Test: `DirectReciprocityWellMixedAsyncModel` unchanged, rung-0 settings plus `temptation_payoff` = 1.5.
  - Shuffled-memory control: rung 1's `ShuffledMemoryAsyncModel`, unchanged, with the same configuration.
  - p0 (reported, no bar): the test arm with `partner_persistence_probability` = 0.
- **Theory screen (done 2026-12-01, `rung2_donation/THEORY_SCREEN_RUNG2.md`):** rung 1's recursion with the new
  payoffs. Test arm met (ALLD 0.000), p0 met in both variants, shuffled not met (ALLD 0.916 at step 5,000,
  against 0.936 in rung 1). Lower T weakens ALLD in every arm, so the control collapses a little more slowly.
  Cooperation still falls below 0.60 by about step 50.
- **Test:** seeds 200-299 (fresh), paired across arms; 5,000 steps; endpoints as rung 0 (final history entry:
  cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25). **Met if** the test arm meets all endpoints in
  ≥ 80/100 runs and the shuffled control in ≤ 20/100.
- **Implementation:**
  - A runner `rung2_donation/run.py` owns its scenarios, dispatch, seeds (200-299) and output
    (`rung2_donation/data/rung2_replicates.csv`). It builds the donation configuration for all three arms,
    including the shuffled control: the rung-0 scenario updates plus `temptation_payoff` = 1.5 (p0 also sets
    persistence 0).
  - The test and p0 arms go through the existing `_run_one`. The control uses rung 1's `ShuffledMemoryAsyncModel`
    unchanged. Rung 1's model and runner are not modified, and no rung-1 module global is changed at run time.
  - A test checks that, for each arm and the same seed, the model configuration differs from rung 1's
    corresponding arm only in `temptation_payoff`. The check that blocks a run with uncommitted changes is as
    in rung 1.
  - The screen's r = 0 variant is a theory sensitivity calculation, not a fourth simulation arm.

## Rung 3: one-way, alternating acts (pre-registration)

**Status: agreed with the user 2026-12-01, before any rung-3 model code was written.** **Met** (`RESULTS.md`).

**What it is:** each pair interaction becomes a sequence of one-way donor acts, taken in turn. Payoffs stay as
in rung 2 (b = 1.5, c = 0.5); everything else is rung 2, including the control.

- **Change (the turn structure):**
  - Each step, a pair plays 6 turns. The first donor is drawn per pair per step by a fair coin (main random
    stream). The two then alternate, so each is donor 3 times, as many acts as in rungs 0-2.
  - The donor gives (it pays c, the recipient gets b) or not; the recipient does nothing.
  - All pairs play turn 1, then turn 2, and so on. An act is visible to the partner from the next turn on.
  - Alternation holds within a step, not across steps. A kept pair draws a new coin each step, so the last donor
    of one step donates first in the next step with probability 1/2. At a step boundary, a donor reads the
    partner's most recent act, from the previous step or, for a former partner, from earlier.
- **Records and rules:**
  - Memory is `last_action[i, j]` = i's last act as donor toward j (default C). Records of former partners are
    kept until replacement and reset on replacement, as in rungs 0-2.
  - TFT gives if the partner's last act toward it was C. GTFT gives in that case, and otherwise with probability
    0.25.
  - WSLS judges its latest donor-recipient cycle with this partner: b × [partner's last act toward me was C] −
    c × [my last act toward the partner was C], against the aspiration b − c = 1.0. It repeats its last act
    after (C, C) and (D, C), and switches after (C, D) and (D, D). `last_payoff` is no longer read.
    The "cycle" is computed from the two latest records only. It need not be a newly completed cycle, so the
    same receipt can enter successive WSLS decisions. No cycle-completion bookkeeping is added.
  - ALLC and ALLD as before. No action errors (rung 4).
- **Payoff and selection:** an individual's step payoff is the sum over its turns as donor (−c per give) and as
  recipient (+b per receipt). Parent choice, replacement and memory reset are the rung-0 async Moran rules.
- **Endpoint measure:** cooperation = share of donor acts in the step that give.
- **Arms:**
  - Test: the alternating model, rung-2 settings otherwise (N = 200, persistence 0.9, temperature 1.0,
    5,000 steps, start ALLD 0.05, TFT 0.32, GTFT 0.36, WSLS 0.27).
  - Shuffled-memory control: rung 1's redirect, applied to the alternating model. When a reciprocal donor i reads
    its record of partner j and has met someone other than j, it reads a random other met partner x: TFT/GTFT
    read `last_action[x, i]`, WSLS reads `last_action[i, x]` and `last_action[x, i]`. Otherwise it uses the
    default (C, C). `met` is set when a pair plays a turn and is visible from the next turn. It is cleared when
    memory is reset. Every read is a fresh draw from the stream `default_rng([seed, 1])`.
  - p0 (reported, no bar): the test arm with `partner_persistence_probability` = 0.
- **Theory screen (done 2026-12-01, `rung3_alternating/THEORY_SCREEN_RUNG3.md`):**
  - Test arm met (ALLD 0.000), and p0 met in both variants.
  - Alternation weakens ALLD further: against a fresh TFT it earns 0.75 per step instead of 1.5, because TFT
    sees the defection at once whenever ALLD moves first.
  - The shuffled arm is computed as in rung 2 (ALLD 0.916, not met). The screen does not capture what
    alternation changes in the control.
- **Test:** seeds 300-399 (fresh), paired across arms; endpoints as rung 0 (final history entry: cooperation
  ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25). **Met if** the test arm meets all endpoints in ≥ 80/100 runs and the
  shuffled control in ≤ 20/100.
- **Implementation:**
  - A new class `AlternatingAsyncModel` subclasses `DirectReciprocityWellMixedAsyncModel`. It overrides only
    the pair game (turns) and the action rule (WSLS cycle). Pairing, replacement and memory reset are inherited
    unchanged.
  - The control `ShuffledAlternatingAsyncModel` subclasses it and adds `met`, the redirect and the shuffle
    stream, as in rung 1.
  - The runner owns its scenarios, seeds and output, validates every row as rung 2 does, and blocks a run with
    uncommitted changes.
  - Tests before the run (all on unregistered seeds):
    - the fresh-pair step payoffs of the theory table with the coin forced either way, and the full enumerated
      distributions (end records, payoffs, gives) for all four start records, including WSLS's four
      stay/switch cases;
    - GTFT's forgiveness branch with controlled draws (end records, cooperation counts, payoffs);
    - accounting: 3 donor turns per individual, 6 acts per pair, costs and receipts both added, and a
      cooperation denominator equal to the number of donor acts;
    - from the default records and without errors, a population of reciprocators only earns 3.0 per step;
    - turn timing (only the donor's record changes; an act is visible from the next turn), and records carried
      across two steps with the first donor kept and reversed;
    - leaving a partner, meeting another, and returning recovers the former partner's records;
    - the coin is drawn once per pair per step, kept pairs included, from the main stream;
    - control: fallback to the default, exclusion of the current partner, a fresh source draw per decision,
      both WSLS cells from the same source, shuffle draws leaving the main stream untouched, and `met` across the
      three replacement branches;
    - setting the redirect to the true partner reproduces the test model step for step;
    - runner: missing or duplicate rows, invalid values or flags, and the pass-rule boundaries.

## Rung 4: failed help (pre-registration)

**Status: agreed with the user 2026-12-01, before any rung-4 model code was written.** **Met** (`RESULTS.md`).

**What it is:** an intended give sometimes fails. Everything else is rung 3, including the control.

- **Change:** when a donor intends to give (C), the give fails with probability e = 0.05 and is executed as D.
  The donor pays nothing and the recipient gets nothing. An intended D is never turned into a give (C → D only).
  This applies to every donor that intends C (ALLC, and reciprocators following their rule or the default).
- **Records:** `last_action` stores the executed act. Partners, and the donor's own WSLS record, cannot tell a
  failed give from a defection.
- **Draws:** a failure draw is made from the main stream only when e > 0 and the intended act is C, once per
  intended give, right after the decision. So at e = 0.05 there is exactly one draw per intended give, and at
  e = 0 the main stream is used as in rung 3. The existing `action_error_probability` (C ↔ D flips) must be 0;
  the model refuses to start otherwise.
- **Endpoint measure:** cooperation = share of donor acts in the step that execute a give. Its expected value
  is at most 0.95, but a single step can be higher, up to 1.0. It is read from the final history entry as
  before. Endpoints and thresholds are unchanged (cooperation ≥ 0.60, reciprocal ≥ 0.50,
  ALLD ≤ 0.25).
- **Arms:**
  - Test: rung 3's alternating model with failures.
  - Shuffled-memory control: rung 3's control with failures. The redirect decides the intended act, and the
    failure applies to it as in the test arm.
  - p0 (reported, no bar): the test arm with `partner_persistence_probability` = 0.
- **Also reported:** final strategy shares (TFT, GTFT, WSLS) per arm, from the same final history entry as the
  endpoints, because the screen predicts a shift toward GTFT. The runner checks that they add up to the
  reciprocal share.
- **Theory screen (done 2026-12-01, `rung4_failed_help/THEORY_SCREEN_RUNG4.md`):**
  - Test arm met (ALLD 0.000, cooperation 0.83 at step 5,000), p0 met, shuffled not met (ALLD 0.897).
  - Failures lock TFT-TFT pairs into mutual defection and push WSLS-WSLS pairs into a defection-heavy cycle,
    while GTFT forgives. GTFT is predicted to rise from 0.36 to 0.85.
  - With stationary pair ages imposed from step 0, the screen's test-arm cooperation starts at 0.68, near the
    endpoint. From fresh default records, the expected first-step cooperation is 0.81. The predicted final
    margin (0.83) grows as GTFT spreads. The screen does not show whether that spread is needed to pass.
- **Test:** seeds 400-499 (fresh), paired across arms, 5,000 steps. **Met if** the test arm meets all endpoints
  in ≥ 80/100 runs and the shuffled control in ≤ 20/100. If the test arm fails, the attempt rule applies (at
  most 2 attempts per rung, each with its own pre-registration).
- **Implementation:**
  - A mixin applies the failure to the action returned by the existing `_choose_action`. It comes first in the
    inheritance order, calls `super()._choose_action` once and applies the failure once to its return value.
    So it wraps the redirect, the default, WSLS and the unconditional strategies alike. It is combined with
    rung 3's `AlternatingAsyncModel` (test, p0) and `ShuffledAlternatingAsyncModel` (control). Neither rung-3
    class is modified; rung 3's turn loop records and pays the executed act.
  - The runner is as rung 3's, with its own seeds, output and validation, plus the strategy shares.
  - Tests (unregistered seeds):
    - with e = 0 the rung-4 classes reproduce the rung-3 classes step for step, random streams included;
    - with e = 1 no give is ever executed;
    - a failure draw happens only after an intended C, once per intended give, and ALLD uses no failure draws;
    - a failure makes the payoffs and the record those of a D;
    - the failure rate over many intended gives is close to e;
    - a TFT-TFT pair stays in DD after a failure; WSLS after its own failed give (record (D, C)) stays at D;
    - the control applies the failure once per decision on both the redirected and the default path;
    - with scripted failure draws, the full probability-weighted pair distributions (end records, payoffs,
      gives) match the screen's enumeration;
    - the runner: validation as in rung 3, and strategy shares from the final history entry that add up to the
      reciprocal share.

## Rung 5: mutation (pre-registration)

**Status: drafted 2026-12-01, revised the same day after a Codex review (gpt-6.1-sol, medium), and agreed with the user 2026-12-01, before any rung-5 runner code was written.** **Met** (`RESULTS.md`).

**What it is:** offspring sometimes mutate to another strategy, so ALLC (and ALLD) keep arriving. Everything
else is rung 4, including the control.

- **Change:** `mutation_rate` = **0.01** (rungs 0-4: 0). This uses the base model's existing rule: with
  probability μ the offspring takes a uniformly random strategy other than its parent's (offset 1-4 on the
  strategy index). A mutated offspring counts as a new individual, so its memory is reset (and, in the control,
  its `met` row and column cleared), even when parent and death site coincide.
- **Amendment of the plan table:** the plan named μ = 0.001. The screen shows that this gives about 5 mutants in a
  5,000-step run and changes the predicted end state by at most 0.02 from rung 4, so it gives limited mutation
  exposure over this horizon. μ = 0.01 (the base config's default) gives about 50 mutants, about 12 of them ALLC
  and 12 ALLD. The value was chosen after seeing the screen.
- **Draws:** the base model draws the mutation coin from the main stream at every replacement, also at μ = 0, and
  one extra integer only after a mutation. So with μ = 0 the rung-5 runner reproduces rung 4 exactly.
- **Start:** as in rungs 0-4 (ALLD 0.05, ALLC 0, TFT 0.32, GTFT 0.36, WSLS 0.27). ALLC enters only by mutation.
- **Arms:**
  - Test: rung 4's `FailedHelpAsyncModel` with μ = 0.01.
  - Shuffled-memory control: rung 4's `ShuffledFailedHelpAsyncModel` with μ = 0.01.
  - p0 (reported, no bar): the test arm with `partner_persistence_probability` = 0.
- **Endpoints and pass rule:** unchanged (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25, from the final
  history entry). ALLC counts toward neither the reciprocal nor the ALLD share; its gives count toward
  cooperation.
- **Also reported (no bar, exploratory):**
  - final ALLC, TFT, GTFT and WSLS shares, from the same final history entry;
  - the maximum ALLC and ALLD shares over the run, taken over all 5,000 history entries (one per step, recorded
    before that step's replacement) **plus** the population after the last replacement;
  - per arm, the number of runs in which ALLC ever reached 0.15. This is a fixed reporting threshold near the
    screen's "door" (0.14 at one mix), not a prediction;
  - for those runs, the first step at which ALLC reached 0.15 and the maximum ALLD share from then on.
- **Validation (otherwise no verdict):** as in rung 4 (every registered arm and seed once, integer seeds, finite
  endpoints and shares in [0, 1], success flags consistent with the endpoints), plus:
  - each row records its `mutation_rate`, `failed_help_probability`, `partner_persistence_probability` and step
    count, and they must equal the registered values for its arm;
  - the history has exactly 5,000 entries;
  - ALLC + ALLD + the reciprocal share = 1, and TFT + GTFT + WSLS = the reciprocal share;
  - the maxima are finite, in [0, 1] and at least the final shares; the crossing flag agrees with the ALLC
    maximum; a first-crossing step is present exactly when the flag is set.
- **Theory screen (done 2026-12-01, `rung5_mutation/THEORY_SCREEN_RUNG5.md`):**
  - Test arm met at step 5,000 (ALLC 0.042, ALLD 0.007, GTFT 0.69, cooperation 0.82), p0 met, shuffled not met
    (ALLD 0.87).
  - At the probe mix, ALLC is weakly favoured over GTFT under failed help (E[exp] 16.35 against 16.15), because
    it never answers a failure with D. This is a local result.
  - At the test arm's end mix, a single ALLD out-earns the population mean once ALLC exceeds about 0.14. In the
    recursion, ALLC settles at 0.03-0.05, also over 100,000 steps.
  - The screen has no drift, so it cannot say how often ALLC drifts past 0.15 in a run of N = 200, or what
    follows. The simulation reports this but does not settle it: one crossing count and maximum per run are
    descriptive only.
- **Test:** seeds 500-599 (fresh), paired across arms, 5,000 steps. **Met if** the test arm meets all endpoints
  in ≥ 80/100 runs and the shuffled control in ≤ 20/100. If the test arm fails, the attempt rule applies (at most
  2 attempts per rung, each with its own pre-registration).
- **Implementation:** no new model class. The runner uses rung 4's classes with `mutation_rate` set in its arm
  configuration, its own seeds, output and validation, and the extra reported fields. Realized mutations are not
  counted in the registered run; the rule is checked by the tests.
  - Tests (unregistered seeds):
    - with μ = 0 the rung-5 runner reproduces rung 4's rows for the same seed and arm;
    - with μ = 0.01 the realized mutation rate over many replacements is close to μ, and **for each parent
      strategy** the four other strategies are equally likely targets and the parent's own never is;
    - a mutant offspring placed on its parent's own site gets reset memory (and cleared `met` in the control);
    - the maxima include the population after the last replacement (a crossing caused only by the last
      replacement is counted);
    - the first-crossing step and the later ALLD maximum are computed correctly on a scripted history;
    - the validator rejects a wrong `mutation_rate`, a wrong step count, a short history, shares that do not add
      up, a maximum below the final share and a crossing flag that contradicts the maximum.

## Rung 6a: larger population (pre-registration)

**Status: drafted 2026-12-01, revised the same day after a Codex review (gpt-6.1-sol, medium), and agreed with
the user 2026-12-01, before any rung-6a runner code was written.** **Met** (`RESULTS.md`).

**What it is:** the rung-5 model with ten times as many individuals, run for the same number of population
turnovers. Everything else is rung 5, including the control.

- **Change:** `n_sites` = **2,000** (rungs 0-5: 200) and **50,000 steps** (rungs 0-5: 5,000). Both are 25
  turnovers (one turnover = N one-birth/one-death steps), as the plan's horizon rule requires from rung 6 on.
- **Unchanged:** all rung-5 settings, including μ = 0.01 per birth (500 expected mutants per run, 20 per
  turnover), failed help e = 0.05, partner persistence 0.9 (p0 arm: 0), selection temperature 1, and the
  starting probabilities (ALLD 0.05, ALLC 0, TFT 0.32, GTFT 0.36, WSLS 0.27).
- **Arms:**
  - Test: rung 4's `FailedHelpAsyncModel` with the rung-5 configuration and the two changes above.
  - Shuffled-memory control: rung 4's `ShuffledFailedHelpAsyncModel`, likewise.
  - p0 (reported, no bar): the test arm with `partner_persistence_probability` = 0.
- **Endpoints and pass rule:** unchanged (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25, from the final
  history entry, here entry 50,000). Met if the test arm meets all endpoints in ≥ 80/100 runs and the shuffled
  control in ≤ 20/100.
- **Also reported (no bar, exploratory):** as in rung 5. Final ALLC, TFT, GTFT and WSLS shares; maximum ALLC and
  ALLD shares over all 50,000 history entries plus the population after the last replacement; the number of runs
  in which ALLC ever reached 0.15 (300 individuals), and in those runs the first step it did and the maximum ALLD
  share from then on.
- **Frozen configuration:** the runner holds the full scientific configuration of each arm as a literal: rung 5's
  effective configuration at `2da56e1` (payoffs, turns, failure and mutation rates, persistence, selection
  temperature, starting probabilities, memory settings and the rest of the model keys) with only `n_sites` and
  the step count changed. Only `random_seed` and the logging keys are left out. Before any run, each arm's
  effective configuration must equal its literal, and the arm's model class must be the registered one;
  otherwise the runner stops without a verdict.
- **Validation (otherwise no verdict):** as in rung 5, plus: each row records `n_sites` (integer), the step count,
  the model class name and a fingerprint of its effective configuration, and they must equal the registered
  values for its arm; the history must have exactly 50,000 entries.
- **Theory screen (done 2026-12-01, `rung6a_large_population/THEORY_SCREEN_RUNG6A.md`):**
  - Test arm met after 25 turnovers, practically unchanged from N = 200 (ALLC 0.043, ALLD 0.007, GTFT 0.70,
    cooperation 0.82). p0 met. Shuffled not met (cooperation 0.012).
  - The control collapses more slowly in turnovers than at N = 200 (ALLD 0.73 against 0.87) and keeps more
    TFT (0.26), but misses the cooperation endpoint by as much.
  - What N should change is drift (smaller share fluctuations, fewer ALLC crossings of 0.15), which the
    screen cannot show. A larger N also gives each individual ten times as many interaction steps per lifetime,
    so the rung tests population scaling under the existing update schedule, not drift alone.
- **Test:** seeds 600-699 (fresh), paired across arms. If the test arm fails, the attempt rule applies (at most 2
  attempts per rung, each with its own pre-registration).
- **Cost:** measured at N = 2,000 (2026-12-01, 100 steps from the start): about 6.5 ms per step in the test and
  p0 arms and 24 ms in the control, so about 5 and 20 minutes per run and about 3 hours for the 300 runs on 16
  processes. The run goes in the background. The N × N records take about 36 MB per process (44 MB in the
  control), plus the 50,000-entry history.
- **Implementation:** no new model class. The runner is a copy of rung 5's runner with its own constants (N,
  steps, seeds, output), the frozen configuration and the extended validation. It does not call rung 5's runner
  functions, whose step defaults and globals are rung 5's.
  - Tests (unregistered seeds):
    - the frozen literal equals rung 5's effective configuration at `2da56e1` (read from git at that commit) in
      every key except `n_sites` and the step count;
    - the production path, with an instrumented stand-in model: every (arm, seed 600-699) task goes through the
      worker function to the right class with N = 2,000, exactly 50,000 steps and integer metadata, and its rows
      pass validation and reach a verdict;
    - with `n_sites` = 200 and rung 5's step count the rung-6a runner reproduces rung 5's rows for the same seed
      and arm (on shortened runs);
    - a short run at N = 2,000 in each arm runs, is deterministic, and has the expected history length and
      share sums;
    - the validator rejects a wrong `n_sites` (also as a float), a wrong step count, a short history, a wrong model
      class, a wrong configuration fingerprint (for example selection temperature 100), and the rung-5
      rejection cases at the new values;
    - the pre-run check stops on an effective configuration that differs from the literal.

## Rung 6b: bounded memory (pre-registration)

**Status: drafted 2026-12-01, revised the same day after a Codex review (gpt-6.1-sol, medium), and agreed with
the user 2026-12-01, before any rung-6b model or runner code was written.** **Met** (`RESULTS.md`).

**What it is:** the rung-6a model in which each individual keeps records of at most **M = 5** partners and forgets
the one it met least recently when a new partner would exceed that. Everything else is rung 6a, including the
control.

- **Records are kept by each individual separately.** In rungs 1-6a both members of a pair read one shared pair
  of cells (`last_action[i, j]`, `last_action[j, i]`). With full memory the two members' views are always the
  same, so this is only a change of storage; it matters once one member forgets the other. Individual i holds,
  for each partner j in its memory, i's own last act as donor toward j and j's last act as donor toward i. TFT and
  GTFT read the second; WSLS reads both (rung 3's rule). A partner not in memory is read as the default (both acts
  C), as a stranger is now.
- **Memory rule** (it uses no random numbers):
  - At the start of each step, after pairing and before the first turn, each individual puts its current partner
    into memory if it is not there, and marks every current partner as met at this step.
  - If that makes the memory hold more than M partners, the one with the oldest last-met step is removed. The
    current partner is never removed. (Each individual has one partner per step, so there are no ties.)
  - A removed partner's record is deleted (only from the forgetting individual's memory; the other keeps its own).
    If they meet again, they start from the default for the forgetting side.
  - An act is written to the donor's record of the recipient and the recipient's record of the donor, and is
    visible from the next turn, as now. Both are in each other's memory during the step.
  - When a replacement changes an individual (rung 5's rule: a different parent or a mutation, including a mutant
    on its parent's own site), the new individual's memory is empty and every other individual's record of that
    site is deleted, freeing its slot. An unmutated offspring on its parent's own site keeps the memory, as now.
  - **Random-number order is unchanged:** pairing, first-donor coins, GTFT forgiveness, failed help, parent
    choice, death site and mutation draw from the main stream in the same order as in rung 6a, and the control's
    redirect draws from its own stream (as in rung 1), choosing among the candidates in ascending site order.
    With M = N − 1 no record is ever removed, so the model must reproduce rung 6a's runs exactly.
- **Shuffled-memory control:** as in rungs 1-6a, but the pool a read is redirected to is the actor's
  **remembered** partners other than the current one (at most M − 1 = 4), instead of everyone it has met. It
  reads its own record of that partner (after the per-individual split). With no other remembered partner it uses
  the default. This needs M ≥ 2 (the model refuses M < 2).
- **Unchanged:** all rung-6a settings (N = 2,000, 50,000 steps = 25 turnovers, μ = 0.01, failed help e = 0.05,
  persistence 0.9, p0 arm 0, selection temperature 1, starting probabilities ALLD 0.05, ALLC 0, TFT 0.32,
  GTFT 0.36, WSLS 0.27).
- **Arms:**
  - Test: the new bounded-memory model (a subclass of rung 4's `FailedHelpAsyncModel`).
  - Shuffled-memory control: its shuffled version (a subclass of rung 4's `ShuffledFailedHelpAsyncModel`).
  - p0 (reported, no bar): the test arm with `partner_persistence_probability` = 0.
- **Endpoints and pass rule:** unchanged (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25, from history entry
  50,000). Met if the test arm meets all endpoints in ≥ 80/100 runs and the shuffled control in ≤ 20/100.
- **Also reported (no bar, exploratory):**
  - as in rung 6a: final shares, maxima, ALLC crossings of 0.15 with the first step and the later ALLD maximum;
  - re-meetings: among newly formed pairs (drawn from the freed pool, including two former partners drawn
    together again), the counts in which both, exactly one, or neither member already remembered the other,
    checked **before** the step's insertions and removals; and, separately, the count of immediate re-pairings
    (the same two as in the previous step). Shares are these counts over the number of newly formed pairs
    (recorded as integers; empty if that number is 0);
  - memory: the mean number of remembered partners per individual at the end, removals by eviction per individual
    per step, and deletions by replacement per individual per step (counted separately);
  - the control's share of reads that took the default.
- **Frozen configuration:** rung 6a's literal with one added key, `memory_capacity` = 5, and the checks of rung 6a
  (effective configuration equals the literal, registered model class, configuration fingerprint per row).
- **Validation (otherwise no verdict):** as in rung 6a, with the new classes and fingerprints, plus:
  `memory_capacity` equals 5 in every row; the re-meeting counts are non-negative integers that add up to the
  number of newly formed pairs; the end memory occupancy is between 0 and M.
- **Theory screen (done 2026-12-01, `rung6b_bounded_memory/THEORY_SCREEN_RUNG6B.md`):**
  - Bounded memory enters the recursion only through re-meetings (r) and the control's naive share (ν). With
    M = 5, r ≈ 0.007 in the test arm (mostly the partner just left, drawn again from the freed pool) and 0.0025
    in p0 (full memory: about 0.048 and 0.333). ν is taken as with full memory for M ≥ 2 (an approximation).
  - Test arm met, the same as in rung 6a's screen to three decimals (ALLC 0.043, ALLD 0.007, GTFT 0.70,
    cooperation 0.82). p0 met (cooperation 0.87 against 0.85 with full memory). Shuffled not met, as in rung 6a.
  - The screen cannot see the control's small redirect pool (at most 4 recent records, so reads are correlated)
    or one-sided forgetting after a re-meeting. It predicts no change. The rung tests partner-specific reads
    against redirected reads within a bounded personal memory, and adds the per-individual records that later
    rungs need. It does not show that the current partner's record alone would suffice (M = 5 keeps a few former
    partners).
- **Test:** seeds 700-799 (fresh), paired across arms. If the test arm fails, the attempt rule applies (at most 2
  attempts per rung, each with its own pre-registration).
- **Cost:** measured 2026-12-01 after the code was written (100 steps at N = 2,000 from the start, while the
  machine was also running other jobs, load about 29): about 13 ms per step in the test arm, 21 ms in the control
  and 16 ms in p0, so about 11, 17 and 13 minutes per run and about 4 hours for the 300 runs on 16 processes. The
  per-individual records add two N × N small-integer matrices and an N × N last-met matrix (about 40 MB per
  process). The run goes in the background.
- **Implementation tests** (unregistered seeds, before the run):
  - with M = N − 1 (no removal possible) the new classes reproduce rung 6a's scientific output exactly for the
    same seed and arm: the full history, the final strategies and records, and the states of both random streams
    (test, shuffled, p0; N = 200, shortened runs; class and configuration metadata differ by design);
  - no individual ever remembers more than M partners; the current partner is never removed; the least recently
    met partner is the one removed;
  - after i forgets j, i reads j as the default while j still reads its record of i, and an act after a
    re-meeting updates both records correctly (scripted);
  - an unmutated offspring on its parent's own site keeps its memory;
  - the re-meeting counts on a scripted pairing sequence (both, one, neither, immediate re-pairing);
  - a replacement empties the new individual's memory and deletes every record of it, also when a mutant takes its
    parent's own site;
  - the control redirects only to remembered partners other than the current one, takes the default when there
    are none, picks candidates in ascending site order, and refuses M < 2 or a non-integer M;
  - the runner checks of rung 6a (frozen literal against rung 6a's at `0caca56` plus `memory_capacity`, production
    path with a stand-in model, validator rejections, pre-run stop on a changed configuration).

## Rung 7a: an energy store (pre-registration)

**Status: drafted 2026-12-02 at the user's request, revised the same day after a Codex review (gpt-6.1-sol,
medium), and agreed by the user on 2026-12-02. Model, runner and tests written and reviewed by Codex the same
day.** **Met** (`RESULTS.md`).

**What it is:** the rung-6b model in which reproduction depends on an energy store instead of the current step's
payoff. Everything else is rung 6b, including bounded memory (M = 5) and the control.

- **The store.** Each individual has a store S (a real number, possibly negative). After the step's turns, every
  individual's store is updated as

  S ← (1 − δ) S + y + π,

  - y = 1, the baseline income per step (a new configuration key, `baseline_income`; it takes the value of rung
    6b's `base_fitness`, which the rung-7a model no longer reads; *clarification after agreement, 2026-12-02,
    Codex code review:* the inherited constructor still reads the key once, to fill a field that the rung-7a
    constructor overwrites before the first step, so it has no effect);
  - π, the step's gift balance: −c for each of the individual's own executed gives and +b for each gift it
    received (b = 1.5, c = 0.5; the step payoff of rungs 3-6b). The gift is still an explicit conversion (b > c),
    to be removed at rung 9b;
  - δ = **0.01**, the share of the store lost per step (a new key, `store_leak`).

  The update is computed as ((1 − δ) S + y) + π, so that with δ = 1 the store equals rung 6b's fitness
  `base_fitness + payoff` to the last bit.
- **Reproduction.** The parent is drawn with probability proportional to exp(δ S / T), T = 1 (rung 6b's centered
  softmax helper, same temperature, same draw). δ S is an exponentially weighted average of recent income y + π (weight δ on the
  latest step, so about the last 100 steps at δ = 0.01); at a constant income it settles at y + π, the scale of
  rung 6b's fitness. **With δ = 1 the model is rung 6b exactly.** The death site is drawn uniformly, as now; the
  store does not affect survival.
- **New individuals.** A replacement that changes the individual (rung 5's rule: a different parent or a mutation)
  sets the new individual's store to y / δ (= 100), the store of an individual whose gift balance has been zero.
  It does not depend on the parent's store, and the parent loses nothing (births that cost energy are rung 7b). An
  unmutated offspring on its parent's own site keeps the store, as it keeps the memory. At step 0 every store is
  y / δ.
- **Order within a step:** pairing and memory insertion (rung 6b), the 6 turns, the store update for every
  individual, the parent and death draws from the updated stores, the replacement (memory and store reset if the
  individual changed). **Random-number order is unchanged** (the store uses no random numbers), so with δ = 1
  the model must reproduce rung 6b's runs exactly.
- **Shuffled-memory control:** rung 6b's control with the same store. The store only changes who reproduces; it
  does not change how records are read or redirected.
- **Unchanged:** all rung-6b settings (N = 2,000, 50,000 steps = 25 turnovers, M = 5 with least-recently-met
  removal, μ = 0.01, failed help e = 0.05, persistence 0.9, p0 arm 0, selection temperature 1, starting
  probabilities ALLD 0.05, ALLC 0, TFT 0.32, GTFT 0.36, WSLS 0.27).
- **Arms:**
  - Test: the new energy-store model (a subclass of rung 6b's `BoundedMemoryFailedHelpAsyncModel`).
  - Shuffled-memory control: its shuffled version (a subclass of rung 6b's `BoundedShuffledFailedHelpAsyncModel`).
  - p0 (reported, no bar): the test arm with `partner_persistence_probability` = 0.
- **Endpoints and pass rule:** unchanged (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25, from history entry
  50,000). Met if the test arm meets all endpoints in ≥ 80/100 runs and the shuffled control in ≤ 20/100.
- **Also reported (no bar, exploratory):**
  - as in rung 6b: final shares, maxima, ALLC crossings of 0.15 with the first step and the later ALLD maximum,
    and the memory diagnostics;
  - the store at the end of the run (after the last step's replacement), per strategy: the count, the mean and
    the across-individual variance of δ S (the average recent income) (empty when the strategy has no
    individuals); and the mean and variance of the last step's gift balance π grouped by the strategy of the
    individual that earned it, taken before the last replacement (its own counts; empty when zero); over everyone: the minimum and maximum of
    δ S and the share of individuals with a negative store (stores are not clipped);
  - the adjustment period: an individual's age is the number of store updates it has completed, counted from the
    last replacement that changed it (founders from step 0), taken at each parent draw after the step's update.
    Over the run: the share of parent draws that went to an individual of age below 230 (ln 10 / δ, the age at
    which a constant income has completed 90% of the adjustment from y to y + π), and the share of the population
    of age below 230, averaged over the same draws.
- **Frozen configuration:** rung 6b's literal with two added keys, `baseline_income` = 1.0 and `store_leak` =
  0.01, and the checks of rung 6b (effective configuration equals the literal, registered model class,
  configuration fingerprint per row).
- **Validation (otherwise no verdict):** as in rung 6b, with the new classes and fingerprints, plus:
  `store_leak` equals 0.01 and `baseline_income` 1.0 in every row; per-strategy counts are non-negative integers
  that add up to N, and their store fields are finite when the count is positive and empty when it is zero; the
  overall store minimum ≤ maximum, both finite; the share of negative stores and the two adjustment-period shares
  are in the unit interval.
- **Theory screen (done 2026-12-02, `rung7a_energy_store/THEORY_SCREEN_RUNG7A.md`):**
  - δ = 1 is rung 6b's screen. For δ < 1 the screen uses a current-mix, age-averaged approximation: the store
    holds the type's mean income against the current mix, without fluctuation or lag, adjusted over the
    individual's age, with the population's age distribution for every type. It is not an estimate at a given δ.
  - In that approximation the test arm is met with fewer defectors and more GTFT than in rung 6b (ALLD 0.004 against
    0.007, GTFT 0.85 against 0.70, cooperation 0.83 against 0.82); p0 is met; the control is not met (ALLD 0.76
    against 0.73). δ = 0.1 and 0.01 give the same shares to within 0.004.
  - The reason in the calculation: per-step softmax gives a type the weight E[exp(y + π)], which exceeds
    exp(y + mean) by a factor that depends on the spread and shape of its income; at rung 6b's predicted end mix
    the factor is largest for ALLD (2.6) and smallest for GTFT (1.3), and the approximation removes it. How much
    of it a store with δ = 0.01 actually removes is not computed.
  - δ = 0.01 is proposed: the store spans about ten partnerships, so the limit is a closer approximation than at
    δ = 0.1, and it is short against a lifetime (about 2,000 steps; about 11% of individuals have completed less
    than 90% of their store's adjustment, which takes 230 updates).
  - The screen cannot see the remaining variance of a 100-step average or its correlation with the current
    partner. The rung tests whether the contrast survives when reproduction depends on an accumulated store,
    with a lag and an adjustment period, instead of the current step's payoff. Births do not yet cost energy and
    energy does not yet affect survival.
- **Test:** seeds 800-899 (fresh), paired across arms. If the test arm fails, the attempt rule applies (at most 2
  attempts per rung, each with its own pre-registration).
- **Omission noted after the run (2026-12-02, Codex review of the rung-7b draft):** the ladder's definition
  (condition 1) asks every rung from 7a on to report the donor's energy given and its effect on survival and
  births, and to run an unconditional-sharing arm. This pre-registration registered neither. Rung 7a's result
  stands as registered; both are added from rung 7b on.
- **Cost:** about that of rung 6b (one vector update per step); rung 6b took 320 minutes on 16 processes under
  load. Measured 2026-12-02 (2,000 steps per arm, seed 9810, against rung 6b on the same seed): test 1.01 and p0
  0.98 times rung 6b's time (the shuffled arm's 0.64 was disturbed by another process starting); expected about
  4-5 hours for the 300 runs on 16 processes.
- **Implementation tests** (unregistered seeds, before the run):
  - with δ = 1 the new classes reproduce rung 6b's scientific output exactly for the same seed and arm: the full
    history, the final strategies, records and memory, and the states of both random streams (test, shuffled,
    p0; N = 200, shortened runs; class and configuration metadata differ by design);
  - the store update on a scripted step (gives, receipts, failed gives counted as no give, the leak, the income),
    and over many steps: a constant income x drives δ S to y + x geometrically at rate 1 − δ, and negative
    stores are kept (no clipping);
  - the parent draw uses the existing centered softmax of δ S / T (checked against a direct computation of the
    probabilities);
  - the age counter: zero after a replacement that changes the individual, kept through an unmutated
    self-replacement, and read after the step's store update at the parent draw; the adjustment-period shares and
    the per-strategy diagnostics on scripted states (denominators, empty strategies);
  - a replacement that changes the individual (a different parent, or a mutant on its parent's own site) sets the
    store to y / δ; an unmutated offspring on its parent's own site keeps it; other stores are untouched;
  - changing `base_fitness` does not change a run; the model refuses δ outside (0, 1] and a non-finite δ or y;
  - the runner checks of rung 6b (frozen literal against rung 6b's at `2585b30` plus the two keys, production
    path with a stand-in model, validator rejections, pre-run stop on a changed configuration).

## Rung 7b: births that need energy (pre-registration)

**Status: drafted 2026-12-02 at the user's request, revised the same day after a Codex review (gpt-6.1-sol,
medium), and agreed by the user on 2026-12-02 as drafted (unconditional arm with mutation among all five
strategies). Model, runner and tests written and reviewed by Codex the same day.** **Met** 2026-12-02: test
100/100, shuffled control 0/100 (`RESULTS.md`).

**What it is:** the rung-7a model in which a birth costs the parent energy and only an individual that can pay
can become a parent. Everything else is rung 7a (energy store with δ = 0.01, y = 1; bounded memory M = 5; the
control).

- **The cost.** A birth is a replacement that changes the individual (rung 5's rule: a different parent, or a
  mutant on its parent's own site). At every birth the parent pays κ = **100** (a new configuration key,
  `birth_cost`): S_parent ← S_parent − κ, applied after the parent and death draws and before the death site is
  overwritten. κ = y / δ, the newborn's starting store (unchanged from rung 7a). In δ S units the cost is δκ =
  y = 1. Energy accounting per case:
  - a funded birth to another site: the newborn's 100 comes out of the parent; the dead individual's store is lost
    (as in rung 7a);
  - a funded mutant on its parent's own site: the parent pays 100 and is replaced in the same step, so its
    remaining store S − 100 is lost and the newborn starts at 100 (the total changes by 100 − S);
  - an unfunded birth (below): the newborn's 100 is not paid by anyone, as in rung 7a. An unmutated offspring on its parent's
  own site is not a birth (the individual continues, as in rung 7a): no cost, store and age kept.
- **Eligibility.** At the parent draw (after the step's store update), only individuals with S ≥ κ are
  **eligible**. The parent is drawn with probability proportional to exp(δ S / T) among the eligible (the centered
  softmax over the eligible individuals' δ S, probability 0 for the others), with the same single `choice` draw as
  rung 7a. A parent therefore never goes negative by paying.
- **Fallback draw.** If no individual is eligible, the parent is drawn from everyone with rung 7a's weights and
  pays nothing (as in the indirect-reciprocity ladder's rung 6d2). If that draw is a birth, it is an **unfunded
  birth**; if it is an unmutated self-replacement, it is not a birth. Both are counted.
- **κ = 0 is an explicit branch** that calls rung 7a's replacement unchanged (no eligibility, no cost), so with κ =
  0 the classes reproduce rung 7a exactly.
- **Order within a step:** pairing and memory, the 6 turns, the store update, the eligibility check, the parent
  and death draws (unchanged random-number order), the mutation draw, the cost, the replacement (memory, store and
  age reset if the individual changed).
- **Shuffled-memory control:** rung 7a's control with the same cost and eligibility.
- **Unchanged:** all rung-7a settings (N = 2,000, 50,000 steps = 25 turnovers, M = 5, μ = 0.01, e = 0.05,
  persistence 0.9, p0 arm 0, T = 1, δ = 0.01, y = 1, starting probabilities ALLD 0.05, ALLC 0, TFT 0.32, GTFT 0.36,
  WSLS 0.27; every store starts at y / δ, which is exactly κ, so everyone is eligible before the first update).
- **Arms:**
  - Test: the new model (a subclass of rung 7a's `StoreBoundedMemoryFailedHelpAsyncModel`).
  - Shuffled-memory control: its shuffled version (a subclass of `StoreBoundedShuffledFailedHelpAsyncModel`).
  - p0 (reported, no bar): the test arm with `partner_persistence_probability` = 0.
  - **Unconditional sharing** (reported, no bar): the test arm's model and settings with
    `initial_strategy_frequencies` = ALLC 1.0 (every individual shares without reading memory at step 0; mutation
    as registered then brings in the other four strategies). The ladder's definition (condition 1) requires this
    arm from rung 7a on, to see whether the ecology maintains sharing without any return. As specified here it
    tests whether unconditional sharers are maintained against defectors arising by mutation; it is not a
    no-memory control, since mutant reciprocators still use memory.
- **Endpoints and pass rule:** unchanged (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25, from history entry
  50,000). Met if the test arm meets all endpoints in ≥ 80/100 runs and the shuffled control in ≤ 20/100.
- **Also reported (no bar, exploratory):**
  - as in rung 7a: final shares, maxima, ALLC crossings, memory diagnostics, the store per strategy at the end and
    the last step's gift balance per strategy, the store range and negative share, and the adjustment-period
    shares;
  - draws and births, as counts over the run, in four disjoint categories adding up to the number of steps:
    funded births (a cost was paid), unfunded births, unmutated self-replacements after an eligible draw, and
    unmutated self-replacements after a fallback draw; funded births per strategy of the parent (its strategy
    before mutation);
  - donor energy given (condition 1 of the ladder's definition): per strategy, the executed gives and the energy
    given (c per executed give) per individual-step, over the run (individual-steps of that strategy as
    denominator, counted at each step's turns), together with the energy received; its effect on births is the
    funded births per strategy above and the barred shares below. Survival is not yet affected by energy (death
    is uniform until rung 9a), which is reported as such;
  - the **barred share**: at each parent draw, the share of individuals with S < κ, per strategy (individual-draws
    of that strategy as denominator; empty when a strategy never had individuals at a draw) and overall, averaged
    over the run; and the same over the last 10,000 steps (steps 40,001-50,000);
  - the number of draws at which no individual was eligible (= unfunded births + self-replacements after a
    fallback draw).
- **Frozen configuration:** rung 7a's literal (at `7d9919b`) with one added key, `birth_cost` = 100.0, and the
  checks of rung 7a (effective configuration equals the literal, registered model class, configuration
  fingerprint per row).
- **Validation (otherwise no verdict):** as in rung 7a, with the new classes and fingerprints, plus: `birth_cost`
  equals 100.0 in every row; the four draw categories are non-negative integers adding up to the number of steps;
  the draws with no eligible individual equal unfunded births plus fallback self-replacements; funded births per
  strategy add up to the funded births; barred shares and donor-energy rates are finite and in their ranges, or
  empty exactly when their denominator is zero; the unconditional arm's rows carry its own fingerprint and start
  (its endpoints are reported, never part of the verdict).
- **Theory screen (done 2026-12-02, `rung7b_birth_cost/THEORY_SCREEN_RUNG7B.md`):** rung 7a's approximation plus
  eligibility by type (a type is barred iff its mean gift balance is negative) and a first-order cost per birth.
  - Test and p0 arms: practically unchanged (test ALLD 0.004, GTFT 0.842, cooperation 0.832; p0 cooperation 0.877).
    In the approximation (fully adjusted parents, isolated births) no type is barred; young parents and repeated
    births can bar individuals in the model. The cost lowers every type's weight by about 4%, ALLD's by 1.3%
    because it is a parent less often, small against ALLD's income deficit.
  - Unconditional-sharing arm: sharing is lost (ALLD 0.93 at the end, 0.91 under rung 7a's rules): without a
    unconditional sharers are not maintained against mutant defectors (mutant reciprocators, which use memory,
    recover only slowly: TFT 0.07 at the end).
  - Control: a further collapse (ALLD 0.80 against 0.76, cooperation 0.006). ALLC, GTFT and WSLS have negative
    mean gift balances and are barred; only ALLD and TFT reproduce.
  - The approximation drops income fluctuations, which matter most in the control, where ALLD's and TFT's δ S
    sit near the eligibility line; the barred shares and unfunded births measure that.
- **Why this rung:** it makes reproduction a use of the stored energy (with a cost and a threshold) instead of a
  free draw on it, the next ingredient towards births that are limited by food. It does not yet bring food from
  the environment (rung 8a) or starvation (rung 9a); the gift is still an explicit conversion (b > c).
- **Test:** seeds 900-999 (fresh), paired across the four arms. If the test arm fails, the attempt rule applies.
- **Cost:** about 4/3 of rung 7a's (291 minutes on 16 processes for three arms). Measured 2026-12-02 (2,000 steps
  per arm, seed 9930, against rung 7a on the same seed): 1.02-1.06 times rung 7a's time per run; expected about
  5-7 hours for the 400 runs on 16 processes.
- **Implementation tests** (unregistered seeds, before the run):
  - with κ = 0 the new classes reproduce rung 7a's scientific output exactly for the same seed and arm (history,
    strategies, stores, ages, records and memory, both random streams, counters; N = 200, shortened runs);
  - eligibility: an individual with S < κ is never drawn (scripted stores); the draw among the eligible equals a
    direct computation of the restricted softmax on the same random state; with everyone eligible it is rung 7a's
    draw;
  - the cost: a funded birth to another site lowers the parent's store by exactly κ and sets the newborn's to
    y / δ; a mutant on its parent's site gets y / δ; an unmutated self-replacement costs nothing and keeps store
    and age; other stores are untouched;
  - a fallback draw (nobody eligible, scripted) is drawn with rung 7a's weights and costs nothing; it is counted
    as an unfunded birth, or, when the parent is the death site and does not mutate, as a fallback
    self-replacement;
  - the donor-energy counts on a scripted step (gives per strategy, denominators);
  - the unconditional arm starts with every individual ALLC;
  - the birth counts and barred shares on scripted sequences (denominators, empty strategies, the last-10,000
    window);
  - the model refuses a negative or non-finite κ;
  - the runner checks of rung 7a (frozen literal against rung 7a's at `7d9919b` plus the key, production path with
    a stand-in model, validator rejections, pre-run stop on a changed configuration).

## Rung 8a: food from the environment (pre-registration)

**Status: drafted 2026-12-02 at the user's request while rung 7b's registered run was running, and revised the
same day after a Codex review (gpt-6.1-sol, medium); theory screen revised with rung 7b's measured values after
rung 7b's result (same day, Codex review and targeted re-review); agreed by the user on 2026-12-02 as drafted,
after rung 7b's result. Model, runner and tests written and reviewed by Codex the same day.** **Met** 2026-12-03
(`RESULTS.md`).

**What it is:** the rung-7b model in which the fixed baseline income is replaced by food from the environment.
Everything else is rung 7b (energy store δ = 0.01, births that cost κ = 100 with eligibility S ≥ κ, bounded memory
M = 5, the control, the p0 and unconditional-sharing arms).

- **Food.** Each step a fixed total of F = **2,000** food units (a new key, `food_per_step`), each worth 1, is shared
  out: unit by unit, each to a uniformly random individual (independent of strategy, store, age and partner).
  food_i, the units individual i receives, is Binomial(F, 1/N): mean F / N = 1 = y, variance about 1. The model
  refuses F ≠ N × `baseline_income`, so the mean income stays y and the newborn's store y / δ = κ = 100 is
  unchanged.
- **The store update** becomes S ← ((1 − δ) S + food_i) + π, in place of ((1 − δ) S + y) + π. Gifts already come out
  of the store (since rung 7a, π includes −c for each own executed give); a donor may still give with a store below
  c, and stores are not clipped (a limit on giving belongs with starvation, rung 9a).
- **Random numbers.** The food draws come from their own generator, seeded with (seed, 2) (the shuffled control's
  redirect stream uses (seed, 1)): each step F integers in [0, N), drawn after the turns and before the store update.
  The main stream's draws are unchanged.
- **`food_distribution` = "random"** (a new key). The value "even" is an explicit branch that gives every
  individual exactly y each step, without draws, and reproduces rung 7b exactly; it exists for that test.
- **Order within a step:** pairing and memory, the 6 turns, the food draw, the store update, eligibility, the parent
  and death draws, mutation, the cost, the replacement (rung 7b).
- **Arms:** test, shuffled-memory control, p0 (reported, no bar) and unconditional sharing (reported, no bar), as in
  rung 7b, with the new classes (subclasses of rung 7b's).
- **Endpoints and pass rule:** unchanged (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25, from history entry
  50,000). Met if the test arm meets all endpoints in ≥ 80/100 runs and the shuffled control in ≤ 20/100.
- **Also reported (no bar, exploratory):** everything rung 7b reports (final shares, maxima, ALLC crossings, memory,
  store per strategy, adjustment period, draw categories, funded births per strategy, barred shares over the run and
  the last 10,000 steps, donor energy given and received per strategy), plus food: units received per strategy and
  per individual-step (individual-steps of that strategy as denominator, strategies during the step), and the
  variance of food per individual-step, pooled over all N × steps allocations of the run (each individual's food in
  each step, before the step's replacement): Σ food² / (N × steps) − (F / N)², with Σ food² reported.
- **Frozen configuration:** rung 7b's literal (at its run commit `5322274`) with two added keys, `food_per_step` =
  2000 and `food_distribution` = "random", and rung 7b's checks.
- **Validation (otherwise no verdict):** as in rung 7b, plus: the two keys in every row; food units per strategy are
  non-negative integers adding up to F × steps, and zero for a strategy with no individual-steps; the food rate per
  strategy is finite and equals units / individual-steps (empty exactly when the strategy had no individual-steps);
  Σ food² is an integer ≥ F × steps (every unit counts at least once), and the reported variance is finite,
  non-negative and equals Σ food² / (N × steps) − (F / N)².
- **Theory screen (done 2026-12-02, `rung8a_food/THEORY_SCREEN_RUNG8A.md`; revised the same day with rung 7b's
  measured values, after rung 7b's run):**
  - Mean incomes are unchanged, so the mean-income approximation gives rung 7b's prediction exactly. That
    prediction matched rung 7b's test and p0 arms to within 0.01, but not its control (ALLD 0.987 against 0.80).
  - Food adds a variance of about 0.005 to δ S (standard deviation 0.07, 7 units of S): 2-12% of the within-type
    variance at the end of rung 7b in the test and p0 arms, 15-130% in the control.
  - Rung 7b had a knife-edge: κ = y / δ is exactly where the store of an individual with a zero gift balance
    settles: a newborn starts there and stays there while its gift balance is zero, and once a give or a payment
    takes it below κ it climbs back towards κ without reaching it, so in the control's ALLD world it stays barred
    until a gift lifts it to κ. This is a candidate, post-hoc explanation of TFT being barred more often than ALLD in
    rung 7b's control. Random food removes the knife-edge.
  - A store-only simulation (independent Poisson gift counts per type, both moments matched only for TFT, the
    others by the mean; fixed mix; it reproduces the direction of rung 7b's control but underestimates its barred
    shares by 0.2-0.4): with random food ALLD and TFT in the control are barred about equally often (0.50 and
    0.49, against 0.19 and 0.35 with fixed income), and TFT's birth rate per individual rises close to ALLD's (0.95
    against 1.01, from 0.82). In the test arm almost nobody is barred with either income (at most 0.0003).
  - Expected: the test and p0 arms practically where rung 7b left them. The control and the unconditional arm
    move back towards rung 7a's control (more TFT, less ALLD than in rung 7b), by an amount the screen does not
    predict; cooperation in the control stays near zero, so it is still expected to fail its endpoints. The first
    version's control illustration (TFT +1.3% relative to ALLD, from a normal approximation) is withdrawn: that
    approximation misses rung 7b's measured eligible shares in the control (ALLD 0.43 against 0.54, TFT 0.45
    against 0.25).
- **Test:** seeds 1000-1099 (fresh), paired across the four arms. Attempt rule as before.
- **Cost:** about rung 7b's plus one draw of 2,000 integers and a count per step. Measured 2026-12-02 (2,000 steps
  per arm, seed 10930, against rung 7b on the same seed): 1.01 times rung 7b's time per run; expected about 5
  hours for the 400 runs on 16 processes (rung 7b: 288 min).
- **Implementation tests** (unregistered seeds, before the run):
  - with `food_distribution` = "even" the new classes reproduce rung 7b's scientific output exactly (history,
    strategies, stores, ages, memory, the main and shuffle streams, all counters; N = 200 with F = 200, shortened
    runs); every test or setup check at a reduced N sets F = N × y (rung 7b's setup check builds a model at N =
    10, so F = 10 there);
  - with "random" the main stream's draws are those of the "even" run until the stores differ (checked on the first
    step: same pairs and acts), and the food stream is (seed, 2);
  - the food draw: F units per step; a frozen sampling test (food stream (31, 2), 100,000 steps, N = 50, F =
    50): each individual's mean food within 0.02 of 1 (6.3 standard errors; at 20,000 steps, as first drafted, the
    stream gives 1.0215 for one individual, Codex re-review), its variance within 5% of 1 − 1/N, no trend with the index (absolute
    least-squares slope of mean food on index below 5 × 10⁻⁴ per index), as in the indirect-reciprocity ladder's
    rung 7;
  - Σ food² and the variance on a scripted sequence of food draws;
  - the store update on a scripted step with scripted food (food replaces y; gives and receipts as before);
  - food per strategy on a scripted step (denominators, strategies during the step);
  - the model refuses F ≠ N × y, a negative or non-integer F, and an unknown distribution;
  - the runner checks of rung 7b (frozen literal against rung 7b's at `5322274` plus the keys, production path with
    a stand-in model, validator rejections, pre-run stop on a changed configuration).

## Rung 8b: lumpy food (pre-registration)

**Status: drafted 2026-12-03 at the user's request, after rung 8a's result, and revised the same day after a Codex
review (gpt-6.1-sol, medium) and a targeted re-review; agreed by the user 2026-12-03. **Met** 2026-12-03 (run at
`f6492db`): test 100/100, shuffled control 0/100; p0 100/100 and unconditional-sharing arm 2/100 (reported);
results in `RESULTS.md`.**

**What it is:** the rung-8a model in which the same food arrives as rare large catches. Everything else is rung 8a
(energy store δ = 0.01, births that cost κ = 100 with eligibility S ≥ κ, bounded memory M = 5, F = 2,000 food
units per step, the control, the p0 and unconditional-sharing arms).

- **Catches.** Each step the F = 2,000 units arrive as K = F / L catches of **L = 20** units each (a new key,
  `catch_size`). Each catch goes to a uniformly random individual (with replacement; independent of strategy, store,
  age and partner). food_i is L × Binomial(K, 1/N): mean 1 = y, variance L (1 − 1/N) ≈ 20 (rung 8a: about 1). The
  model refuses an L that is not a positive integer, a boolean, or one that does not divide F.
- **Why L = 20 (an approximate scale, not a calibration):** in the cooperative-hunting PPG model prey start with
  about 1.1 energy (`initial_prey_energy_mean`; a predator gets the prey's current energy, which varies), a predator
  spends 0.053 per step and needs 4.8 to reproduce, so a catch is roughly 21 steps of upkeep and a birth roughly 4.4
  catches. With L = 20 a catch is 20 steps of mean income and a birth (κ = 100) 5 catches.
- **Random numbers.** The catch draws use rung 8a's food stream (seed, 2): each step K integers in [0, N), drawn after
  the turns and before the store update; individual i gets L times the number of draws that name it. With L = 1
  this is rung 8a's draw exactly. The main and shuffle streams are unchanged.
- **The store update, order within a step, eligibility, cost and replacement:** rung 8a's.
- **Arms:** test, shuffled-memory control, p0 (reported, no bar) and unconditional sharing (reported, no bar), as in
  rung 8a, with new classes (subclasses of rung 8a's).
- **Endpoints and pass rule:** unchanged (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25, from history entry
  50,000). Met if the test arm meets all endpoints in ≥ 80/100 runs and the shuffled control in ≤ 20/100.
- **Also reported (no bar, exploratory):** everything rung 8a reports (the food diagnostics now count units: food
  units per strategy are multiples of L), plus:
  - **Stores at gifts:** for every executed give, the store of the donor and of the actual recipient (not the
    individual whose record a shuffled read used) at the start of the step, before the step's store update. In the
    CSV: the count and the sums of S_donor, S_recipient, their squares and their product. In the per-row log: the
    joint histogram of (S_donor, S_recipient) in bins of 25 store units, 42 × 42 bins (one below 0, 40 from 0 to
    1,000, one at 1,000 or above). The joint histogram is kept so that a later value-curve screen (open idea on risk
    pooling) can average a function of both stores, with the bin width as the accepted approximation inside
    [0, 1,000). The two overflow bins have no fixed width, so the CSV also gives the number of gifts with either
    store outside [0, 1,000) and the minimum and maximum donor and recipient store at gifts; a later screen must
    report that share and treat those gifts explicitly. No prediction is attached.
  - **Thinned history:** the five strategy shares after the replacement of steps 1,000, 2,000, ..., 50,000 (a
    post-replacement convention, unlike the endpoints, which use the pre-replacement history entry), in the per-row
    log only, so the timing of any recovery in the unconditional arm can be read off (rung 8a's addendum needed a
    rerun for this).
- **Frozen configuration:** rung 8a's literal (at its run commit `15fbb28`) with one added key, `catch_size` = 20,
  and rung 8a's checks.
- **Validation (otherwise no verdict):** as in rung 8a (with Σ food² now ≥ L × F × steps: writing food_i = L c_i
  with integer catch counts, Σ c_i² ≥ Σ c_i = K per step), plus: `catch_size` in every row; food units per strategy
  are multiples of L; the gift-store count is a non-negative integer equal to the executed gives summed over
  strategies; the moment sums are finite and the sums of squares non-negative (all sums zero when there was no
  gift); the joint histogram has 42 × 42 non-negative integer counts adding up to the gift-store count, and its
  overflow cells add up to the reported count of gifts outside [0, 1,000) (min and max empty when there was no
  gift); the thinned
  history has exactly the steps 1,000, 2,000, ..., 50,000, each with five finite shares in [0, 1] adding up to 1
  within 10⁻⁹.
- **Theory screen (done 2026-12-03, `rung8b_lumpy_food/THEORY_SCREEN_RUNG8B.md`):**
  - In a stationary AR(1) benchmark (independent steps, no births or costs), food adds a variance of about 0.10 to
    δS at L = 20 (standard deviation 32 store units), against 0.005 in rung 8a. Under an independent, additive,
    normal approximation the softmax factor this gives, exp(Var / 2), is the same for every type; real catches are
    discrete and skewed, and eligibility and costs couple stores to births.
  - A store-only simulation, calibrated on rung 8a's end values (close to rung 8a's measured control at L = 1, not
    to its unconditional arm; simulated estimates without uncertainty): in the test arm almost nobody is barred (at
    most 0.003) and birth rates per type change by at most about 0.04 at L = 20. In the control, catches occasionally lift GTFT and WSLS above κ, so they reproduce at
    all (GTFT 0.01 → 0.33, WSLS 0.00 → 0.03 per individual-step × N), and TFT's birth rate comes close to ALLD's
    (0.98 against 1.01).
  - Expected: the test and p0 arms practically where rung 8a left them; the control fails again (cooperation near
    zero), with somewhat more giving types than in rung 8a by an amount the screen does not predict. For the
    unconditional arm the screen makes no prediction: it fixes the mix and cannot model a recovery, and its
    calibration fails for that arm. More recoveries than in rung 8a is a conjecture, not a screen result.
  - Lumpy food does not yet create a benefit of sharing: gifts still create energy and are not tied to the
    recipient's state, and survival does not depend on energy (rungs 9a and 9b).
- **Test:** seeds 1100-1199 (fresh), paired across the four arms. Attempt rule as before.
- **Cost:** about rung 8a's (100 catch draws per step instead of 2,000 unit draws, plus the gift-store counters),
  to be measured before the run against rung 8a on the same seed; expected about 4.5 hours for the 400 runs on 16
  processes (rung 8a: 272 min). **Measured 2026-12-03** (seed 11950, 3,000 steps at N = 2,000): 1.09 × rung 8a in
  the test arm, 1.05 × in the shuffled control, 1.12 × in the unconditional arm; about 4.8-5 hours expected.
- **Implementation (2026-12-03):** `rung8b_lumpy_food/model.py` (`LumpyFoodMixin` on rung 8a's classes),
  `run.py` (outputs `data/rung8b_replicates.csv` and the per-row log `data/rung8b_row_log.jsonl`, both written only
  for a complete, valid set) and `tests/test_rung8b.py` (77 tests). After a Codex code review (gpt-6.1-sol, medium)
  and a targeted re-review, the gift-store validation goes beyond the registered minimum: the sums, sums of squares
  and product sum must lie within the bounds implied by the joint histogram and the extremes, and the occupied bins
  must span exactly the extremes' bins. Rows that fail any check give no verdict.
- **Implementation tests** (unregistered seeds, before the run):
  - with `catch_size` = 1 the new classes reproduce rung 8a's scientific output exactly (history, strategies,
    stores, ages, memory, the three streams, all counters; N = 200 with F = 200, shortened runs);
  - with L = 20 the main stream's draws equal the L = 1 run's on the first step (same pairs and acts), and the catch
    draws are K integers from (seed, 2);
  - a frozen sampling test (food stream (31, 2), N = 50, F = 50, L = 5, 100,000 steps): each individual's mean food
    within 0.05 of 1, its variance within 5% of L (1 − 1/N), and no trend with the index (absolute least-squares
    slope of mean food on index below 2.5 × 10⁻³ per index, rung 8a's bound scaled by √L);
  - the gift-store counters on a scripted turn (which individuals, which store, start-of-step values; in the
    shuffled class the actual recipient, not the redirected record source) and the histogram edges (values below
    0, exactly 0, exactly 1,000, above 1,000);
  - the thinned history on a short run (entries at steps 1,000, 2,000, ...);
  - refusals (L = 0, negative, non-integer, boolean, not dividing F);
  - rung 8a's runner checks (frozen literal against rung 8a's at `15fbb28` plus the key, production path with a
    stand-in model, validator rejections, pre-run stop on a changed configuration); the setup check that builds a
    model at a reduced N uses N = F = 20 with the registered L = 20 (rung 8a's N = 10 would violate L | F).

## Rung 9a: starvation (pre-registration)

**Status: drafted 2026-12-03 at the user's request, after rung 8b's result, and revised the same day after a Codex
review (gpt-6.1-sol, medium) and a targeted re-review; agreed by the user 2026-12-03. **Met** 2026-12-04 (run at
`7695196`): test 100/100, shuffled control 0/100; p0 100/100, unconditional-sharing arm 42/100, margin-only test
100/100 and margin-only control 0/100 (reported); results in `RESULTS.md`.**

**What it is:** the rung-8b model in which an individual dies when its store falls below a starvation line. Each
starvation death is refilled by a birth, so N stays 2,000. Everything else is rung 8b (energy store δ = 0.01,
births that cost κ = 100, bounded memory M = 5, F = 2,000 food units per step in catches of L = 20, the control,
the p0 and unconditional-sharing arms, gift-store records and thinned history).

- **Starvation line σ = 25** (a new key, `starvation_line`). After the step's store update (and after the history
  entry, which the endpoints use), every individual with S < σ dies. The set is fixed at that moment: individuals
  are not checked again later in the step.
- **Eligibility margin: a parent needs S ≥ κ + m** (a new key, `eligibility_margin`; m = σ = 25 in the starvation
  arms, so the bar is 125; rung 8b: m = 0). A birth then leaves the parent at or above the line, so a store can fall
  below σ only through the store update (leak, food, gifts), never through paying for a birth. **This is a second
  change to the model, not part of starvation itself:** it raises the bar also in steps in which nobody starves.
  It is proposed because without it, in the screen's control, 0.84 of starvations hit an individual within 20 steps
  after it paid for a birth (a timing association; the screen does not separate cause). To keep the two apart, the
  rung adds two reported **margin-only arms** (below). The margin applies to every parent draw, the usual one and
  the refills.
- **Refill.** The starving individuals are refilled one at a time in increasing index order. For each, a parent is
  drawn with rung 8b's restricted softmax over the individuals eligible at that moment (eligibility recomputed from
  the current stores before each refill, since a funded refill lowers its parent's store), with one `choice` draw
  from the main stream; then the mutation draw (and offset draw) as in the usual replacement. There is no death
  draw (the site is the starving individual's). The parent pays κ; the newborn gets the store y / δ = κ, age 0, the
  parent's lineage, and the dead individual's memories and pair are cleared as for a death in the usual
  replacement. If nobody is eligible, the parent is drawn with the softmax over all individuals whose store is at
  least σ at that moment (refilled newborns included), and the birth is unfunded. If there is no such individual,
  the run stops and has no verdict.
- **Weights.** Every parent draw (each refill and the usual one) uses δ × the current stores, computed at that draw,
  not the weights computed before the refills.
- **The usual replacement then follows**, unchanged from rung 8b except for the bar and the fresh weights (one parent
  draw, one uniform death draw, mutation, cost). Its death draw can fall on any individual, including a refilled
  newborn.
- **Random numbers.** Refills use the main stream, so a step without starvation consumes exactly rung 8b's draws.
  The food and shuffle streams are unchanged.
- **Side effects that come with starvation, reported rather than removed:** each starvation death adds a birth, a
  mutation draw (μ = 0.01) and a cleared record and broken pair. In the control this also removes alternatives that
  the shuffled reads draw from. A change against rung 8b therefore combines mortality with extra turnover, mutation
  and memory loss; the counters below give their sizes.
- **Why σ = 25 and not the PPG anchor:** in `cooperative_hunting` a newborn predator survives about 45 steps without
  food, which σ = 64 would match. But in this fixed population the total food equals the leak at κ: an individual
  with no gifts and no births settles at a mean store of κ = 100, with a spread of about 32 from the catches. With
  σ ≥ 50 the screen's control starves 5-13 individuals per step even with the margin. σ = 25 is a deliberately mild
  line, not a calibration: a newborn without food or gifts survives 138 steps (chance of no catch in that time
  0.001). A higher line belongs after rung 10, when the population size follows food.
- **Explicit branch for the reproduction test:** `starvation_line` = None and `eligibility_margin` = 0 give rung
  8b's model exactly. The model refuses a σ that is not None and not a finite number with 0 < σ < κ, a boolean, a
  negative or non-finite margin, and a margin other than σ when σ is set.
- **Arms:** test, shuffled-memory control, p0 (reported, no bar) and unconditional sharing (reported, no bar), as in
  rung 8b, with new classes (subclasses of rung 8b's), all with σ = 25 and m = 25. Plus two reported arms (no bar)
  with the margin only (σ = None, m = 25): **margin-only test** and **margin-only control**, so that a change
  against rung 8b can be split into the part the margin gives without any starvation and the rest.
- **Horizon:** 50,000 steps as before. The usual replacement still gives 25 turnovers; starvation deaths add to
  them and are reported.
- **Endpoints and pass rule:** unchanged (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25, from history entry
  50,000). Met if the test arm meets all endpoints in ≥ 80/100 runs and the shuffled control in ≤ 20/100.
- **Counters.** The counters inherited from rungs 7a-8b (parent draws, funded and unfunded births, self-replacements,
  fallback draws, barred shares, young parents) count the **usual replacement only**, as before. Barred shares are
  sampled at the usual parent draw, after the step's refills, and now count S < κ + m. Refills have their own
  counters. Reported (no bar, exploratory), besides everything rung 8b reports:
  - starvation deaths per strategy (strategy at death) and per individual-step × N, and their share of all deaths;
  - refill births: funded and unfunded, and by parent strategy; the number of steps with at least one starvation;
    the starvations in the final step;
  - mutations, in the usual replacement and in refills, and identity-changing replacements (births) in each;
    realized turnovers (usual replacement draws plus starvation deaths, divided by N);
  - for condition 1 of the definition (the donor's cost and its effect on survival): starvations of individuals
    whose gift balance in that step was negative, and of individuals that executed a give in that step (both are
    associations; neither shows that the gift caused the death);
  - age at starvation (mean, and the share below the adjustment age of 230 steps).
- **Frozen configuration:** rung 8b's literal (at its run commit `f6492db`) with two added keys, `starvation_line` =
  25.0 and `eligibility_margin` = 25.0 (σ = None in the margin-only arms), and rung 8b's checks.
- **Validation (otherwise no verdict):** as in rung 8b, with two inherited checks changed because refills can
  happen between the turns and the usual draw: (a) present draws per strategy (sampled at the usual draw) need not
  equal individual-steps per strategy (sampled at the turns); only their totals must, both N × steps; (b) the
  sum of the absolute differences between the strategy counts at the end and those of the last history entry
  may be at most 2 × (1 + starvations in the final step) (rung 8b: 2). Added: both keys in every row; starvation deaths per strategy are
  non-negative integers adding up to the total; funded + unfunded refills = starvation deaths; refills by parent
  strategy add up to the refills; starvation steps ≤ starvation deaths and ≤ 50,000; starvations in the final step
  ≤ starvation deaths; starvations with a negative balance and with a give are each at most the total; mutations
  in refills ≤ refills, and refill births = refills (a refill always changes the individual); the share of
  starvations below the adjustment age is in [0, 1] and the mean age at starvation finite and non-negative when
  there was a starvation, both empty otherwise; the death share of starvation equals starvation deaths / (50,000 +
  starvation deaths) within 10⁻¹²; in the margin-only arms every starvation counter is 0.
- **Theory screen (done 2026-12-03, `rung9a_starvation/THEORY_SCREEN_RUNG9A.md`):**
  - As in rungs 8a and 8b, the screen uses a store-only simulation (see the amendment to the screen rule above):
    fixed mix, no mutation or selection between types, gift balances independent across steps (no partner
    correlation) and fitted to rung 8b's last-step moments where a Poisson fit allows (for some types it cannot
    match both moments; the achieved moments are printed). Its σ = 0 line matches rung 8b's measured late barred
    shares in the control (ALLD 0.547 against 0.551, TFT 0.562 against 0.567) but again not in the unconditional
    arm. Matching barred shares near κ does not validate starvation rates near σ, so those rates are exploratory.
  - With eligibility S ≥ κ, every σ ≥ 50 collapses the control and the unconditional arm into almost complete
    turnover every step (about 1,950 deaths per step: a refilled newborn at κ is at once an eligible parent, pays and
    starves next), and σ = 25 almost triples the control's deaths (2.9 per step; 0.84 of starvations within 20 steps
    after the individual paid for a birth). With S ≥ κ + σ and σ = 25 the control has 1.45 deaths per step (0.33
    within 20 steps after a birth); test and p0 arms 1.000 at every σ.
  - At σ = 25 with the margin, in the control the giving types starve far more often per individual than defectors
    (per individual-step × N: ALLC 28.0, WSLS 11.0, GTFT 3.2, TFT 0.38, ALLD 0.33), but since defectors are 83% of
    the control, they account for most starvation deaths (about 60%). With the margin, σ = 25 needs no fallback draws in any arm. In the test arm nobody starves, and the barred
    shares rise from below 0.003 to 0.006-0.017 because the bar is 125; in the control, with starvation and the
    margin together, the barred shares of ALLD and TFT rise from about 0.55 to about 0.83 (the screen has no
    margin-only case; the margin-only arms are registered for that).
  - Expected: the test and p0 arms practically where rung 8b left them; the control fails again, with a higher
    starvation risk for the giving types, by an amount in the final shares the screen does not predict. No
    prediction for the unconditional arm or the margin-only arms.
  - In the screen, at σ = 25 the test arm's stores stay far above the line (around 330, with rung 8b's positive gift
    balances held fixed), and in rung 8b only 0.02% of test-arm gifts went to a recipient below κ. The screen does
    not measure how much a gift is worth to its recipient; that is for rung 9b's screen (conserved transfer), which
    can use the gift-store histograms of rungs 8b and 9a.
- **Test:** seeds 1200-1299 (fresh), paired across the six arms. Attempt rule as before.
- **Cost:** six arms instead of four, so about 1.5 × rung 8b's 328 min (about 8 hours); refills are rare except in
  the control (about 0.5 per step in the screen). To be measured before the run against rung 8b on the same seed.
  **Measured 2026-12-03** (seed 12950, 3,000 steps at N = 2,000): 1.06 × rung 8b in the test arm, 1.03 × in the
  shuffled control, 1.08 × in the unconditional arm; the margin-only arms cost about what their base arms cost.
  About 9 hours expected for the 600 runs on 16 processes.
- **Implementation (2026-12-03):** `rung9a_starvation/model.py` (`StarvationMixin` on rung 8b's classes; the usual
  replacement is rung 7b's copied with the bar κ + m and fresh weights), `run.py` (outputs
  `data/rung9a_replicates.csv` and `data/rung9a_row_log.jsonl`, both written only for a complete, valid set) and
  `tests/test_rung9a.py` (74 tests). After a Codex code review (gpt-6.1-sol, medium) and a targeted re-review: the
  young-population share is sampled at the usual parent draw, after the refills (it was sampled before them), and
  the two new values are frozen as literals, independently of the run's constants. Rows that fail any check give
  no verdict.
- **Implementation tests** (unregistered seeds, before the run):
  - with `starvation_line` = None and `eligibility_margin` = 0 the new classes reproduce rung 8b's scientific output
    exactly (history, strategies, stores, ages, memory, the three streams, all counters; shortened runs);
  - with the margin only, the run differs from rung 8b only by the bar: the same draws as long as no store at a
    parent draw lies in [κ, κ + m);
  - scripted starvation: which individuals die (S < σ after the store update, not before), the order of refills,
    the eligibility and weights recomputed from the current stores before each refill and before the usual draw,
    the cost, newborn store, age, lineage and cleared memory and pair, the fallback to individuals with S ≥ σ
    (refilled newborns included), the stop when nobody has S ≥ σ, and the usual replacement following;
  - the counters (strategy at death, negative balance, executed give, age, mutations, refill parent strategy) on a
    scripted step, in both the test and the shuffled class;
  - refusals (σ ≤ 0, σ ≥ κ, non-finite, boolean; margin negative, non-finite, or not equal to σ when σ is set);
  - rung 8b's runner checks (frozen literal against rung 8b's at `f6492db` plus the keys, production path with a
    stand-in model, validator rejections including the two changed checks, pre-run stop on a changed
    configuration).

## Rung 9a addendum: what changed the unconditional arm (pre-registration)

**Status: drafted 2026-12-04 at the user's request, after rung 9a's result, and revised the same day after a Codex
review (gpt-6.1-sol, medium) and a targeted re-review; agreed by the user 2026-12-04. Run 2026-12-04 at `a6673a7`:
neither 0/100, bar only 4/100, starvation and bar 42/100; bar contrast +4 (McNemar Holm p = 0.125), starvation
contrast given the bar +38 (Holm p = 1.5 × 10⁻¹⁰); see `RESULTS.md`.** This is a follow-up specified after an observed result: the
starvation-and-bar cell below has already been inspected, so every comparison that uses it is exploratory, not
independent confirmation. Rung 9a's verdict (met) does not depend on the addendum.

**Question.** In rung 9a's unconditional-sharing arm (start 100% ALLC, reported, no bar) 42/100 runs met the
endpoints, against 2/100 in rung 8b. Rung 9a changed two things at once, starvation (σ = 25) and the birth bar
(κ + m, m = 25), and rung 8b used other seeds (1100-1199). This addendum adds two arms on rung 9a's seeds, so that
three cells are paired on seed:

| Cell | σ | m | Source |
| --- | --- | --- | --- |
| Neither (rung 8b's model) | None | 0 | **new arm `baseline_unconditional`** |
| Bar only | None | 25 | **new arm `margin_only_unconditional`** |
| Starvation and bar | 25 | 25 | rung 9a's `unconditional` rows, already run, not rerun |

- **What it estimates.** A path-specific decomposition: the bar's contrast without starvation (neither → bar
  only), then the starvation contrast with the bar fixed at 125 (bar only → both). It does not estimate starvation
  without the bar, the bar's effect with starvation, or their interaction: the fourth cell (σ = 25, m = 0) is not
  run, because rung 9a's model refuses m ≠ σ by its registration, and the screen showed that without the bar
  refilled newborns at κ become parents and starve (`THEORY_SCREEN_RUNG9A.md`, point 4). With B and M the met
  counts of the baseline and bar-only arms, the historical difference splits exactly into
  42 − 2 = (B − 2) + (M − B) + (42 − M): seed-set variation of the baseline, the bar contrast, and the starvation
  contrast given the bar. All three signed terms are reported.
- **"Starvation"** here means the whole implemented mortality-and-refill package: the deaths, and the extra
  births, birth costs, mutations, newborn stores, memory clearing, pair breaking and random draws that come with
  the refills (rung 9a's "side effects" bullet). The addendum does not separate these, and it cannot show that
  selective mortality, or a survival benefit of giving, is the mechanism. All contrasts concern meeting the
  endpoints at step 50,000; they do not separate faster recovery from a higher eventual chance of recovery, and
  say nothing about long-term stability.
- **Model and configuration:** rung 9a's class `StarvationLumpyFoodFailedHelpAsyncModel` as at `7695196`, with
  rung 9a's frozen unconditional configuration and `starvation_line` = None, `eligibility_margin` = 0 (baseline)
  or 25 (bar only). With σ = None and m = 0 the class reproduces rung 8b's model exactly (rung 9a's tests), so the
  baseline arm is rung 8b's unconditional arm on seeds 1200-1299.
- **Seeds:** 1200-1299, all 100, the same as rung 9a. Equal seeds give the three cells the same initial conditions
  and random streams; their trajectories need not stay aligned after the first divergence.
- **Runner:** `rung9a_starvation/addendum.py`, with its own dispatch and two independently frozen configurations
  (literals: rung 9a's unconditional literal with the two keys set as above). It reuses rung 9a's applicable
  diagnostics and row checks; an addendum validator requires exactly the 200 new rows (two arms × seeds
  1200-1299, no duplicates). Outputs `data/rung9a_addendum_replicates.csv` and
  `data/rung9a_addendum_row_log.jsonl`, written only after all validation passes. Rung 9a's files are read, not
  changed.
- **The reused cell:** rung 9a's CSV and row log as committed in `a92f6b0`, from the run at `7695196`
  (`76951966a9341b77ecd8dd50c62d74b14b74ec66`). The analysis requires exactly one unconditional CSV row and one
  matching log entry for each seed 1200-1299, with that run commit, the registered class and fingerprint
  `a289aae053a8026b`, and the files byte-identical to `a92f6b0`; missing, duplicate, altered or unmatched records
  stop the analysis. The merged analysis set must hold exactly 300 unique cell/seed records.
- **Code pinning:** before the run, the runner requires every repository source file in the transitive import
  dependencies of the reused model, simulation, endpoint, configuration and diagnostic code (earlier-rung
  ancestors, the well-mixed base model and its configuration modules included) to be unchanged from `7695196`
  (`git diff`); the checked file list is recorded with the run. Rows record the run commit and the Python
  and NumPy versions (rung 9a's rows did not record them). As a reproduction check, the runner also reruns rung
  9a's unconditional arm for seed 1200 in full and requires its row and log entry to equal the committed ones
  (the scientific fields and the log payload; the commit, wall time and the new version fields excluded);
  otherwise no verdict. This substitutes for the missing version records; it does not recover them. Class names and fingerprints alone do not detect
  changed code.
- **Registered comparisons** (exploratory, on the endpoint indicator, all three endpoints met at history entry
  50,000): 1. the bar: baseline against bar only; 2. starvation given the bar: bar only against rung 9a's
  unconditional arm. For each, report the four paired counts, the signed difference in met rate (g − l)/100, with
  g the seeds going from failure to success and l the reverse, and the exact two-sided McNemar p-value
  p = min(1, 2 × Pr[X ≤ min(g, l)]), X ~ Binomial(g + l, 0.5) (p = 1 if g + l = 0), raw and Holm-adjusted across
  the two comparisons. Direction and size are read apart from significance: the two contrasts may reinforce or
  oppose each other. A non-significant contrast establishes neither equality nor the absence of a contribution.
- **Reported (no bar, exploratory), for all three cells:** final shares; counts of runs with final reciprocal share
  above 0.1, 0.2 and 0.5 and final ALLD above 0.5 and 0.9; the paired differences in final cooperation and
  reciprocal share (mean, sd, sign counts); barred shares; usual funded births and refill births per
  individual-step × N, separately, by parent strategy before mutation, with their denominators; stores at gifts;
  and the baseline's met count against rung 8b's 2/100 on other seeds (seed-set variation, no test).
  The course uses the saved post-replacement history at steps 1,000, ..., 50,000 (the endpoints use the
  pre-replacement history and are not replaced by it): the first sampled step with ALLC < 0.10; the earliest
  sampled maximum of ALLD; and the first sampled step strictly after that peak with reciprocal share strictly
  above 0.1, 0.2 and 0.5. For each crossing, the number of runs in which it is observed and the median sampled
  step among them; runs without it are counted as not crossing by step 50,000.
- **Validation of the new rows (otherwise no verdict):** as for rung 9a's unconditional arm, plus: the registered
  class and fingerprint per arm; no starvation and no refills in either new arm; a bar of κ in the baseline
  (barred shares count S < κ) and κ + 25 in the bar-only arm.
- **Prediction:** none. The store-only screen holds the mix fixed and cannot follow ALLC's removal.
- **Cost:** 200 runs of the unconditional configuration. In rung 9a an unconditional run took about 13 min when
  the machine was not loaded (28 min in the slower later part of that run), so about 3 hours on 16 processes; to
  be measured before the run. **Measured 2026-12-04** (seed 12950, 3,000 steps at N = 2,000, three processes in
  parallel): baseline 49.8 s, bar only 49.3 s, rung 9a's unconditional arm 49.8 s, so the new arms cost what
  rung 9a's unconditional arm costs. About 3 hours for the 201 runs on an unloaded machine; another project's run
  (12 processes on the same 16 cores) was using the machine at launch, so up to about 5-6 hours.
- **Implementation (2026-12-04):** `rung9a_starvation/addendum.py` (own dispatch and literal configurations,
  rung 9a's diagnostics and row checks, pinning of all 52 imported repository files against `7695196`, checks of
  the reused files against `a92f6b0`, the seed-1200 reproduction, validation, analysis; outputs only after all
  checks) and `tests/test_addendum.py` (25 tests; rung 9a's 74 still pass). After a Codex code review
  (gpt-6.1-sol, medium) and a targeted re-review: the pinned file list is saved in the analysis file, the
  configurations are an independent literal, the reproduction row must be seed 1200 and come exactly once, and
  tests were added for the real dispatch, the birth summaries, pairing by seed, and a changed start.
- **Tests before the run** (unregistered seeds, short runs): the two new configurations differ from rung 9a's
  unconditional literal only in the two keys; the baseline reproduces rung 8b's unconditional arm exactly; the
  bar-only arm has no starvation; the production path with stand-in models; typed CSV and log loading and the
  exact seed join with rung 9a's rows; rejection of a changed source file, a changed reused file, missing or
  duplicate records, a wrong start or margin, and no final outputs after a failed validation; the McNemar
  function on zero discordant pairs, balanced ones, all in one direction, and swapped cell order, and Holm's
  adjustment.

## Rung 9b: conserved transfer (deferred 2026-12-04)

**Status: deferred by the user 2026-12-04 after its theory screen; not registered.** The screen
(`rung9b_conserved_transfer/THEORY_SCREEN_RUNG9B.md`) estimated V(S), the expected future births of an individual
with store S, in rung 9a's ecology without gifts. V is S-shaped: steep just above the starvation line, convex from
about 75 to 150 because of the bar and the softmax parent draw. A one-to-one gift given whatever the stores (as on
every rung so far) gives an effective b / c of 1 in the screen's small-transfer reference (donor and recipient
stores drawn from the same distribution), which motivates a predicted failure of rung 9b as planned; it does not
prove it, since real decisions depend on histories that may correlate with stores. Sharing a fresh catch gives
1.015. Gifts to a partner below 50 would be worth 3.36, but a pilot of gifts on need (4
unregistered seeds per cell) was close to neutral at the ladder's partner persistence (test like control), lost to
ALLD at a need line of 75, and stayed below the cooperation endpoint with longer partnerships. The user chose to
do rung 10 first and to repeat the screen afterwards, once births come at a threshold instead of from the softmax. **Re-screen on rung 10's ecology (2026-12-05;** same file, last section, reviewed by Codex): with b = c and
threshold births, gifts given whatever the stores still have no first-order benefit (effective b / c 1 at upkeeps 0,
1 and 3); sharing after one's own catch gives 1.08-1.24; gifts to a partner below 50 give about 1.6-2.4, and 19-23%
of baseline stores are below 50 (about 1% in the first pilot). **Pilot on rung 10's model (2026-12-05;** 4
unregistered seeds per cell, conserved gifts, decision rules unchanged): gifts whatever the stores, gifts on need
(below 50) and gifts after one's own catch (u = 3, and u = 0 for the catch rule) all failed: ALLD took over in all 32
runs (final 0.73-0.99), test and control separated only slightly. Rung 9b stays deferred. **Pilot on rung 13d's
model (2026-12-08;** 3 unregistered seeds per cell, rung 13d's four arms, conserved gifts; kill rule written before
the run): gifts whatever the stores (0.5), a catch shared with a partner below 50 (3.0 per give) and gifts from the
fuller to the emptier store (0.5) all failed: no run met an endpoint, ALLD ended at 0.82-0.99, test and shuffled
arms' ranges overlapped, and in 2 of 36 runs the predators died out in the crash after the start. By the kill rule
no further gift rule is tried; rung 9b stays deferred and the next step needs the user. In the met rungs gifts
create energy; the pilots do not show that this is necessary.

## Rung 10: population size follows food (pre-registration)

**Status: drafted 2026-12-04 at the user's request, after rung 9a's result and rung 9b's deferral, and revised the
same day after a Codex review (gpt-6.1-sol, medium) and a targeted re-review; agreed by the user 2026-12-04.
**Met** 2026-12-05 (test 100/100, shuffled control 0/100; `RESULTS.md`).**

**What it is:** rung 9a's model in which the population size is no longer fixed. Starvation deaths are not refilled,
the Moran replacement (one softmax parent draw and one random death per step) is removed, and every individual
whose store reaches a threshold gives birth. A fixed upkeep per individual-step bounds the population. Everything
else is rung 9a (energy store δ = 0.01, birth cost κ = 100, newborn store κ, starvation line σ = 25, bounded memory
M = 5, b = 1.5, c = 0.5, failed help e = 0.05, mutation μ = 0.01 per birth, partner persistence w = 0.9, the
control, the p0 and unconditional-sharing arms, F = 2,000 food units per step in catches of L = 20).

**One ingredient, four parts: a registered exception to the one-ingredient rule.** The plan's rung 10 is
"population size follows food". Done in this model it takes four changes. Each could change selection on its own
(removing the random death, replacing the softmax draw by a threshold, adding an upkeep), so they are registered
as one demographic package, and any change against rung 9a is attributed to the package, not to a variable
population size as such or to any one part:
1. **No refills:** an individual with S < σ after the store update dies and its place is not refilled.
2. **Births at a threshold instead of the Moran replacement:** after the starvation deaths, every individual with
   S ≥ R = κ + 25 = 125 (rung 9a's bar) gives birth once. There is no softmax draw and no random death; the
   `selection_temperature` key stays in the frozen configuration but is not read.
3. **Upkeep u = 3.0 per individual-step** (a new key, `upkeep`), subtracted in the store update:
   S ← (1 − δ) S + food − u + π.
4. **Fixed total food:** the K = 100 catches of a step go to the living individuals (uniform over those alive at
   the food draw), so the food per individual falls as N grows.

Why an upkeep, and why 3.0: gifts still create energy (b > c; rung 9b deferred). Each individual is donor at most
3 times per step, so the gifts of a step create at most 3 (b − c) N = 3N units, and an upkeep of u = 3 removes
exactly 3N. With u = 3 the total store E after a step's deaths and births therefore obeys E(t+1) ≤ 0.99 E(t) +
2,000: food adds 2,000, the leak removes 1%, births move energy without creating it, and the individuals who die
take positive stores with them (at least 0.99 × 25 − 3 − 1.5 = 20.25). Since E(0) = 200,000, E stays at or below
200,000, and since every living individual has S ≥ 25 after the step, **N ≤ 8,000 at every step, whatever the
strategies do.** This is a sufficient condition, not a necessary one: in the screen, populations at u = 2.5 also
stayed finite over 40,000 steps, while at u ≤ 1 (and at u = 2 with full cooperation) cooperative populations
passed 20,000 individuals within 76-4,634 steps. **Extinction cannot happen either:** all 100 catches go to living
individuals, and one with S ≥ 25 that gets a catch ends the update at 0.99 × 25 + 20 − 3 − 1.5 = 40.25 or more, so
N ≥ 1.

- **The step, in order:**
  1. Pairing (below) and rung 3's six turns, unchanged.
  2. Food: K = 100 integers in [0, N) from the food stream; individual i gets L times the number of draws that name
     it. With N = 0 there is no draw (the run has already ended, below).
  3. Store update: S ← ((1 − δ) S + food − u) + π, with π the step's gift balance.
  4. The history entry (shares, cooperation rate, fitness statistics, and now N before the step's deaths and
     births, `N_before`), which the endpoints use, as in every earlier rung (shares over everyone alive at the
     turns, including those about to starve). The cooperation rate is gives / donor acts of the step, and 0 when
     there were no donor acts (rung 3's rule).
  5. Starvation: every individual with S < σ dies (the set fixed at this moment). Its records are deleted from
     every memory, its own memory is deleted, and its pair is broken.
  6. Births: every surviving individual with S ≥ R, in increasing index order, gives birth once: the parent pays κ
     (so it keeps at least σ), then one mutation draw (and one offset draw if it mutates) from the main stream.
     The newborn gets store κ, age 0, the parent's lineage and (possibly mutated) strategy, an empty memory and no
     partner. Newborns do not give birth in the step they are born (their store κ is below R anyway). A parent
     gives birth at most once per step, whatever its store. The parent keeps its memory, pair and age.
  7. `N_after` (after deaths and births) is recorded; the guards below are checked here, every step, including
     step 50,000.
- **Individuals and indices.** The living individuals are kept in a fixed order: starvation removes the dead and
  keeps the order of the survivors; newborns are appended at the end in the order of their parents. Records,
  pairs and memories follow individuals, not positions. (How the code stores this is an implementation choice; the
  tests must show the rules above.)
- **Pairing.** With w > 0: each pair of the previous step whose two members are both alive stays together with
  probability w = 0.9 (one main-stream draw per such pair, in pair order). The free pool is, without duplicates:
  the members of the pairs that were not kept, in pair order; then every other living individual without a
  partner (survivors of pairs broken by a death, the previous step's unpaired individual, newborns), in index
  order. If the pool is not empty it is shuffled with one permutation from the main stream and paired in order;
  with an odd pool the last individual has no partner this step and makes and receives no gifts. The step's pairs
  are the kept pairs followed by the new ones. With w = 0 (the p0 arm) every step pairs all living individuals
  from one permutation of the whole population (rung 6b's branch: no persistence draws), the last one unpaired
  when N is odd. Memory insertion, eviction and the re-meeting counters are rung 6b's.
- **Guards.** By the bound above N stays between 1 and 8,000 and E at or below 200,000; both are checked every
  step (on `N_after` and the stores after the step), and a violation stops the run with no verdict for the rung
  (it would mean the code does not follow the rules). Extinction handling is kept defensively: a run whose
  `N_after` were 0 would end, count as one of the 100 runs and fail the endpoints, with its termination step and
  empty share fields recorded; under the registered rules it cannot occur, so it is tested only with a deliberately
  altered fixture.
- **The shuffled control:** rung 9a's (a reciprocal read uses the actor's record of a random other remembered
  partner, candidates in current index order, one shuffle-stream draw, none when there is no candidate), on the
  same population rules. It remains a broad ablation of the dyadic state, not of partner identity alone, and its
  strength now depends on the demography (deaths delete records, newborns start with empty memories, population
  size changes re-meeting); the diagnostics below report this.
- **Arms:** test, shuffled-memory control, p0 (persistence 0; reported, no bar) and unconditional sharing (start
  100% ALLC; reported, no bar). All start at N = 2,000 with stores κ and rung 9a's start mixes.
- **Horizon:** 50,000 steps, as before. Turnover is no longer fixed: the screen gives about 125-245 turnovers per
  50,000 steps in a cooperative population and about 940 in a defecting one (25 from the usual replacement in rungs
  6a-9a, about 34 in rung 9a's control with its starvation deaths), so the evolutionary exposure per run is 5-30
  times larger. The mutation probability per birth stays 0.01. Cumulative births, mutations, deaths and
  individual-steps are reported.
- **Endpoints and pass rule:** unchanged (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25, from history entry
  50,000; shares over the individuals alive at the turns of that step). A run that went extinct (not expected)
  does not meet them. Met if the test arm
  meets all endpoints in ≥ 80/100 runs and the shuffled control in ≤ 20/100.
- **Reported (no bar, exploratory):** `N_before` in every history entry and `N_after` every step; their means over
  the last 10,000 steps, minima and maxima, and the final values; secondary endpoint diagnostics that do not change
  the verdict: the shares after the final step's deaths and births, the number of paired individuals and donor acts
  in the final step, and the cooperation rate pooled over the last 1,000 steps; for the control's strength, over
  the run and over the last 10,000 steps: the default-read fraction, the mean number of redirect candidates,
  memory occupancy, the re-meeting counters, and pairs broken by a death; extinctions (expected none); births and starvation deaths per step, and per 1,000 individual-steps
  by strategy (parent strategy before mutation for births, strategy at death for deaths); the share of individuals
  at or above R at the birth step, per strategy; age at death and lifetime births of the individuals that died
  (mean and distribution by strategy); the unpaired individual-steps; food per individual-step by strategy;
  mutations; turnovers (deaths divided by mean N); gift-store histograms and the thinned share history (now with
  N) as in rung 9a; for condition 1, starvations of individuals that executed a give, or had a negative balance, in
  the step of death (associations, not causes).
- **Frozen configuration:** rung 9a's test literal (at its run commit `7695196`) with one added key, `upkeep` = 3.0,
  and rung 9a's two keys at their values (`starvation_line` = 25.0, `eligibility_margin` = 25.0, the bar R). The
  population rules belong to the new classes; the run checks class names and a fingerprint of the configuration.
- **Validation (otherwise no verdict):**
  - population: 1 ≤ `N_after` ≤ 8,000 every step; `N_after` = `N_before` − deaths + births every step; the final N
    = 2,000 − total deaths + total births; the strategy counts move exactly by deaths (strategy at death) and births
    (strategy after mutation) every step, and mutation inflows and outflows add up;
  - energy: every step the total store after the update equals 0.99 × the total before + food − u N + the sum of the
    gift balances; deaths remove exactly the dead individuals' stores; births leave the total unchanged; after the
    step every living store is at least σ, finite, and the total at most 200,000;
  - individuals: births per strategy add up to the births and deaths per strategy to the deaths; mutations ≤
    births; every pair has two living, distinct members and nobody is in two pairs; no memory holds a dead
    individual or more than M partners;
  - the run: the final history entry is step 50,000 (extinction cannot occur); the shares of every history entry
    add up to 1; no NaN or infinite value in any row field that must be a number; food is K × L = 2,000 units every
    step; the realized failure rate and the gift-store counts as in rung 9a.
  - Retired (they assume a fixed N or the Moran draw): parent draws, funded and unfunded births, self-replacements,
    fallback draws, barred shares at the usual draw, young parents at the draw, refills, the fixed-N identities
    of individual-steps (now the sum of N over the steps) and the end-versus-last-entry count bound of rung 9a.
- **Prediction from the screen** (`rung10_population/THEORY_SCREEN_RUNG10.md`):
  - With u ≤ 1 the cooperative reference populations passed 20,000 within 223 steps; with u = 3.0 the screen gives
    N ≈ 1,500 for test-arm-like gift balances, ≈ 2,200 at full cooperation and ≈ 480 with no gifts (reference
    values for fixed balances, not predictions for the model).
  - Selection conditional on fixed income distributions: in a 95/5 mix with rung 9a's test-arm balances held fixed
    (reciprocators 2.5, ALLD 1.35 per step), ALLD was gone by step 173 in 6 of 6 runs. This shows that a fixed
    income difference of that size is selected strongly under these demographic rules; it does not show that
    reciprocity produces that difference here, nor whether ALLD is removed mainly by starvation or by fewer births.
  - Qualitative hypothesis: the test arm meets the endpoints and the control fails. No prediction for the p0 and
    unconditional arms or for population sizes: the screen has no partners, memory, mutation or control, and does
    not show drift in a population of a few hundred.
- **What it adds and what it does not:** the population size and its composition now follow energy, and every
  death is a starvation death, as in PPG. A result is about the combined package; it does not attribute an effect
  to a variable population size as such. Gifts still create energy, so the population size of a cooperative arm is
  partly the product of that imposed conversion. Space, movement and local births come at rung 11.
- **Test:** seeds 1300-1399 (fresh), paired across the four arms. Attempt rule as before.
- **Cost:** per step about rung 9a's at N ≈ 1,500-2,200 and less at N ≈ 500, plus the cost of removing and adding
  individuals (memory, pairs). To be measured before the run against rung 9a on the same seed. Rung 9a's four
  corresponding arms took about 13-28 min per run. **Measured 2026-12-04** (seed 12950, 3,000 steps, the eight runs
  in parallel, another project's run on the machine): test 1.31 × rung 9a's test arm (N 1,518 at step 3,000),
  control 0.26 × (N 483), p0 1.13 × (N 1,699), unconditional 0.39 × (N 792 at step 3,000; it may grow later). About
  6-9 hours expected for the 400 runs on 16 processes at the current load.
- **Implementation (2026-12-04):** `rung10_population/model.py`, `run.py` and `tests/test_rung10.py` (59 tests).
  The model keeps rung 6b's bounded memory with the same rules but per individual (records keyed by a unique
  individual id, with the set of holders of each id) instead of in N × N matrices, so that individuals can be
  removed and added cheaply; on rung 9a's classes at fixed N this layer reproduces rung 9a exactly (history,
  strategies, stores, ages, records in memory order, counters and all three random streams; tested in all four
  arms). The shared `last_action` / `last_payoff` matrices, written but never read since rung 6b, are replaced by
  a write-only stand-in. Every step the model checks the food total, the history entry, the energy balance through
  the store update, the deaths and the births, N after = N before − deaths + births, the strategy counts against
  deaths, births and mutation flows, the stores (≥ σ, finite, total ≤ 200,000), N ≤ 8,000, and the identity of
  arrays, pairs, records and holders; a violation stops the run with no verdict. After a Codex code review
  (gpt-6.1-sol, medium) and a targeted re-review: energy is checked through deaths and births (not only the store
  update), the per-step identity checks were added to the model (they were in the tests only), the validator checks
  every count's type and sign, the ranges of the fractions and the nested logs, and the mutation flows; late
  re-meeting counters, the age-at-death distribution and per-step birth and death rates were added; windows after an
  early termination use observed steps; and tests were added for each.
- **Implementation tests** (unregistered seeds, before the run): scripted steps for the order of the step (food over
  the living, upkeep in the update, history before deaths, starvation, births in index order, parent cost, newborn
  state, mutation and offset draws); energy accounting through leak, food, upkeep, gifts, deaths and births;
  identity: several simultaneous deaths that shift indices, after which every surviving record keeps its owner,
  content and recency, no newborn inherits a record, and parents keep memory, pair and age; boundary cases: stores
  exactly at 25 and 125, a parent above 225 giving birth once, populations of 1, 2 and an odd size, unchanged
  survivor order, no duplicates in the free pool; the pairing rule in the w > 0 and w = 0 branches; the guards and
  the extinction path (altered fixture); the shuffled control's reads on a changing population; repeatability and
  the separate food, shuffle and main streams in the test, control and p0 classes; the validator's rejections
  (including NaN and infinite values and wrong count transitions); the runner's frozen literal and production path
  with a stand-in model. With no gifts (all ALLD, no mutation), a short run must match a store-only reference
  implementation of the same rules on the same food draws.

## Rung 11a: a grid with random movement (pre-registration)

**Status: draft 2026-12-05 at the user's request, after rung 10's result and rung 9b's re-screen and pilot (rung 9b
stays deferred, so gifts still create energy); revised the same day after a Codex review (gpt-6.1-sol, medium)
and a targeted re-review; agreed by the user 2026-12-05. Result 2026-12-05: **met** (test 100/100, shuffled
control 0/100; reported as consistent with direct reciprocity); see `RESULTS.md`, section "Rung 11a".**

**What it is:** rung 10's model with space. Individuals live on a grid, move at random, and pair with someone near
them; a pair lasts as long as the two stay near each other and alive. The partner persistence draw (w = 0.9) is
removed. Newborns are placed on a random cell (global births). Food is still dealt to random living individuals
(local food is rung 12). Everything else is rung 10 (b = 1.5, c = 0.5, failed help e = 0.05, mutation 0.01 per
birth, memory M = 5, store leak 0.01, upkeep 3, starvation below 25 not refilled, births at S ≥ 125 paying 100,
food 2,000 per step in catches of 20).

**A spatial encounter package: a registered exception to the one-ingredient rule.** The change combines positions,
strategy-independent random movement, matching restricted to nearby individuals, and partner retention that comes
from staying near each other instead of a draw. Each part can change selection (how long partnerships last, how
often former partners meet again, how many individuals go unpaired), so changes against rung 10 are attributed to
the package, not separately to proximity, movement, partnership duration or re-meeting.

**The new rules** (theory screen: `rung11a_grid/THEORY_SCREEN_RUNG11A.md`):
1. **Grid:** a torus of L × L = 30 × 30 cells (new key `grid_side` = 30); any number of individuals per cell.
2. **Movement:** at the start of every step, each individual, with probability m = 0.2 (new key
   `move_probability`), moves one cell to one of its 4 von Neumann neighbours (uniform), independently of its
   partner.
3. **Pairing after movement:** a pair of the previous step whose members are both alive and within wrapped
   Chebyshev distance 1 of each other (the same cell or one of the 8 around it) stays together. Every other living
   individual is free. The free individuals are visited in a random order; each that is still unpaired picks
   uniformly one free, unpaired individual within distance 1, if there is one; otherwise it is unpaired this step
   and makes and receives no gifts. Memory insertion, eviction and the re-meeting counters are rung 6b's, applied
   to these kept and new pairs.
4. **Births:** a newborn is placed on a uniformly random cell (and, as in rung 10, starts with store 100, no
   partner and an empty memory). Parents keep their positions.
5. **Random numbers and order (frozen):** a new space stream `space_rng = default_rng([seed, 3])`.
   - After rung 10's initialization, draw all initial x coordinates, then all y coordinates, uniformly in
     [0, 30).
   - Each step: one movement uniform per living individual in index order; then, for the movers in increasing
     index order, one direction index each, directions ordered [(1, 0), (−1, 0), (0, 1), (0, −1)]; positions
     modulo 30.
   - Previous pairs are inspected in their list order and kept with their orientation. The free individuals, in
     increasing index order, get one space-stream permutation; each visited individual that is still unmatched
     lists every other free, unmatched individual within distance 1 in increasing index order and, if the list is
     not empty, picks one with one integer draw; the new pair is (visitor, chosen). The step's pairs are the kept
     pairs followed by the new ones in the order formed.
   - At starvation, survivors' coordinates are compacted with their other arrays (rung 10's order). After rung 10's
     births and mutation draws, the newborns' x coordinates and then their y coordinates are drawn in append order.
   - The main stream keeps the first-donor draws, failed help, GTFT's forgiveness and mutation; the food stream and
     the shuffled control's stream are unchanged.
   (The screen enumerated candidates by cell lists; the order above gives the same sampling distribution.)

**Why these values:** in the screen (positions and memory only, independent deaths with an expected count of 8 per
step) movement probability 0.2 kept 0.881-0.886 of the surviving pairs per step across the settings screened,
comparable to rung 10's draw w = 0.9. At L = 30 and N = 1,530 the screen's mean completed partnership lasted 8.1
steps; rung 10's test data give about 9.2 pair-steps per new pair. These are comparable, not matched: partnerships
are about 12% shorter here. L = 30 is the smallest grid screened and leaves the fewest individuals unpaired (about
4% of a test-like population, N ≈ 1,530, and 13% of a control-like one, N ≈ 480; larger grids leave more). Former
partners meet again more often than in rung 10 (3.7-8.5% of new pairs, against 0.7-1.4%), because space keeps them
nearby. The values are pragmatic choices, not an optimization or a demonstrated equivalence to rung 10.

- **The step, in order:** movement; pairing (rule 3); rung 3's six turns; food; store update; history entry (with
  `N_before`); starvation; births (placed at random); guards. Newborns first move and interact in the next step.
  Rung 10's energy bound (N ≤ 8,000, total store ≤ 200,000) and its no-extinction argument are unchanged: space
  moves no energy, and an unpaired individual is treated like the odd one out of rung 10.
- **The shuffled control:** rung 10's (a reciprocal read uses the actor's record of a random other remembered
  partner, one shuffle-stream draw), unchanged. Former partners now meet again more often, so memory occupancy,
  default reads and the set of redirect candidates may change; the screen has no actions and cannot say whether the
  control becomes stronger or weaker. These diagnostics are reported, as in rung 10.
- **Arms:** test; shuffled-memory control; "rematch" (no pair is kept: every step all living individuals are free
  and are matched by rule 3; immediate re-pairing with the previous partner is allowed; memory is kept; the spatial
  counterpart of rung 10's p0 arm; reported, no bar); unconditional sharing (start 100% ALLC; reported, no bar).
  All start at N = 2,000 with stores 100 and rung 10's start mixes.
- **Horizon:** 50,000 steps, as in rung 10.
- **Endpoints and pass rule:** unchanged (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25 from history entry
  50,000; met if the test arm meets all three in ≥ 80/100 runs and the shuffled control in ≤ 20/100). The
  cooperation endpoint is gives per donor act, which leaves out unpaired individuals; gives and donor acts per
  individual-step are reported next to it.
- **Reported (no bar, exploratory):** everything rung 10 reports, plus:
  - retention: kept pairs divided by surviving previous pairs (members both alive), pooled over the run and over
    the last 10,000 steps (0 by construction in the rematch arm);
  - same-dyad contact spells: a spell continues while the same two individuals are paired on consecutive steps
    (also through immediate re-pairing); completed spell lengths (mean and distribution), spells still running at
    the end counted separately; spells ended by a death, by a move, or (rematch) by the matching; immediate
    re-pairings reported apart from re-meetings after a separation;
  - unpaired share: unpaired individual-steps divided by individual-steps, overall and per strategy (that
    strategy's individual-steps);
  - the re-meeting counters (as rung 6b), memory occupancy, default-read fraction and redirect candidates;
  - **assortment**, every 1,000th step after movement and before pairing: for each reciprocator and each ALLD
    individual with at least one other individual within distance 1, the share of reciprocators among those others
    (focal excluded); the means for reciprocator and ALLD focals, the counts of focals and of isolated focals, and
    the population share of reciprocators excluding the focal; an empty category is marked unavailable;
  - individuals per cell (mean and maximum).
- **Frozen configuration:** rung 10's test literal (at its run commit `8f50099`) with `grid_side` = 30 and
  `move_probability` = 0.2 added; `partner_persistence_probability` stays in the literal but is not read (the
  rematch arm is a separate class, not p = 0). The run checks class names and a configuration fingerprint.
- **Validation (otherwise no verdict):** rung 10's checks (energy, counts, identity, guards), plus:
  - immediately after matching and before the turns, from a snapshot of the previous surviving pairs and the
    positions after movement: every position an integer pair in [0, 30); every pair within distance 1; nobody in two
    pairs; the kept pairs are exactly the previous pairs whose members are both alive and within distance 1 (none
    kept in the rematch arm, although previous pairs may form again by matching); no two unpaired individuals within
    distance 1 of each other (the matching is maximal);
  - after deaths and births: the position arrays aligned with the other arrays, survivors' coordinates unchanged,
    newborns' coordinates on the grid and appended in parent order.
- **Implementation tests** (unregistered seeds, before the run): torus wrapping, several individuals in a cell,
  isolated individuals, maximal matching, immediate re-pairing in the rematch arm, simultaneous deaths that shift
  indices (positions follow individuals), newborn placement and timing, memory eviction and deletion, the frozen
  draw schedule, and repeatability of all four streams.
- **Prediction from the screen:** retention about 0.88 per step; unpaired about 4% in the test arm and 13% in the
  control if their populations stay near rung 10's (the test arm's gift income falls with the unpaired share, so its
  N may be a little lower). Qualitative hypothesis: the test arm meets the endpoints and the control fails. No
  prediction for the rematch and unconditional arms or for assortment.
- **How to read a result:** the arms differ in population size and so in density, which changes who is unpaired
  and how often partners meet; population size, density, exposure and memory can feed back on each other. A result
  is read as an effect of the complete spatial encounter rules. Global births remove parent-local placement of
  offspring, but local interactions and store-dependent survival can still produce spatial assortment. A passing
  test/shuffled contrast would show dependence on intact dyadic state under these spatial rules; it would not
  exclude a joint contribution from spatial assortment. Unless a registered control closes that route, the result
  is reported as **consistent with** direct reciprocity under condition 2 of the definition. Strategy-dependent
  movement (mobile defectors) is excluded here; whether random movement allows exploitation before retaliation is
  not tested by the screen.
- **What it adds and what it does not:** encounters now come from proximity and movement instead of a persistence
  parameter, and remembered former partners are met again more often. Local births come at rung 11b, local food at
  rung 12.
- **Test:** seeds 1400-1499 (fresh), paired across the four arms. Attempt rule as before.
- **Cost:** about rung 10's per step plus the movement and matching (a loop over the free individuals, about
  10-20% of the population per step at m = 0.2). To be measured before the run against rung 10 on the same seed.
  The implementation needs coordinated changes to pairing, to the compaction and appending in rung 10's
  demography, and to the identity checks, not only a new pairing method.
  **Measured 2026-12-05** (seed 14950, 3,000 steps, the eight runs in parallel, load about 8): test 1.00 × rung
  10's test arm (N 1,394 at step 3,000, rung 10 1,532), control 1.34 × (N 467), rematch 1.16 × rung 10's p0 arm
  (N 1,515), unconditional 1.19 × (N 1,332). About 3-5 hours expected for the 400 runs on 16 processes.
- **Implementation (2026-12-05):** `rung11a_grid/model.py`, `run.py` and `tests/test_rung11a.py` (44 tests).
  `GridMixin` replaces rung 10's pairing and adds the positions to its demography; everything else is rung 10's
  code. A test replays a grid run's pairs through rung 10's classes (test, rematch and shuffled) and reproduces it
  exactly (strategies, stores, records, history, main and food streams), so the grid changes only who is paired
  with whom. After a Codex code review (gpt-6.1-sol, medium) and a targeted re-review: re-pairings within the same
  step are counted from the previous step's pairs (the inherited `immediate_repairs` counter also counts a reunion
  after a gap and is reported as it is), assortment is sampled at steps 1,000, ..., 50,000, the maximality check
  uses the pairs themselves and checks the partner array against them, and the validator checks every reported
  rate against its counts and donor acts = 3 × paired individual-steps.

## Rung 11b: local births (pre-registration)

**Status: agreed by the user 2026-12-06 after review (drafted the same day at the user's request, after rung 11a's result, and revised after
a Codex review (gpt-6.1-sol, medium) and a targeted re-review). Changes after the review: c / b = 1/3
treated as a benchmark only; endpoint E2 (cooperation alone) added for the shuffled arms; full outcome table;
the design described as a test of sensitivity to memory shuffling, not a separation of kin and network routes;
matching draws named in the frozen schedule; diagnostic timing, partner assortment and shuffled-source diagnostics
specified; tests extended. Result 2026-12-06: **met** (both test arms 100/100, both shuffled arms 0/100 on E1 and
E2; reported as consistent with direct reciprocity under both birth rules); see `RESULTS.md`, section "Rung 11b".**

**What it is:** rung 11a's model with offspring placed on the parent's cell instead of a random cell, run as a
2 × 2: memory intact / shuffled × random / parent-cell births. Everything else is rung 11a (30 × 30 torus, movement
probability 0.2, pairs kept while within distance 1, random-neighbour matching, food dealt to random living
individuals, gifts that create energy with b = 1.5 and c = 0.5, rung 10's demography).

**What the 2 × 2 tests:** maintenance of cooperation and its sensitivity to memory shuffling under two birth rules.
Local births let relatives live next to each other, which can open kin and network routes (Hamilton; clustering of
givers). The shuffled-memory control asks whether cooperation survives when records are read against the wrong
partner; it is required to fail under both birth rules, and the test arm to pass under both. The design does not
separate kin from network effects, and it does not exclude a joint contribution (cooperation that needs both
intact memory and spatial structure would still fail when memory is shuffled). A result is therefore reported as
consistent with direct reciprocity, not as independence from relatedness or clustering.

**The new rule** (theory screen: `rung11b_local_births/THEORY_SCREEN_RUNG11B.md`):
1. **Birth placement** (new key `birth_placement`, values `"random"` and `"parent_cell"`): with `"random"`, rung
   11a's rule unchanged; with `"parent_cell"`, each newborn takes its parent's coordinates after the starvation
   compaction (parents keep their positions), and no newborn-position draw is made. Newborns are appended in
   parent order (rung 10: eligible survivors in compacted index order), so newborn k sits on the cell of the k-th
   parent. Nothing else about births changes (store 100, no partner, empty memory; the newborn first moves and
   interacts in the next step). The implementation snapshots the eligible parents' coordinates (and family, uid
   and strategy) with rung 10's survivor and eligibility masks before the birth costs are deducted, and does not
   call rung 11a's position draws.
2. **Family labels (diagnostic only):** each individual carries a family; a newborn inherits its parent's family
   unless its strategy mutated (in this model a mutation always changes the strategy), in which case it founds a
   new family. Initial individuals each found their own family. Families are never read by the dynamics and
   consume no random draws.

**Why these values:** in the screen (positions, pairing and families only, neutral demography at rung 11a's
measured densities and turnovers) placement on the parent's cell gave a family-identity assortment among partners
of 0.027-0.028 at the test-like setting (N = 1,390) and 0.21 at the control-like one (N = 482, also 3.4 times the
per-capita death rate), at m = 0.2; a random cell of the parent's 3 × 3 block gave 0.022 and 0.17; random placement
gave none. For reference, in an additive donation game with fitness effects proportional to payoffs, giving that
ignores the partner pays through relatedness when r > c / b = 1/3. This model is not such a game (c and b are
energy, which reaches survival and births through leaks and thresholds), so 1/3 is a benchmark, not a threshold
established for this model. The parent's cell is the stronger of the two local rules screened and needs no random
draw. Movement stays at 0.2 (one change per rung); at m = 0.05 the control-like values reached 0.48 (cell) and 0.36
(block), so the result will be conditional on rung 11a's movement.

- **Arms** (all on seeds 1500-1599, paired across arms; N = 2,000 at the start with stores 100 and rung 10's start
  mixes; classes frozen in the runner):
  - registered: test, random births (`GridTest`, rung 11a's model on fresh seeds); shuffled, random births
    (`GridShuffled`); test, parent-cell births (`LocalTest`); shuffled, parent-cell births (`LocalShuffled`);
  - reported, no bar: an ALLC start with parent-cell births (`LocalTest`, start 100% ALLC; it evolves with
    mutation and is not a permanently unconditional population). Rung 11a's rematch arm is not repeated.
- **Horizon:** 50,000 steps.
- **Endpoints** (from history entry 50,000):
  - E1, reciprocal maintenance (as on every rung): cooperation ≥ 0.60, reciprocal ≥ 0.50 and ALLD ≤ 0.25;
  - E2, memory-independent cooperation (new, applied to the shuffled arms): cooperation ≥ 0.60, whatever the
    strategy mix (it catches an ALLC-rich cooperative population, which fails E1).
- **Pass rule:** met if both test arms meet E1 in ≥ 80/100 runs **and** both shuffled arms meet E1 in ≤ 20/100
  and E2 in ≤ 20/100. The counts per arm are reported as they are (up to 20/100 shuffled runs may still cooperate).
- **Outcomes:**

  | Test arms (E1 ≥ 80) | Shuffled arms (E1 and E2 ≤ 20) | Verdict and reading |
  | --- | --- | --- |
  | both | both | met: consistent with direct reciprocity under both birth rules |
  | both | random only (parent-cell above) | not met: maintenance enabled by parent-cell births under shuffled memory; mechanism unresolved (kin, network or encounter changes) |
  | both | parent-cell only (random above) | not met: shuffled maintenance under random births, against rungs 1-11a; reported as an unexpected result to investigate |
  | both | neither | not met: cooperation maintained without intact memory under both birth rules |
  | one or none | any | not met; the birth rule(s) under which a test arm failed are reported, with the shuffled counts |
- **Reported (no bar, exploratory):** everything rung 11a reports (encounters, spells, unpaired share, re-meeting,
  neighbour assortment every 1,000 steps, population, births and deaths by strategy, stores, control diagnostics),
  plus, all measured immediately after matching and before the turns:
  - family-identity assortment r = (P(same family) − Q) / (1 − Q), Q the probability that two distinct random
    living individuals share a family at that step (undefined if Q = 1 or N < 2; negative values valid): over
    pair-steps (pooled over the run and over the last 10,000 steps) and over newly formed pairs, with the raw
    counts and Q-sums saved; over all pairs within distance 1 every 1,000 steps; Q and the number of families
    every 1,000 steps;
  - the share of pair-steps that are parent and offspring;
  - partner strategy assortment: per focal strategy, the share of its partners (pair-steps) that are
    reciprocators, ALLC and ALLD, against the population shares at those steps; per focal strategy, the share of
    its partners of its own family;
  - in the shuffled arms (measured at each actual redirected read during the turns, not after matching, from the
    source chosen by rung 10's existing draw and the records at that instant, with no extra draws): the share whose
    source partner is of the current partner's family, and the share whose redirected record equals the actor's own
    record of the current partner where one exists.
- **Frozen configuration:** rung 11a's literal (at its run commit `3ade3a5`) with `birth_placement` added; the
  random-birth arms use `"random"`, the parent-cell arms `"parent_cell"`. Class names and configuration
  fingerprints are checked by the runner.
- **Random numbers (frozen):** rung 11a's streams and order. In the parent-cell arms the space stream draws the
  initial positions, movement and the matching (permutation and neighbour choice), with the newborn-position draws
  omitted. The random-birth arms are rung 11a's model and draw schedule unchanged.
- **Validation (otherwise no verdict):** rung 11a's checks; in the parent-cell arms, every newborn's coordinates
  equal its parent's after compaction; family labels aligned with the other arrays through compaction and births,
  a newborn's family equal to its parent's exactly when its strategy equals its parent's; every reported ratio
  checked against its saved counts.
- **Implementation tests** (unregistered seeds): placement with several parents in a step, deaths shifting
  indices, and a newborn whose strategy mutated; no newborn-position draw in the parent-cell arms; the random-birth
  arms identical to rung 11a on the same seed in every stream; family diagnostics consuming no draws; family
  inheritance and new families at mutation; the relatedness, partner-assortment and shuffled-source estimators on
  hand-built populations; the verdict function on every row of the outcome table, including an ALLC-rich
  cooperative shuffled arm; repeatability.
- **Prediction (heuristic):** family-identity assortment among partners about 0.03 in the test arms with
  parent-cell births and about 0.2 in the shuffled arm with parent-cell births if its population stays near 480 (0
  with random births). Qualitative hypothesis: both test arms meet E1, and both shuffled arms fail E1 and E2. The
  screen has no strategies, energy or store-dependent births, so a shuffled parent-cell pass would not contradict
  it. No prediction for the ALLC-start arm.
- **How to read a result:** the test-arm contrast between birth rules shows what parent-cell births change when
  memory is intact; the shuffled arms show whether cooperation is maintained without intact memory under each
  rule. Arms differ in density, which changes relatedness, unpaired exposure and re-meeting together; differences
  between birth rules are attributed to the birth rule in this spatial setting (m = 0.2, L = 30, global food), not
  to relatedness as such.
- **Cost:** about rung 11a's per arm (parent-cell placement removes two draws per newborn; the diagnostics add
  work per pair). Five arms of 100 runs: about 8-9 hours on 16 processes by rung 11a's 406 minutes for four arms.
  To be measured with the diagnostics before the run.

  **Measured 2026-12-06** (unregistered seeds 14950-14952, 5,000 steps, the five arms and rung 11a's test,
  shuffled and unconditional arms side by side, 24 runs in parallel, diagnostics on, every row passing the body and
  family validators): per run, random-birth test 1.04 × rung 11a's test arm, parent-cell test 1.03 ×, ALLC start
  1.02 ×; random-birth shuffled 0.92 × rung 11a's shuffled arm, parent-cell shuffled 0.91 ×. With rung 11a's
  recorded run times (test 992 s, shuffled 259 s per run) that is about 6 hours for the 500 runs on 16 processes
  (the earlier 8-9 hours counted rung 11a's slow rematch arm, which is not repeated here). On these seeds the
  random-birth arms reproduced rung 11a's population and cooperation exactly.

Rungs 11 onward are written as pre-registrations one at a time, after the previous rung's result.

## Rung 11c: slower movement, a side rung (pre-registration)

**Status: run 2026-12-07, not met (second row of the outcome table, as predicted: test arms 100/100, shuffled
arm 0/100 with random births and E1 92/100, E2 96/100 with parent-cell births); see `RESULTS.md`, section
"Rung 11c". Agreed by the user 2026-12-06 (drafted the same day at the user's request, after rung 11b's result;
the user chose to run the rung rather than record the pilot as a note; runner and tests written after the
agreement). A pilot screen with rung 11b's model was run first
(`rung11c_slow_movement/SCREEN_RUNG11C.md`); the prediction below is informed by it. Revised the same day after
a Codex review (gpt-6.1-sol, medium): E2 no longer called memory-independent; the outcome rows and the partial
case stated with counts instead of "maintained"; a not-met result read as no specific attribution to intact
partner-indexed memory, not as absence of direct reciprocity; the share-history counts distinguished from E1;
the pilot's role in choosing m = 0.05 stated; minimum 0.759.**

**What it is:** rung 11b's model and 2 × 2 (memory intact / shuffled × random / parent-cell births) with the
movement probability lowered from 0.2 to 0.05. Nothing else changes (30 × 30 torus, pairs kept while within
distance 1, random-neighbour matching, food dealt to random living individuals, gifts that create energy with
b = 1.5 and c = 0.5, rung 10's demography). The model code is rung 11b's; only the configuration value differs.

**Why a side rung:** rung 11b's result is conditional on movement 0.2, where relatives mix quickly (family-identity
assortment among partners 0.014 with intact memory and 0.109 with shuffled memory). This rung asks whether the
shuffled-memory control still fails when relatives stay together longer. It adds no ingredient on the way to the
predator-prey-grass ecology; it marks how far rung 11b's conclusion reaches. Whatever the outcome, rungs 0-11b
stand, and the next ingredient rung (12, grass) is planned on rung 11b at movement 0.2 unless the user decides
otherwise.

**What the pilot screen showed** (rung 11b's model at m = 0.05, unregistered seeds 14960-14962, 50,000 steps,
three runs per arm; exploratory):
- with parent-cell births the shuffled arm met E1 in 3/3 runs (cooperation 0.72-0.74, ALLD 0.11-0.13, N about
  1,000), with large fluctuations on the way;
- with random births the shuffled arm collapsed in 3/3 (cooperation at most 0.02);
- both test arms met E1 in 3/3, with more ALLC than at m = 0.2 (0.11-0.24) and a reciprocal share of at least
  0.76 (minimum 0.759);
- family-identity assortment among partners in the parent-cell shuffled arm was about 0.21, below the benchmark
  c / b = 1/3 (the neutral screen's 0.48 assumed a population of 482; here it about doubled);
- at m ≤ 0.02 (10,000 steps) the test arm's reciprocal share came near or below E1's 0.50, so those rates are not
  proposed.

- **Arms** (seeds 1600-1699, paired across arms; N = 2,000 at the start with stores 100 and rung 10's start
  mixes; rung 11b's classes): test, random births (`GridTest`); shuffled, random births (`GridShuffled`); test,
  parent-cell births (`LocalTest`); shuffled, parent-cell births (`LocalShuffled`). All four registered. Rung
  11b's ALLC-start arm is not repeated (it had no bar and adds about a quarter to the cost).
- **Horizon:** 50,000 steps.
- **Endpoints** (rung 11b's, from history entry 50,000): E1, reciprocal maintenance (cooperation ≥ 0.60,
  reciprocal ≥ 0.50 and ALLD ≤ 0.25); E2, cooperation ≥ 0.60 whatever the strategy mix, applied to the shuffled
  arms (rung 11b called it memory-independent cooperation; shuffled individuals still read records, so it shows
  cooperation under this redirection of reads, not independence from memory).
- **Pass rule** (rung 11b's): met if both test arms meet E1 in ≥ 80/100 runs **and** both shuffled arms meet E1
  in ≤ 20/100 and E2 in ≤ 20/100. The counts per arm are reported as they are.
- **Outcomes** (rung 11b's table, at m = 0.05):

  | Test arms (E1 ≥ 80) | Shuffled arms (E1 and E2 ≤ 20) | Verdict and reading |
  | --- | --- | --- |
  | both | both | met: consistent with direct reciprocity under both birth rules at m = 0.05 as well |
  | both | random only (parent-cell above) | not met: at m = 0.05 with parent-cell births, more shuffled runs than the control allows end cooperative (counts reported); in that setting this test cannot attribute the maintenance specifically to intact partner-indexed memory; mechanism unresolved (kin, network, encounter changes or information left in the redirected records) |
  | both | parent-cell only (random above) | not met: more shuffled runs than the control allows end cooperative under random births at m = 0.05 (counts reported); an unexpected result to investigate |
  | both | neither | not met: more shuffled runs than the control allows end cooperative under both birth rules at m = 0.05 (counts reported) |
  | one or none | any | not met; the birth rule(s) under which a test arm failed are reported, with the shuffled counts |

  E1 implies E2, so a shuffled arm is "above" exactly when its E2 count is 21 or more. "Above" means the
  control limit is exceeded, not that every run cooperates: the reading is stated with the actual E1 and E2
  counts, and a count between 21 and 79 is reported as endpoint success in part of the runs. The endpoints are
  read at step 50,000 only; no persistence over time is part of the verdict.
- **Reported (no bar, exploratory):** everything rung 11b reports (family-identity assortment over pair-steps, new
  pairs and near pairs, parent-offspring share, partner strategy assortment, shuffled-source diagnostics,
  encounters, population, births and deaths by strategy), plus, because the pilot's shuffled parent-cell arm
  fluctuated: per run, the number of the 41 share-history entries from step 10,000 to 50,000 with reciprocal
  ≥ 0.50 and ALLD ≤ 0.25, and cooperation pooled over the last 1,000 steps. The share history is recorded after
  births and deaths and has no cooperation rate, whereas E1 uses the shares before them, so these counts are not
  counts of E1 success over time.
- **Frozen configuration:** rung 11b's literal per arm with `move_probability` = 0.05; class names and new
  configuration fingerprints pinned in the runner, which also checks that rung 11b's own configuration and
  fingerprints are unchanged.
- **Random numbers (frozen):** rung 11b's streams and order, unchanged.
- **Validation (otherwise no verdict):** rung 11b's checks, with `move_probability` = 0.05 in every row.
- **Implementation tests** (unregistered seeds): the runner's arms differ from rung 11b's only in
  `move_probability`; rung 11b's runner and results are unchanged; a run at m = 0.05 reproduces the pilot screen's
  row for the same seed; the verdict function on every row of the outcome table, including a partial shuffled
  count; repeatability.
- **Prediction (from the pilot, three runs per arm; m = 0.05 was kept after seeing the pilot's outcomes, so the
  registered run is a replication of this setting on fresh seeds, not a test of a prediction made blind):** both test arms meet E1; the shuffled arm fails E1 and E2
  with random births and meets E1 with parent-cell births in most runs. Expected verdict: **not met**, second row
  of the table. Family-identity assortment among partners about 0.21 in the parent-cell shuffled arm and about
  0.025 in the parent-cell test arm.
- **How to read a result:** a not-met result in the second row would not be evidence against a contribution of
  direct reciprocity in the test arm, and the test and shuffled arms may still differ; it would show that at this
  movement rate the shuffled control no longer fails, so maintenance in that setting cannot be attributed
  specifically or exclusively to intact partner-indexed memory by this ladder's test. There are no arms at m = 0.2
  on these seeds, so the comparison with faster movement rests on rung 11b. The 2 × 2
  does not say which route keeps cooperation under shuffled memory (help reaching relatives, clusters of givers,
  or records that still carry local information when read against the wrong partner). Arms differ in density,
  which changes relatedness, unpaired exposure and re-meeting together. The result is conditional on L = 30,
  global food and parent-cell placement.
- **Why run it when the pilot already points one way:** the pilot is three runs per arm on unregistered seeds
  with a fluctuating state; the registered run gives the counts out of 100 and the diagnostics. If the user
  judges the pilot sufficient, the alternative is to record the pilot as an exploratory boundary note and not
  run the rung.
- **Cost:** not measured. Roughly rung 11b's four registered arms (about 4 hours on 16 processes), plus a
  slower parent-cell shuffled arm, whose population is about twice the collapsed control's: about 4.5-5 hours. To be
  measured before the run.

  **Measured 2026-12-06** (unregistered seeds 14970-14972, 5,000 steps, this rung's four arms and rung 11b's side
  by side, 24 runs in parallel, every row passing the body and family validators): per run, random-birth test
  0.94 × rung 11b's, parent-cell test 0.98 ×, random-birth shuffled 0.97 ×, parent-cell shuffled 1.81 × (its
  population was 864-1,047 at step 5,000 against 471-493). With rung 11b's recorded run times that is about 4
  hours for the 400 runs on 16 processes. (The registered run took 326 min.)
- **Implementation (2026-12-06, after the agreement):** `rung11c_slow_movement/run.py` and
  `tests/test_rung11c.py` (38 tests); no model code (rung 11b's classes). After a Codex code review (gpt-6.1-sol,
  medium) and a targeted re-review: the setup check pins the seed list, arms, horizon, start size and pass counts
  and checks that every registered configuration carries its own seed; a run stops if its configuration's seed is
  not the row's seed; a test that an invalid or incomplete batch writes no final output.

## Rung 12: food from local renewable grass (pre-registration)

**Status: run 2026-12-07 at `534cd35`, result met (`RESULTS.md`, section "Rung 12"; 305 min on 16 processes).
Agreed by the user 2026-12-07, with grass. A pilot screen with rung 11b's model was run first
(`rung12_grass/SCREEN_RUNG12.md`) with two candidate food rules, grass and catches that land on cells. The first
draft (2026-12-07, commit `899f711`, reviewed by Codex) proposed the catches; the user chose grass, as the ladder
plan has it, after seeing the pilot. This section is that draft rewritten for the grass rule, with the review's
points kept; model, runner and tests were written after the agreement. The prediction is informed by the pilot.**

**What it is:** rung 11b's model and 2 × 2 (memory intact / shuffled × random / parent-cell births, movement 0.2)
with one rule replaced: food no longer arrives as 100 catches of 20 units dealt to random living individuals; it
grows as grass on the cells of the grid and is eaten by the individuals standing on it. Nothing else changes
(30 × 30 torus, pairs kept while within distance 1, gifts that create energy with b = 1.5 and c = 0.5, rung 10's
demography).

**What the replacement carries with it** (one food mechanism, more than a change of location):
- income becomes smooth: every living individual eats a little in every step (regrowth is positive), where rung 8b's catches fed an
  individual in a few per cent of its steps;
- food eaten depends on density: grass on a cell without individuals grows only to the cap and the rest is lost,
  so a small population eats less than the possible regrowth (in the pilot the collapsed control ate about half);
- individuals sharing a cell share its grass (local competition, also between a parent and its newborn under
  parent-cell births);
- a standing stock: an individual that moves onto a rested cell gets up to the cap at once.
A pass or a fail is a statement about this whole mechanism, not about locality alone. The plan's rung 13a (prey
as food) is unchanged by this rung.

**The new rule (frozen):**
- Every cell holds an amount of grass, 0 at the start. A cell's index is x × 30 + y.
- In the step's food phase (rung 10's place: after the turns, with the positions of that step, before the store
  update): first every cell regrows g = F / 900 = 2000 / 900 units, up to the cap G = 20 (`grass_cap`; what
  exceeds the cap is lost). Then, on every cell with at least one individual, all of the cell's grass is eaten,
  split equally among the individuals on it, and the cell's grass becomes 0. Cells without individuals keep
  their grass.
- No random draws; the food stream is not used.
- The possible regrowth per step equals rung 11b's inflow (2,000 units). The cap equals rung 8b's catch size.
  Both values are those of the pilot and are not tuned.
- Checks. Every step the model checks: grass before + regrowth − eaten = grass after (residual at most 10⁻⁶),
  every cell within [0, G] before regrowth and after grazing, food handed out = grass removed, and every living
  individual eats a positive amount; otherwise it stops with no verdict. This
  replaces rung 10's per-step check "exactly 2,000 units" (which is satisfied by setting the step's expected
  inflow to the amount eaten). The runner's batch check inherited from rung 11a (food units = 2,000 × steps, in
  whole units) is replaced by: regrowth kept after capping + regrowth lost at the cap = 2,000 × steps; regrowth
  kept = eaten + standing at the end; eaten by strategy sums to eaten; every individual-step was fed; and the
  amount eaten is at least one cell's regrowth per step (also within the last 10,000 steps). The inherited whole-unit food counters are not used (the run stops
  if they are); float counters replace them.

- **Arms** (seeds 1700-1799, paired across arms; N = 2,000 at the start with stores 100 and rung 10's start
  mixes): test and shuffled, each with random and with parent-cell births. All four registered. No ALLC-start arm
  (as in rung 11c).
- **Horizon:** 50,000 steps.
- **Endpoints** (rung 11b's, from history entry 50,000): E1, reciprocal maintenance (cooperation ≥ 0.60,
  reciprocal ≥ 0.50 and ALLD ≤ 0.25); E2, cooperation ≥ 0.60 whatever the strategy mix, applied to the shuffled
  arms.
- **Pass rule** (rung 11b's): met if both test arms meet E1 in ≥ 80/100 runs **and** both shuffled arms meet E1
  in ≤ 20/100 and E2 in ≤ 20/100.
- **Outcomes:** rung 11c's table and counts-based readings (endpoint at step 50,000 only; a count between 21 and
  79 reported as endpoint success in part of the runs), with "with food from grass" in place of "at m = 0.05",
  and with the third row's "an unexpected result to investigate" dropped: this rung changes access to food, so
  shuffled cooperation under random births would be read like the other rows (this test cannot attribute the
  cooperation specifically to intact partner-indexed records as opposed to redirected reads). A met result is
  reported as consistent with direct reciprocity under both birth rules with food from grass.
- **Hard stop (agreed in advance):** a valid not-met result is recorded as a failure of this registered criterion
  at this setting, whichever part failed (a test arm, a shuffled arm or both); it is not claimed as a general
  limit. The food rule is then not tuned (no other regrowth, cap, movement rate or grid size) to obtain a pass,
  and any next step needs the user. A validation failure gives no verdict; it is fixed and the run repeated on
  the same seeds, and that is reported.
- **Reported (no bar, exploratory):** everything rung 11b reports, rung 11c's stability count, and for food:
  units eaten per step and grass standing after the food phase (means over the whole run and over the last 10,000
  steps), regrowth lost at the cap, food per individual-step by strategy (whole run; every individual-step is
  fed, which the validation checks), and the mean number of individuals on the cell per unit eaten (whole run).
- **Frozen configuration:** rung 11b's literal per arm plus `food_source` = "grass" and `grass_cap` = 20.0; new
  classes (`GrassGridTest`, `GrassGridShuffled`, `GrassLocalTest`, `GrassLocalShuffled`: the grass rule on rung
  11b's classes) and fingerprints (random-birth arms `8543389aa8bafc39`, parent-cell arms `02d4b3eeefc05230`)
  pinned in the runner, which also checks that rung 11b's configuration and fingerprints are unchanged.
- **Random numbers (frozen):** rung 11b's streams and order; the food stream makes no draws.
- **Validation (otherwise no verdict):** rung 11b's checks, with the grass balance above in place of the fixed
  inflow.
- **Implementation tests** (unregistered seeds): the rule on hand-built states (equal split, the cap, an empty
  cell that fills and is eaten by the first arrival, no random draws); the balance; a run reproduces the pilot's
  grass run for the same seed; the arms differ from rung 11b's only in the food rule and rung 11b's runner is
  unchanged; the verdict function on every row of the outcome table; the validator rejects altered food fields;
  an invalid or incomplete batch writes no final output; repeatability.
- **Prediction (from the pilot, three runs per arm, so not blind):** met. Both test arms meet E1 and both
  shuffled arms fail E1 and E2. Populations about 1,520 (test) and 260-290 (shuffled); eaten per step about 1,970
  (test) and 1,030-1,090 (shuffled). Family-identity assortment among partners about 0.002 (parent-cell test) and
  about 0.09 (parent-cell shuffled).
- **How to read a result:** as rung 11b, with rung 11c's wording for the control (intact partner-indexed records
  against reads redirected to other partners' records). A met result is consistent with direct reciprocity when
  food grows locally and is depleted by those who eat it; it does not separate kin from network effects. Gifts
  still create energy, and movement is still random (individuals do not search for grass). If the shuffled
  arm's population is again much smaller, as in the pilot, the arms differ in density and food per head as well as in
  memory. The result is conditional on L = 30, movement 0.2, regrowth 2.22 per cell and cap 20.
- **Cost:** not measured. The pilot's 24 runs (12 with this rule) took 19 minutes on 24 processes (wall clock
  noted at the run). Roughly rung 11b's four registered arms (about 4-5 hours on 16 processes); to be measured
  before the run.

  **Measured 2026-12-07** (unregistered seeds 14990-14992, 5,000 steps, this rung's four arms and rung 11b's side
  by side, 24 runs in parallel): per run, random-birth test 1.19 × rung 11b's, parent-cell test 1.11 ×,
  random-birth shuffled 0.54 ×, parent-cell shuffled 0.62 × (populations at step 5,000: about 1,500-1,540 in the
  test arms and 250-290 in the shuffled arms). With rung 11b's recorded run times that is about 4 hours for the
  400 runs on 16 processes; rung 11c's estimate made the same way was a third too low, so up to about 5.5 hours.
- **Implementation (2026-12-07, after the agreement):** `rung12_grass/model.py`, `run.py` and
  `tests/test_rung12.py` (67 tests). After a Codex code review (gpt-6.1-sol, medium) and a targeted re-review:
  the grass state is checked before regrowth as well as after grazing; the batch validation also requires that
  every individual-step was fed and that the amount eaten lies within its possible range (whole run and last
  10,000 steps); tests for invalid grass states, a broken balance, the order move, food, births and deaths, and
  the late-window boundary.

## Rung 13a: prey as food (pre-registration)

**Status: run 2026-12-07 at `7f42918` and met (test 100/100 under both birth rules; shuffled control 0/100 under
both on E1 and E2; 283 min on 16 processes); see `RESULTS.md`. Agreed by the user 2026-12-07 as drafted (commit
`87c9840`; a targeted Codex review of the draft found no material defects). Model, runner and tests were written after the agreement. Drafted at the user's request
after rung 12's result. Its pilot screen
already exists: the "packets" rule of rung 12's pilot (`rung12_grass/SCREEN_RUNG12.md`, three runs per arm) is
this rung's rule under another name, and the prediction below is informed by it. The text follows the first draft
of rung 12 (commit `899f711`, which proposed this rule and was reviewed by Codex then), with the points of that
review kept.**

**What it is:** rung 11b's model and 2 × 2 (memory intact / shuffled × random / parent-cell births, movement 0.2)
with one rule replaced: the 100 catches of 20 units per step are no longer dealt to random living individuals.
They appear as **prey** on uniformly random cells of the grid, stay there, and are caught by an individual (now a
predator) that is on the same cell. A prey is worth 20 units and goes whole to the one that catches it (a solo
hunt). Prey do not move, breed, eat or die (that is rung 13b). Nothing else changes (30 × 30 torus, pairs kept
while within distance 1, gifts that create energy with b = 1.5 and c = 0.5, rung 10's demography).

**Where it sits on the ladder.** As the plan has it, grass is dropped for the predators: this rung is built on
rung 11b's model, not on rung 12's. Against rung 11b the step is small (catches land on cells instead of on
individuals). Against rung 12 it changes the food rule again: income is lumpy again (in the pilot an individual
ate in 6.5% of its steps in the test arms), and the amount eaten no longer falls with density (the pilot's
collapsed controls also ate 2,000 units per step, from a larger standing stock of prey). Rung 12 found a slow
turnover in its test arms (about 20 turnovers in the run); the pilot did not record turnover for this rule, so it
is reported here without a prediction.

**What the replacement carries with it** (one food mechanism, more than a change of location): prey wait on empty
cells (a standing stock, caught later), and a predator's chance of a catch depends on where it is and on how many
share its cell (local competition), instead of being the same for everyone.

**One wording of the plan is not followed literally.** The plan says prey "are caught by moving onto them". Here
a prey is caught in the step's food phase by a predator on its cell, whether the predator moved there in that
step, was already there when the prey appeared, or was born there. This is the piloted rule; a rule that requires
a move in the same step was not piloted and is not proposed.

**The new rule (frozen):**
- Each cell holds a whole number of prey, zero at the start. No cap. A cell's index is x × 30 + y.
- In the step's food phase (rung 10's place: after the turns, with the positions of that step, before the store
  update): first 100 cell indices are drawn uniformly with replacement from the food stream (one call, as rung
  8b's draw but over the 900 cells) and one prey is added to each drawn cell. Then, for every cell that has prey
  and at least one predator, in increasing cell index: one food-stream call draws, for each prey, a uniformly
  random predator on the cell (with replacement; predators in index order); each draw gives that predator 20
  units; the cell's prey become zero. Cells without predators keep their prey.
- Checks. Every step the model checks that prey appeared so far = prey caught so far + prey standing, that no
  cell with a predator holds prey after the food phase, and that the units handed out in the step = 20 × prey
  caught in the step; otherwise it stops with no verdict. This replaces rung 10's per-step check "exactly 2,000
  units" (satisfied by setting the step's expected inflow to the units caught). The runner's batch check
  inherited from rung 11a (food units = 2,000 × steps) becomes: prey appeared = 100 × steps; prey appeared = prey
  caught + prey standing at the end; food units by strategy sum to 20 × prey caught. The inherited whole-unit food
  counters (`food_by_strategy`, `food_squared_sum`) are kept up to date by the new rule; the pilot did not do
  this, so the tests cover them separately.

- **Arms** (seeds 1800-1899, paired across arms; N = 2,000 at the start with stores 100 and rung 10's start
  mixes): test and shuffled, each with random and with parent-cell births. All four registered. No ALLC-start arm
  (as in rungs 11c and 12).
- **Horizon:** 50,000 steps.
- **Endpoints** (rung 11b's, from history entry 50,000): E1, reciprocal maintenance (cooperation ≥ 0.60,
  reciprocal ≥ 0.50 and ALLD ≤ 0.25); E2, cooperation ≥ 0.60 whatever the strategy mix, applied to the shuffled
  arms.
- **Pass rule** (rung 11b's): met if both test arms meet E1 in ≥ 80/100 runs **and** both shuffled arms meet E1
  in ≤ 20/100 and E2 in ≤ 20/100.
- **Outcomes:** rung 12's table and counts-based readings (endpoint at step 50,000 only; a count between 21 and
  79 reported as endpoint success in part of the runs), with "with prey as food" in place of "with food from
  grass". A met result is reported as consistent with direct reciprocity under both birth rules with prey as
  food.
- **Hard stop (agreed in advance):** a valid not-met result is recorded as a failure of this registered criterion
  at this setting, whichever part failed (a test arm, a shuffled arm or both); it is not claimed as a general
  limit. The rule is then not tuned (no other prey value, arrival rate, cap, movement rate or grid size) to
  obtain a pass, and any next step needs the user. A validation failure gives no verdict; it is fixed and the run
  repeated on the same seeds, and that is reported.
- **Reported (no bar, exploratory):** everything rung 11b reports, rung 11c's stability count, and for food:
  units caught per step and prey standing after the food phase (means over the whole run and over the last
  10,000 steps), the share of individual-steps with a catch and food per individual-step by strategy (whole
  run), and the mean number of predators on the cell per prey caught (whole run, weighted by prey). Turnovers,
  births and deaths per step and mean age at death are in rung 11b's report; they are named here because of rung
  12's slow turnover.
- **Frozen configuration:** rung 11b's literal per arm plus `food_source` = "prey"; new classes (`PreyGridTest`,
  `PreyGridShuffled`, `PreyLocalTest`, `PreyLocalShuffled`: the prey rule on rung 11b's classes) and fingerprints
  (random-birth arms `d54f2f7f37fd55c5`, parent-cell arms `ad3bd1bfa5e2b905`) pinned in the runner, which also
  checks that rung 11b's configuration and fingerprints are unchanged.
- **Random numbers (frozen):** rung 11b's streams. The food stream is used as described above; the other streams
  and their order are unchanged.
- **Validation (otherwise no verdict):** rung 11b's checks, with the prey balance above in place of the
  2,000-per-step check.
- **Implementation tests** (unregistered seeds): the prey balance; a prey on an empty cell waits and is caught by
  the first arrival; every prey on a cell with a predator is caught in that step; with one predator per prey
  cell the food draw reproduces a hand-computed example; a run reproduces the pilot's packets row for the same
  seed; the arms differ from rung 11b's only in the food rule and rung 11b's runner is unchanged; the verdict
  function on every row of the outcome table; the validator rejects altered food fields; an invalid or
  incomplete batch writes no final output; repeatability.
- **Prediction (from the pilot, three runs per arm, so not blind):** met. Both test arms meet E1 and both
  shuffled arms fail E1 and E2. Populations about 1,390 (test) and 470-485 (shuffled); 2,000 units caught per
  step in every arm. Family-identity assortment among partners about 0.02 (parent-cell test) and about 0.24
  (parent-cell shuffled). The last value is about twice rung 11b's (0.109) and about rung 11c's (0.215), where
  the shuffled control no longer failed; the pilot's three runs still collapsed, so the parent-cell shuffled arm
  is the part of the prediction held with least confidence.
- **How to read a result:** as rung 11b, with rung 11c's wording for the control (intact partner-indexed records
  against reads redirected to other partners' records). A met result is consistent with direct reciprocity when
  food comes as prey that must be found on the grid; it does not separate kin from network effects. Gifts still
  create energy, prey still appear at a fixed rate whatever the predators do, and movement is still random
  (predators do not search for prey). The result is conditional on L = 30, movement 0.2, 100 prey per step and 20
  units per prey.
- **Cost:** not measured. The pilot's 24 runs (12 with this rule) took 19 minutes on 24 processes. Roughly rung
  11b's four registered arms (about 4-5.5 hours on 16 processes); to be measured before the run.

  **Measured 2026-12-07** (unregistered seeds 14990-14992, 5,000 steps, this rung's four arms and rung 11b's side
  by side, 24 runs in parallel): per run 0.98-1.04 × rung 11b's in every arm (populations at step 5,000 about
  1,380-1,420 in the test arms and 460-475 in the shuffled arms). With rung 11b's recorded run times that is
  about 4 hours for the 400 runs on 16 processes; the same estimate was about 30% too low for rungs 11c and 12,
  so up to about 5.5 hours.
- **Implementation (2026-12-07, after the agreement):** `rung13a_prey/model.py`, `run.py` and
  `tests/test_rung13a.py` (75 tests). The model reproduces the pilot's packets runs for the same seed. After a
  Codex code review (gpt-6.1-sol, medium) and a targeted re-review: the batch validation also bounds the summed
  standing prey from below (the stock grows by at most 100 per step) and requires at least one fed
  individual-step per strategy that ate; no finding on the rule or the verdict.

## Rung 13b: prey that breed (pre-registration)

**Status: run 2026-12-07/08 at commit `b8071cd` (140 min on 16 processes) and met: test 100/100 under both birth
rules, shuffled control 0/100 under both on both endpoints. Results in `RESULTS.md`, section "Rung 13b". Agreed
by the user 2026-12-07 as drafted (commit `6889f12`, with ρ = 0.3; the draft was reviewed by
Codex and revised before the agreement). Model, runner and tests were written after the agreement. Drafted at the
user's request after rung 13a's result; the pilot screen is `rung13b_prey_births/SCREEN_RUNG13B.md` (`screen.py`, three runs per arm), and
the prediction below is informed by it.**

**What it is:** rung 13a's model and 2 × 2 (memory intact / shuffled × random / parent-cell births, movement 0.2)
with one rule replaced: how many prey appear. In rung 13a 100 prey appear per step whatever happens. Here each
prey standing bears an offspring with probability ρ = 0.3 per step, and 5 immigrant prey arrive per step from
outside. Predator food now follows prey numbers, and prey numbers follow predation. Nothing else changes (prey
are caught by a predator on the same cell and are worth 20 units; 30 × 30 torus; pairs kept while within distance
1; gifts that create energy with b = 1.5 and c = 0.5; rung 10's demography).

**The plan's rung is split.** The plan's 13b has prey that eat grass, move, breed and starve. That is four
ingredients; this rung takes breeding only, the one that closes the loop between predators and their food. Prey
still do not move, eat or starve (later rungs, not drafted).

**What the replacement carries with it** (one mechanism, three parts, all piloted together):
- breeding (offspring on a uniformly random cell, as arrivals in rung 13a: no local dispersal of prey);
- a crowding limit, without which prey would grow without bound where predators are few: a cell without a
  predator keeps at most one prey;
- a trickle of immigrants. The pilot showed that breeding alone is not viable from rung 13a's start: the 2,000
  starting predators ate the prey out within 5-22 steps and then starved, in 12 of 12 short runs. With 5
  immigrants per step all runs persisted. The trickle is a twentieth of rung 13a's inflow; in the pilot at
  ρ = 0.3 births were about 53-131 per step. Both statements hold for the settings and seeds piloted.

**The new rule (frozen):**
- Each cell holds a whole number of prey. Before the first step 100 prey are placed on 100 distinct cells drawn
  from the food stream (one call, without replacement).
- In the step's food phase (rung 13a's place), in this order:
  1. Births: with S the prey standing, B is drawn from Binomial(S, 0.3) from the food stream (one call; no call
     when S = 0). B + 5 cell indices are drawn uniformly with replacement from the food stream (one call) and one
     prey is added to each drawn cell.
  2. Capture, exactly as rung 13a: for every cell that has prey and at least one predator, in increasing cell
     index, one food-stream call draws for each prey a uniformly random predator on the cell; each draw gives
     that predator 20 units; the cell's prey become zero.
  3. Crowding: every cell that still holds more than one prey (these have no predator) is set to one; the excess
     is counted as lost.
- Checks. Every step: prey appeared so far (the 100 at the start, births and immigrants) = caught + lost +
  standing; no cell with a predator holds prey after the food phase; no cell holds more than one prey after the
  food phase; units handed out = 20 × prey caught in the step. Otherwise the run stops with no verdict.
- Rung 10's bounds. The bounds on the total store (200,000) and on N (8,000) follow from an inflow of 2,000
  units per step and do not hold here (the pilot lifted both). They are replaced by bounds that valid dynamics
  cannot cross, derived as in rung 10: after crowding at most 900 prey stand, so at most 900 + 900 + 5 = 1,805
  prey can be caught in a step, an inflow of at most 36,100 units; with E(t+1) ≤ 0.99 E(t) + 36,100 and
  E(0) = 200,000 the total store stays at or below 3,610,000, and since every living individual holds at least
  25, N ≤ 144,400. A crossing is therefore an error and gives no verdict. The runner's end-of-run checks use the
  same two bounds.

- **Arms** (seeds 1900-1999, paired across arms; N = 2,000 at the start with stores 100 and rung 10's start
  mixes): test and shuffled, each with random and with parent-cell births. All four registered.
- **Horizon:** 50,000 steps.
- **Endpoints** (rung 11b's, from history entry 50,000): E1, reciprocal maintenance (cooperation ≥ 0.60,
  reciprocal ≥ 0.50 and ALLD ≤ 0.25); E2, cooperation ≥ 0.60 whatever the strategy mix, applied to the shuffled
  arms. A run in which the predators die out meets neither endpoint, as in rung 11b, stays among the
  100 runs of its arm, and is reported separately (a shuffled arm that dies out would otherwise count towards a
  pass like one that survives without cooperation).
- **Pass rule** (rung 11b's): met if both test arms meet E1 in ≥ 80/100 runs **and** both shuffled arms meet E1
  in ≤ 20/100 and E2 in ≤ 20/100.
- **Outcomes:** rung 13a's table and counts-based readings, with "with prey that breed" in place of "with prey
  as food". A met result is reported as consistent with direct reciprocity under both birth rules with prey that
  breed.
- **Hard stop (agreed in advance):** a valid not-met result is recorded as a failure of this registered criterion
  at this setting, whichever part failed; it is not claimed as a general limit. The rule is then not tuned (no
  other ρ, immigration, crowding limit, start, prey value, movement rate or grid size) to obtain a pass, and any
  next step needs the user. A validation failure gives no verdict; it is fixed and the run repeated on the same
  seeds, and that is reported.
- **Why ρ = 0.3 (chosen after seeing the pilot).** Three values were piloted with 5 immigrants per step. At
  ρ = 1.0 and ρ = 0.3 every arm repeated rung 13a's pattern in 3/3 runs. At ρ = 0.1 populations were small (about
  90-265; 170-265 with parent-cell births) and with parent-cell births the pattern frayed: one of three test runs missed E1 (reciprocal share
  0.40) and the shuffled runs kept cooperation 0.50-0.57, just under the bar. ρ = 0.3 is proposed as the larger
  step away from rung 13a of the two clean values (about 590 predators in the test arms against 1,130 at ρ = 1.0
  and 1,395 in rung 13a). The choice was made knowing these outcomes, so a pass is a replication of the pilot on
  fresh seeds and 100 runs per arm, not a blind test, and it says nothing about ρ = 0.1, where the pilot points
  to a limit like side rung 11c's.
- **Reported (no bar, exploratory):** everything rung 13a reports, with for prey: born, immigrants, caught and
  lost per step and prey standing after the food phase (whole run and last 10,000 steps), the first step at which
  no prey stood and the number of steps with none, and the lowest N. Which prey descend from immigrants is not
  tracked (prey are not individuals).
- **Frozen configuration:** rung 13a's literal per arm with `food_source` = "prey_births", `prey_birth_rate` =
  0.3, `prey_immigrants` = 5 and `prey_start` = 100; new classes (`PreyBirthsGridTest`, `PreyBirthsGridShuffled`,
  `PreyBirthsLocalTest`, `PreyBirthsLocalShuffled`: the prey rule on rung 11b's classes) and fingerprints
  (random-birth arms `138ef204ba09838c`, parent-cell arms `ee0f4cebc63a7f41`) pinned in the runner, which also
  checks that rung 13a's and rung 11b's configurations and fingerprints are unchanged.
- **Random numbers (frozen):** rung 11b's streams. The food stream is used as described above; the other streams
  and their order are unchanged.
- **Validation (otherwise no verdict):** rung 13a's checks, with the prey balance above (including prey lost) in
  place of rung 13a's, and prey appeared = 100 + births + 5 × the number of food phases executed.
- **Implementation tests** (unregistered seeds): the prey balance; no births without prey; the crowding limit;
  capture as in rung 13a on a hand-computed example; a run reproduces the pilot's row for the same seed at
  ρ = 0.3; rung 13a's and rung 11b's runners are unchanged; the verdict function on every row of the outcome
  table; the validator rejects altered prey fields; an invalid or incomplete batch writes no final output;
  repeatability.
- **Prediction (from the pilot, three runs per arm, so not blind):** met. Both test arms meet E1 and both
  shuffled arms fail E1 and E2. Populations about 590 (test) and 345-350 (shuffled). Prey standing about 180
  (test) and 425-430 (shuffled); prey caught per step about 48 (test) and 72 (shuffled), so the collapsed
  controls catch more. Family-identity assortment among partners about 0.046 (parent-cell test) and about 0.17
  (parent-cell shuffled). About 340-350 turnovers in the test arms. The prey stand at zero at some step in the
  first 30 or so steps of most runs and return through immigration. No predator population dies out. Least
  confident part: the parent-cell test arm in 100 runs, because at the sparser ρ = 0.1 unconditional cooperators
  took a large share there.
- **How to read a result:** as rung 13a. A met result is consistent with direct reciprocity when the predators'
  food is a prey population that their own hunting keeps down; it does not separate kin from network effects.
  The arms then differ in prey numbers and catch as well as in memory. Gifts still create energy, prey do not
  move, eat or starve, their offspring land anywhere on the grid, a trickle of prey arrives from outside, and
  movement is random. The result is conditional on L = 30, movement 0.2, ρ = 0.3, 5 immigrants per step, one prey
  per predator-free cell and 20 units per prey.
- **Cost:** not measured. The pilot's 36 runs of 50,000 steps took about 10 minutes on 24 processes. (wall time noted
  by hand, not in the saved output). Populations are smaller than rung 13a's (about 590 against 1,395 in the test
  arms, 345 against 471 in the shuffled arms), so the 400 runs should take less than rung 13a's 283 minutes on 16
  processes; to be measured before the run.

  **Measured 2026-12-07** (unregistered seeds 14990-14993, 10,000 steps, this rung's four arms, 16 runs in
  parallel): 86 s per run in the test arms and 51-58 s in the shuffled arms, which scales to about 2.5 hours for
  the 400 runs on 16 processes; the same kind of estimate was about 30% too low for rungs 11c and 12 and about 20%
  for rung 13a, so up to about 3.25 hours. In these runs the total store never rose above its starting 200,000
  and N not above 2,009.
- **Implementation (2026-12-07, after the agreement):** `rung13b_prey_births/model.py`, `run.py` and
  `tests/test_rung13b.py` (95 tests; 367 tests across rungs 11a-13b passed before the review fixes). The model
  reproduces the pilot's runs for the same seed. Rung 10's and rung 11a's bounds are module constants; they are
  swapped for this rung's bounds only during the demography call and the validation call, and restored. The
  pilot script lifted rung 10's bounds when imported; that was moved into its worker function (no change to
  what it computes). After a Codex code review (gpt-6.1-sol, medium) and a targeted re-review: validation also
  requires that a run is marked extinct exactly when no predator is left, and bounds the number of steps without
  prey by the steps after the first such step; no finding on the rule, the bounds or the verdict.

## Rung 13c: prey that move (pre-registration)

**Status: run 2026-12-08 at commit `97b70f5` (104 min on 16 processes) and met: test 100/100 under both birth
rules, shuffled control 0/100 under both on both endpoints. Results in `RESULTS.md`, section "Rung 13c". Agreed
by the user 2026-12-08 as drafted (commit `e5868c6`, with μ = 0.2; the draft was reviewed by
Codex and revised before the agreement). Model, runner and tests were written after the agreement. Drafted at the
user's request after rung 13b's result; the pilot screen is
`rung13c_prey_move/SCREEN_RUNG13C.md` (`screen.py`, three runs per arm), and the prediction below is informed by
it.**

**What it is:** rung 13b's model and 2 × 2 (memory intact / shuffled × random / parent-cell births, predator
movement 0.2) with one rule added: prey move. In rung 13b a prey stays on its cell until a predator steps onto
it. Here each prey standing moves, with probability μ = 0.2 per step, one cell in one of the four directions,
chosen at random: the predators' own movement rule and rate. Nothing else changes (prey births at rate 0.3, 5
immigrant prey per step, at most one prey on a predator-free cell, capture by a predator on the same cell, 20
units per prey; 30 × 30 torus; pairs kept while within distance 1; gifts that create energy with b = 1.5 and
c = 0.5; rung 10's demography).

**What is still left out.** Prey do not flee from predators (movement is random), their offspring still land on a
uniformly random cell, and they do not eat or starve (later rungs, not drafted).

**The new rule (frozen):**
- A step's food phase, in this order:
  0. Movement (new): the cells that hold a prey are taken in increasing cell index (after the previous step's
     crowding every cell holds at most one). One food-stream call draws a uniform for each of them (no call when
     no prey stands). The prey with a uniform below 0.2 move: one food-stream call draws a direction for each
     mover (no call without movers; rung 11a's four directions, torus), and each mover is taken from its cell and
     added to the neighbouring cell.
  1. Births and immigrants, 2. capture, 3. crowding: exactly as rung 13b, with S the prey standing (unchanged by
     movement).
- Consequences of the order: predators move at the start of the step and prey move before capture, so a prey
  that moves onto a cell with a predator is caught in the same step, and a prey that moves off a cell onto which
  a predator has just stepped is not caught there; prey that come together on a predator-free cell fall under
  the crowding limit; a newborn or immigrant does not move in the step it arrives.
- Checks. Rung 13b's every step, with one boundary changed: at most one prey per cell is required before the
  movement and after the crowding, and several prey may share a cell in between (rung 13b's method checks this
  before births, so the registered model cannot simply wrap it). In addition: movement leaves the number of prey
  unchanged; every mover ends on a cell at distance 1 from its own. Otherwise the run stops with no verdict.
- Bounds: rung 13b's (total store ≤ 3,610,000, N ≤ 144,400). Movement does not change the number of prey, so at
  most 900 stand before births and at most 900 + 900 + 5 = 1,805 can be caught in a step, as in rung 13b.

- **Arms** (seeds 2000-2099, paired across arms; N = 2,000 at the start with stores 100 and rung 10's start
  mixes; 100 prey on distinct cells): test and shuffled, each with random and with parent-cell births. All four
  registered.
- **Horizon:** 50,000 steps.
- **Endpoints** (rung 11b's, from history entry 50,000): E1, reciprocal maintenance (cooperation ≥ 0.60,
  reciprocal ≥ 0.50 and ALLD ≤ 0.25); E2, cooperation ≥ 0.60 whatever the strategy mix, applied to the shuffled
  arms. A run in which the predators die out meets neither endpoint, stays among the 100 runs of its arm, and is
  reported separately.
- **Pass rule** (rung 11b's): met if both test arms meet E1 in ≥ 80/100 runs **and** both shuffled arms meet E1
  in ≤ 20/100 and E2 in ≤ 20/100.
- **Outcomes:** rung 13b's table and counts-based readings, with "with prey that breed and move" in place of
  "with prey that breed". A met result is reported as consistent with direct reciprocity under both birth rules
  with prey that breed and move.
- **Hard stop (agreed in advance):** a valid not-met result is recorded as a failure of this registered criterion
  at this setting, whichever part failed; it is not claimed as a general limit. The rule is then not tuned (no
  other μ, ρ, immigration, crowding limit, start, prey value, predator movement rate or grid size) to obtain a
  pass, and any next step needs the user. A validation failure gives no verdict; it is fixed and the run repeated
  on the same seeds, and that is reported.
- **Why μ = 0.2 (chosen after seeing the pilot).** Three values were piloted (0.2, 0.5 and 1.0); at each, every
  arm repeated rung 13b's pattern in 3/3 runs. μ = 0.2 is proposed because it is the predators' own rate, so prey
  move by the rule already in the model and no new rate is picked. It is also the value with the widest margins
  in the pilot: with parent-cell births the final share of unconditional cooperators in the test arm reached
  0.26, 0.29 and 0.37 at μ = 0.2, 0.5 and 1.0 (reciprocal share down to 0.74, 0.71 and 0.63 against the bar of
  0.50), and one shuffled run at μ = 0.5 ended with a reciprocal share of 0.52 and ALLD 0.49. The choice was made
  knowing these outcomes, so a pass is a replication of the pilot on fresh seeds and 100 runs per arm, not a
  blind test, and it says nothing about faster prey, where populations are smaller and the pilot's margins
  narrower.
- **Reported (no bar, exploratory):** everything rung 13b reports, with for prey: the share of prey-steps with a
  move, and prey caught in the step in which they moved (count and share of all prey caught), whole run and last
  10,000 steps.
- **Frozen configuration:** rung 13b's literal per arm with `food_source` = "prey_births_move" and
  `prey_move_probability` = 0.2; new classes (`PreyMoveGridTest`, `PreyMoveGridShuffled`,
  `PreyMoveLocalTest`, `PreyMoveLocalShuffled`: the movement rule on rung 13b's classes) and fingerprints
  (random-birth arms `8b462bb0194dd001`, parent-cell arms `485450bafe5a89fd`; added after the agreement) pinned
  in the runner, which also checks that the configurations and fingerprints of rungs
  13b, 13a and 11b are unchanged.
- **Random numbers (frozen):** rung 11b's streams. The food stream is used as described above (movement first,
  then rung 13b's calls); the other streams and their order are unchanged.
- **Validation (otherwise no verdict):** rung 13b's checks, and: prey moves ≤ prey-steps; prey caught after a
  move ≤ prey moves and ≤ prey caught.
- **Implementation tests** (unregistered seeds): movement on a hand-computed example (torus edges, two prey
  meeting on a cell, a prey moving onto a predator's cell, a prey moving off one); with `prey_move_probability`
  = 0 no prey moves (the movement uniforms are still drawn, so such a run does not equal rung 13b's for the same
  seed); from the same prey state and food-stream state after the movement, births, capture and crowding give
  rung 13b's result; a run reproduces the pilot's row for the same seed at μ = 0.2 (the pilot ran with rung 10's
  bounds lifted to 10⁹ and 10⁷ and without the per-mover distance check, so this test does not stand in for
  tests of the registered bounds and checks, which are separate: the bounds are enforced and a crossing or a
  mover at another distance stops the run); the runners of rungs 13b, 13a and 11b are unchanged;
  the verdict function on every row of the outcome table; the validator rejects altered prey fields; an invalid
  or incomplete batch writes no final output; repeatability.
- **Prediction (from the pilot, three runs per arm, so not blind):** met. Both test arms meet E1 and both
  shuffled arms fail E1 and E2. Populations about 430-435 (test) and 235-250 (shuffled). Prey standing about 145
  (test) and 315-320 (shuffled); prey caught per step about 37 (test) and 49 (shuffled). Family-identity
  assortment among partners about 0.063 (parent-cell test) and about 0.22 (parent-cell shuffled). About 365-380
  turnovers in the test arms. The prey stand at zero at some step in the first 30 or so steps of most runs and
  return through immigration. No predator population dies out. Least confident part: the parent-cell arms in 100
  runs. In the pilot's test arm one of three runs ended with 26% unconditional cooperators, and the shuffled arm
  kept more cooperation (0.05-0.15) and family assortment (0.22) than in rung 13b (0.049 and 0.167).
- **How to read a result:** as rung 13b. A met result is consistent with direct reciprocity when the predators'
  food is a prey population that breeds, moves at random and is kept down by their hunting; it does not separate
  kin from network effects. The arms then differ in predator numbers, prey numbers and catch as well as in
  memory. Gifts still create energy, prey do not flee, eat or starve, their offspring land anywhere on the grid,
  a trickle of prey arrives from outside, and predators move at random. The result is conditional on L = 30,
  predator movement 0.2, prey movement 0.2, ρ = 0.3, 5 immigrants per step, one prey per predator-free cell and
  20 units per prey.
- **Cost:** not measured. The pilot's 36 runs of 50,000 steps took about 8.5 minutes on 16 processes (alongside
  other jobs on the machine). Populations are smaller than rung 13b's (about 430 against 590 in the test arms),
  so the 400 runs should take less than rung 13b's 140 minutes on 16 processes; to be measured before the run.

  **Measured 2026-12-08** (unregistered seeds 14994-14997, 10,000 steps, this rung's four arms, 16 runs in
  parallel): 54 s per run in the test arms and 31-37 s in the shuffled arms, which scales to about 1.5 hours for
  the 400 runs on 16 processes; the same kind of estimate was about 5% too high for rung 13b and 20-30% too low
  for rungs 11c to 13a, so up to about 2 hours. In these runs the total store never rose above its starting
  200,000 and N not above 2,009.
- **Implementation (2026-12-08, after the agreement):** `rung13c_prey_move/model.py`, `run.py` and
  `tests/test_rung13c.py` (118 tests; the 370 tests of rungs 11a-13b passed alongside). The model reproduces the
  pilot's runs for the same seed. The movement rule sits on rung 13b's classes; because rung 13b's food method
  requires at most one prey per cell at its start, its births, capture and crowding are repeated after the
  movement, and a test checks that they give rung 13b's result from the same state. A Codex code review
  (gpt-6.1-sol, medium) had no finding on the rule or the verdict; per the review the documented run command was
  corrected and a test of the validation on a run with steps before and inside the last 10,000 was added.

## Rung 13d: prey that eat grass and starve (pre-registration)

**Status: agreed 2026-12-08 (need m = g, as proposed). Drafted at the user's request after rung 13c's result;
the pilot screen is `rung13d_prey_grass/SCREEN_RUNG13D.md` (`screen.py`, three runs per arm), and the prediction
below is informed by it. Model, runner and tests (`rung13d_prey_grass/`) were written after the agreement.
Run 2026-12-08: met (test 100/100 under both birth rules, shuffled control 0/100 under both on E1 and E2); see
`RESULTS.md`, section "Rung 13d".**

**What it is:** rung 13c's model and 2 × 2 (memory intact / shuffled × random / parent-cell births, predator
movement 0.2, prey movement 0.2) with one rule replaced: what holds the prey down. In rungs 13b and 13c a cell
without a predator keeps at most one prey and the excess is lost. Here that limit is dropped. Prey carry an
energy store, eat grass that grows on the cells (rung 12's grass), pay a fixed need every step and die when the
store runs out. Nothing else changes (each prey breeds with probability 0.3 per step, 5 immigrant prey per step,
capture by a predator on the same cell, 20 units per prey whatever its store; 30 × 30 torus; pairs kept while
within distance 1; gifts that create energy with b = 1.5 and c = 0.5; rung 10's demography). Predators do not eat
grass.

**What the replacement carries with it** (one mechanism, four parts, all piloted together):
- grass on the cells: rung 12's values (0 at the start, regrowth g = 2000 / 900 units per step, cap 20);
- a store per prey, between 0 and 20, so that prey become individuals (rungs 13b and 13c only count prey per
  cell);
- a need of m = g per step: one cell's regrowth feeds one prey, so the grass alone can maintain at most 900
  prey (945 with the stores the immigrants bring), the order of the number rung 13c's crowding limit allowed.
  This is a maintenance budget, not a ceiling: standing grass and full stores carry more prey for a while;
- a birth that costs the parent: its store is halved and the offspring gets the other half. Without a cost prey
  would breed at 0.3 per step whatever they eat, and newborns would need a store from nowhere. Immigrants arrive
  with a full store.
A pass or a fail is a statement about this whole mechanism. Two things change with it without being part of the
biology: which prey breed is now drawn per individual (one uniform each; the number of births is still binomial,
but the food stream is used differently from rung 13c's single binomial draw), and movement draws are assigned
to prey in their order of appearance instead of by cell index. Runs therefore do not replay rung 13c's for the
same seed. The food chain is also not closed in energy: a birth conserves the prey's stores, but every offspring
is another catch of 20 units for a predator whatever its store.

**What is still left out.** Prey do not flee, their offspring land on a uniformly random cell, their birth rate
does not depend on their store, a prey is worth 20 units to a predator whatever its store, and 5 prey still
arrive from outside per step. Predators move at random. Gifts still create energy (rung 9b, deferred).

**The new rule (frozen):**
- Grass: every cell holds an amount of grass, 0 at the start. A cell's index is x × 30 + y.
- Prey are individuals with a cell and a store, kept in order of appearance. Before the first step 100 prey are
  placed on distinct cells (one food-stream call without replacement, as rung 13b) with store 20; their order is
  the order in which that call returns the cells.
- A step's food phase (rung 10's place), in this order, with S the prey standing at its start:
  0. Movement, rung 13c's rule on individuals: one food-stream call draws a uniform for each prey in order (no
     call when S = 0); the prey with a uniform below 0.2 move; one food-stream call draws a direction for each
     mover (no call without movers; rung 11a's four directions, torus).
  1. Births and immigrants: one food-stream call draws a uniform for each prey in order (no call when S = 0);
     the prey with a uniform below 0.3 bear one offspring each. A parent's store is halved; its offspring gets
     the same amount. One food-stream call draws a uniformly random cell for each offspring (in the parents'
     order) and then for each of the 5 immigrants, who carry store 20. Offspring and immigrants are appended in
     that order.
  2. Capture, rung 13a's rule: for every cell that holds prey and at least one predator, in increasing cell
     index, one food-stream call draws for each prey on the cell a uniformly random predator on the cell (with
     replacement; predators in index order); each draw gives that predator 20 units; the prey are removed.
  3. Grazing: every cell regrows g, up to the cap 20 (what exceeds the cap is lost). On every cell with prey, the
     cell's grass is divided equally among the prey on it; each prey eats its share up to the room in its store
     (20 minus the store); the grass eaten is taken from the cell and the rest stays. A cell's grass that comes out
     below 0 by rounding is set to 0 (the amount is counted in the grass balance's residual).
  4. Need and starvation: m = g is taken from every prey's store. A prey whose store is then below −10⁻⁹ dies; a
     store from −10⁻⁹ up to 0 is set to 0 (the amounts added this way are summed as the step's correction).
- No crowding limit: any number of prey may stand on a cell.
- Consequences of the order: as in rung 13c, a prey that moves onto a cell with a predator is caught in the same
  step; a newborn or immigrant does not move or breed in the step it arrives, but can be caught, grazes and pays
  the need in that step; prey on a cell with a predator are caught before they graze, so only prey on
  predator-free cells eat.
- Checks, every step (otherwise the run stops with no verdict): prey appeared so far (start, births, immigrants)
  = caught + starved + standing; movement leaves the number of prey unchanged and every mover ends at distance 1;
  a birth leaves the sum of the stores unchanged; no prey stands on a cell with a predator after the food phase;
  units handed out = 20 × prey caught; grass before + regrowth kept − eaten = grass after, and every cell within
  [0, 20] (residual at most 10⁻⁶); every prey store within [0, 20] after the food phase; the prey stores'
  balance (stores before + 20 × immigrants + grass eaten − stores of the prey caught − stores of the prey
  starved, taken after grazing and before the need − need paid by the survivors + the step's correction = stores
  after, residual at most 10⁻⁶).
- Bounds. Rung 13b's bounds assumed at most 900 prey standing and do not hold. With E the sum of the prey
  stores after a food phase: every survivor has paid m, so, leaving the correction aside, E(t+1) ≤ E(t) + 100 +
  18,000 − m × S(t+1) (at most 18,000 units of grass stand), and E ≤ 20 × S, which gives E ≤ 18,100 × 20 / m =
  162,900 and S ≤ (162,900 + 18,100) / m = 81,450. The correction adds at most 10⁻⁹ per survivor; the limits
  still hold with it, because a store after the need is at most 20 − m, not 20, which alone lowers them to about
  144,800 and 73,305. At most 2 × S + 5 prey can be caught in a step, so, by rung 13b's argument for the
  predators (E(t+1) ≤ 0.99 E(t) + inflow, every living individual holds at least 25), the predators' total store
  stays at or below 20 × 162,905 / 0.01 = 325,810,000 and N at or below 13,032,400. These are loose limits that
  follow from the rule; the model enforces them and the bounds on E and S. In the pilot the prey never stood
  above 1,175.

- **Arms** (seeds 2100-2199, paired across arms; N = 2,000 at the start with stores 100 and rung 10's start
  mixes; 100 prey on distinct cells with full stores; no grass): test and shuffled, each with random and with
  parent-cell births. All four registered.
- **Horizon:** 50,000 steps.
- **Endpoints** (rung 11b's, from history entry 50,000): E1, reciprocal maintenance (cooperation ≥ 0.60,
  reciprocal ≥ 0.50 and ALLD ≤ 0.25); E2, cooperation ≥ 0.60 whatever the strategy mix, applied to the shuffled
  arms. A run in which the predators die out meets neither endpoint, stays among the 100 runs of its arm, and is
  reported separately.
- **Pass rule** (rung 11b's): met if both test arms meet E1 in ≥ 80/100 runs **and** both shuffled arms meet E1
  in ≤ 20/100 and E2 in ≤ 20/100.
- **Outcomes:** rung 13b's table and counts-based readings, with "with prey that breed, move, eat grass and
  starve" in place of "with prey that breed". A met result is reported as consistent with direct reciprocity
  under both birth rules with prey that breed, move, eat grass and starve.
- **Hard stop (agreed in advance):** a valid not-met result is recorded as a failure of this registered criterion
  at this setting, whichever part failed; it is not claimed as a general limit. The rule is then not tuned (no
  other need, grass regrowth or cap, store cap, birth cost, ρ, μ, immigration, start, prey value, predator
  movement rate or grid size) to obtain a pass, and any next step needs the user. A validation failure gives no
  verdict; an implementation defect is fixed and the run repeated on the same seeds, and that is reported. A
  change to the frozen rule, its tolerances or its checks after registered results have been seen is not a fix:
  it needs the user and is recorded as an amendment.
- **Why m = g (chosen after seeing the pilot).** Three values were piloted (g, 2 g and 4 g). m = g is proposed
  because it ties the need to a quantity already in the model and sets the grass-only maintenance budget at 900
  prey, the order of rung 13c's crowding limit, so no new scale is picked. It is also the value at which the pilot's shuffled controls collapsed most clearly
  (the test arms' margins were about the same at g and 2 g). At 2 g the pattern
  held in 3/3 runs of every arm by the endpoints, but the shuffled arm with parent-cell births came close to
  passing: final cooperation 0.48-0.51 against the bar of 0.60, reciprocal share 0.76-0.87, ALLD 0.10-0.23, with
  small populations (186-195 predators). At 4 g the predators died out in 12 of 12 runs. The choice was made
  knowing these outcomes, so a pass is a replication of the pilot on fresh seeds and 100 runs per arm, not a
  blind test, and it says nothing about a higher need. At m = g starvation is rare in the pilot's test arms
  (about 3 prey per step against 45 caught; 25-27 against 84 in the shuffled arms): the rung then tests whether
  the result survives this prey rule, in which grass limits the prey mainly where predators are few. It is not a
  test under strong food limitation of the prey.
- **Reported (no bar, exploratory):** everything rung 13c reports (with prey starved in place of prey lost to
  crowding), and: grass standing and grass eaten per step; grass lost at the cap; the mean prey store, the mean
  store of the prey caught (at capture) and of the prey starved (after grazing, before the need); of the prey
  that graze in a step (those left after capture), the share on a cell with at least one other grazing prey;
  whole run and last 10,000 steps. A mean over no observations is reported as empty.
- **Frozen configuration:** rung 13c's literal per arm with `food_source` = "prey_grass", `grass_cap` = 20,
  `prey_store_cap` = 20 and `prey_need_cells` = 1 (m = `prey_need_cells` × g); new classes
  (`PreyGrassGridTest`, `PreyGrassGridShuffled`, `PreyGrassLocalTest`, `PreyGrassLocalShuffled`) and
  fingerprints (`18d7d55846f63d2c` for the random-birth arms, `ee0db5d88f9a16b1` for the parent-cell arms; added
  with the implementation, 2026-12-08; `grass_cap` and `prey_store_cap` are the floats 20.0) pinned in the runner, which also checks that the
  configurations and fingerprints of rungs 13c, 13b, 13a and 11b are unchanged.
- **Random numbers (frozen):** rung 11b's streams. The food stream is used as described above; the other
  streams and their order are unchanged. Grazing and starvation use no random draws.
- **Validation (otherwise no verdict):** rung 13c's checks where they apply (prey lost to crowding is replaced
  by prey starved), and: regrowth kept + regrowth lost at the cap = 2,000 × steps; regrowth kept = grass eaten +
  grass standing at the end; the prey stores' balance over the run.
- **Implementation tests** (unregistered seeds): each part of the food phase on a hand-computed example (a birth
  halves the store; two prey sharing a cell's grass; a prey with a nearly full store leaves grass on the cell; a
  prey caught does not graze; a prey starves at the registered threshold and not above it); the order of the
  prey after births, capture and starvation; a run reproduces the pilot's row for the same seed at m = g (the
  pilot ran with rung 10's bounds lifted, with only the count balance of prey checked, and without the
  registered configuration, fingerprints, movement and capture-after-movement counts, grass accounting and
  batch validation, so this does not stand in for tests of those, which are separate); the runners of rungs 13c, 13b, 13a and
  11b are unchanged; the verdict function on every row of the outcome table; the validator rejects altered prey
  and grass fields; an invalid or incomplete batch writes no final output; repeatability.
- **Prediction (from the pilot, three runs per arm, so not blind):** met. Both test arms meet E1 and both
  shuffled arms fail E1 and E2. Populations about 555 (test) and 400-405 (shuffled). Prey standing about 145
  (test) and 345-355 (shuffled); prey caught per step about 45 (test) and 84 (shuffled); prey starved per step
  about 3 (test) and 25-27 (shuffled). Family-identity assortment among partners about 0.056 (parent-cell test)
  and about 0.17 (parent-cell shuffled). About 365-370 turnovers in the test arms. The prey stand at zero at
  some step in the first 30 or so steps of most runs and return through immigration, and reach their highest number of the run, about
  900-1,200, early on (at step 84-91 in the pilot's runs at m = g). No predator population dies out. Least confident part: none stands
  out at m = g in the pilot; if anything fails, the parent-cell arms are the likeliest, as in the pilot at 2 g.
- **How to read a result:** as rung 13c. A met result is consistent with direct reciprocity when the predators'
  food is a prey population that breeds, moves at random, lives on grass and can starve; it does not separate
  kin from network effects. The arms then differ in predator numbers, prey numbers, catch and grass as well as
  in memory. Gifts still create energy, prey do not flee, their offspring land anywhere on the grid, a trickle
  of prey arrives from outside, and predators move at random. The result is conditional on L = 30, predator
  movement 0.2, prey movement 0.2, ρ = 0.3, 5 immigrants per step, m = g, the grass and store values above and
  20 units per prey. With this rung the plan's "prey dynamics" (prey that eat grass, move, breed and starve) is
  complete in its simplest form; what remains before the goal is listed above under "What is still left out".
- **Cost:** not measured. The whole pilot (24 runs of 50,000 steps at g and 2 g and 12 runs at 4 g that ended
  within 200 steps) took about 7 minutes on 16 processes (alongside other jobs). Populations at m = g are close to rung 13b's (about 555 against 590 in the test arms), so the 400
  runs should take about rung 13b's 140 minutes on 16 processes; to be measured before the run. Measured
  2026-12-08 with the registered model (16 runs at once, four per arm, 6,000 steps each, unregistered seeds, other
  jobs on the machine): about 240-390 s per run of 50,000 steps by extrapolation, so about 2.3 hours for the 400
  runs on 16 processes.

## Closing decision (2026-12-08)

**The ladder is closed (the user's decision, 2026-12-08, on the assistant's recommendation after the third pilot of
rung 9b).**

- **What was reached.** Rungs 0 to 13d are met, each against a shuffled-memory control on fresh seeds (rung 0
  reproduces the base; side rung 11c is not met). With a gift that costs 0.5 and is worth 1.5 to the recipient,
  cooperation was maintained when each record was matched to the partner in front of it and collapsed when the
  same records were read against another partner. This held from the well-mixed Moran model up to predators on a
  grid that starve, breed when their store allows, move at random and live on prey that breed, move, eat grass
  and starve. From rung 11a on the result is reported as consistent with direct reciprocity, because space could
  add a contribution from clustering or relatives that no registered control rules out.
- **What was not reached.** Rung 9b, gifts that only move energy, was screened twice and piloted three times
  (on rung 9a's, rung 10's and rung 13d's models; five gift rules in all; the first, on rung 9a's model, kept the
  3 : 1 benefit and only the later two moved energy one to one, corrected 2026-12-19). No rule kept reciprocity against
  defectors. The benefit of a gift is therefore still imposed (b / c = 3) in every met rung. The pilots show that
  these conserved rules failed, not that creating energy is necessary.
- **Why stop here.** The goal row (a PredPreyGrass implementation in which solo hunters share part of a catch)
  moves food and does not create it. It would start from the setting in which reciprocity failed in all three
  pilots, or keep the 3 : 1 conversion as an assumption, and then add nothing to what rung 13d already shows.
  The indirect-reciprocity ladder ended on the same point (`../../indirect_reciprocity/ladder/README.md`).
- **Not built:** the goal row; predators that search for prey and prey that flee; the side rungs on spread from
  rare and on partner choice.
- **Open, for a new line and not this ladder:** an ecological source of the benefit (food that spoils, a storage
  limit, rarer and larger catches; see "Open idea: risk pooling" below). It would need its own proposal, the
  user's agreement and a hard stop agreed in advance.

### Addendum: the goal row was reopened and stopped at its screen (2026-12-08)

At the user's request the ladder was reopened the same day for the goal row alone, keeping the assumed gift (cost
0.5, worth 1.5), with one screen and at most one registered run agreed in advance, then a hard stop. The screen was
stated, reviewed by Codex and committed before it was run. It lives in the PredPreyGrass repository:
`predpreygrass/evolutionary/discrete_space/eco_evolutionary_dr_sharing/` (`README.md`, `RESULTS.md`).

- **World:** the `eco_evolutionary_erl_coevolution` step-1 world (150 × 150; prey that learn and flee; hand-coded
  predators that search and hunt; carcasses eaten in bites), as in the indirect-reciprocity port.
- **What changes against rung 13d, besides the world:** a gift can happen only at a catch. A predator that takes a
  bite gets one donor turn towards a predator within 2 cells, by preference the one it last exchanged a turn with.
  In rungs 11a to 13d every nearby pair exchanged 6 turns every step.
- **Screen (no strategies, no selection):** 6 variants (partner rule P with every turn giving or none giving, and
  random rule R with every turn giving; each with newborns next to the parent or on a random cell), 4 seeds each, 30,000 steps. Bars: at least 3 of 4 runs usable
  in every variant; return probability w at least 0.50 under both birth rules; kin share at most 0.05 with
  random-cell births; 25 turnovers within 100,000 steps.
- **Result: not passed (all four bars fail).**
  - Random-cell births, the arm the 2 × 2 needs to keep relatives apart: 0 of 12 runs usable. Prey died out early
    in 6, predators within 329 steps of the end of immigration in the other 6.
  - Births next to the parent (rule P, every turn gives): 4 of 4 usable, 107 to 142 predators, w 0.478 to 0.489
    (median 0.487, bar 0.50), kin share 0.48 to 0.52 (parent and offspring 0.39 to 0.44), about 7 donor turns in a
    predator's life.
- **Reading.** In that world the birth rule that would separate reciprocity from help to relatives did not give a
  lasting population, and under the world's own birth rule about half of the donor turns were between close
  relatives. A sharing result there could not be attributed to reciprocity: the same limit as side rung 11c and as
  the indirect-reciprocity port. The return probability missed its bar narrowly and is not the main reason.
  Four seeds, one world, one radius; nothing in the screen tests reciprocity itself.
- **Decision (kill rule):** the goal rung is not attempted; no other encounter rule, radius, gift size or birth
  rule is tried. The closing above stands.

### Addendum 2: rung 14a, gifts only at a catch, stopped at its pilot (2026-12-08)

After the port stopped, the user asked to go on towards the goal. The plan: add the PredPreyGrass ingredients to
rung 13d's model one at a time (gifts only at a catch; predators that search; prey that flee; one individual per
cell with an energy cap), then re-implement the result in PredPreyGrass. Rung 14a is the first:
`rung14a_gifts_at_catch/SCREEN_RUNG14A.md` (statement, result), `screen.py`.

- **The change:** a donor turn takes place only if the donor caught a prey in the latest food phase; otherwise the
  turn has no act. Gift sizes ×1, ×2, ×4 of (cost 0.5, benefit 1.5) were piloted, 3 seeds per arm and size.
- **Result: STOP.** With random births defectors took over at every size (ALLD 0.83 to 0.98 in the test arms, like
  the shuffled arms). With births on the parent's cell the test runs kept more cooperation than the shuffled
  runs at ×1 (all three runs; one met E1) and in two of three runs at ×2; no size held the pattern. Donor turns fell to
  about one sixth of rung 13d's.
- **Decision:** under the rule written before the run, rung 14a is not registered and no further size or gate is
  piloted without the user.
- **Second attempt (the user's decision, the rung's last):** a looser tie at gift size ×1. A donor turn takes place
  if the donor caught a prey in one of the last 3 (W3) or 7 (W7) food phases, or has a store of at least 50 (S50).
  **W7 and S50 held the pattern in every arm (test 3/3, shuffled 0/3 under both birth rules); W3 did not** (random
  births 0/3, parent cell 2/3). By the rule written before the run, W7, the tightest tie that held, is the variant
  to register. Under W7 a predator may give in about 58% of its steps in the test arms: gifts while a recent catch
  lasts, not gifts only at a catch.

## Rung 14a: gifts while a recent catch lasts (pre-registration)

**Status: DRAFT (2026-12-08), NOT RUN, by decision (2026-12-08): no model, runner or tests written; nothing
run. Reason: the second pilot made a pass predictable (test 3/3 with cooperation 0.77 to 0.83, shuffled 0/3 with
cooperation below 0.05), the run would have cost about an hour of building and two to two and a half hours of
compute, and it would not have brought the goal closer, since the ladder was to stop after this rung whatever the
result. The text is kept so that the design is on record. Rung 14a stands as piloted only.** Drafted after the
two pilots in `rung14a_gifts_at_catch/SCREEN_RUNG14A.md` (`screen.py`, `screen2.py`, three runs per arm), and the
prediction below is informed by them. The user agreed in advance (2026-12-08) that, if a window of 3 or 7 food
phases held in the second pilot, that one variant would be run as a registered rung and the ladder would then
stop.

**What it is:** rung 13d's model and 2 × 2 (memory intact / shuffled × random / parent-cell births) with one rule
added: **a gate on every donor turn.** In rungs 3 to 13d every pair near each other exchanges 6 donor turns every
step. Here a donor turn takes place only if the donor caught a prey in one of the last 7 food phases. Nothing else
changes (a give costs 0.5 and is worth 1.5; 30 × 30 torus; predator and prey movement 0.2; pairs kept while within
distance 1; rung 13d's prey, grass and demography).

**What this is and is not.** It is "a predator may give while a recent catch lasts": a catch of 20 units covers
the upkeep of 3 per step for about 7 steps, which is where the window comes from. It is **not** "gifts only at a
catch": in the pilot's test arms a predator could give in about 58% of its steps. The strict form (only in the
step after a catch) and a window of 3 food phases did not hold in the pilots with random births; these pilot
results are reported next to this rung's result whatever it is.

**The new rule (frozen):**
- A predator **catches** in a food phase if it receives at least one prey in that phase's capture (rung 13a's
  rule). The model keeps, for every living predator, the step index of its latest catch (none at birth and at
  the start).
- Within a step the pair games come before the food phase (rung 10's order). In the games of step t a predator is
  **eligible** if its latest catch was in the food phase of one of the steps t − 7, ..., t − 1. Eligibility is
  fixed for the whole step.
- Pairs are sampled and kept, and the first donor of each pair is drawn, exactly as in rung 13d. In each of the 6
  turns the pair's donor for that turn acts only if it is eligible. **If it is not, the turn has no act:** no
  decision, no random draw of any kind for that turn (no GTFT draw, no failed-help draw, no shuffled read), no
  record written, no payoff. The turn still passes, so the roles keep alternating.
- A newborn has no catch and is not eligible until it catches. A predator that dies takes its record with it.
- Consequences: no donor acts in the first step of a run; a record of what a partner did changes only in steps in
  which that partner is eligible; the two partners no longer have the same number of acts.
- Cooperation (the endpoint's measure) is, as before, the share of the donor acts that take place which give; a
  step without any act counts as cooperation 0.
- Checks, every step (otherwise the run stops with no verdict): every act of the step has an eligible donor; the
  number of acts equals 3 × the number of eligible predators that are in a pair (each is donor in 3 of the 6
  turns); eligibility matches the
  catch records recomputed from the kept history of the last 7 food phases.

- **Arms** (seeds 2200-2299, paired across arms; start as rung 13d): test and shuffled, each with random and with
  parent-cell births. All four registered.
- **Horizon:** 50,000 steps.
- **Endpoints** (rung 11b's, from history entry 50,000): E1, reciprocal maintenance (cooperation ≥ 0.60,
  reciprocal ≥ 0.50 and ALLD ≤ 0.25); E2, cooperation ≥ 0.60 whatever the strategy mix, applied to the shuffled
  arms. A run in which the predators die out meets neither endpoint, stays among the 100 runs of its arm, and is
  reported separately.
- **Pass rule** (rung 11b's): met if both test arms meet E1 in ≥ 80/100 runs **and** both shuffled arms meet E1
  in ≤ 20/100 and E2 in ≤ 20/100.
- **Outcomes:** rung 13b's table and counts-based readings. A met result is reported as consistent with direct
  reciprocity under both birth rules when a predator may give only within 7 food phases of its own catch.
- **Hard stop (agreed in advance):** a valid not-met result is recorded as a failure of this registered criterion
  at this setting. No other window, gate or gift size is then tried. **Whatever the result, the ladder stops after
  this rung** (the user's decision, 2026-12-08): the remaining ingredients on the way to the goal (predators that
  search, prey that flee, one individual per cell with an energy cap, the PredPreyGrass implementation) are not
  started without a new decision. A validation failure gives no verdict; an implementation defect is fixed and the
  run repeated on the same seeds, and that is reported. A change to the frozen rule, its tolerances or its checks
  after registered results have been seen is not a fix: it needs the user and is recorded as an amendment.
- **Why 7 (chosen after seeing the pilots).** The second pilot's rule, written before it ran, was to register the
  tightest tie to a catch that held the pattern in 3/3 runs of every arm, in the order W3, W7, S50. W3 did not
  hold (random births 0/3; parent-cell births 2/3), W7 and S50 did. The choice was made knowing these outcomes,
  so a pass is a replication of the pilot on fresh seeds and 100 runs per arm, not a blind test, and it says
  nothing about shorter windows beyond what the pilots show.
- **Reported (no bar, exploratory):** everything rung 13d reports, and: the share of predator-steps that are
  eligible; donor acts per predator-step; of the pair-steps, the shares with both, one and neither partner
  eligible; gives per prey caught; the share of predators that never caught a prey in their life; whole run and
  last 10,000 steps. The pilots' rows for windows of 1, 3 and 7 and for the store rule are cited as context.
- **Frozen configuration:** rung 13d's literal per arm plus `gift_window` = 7; new classes and fingerprints pinned
  in the runner, which also checks that the configurations and fingerprints of rungs 13d, 13c, 13b, 13a and 11b
  are unchanged.
- **Random numbers (frozen):** rung 13d's streams and their order. The gate uses no random draws; a turn without
  an act consumes none.
- **Validation (otherwise no verdict):** rung 13d's checks, and the three checks above summed over the run.
- **Implementation tests** (unregistered seeds): the window's two ends (a catch in step t − 7 makes a predator
  eligible in step t, one in step t − 8 does not; a catch in step t does not count for step t's games); a newborn
  is not eligible; a pair with one eligible member has exactly 3 acts in the step, all by that member; a turn with
  a closed gate writes no record and leaves every random stream where it was; with
  the gate off the model is rung 13d's registered model; a run reproduces the second pilot's row for the same
  seed at W7; the runners of rungs 13d, 13c, 13b, 13a and 11b are unchanged; the verdict function on every row of
  the outcome table; the validator rejects altered gate fields; an invalid or incomplete batch writes no final
  output; repeatability.
- **Prediction (from the pilot, three runs per arm, so not blind):** met. Both test arms meet E1 (final
  cooperation about 0.77 to 0.83, ALLD below 0.05) and both shuffled arms fail E1 and E2 (cooperation below 0.05).
  Populations about 470 to 477 (test) and about 400 (shuffled); prey standing about 250 and about 350; prey caught
  per step about 68 to 69 and about 84. Eligible share about 0.58 (test) and 0.70 (shuffled); donor acts per
  predator-step about 1.5 and 1.8. No predator population dies out. Least confident part: the test arms' margin
  on cooperation (0.77 to 0.83 against the bar of 0.60 is narrower than rung 13d's), so some test runs may miss E1.
- **How to read a result:** as rung 13d, with one more limit. A met result says that reciprocity is maintained
  when giving is restricted to predators with a recent catch; together with the pilots it says that this held at a
  window of 7 and not at windows of 1 and 3 with random births. It is not a result about sharing at the moment of
  a catch, gifts still create energy, predators still move at random, prey do not flee, and none of it is in the
  PredPreyGrass world.
- **Codex review of this draft (2026-12-08, gpt-6.1-sol, medium):** the rule, endpoints and thresholds match what
  the pilot ran at W7. Two gaps, both fixed: the act-count check allowed missing acts (now an equality, with a
  test), and the hard stop lacked rung 13d's sentence on amendments.
- **Cost:** the second pilot's W7 runs took 240 to 295 s each (16 at once, other jobs on the machine), so the 400
  runs should take about 2 to 2.5 hours on 16 processes; to be measured with the registered model before the run.

## Open idea: risk pooling as the source of the benefit (noted 2026-12-02, not registered)

Every rung so far assumes the benefit: a gift costs c = 0.5 and is worth b = 1.5 to the recipient (b / c = 3). The
indirect-reciprocity ladder stopped on exactly this point. A plain 1:1 transfer collapsed even with real
reputations (its screen 16b; it held only from about a 2× benefit), and a benefit from food above a storage limit
gave an effective b / c of only about 1.2-1.33, below the model's threshold of about 1.6 (its rung 18b). In its
PredPreyGrass port, helping with b / c = 3 assumed was carried by local, related recipients (relatedness 0.88 nearby
against 0.08 global), not by reputations. See `../../indirect_reciprocity/ladder/README.md` (on `main`).

**Risk pooling** is the candidate ecological source of the benefit, and it belongs on this ladder rather than the
indirect-reciprocity one: food sharing that evens out hunting luck is classically held together by repeated
exchange with the same partners, which is direct reciprocity. This ladder's goal (solo hunters sharing catches with
remembered partners) already describes it, and rungs 8b (lumpy food) and 9b (conserved transfer, the benefit only
from the recipient's state) are its planned ingredients. What is added here is a check before 9b:

- **Mechanism.** A 1:1 transfer creates a benefit only if a unit of food is worth more to the recipient than to the
  donor: effective b / c = V′(recipient's store) / V′(donor's store), where V(S) is the expected future survival and
  reproduction of an individual with store S. That needs V to be concave over the stores where gifts happen, and
  food that comes in large packets at different times for different individuals.
- **Likely problem.** With a starvation line and a store needed for births, V(S) is probably S-shaped rather than
  concave: energy just below the birth threshold is worth a lot to the donor too. This is a candidate explanation
  for the indirect-reciprocity ladder's 16b and 18b failures; it was not tested there.
- **The birth rule works against pooling too (added 2026-12-02).** From rung 7a on, the parent is drawn with
  probability proportional to exp(δ S / T): S is the store, δ the leak, T the temperature. That weight is convex
  in S, so a type with more spread in S gets more expected weight at the same mean (the factor exp(Var / 2) for a
  normal δ S, rung 8a's screen). Lowering the spread, which is what pooling does, is then penalised by the parent
  draw itself, not only by an S-shaped V. Rung 7b's eligibility step S ≥ κ adds a threshold on top. The shared
  screen should therefore estimate V(S) from the model's whole birth and death rule, not from the ecology alone,
  and a comparison may only mean something once births come at a threshold (rung 10) instead of from the softmax.
- **Shared theory screen (before rung 9b, and useful to both ladders).** Estimate V(S) in the rung-8b/9a model
  (for example from the realized survival and births that follow a given store), and compute the effective b / c
  for the donor-recipient store pairs that actually occur when a gift is given. Compare it with the reciprocity
  threshold of the current stack.
- **If it falls short,** list what would make V concave (a storage cap, spoilage over time, rarer and larger
  catches, a lower birth threshold) and register any such change as its own ingredient, since it is chosen rather
  than given by the ecology.
- **Separation from other routes.** As in rung 11b, a met result needs the shuffled-memory control to fail; kin
  and spatial assortment are the routes that took over in the indirect-reciprocity port.
- **Prior code (added 2026-12-02).** Collin Lysford's NetLogo vampire-bat model (2017, `bats.nlogo`, no licence
  stated, not copied here) builds on the same argument: blood sharing with non-kin pays because food has
  diminishing marginal utility, so trades that are equal in amount benefit both bats over time (it cites Carter
  and Wilkinson 2015, Proc. R. Soc. B 282: 20152524). Donors there decide from the lifetime amounts shared and
  owed with each partner, and the model has hunting luck, starvation, pregnancy costs and inheritance of the
  sharing traits. It has no control that removes the partner history, and the diminishing utility is stated in its
  description rather than measured, so it shows the idea can be coded in an ecology but does not test it.

Not yet agreed as a rung; it needs a proposal and the user's agreement like every other step.

## What the ladder would show if it reaches the goal

That direct reciprocity maintains costly food sharing in a world with energy, starvation, population size set by
food, movement and predator-prey dynamics, against a control that removes the personal history. This would hold
from a cooperative start and at the settings tested. It would not show the origin of reciprocity (side rung S1
and later), sexual reproduction, or partner choice. Partner choice (leaving a partner who defects; "out for tat",
Izquierdo et al. 2010) is a separate ingredient and could be a side line after rung 9b. The ecological model
`../direct_reciprocity_model.py` includes conditional leaving, but its ablations (`memory_off`, random partners)
do not isolate leaving from conditional helping.

## Codex review of this plan (2026-11-30, gpt-6.1-sol, medium)

Codex re-audited the Moran data (all five scenarios match the summary, seeds 0-99) and replayed seed 0 exactly.
Its points and what changed:

- Starting frequencies are sampling probabilities, and endpoints come from the pre-replacement history entry:
  both now stated in rung 0.
- The population-size lesson overstated the N = 2,000 need (N = 1,000 already gave 82/100): corrected.
- Partner choice was not isolated as load-bearing in the ecological model: wording corrected.
- `partner_persistence_probability` = 0 is not "no re-encounter": arm renamed and its limits stated.
- The rung-1 control lacked rules for eligibility, strangers, replacement, WSLS records and random streams:
  now specified, and changed from "random other pair's record" to the actor's own record of a random other
  partner (keeps the actor's own experience). The collapse prediction is now a hypothesis for the theory screen;
  the incorrect TFT example was removed.
- Rung 2 changed selection strength with b = 3, c = 1: now b = 1.5, c = 0.5, which keeps R and S.
- Rung 3 left WSLS undefined under alternation; rung 4 conflated failed help with action flips: both now flagged
  or specified.
- Rung 6 added two ingredients: split into 6a (N) and 6b (bounded memory); horizon now in turnovers.
- The energy block mixed an explicit b > c with energy transfers: 7a states the conversion, and a new rung 9b
  makes transfers conserved so that the dilemma must come from the ecology.
- Rungs 9-10 left vacancies and carrying capacity open: now specified (refilled at 9a, not at 10; fixed total
  inflow with a maintenance cost).
- Global births do not close network reciprocity: 11a states this; 11b is now a 2 × 2 (memory × births).
- Rung 13 bundled prey capture and prey dynamics: split into 13a and 13b.
- Gurven (2004) page range now the target article (543-560); Carter & Wilkinson's caveat added. The other
  references were confirmed.
- Targeted re-review of these changes: one further finding. A separate shuffle stream does not keep later random
  draws matched across arms, because GTFT's draw depends on the record it reads (checked deterministically).
  The pairing claim is now limited to the starting population. No other material defects.

## References

- Axelrod, R. & Hamilton, W. D. (1981). The evolution of cooperation. *Science* 211, 1390-1396.
- Carter, G. G. & Wilkinson, G. S. (2013). Food sharing in vampire bats: reciprocal help predicts donations more
  than relatedness or harassment. *Proc. R. Soc. B* 280, 20122573.
- Dugatkin, L. A. & Wilson, D. S. (1991). Rover: a strategy for exploiting cooperators in a patchy environment.
  *Am. Nat.* 138, 687-701.
- Enquist, M. & Leimar, O. (1993). The evolution of cooperation in mobile organisms. *Anim. Behav.* 45, 747-757.
- Gurven, M. (2004). To give and to give not: the behavioral ecology of human food transfers. *Behav. Brain Sci.*
  27, 543-560.
- Izquierdo, S. S., Izquierdo, L. R. & Vega-Redondo, F. (2010). The option to leave: conditional dissociation in
  the evolution of cooperation. *J. Theor. Biol.* 267, 76-84.
- Nowak, M. A. (2006). Five rules for the evolution of cooperation. *Science* 314, 1560-1563.
- Nowak, M. A. & Sigmund, K. (1994). The alternating prisoner's dilemma. *J. Theor. Biol.* 168, 219-226.
- Trivers, R. L. (1971). The evolution of reciprocal altruism. *Q. Rev. Biol.* 46, 35-57.
- Wilkinson, G. S. (1984). Reciprocal food sharing in the vampire bat. *Nature* 308, 181-184.
