# Camp fire, what holds helping where newborns start in a random camp: pre-registration

**Status: REGISTERED 2027-01-01, before any registered run** (code hash `a3fb3fd883f658bb`, in
[`registered_hash.txt`](registered_hash.txt); the run refuses to start on other code). Approved by the user on
2027-01-01 ("do the random birth cause test in the camp fire model"). Reopens the camp fire line (at its hard stop
since the longer runs of the random-birth control, 2027-01-01) for this one test (PredPreyGrass CLAUDE.md section 3,
point 8). One attempt, hard stop after it.

**Duration and chance first.** About 12 CPU-hours, about 25 minutes on 30 workers. The test asks two things of the
setting in which newborns start in a random camp, each with two registered outcomes: with a tenth of the fuel
mutations helping is **lost** or it **holds**, and with nobody able to move it is **lost** or it **holds**. Chance
that both come out one way or the other, which gives one of four verdicts: **about 63%** (lost in both about 57%;
holds with fewer mutations and lost without moves about 6%; the other two below 1% together); UNDECIDED about 30%,
INVALID about 7%. When the test was proposed this was given as "a clear reading about 55%"; the reckoning under
"Forecast" is somewhat higher. Chance that the outcome leads to a design worth proposing for PredPreyGrass: about
3% (the proposal said about 5% if the reading is clear). The project's target is level 1 among predators in
PredPreyGrass: helping that starts rare arises and lasts while defectors keep arising. The chance of moving it is
very low. The run is for the other half of the project's question: it asks why helping does not go away in a
control that was meant to take it away, which decides how the two tests before are to be read.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma among predators in PredPreyGrass. This test
  gives no level. It serves the second half of the question every experiment is judged by: "does this help
  cooperation among predators emerge, or explain why it does not?"
- **How:** with hunting on the own ground, newcomers that keep hunting at home and following held fixed at 1 for
  every predator, helping arose and stayed where newborns start near their mother, and was lost with a random fire
  ([`../camp_fire_fixed_following/RESULTS.md`](../camp_fire_fixed_following/RESULTS.md)). With newborns in a random
  camp it was neither kept nor lost at the bar, also over steps 500,001 to 1,000,000 of runs five times as long
  ([`../camp_fire_random_birth_length/RESULTS.md`](../camp_fire_random_birth_length/RESULTS.md)): fuel 0.27 and
  0.26, about half the level of the tested setting (0.55) and well above the random fire's (0.06), going down to
  0.15 or less and up to 0.25 or more within every run. Two things that could hold it there were named and not told
  apart: fuel keeps arising by mutation, and the level can be a balance of that supply against a small loss from
  fuel; or fuel pays those who bring it where predators can move to warmer camps, in a way that control does not
  take away. This test changes each of the two alone: the supply (a tenth of the fuel mutations) and the moves
  (none).
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_random_birth_cause` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_random_birth_length` (its runner, its checks on the runs and its
  tests). The world is that of `EvolvedCooperation/ecological_models/camp_fire_fixed_following` with one setting
  more (see "World").

**Earlier work** (checked before building). No camp fire run has changed how often fuel mutates: the chance is 1
birth in 100 in every module. No moves with newborns in a random camp was run once, in the following check
([`../camp_fire_following_check/RESULTS.md`](../camp_fire_following_check/RESULTS.md), 200,000 steps, hunting on
the own ground, the screen's world with following switched off): helping was lost in 20 and 20 of 20 runs (fuel
0.04), while in the own world without following it was kept in 20 and 20 (fuel 0.51). So test B repeats a setting
that was run before, at five times the length, on new seeds, in the same batch and code version as the setting it
is compared with; its outcome is expected (see "Forecast"). No moves with newborns near their mother was also an
arm of the test with following held fixed (kept in 20 and 20 of 20 runs, fuel 0.51).

**Three things differ from what was proposed.** The proposal was: "run that control again with one change each:
fuel mutations a tenth as frequent, and nobody able to move."

1. **The tenth starts at step 200,001, not at the start of the run.** Made from the start, the change would also
   slow the way to the level itself: from nobody helping fuel can only rise by mutation, and from everybody helping
   it can only fall as fast as mutants with less fuel arise and spread, which on paper could take most of a run. A
   run still on its way at step 500,000 would then be read as a level. So the runs of test A have the usual rate
   for 200,000 steps, the length at which the two tests before found the random-birth control at the same level
   from both starts (0.26 and 0.27), and a tenth of it after that. Rows 21 to 40 of these runs are the rows the
   test with following held fixed read; the second half of the run starts 300,000 steps after the change. The
   change as literally proposed (a tenth from the start) is run too, as one setting outside the verdict.
2. **Six settings are added to the two proposed** (and the tenth from the start makes nine). The three settings of
   the test before are run again at the usual rate, so that every comparison is within this batch and code
   version: they are the reference. Each change is also made to the setting in which newborns start near their
   mother: if a tenth of the fuel mutations, or no moves, took helping away there too, its loss with random birth
   would say nothing about random birth. And the random fire is run with a tenth of the fuel mutations (reported).
3. **Four verdicts instead of the two readings proposed.** The proposal read "drops with fewer mutations" as supply
   and "stays with fewer mutations and is lost without moves" as moves. Given the earlier run without following,
   the likeliest outcome is neither of those: lost with fewer mutations *and* lost without moves. That is a verdict
   of its own here (BOTH).

## World

The world of [`../camp_fire_fixed_following/world.py`](../camp_fire_fixed_following/world.py) with one setting
more ([`world.py`](world.py) here, a copy of that loop line for line, but for the lines at a birth that draw the
newborn's fuel): 144 camps, living prey on a ground per camp, PredPreyGrass upkeep, birth threshold and child
energy; a full fire saves 30% of upkeep and needs the fuel of 7 full helpers; a camp has 14 places. Fuel costs
1.8976 times the warmth a helper gives itself, the level test's cost. Every predator hunts on one ground only. The
fire of a camp warms whoever is in it.

Energy, for scale: upkeep is 0.15 per step; a caught prey gives 5; a predator gives birth when it holds 12, and the
newborn starts with 5; a full fire saves 0.045 per step; one full helper saves each predator in its camp 0.0064 per
step and pays 0.0122 per step for its fuel. A life lasts about 130 steps, so 1,000,000 steps are about 7,600 lives
end to end.

**Fuel** is a trait between 0 and 1 that mutates at birth. **The usual rate** is 1 birth in 100, as in every
earlier camp fire world; half of the mutations draw a new value evenly between 0 and 1, half are a step of 0.1 up or
down (kept between 0 and 1). So fuel keeps arising in every setting, also where it does not pay, and mutation alone
would bring mean fuel to about 0.5. **The new setting:** up to a step (`switch`) the chance of a fuel mutation is
the usual one, after it the usual one times a `factor`. What a mutation does is unchanged, and the random numbers
are drawn in the same order: one decides whether fuel mutates, and only then two more decide how. With
factor 1 a run is therefore exactly the run of the world before, whatever the switch (rows, sums and the world's
own recount; tested on five settings); with factor 0.1 it is that run up to the switch and another run from the
first birth after it at which the two chances decide differently. The world also counts, per phase, the births and
the fuel mutations drawn at them.

**Following** is the trait `move`: each step, with chance 1 in 75 times the trait, a predator looks at one camp
drawn among the 49 within 3 camps of its own (its own among them) and moves there if it is another camp, the fire
there with its own fuel added would be warmer than the fire of the camp it is in, and that camp has fewer than 14
members. It is held fixed by hand and does not mutate: **at 1** in seven settings, **at 0** in two ("no moves": a
predator never looks, so nobody changes camp after birth).

**Newcomers hunt at home**: a predator keeps, for life, the ground of the camp it started in; a newborn takes the
ground of the camp it starts in. Without moves the rule changes nothing (tested: the same run with either rule).

The three worlds are the screen's: **own** (the fire warms the helper's camp; newborns start in the mother's camp,
but for one in ten that starts in a camp next to it, and for those that find it full); **random fire** (a helper
keeps its own warmth; the warmth it would give its camp goes to a camp drawn at random each step, which can be its
own); **random birth** (newborns start in a camp drawn at random, which can be their mother's, and which is then
their ground).

## Runs

Nine settings. From each of two starts (nobody helps, fuel 0; everybody helps, fuel 1), 20 runs of 1,000,000 steps,
a row every 5,000 steps (200 rows): 360 runs. Seeds: 7,200,000 + 1,000 x the setting's number (from 0) + 100 x the
start + the run's number; none was used before (the test before used 7,100,000 to 7,102,119). A run **died out** if
fewer than two predators were left at some step; it then counts for nothing, in any window.

| Number | Setting | World | Following | Fuel mutations | Read by |
| --- | --- | --- | --- | --- | --- |
| 0 | the tested setting of the two tests before | own | 1 | usual | reference |
| 1 | the same, random fire | random fire | 1 | usual | reference |
| 2 | the same, random birth | random birth | 1 | usual | reference; tests A and B |
| 3 | random birth, a tenth of the fuel mutations from step 200,001 | random birth | 1 | a tenth from step 200,001 | test A |
| 4 | the tested setting, a tenth of the fuel mutations from step 200,001 | own | 1 | a tenth from step 200,001 | test A (contrast) |
| 5 | random fire, a tenth of the fuel mutations from step 200,001 | random fire | 1 | a tenth from step 200,001 | outside the verdict |
| 6 | no moves, random birth | random birth | 0 | usual | test B |
| 7 | no moves | own | 0 | usual | test B (contrast) |
| 8 | random birth, a tenth of the fuel mutations from the start | random birth | 1 | a tenth from step 1 | outside the verdict |

Settings 0, 1 and 2 are the three settings of the test before under the same names, with new seeds; with the same
seed a run here is the run there (tested). Settings 3, 4 and 5 differ from 2, 0 and 1 in the factor only; settings
6 and 7 differ from 2 and 0 in the trait for following only; setting 8 differs from 3 in the step of the change
only. Every setting has its own seeds, so the runs of two settings are separate runs from the first step.

**Windows.** A row holds the mean fuel trait of the predators alive at that step. A run's fuel over a window is the
mean of its rows there:

- **the second half**, rows 101 to 200 (steps 500,001 to 1,000,000): where the screen reads a run, and where every
  registered test here reads it; in settings 3, 4 and 5 it starts 300,000 steps after the change;
- **rows 21 to 40** (steps 100,001 to 200,000): the rows the test with following held fixed read; in settings 3, 4
  and 5 the last rows before the change;
- **the third fifth**, rows 81 to 120 (steps 400,001 to 600,000), and **the last fifth**, rows 161 to 200 (steps
  800,001 to 1,000,000);
- besides, reported only: each fifth of the run (rows 1 to 40, 41 to 80, and so on).

Over a window helping is **kept** in a run if its fuel there is at least 0.25 and **lost** if it is at most 0.15,
the screen's bars; between them it is neither.

## What is counted

As in the test before, per predator-step: the food it could expect from its hunt, the energy it caught, the warmth
it was saved, the members of its camp, births, deaths, arrivals, the hunters on its ground, whether it is a guest,
and its trait for following. The slopes on own fuel within a step, and the states (helping rare: mean fuel of all
predators at the start of the step at most 0.15; common: at least 0.25; between), are as there, with the same
thresholds for a slope (1,000,000 predator-steps and a variance of fuel within a step of at least 0.000001). One
slope is added: that of births less that of deaths. The sums run over all 1,000,000 steps of a run, not over a
window; in settings 3, 4 and 5 they take the steps before and after the change together. Measures of a run other
than its fuel over the windows (kinship, sorting, predators, moves) are means over its second half. New: per run,
the births and the fuel mutations drawn at them, up to the switch and after it.

## Checks on the runs on file

The verdict stage first checks the runs, and stops without a verdict if any check fails. The checks are those of
the test before, and two more:

- the runs on file are exactly the 360 registered ones, each once and with its own seed;
- a run that did not die out has all 200 rows and its fuel over every window and every fifth; one that died out has
  fewer rows; no run has a value after its last counted row;
- a run's summary agrees with its rows over time: its fuel over the four windows and the five fifths, its moves
  (the mean over the second half), the highest and the lowest `move` of a row and the most moves are those of the
  series on file (fuel and `move` over time are written rounded to three decimals, so fuel and the highest and
  lowest `move` within 0.000501; the moves, written in full, within 0.000000000001). The bars are applied to the
  means as computed, not to the rounded rows, so for a run within 0.0005 of a bar the rows on file may not show on
  which side it fell;
- the two tallies of a run agree, as in the test before: the ten sums of whole numbers that both hold are the same
  to the last digit and whole; the four sums that are not whole agree to 1 part in a million of the sum (of 1 for a
  sum below 1); the moves are those that left and those that came; no more guests than predator-steps; the sum of
  the trait for following is not below 0 and not above the predator-steps; the spread of fuel is not below 0 and
  not above the sum of the squares of fuel, to 1 part in a million of that sum (of 1 for a sum below 1); the
  members counted per camp are
  the predators that took a turn; the camps counted are 144 times a whole number of steps, and the predator-steps
  are at least 2 and at most 14 x 144 per step counted. Over the states together the steps are the 1,000,000 of the
  run, or, for a run that died out, a step after its last row and no later than the row after it;
- the world's own recount (members per camp, hunters per ground, every predator's hearth is its camp) found nothing
  wrong;
- no setting has born guests or outsiders, and in every setting the warmth is the fire;
- the trait for following has its value throughout (1, or 0 with no moves): the highest and the lowest mean of a
  row, as computed before rounding, are within 0.000000001 of it; every row on file, as rounded, is that value; in
  every state the sum of the trait is the value times the predator-steps (to 1 part in a million); and the trait
  does not go with fuel (the sum of its covariance with fuel within a step is 0 to 1 part in a billion of the sum
  of fuel, of 1 for a sum below 1);
- **new: with no moves nobody moved.** In settings 6 and 7, in every state, the moves, the guests (a guest hunts on
  another ground than its camp's, which takes a move) and the sum of the trait are exactly 0, and so are the two
  sums that tell whether fuel goes with being a guest and with the trait (sums of zeros here, so no rounding margin
  is allowed, where the check on following held fixed allows one); and no row has a move or a predator turned away
  at a full camp;
- **new: the births and the fuel mutations are what the setting allows.** The four counts are whole numbers, not
  below 0; the births of the two phases together are the births of the first tally, exactly; setting 8 has no
  births before its switch; a run that did not die out has births in every phase its setting has; a run that died
  out before its switch has no births after it; and in each phase the fuel mutations drawn are no more than the
  births and within 6 binomial standard errors, and 3, of the number to expect (the births times 0.01, or times
  0.001 after the switch in settings 3, 4, 5 and 8). This is a check against a gross error, not a measurement of
  the rate. With about 7.7 million births after the switch a run at a tenth draws about 7,700 mutations, give or
  take 530; at the usual rate about 77,000: the check cannot take one registered rate for the other. It would not
  notice a rate a few per cent off (0.00103 for 0.001 would pass), a switch a few steps early or late, a birth
  counted in the other phase of a run that passed its switch, or a wrong value of the constant that the world and
  the check both read; for those the tests are what there is (the step of the switch on short runs; a run at the
  usual rate is the run of the world before). The births of a run depend on its earlier mutations, so 6 standard
  errors are a rough yardstick, not a stated chance of refusing a sound run. The 3 gives room to a phase with few
  births (a run that died out early): of 10 births at the usual rate, 5 or more with a mutation are refused (a
  chance of about 2 in 100 million);
- no camp had more than 14 members in any row.

The margins are those of the test before, which were derived for runs of this length; nothing in the new setting
changes a sum of numbers that are not whole. Before registration the checks were run on runs of the registered
length with seeds that are not registered (see "Seen before registering").

## The registered tests

Counts are over the runs that did not die out. "From each start" means from nobody helping and from everybody
helping, each on its own 20 runs. Every test reads the second half of the runs (rows 101 to 200), unless a part
says otherwise. "Fuel is lower in setting X than in setting Y, from each start" means, per start: a one-sided
Mann-Whitney test (normal approximation, ties and continuity corrected) on the runs' fuel with p below 0.01, and
the means at least 0.10 apart, with at least 18 runs a side. "Mean fuel is less than 0.05 below" compares the means
of two settings from the same start, with at least 18 runs a side; it is a comparison of two numbers as observed,
without a test or a margin of error.

**Reference** (the usual rate of fuel mutations, with moves). All four:

1. in the tested setting (0) helping is **kept** in at least 18 of 20 runs from each start;
2. with a random fire (1) helping is **lost** in at least 18 of 20 runs from each start;
3. with random birth (2) fuel is **above the bar for lost** (above 0.15) in at least 18 of 20 runs from each start;
4. with random birth (2) fuel is **higher than with a random fire** (1), from each start.

Parts 3 and 4 are outcome HOLDS of the test before without its part on a fall: what this test sets out to explain
must be there.

**Test A: a tenth of the fuel mutations, with random birth** (setting 3).

- **LOST** asks all three of: helping is lost in at least 18 of 20 runs from each start; fuel is lower than with
  random birth at the usual rate (2), from each start; and the tested setting keeps helping with a tenth of the
  fuel mutations (setting 4: kept in at least 18 of 20 runs from each start).
- **HOLDS** asks all three of: fuel is above the bar for lost in at least 18 of 20 runs from each start; from each
  start its mean is less than 0.05 below that with random birth at the usual rate (2); and from each start the fuel
  of the runs over the last fifth is on average less than 0.05 below their fuel over the third fifth (the mean, over
  the same runs, of a run's last fifth less its third fifth; at least 18 runs): no fall of 0.05 or more between
  those two windows.
- **UNDECIDED** otherwise.

**Test B: no moves, with random birth** (setting 6).

- **LOST** asks all three of: helping is lost in at least 18 of 20 runs from each start; fuel is lower than with
  random birth and moves (2), from each start; and with no moves and newborns near their mother (setting 7) helping
  is kept in at least 18 of 20 runs from each start.
- **HOLDS** asks both of: fuel is above the bar for lost in at least 18 of 20 runs from each start; and from each
  start its mean is less than 0.05 below that with random birth and moves (2).
- **UNDECIDED** otherwise.

**What HOLDS is and is not.** HOLDS is a rule with a tolerance on one side, registered so that "not lost" has a
definite meaning. It is not a test that two levels are the same: a mean less than 0.05 lower than the reference's
meets it (0.22 against 0.26 would; 0.21 would not), any rise meets it, and no run needs to keep helping at the bar
of 0.25. So fuel can be lower by a sixth and the outcome still be HOLDS. The part of
test A on a fall shows only that no fall of 0.05 or more was seen between the third and the last fifth: a slower
fall, a fall that starts late, or falls in some runs against rises in others would pass; it compares two means as
observed, without a margin of error; and test B has no such part (nothing changes during its runs). The second
half is a window fixed beforehand in runs of a fixed length, not a level shown to be final. So an outcome HOLDS is
reported as "met the registered criteria for HOLDS", and the verdicts that rest on one (MOVES, SUPPLY, NEITHER) are
worded with that in mind.

In each test LOST and HOLDS exclude each other: from a start, helping cannot be lost in 18 runs and above the bar
in 18. Every bar is applied to the numbers as the computer holds them (a run's fuel over a window is a mean of
rows, not rounded), so a value that would fall exactly on a bar by hand can come out a hair to either side. The
runs of a setting are read in the order of their number, whatever the order in which they were written to file. A
setting and start in which 3 or more runs died out can meet no bar of 18 runs.

## Verdict

- **INVALID** if the reference does not hold.
- Otherwise, from the outcomes of tests A and B:

| | B: LOST (no moves) | B: HOLDS (no moves) |
| --- | --- | --- |
| **A: LOST (a tenth of the fuel mutations)** | **BOTH** | **SUPPLY** |
| **A: HOLDS (a tenth of the fuel mutations)** | **MOVES** | **NEITHER** |

- **UNDECIDED** if either test is undecided; the outcome of the other test is still reported.

**What the design can tell apart.** With random birth the settings are three of the four cells of a two-by-two:
moves at the usual rate (2), moves with a tenth of the fuel mutations (3), no moves at the usual rate (6). No moves
with a tenth of the fuel mutations is not run. Each change is therefore judged alone, against setting 2; how the
two work together is not tested. The names of the verdicts say what was seen when each thing was changed alone, at
one size of change (a tenth; all moves or none). They do not say that a thing is needed whatever else is changed,
and not that it is the cause of the level.

**What BOTH would and would not mean.** It would mean this: with newborns in a random camp, over steps 500,001 to
1,000,000, helping is lost (in at least 18 of 20 runs from each start) once fuel mutates a tenth as often, while
the setting with newborns near their mother keeps helping with the same tenth; and it is lost at the usual rate
once nobody can move, while the setting with newborns near their mother keeps helping without moves. So, starting
from the setting of the two tests before, either change alone is followed by the loss of helping: the level found
there was not there with a tenth of the supply of fuel mutations, and not without moves. One reading that
fits: fuel is on balance selected against there, and the level is what the usual supply of new fuel holds against
that loss; the loss is smaller where predators move to warmer camps, so the same supply holds more fuel with moves
than without. On that reading the control with newborns in a random camp holds no helping that lasts by itself,
and its level in the two tests before goes with how often the model lets fuel mutate (1 birth in 100, set by hand).
It would not show:

- **how the two work together**, or where between a tenth and the usual rate the level goes: one factor is run,
  and the setting with both changes is not;

- **that this reading is the right one.** Fewer mutations lower the supply of new fuel and, with it, the variety
  of fuel there is to select from. Helping that pays only once several predators with fuel are in one camp, and
  that the usual rate starts often enough by chance, would be lost with a tenth of the mutations as well. Tests 5
  and 6 outside the verdict (does more own fuel go with a lower balance of energy, and with fewer births less
  deaths, in every state) bear on this; they compare predators of the same step and are no test of a cause;
- **what about moving lowers the loss**: predators with fuel ending up in the same camps, a predator with fuel
  reaching a warmer fire for itself, fuller or emptier camps, or something else. Following is all or nothing here;
- **that the test with following held fixed is passed after all.** It was registered at the usual rate and is not
  passed. Test 1 outside the verdict reports whether its three checks would hold with a tenth of the fuel
  mutations; that is a new observation at another setting, not a re-grading;
- **a level, or a design for PredPreyGrass.**

**What MOVES would and would not mean.** With a tenth of the fuel mutations helping with random birth meets the
registered criteria for HOLDS (fuel above the bar for lost in at least 18 of 20 runs from each start, a mean less
than 0.05 below that at the usual rate, no fall of 0.05 or more between the third and the last fifth); and without
moves it is lost. Then, in the settings tested, over steps 500,001 to 1,000,000 fuel with a tenth of the supply of
fuel mutations stayed above the bar for lost, with a mean less than 0.05 below that at the usual rate (it may be
lower by up to that much, and the figures would say by how much), and without moves helping was lost: moves matter
for helping there, and a tenfold cut of the supply did not bring it to the bar for lost in that time. That would
be a lead, and what about moving matters would be the next question (approval needed). It would not show that
moving makes fuel pay those who bring it, nor a second route to helping; that would stay a guess. Other readings
would fit as well: moves weaken the selection
against fuel enough for a tenth of the supply to hold it; moves change the part of chance (how long lineages with
fuel last, how many predators there are, who competes for prey on which ground); or fuel from before the change
lasts through the window while it is still selected against (a fall slower than the part on a fall can see). Tests
5 and 6 outside the verdict could both hold alongside MOVES. Nor would it show that the level is there where
following can evolve (with following at 0.9 or evolving, the random-birth controls of the test with following held
fixed stood lower, at fuel 0.13 to 0.19), nor a level in the project's sense: following is held fixed by hand, and
a tenth is one factor (with still fewer mutations the level might go).

**What SUPPLY would mean.** Lost with a tenth of the fuel mutations, and the registered criteria for HOLDS met
without moves. Helping was then lost with a tenth of the supply, and without moves fuel stayed above the bar for
lost with a mean less than 0.05 below that with moves; moves could still add to it (a mean lower by less than 0.05
passes). That would go against the earlier run
without following (fuel 0.04 at 200,000 steps) and would be reported as a disagreement between the two runs to be
looked into, not as a finding.

**What NEITHER would mean.** The registered criteria for HOLDS are met with a tenth of the fuel mutations and
without moves: neither change alone brought helping to the bar for lost, or its mean 0.05 or more below the
reference's. That would not show that neither matters: a change could lower fuel by less than the tolerance, each
could stand in for the other, and the setting with both changes is not run. The same disagreement with the earlier run
applies.

**What UNDECIDED would mean.** Only that at least one of the two tests came out neither way (both can). What is
reported then: the outcome of the other test, and for an undecided one the part that failed: lost in some runs and
not in 18 (also where 3 or more runs of a start died out); lost from one start only; lost, but not shown lower than
the level at the usual rate (less than 0.10 apart, or the p value not below 0.01); lost, but the contrast setting
did not keep helping in 18 runs from each start (it lost helping too, and then the change takes helping away with
or without random birth; or it came out in between); or neither lost nor near the level at the usual rate (a lower
level that is not lost, which would be reported as that: less fuel with less supply, and still there), or near it
with a fall of 0.05 or more between the third and the last fifth.

**What INVALID would mean.** At the usual rate the three settings did not come out as in the test before on new
seeds: the tested setting did not keep helping, the random fire did not lose it, or the level with random birth was
not there (not above the bar for lost in 18 runs, or not shown higher than the random fire's). In the first two
cases the level with random birth can still be there, but not the frame in which it was found. The outcomes of
tests A and B are then still computed and written to file, and nothing is read from them.

## Tests outside the verdict (registered, reported, no effect on the verdict)

1. **With a tenth of the fuel mutations the three checks of the test before hold:** over the second half, in the
   tested setting helping is kept (setting 4), with a random fire it is lost (setting 5) and with random birth it
   is lost (setting 3), each in at least 18 of 20 runs from each start.
2. **With random birth and a tenth of the fuel mutations a fall of fuel is shown**, from each start: over the runs
   of a start, the fuel over the second half less the fuel over rows 21 to 40 of the same run; one-sided Wilcoxon
   signed-rank test on these differences (normal approximation, ties and continuity corrected) with p below 0.01,
   and a mean fall of at least 0.05. Runs whose two values are the same are left out of the ranking, and the test
   is made only if at least 18 runs have a difference; the mean fall is over every run that did not die out.
3. **In the tested setting with a tenth of the fuel mutations a fall of fuel is shown**, from each start (as test
   2).
4. **With random birth and a tenth of the fuel mutations from the start helping is lost** (setting 8) in at least
   18 of 20 runs from each start: the change as it was proposed.
5. **With random birth more own fuel goes with a lower balance of energy** (setting 2): for its runs from both
   starts together, the slope of food and warmth on own fuel, less the fuel's cost, is below 0 in every state that
   has a slope (at least one has).
6. **With random birth more own fuel goes with fewer births less deaths** (setting 2): likewise for the slope of
   births less the slope of deaths.

Tests 5 and 6 compare predators of the same step, not one predator with more and with less fuel.

**Reported besides:** per setting and start, fifth by fifth, the mean fuel and the runs with helping kept, lost and
in between; the fuel over the four windows; the change from rows 21 to 40 to the second half and from the third to
the last fifth, with both p values; the five comparisons of fuel between settings (the three of the tests, the
tested setting with a tenth against the usual rate, and random birth against the random fire with a tenth of the
fuel mutations each); the births and the fuel mutations per phase; the moves per 1,000 predator-steps, the
predators, kinship among camp mates and sorting (means over the second half); the slopes on own fuel per state,
from each start and from both; warmer against colder camps per state, for both starts together; the runs that died
out; CPU-hours.

## Forecast (before any registered data; subjective)

| Outcome | Chance |
| --- | --- |
| Reference holds (all four parts) | 93% |
| Test A: lost in at least 18 of 20 runs from each start with a tenth of the fuel mutations | 72% |
| Test A: the tested setting keeps helping with a tenth of the fuel mutations | 94% |
| Test A: **LOST** | 66% |
| Test A: **HOLDS** | 7% |
| Test A: UNDECIDED | 27% |
| Test B: lost in at least 18 of 20 runs from each start with no moves | 96% |
| Test B: **LOST** | 93% |
| Test B: **HOLDS** | below 1% |
| Test B: UNDECIDED | 6% |
| **BOTH** | **57%** |
| **MOVES** | **6%** |
| **SUPPLY** | below 1% |
| **NEITHER** | below 1% |
| UNDECIDED | 30% |
| INVALID | 7% |
| Outside 1: the three checks hold with a tenth of the fuel mutations | 67% |
| Outside 2: with random birth and a tenth, a fall of fuel is shown | 80% |
| Outside 3: in the tested setting with a tenth, a fall of fuel is shown | 5% |
| Outside 4: lost with a tenth from the start | 30% |
| Outside 5: with random birth more own fuel goes with a lower balance of energy | 90% |
| Outside 6: with random birth more own fuel goes with fewer births less deaths | 88% |
| No run dies out | 95% |

**The reckoning.** Three things on file point to supply (all looked at before this registration, none from a new
run):

- *The level fits a balance of supply against loss.* In the runs of the test before, among predators of the same
  step, a unit more of own fuel went with fewer births less deaths by 0.00040, 0.00027 and 0.00013 per step where
  helping was rare, between and common (about 0.05, 0.035 and 0.017 per life of 132 steps). A new value drawn
  between 0 and 1 arises at 1 birth in 200. A lineage with fuel f that falls behind by s x f per life lasts about
  1 / (s x f) lives, so such lineages together hold a mean fuel of about 0.005 / s: 0.1 to 0.25 for s of 0.05 to
  0.02, where 0.26 was found. With a random fire the same reckoning (s about 0.13) gives about 0.04; 0.06 was
  found. The reckoning is rough: it leaves out the mutations by steps of 0.1 and chance.
- *The swings are no larger than chance would make them.* In the 40 random-birth runs of the test before, fuel
  changed from one row to the next with a standard deviation of 0.059 and over 8 rows with 0.129; with about 1,260
  predators and a variance of fuel among them of about 0.05, the chance of births and deaths alone would give about
  0.04 to 0.055 and 0.11 to 0.155. Rises from 0.15 or less to 0.25 or more took a median of 3 rows (114 lives); new
  values drawn between 0 and 1 pull mean fuel towards 0.5 by 0.005 times the distance per life, which alone would
  make about 0.23 in that time.
- *Without following, fuel stood at 0.04 with random birth* in the following check, at the same rate of mutations.

If that is what holds the level, a tenth of the supply should hold about a tenth of the fuel, 0.02 to 0.05, and
the fall should be over within about 100,000 steps of the change, well before the second half. I give that picture
about 80%, and within it 85% that at least 18 of 20 runs from each start end at or below 0.15 (a swing upward in a
few runs is what could miss it). In the other 20% fuel pays those who bring it some of the time, in a way the
slopes within a step do not show; then fewer mutations would lower it less or not at all (lost about 20%, holding
about 35%, in between about 45%). Together: lost in 18 of 20 from each start 0.80 x 0.85 + 0.20 x 0.20 = about
72%. Outcome LOST also needs the contrast (the tested setting keeps helping with a tenth of the fuel mutations,
about 94%: there fuel stays up although the random fire loses it at the same supply, and it was kept in at least
19 of 20 runs from each start in three batches) and the comparison with the usual rate (about 97% once helping is
lost and the reference holds: it could still miss the gap of 0.10 if the level at the usual rate came out near 0.22
and the changed setting just under 0.15): 0.72 x 0.94 x 0.97 = about 66%. HOLDS about 7% (0.20 x 0.35), UNDECIDED
the rest, 27%.

For test B the setting was run before: lost in 20 and 20 of 20 runs at fuel 0.04, and kept in 20 and 20 without
moves where newborns start near their mother (twice). At five times the length, LOST about 93%.

The reference was met in full by the test before (kept 20 and 20; lost 20 and 20; above the bar 20 and 20, the
lowest runs at 0.17; 0.21 and 0.19 above the random fire): about 93% on new seeds, most of the doubt in part 3
(two runs of 40 were within 0.03 of the bar).

The verdict takes the reference and both tests: BOTH about 0.93 x 0.66 x 0.93 = 57%; MOVES about 0.93 x 0.07 x
0.93 = 6%; SUPPLY and NEITHER below 1% together; INVALID 7%; UNDECIDED the rest, 30%. The products treat the
reference and the two tests as independent, which they are not quite (all three read setting 2: a low level there
would make the reference and both comparisons harder at once); a rough reckoning. Outside test 1 takes the lost
count of test A, its contrast and the random fire with a tenth: about 0.72 x 0.94 x 0.99 = 67%.

Outside test 4 (a tenth from the start) is given 30% for the reason the change was moved to step 200,001: from
everybody helping, fuel has to fall through mutants that arise a tenth as often, each with a small advantage, and
may not be at or below 0.15 on average over the second half in 18 of 20 runs.

## Stops

One attempt, hard stop after it. The run takes about half an hour, so there is no halfway check and no first look
at a tenth of it. A stage that fails its checks on the runs on file stops without a verdict; a stage starts once.
Whatever the verdict, no further step follows without the user.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

This is no new line and no new design: the settings of the two tests before, with one setting of the model changed
at a time, to find out what a control's level rests on. The entry checks apply to a design that would follow from
it, not to this test. The checks it touches: 6 (the first screen already has evolving traits and continuing
mutation): following is held fixed by hand here, and the mutation rate, which this test changes, is itself set by
hand in every camp fire module; and 8 (the control loses cooperation): this test asks why one control did not.

## Seen before registering (disclosed)

- The results of every earlier camp fire module, and of the two tests before in particular: the three settings of
  the reference at 200,000 and at 1,000,000 steps (tested setting: kept 20 and 20, fuel 0.55; random fire: lost 20
  and 20, fuel 0.06; random birth: above the bar 20 and 20, fuel 0.27 and 0.26, swinging within every run), their
  slopes, and the looks after their verdicts. This test exists because of them.
- From the following check: with hunting on the own ground and following switched off, fuel 0.51 in the own world,
  0.11 with a random fire and 0.04 with random birth (lost in 20 and 20 of 20 runs); and the "no moves" arm of the
  test with following held fixed (kept in 20 and 20, fuel 0.51).
- For the forecast, from the runs of the test before on file (no new run): the slopes of births and of deaths on
  own fuel per state; per setting, the standard deviation of the change of a run's fuel over 1, 2, 4 and 8 rows and
  its largest rise and fall; for random birth, how many rows a rise from 0.15 or less to 0.25 or more took (237
  rises, median 3 rows, 80% within 4); the variance of fuel within a step. The figures are under "The reckoning".
- Checks of the new world against the old one on seeds that are not registered (11 to 15, 31 to 34): that a run at
  factor 1 is the old run, that a run at factor 0.1 is the old run up to the switch, and the share of births with
  a fuel mutation (printed: the counts of births and mutations per phase of runs of 4,000 and 6,000 steps, and
  whether rows were the same; no fuel).
- A rehearsal at full length: 36 runs of 1,000,000 steps (every setting, both starts, two runs each) with seeds from
  9,700,000, not registered. A script of mine put each through the checks on a run and printed only: that none of
  the 36 was refused; that the two tallies differed by at most 1.7% of the margin; that the spread of fuel was
  inside its bounds; that the checks on following held fixed were far inside their margins (a row's mean and the sum
  of the trait exact, the trait going with fuel about 1 part in a billion of its margin); that the fuel mutations
  drawn were at most 0.51 of their margin from the number to expect (about 3 standard errors, the largest among 72
  counts); that a run took about 112 CPU-seconds; and that none died out (the forecast that no registered run dies
  out is informed by that). The rehearsal was made twice with the same seeds, before and after the review's points
  on the check of the fuel mutations were taken into the code (the world was not changed, so the runs are the
  same); the figures are those of the second. The same script then ran the verdict stage on those runs in a folder
  of its own, with everything the stage prints thrown away, deleted the folder unread, and printed only that both
  stages ran to their end. No fuel, no count of kept or lost runs, no slope and no verdict of those runs was
  printed or kept.
- The dry run in the tests (36 runs of 10,000 steps, seeds from 9,800,000) writes a verdict that is not shown; one
  test runs runs of 10,000 steps with seeds 424,243 and 424,244 here and in the module of the test before and
  asserts that they are the same run, printing nothing. The verdict stage was also run on made-up numbers.
- A recount script of mine (not in the repository; it reads the files of a run and uses no code of the module) was
  checked against the verdict stage on twenty sets of made-up runs, one or more for every verdict; it will be run
  on the registered runs after the verdict and its agreement reported.
- No run was made with a registered seed (7,200,000 to 7,208,119) before registration. The code cannot prove this;
  it is my statement.

## Review before the run

Second opinion by OpenAI Codex (gpt-6.3-astra, medium effort) on the registration, the runner, and the differences
of the world and the runner from the modules they were cloned from. It read the files and ran nothing.

**Full review.** No high finding. It found that the runner does what the registration says (the nine settings and
their seeds, the windows, the reference, both tests with all their parts, the verdict table, the six tests outside
the verdict, the checks on the runs and the change to the world), that LOST and HOLDS cannot both hold, and that
every bar is applied as written. It could not check from the files it was given that the old world draws a fuel
mutation in the same order and that steps count from 1; the tests here establish both (a run at factor 1 is the old
run; rows up to the switch are the same). Six medium and seven low points, all taken:

1. *(medium)* MOVES was worded as if moving made fuel pay those who bring it, which the design cannot show.
   Reworded: moves matter for helping there; a gain to helpers stays a guess, and other readings are named.
2. *(medium)* BOTH, SUPPLY and NEITHER implied more than three of the four cells of a two-by-two allow. Added "What
   the design can tell apart" and the limits under each verdict and under "What it cannot show".
3. *(medium)* The part of test A on a fall shows no fall of 0.05 or more between two windows, not that fuel has
   stopped falling. Worded as that.
4. *(medium)* HOLDS is a rule with a tolerance on one side, not a test that two levels are the same. Added "What
   HOLDS is and is not"; the verdicts that rest on it are worded accordingly.
5. *(medium)* The check on the fuel mutations is a check against a gross error, not a measured chance, and it could
   refuse a sound phase with few births too easily. The allowance beside the 6 standard errors went from 1 to 3 (in
   the code), and the text says what the check does not see.
6. *(medium)* The forecast's own parts gave 72%, not 74%, for the lost count of test A, and the comparison with the
   usual rate was taken as given. Recomputed, before any registered run: A LOST 66% (was 70%), BOTH 57% (was 61%),
   UNDECIDED 30% (was 26%), one of the four verdicts 63% (was 67%), outside test 1 67% (was 68%).
7. *(low, seven points)* Now stated: that with no moves two further sums must be exactly 0; the floor of the margin
   on the spread of fuel; that the part on a fall is the mean of the paired differences; the further ways to
   UNDECIDED and INVALID, and that the outcomes of tests A and B are still written to file under INVALID; "two
   more" draws, not "two or three"; that the check fixes the total of the births and not their phase (with a new
   check: a run that died out before its switch has no births after it); and that the forecast's products treat
   the reference and the tests as independent.

**Targeted re-review** (the changed lines and the findings; the same model). No remaining problem in the tests, the
bars, the verdict rule, the two code changes or the forecast's arithmetic. Two medium points of wording and two low
ones, taken without a further review: an example of HOLDS sat exactly on the tolerance (0.21 against 0.26 does not
pass; corrected); "the level was still there" under MOVES, SUPPLY and NEITHER said more than HOLDS asks (reworded
to what it asks); a docstring said the allowance keeps a short phase from being refused (it makes that unlikely);
and the new test showed in which phase births are counted but not that the chance changes at that step (a test
added: with a factor of 100 every birth from the first step after the switch draws a fuel mutation, and up to the
switch the draws are those of the usual rate).

No registered test, bar, window, setting or seed was changed by either review. The code as registered differs from
the code of the second rehearsal by that one docstring.

## What it cannot show

- **A cause isolated within the model's rules for moving.** Test B takes all moves away, and with them everything
  moves do: who shares a camp, how full camps are, who is warmed by whom.
- **What a tenth of the fuel mutations takes away**: the supply of new fuel, and the variety selection works on;
  the two come together (see "What BOTH would and would not mean").
- **How the two changes work together.** No moves with a tenth of the fuel mutations is not run, so the test cannot
  tell two things that both matter from two that can stand in for each other, and gives each change one size.
- **That a level is the same, or final.** HOLDS is a rule with a tolerance of 0.05 on one side over a window fixed
  beforehand (see "What HOLDS is and is not").
- **Other rates and other kinds of mutation.** One factor (a tenth), applied to both kinds of fuel mutation alike.
  A level of fuel under another rate is not predicted from this.
- **One level of following (1, or 0), held fixed by hand.** The settings with following at 0.9 or evolving, whose
  random-birth controls stood lower in the test with following held fixed (fuel 0.13 to 0.19), are not run.
- **Anything beyond 1,000,000 steps**, or beyond 800,000 steps after the change.
- **Traits that travel together, timing, who is there to be counted**, as in the crowding check: the slopes compare
  predators of the same step and do not follow one predator; in the settings with a change at step 200,001 they
  take the steps before and after it together.
- **One fuel cost, one size of world, one set of rules** for prey, warmth and places, as in every follow-up.
- **No level**, and nothing about PredPreyGrass itself: the camps, the fire, the rule for moving, the ground a
  mover keeps and the rate of mutation are the model's.

## Run (repo root)

```bash
systemd-run --user --unit=camp-fire-random-birth-cause --collect \
  /home/doesburg/Projects/EvolvedCooperation/ecological_models/camp_fire_random_birth_cause/run_all.sh
```
