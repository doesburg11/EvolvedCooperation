# Camp fire, crowded warm camps: pre-registration of a measurement

**Status: REGISTERED 2027-01-01, after the Codex reviews below and before any registered run.** Registered code: hash
`7bc3e0d5bd594e44` (in [`registered_hash.txt`](registered_hash.txt); a stage refuses any other code). Approved by the
user on 2027-01-01 ("do the crowding check in the camp fire model"). Reopens the camp fire line (at its hard stop
since the travel cost test of 2027-01-01) for this one check (PredPreyGrass CLAUDE.md section 3, point 8). One
attempt, hard stop after it.

**Amended 2027-01-01 after the registered runs and a limited look at the figures of one check, before any registered
slope, count of runs or verdict was reckoned or seen** (section "Amendment after the runs" at the end). **The
registered verdict stage gave no verdict:** it stopped at one of its own checks, over a margin of rounding. A verdict
is given by an amended stage in which that margin is wider and the counts are checked to the last digit; it is
reported as the verdict of the amended stage. The registered tests, bars, arms and runs are unchanged.

**Duration and chance first.** About 1 CPU-hour, about 3 minutes on 30 workers. Chance that the check is **PASSED**
(with hunting on the own ground and moves to warmer camps: in at least 18 of 20 runs from each start helping is lost
and, among predators of the same step, those with more fuel sit in camps that more predators moved into, that hold
more members, where the hunt brings less, and the food they lose is at least the warmth they get; and without moves,
and with moves to camps drawn at random, food and warmth together rise with own fuel): **about 50%**. Chance that
a pass leads to a design worth proposing for PredPreyGrass: about 10%, so about 5% for the chain, before any such
design is tested. The project's target is level 1 among predators in PredPreyGrass: helping that starts rare arises
and lasts while defectors keep arising. The chance of moving it is low. The run is for the other half of the
project's question: to explain why helping was lost with hunting on the own ground. It is a measurement: it can
support an explanation and it cannot prove one.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma among predators in PredPreyGrass. This check
  gives no level. It serves the second half of the question every experiment is judged by: "does this help cooperation
  among predators emerge, or explain why it does not?"
- **How:** with hunting on the camp's own ground, helping stayed when nobody moved between camps and when predators
  moved to camps drawn at random, and it was lost in every tested world in which a predator could leave on seeing a
  warmer camp: with a limit on joining, with a random landing and with a price on the move
  ([`../camp_fire_join_limit/RESULTS.md`](../camp_fire_join_limit/RESULTS.md),
  [`../camp_fire_random_moves/RESULTS.md`](../camp_fire_random_moves/RESULTS.md),
  [`../camp_fire_travel_cost/RESULTS.md`](../camp_fire_travel_cost/RESULTS.md)). None of these tests showed why.
  One explanation, not tested so far: predators leave colder camps and pile up in warmer ones, and on the own ground
  every extra member takes food from the others in the camp, so that a helper loses in food what it saves in warmth.
  This check counts, in the worlds already run, what goes together with a predator's own fuel.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_crowding_check` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_random_moves` (its world, runner and checks; that world has all the
  settings needed: no moves, moves to warmer camps, random moves, a random landing, a limit on joining and the
  hunting range). No rule is added; the world only counts more.

**Earlier work** (checked before building): no camp fire module counted food or members by the warmth of a camp.
The screen and its follow-ups report the kinship in a camp, the rise of camp-mates' fuel with own fuel (`sorting`)
and the rate of moves, all at the moments a row is written. The word "crowding" was used once before, in
[`../camp_fire_gate`](../camp_fire_gate/README.md), for a rule set by hand that thinned the warmth per head in camps
of more than 7; here it means what the members of a camp do to the prey on its ground, by the rules as they are.

## World

The world of the random moves test ([`../camp_fire_random_moves/world.py`](../camp_fire_random_moves/world.py)),
rule for rule: 144 camps, living prey on a ground per camp, PredPreyGrass upkeep, birth threshold and child energy; a
full fire saves 30% of upkeep and needs the fuel of 7 full helpers; a camp has 14 places. Fuel costs 1.8976 times
the warmth a helper gives itself, the level test's cost. A run of this module's world has exactly the rows of that
world for the same settings and seed (tested for every arm's settings).

Energy, for scale: upkeep is 0.15 per step; a caught prey gives 5; the chance of a catch is 0.0013 times the prey on
the ground drawn (none with less than one prey there); a predator gives birth when it holds 12, and the newborn starts with 5; a full fire saves 0.045
per step (the ceiling); one full helper saves each member of its camp 0.0064 per step and pays 0.0122 per step for
its fuel.

**Moves to warmer camps** (the screen's following), as before. Every predator has a trait `move` between 0 and 1.
Each step, with chance 1/75 times its `move`, it looks at one camp drawn among the 49 within 3 camps of its own (its
own among them). It moves there if it is another camp, it would be warmer there than at home and that camp has
fewer members than the limit on joining (14, or 7 in one arm). Any gain in warmth will do, however small. `move` is
0 for everybody at the start and mutates at birth as fuel does. In the arms without such moves `move` stays 0.

**Random moves**, as in the random moves test: each step every predator has a chance of 0.0012 of a try; it then
draws one camp among the same 49 and moves there if that is another camp with fewer than 14 members, warmer or not.
**A random landing**: a predator that looked and found a warmer camp with room does not move there; it draws a
second camp among the 49 and moves there if that is another camp with fewer than 14 members, else it stays.

## Runs

Seven arms, all in the own world (no control world: this check does not repeat the screen's four checks). From each
of two starts (nobody helps, fuel 0; everybody helps, fuel 1), 20 runs of 200,000 steps, a row every 5,000 steps:
280 runs. Seeds: 6,700,000 + 1,000 x the arm's number (from 0) + 100 x the start + the run's number. A run **died
out** if fewer than two predators were left at some step; it then counts for nothing.

| Arm | Hunting | Moves | In the verdict |
| --- | --- | --- | --- |
| own ground, no moves | own ground | none | yes |
| own ground, to warmer camps | own ground | to warmer camps (following) | yes |
| own ground, random moves | own ground | random moves, chance of a try 0.0012 per predator-step (the rate tested in the random moves test) | yes |
| own ground, leaves for warmth, lands at random | own ground | a random landing | no |
| own ground, to warmer camps, limit 7 | own ground | to warmer camps with fewer than 7 members | no |
| 9 grounds, to warmer camps | a ground drawn among the 9 around the camp | to warmer camps | no |
| 49 grounds, to warmer camps | a ground drawn among the 49 around the camp | to warmer camps | no |

The rate of random moves is the one tested before, not one matched to the moves to warmer camps of this batch; who
moves, from where and how long a newcomer stays differ between the two kinds of move.

## What is counted

Every predator that is there at the start of a step takes one turn in it: one predator-step. For every
predator-step the world notes the predator's fuel trait and:

- **food**: the energy it could expect from its hunt in that turn, that is the chance of a catch on the ground it
  drew times the energy of a prey (nothing with less than one prey there). Over many turns this has the same mean as
  the energy caught; it leaves out the luck of the catch. The energy caught is counted as well (`food as caught`) and is reported next to it;
- **warmth**: the upkeep that the fire saved it in that turn;
- **members**: the members of its camp at the start of its turn, itself included;
- **births** and **deaths**: whether it gave birth, and whether it starved, in that turn;
- **arrivals**: the predators that moved into its camp during the step before, less those that moved out of that
  camp during the step before, itself not counted (a predator that itself moved in does not count its own arrival).
  The camp is the one it is in at the start of its turn.

**Slopes on own fuel, within a step.** A slope says how a measure changes per unit of a predator's own fuel trait
among predators that take a turn in the same step: a least-squares slope with a level of its own for every step
(the covariance of the measure with fuel within a step, times the predators of that step, summed over the steps;
over the variance of fuel within a step, times its predators, summed likewise). Differences in level between steps
(a world that holds more prey early in a run, say) and between runs do not enter it. A step, or a run, with more
predators or a wider spread of fuel weighs more in it, and a slope over several runs is one slope for all of them.
Named below:

- **arrivals slope**: positive if those with more fuel sit in camps that more predators moved into, net of those
  that moved out. It is a comparison between predators of the same step, not a count of members gained;
- **members slope**: positive if those with more fuel sit in camps with more members;
- **food slope**: negative if those with more fuel can expect less from their hunt (the chance of a catch follows
  the prey on the ground drawn);
- **warmth slope**: the change in warmth per step per unit of own fuel: the warmth of a helper's own fire and of
  the fires of those it shares a camp with;
- **net**: food slope + warmth slope - the fuel's cost (0.0122 per step for a fuel trait of 1): per unit of own
  fuel, the three flows of energy that differ with fuel;
- the slopes of births and deaths on own fuel (reported).

A set of predator-steps gives slopes only if it holds at least 1,000,000 predator-steps and the variance of fuel
within a step, averaged over them, is at least 0.000001; otherwise a slope has no value, and a test that needs it
counts as not shown.

**States.** A step counts for one of three states by the mean fuel of all predators at its start: helping **rare**
(at most 0.15, the screen's bar for helping lost), helping **common** (at least 0.25, the screen's bar for helping
kept), or **between**. The sums are kept apart per state, over the whole run. The tests use the steps in which
helping was rare. Those are not the same moments in every arm: where helping arises they are the first few thousand
steps of the runs from nobody helping, where helping is lost they are most of every run (from everybody helping:
the steps after the loss).

**Warmer and colder camps** (reported, not in any test). At the start of every step a camp is **warmer** if the
warmth its fire gives per head is above the mean over all predators at that moment (by more than 1e-12, a margin
against rounding), else **colder**. Per state and class the report gives the members per camp, the prey on the
ground, food, warmth, fuel and balance per predator-step, births and deaths, and the predators that moved in less
those that moved out, per camp.

## The registered tests

A run's fuel is the mean over its second half (rows 21 to 40), as before. Bars as before: helping is **kept** in a
run with fuel of at least 0.25 and **lost** with at most 0.15; a count needs 18 of 20 runs; a difference in fuel
between arms counts if a one-sided Mann-Whitney test (normal approximation, corrected for ties and continuity, at
least 18 runs a side) gives p < 0.01 and the means differ by at least 0.10, from each start.

**Reference** (the earlier results, in this batch):

1. without moves helping arises and stays (kept in at least 18 of 20 runs from each start);
2. with moves to warmer camps helping is lost (in at least 18 of 20 runs from each start);
3. with random moves helping arises and stays (kept in at least 18 of 20 runs from each start);
4. fuel is lower with moves to warmer camps than with no moves, from each start.

**Test C** (crowding), on the steps in which helping was rare:

1. *With moves to warmer camps, in at least 18 of the 20 runs from each start, helping is lost and the pattern
   holds.* The pattern holds in a run if all four of these hold for its slopes:
   - a. more predators moved into its camp, net of those that moved out: arrivals slope > 0;
   - b. its camp holds more members: members slope > 0;
   - c. its hunt brings less: food slope < 0;
   - d. the food lost is at least the warmth received: warmth slope > 0 and food slope + warmth slope <= 0.
2. *Without moves food and warmth together rise with own fuel:* food slope + warmth slope > 0, for the 20 runs
   from nobody helping together (the sums of the runs that did not die out are added; the slope stays one within
   steps). The signs of the two slopes apart are not tested here.
3. *With random moves the same:* food slope + warmth slope > 0, for the 20 runs from nobody helping together.

Parts 2 and 3 use the runs from nobody helping only: from everybody helping, helping is never rare in those arms.
They are reckoned on the runs together because helping is rare there for a few thousand steps per run only; part 1
is counted run by run. The number of single runs in which part 2 and part 3 hold is reported.

## Verdict

- **INVALID** if the reference does not hold: the batch does not repeat what is to be explained.
- **PASSED** if the reference and all three parts of test C hold.
- **NOT PASSED** otherwise.

**What PASSED would and would not mean.** It would mean this, and no more: with moves to warmer camps, in at least
18 of 20 runs from each start, helping is lost and, among predators of the same step, more fuel goes together with
a camp that more predators moved into (net of those that moved out), with more members, with a hunt that brings
less, and with a fall in food at least as large as the rise in warmth, before the cost of the fuel is counted; and
in the two arms where helping holds on the same ground, for the runs from nobody helping taken together, food and
warmth together rise with own fuel. That is a pattern that goes together with the loss of helping. It is not a cause: no arm
changes the food a newcomer takes while leaving all else as it is. These slopes compare predators; they do not
follow one predator, and they do not show that the members that moved in are the ones that lowered the food.
In particular:

- the warmth slope may itself be low where predators can leave for warmth (one way: newcomers with little fuel take
  places and food from a helper's offspring). The report gives, for the arm with moves to warmer camps, the warmth slope
  less the fuel's cost. If that is negative, a helper's balance is already negative in this reckoning before its
  food is counted, and the check cannot say which of the two matters; the low warmth slope may itself come from the
  crowd. If it is positive, the fall in food is what turns the balance in this reckoning;
- the food slope also holds what a helper's own offspring do to the prey, with or without moves. Parts 2 and 3 show
  only that in those two arms food and warmth together rise with own fuel; they do not isolate what offspring do;
- a slope weighs every predator-step alike. It says how energy went together with fuel, not how many offspring a
  unit of energy was worth to whom.

**What NOT PASSED would mean.** Only that the registered pattern was not shown at the registered bars. Which
reading fits is then taken from the reported counts per part, the slopes and the number of runs with slopes, and is
given as a reading. A part can miss its bar by one run, the four parts can each hold in 18 runs and together in
fewer, and a run with too few steps or too little spread of fuel counts against the pattern without speaking
against it. Readings to be weighed, none of them a result:

- the arrivals slope has a value and is not positive in most runs: those with more fuel do not sit in camps with
  more arrivals net of departures (more arrivals that are offset by more departures remain possible), and the
  explanation is not supported at its first step;
- arrivals and members rise with fuel, food falls with it and food and warmth together still rise: more members go
  with more fuel, and the fall in food is smaller than the rise in warmth. If the net is then negative while the
  warmth slope is above the fuel's cost, the smaller fall in food still turns the balance in this reckoning; that is
  reported as a partial pattern and is not a pass;
- part 2 or 3 fails with slopes that have a value: food and warmth together do not rise with own fuel also where
  helping arises, so this measure does not tell the two apart, and a pattern in part 1 says little.

In none of these does a slope show that the members that moved in are what lowered the food.

## Tests outside the verdict (registered, reported, no effect on the verdict)

All on the steps in which helping was rare.

1. **A random landing:** the pattern of part 1 (a to d) in at least 18 of 20 runs from each start?
2. **A limit of 7 on joining:** the same.
3. **49 grounds:** for the runs from nobody helping together: arrivals slope > 0 and food slope + warmth slope > 0
   (those with more fuel sit in camps with more arrivals net of departures, and food and warmth together rise with
   own fuel, as the explanation expects where the hunt is spread over many grounds).
4. **9 grounds:** the same two.
5. **Food as caught:** with moves to warmer camps, for the runs of each start together: food-as-caught slope +
   warmth slope <= 0 (the same reading with the energy caught in place of the energy to expect).
6. **Births and deaths:** with moves to warmer camps, births slope - deaths slope < 0 for the runs of each start
   together, and > 0 without moves for the runs from nobody helping together.
7. **Without moves helping pays in energy where it is rare:** net > 0 for the runs from nobody helping together.

**Reported besides:** per arm the runs with helping kept and lost, fuel, the rate of moves, the number of predators
and the earlier measures over the second half; per arm, start and state the slopes for the runs together, also as
multiples of the fuel's cost; for every run the slopes where helping was rare; per arm the runs with each part of
the pattern, with all four, and with all four and helping lost; per arm the runs from nobody helping in which food
and warmth together rise with own fuel; per arm and state the table of warmer against colder camps; the runs
that died out.

## Forecast (before any registered data; subjective)

| Outcome | Chance |
| --- | --- |
| Reference holds | 95% |
| Part 1: helping lost and the pattern, 18 of 20 runs from each start | 72% |
| - a arrivals slope > 0 in enough runs | 90% |
| - b members slope > 0 in enough runs | 90% |
| - c food slope < 0 in enough runs | 88% |
| - d food lost at least the warmth in enough runs | 78% |
| Part 2: without moves food and warmth together rise with own fuel | 88% |
| Part 3: with random moves the same | 85% |
| **PASSED** | **50%** |
| Outside 1: the pattern with a random landing | 45% |
| Outside 2: the pattern with a limit of 7 | 40% |
| Outside 3: 49 grounds, both hold | 75% |
| Outside 4: 9 grounds, both hold | 45% |
| Outside 5: food as caught says the same | 72% |
| Outside 6: births less deaths | 55% |
| Outside 7: without moves net > 0 where helping is rare | 65% |
| No run dies out | 90% |

When this check was proposed the chance of "a clear pattern" was given as about 50%, without bars. The forecast
rests on a reckoning made before the code was written, from the rules alone: a camp with one helper among camps
without is warmer for every predator that looks at it, so that with the evolved `move` of about 0.65 a newcomer
arrives about every 17 steps until the camp has 14 members; on the own ground each extra member lowers the food of
every member by about 0.0135 per step once the prey has settled, about twice what a full helper's fire gives each
member (0.0064). Whether the run agrees is the question.

## Stops

One attempt, hard stop after it. The run takes minutes, so there is no halfway check. A stage that fails its checks
on the runs on file stops without a verdict; a stage starts once. Whatever the verdict, no further step follows
without the user.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

This is no new line and no new design: the camp fire model is measured as it is. The entry checks apply to a design
that would follow from it, not to this check. Checks that the measurement touches: 2 (does the ecology produce the
benefit when helping is rare?) and 3 (does helping bring in more food, or move it?): here the benefit is warmth and
the question is whether the ecology takes it back in food.

## Seen before registering (disclosed)

- The results of every earlier camp fire module, and from the data of the random moves test, per arm: fuel and the
  rate of moves over time, the number of predators, camp-mates, kinship and `sorting` over the second half. They were
  used to choose the arms, the state bars and the forecast. Among them: with moves to warmer camps on the own ground
  `sorting` was about 1.0 over the second half (so the warmth a helper gets per unit of fuel was about twice what
  its own fire gives it, against a cost of 1.9 times), and there were about 1,000 predators against about 1,320
  without moves.
- From this module's own world, before registration: runs of 500 to 30,000 steps for the tests. They assert what
  the counting must give by the rules (the tallies agree; nothing goes together with fuel where everybody has the
  same). Two test runs showed slopes of arrivals, reckoned as registered here (within a step, arrivals of the step
  before): from everybody at fuel 0.5, over 20,000 steps, the arrivals slope was positive with moves to warmer camps
  (0.0086) and negative with random moves at a chance of 0.002 (-0.0033; a random move leaves a larger camp than it
  joins, and the camps with more fuel are the larger ones). The first version of the counting, replaced after the
  review below, was only tested for the sign of its sums in such runs; no value of it was printed. One run of
  200,000 steps with moves to warmer camps (seed 5, not a registered seed) was made for its CPU time and the
  equality of its rows with the random moves world; nothing else of it was printed. No slope of food or warmth on
  fuel from any run with evolving fuel was looked at.
- The dry run in the tests (28 runs of 2,000 steps, own seeds) writes a verdict that is not shown; the verdict stage
  was also run on made-up numbers.

## What it cannot show

- **No cause.** See "What PASSED would and would not mean". An arm in which a newcomer takes no food from the
  residents would be the test of the cause; it changes a rule and is not part of this check.
- **Not the same moments.** Helping is rare at the start of a run where it arises and after its loss where it is
  lost; the prey, the number of predators, the trait for moving and the history differ between those moments. The
  slopes are within a step, which takes out the levels, not what else differs.
- **Traits that travel together.** Fuel, the trait for moving, descent and the make-up of a camp can go together.
  A positive arrivals slope can come from fewer departures from the camps of those with more fuel as well as from
  more arrivals there.
- **Timing.** The prey on a ground holds what was eaten there before; a predator hunts before it moves, and the
  warmth of a step is fixed at its start. Arrivals are those of the step before. The slopes need not describe one
  and the same crowd and its later cost.
- **Who is there to be counted.** Survival and births decide which predators take turns; runs that died out are
  left out; the arms differ in who is left in the steps in which helping is rare.
- **Unmatched moves.** The rate of random moves is not matched to the moves to warmer camps of this batch.
- **One fuel cost, one size of world, one set of rules** for prey, warmth and places, as in every follow-up.
- **The steps in which helping is rare.** What goes on while helping is being lost from everybody helping (the
  steps in the other two states) is reported and not tested.
- **No level**, and nothing about PredPreyGrass itself: the camps, the fire and the rule for moving are the model's.

## Run (repo root)

```bash
systemd-run --user --unit=camp-fire-crowding-check --collect \
  /home/doesburg/Projects/EvolvedCooperation/ecological_models/camp_fire_crowding_check/run_all.sh
```

## Review before the run (Codex, gpt-6.3-astra, medium, 2027-01-01)

Given the diff of the world against the random moves world, the world, the judging part of the runner and this
registration. No fault in the verdict's logic, and the world's rules, draws and rows were found unchanged. Handled
before registration:

- **HIGH, arrivals counted over another set of predators than the slopes.** The first version added, per move, the
  members and the fuel of the two camps at the moment of the move; newborns of that step were in it, and predators
  that had died in it were not, while the slope's mean and variance came from the predators that took a turn. Now
  every predator-step carries its own arrivals: those into its camp in the step before, less those out of it, its
  own move not counted. The slope is over the same predator-steps as every other slope.
- **MEDIUM, a positive arrivals slope is not a gain of members.** Part a is now worded as a comparison between
  predators, and part b (members slope > 0) was added to the pattern.
- **MEDIUM, readings of NOT PASSED did not follow from the rule.** Rewritten: a miss says only that the pattern was
  not shown at the bars; the readings are to be weighed from the reported counts.
- **MEDIUM, readings of PASSED too strong.** Part d now also needs a positive warmth slope; the text no longer says
  that a low warmth slope makes crowding unnecessary, or that parts 2 and 3 isolate what offspring do; part 1 now
  counts a run only if helping is lost in it as well.
- **MEDIUM, confounds not named.** Added under "What it cannot show". Slopes are now reckoned within a step, so
  that differences between steps and between runs do not enter them (the first version used one line through all
  predator-steps of a state).
- **LOW:** the margin of 1e-12 in the class of a camp, the conditions of each kind of move, what dying out means,
  the details of the comparison of fuel, the state of the tests outside the verdict, and the status line are now in
  the text.

## Second review, of the fixes (Codex, gpt-6.3-astra, medium, 2027-01-01)

Given the new diff of the world, the world, the judging part of the runner and this registration. Nothing was
reported against the code: the arrivals of a predator-step, the sums within a step and the tests as coded. Seven
points of wording, all handled before registration:

- **MEDIUM:** a positive sum of the food slope and the warmth slope was described as "the food lost stays below the
  warmth received", which says more than the sum (parts 2 and 3, outside tests 3 and 4). They are now named for what
  is tested: food and warmth together rise with own fuel; the names in the code and in the output follow.
- **MEDIUM:** the reading of PASSED now keeps its bounds (18 of 20 runs from each start in one arm; the other two
  arms for their runs from nobody helping together).
- **MEDIUM:** the readings of NOT PASSED no longer take a net arrivals slope for arrivals, or more members for the
  reason of less food, and ask for slopes that have a value.
- **LOW:** the slope's weighting by the predators and the spread of fuel of a step is stated; "newcomers bring no
  fuel" is now "newcomers with little fuel"; no catch with less than one prey on the ground is stated; the two
  slopes of arrivals seen before registration are said to be of the registered kind.

## Amendment after the runs (2027-01-01)

Written after the registered runs and after a limited look at the figures of one check (listed below), before any
registered slope, count of runs or verdict was reckoned or seen. It is a change made with some of the data in view,
so the verdict it leads to is not that of a fully blind, unamended registration, and is reported that way.

**What happened.** The 280 registered runs were made with the registered code (hash `7bc3e0d5bd594e44`, 01:58 to
02:01, 1.60 CPU-hours; `data/evolve.jsonl`). The registered verdict stage then stopped at one of its own checks on the
runs on file, with "a run's tallies do not agree", before it reckoned a single slope. It wrote no verdict, and its
process ended (the unit was inactive at 02:01). By this registration a stage starts once, so **the registered verdict
stage has given no verdict and cannot give one.**

**Why it stopped.** The world keeps two tallies of the same predator-steps: one adds the numbers of a step up first
and then adds the step to the total, the other adds every number straight to a total per state and class of camp.
The check asks that the two agree to 1 part in a billion of the sum (`close` in `run_crowding.py`; for a sum below 1,
to 1 part in a billion of 1). I chose that margin from the tests' short runs. A registered run adds about 250 million
numbers (200 to 292 million predator-steps per run).

- In one run of the 280 (49 grounds, from everybody helping, run 13; an arm outside the verdict) the two sums of the
  fuel trait over the steps where helping was common differ by 0.15 on 134 million: 1.12 parts in a billion. That is
  the only pair over the margin.
- It is the end of a smooth spread, not a run apart: over the 840 pairs of fuel sums (280 runs, three states), 138
  differ by more than 0.1 part in a billion and 38 by more than 0.5. Warmth goes up to 0.52 parts in a billion. The
  food to expect from the hunt stays below 0.002 parts in a billion.
- Every sum of whole numbers (predator-steps, members, births, deaths, food caught) is the same in both tallies in
  all 280 runs, to the last digit, and so are the moves (those that left, those that came) and the camps counted.
- On made-up numbers the two orders of adding alone can give such differences: 1,300 numbers per step for 200,000
  steps differ by 4.0 parts in a billion when one value is repeated, by 2.0 with five values repeated, and by 0.001
  when all values differ. Repeated values can make the rounding drift one way; they need not. In the runs many
  predators carry the same fuel trait to the last digit (one lineage) or get the same warmth (the ceiling), which
  fits the larger differences for fuel and warmth, but the made-up numbers do not show that this is what happened in
  the registered run.
- The bound. Adding n numbers of one sign one by one, in floating point with 53 binary digits, is off by at most
  g = n u / (1 - n u) of their sum, with u = 2^-53. A run has at most n = 144 camps x 14 places x 200,000 steps =
  403.2 million predator-steps, so g is at most 4.48 parts in 100 million for the tally that adds one by one (the
  other tally adds at most 2,016 numbers per step and then 200,000 steps, far fewer in a row). Two tallies, set
  against the larger of the two sums as found: at most 2 g / (1 - g) = 8.95 parts in 100 million.

So the differences found are in line with rounding, and the registered margin lay below what rounding can do in a run
of this length. No count differs. That does not rule out every fault in the tallies: a fault that moved a sum of
fuel, food to expect or warmth by less than the new margin would pass. No run was made again.

**The amendment.** [`judge_amended.py`](judge_amended.py) runs the registered verdict stage with four helpers
replaced, and changes no registered file (the registered hash stays `7bc3e0d5bd594e44`):

1. `close`: the margin is 1 part in 10 million of the sum (1e-7; for a sum below 1, of 1) instead of 1 part in a
   billion (1e-9). It is taken from the bound above (8.95 parts in 100 million), not from the runs: I knew by then
   that a margin of 2 parts in a billion would already have let the stage go on.
2. `tallies_agree`: the registered check, and on top of it the five sums of whole numbers (predator-steps, food
   caught, members, births, deaths) must be the same in both tallies to the last digit, because adding whole numbers
   in another order changes nothing. They are named in the code, not told from their values.
3. `start`: the registered checks on the code and on the runs; that the registered stage did start and left no
   verdict; and that `judge_amended.py` and `data/evolve.jsonl` are the files fixed before this stage ran
   (`amended_hash.txt`, below). The stage has its own marker and starts once, whatever happens to it afterwards.
4. `finish`: the result goes to `data/judge_amended.json`, which names the amendment. Before it is written the hash
   of the two files is reckoned again, after the runs were read; if a file changed meanwhile, no verdict is written.

So the check is **wider** for three pairs of sums per state (fuel, the food to expect from the hunt, warmth: from
1e-9 to 1e-7) and **narrower** for the five counts (from 1e-9 to none). It is a relaxation of a check of the data for
those three sums. Every other check on the runs, every sum, the registered tests, the bars, the tests outside the
verdict and the rule for the verdict are the registered code, called unchanged. The margin takes no part in any
slope, count or test: it only decides whether the stage goes on.

**Fixed before the amended stage runs.** `amended_hash.txt` holds one hash over `judge_amended.py` and over
`data/evolve.jsonl` (first 16 hex digits of the SHA-256 of the two files one after the other); the stage refuses
other files. The hash is `063a5aaf1c824ae0`; the commit that holds it is named in RESULTS.md. SHA-256 of the two
files alone: `data/evolve.jsonl` `71be2f824a245df6e21b899fc310498090db0fc60d9c83e52966b9ace5ed4e2f`,
`judge_amended.py` `95e88c9465859dc93dd2dbe66c80c672348a4ebb0bf21d87250cb9408f8ff342`.

**If the amended stage stops.** Then the check ends without a verdict. No second amendment follows without the user.

**How the verdict is reported**, wherever it is named: the registered verdict stage gave no verdict (it stopped at a
check of the data); the amended stage gave its verdict on the registered runs, with the registered tests and bars,
after a change to the margin of one check that was made with a limited view of the data.

**What was seen before this amendment was written.** A look at figures of the check, not at the registered
statistics, but it is a look at the data all the same:

- the run log (tests, the two stage lines, warnings of the kind "mean of empty slice", the refusal);
- from two scripts of mine that read the tallies of `data/evolve.jsonl`: how many runs fail which part of the check;
  the differences between the two tallies per sum, and their spread over the runs; the run over the margin (its arm,
  start, number, seed, the state "common", its 288 million predator-steps in that state and a difference of 0.15,
  from which the sum of fuel follows; no run has more than 292 million predator-steps, so in this one run, outside
  the verdict, most predator-steps fell where helping was common); and the smallest, median and largest number of
  predator-steps per run;
- the registered checks on the runs (`check_runs`, which returns nothing but a refusal), tried with margins of 1e-9,
  2e-9 and 1e-7 and with the amended checks: they refuse at 1e-9 and pass with the others.

No fuel level of any other run, no slope, no count of runs per test and no part of the verdict was reckoned or
printed.

**Tests.** `tests/test_amended.py` (19 tests): the two margins and the bound; the counts must be the same to the last
digit; on made-up runs with a difference of 1.12 parts in a billion the registered stage stops, and the amended stage
gives the verdict and the tests that the registered stage gives on the same runs without that difference, for one
made-up case that passes and one that does not, with every part of the table the same but the warmer-against-colder
figures of the one arm whose tally was moved; a difference of 2 parts in 10 million stops the amended stage too; a
count that is off stops it; it starts only after the registered stage started and left no verdict, only once, only
with the registered code and only with the files fixed beforehand; and runs that change while it runs give no
verdict.

Run (repo root):

```bash
./.conda/bin/python -m ecological_models.camp_fire_crowding_check.judge_amended
```

### Review of the amendment (Codex, gpt-6.3-astra, medium, 2027-01-01, before the amended stage ran)

Full review of the first version: the change of the margin is defensible and nothing in the code changes the
registered rule for the verdict. Six points, all taken over above: the amended stage had no hash of its own and no
digest of the runs (now `amended_hash.txt`); the marker shows that the registered stage started, not that it stopped
(now said so; the unit had ended); the bound is now given as g = n u / (1 - n u), and "the margin was the fault, not
the counting" became "in line with rounding", with what that does not rule out; telling counts from their values
could refuse a fair pair and let an unfair count pass (now the five counts are named and must be the same to the last
digit); "before any result was seen" was too strong (now: after a limited look at the figures of one check, and said
to be a change made with some of the data in view); the test did not cover the whole table (now it covers every part
but the figures of the one arm whose tally was moved, for a made-up case that passes and one that does not). Also
added on its advice: what the wider check lets through, that a margin of 2e-9 would already have passed, what
happens if the amended stage stops, and how the verdict is named.

Targeted re-review of the fixes: the earlier findings are resolved and the exact check of the counts is correct
(whole numbers below 2^53 add up the same in any order). Three points left, fixed: the hash was checked at the start
only, so a file that changed while the stage ran could have gone unnoticed (now reckoned again before the result is
written); "common nearly throughout" said more than predator-steps show (reworded); one test name still said
"stopped" (renamed).
