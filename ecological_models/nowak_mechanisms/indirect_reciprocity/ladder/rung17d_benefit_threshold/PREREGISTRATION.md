# Rung 17d: how much must help be worth? Pre-registration (2026-12-23)

**Status: REGISTERED 2026-12-23, before any registered run.** Written at the user's request ("write the
pre-registration for the benefit threshold test", 2026-12-23), after the proposal of the same day (rerun rung 17c at
b / c = 2 and 1.5 with pass bars), and revised after a Codex review of the first draft (below). **Approved by the user
on 2026-12-23 ("run the full design")**, with the draft's defaults for the open decisions: Part 2 at 200,000 states,
settings as drafted (no 2.75). This reopens the closed indirect-reciprocity ladder for this one test (PredPreyGrass
CLAUDE.md section 3, point 8). The code (`threshold.py`, `run_threshold.py`, `run_all.sh`, `tests/`) was reviewed by
Codex and its findings fixed before the run; one fix corrected the budget rule (section "Budget check"). One attempt,
hard stop after it.

**The proposal was changed by a pilot (disclosed below, run before this draft).** From no helping at all, helping
became established in **0 of 10** pilot runs at each of b / c = 2.5, 2, 1.5 and 1.25 within 160,000 states, against
**6 of 10** with the same seeds at b / c = 3. Registered as proposed, with pass bars at 2 and 1.5, the test would very
probably have failed (my estimate: pass under 10%). The draft therefore turns the question around: it registers
whether helping **fails** at the tested benefits, arising and lasting separately. That bears on why reputation did not
work in predator-prey-grass, where help from surplus food was modelled at about 1.2-1.33 times its cost.

**Duration and chance first.**
- **Duration:** about 125-190 CPU-hours (a planning estimate from the pilot's costs, below), about 4-6.5 hours of wall
  time if 30 workers are kept busy. A first look at 10% is registered, because the upper end passes 6 hours.
- **Chance that both registered claims (C1 and C2 below) are supported:** about 70%.
- **Chance that it moves the project's target** (level 1 among predators in predator-prey-grass: cooperation starting
  rare arises and lasts while defectors keep arising): about 0-1%. It cannot give a level: it lies outside
  predator-prey-grass and is expected to find failures.
- **What it is for:** the goal's second half, "or explain why it does not". It shows how far the benefit of a helping
  act can fall before helping by reputation stops arising, and stops lasting, in the one model where it reached level 1.
  A future predator-prey-grass design with reputation would then have a value to aim for, instead of the assumed 3.

- **Goal:** explain why cooperation by reputation did not arise in predator-prey-grass (section 1 of PredPreyGrass
  CLAUDE.md: "does this help cooperation emerge, *or explain why it does not*").
- **How:**
  - The indirect-reciprocity grid model reached level 1 at 320 cells, with a dilemma, with help worth 3 times its cost,
    by assumption.
  - The ladder's theory screen of help from surplus food (rung 18b, `../rung18b_surplus_benefit/THEORY_SCREEN.md`)
    modelled an effective b / c of 1.2-1.33 and compared it with a threshold of about 1.6, taken from the ladder's
    first rung (the simple model, rung 0). A 1:1 transfer (b / c = 1) collapsed (rung 16b).
  - Whether the ecological model needs more than 1.6 was never measured. The pilot below suggests that it does.
  - This test lowers only the benefit b (cost c = 1 unchanged) and asks, separately, whether helping still becomes
    established from none (Part 1) and whether established helping still lasts after the benefit is cut (Part 2).
- **Where:**
  - Documents and code in this folder,
    `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17d_benefit_threshold/`.
  - Code, after approval: `threshold.py`, `run_threshold.py`, `tests/`, cloned from
    `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17c_emergence/`
    (`emergence.py`, `run_emergence.py`), because that is the run being varied. The only change in the model call is
    `b`, passed explicitly through `lasts._kw(gens, b=...)`.
  - It imports `.../ladder/level2_lasts/model.py`, `.../ladder/level2_lasts/lasts.py`, `.../ladder/level1/level1.py`
    and `.../ladder/rung17c_emergence/emergence.py` without editing them; the runner checks that they are
    byte-identical to their versions at the commit of rung 17c's verdict (`09f0e2c`).

## Setting

Rung 17c's run (`../rung17c_emergence/PREREGISTRATION.md`, section "Setting") unchanged, except for the benefit:
- rung 17a2's model on a 20 × 16 = 320-cell grid, 320 food units per state, local observation, private views,
  standing assessment, q = 0.8, catches of 8, foraging, help paid from the store (the helper loses c / k, the receiver
  gains b / k), background death 0.1 per state, offspring placed in random order, heritable genes g and b;
- arms T (reputations intact) and X (shuffled);
- mutation at rung 17a2's rule; one D0 or Dhalf immigrant (alternately, D0 first) every 200 states;
- reseeding in blocks of 20,000 states: model seed `seed × 1,000 + j`, immigration generator
  `default_rng((seed, j, 17))`.

**Benefit b / c:** 3 (reference, only in Part 2 and Part B), 2.5, 2, 1.5, 1.25. The last is about the value modelled
for predator-prey-grass.

**A test** (written before the run) requires that `threshold.py` with b = 3 reproduces block 0 of rung 17c's T run of
seed 2000 exactly from its saved checkpoint: the whole checkpoint (biological state, mean g, rows and immigrant log),
not only mean g, which is all the pilot compared.

## Part 1: does helping become established from none?

Rung 17c's run, from 320 defectors (genes (0, 0), zero energy, views all good), 600,000 states.
- **b / c:** 2.5 and 2.
- **Runs:** 100 per arm per setting, seeds 3000-3099; T and X share seeds.
- **Measures:** rung 17c's, unchanged. w(s) is the mean of mean g over states s − 999 .. s.
  - **Established:** w ≥ 0.9 at some state of the run (first such state s_E).
  - **Holds** (rung 17c's definition): lives to 600,000, s_E ≤ 450,000, w ≥ 0.5 at every s from s_E to the end, and
    mean g of the last 100 states ≥ 0.5.
- **Classification of a setting, by establishment (the registered measure of arising here):**
  - **fails to arise:** at most 20 of 100 T runs become established;
  - **arises:** at least 80 of 100 T runs become established, and at least 90 of 100 X runs never do;
  - **undecided:** otherwise.
- The count of T runs that hold, and rung 17c's classification by it (80 of 100 hold and E2 for X), are reported for
  every setting, but are not part of a claim: a run that becomes established and later collapses has arisen, and does
  not count against arising.
- No b / c = 3 arm is rerun here. Rung 17c (190 of 200 T runs established, 177 held; same code) is a reference from an
  earlier batch, for comparison, not a paired contrast; the pilot's same-seed runs at 3 are disclosed below. This saves
  about 100 CPU-hours (rung 17c spent 201.5 on 400 runs).

## Part 2: does established helping last when the benefit is cut?

- **Start:** the state at 600,000 of the first 100 rung-17c T runs that held, in seed order (from
  `rung17c_emergence/data/analysis.json`). All evolved at b / c = 3 and are established, at about 320 individuals.
- **Run:** reputations intact, mutation and immigrants as above, b lowered at the start, 200,000 states. Run seeds
  4000-4099 (run i continues source run i).
  - **Disclosed restart detail:** the source's last immigrant came at state 599,800 (none at 600,000). The continuation's
    first comes at its state 200 (a D0), so there is a gap of 400 states, and lineage bookkeeping starts afresh. All
    benefits share this.
- **b / c:** 3 (reference, same batch), 2.5, 2, 1.5, 1.25.
- **A run lasts** if it lives to state 200,000, w(s) ≥ 0.5 for every s from 1,000 to 200,000 (w computed from this
  run's own states), and mean g of the last 100 states is ≥ 0.5.
- **Classification of a setting:** **lasts** (at least 80 of 100 runs last), **fails to last** (at most 20 of 100),
  **undecided** (otherwise).
- **Validity:** if fewer than 90 of the 100 reference runs (b / c = 3) last, Part 2 is invalid and C2 is inconclusive.
  No cause is assigned to such a miss.
- **What Part 2 measures:** whether helping that evolved at b / c = 3 withstands an abrupt cut in the benefit, within
  200,000 states. It is conditional on those starts (their stocks, population, views and genes). It does not show
  whether helping could persist at the lower benefit in the long run from other starts, and, having no shuffled arm,
  it makes no claim that lasting at a lower benefit depends on reputations.

## Part B: is there still a dilemma?

The level-1 test's Part B (`ecological_models/level1_ir/README.md`) at each b / c of 3, 2.5, 2, 1.5 and 1.25, with new
seeds: 20 mixed runs (seeds 5000-5019) and 10 + 10 pure runs (seeds 5020-5029), shuffled arm, mutation off.
- **Within-group disadvantage:** upper 95% bound of the discriminators' mean share at state 200 below 0.5.
- **Group benefit:** lower 95% bound of (all-discriminator minus all-defector mean population over states
  501-1,000) above 0. Bootstrap as there.
- The two tests are reported separately per setting, with "dilemma: yes" if both pass. A failed test may mean that the
  condition is absent or that 10-20 runs could not show it. Part B does not gate C1 or C2.

## Registered claims

Each claim is about the tested values only, in this model, within the stated lengths.

- **(C1) At b / c = 2, helping does not become established from none:** Part 1 at 2 is classified **fails to arise**
  (at most 20 of 100 T runs established within 600,000 states).
- **(C2) After a cut from 3 to 1.5 or to 1.25, established helping does not last:** Part 2 is valid, and at both 1.5 and
  1.25 it is classified **fails to last** (at most 20 of 100 runs last over 200,000 states).
- **Verdict per claim:**
  - **incomplete, no verdict** after a user stop;
  - **inconclusive** after a budget stop; for C2 also if Part 2 is invalid; and for a claim if more than 5 of 100 runs
    died out in any setting and arm the claim uses (C1: Part 1 at 2, T and X; C2: Part 2 at 1.5, at 1.25 and the
    reference at 3);
  - otherwise **supported** if the classification above holds;
  - **contradicted** if the opposite classification holds (C1: Part 1 at 2 **arises**; C2: at 1.5 or 1.25 the setting
    **lasts**);
  - otherwise **undecided**: neither supported nor contradicted, and no conclusion is drawn.
- **Reported, not criteria:**
  - the classification of every setting (Part 1 at 2.5; Part 2 at 2.5 and 2) with each count and its 95% interval;
  - holds per setting in Part 1; first-rise and establishment times, false starts, X's highest w;
  - in Part 2, the state of the first fall below 0.5, whether w came back above 0.5 (entry check 7), and the
    population (mean of the populations recorded every 100 states);
  - Part B's two tests per setting.

**Consequence.**
- **If C1 and C2 are supported**, the site and the evidence page say, for this model, with the actual counts: at
  b / c = 2, helping by reputation became established from none in at most 20 of 100 runs within 600,000 states, and
  after a cut from 3 to 1.5 or 1.25, helping lasted 200,000 states in at most 20 of 100 runs. The value modelled for
  predator-prey-grass (about 1.2-1.33) lies below 1.5 and 2 and around 1.25. This is **consistent with** a too-small benefit being enough to explain why reputation did not work in
  predator-prey-grass, **but does not show it**: the two worlds differ in much more than the benefit. If failure at 2
  also implies failure at every lower value (an assumption, not tested), C1 also suggests that the simple model's
  threshold of 1.6, used in rung 18b's screen, understates what arising from none needs in the ecological model.
- **If a claim is contradicted** (helping becomes established at 2, or lasts after a cut to 1.5 or 1.25), that is
  reported as the more informative result: the benefit could then fall below 3 further than the pilot suggests. Even
  then, 1.2-1.33 is not shown to be enough.
- **If a claim is undecided**, the counts are reported, with no conclusion.
- No level label changes. No count in the re-grade changes.

## First look at 10% (Part 1 at state 60,000; informs the user, not a kill rule)

Part 1 and Part B start first. When every Part 1 run has reached state 60,000 (about 10% of Part 1, and about 6% of the
expected total CPU time), report T and X counts of first rises and establishments per setting, Part B, the CPU time and
the projected total, a new prediction for C1 and C2, and advice to continue or stop. Part 2 starts after the look.

## Budget check (after Part 1 has reached state 300,000 and Part 2 has finished)

Project the cost of the rest of Part 1: each living run that is established (w ≥ 0.9 by then) at 6.8 CPU-seconds per
1,000 states, each other living run at its own CPU time per state so far. Add the CPU time spent (Part B, Part 1 and
Part 2). If the total exceeds **250 CPU-hours**, stop: inconclusive. The check is made once and not repeated. This is a
checkpoint rule, not a hard cap. No futility rule: a failure to arise is a result here.

**Corrected before the run (disclosed).** The approved draft projected *every* living Part 1 T run at the established
rate, and Part 2's unfinished runs at 5.6 CPU-seconds per 1,000 states, at state 300,000 of Part 1. The code review
showed what that implies: runs with little helping cost about 1 CPU-second per 1,000 states, so the rule would have
projected about 230-320 CPU-hours for a run expected to cost about 150, and would probably have stopped, as
"inconclusive", a run that was within budget. Rung 17c's rule, copied here, fitted a run in which most T runs became
established; this one expects few to. The correction projects each run at its own rate unless established, and moves
the check to after Part 2, so that Part 2 enters with its actual cost. It was made before any registered run and touches
no claim, bar or classification.

## Order and files

1. Tests (pytest exit code 0): the b = 3 reproduction of the whole block-0 checkpoint, b passed to every model call, a
   fresh-process restart, the inherited-file check.
2. Part B, then Part 1 to 60,000, on 30 workers; the first look (with Part B).
3. Part 1 to 300,000 and all of Part 2, in one queue (Part 1 first); the budget check. Part 1 to 600,000; the analysis.
4. A user stop (`data/user_stop.json`) halts every run at its next block boundary; the analysis then reports counts to
   each run's own state, gives no classification and no verdict ("incomplete").

Raw output to `~/simulation_results/ir_rung17d/`, summaries to `data/`. Experiment hash over the inherited files and
this rung's code, on every output.

**Hard stop:** one attempt. No other benefits, lengths, starts, bars or seeds without a new approval.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

- **1 (cheating pays):** met, inherited (D0 fixed in 51% of the lasts test's shuffled trials at b / c = 3); Part B
  checks the within-group disadvantage at every b / c.
- **2 (the ecology produces the benefit) and 3 (more food, not moved):** missing by design: the benefit is the variable
  set by hand. This is a map of the assumption, not a design that could pass a level.
- **4 (protection acts many times per life):** met.
- **5 (strict at least as good as lenient):** partial, as in rung 17c.
- **6 (evolving traits, mutation, half-hearted cheaters):** met; the pilot below is this check.
- **7 (recovery):** Part 2 reports falls and whether w came back.
- **8 (control loses cooperation; tests finish):** Part 1's X arm; no neutral trials are needed.

## Pilot before registration (disclosed)

Run on 2026-12-23 between 12:35 and 13:02 CET, before this draft, with seeds outside every registered set. Scripts in
this folder; output in `data/pilot.json`, `data/pilot2.json`, `data/pilot3.json`. The pilot set the benefit through a
process-wide override of `lasts._kw` (`pilot_threshold.set_b`); the registered code passes b explicitly.

**Check:** with b = 3 passed explicitly, mean g over block 0 of rung 17c's T run of seed 2000 was reproduced exactly
(the other contents of the checkpoint were not compared).

**Arising from none** (rung 17c's run, seeds 9000-9009, 160,000 states):

| b / c | T runs with a first rise (w ≥ 0.5) | T runs established (w ≥ 0.9) | X runs with a first rise |
|---|---|---|---|
| 3 (T only) | 7 of 10 | **6 of 10** (at 54,735-150,044) | not run |
| 2.5 | 1 | **0** | 0 |
| 2 | 2 | **0** | 0 |
| 1.5 | 0 | 0 | 0 |
| 1.25 | 0 | 0 | 0 |

No run died out. At b / c = 3, 68 of rung 17c's 200 T runs (34%) were established by state 150,000
(`../rung17c_emergence/RESULTS.md`).

**Established helping with the benefit cut** (end states of the first 10 rung-17c T runs that held, in seed order: seeds
2000-2009; 100,000 states, seeds 9100-9109). The pilot counted runs with w ≥ 0.5 throughout; it did not apply the
registered condition on the last 100 states.

| b / c | Runs with w ≥ 0.5 throughout | First fall below 0.5 (state) | Population (mean per run, range over runs) |
|---|---|---|---|
| 3 | 10 of 10 (lowest w 0.986) | none | 320 |
| 2 | 3 of 10 | 1,640-81,020 | 96-168 |
| 1.5 | 0 of 10 | 2,336-39,803 | 94-98 |
| 1.25 | 0 of 10 | 2,749-33,199 | 94-96 |

**Dilemma (the level-1 test's Part B, its own seeds 950-979):** discriminators held a share of 0.0 at state 200 in all
20 mixed runs at every b / c. Mean population over states 501-1,000 (means over 10 runs; no intervals computed):

| b / c | All discriminators | All defectors |
|---|---|---|
| 3 | 320.0 | 96.7 |
| 2 | 230.0 | 96.7 |
| 1.5 | 111.8 | 96.7 |
| 1.25 | 98.3 | 96.7 |

At 1.25 a world of helpers is barely larger than a world of defectors.

**Cost:** low-helping runs about 100 CPU-seconds per 100,000 states; established runs at b / c = 3 about 560; runs after
a cut to 2, 1.5 or 1.25 73-223 per 100,000 states. Part 2 at 2.5 was not piloted.

**Duration estimate (assumptions, not results):** Part 1 about 65 CPU-hours if no run becomes established (400 runs ×
600,000 states at 100 s per 100,000), up to about 110 if half the T runs at 2.5 are established for half their length;
Part 2 about 60-80 (reference 31, 2.5 between 9 and 31, the three lower values together about 20); Part B under 1.

**What the pilot chose:** the turn from pass bars to failure claims, the settings (2.5 added between 2 and 3), 100 runs
per setting, Part 2's length (200,000, twice the pilot's; its latest observed fall came at 81,020, which does not bound
later falls), and the classification bars (rung 17c's 80%, mirrored at 20%; descriptive conventions, not significance
tests: 20 of 100 has a 95% interval of about 13-29%).

## Forecast (subjective; based on the pilot)

| Event | Chance |
|---|---|
| Part 1 at 2: fails to arise (at most 20 of 100 established) | 80% |
| Part 1 at 2.5: fails / undecided / arises | 50% / 40% / 10% |
| Part 2 valid (reference lasts) | 97% |
| Part 2 at 2.5: fails / undecided / lasts | 25% / 40% / 35% |
| Part 2 at 2: fails / undecided / lasts | 55% / 43% / 2% |
| Part 2 at 1.5 and at 1.25 both fail | 93% |
| Part B group-benefit test not passed at 1.25 | 60% (a guess: the pilot gave means only) |
| **C1 and C2 both supported** | **about 70%** |

## Decisions for the user before approval

**Decided by the user on 2026-12-23 ("run the full design"):** 1, this design; 2, 200,000 states; 3, as drafted.

1. **This design** (failure claims, about 4-6.5 hours); **the proposal as first made** (pass bars at 2 and 1.5;
   predicted pass under 10%, so not recommended); **Part 2 and Part B only** (about 2 hours; answers "lasts", not
   "arises"); or **no run** (the pilot already shows the pattern informally, and it could be reported on the site as a
   disclosed pilot).
2. **Part 2's length:** 200,000 states (this draft) or 100,000 (the pilot's; halves Part 2's cost).
3. **Settings:** as drafted, or add 2.75 in Part 1 to narrow down where arising fails between 2.5 and 3 (about 30-110
   more CPU-hours, depending on how many runs become established).

## Review (Codex, gpt-6.3-astra, medium, 2026-12-23, of the first draft)

Verdict "revise before approval". Material findings, all addressed in this revision:
1. **C1 mixed arising with lasting** (a run that became established and then collapsed counted against arising). C1
   now uses establishment; holds are reported separately.
2. **The claims stated thresholds** ("needs more than 2") that only tested values can support. The claims are now about
   the tested values; the comparison with 1.6 names its monotonicity assumption.
3. **The verdict logic was wrong**: a count of 21-79 was treated as contradicting a claim, and an invalid reference made
   C2 "not supported". Now: supported, contradicted (only the opposite classification), undecided, inconclusive (budget,
   invalid reference, extinctions per setting and arm), incomplete.
4. **The link to predator-prey-grass was too strong.** Now "consistent with … but does not show it"; "measured" became
   "modelled".

Other points, also addressed: Part 2 is described as resilience to an abrupt cut, conditional on its starts, without a
reputation claim, and the 400-state immigration gap at the restart is disclosed; Part B reports its two tests
separately and a "no" may be lack of precision; the first look now comes before Part 2 starts (it came after up to a
third of the CPU time); the reproduction test covers the whole checkpoint, and the pilot's narrower check is stated; the
pilot tables name their measures (population as a mean per run; holding without the last-100 condition); the cost
figures state their assumptions; "almost surely" and the forecast of under 5% were softened. Codex confirmed that every
pilot count, range and mean in the tables matches the pilot output, and that the pilot's benefit override and its
continuation from saved end states worked as described.

**Targeted re-review (same model and effort, same day):** findings 1, 2 and 4 fixed; 3 partly. It left two points, both
fixed: the extinction rule now names every setting and arm each claim uses, including Part 2's reference; and the
consequence wording now gives the counts (at most 20 of 100, not none) and says that 1.2-1.33 lies around 1.25, not
below it.

**Code review (Codex, gpt-6.3-astra, medium, 2026-12-23, before the run).** Four material findings, all fixed:
1. The budget check came after Part 2 but projected rates as if before; and (found with it) the registered projection
   was miscalibrated. Corrected as disclosed in "Budget check".
2. X runs were projected at their setting's pooled rate instead of each run's own rate. Now each run's own rate.
3. A stopped run would still have received final classifications. Now "not classified (incomplete)".
4. The budget check could be rerun after the last segment and overwrite its decision. It now refuses to run twice.

Minor findings, also fixed: the first look now includes Part B and a combined projection; "came back above 0.5" now
counts any return after the first fall, not only the last state; 95% intervals added for X's never-established count
and for holds. Tests were added for each (19 tests, pytest exit code 0). Codex confirmed that seeds, lengths, Part 2's
sources and continuation, the establishment and lasting measures, the classification bars and the C1 and C2 verdict
logic match this registration.
