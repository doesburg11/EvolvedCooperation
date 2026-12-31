# Camp fire level test: pre-registration

**Status: REGISTERED 2026-12-31, after the Codex review below and before any registered run.** Approved by the user on
2026-12-31 ("do the camp fire level test"). Reopens the camp fire line (closed 2026-12-22) for this one test
(PredPreyGrass CLAUDE.md section 3, point 8). One attempt, hard stop after it.

**Duration and chance first.** About 45 to 60 CPU-hours (budget 150), about 2 to 3 hours on 30 workers; under 6 hours, so
no first look is registered. Chance of the label **level 1** (helping starting rare arises and lasts while defectors keep
arising): **about 10%**. Chance of level 2 or higher (helping, once common, keeps out the tested cheaters): about 40%.
Chance that this moves the project's target (level 1 among predators in PredPreyGrass): about 1%, because the model
lies outside PredPreyGrass and its warmth rule is set by hand.

**The 10% is lower than the 45% of the proposal.** Two things came up while the test was written, before any run:
- In the screen every run started with nobody following warm camps. Following costs nothing where there is no fire, so a
  strict rare start has to let it drift. Then a lone helper's camp fills with non-helpers that follow its warmth. The
  label rests on that start; the screen's start is run beside it and reported.
- Evolved helpers bring about half the fuel they could (0.48), so a half-helper is close to them.

**What else it is for.** The screen left the camp fire at "partial tests point to level 1". This test replaces that with
a tested grade. A missed criterion says which part fails: lasting against half-helpers, or arising among predators that
follow warmth. A stop at the gate, the calibration or the budget would leave the question open.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma. The label and the dilemma mark are separate; the
  target needs both.
- **How:** the screen showed helping rising and staying under mutation at four fuel costs, and lost in two controls. It
  did not test named invaders against neutral markers. This test does, at one of those costs.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_level_test` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_screen` (same world, rules imported, not copied), with the test
  design of `EvolvedCooperation/ecological_models/level1_ir`.

## World and cost

The screen's world, unchanged ([`../camp_fire_screen/world.py`](../camp_fire_screen/world.py)): 144 camps of at most 14
places, hunting within 3 camps, living prey, PredPreyGrass upkeep, birth threshold and child energy; a full fire saves
30% of upkeep. [`world.py`](world.py) here imports those rules and adds lineage tags, saved populations, mutation that
can be switched off per trait, and immigrants. With none of these in use it gives the screen's rows exactly (test).

**One cost: 1.90 times the warmth a helper gives itself** (the screen's fourth cost, the second of the four that
passed). Chosen from the screen's results: it lies inside the band, away from both edges. Every verdict is for this
cost.

**Arms** (the screen's). In every arm one newborn in ten starts in a camp next to its mother's, and a newborn that
finds its camp full goes to one with room near by.
- **own:** the fire warms the helper's camp; newborns start in the mother's camp.
- **random fire:** a helper keeps its own warmth; the warmth for others goes to a random camp each step (which can be
  its own).
- **random birth:** newborns start in a random camp.

The two controls switch the mechanism off in two ways: where help goes, and who the camp-mates are.

## Resident populations

Ten per kind, saved whole. Trial i starts from population i mod 10.

| Kind | Seeds | How it is made | Used for |
|---|---|---|---|
| **helping** | 300,000 to 300,009 | the screen's own arm, 200,000 steps, fuel and following evolve; five start with nobody helping, five with everybody. **Then every predator gets the mean fuel of its population** | lasts |
| **following** | 301,000 to 301,009 | nobody helps and fuel cannot mutate; following mutates for 200,000 steps, so it drifts as it would with no fire anywhere | arises and the long run (**the label**) |
| **staying** | 302,000 to 302,009 | nobody helps, nobody follows, no mutation, 20,000 steps (the start of the screen's runs) | arises and the long run (reported) |

- **Why the helpers' fuel is evened out.** An evolved population holds a few residents with almost no fuel, kept there
  by mutation. With the mechanism off these would out-compete a half-helper, so the framework's control ("the same
  invader takes over") could not be passed by any design. With every resident at the mean, each invader meets only
  helpers, in the intact world and in the controls. Camps, energy and following stay as evolved. The cost of this
  choice: the test is of invasion into helpers that all bring the same fuel. The evolved spread of fuel is tested only
  in the long run.
- **Gate:** every helping population has mean fuel of at least 0.25, over its second half and at its end (the screen's
  bar), and no population dies out. Otherwise the test stops there.

## Trials

A trial is a copy of a resident population in which two different residents, drawn uniformly, become founders. Both keep
their camp, energy and following. **Mutation is off.**
- Founder 1 is the tested type: a **never-helper** (fuel 0), a **half-helper** (half the residents' fuel), or a
  **helper** (fuel 0.5, the screen's fixed helper; one chosen type, not the range of mutants that arise by themselves).
- Founder 2 is a **neutral marker**: nothing changes but its tag.

The trial runs until both lineages are lost, one of them holds every predator (fixed), the predators die out, or
3,000,000 steps have passed (censored). Lineage sizes are read at 750, 3,000, 7,500, **15,000** and 30,000 steps; a
lineage that is resolved earlier keeps its size at the end. 15,000 steps is about 100 generations of a helping
population and about 125 of one without helping.

| Number | Part | Residents | Arm | Founder 1 | Trials |
|---|---|---|---|---|---|
| 0 | lasts | helping | own | never-helper | 100,000 |
| 1 | lasts | helping | own | half-helper | 100,000 |
| 2 | lasts | helping | random fire | never-helper | 20,000 |
| 3 | lasts | helping | random fire | half-helper | 20,000 |
| 4 | lasts | helping | random birth | never-helper | 20,000 |
| 5 | lasts | helping | random birth | half-helper | 20,000 |
| 6 | arises (label) | following | own | helper | 100,000 |
| 7 | arises (label) | following | random fire | helper | 20,000 |
| 8 | arises (label) | following | random birth | helper | 20,000 |
| 9 | arises (reported) | staying | own | helper | 100,000 |
| 10 | arises (reported) | staying | random fire | helper | 20,000 |
| 11 | arises (reported) | staying | random birth | helper | 20,000 |

Trial i of combination c has seed 10,000,000 + 1,000,000 x c + i. Jobs of 100 trials are launched in one random order
(generator seed 1). All control trials start from the saved own-arm populations: they test invasion in the time after
the mechanism is switched off, not at the state a control world would settle in.

**Measures.**
- **R** = summed size of the tested lineages over summed size of the marker lineages at step 15,000, over all trials of a
  combination. 95% interval from 10,000 resamples of the trials, taken in the order of their seeds (generator seed = the
  combination's number). A resample with 0 / 0 counts against a pass.
- **Fixations** of the tested lineage and of the marker, and censored trials. One-sided exact binomial tests of tested
  against marker fixations at 0.05. Censored trials count against a pass. "Fixes less often" also needs at least 10
  marker fixations.

**The invader set.** Never-helpers and half-helpers. Nobody refuses or signals in this model, so there is no cheater of
a signal and no helper that fails to refuse. A never-helper keeps the following of the resident it replaces; residents
follow at about 0.8, so most never-helpers follow warmth. A never-helper that always follows is not tested separately.

## Criteria

**Lasts, per invader.**

| | Arm | Criterion |
|---|---|---|
| a | own | upper 95% bound of R below 1 |
| b | own | fixes less often than the marker |
| c1 | each control | lower 95% bound of R above 1 |
| c2 | each control | fixes more often than the marker |

Lasts **passed** if all hold for both invaders. Criterion a asks for a shown disadvantage, which is more than the
framework's "does not grow faster".

**Arises, per kind of resident.**

| | Arm | Criterion |
|---|---|---|
| a | own | lower 95% bound of R above 1 |
| b | own | the helper fixes more often than the marker |
| b2 | own | lower 95% bound of the helper's fixation rate above the upper 95% bound of each invader's rate in the lasts trials (censored counted as invader fixations); inconclusive if those trials are spoiled |
| c1 | each control | upper 95% bound of R at or below 1 |
| c2 | each control | lower 95% bound of R(own) / R(control) above 1 (arms resampled separately) |

Criteria b and b2 are more than the framework asks for arises.

**A combination is spoiled** if the budget stopped it, or if censored trials and trials in which the predators died out
together are more than 1% of its trials.

**Verdict of a part, in this order:** inconclusive (a combination it needs is spoiled); failed (stopped for futility);
failed (a criterion missed); inconclusive (a criterion undecided: censored trials, too few marker fixations, or b2
without valid invader trials); passed.

## Dilemma (mechanism off: random birth)

Fixed types at fuel 0.5 and 0, nobody follows, no mutation, 20,000 steps, with the screen's own code. Run seed:
500,000 + 1,000 x kind of run + 100 x arm + run (kind 0 mixed, 1 everybody helps, 2 nobody helps; arm 0 own, 1 random
fire, 2 random birth).
- **Inside a mixed world:** 20 runs with 4 of 7 founders helping. Helpers' share at the end (a run that dies out counts
  as 1). Criterion: upper 95% bound of the mean share below 4/7.
- **Between worlds:** 10 runs with everybody helping and 10 with nobody. Mean number of predators over the 15 rows from
  step 6,000 to step 20,000, one row per 1,000 steps (0 for the rows after dying out). Criterion: lower 95% bound of
  the difference above 0. The same in the own arm is reported.
- **Dilemma: yes** if both hold. Bounds from 10,000 resamples of the runs (generator seed 7).

What this measures: the change of the helpers' share in a whole world whose camps are mixed by random birth, among
predators that do not follow. It is not a count inside single camps, and it holds for this way of switching the
mechanism off.

## The run with invaders arising

Start: a resident population without helping. Fuel and following both mutate (the screen's mutation, 1% per trait and
birth). **Every 2,000 steps one random predator becomes an immigrant**, in turn a never-helper (fuel 0) and a
half-helper (half its own fuel): 499 in a run. 1,000,000 steps (about 7,000 generations, five times the screen's
length). 100 runs per arm and kind of resident. Rows every 5,000 steps. Seeds: 610,000 + 1,000 x arm + run from
residents that follow, 620,000 + 1,000 x arm + run from residents that stay (arm 0 own, 1 random fire, 2 random birth).

Helping here starts from none: the first helpers are mutants. The measure is the **mean fuel of the population**, not
the fate of one helper type or lineage. w = mean fuel over the last 50,000 steps.
- A run **rises and holds** if w is at least 0.25 at every row from step 200,000 to the end and predators are left.
- A control run **loses helping** if mean fuel over the last 200,000 steps is at most 0.15. A run that dies out does not
  count as lost.

| | Criterion |
|---|---|
| L1 | own: at least 90 of 100 runs rise and hold |
| L2 | each control: at least 90 of 100 runs lose helping |
| L3 | own runs hold more often than each control's: one-sided Fisher exact p below 0.01 |

This is the strict reading: the share of all starts that rise and hold. The floor of 0.25 is the screen's bar; it is
about half of what evolved helpers bring, so a world of half-helpers would lie just under it. w is an average, so a
short dip can pass. Reported per run: the lowest w and the lowest single row after step 200,000, and the largest share
seen at the rows (one per 5,000 steps, so a peak between two rows is missed) of the descendants of all never-helper
immigrants together and of all half-helper immigrants together (a predator that immigrates twice counts under its last
kind).

## Label

- **Level 1 at cost 1.90, against never-helpers and half-helpers**, if lasts passed, and arises and the long run passed
  **from residents that follow**. Resistance to the invaders tested, not a general stability claim.
- Otherwise **level 2** if lasts passed, else **level 3** if arises passed from residents that follow, else **no
  level**. The parts that passed are named beside the label.
- The dilemma mark is "yes" or "not shown at this cost".
- Results from residents that stay are reported beside the label and do not change it. If the owner later grades by
  them, that is a decision taken after the results and is reported as such.

## Order, interim check and stops

Order: tests; residents (gate); calibration; first half of the trials; interim check; second half; dilemma; long runs;
verdict. The launcher runs the tests first. A stage refuses to start before the earlier ones are complete, if the code
changed (one hash over both worlds, the trials, the measures, the runner and the launcher), or if it was started before:
one run only, also after an interruption.

- **Calibration (sees no tested type):** 20,000 trials per kind of resident, own arm, both founders markers (seeds
  5,000,000, 6,000,000 and 7,000,000 + i for helping, following and staying). The test stops if, for any kind, more than
  1% are censored or die out, there are fewer than 10 fixations, founder 1 and founder 2 differ in fixations (two-sided
  exact binomial p below 0.01), or the 99% interval of R excludes 1 (resampling with generator seeds 50, 51 and 52).
  That would mean neutral trials do not finish or the two founders are not alike.
- **Kill rule, after the first half of every combination:** an own-arm lasts combination stops if the invader has more
  fixations than the marker and R above 1; an own-arm arises combination stops if the helper has no more fixations than
  the marker and R at or below 1. A stopped part has failed (stopped for futility). The reference is the marker in the
  same trials.
- **Budget:** checked once, at the same point. If CPU-hours spent plus those projected for the second half, the dilemma
  and the long runs exceed 150, the second half is not run and the parts that needed it are inconclusive; the dilemma
  and the long runs still run. It is not a hard cap. Counted is the CPU time of the worker jobs; compiling, the parent
  process and the resampling are left out (minutes).
- **Hard stop:** one attempt. No other costs, sizes, horizons, bars, seeds or mutation rates.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

| | Check | Here |
|---|---|---|
| 1 | Cheating pays at the level really reached | met in the screen (helpers fell in 10 of 10 mixed runs); measured again |
| 2 | The ecology produces the benefit, when rare and when common | partly: warmth per fuel is set by hand (accepted by the owner, 2026-12-22); when helping is rare the gain was 3.8 times the cost, when common the ceiling of the fire lowers it |
| 3 | More food, not moved food | met: upkeep is saved; a world of helpers held 26 to 27% more predators |
| 4 | Protection acts many times per life | met: the camp is there every step |
| 5 | Strict at least as good as lenient | does not apply: nobody refuses |
| 6 | Evolving traits, half-hearted cheaters, mutation | met in the screen; the long run here |
| 7 | Protection that ran down can recover | the long run starts from no helping |
| 8 | The control loses cooperation, also with newborns next to the parent; tests finish | random fire keeps newborns with the parent; the pilot's neutral trials all finished |
| 9 | Refusing pays the refuser | **missing**: nobody can refuse (the gate trial of 2026-12-24 stopped) |
| 10 | The cost of helping changes the number of births | **unknown**: not counted |
| 11 | Helping can spread while rare | **the open question of this test**: camp-mates' relatedness is 0.38 where nobody helps or follows; among predators that follow it is not known |

## Seen before registering (disclosed)

- **The screen's results** ([`../camp_fire_screen/RESULTS.md`](../camp_fire_screen/RESULTS.md)); the cost and the bars
  0.25 and 0.15 come from them.
- **A pilot with neutral markers only** ([`pilot.py`](pilot.py), `data/pilot.json`; own seeds). No helper or invader was
  placed. Two helping populations as evolved, not evened out (both from everybody helping; fuel 0.48, about 1,460
  predators, 1.3% with fuel under 0.05, camp-mates' relatedness 0.09 and 0.10) and two following ones (following 0.42
  and 0.51, relatedness 0.38, about 1,150 predators). In 12,000 and 6,000 trials with two markers: 16 and 8 fixations
  (9 against 7 and 3 against 5 by founder), none censored; a fixation took 60,000 to 501,000 steps (helping) and 48,000
  to 131,000 (following); a trial cost 0.16 and 0.10 CPU-seconds. Summed marker sizes at step 15,000 were 12,214
  against 13,856 in 12,000 trials, which is why the own-arm combinations get 100,000.
- **A dry run of the code** inside the tests: every stage on a tiny scale (80 or 40 trials per combination,
  populations burnt in for 10,000 steps). Its numbers were not read.

## Forecast (before any registered data; subjective)

| Event | Chance |
|---|---|
| Gate | 97% |
| Calibration lets the test go on | 92% |
| Lasts against never-helpers | 72% |
| Lasts against half-helpers | 48% |
| **Lasts passed** | **40%** |
| Arises among residents that follow | 30% |
| Arises among residents that stay (reported) | 80% |
| Dilemma: yes | 90% |
| Long run from residents that follow | 35% |
| Long run from residents that stay (reported) | 75% |
| **Label level 1** | **about 10%** |
| Label level 2 | about 30% |
| Label level 3 | about 10% |
| No level | about 50% |

## What it cannot show

- That kinship is the cause: random birth also changes who competes with whom, and following also sorts helpers.
- Anything beyond the two invaders, the one helper type, the one cost and this size of world.
- How invaders fare among helpers that differ in fuel, other than in the long run.
- That real fires work so: warmth per fuel, the 30% saving and the 14 places are set by hand.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.

## Run (repo root)

    ecological_models/camp_fire_level_test/run_all.sh        # the tests, then every stage

Python 3.11, numpy 2.3.3, numba 0.68.1, scipy 1.16.2. Raw output `~/simulation_results/camp_fire_level_test/`;
summaries in `data/`.

## Review before the run (Codex, gpt-6.3-astra, medium, 2026-12-31)

Fourteen findings and eight remarks on wording, all handled before registration. The review found no fault in the
world's rules, the tags, the founders or the statistics as coded.
1. **Half-helpers were excused from "takes over in the control".** Now asked of both invaders; to make that possible
   the helpers' fuel is evened out (section "Resident populations"). The run that checked whether residents stay as
   they are without mutation is no longer needed and was removed.
2. **An undecided control could count as "no advantage" for arises.** c1 now needs the upper bound at or below 1.
3. **b2 could use spoiled invader trials.** It is then inconclusive.
4. Censored and died-out trials now count together against the 1%.
5. Resampling now takes the trials in the order of their seeds, so the intervals can be reproduced.
6. The long run is named for what it measures (mean fuel of the population); the smoothing and the floor are stated,
   and the lowest single row is reported.
7. The dilemma measure is described for what it is.
8. Immigrants are reported as all descendants of each kind together, per run.
9. Predators count as zero only for the steps after dying out.
10. The long runs' fuel is stored unrounded.
11. Solved by 2.
12. The budget is described as checked once and not a hard cap; it now counts the dilemma runs.
13. The launcher runs the tests; checks no longer rely on `assert`; the hash covers the launcher; a stage cannot start
    twice, also after an interruption.
14. The combinations are numbered and the seeds written out.

Wording: the arms now name the one newborn in ten that starts next door and the random fire that can fall on the
helper's own camp; "a miss says which part fails" is narrowed; the invader set no longer says "no unconditional
cooperators"; the helper founder is called one chosen type; criteria that ask more than the framework are marked.

## Second review, of the fixes (Codex, gpt-6.3-astra, medium, 2026-12-31)

Limited to the changed parts. Findings 1 to 7, 9, 10 and 13 resolved. On evening out the helpers' fuel: no material
defect found; it makes takeover in the controls more attainable by removing the low-fuel residents, which the review
calls legitimate under the framework, and it narrows the conclusion to helpers that all bring the same fuel (stated
above). Four mismatches between text and code remained, all in the text, and were corrected there; the code did not
change after this review.
- The share of immigrants' descendants is the largest seen at the rows, one per 5,000 steps (finding 8).
- The budget counts the CPU time of the worker jobs only (finding 12).
- The seeds of the dilemma runs and of the calibration's resampling are now written out (finding 14).
- The number of predators in the dilemma is a mean over 15 rows, one per 1,000 steps, not over every step (new).

Finding 11 could not be checked inside the review's scope: whether a resample with 0 / 0 counts against arises c1. It
does (`analysis.upper` reads such a resample as infinity; test `test_bounds_count_undefined_resamples_against`).
