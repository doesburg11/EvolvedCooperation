# Camp fire, hunting closer to home: pre-registration

**Status: REGISTERED 2026-12-31, after the Codex reviews below and before any registered run.** Registered code:
hash `fbe989d50268978c` (in [`registered_hash.txt`](registered_hash.txt); a stage refuses any other code). Approved by the user on 2026-12-31 ("do the hunting range step in the camp fire
model"). Reopens the camp fire line (at its hard stop since the level test of 2026-12-31) for this one step
(PredPreyGrass CLAUDE.md section 3, point 8). One attempt, hard stop after it.

**Duration and chance first.** About 2 CPU-hours, about 10 minutes on 30 workers. Chance that the step is **PASSED**
(the screen's four checks hold at hunting ranges 2 and 1): **about 55%**. Chance that a pass moves the project's target
(level 1 among predators in PredPreyGrass: helping that starts rare arises and lasts while defectors keep arising):
about 2%, because a port would still need camps in PredPreyGrass and a test that can finish there.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma among predators in PredPreyGrass. This step gives
  no level. It tests one condition under which the camp fire's level 1 (EvolvedCooperation
  `ecological_models/camp_fire_level_test`, at hunting range 3) was reached.
- **How:** the paper note `PredPreyGrass/research_notes/camp_fire_in_predpreygrass` found that the two worlds differ
  most in how related a predator is to those it competes with for prey (r_c): 0.015 in the camp fire, where each hunt
  is on a ground drawn among 49, against 0.21 measured in PredPreyGrass, where a predator eats where it walks. The
  hunting range was 3 camps in every camp fire run so far. This step runs the screen's checks with hunting closer to
  home. Whether they still hold there is what a port would need to know first.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_hunting_range` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_screen` (its world, its runs and its checks; that is the module whose
  protocol this step repeats) with the stage bookkeeping of `EvolvedCooperation/ecological_models/camp_fire_level_test`.
  The proposal named the level test as the module to clone from; the screen is the closer fit, because this step runs
  the screen's checks and not the level test's trials.

## World and what changes

The screen's world ([`../camp_fire_screen/world.py`](../camp_fire_screen/world.py)): 144 camps of at most 14 places,
living prey on a ground per camp, PredPreyGrass upkeep, birth threshold and child energy; a full fire saves 30% of
upkeep. One newborn in ten draws its camp from the nine made up of its mother's camp and the eight around it (so about
9% start next door); a newborn that finds its camp full goes to one with room near by.

**One thing changes: the hunting range.** Each step a predator hunts on a ground drawn at random within `hunt` camps of
its own, in both directions: 49 grounds at range 3, 25 at range 2, 9 at range 1, and only its own ground at range 0.

In the screen's code the same number also set how far a predator looks for a warmer camp. [`world.py`](world.py) here
separates the two, and **the looking range stays 3** at every hunting range. Its loop is the screen's but for that one
line; with both ranges equal it gives the screen's rows exactly (test). Newborns, prey and everything else do not
depend on the hunting range. The measure r_c does, as it should: it weighs every other predator by how often the two
hunt the same ground.

**One cost: 1.4 x 1.5^(3/4) = 1.8976** times the warmth a helper gives itself, written 1.90 below: the level test's
cost. The net cost is 0.8976 of that warmth while the fire is below its ceiling.

**Hunting ranges: 3, 2, 1 and 0.** Range 3 is the reference: the screen's and the level test's world, run again in this
batch with new seeds. Ranges 2 and 1 are the tested ones. Range 0 is reported against a prediction and is not part of
the verdict.

## Runs

**Evolving runs** (the screen's): 200,000 steps, fuel and following mutate (1% per trait and birth), nobody follows at
the start. Starts: nobody helps (fuel 0) and everybody helps fully (fuel 1). One row per 5,000 steps holds the mean
fuel trait of the predators alive at that step. **A run's fuel** is the mean of the 20 rows from step 105,000 to step
200,000.

| Arm | What it is | Runs per range and start |
| --- | --- | --- |
| **own** | the fire warms the helper's camp; newborns start in the mother's camp, but for the one in ten above | 20 |
| **random fire** | a helper keeps its own warmth; the warmth it would give its camp goes to a random camp each step. One time in 144 that is its own camp, which then gets it on top of the helper's own warmth, up to the ceiling | 20 |
| **random birth** | newborns start in a random camp | 20 |
| *own, no following* (reported) | as own, nobody can follow warm camps | 10 |
| *random birth, no following* (reported) | as random birth, nobody can follow | 10 |

Seed: 1,700,000 + 10,000 x place of the range (3, 2, 1, 0 are places 0 to 3) + 1,000 x place of the arm (in the order
above, from 0) + 100 x start + run (runs count from 0). 640 runs.

**Runs with fixed types** (the screen's): 20,000 steps, nobody follows, no mutation, one row per 1,000 steps, measures
over rows 6 to 20. Per range 10 runs each with nobody helping, with everybody helping at fuel 0.5, and mixed (4 of 7
founders help at 0.5, newborns in a random camp). Seed: 1,800,000 + 10,000 x place of the range + 1,000 x kind
(0 nobody, 1 everybody, 2 mixed) + run. 120 runs.

The verdict stage first checks that the runs on file are exactly these 760, each once and with its own seed.

## Checks at each range (the screen's bars; 18 of 20 runs is the screen's share of 9 in 10)

**Died out:** the number of predators fell below two at some step of the run, the last one included. Such a run counts
for no check: it is neither "kept" nor "lost".

| | Check | Criterion |
| --- | --- | --- |
| 1 | arises | own arm from nobody helping: fuel at least 0.25 in at least 18 of 20 runs |
| 2 | kept | own arm from everybody helping: fuel at least 0.25 in at least 18 of 20 runs |
| 3 | lost with a random fire | fuel at most 0.15 in at least 18 of 20 runs, from each start |
| 4 | lost with random birth | fuel at most 0.15 in at least 18 of 20 runs, from each start |

**A range holds** if all four checks hold there. That is six counts of 18 in 20. It asks for two things together: that
helping is reliably there in the own arm, and that it is reliably gone in both controls.

**Reported at each range, not part of "holds":**
- whether the own arm keeps helping (checks 1 and 2), which control checks fail, and the runs that died out per arm;
- from the runs with nobody helping: camp-mates n, their relatedness r, the relatedness of competitors r_c, **the room**
  n (r - r_c) / (1 - r_c), and the screen's ratio r x b over c after competition, with its bar of 1.5. The room uses the
  means of n, r and r_c; the ratio averages r x b per predator, so the two need not agree exactly. These runs hold no
  helper: they measure the world a rare helper would meet, not how a rare helper fares;
- the dilemma mark of the screen: helpers fall in at least 9 of 10 mixed runs, and a world of helpers holds more
  predators than a world of non-helpers. As in the screen, this mark and the bar of 1.5 also need that no run with
  nobody helping or with everybody helping died out;
- the two arms without following; in the own arm from nobody helping, the evolved following, camp-mates and
  relatedness; per arm, both starts together, the sorting (camp-mates' fuel per unit of own fuel).

A reported measure that has no value (a division by zero) is written as missing and does not stop the verdict.

## Verdict

- **No verdict (INVALID)** if range 3 does not hold. The batch then does not reproduce the screen's four checks at this
  cost by this batch's rule; that alone would not show that the screen was wrong.
- **PASSED** if range 3 holds and ranges 2 and 1 both hold.
- **NOT PASSED** otherwise.

**What each outcome means.**
- **PASSED:** at this cost, world size and run length, the screen's four checks hold with hunting on 25 grounds and on
  9 grounds as they do on 49. It is a statement about those four checks. The named invaders and neutral markers of the
  level test are not run at these ranges, so the level 1 label stays a result at range 3.
- **NOT PASSED:** the four checks are not shown to hold together at the range that failed. What that says depends on
  the check that failed, and the write-up reads it from there and claims no more:
  - check 1 missed: helping did not reliably arise from nobody helping at that range (it may still be kept from
    everybody helping, which is check 2);
  - check 2 missed: helping was not reliably kept from everybody helping;
  - check 3 or 4 missed: helping was not reliably lost in that control. That need not mean it was kept there (the bar
    for lost is 0.15, the bar for kept 0.25). The checks then cannot tell at that range whether the camp's own fire
    and kin are what keeps helping, as at the screen's two lowest costs;
  - runs that died out are named, because a count can also be missed through them.
- **For the route into PredPreyGrass.** After NOT PASSED no further step on the route through camps is proposed. That
  is the registered decision: the route then failed the screen required of it. It is not a finding that helping
  cannot hold with hunting close to home. After PASSED the route stays open, with the other gaps of the paper note
  unchanged.
- **Range 0 (reported).** On paper the room is 0 there. If the own arm keeps helping at range 0 while both controls
  lose it, the prediction from the start (nobody helping, nobody following) is not enough to predict the outcome of
  200,000 steps of mutation, selection and following; it would not say why.

No framework level is claimed from this step, whatever the outcome.

## Paper prediction, from the pilot

The pilot measured the world with nobody helping or following (4 runs per range, own seeds):

| Hunting range | Predators | Camp-mates | r | r_c | Room | Room over the net cost of 0.9 |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 1,152 | 9.2 | 0.38 | 0.015 | 3.4 | 3.8 |
| 2 | 1,150 | 9.1 | 0.39 | 0.034 | 3.4 | 3.8 |
| 1 | 1,138 | 8.9 | 0.43 | 0.092 | 3.3 | 3.6 |
| 0 | 1,008 | 7.4 | 0.65 | 0.65 | 0 | 0 |

So on paper help pays about as well at ranges 2 and 1 as at range 3, and not at all at range 0. The pilot holds no
helper: it gives the world a rare helper would meet, not the growth of one. And the paper rule describes the start; in
the screen, with following, helping was kept only up to about two fifths of the room. That is why ranges 2 and 1 are
not certain.

## Forecast (before any registered data; subjective)

| Event | Chance |
| --- | --- |
| Range 3 holds (the reference) | 92% |
| Range 2 holds | 85% |
| Range 1 holds | 60% |
| **PASSED** | **55%** |
| No verdict (the reference fails) | 8% |
| Range 0: the own arm keeps helping (checks 1 and 2) | 25% |
| Range 0 holds (all four checks) | 12% |
| Dilemma mark at every range | 90% |

The 92% is a judgement, not a calculation: the screen had 10 of 10 on every count at this cost, and the level test's
long runs at the same cost held in 100 of 100.

## Stops

- **No interim check and no first look.** The whole batch takes about 10 minutes, so there is nothing to stop halfway.
  This departs from the default of an interim check with a kill rule (PredPreyGrass CLAUDE.md section 3, point 6).
- **Order:** the tests, the runs with fixed types, the evolving runs, the verdict, started with the launcher
  [`run_all.sh`](run_all.sh).
- **One run only.** A stage refuses to start if the code is not the registered code (one hash over both worlds, the
  runner and the launcher, kept in `registered_hash.txt`), before the earlier stages are complete, or if it was started
  before, also after an interruption. The marker of a started stage can be made by one process only and is never
  removed; a stage's output files are made the same way, so none can be written twice.
- **Hard stop:** one attempt. No other costs, ranges, looking ranges, bars, seeds, lengths or mutation rates. Whatever
  the verdict, a further step needs the user's approval.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

The level test's table stands ([`../camp_fire_level_test/PREREG.md`](../camp_fire_level_test/PREREG.md)). What this
step adds or leaves open:

| | Check | Here |
| --- | --- | --- |
| 2 | The ecology produces the benefit, clearly above the cost | the room in a world without helpers is measured at every range; warmth per fuel stays set by hand |
| 8 | The control loses cooperation, also with newborns next to the parent | both controls are run at every range; random fire places newborns as the own arm does |
| 9 | Refusing pays the refuser | **missing**, as before: nobody can refuse |
| 10 | The cost of helping changes the number of births | **unknown**, as before: births are counted, but no comparison isolates what the cost of helping does to them |
| 11 | Helping can spread while rare | the open question at ranges 2 and 1: r - r_c is 0.36 and 0.33 there by the pilot (0.37 at range 3), measured without helpers, which does not show that a rare helper spreads |

## Seen before registering (disclosed)

- **The screen's and the level test's results** (hunting range 3); the cost and the bars 0.25 and 0.15 come from them.
- **The pilot above** ([`pilot.py`](pilot.py), `data/pilot.json`; seeds 900,000 and up): nobody helps, nobody follows,
  nothing evolves, 20,000 steps. No helper was placed, so it shows nothing about whether helping holds. Predators
  persisted in all 16 runs; a run of 20,000 steps took about 1 CPU-second.
- **Dry runs of the code** inside the tests: every stage on a tiny scale, on every range (2 runs per judged arm and
  start and 1 per reported arm, of 2,000 steps; 2 runs per kind with fixed types, of 7,000 steps). Their numbers were
  not read. The first dry run used the seeds 700,000 and up that were then planned for the registered runs, so it ran
  the first steps of some of them. The registered seeds were therefore moved to 1,700,000 and up before registration,
  and the dry run now has its own block (9,700,000 and up): no registered run was started before registration, also
  not in part.
- The two stages that run simulations and the pilot each first run 1,000 steps of an evolving world with seed 0, to
  compile the code.

## What it cannot show

- A framework level at ranges 2, 1 or 0: no named invaders against neutral markers there.
- That kinship is the cause: random birth also changes who competes with whom, random fire also changes where and how
  evenly the warmth falls, and following also sorts helpers.
- What a hunting range does together with a shorter looking range, a cost of travel or time away from the camp: here
  only the ground of the hunt moves closer.
- Anything beyond this cost, this size of world and this run length.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.
- The reported r_c at range 3 is the screen's measure, kept for comparison. It slightly undercounts the shared grounds
  of camps exactly six apart (the world is 12 camps wide and the hunt 7); the runs themselves and the four checks do
  not use it.

## Run (repo root)

    ecological_models/camp_fire_hunting_range/run_all.sh        # the tests, then every stage

Python 3.11.13, numpy 2.3.3, numba 0.68.1. Output in `data/` (`fixed.jsonl`, `evolve.jsonl`, one summary and one
`.started` marker per stage, `judge.json` with the verdict, `run.log`). Numbers without a value are written as `null`.

## Review before the run (Codex, gpt-6.3-astra, medium, 2026-12-31)

The review found the world faithful: the loop is the screen's but for the one line that picks the camp a predator looks
at, and nothing but the hunt and the measure r_c depends on the hunting range. It found the four checks and the verdict
rule coded as registered. Its findings, all handled before registration:
1. **A fail was read as "helping needs wider hunting".** The four checks ask for two things together (helping reliably
   there in the own arm, reliably gone in both controls), so a fail can have several causes. The reading now follows
   the check that failed, and the stop of the route is stated as a registered decision, not as a finding.
2. **The tests' dry run used the seeds planned for the registered runs.** The registered seeds were moved to a new
   block and the dry run got its own; disclosed above.
3. **The one-run guard could be passed by two processes at once.** The marker of a stage is now made exclusively and
   never removed, and every output file is opened so that it cannot be written twice.
4. **The verdict stage checked how many runs were on file, not which.** It now checks that they are exactly the 760
   registered runs, each once, with its own seed.
5. **A reported measure could stop the verdict** (a division by zero). Such a measure is now written as missing.
6. Smaller points: "died out" is defined; reported means leave out runs without a value in one way; the files are plain
   JSON; the share of helpers at the start is right for every kind of run; the reported marks' need for surviving runs
   is stated; the code is tied to a registered hash; the launcher makes its own output folder; what INVALID means; the
   wording of range 0, of r_c, of where newborns start, of the cost, of the rows that make a run's fuel, of the pilot
   (no helper in it), of a pass, and of the measure's small undercount at range 3.

## Second and third review, of the fixes (Codex, gpt-6.3-astra, medium, 2026-12-31)

Limited to the changed parts. The second review found findings 2, 4, 5 and 6 resolved and the numbers of the
registration equal to the code (640 and 120 runs, the seed blocks, the bars, the verdict rule). Two were partly open
and were fixed: the reading of a fail still claimed too much in three sentences, and a marker that was removed at the
end of a stage left a gap for a second verdict stage. Smaller points fixed with them: runs that die out at the last
step, the one newborn in ten in the arms' descriptions, which stages compile first, and how the reported means are
taken. The third review, of those two fixes only, found both resolved and no blocker left. The code did not change
after it.
