# Camp fire, the random-birth control in runs five times as long: pre-registration

**Status: REGISTERED 2027-01-01, before any registered run** (code hash `1f8860175099a11f`, in
[`registered_hash.txt`](registered_hash.txt); the run refuses to start on other code). Approved by the user on 2027-01-01 ("do the longer runs of the random birth
control"). Reopens the camp fire line (at its hard stop since the test with following held fixed, 2027-01-01) for
this one test (PredPreyGrass CLAUDE.md section 3, point 8). One attempt, hard stop after it.

**Duration and chance first.** About 3 CPU-hours, about 7 minutes on 30 workers. The test has two registered
outcomes for the control with newborns in a random camp: helping **FALLS** (it is lost at the bar in runs of
1,000,000 steps) or it **HOLDS** (it stays above the bar for lost, does not fall, and stays above the level with a
random fire). Chance of one of the two: **about 73%** (HOLDS about 70%, FALLS about 3%); UNDECIDED about 26%, INVALID
about 1%. When the test was proposed this was given as "a clear answer about 65%, and about 4 to 1 that it holds";
the reckoning under "Forecast" is a little higher. Chance that either outcome leads to a design worth proposing for
PredPreyGrass: about 1 to 2%. The project's target is level 1 among predators in PredPreyGrass: helping that starts
rare arises and lasts while defectors keep arising. The chance of moving it is very low. The run is for the other
half of the project's question: it settles one thing the test before left open, and so says how that test's miss
is to be read.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma among predators in PredPreyGrass. This test
  gives no level. It serves the second half of the question every experiment is judged by: "does this help
  cooperation among predators emerge, or explain why it does not?"
- **How:** in the test before ([`../camp_fire_fixed_following/RESULTS.md`](../camp_fire_fixed_following/RESULTS.md)),
  with hunting on the own ground, newcomers that keep hunting at home and following held fixed at 1 for every
  predator, helping arose and stayed in 20 of 20 runs from each start and was lost in 20 of 20 with a random fire.
  With newborns in a random camp it was lost in 3 and 2 of 20 runs only, where 18 were needed (kept in 8 and 11, in
  between in 9 and 7; fuel 0.26 and 0.27), so that test was not passed. Its registration named two ways a control
  can miss: helping holds there for another reason, or it falls too slowly for runs of 200,000 steps. That run did
  not tell them apart. This test runs the same setting and its controls five times as long, on new seeds, with both
  outcomes and their bars fixed beforehand.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_random_birth_length` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_fixed_following` (its runner and its checks on the runs; its
  world is used as it is, imported, not copied).

**Earlier work** (checked before building): no run of this setting is longer than 200,000 steps. The only camp fire
runs of 1,000,000 steps are the level test's ([`../camp_fire_level_test`](../camp_fire_level_test/README.md)), in
the screen's world with hunting on 49 grounds and following that evolves. After the verdict of the test before, the
control with newborns in a random camp was looked at over time within its 200,000 steps (see "Seen before
registering"); that look is what this test is registered against.

**One addition to what was proposed.** The proposal named two settings, the tested setting and its control with
newborns in a random camp. A third is run: the control with a random fire, at the same length and in the same
batch. It costs 40 runs more and gives the level of fuel where the warmth a helper would give its camp goes to a
camp drawn at random instead (a helper keeps its own warmth there, and the camp drawn can be its own). Outcome
HOLDS is measured against that level. It is the screen's control on the fire, in the world where newborns start
near their mother; a world with both a random fire and random birth is not run, so the comparison does not isolate
what the fire does where newborns start in a random camp.

## World

The world of the test before ([`../camp_fire_fixed_following/world.py`](../camp_fire_fixed_following/world.py),
unchanged and imported): 144 camps, living prey on a ground per camp, PredPreyGrass upkeep, birth threshold and
child energy; a full fire saves 30% of upkeep and needs the fuel of 7 full helpers; a camp has 14 places. Fuel costs
1.8976 times the warmth a helper gives itself, the level test's cost. Every predator hunts on one ground only. The
fire of a camp warms whoever is in it.

Energy, for scale: upkeep is 0.15 per step; a caught prey gives 5; a predator gives birth when it holds 12, and the
newborn starts with 5; a full fire saves 0.045 per step; one full helper saves each predator in its camp 0.0064 per
step and pays 0.0122 per step for its fuel. A life lasts about 130 steps, so 1,000,000 steps are about 7,600 lives
end to end.

**Fuel** is a trait between 0 and 1 that mutates at birth (1 birth in 100; half of those a new value drawn between 0
and 1, half a step of 0.1 up or down). So fuel keeps arising in every setting, also where it does not pay: with a
random fire it stood at 0.06 in the test before.

**Following is held fixed at 1** in every setting of this test: each step, with chance 1 in 75, a predator looks at
one camp drawn among the 49 within 3 camps of its own (its own among them) and moves there if it is another camp,
the fire there with its own fuel added would be warmer than the fire of the camp it is in, and that camp has fewer
than 14 members. The habit does not mutate. This is set by hand.

**Newcomers hunt at home**: a predator keeps, for life, the ground of the camp it started in; a newborn takes the
ground of the camp it starts in.

The three worlds are the screen's: **own** (the fire warms the helper's camp; newborns start in the mother's camp,
but for one in ten that starts in a camp next to it, and for those that find it full); **random fire** (a helper
keeps its own warmth; the warmth it would give its camp goes to a camp drawn at random each step, which can be its
own); **random birth** (newborns start in a camp drawn at random, which can be their mother's, and which is then
their ground).

## Runs

Three settings. From each of two starts (nobody helps, fuel 0; everybody helps, fuel 1), 20 runs of 1,000,000 steps,
a row every 5,000 steps (200 rows): 120 runs. Seeds: 7,100,000 + 1,000 x the setting's number (from 0) + 100 x the
start + the run's number; none was used before (the test before used 7,000,000 to 7,012,119). A run **died out** if
fewer than two predators were left at some step; it then counts for nothing, in any window.

| Number | Setting | World | Read by |
| --- | --- | --- | --- |
| 0 | following held fixed at 1, newcomers hunt at home (the tested setting of the test before) | own | test L, part 1 |
| 1 | the same, random fire | random fire | test L, parts 2 and 4c |
| 2 | the same, random birth | random birth | the reference; test L, parts 3 and 4 |

These are arms 3, 4 and 5 of the test before, under the same names, with new seeds and five times the steps. With
the same seed a run here is the run of the test before over its first 200,000 steps (the tests check that the first
rows of a run do not depend on its length, and that an arm here gives the run of the same arm there).

**Windows.** A row holds the mean fuel trait of the predators alive at that step. A run's fuel over a window is the
mean of its rows there:

- **rows 21 to 40** (steps 100,001 to 200,000): the rows the test before read, the second half of a run of its
  length;
- **the second half**, rows 101 to 200 (steps 500,001 to 1,000,000): where the screen reads a run, here of the
  longer length;
- **the last fifth**, rows 161 to 200 (steps 800,001 to 1,000,000);
- besides, reported only: each fifth of the run (rows 1 to 40, 41 to 80, and so on).

Over a window helping is **kept** in a run if its fuel there is at least 0.25 and **lost** if it is at most 0.15,
the screen's bars; between them it is neither.

## What is counted

As in the test before, per predator-step: the food it could expect from its hunt, the energy it caught, the warmth
it was saved, the members of its camp, births, deaths, arrivals, the hunters on its ground, whether it is a guest,
and its trait for following. The slopes on own fuel within a step, and the states (helping rare: mean fuel of all
predators at the start of the step at most 0.15; common: at least 0.25; between), are as there, with the same
thresholds for a slope (1,000,000 predator-steps and a variance of fuel within a step of at least 0.000001). The
sums run over all 1,000,000 steps of a run, not over a window. Measures of a run other than its fuel over the
windows (kinship, sorting, predators, moves) are means over its second half.

## Checks on the runs on file

The verdict stage first checks the runs, and stops without a verdict if any check fails. The checks are those of
the test before for its arms with following held fixed and the hunt at home, at the new length:

- the runs on file are exactly the 120 registered ones, each once and with its own seed;
- a run that did not die out has all 200 rows and its fuel over every window and every fifth; one that died out has
  fewer rows; no run has a value after its last counted row;
- a run's summary agrees with its rows over time: its fuel over the three windows and the five fifths, its moves
  (the mean over the second half), the highest and the lowest `move` of a row and the most moves are those of the
  series on file (fuel and `move` over time are written rounded to three decimals, so fuel and the highest and
  lowest `move` within 0.000501; the moves, written in full, within 0.000000000001). The bars are applied to the
  means as computed, not to the rounded rows, so for a run within 0.0005 of a bar the rows on file may not show on
  which side it fell;
- the two tallies of a run agree, as in the test before: the ten sums of whole numbers that both hold are the same
  to the last digit and whole; the four sums that are not whole agree to **1 part in a million** of the sum (of 1
  for a sum below 1); the moves are those that left and those that came; no more guests than predator-steps; the
  sum of the trait for following is not below 0 and not above the predator-steps; the spread of fuel is not below 0
  and not above the sum of the squares of fuel, to 1 part in a million of that sum; the members counted per camp
  are the predators that took a turn; the camps counted are 144 times a whole number of steps, and the
  predator-steps are at least 2 and at most 14 x 144 per step counted. Over the states together the steps are the
  1,000,000 of the run, or, for a run that died out, a step after its last row and no later than the row after it;
- the world's own recount (members per camp, hunters per ground, every predator's hearth is its camp) found nothing
  wrong;
- no setting has born guests or outsiders, and in every setting the warmth is the fire;
- the trait for following is 1 throughout: the highest and the lowest mean of a row, as computed before rounding,
  are within 0.000000001 of it; every row on file, as rounded, is 1; in every state the sum of the trait is the
  predator-steps (to 1 part in a million); and the trait does not go with fuel (the sum of its covariance with fuel
  within a step is 0 to 1 part in a billion of the sum of fuel, of 1 for a sum below 1);
- no camp had more than 14 members in any row.

**The margins at the new length, and a rehearsal.** The margin for two sums of the same numbers comes from a bound,
as before: adding n numbers of one sign one by one, with 53 binary digits, is off by at most n u / (1 - n u) of
their sum (u = 2^-53). A run now has at most 144 x 14 x 1,000,000 = 2,016 million predator-steps, which gives at
most 4.5 parts in 10 million between two tallies. The margin of the test before (1 part in 10 million) is below
that, so the margin here is **1 part in a million**. The spread of fuel is off by less than 2 parts in 10 billion of
the sum of the squares of fuel (1 part in 10 billion at the shorter length). The two margins for following held
fixed do not grow with the length (each is a bound per step, as a share of the fuel of that step). Sums of whole
numbers get no margin; predator-steps stay far below 2^53. Before registration the checks were run on runs of the
registered length with seeds that are not registered (see "Seen before registering").

## The registered tests

Counts are over the runs that did not die out. "From each start" means from nobody helping and from everybody
helping, each on its own 20 runs.

**Reference** (rows 21 to 40): with newborns in a random camp helping is again **not lost at the bar**: it is lost
in fewer than 18 of 20 runs from at least one start. This is the miss of the test before, on new seeds, in the same
rows.

**Test L** (the second half, rows 101 to 200, unless a part says otherwise):

1. **in the tested setting helping is kept** in at least 18 of 20 runs from each start;
2. **with a random fire helping is lost** in at least 18 of 20 runs from each start;
3. **with random birth helping is lost** in at least 18 of 20 runs from each start;
4. **with random birth helping holds**, which asks all three of:
   - a. fuel is **above the bar for lost** (above 0.15) in at least 18 of 20 runs from each start;
   - b. **it does not fall**: from each start, the mean fuel of the runs over the last fifth is less than 0.05 below
     their mean fuel over rows 21 to 40 (the same runs; at least 18 of them);
   - c. **fuel is higher than with a random fire**, from each start: one-sided Mann-Whitney test (normal
     approximation, ties and continuity corrected) with p below 0.01, and the means at least 0.10 apart, with at
     least 18 runs a side.

Parts 3 and 4a exclude each other: from a start, helping cannot be lost in 18 runs and above the bar in 18. Once
parts 2 and 4a hold, the p value of part 4c follows from them (at least 18 runs above 0.15 against at least 18 at or
below it give p below 0.001); what part 4c adds is the difference of 0.10 between the means.

Every bar is applied to the numbers as the computer holds them (a run's fuel over a window is a mean of rows, not
rounded), so a value that would fall exactly on a bar by hand can come out a hair to either side. The runs of an arm
are read in the order of their number, whatever the order in which they were written to file.

A start of the random-birth control in which 3 or more runs died out meets the reference whatever the other runs do
(fewer than 18 are left to be lost). It can then meet neither part 3 nor part 4a, so the verdict is UNDECIDED; such
a reference would say nothing about helping and is reported with the runs that died out.

## Verdict

- **INVALID** if the reference does not hold: helping with random birth was lost at the bar in rows 21 to 40
  already, so the miss this test asks about did not come back.
- **FALLS** if the reference and parts 1, 2 and 3 hold.
- **HOLDS** if the reference and parts 1, 2 and 4 hold.
- **UNDECIDED** otherwise.

**What FALLS would and would not mean.** It would mean this, and no more: with following held fixed at 1 and
newcomers that hunt at home, over steps 500,001 to 1,000,000 helping is kept in the tested setting and lost in both
control worlds, in at least 18 of 20 runs from each start; and on the same runs the bar for lost with random birth
was not met over rows 21 to 40. So the bar that the test before missed at its length would be met at five times
that length. By itself that is a statement about a count of runs at a bar, not about a fall: the reference only
asks that fewer than 18 runs were lost early from one start, so one run more at the bar can make the difference.
Whether fuel fell, and by how much, is read from test 3 outside the verdict and from the fifths. With a fall shown
there, the reading is that helping with newborns in a random camp falls over a longer time than the test before
ran; without it, only that the count met the bar. Either way it would not mean that the test before is passed (it
was registered at 200,000 steps and is not passed; its part on moves is not tested here), it would not say why a
fall takes that long, and it gives no level: following is set by hand.

**What HOLDS would and would not mean.** It would mean: with newborns in a random camp helping is still there over
steps 500,001 to 1,000,000 in at least 18 of 20 runs from each start, its mean level over the last fifth of the run
is less than 0.05 below its level at the length of the test before, and it is at least 0.10 above the level with a
random fire in the same batch; while the tested setting keeps helping and the random fire loses it. The miss of the
test before would then not be a matter of runs that were five times too short. In this setting, helping at that
level would not need newborns to start in or next to their mother's camp. (With a random fire, in the world where
newborns do start near their mother, helping is lost; the two changes together were not run.) It would not show:

- **what holds helping there.** Two things at least are not told apart. Fuel keeps arising by mutation (half the
  mutations draw a new value between 0 and 1), and a level of 0.26 can be a balance of that supply against a small
  loss from fuel: in the test before, among predators of the same step, more own fuel went with a balance of food
  and warmth 0.09 to 0.15 of the fuel's cost lower, against 0.41 to 0.54 lower with a random fire. Or helping pays
  a helper there in a way the controls do not take away (its own fire warms it and its camp mates, whoever they
  are). No setting of this test changes the supply by mutation or the return on fuel alone;
- **that helping stays there for good.** Part 4b reads the change that was observed, without a test or a margin of
  error on it: a fall of less than 0.05 between the two windows passes, so a fall that slow is not excluded, nor is
  a larger one hidden by the swings of 20 runs. Nothing is said beyond 1,000,000 steps;
- **that helping arises and stays there by the screen's bar** (kept, at least 0.25, in 18 of 20 runs). That is a
  test outside the verdict; at a level of 0.26 it is not expected;
- **a level, or a design for PredPreyGrass**: following is held fixed by hand, so a defector here differs from a
  helper in fuel only, and the rule for the ground is one a predator could not follow at no cost.

**What UNDECIDED would mean.** Only that neither outcome was shown. Which part fails decides what is reported:

- *part 1 fails*: the tested setting itself does not keep helping at the bar over the second half of longer runs.
  That would bear on the test before (one possible reading: its part 1 depends on the length too; a draw of seeds
  is another) and is reported with the counts per fifth;
- *part 2 fails*: with a random fire helping is not lost at the longer length; reported likewise;
- *with random birth neither lost nor holding*: for example lost from one start only, lost in some runs and not in
  18, a fall of 0.05 or more that does not reach the bar, or a level less than 0.10 above the random fire's. The
  counts per fifth, the change from rows 21 to 40 to the last fifth and its test (below) are reported; a fall that
  is shown but does not reach the bar would be reported as a fall, not as helping lost.

**What INVALID would mean.** With new seeds helping with random birth was lost in at least 18 of 20 runs from each
start in rows 21 to 40. One possible reading is that the counts of the test before (lost in 3 and 2 of 20) were a
draw of seeds; the run would not show that, and it would say nothing about length.

## Tests outside the verdict (registered, reported, no effect on the verdict)

1. **Rows 21 to 40, the tested setting:** helping arises and stays (kept in at least 18 of 20 runs from each
   start), as part 1 of the test before.
2. **Rows 21 to 40, random fire:** helping is lost in at least 18 of 20 runs from each start, as its part 2.
3. **With random birth a fall of fuel is shown**, from each start: over the runs of a start, the fuel over the last
   fifth less the fuel over rows 21 to 40 of the same run; one-sided Wilcoxon signed-rank test on these differences
   (normal approximation, ties and continuity corrected) with p below 0.01, and a mean fall of at least 0.05. Runs
   whose two values are the same are left out of the ranking, and the test is made only if at least 18 runs have a
   difference; the mean fall is over every run that did not die out.
4. **With random birth a rise of fuel is shown**, from each start: the same the other way.
5. **With random birth helping is kept at the bar over the second half** (at least 0.25 in at least 18 of 20 runs
   from each start).
6. **In the tested setting a fall of fuel is shown**, from each start (as test 3).
7. **Fuel is lower with random birth than in the tested setting**, from each start, over the second half (as part
   4c: p below 0.01 and the means at least 0.10 apart).
8. **With random birth more own fuel goes with a lower balance of energy:** for its runs from both starts together,
   the slope of food and warmth on own fuel, less the fuel's cost, is below 0 in every state that has a slope (at
   least one has). A comparison of predators of the same step, not a cost measured by changing one predator.

Tests 1 and 2 are outside the verdict on purpose: the verdict reads the tested setting and the random fire where it
reads the random birth, over the second half. A run from nobody helping that rises late can miss test 1 without
touching the question.

**Reported besides:** per setting and start, fifth by fifth, the mean fuel and the runs with helping kept, lost and
in between; the fuel over the three windows; the change from rows 21 to 40 to the last fifth with both p values;
the moves per 1,000 predator-steps, the predators, kinship among camp mates and sorting (means over the second
half); the slopes on own fuel per state, from each start and from both; warmer against colder camps per state, for
both starts together; the runs that died out; CPU-hours. The test before asked that predators still move where helping is kept, against the
rate of an arm that is not run here; here the rate of moves is reported and not tested.

## Forecast (before any registered data; subjective)

| Outcome | Chance |
| --- | --- |
| Reference holds (random birth not lost at the bar in rows 21 to 40) | 99% |
| Test L part 1: the tested setting keeps helping over the second half | 94% |
| Test L part 2: lost with a random fire | 99% |
| Test L part 3: lost with random birth | 4% |
| Test L part 4a: with random birth above the bar for lost in 18 of 20 runs from each start | 84% |
| Test L part 4b: no fall of 0.05 or more, from each start | 80% |
| Test L part 4c: fuel higher than with a random fire | 91% |
| Test L part 4: with random birth helping holds (a, b and c) | 76% |
| **HOLDS** | **70%** |
| **FALLS** | **3%** |
| UNDECIDED | 26% |
| INVALID | 1% |
| Outside 1: rows 21 to 40, the tested setting arises and stays | 90% |
| Outside 2: rows 21 to 40, lost with a random fire | 99% |
| Outside 3: with random birth a fall is shown, from each start | 5% |
| Outside 4: with random birth a rise is shown, from each start | 2% |
| Outside 5: with random birth helping is kept at the bar over the second half | 4% |
| Outside 6: in the tested setting a fall is shown | 2% |
| Outside 7: fuel lower with random birth than in the tested setting | 93% |
| Outside 8: with random birth more own fuel goes with a lower balance of energy | 85% |
| No run dies out | 97% |

**The reckoning.** In the test before, the control with random birth came to about the same mean fuel from both
starts (0.26 from nobody helping, 0.27 from everybody helping), and from its third to its fourth quarter it did not
fall (0.24 and then 0.28 from nobody helping; 0.27 and then 0.28 from everybody helping). Only fuel evolves here (following cannot), and I know of nothing in the model that
changes over hundreds of thousands of steps once fuel has reached its level. So I take a steady level near 0.26 as
the most likely state (about 82%), a slow fall that does not reach the bar as the main other one (about 12%), a fall
to the bar about 4% and a rise about 2%.

The noise was read from the 40 runs of that control on file (no new run): fuel swings within a run (rows have a
standard deviation of 0.12 to 0.14; rows 5,000 steps apart correlate 0.88 to 0.91, rows 40,000 steps apart 0.30 to
0.46), and the mean over rows 21 to 40 differs between runs with a standard deviation of 0.09 to 0.11. If the swings
go on like that, a mean over 100 rows has a standard deviation of about 0.055 and one over 40 rows about 0.08. At a
steady 0.26 a run's fuel over the second half is then above 0.15 in about 98% of runs (part 4a holds from both
starts in about 98% of batches; I take 97% for what the normal curve leaves out), kept at 0.25 in about 6 runs in
10 (so outside test 5 fails), and the mean change of 20 runs between the two windows has a standard deviation of
about 0.03, so with no true change part 4b fails by chance from a given start in about 5% of batches and from one
start or the other in about 9% (a little less if, from nobody helping, fuel is still rising over rows 21 to 40, as
it was in the test before). With a steady level all three of 4a, 4b and 4c then hold in about 90%; with a slow
fall in about 8%. That gives part 4 about
76%, and HOLDS, which also needs parts 1 and 2 (together about 93%), about 70%.

FALLS needs fuel at or below 0.15 over the second half in 18 of 20 runs from each start, from a level of 0.26 at
step 200,000: about 3%.

## Stops

One attempt, hard stop after it. The run takes minutes, so there is no halfway check and no first look at a tenth
of it. A stage that fails its checks on the runs on file stops without a verdict; a stage starts once. Whatever the
verdict, no further step follows without the user.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

This is no new line and no new design: three settings of the test before, run longer, to settle how its miss is to
be read. The entry checks apply to a design that would follow from it, not to this test. The check it touches most
is 6 (the first screen already has evolving traits, every part of the protection among them): following is held
fixed by hand here, as in the test before, which is why neither outcome gives a level or a design.

## Seen before registering (disclosed)

- The results of every earlier camp fire module, and of the test before in particular: the three settings run
  here, at 200,000 steps (tested setting: kept 20 and 20 of 20, fuel 0.51 and 0.55; random fire: lost 20 and 20,
  fuel 0.06; random birth: lost 3 and 2, kept 8 and 11, fuel 0.26 and 0.27), their slopes, and the looks after its
  verdict at the random-birth control over time (mean fuel at steps 10,000, 50,000, 100,000 and 200,000: 0.087,
  0.166, 0.241, 0.247 from nobody helping and 0.310, 0.285, 0.290, 0.277 from everybody helping; third and fourth
  quarter 0.238 and 0.275, 0.270 and 0.275; in 15 and 14 of 20 runs the rows of the second half reached both 0.15
  or less and 0.25 or more). This test exists because of them.
- For the forecast, from the same runs on file (no new run): per setting and start, the standard deviation of the
  rows and of the runs' means over rows 21 to 40, and the correlation between rows 1, 2, 4 and 8 rows apart (the
  figures under "The reckoning"; for the tested setting from nobody helping the lowest run stood at 0.33 and the
  runs' means over rows 21 to 30 still differed with a standard deviation of 0.12, which is why test 1 outside the
  verdict is given 90% and kept out of the verdict).
- A rehearsal at full length: 12 runs of 1,000,000 steps (every setting, both starts, two runs each) with seeds
  from 9,700,000, not registered. A script of mine put each through the checks on a run and printed only: that none
  of the 12 was refused; that the two tallies differed by at most 1.5% of the margin; that the spread of fuel was
  inside its bounds; that the checks on following held fixed were far inside their margins (a row's mean and the
  sum of the trait exact, the trait going with fuel 0.00000005% of its margin); that a run took about 74
  CPU-seconds; and that none died out (the forecast that no registered run dies out is informed by that). The same
  script then ran the verdict stage on those runs in a folder of its own, with everything the stage prints thrown
  away, deleted the folder unread, and printed only that both stages ran to their end. No fuel, no count of kept or
  lost runs, no slope and no verdict of those runs was printed or kept. It was run twice, with the same seeds:
  before the review, and again after the last change to the code, with the same print-out but for the CPU-seconds
  (71 the second time).
- The dry run in the tests (12 runs of 10,000 steps, seeds from 9,800,000) writes a verdict that is not shown; one
  test runs four runs of 10,000 steps with seeds 424,243 and 424,244 here and in the module of the test before and
  asserts that they are the same run, printing nothing. The verdict stage was also run on made-up numbers, and a
  recount script of mine (no code of the module) was checked against it on fifteen made-up cases.
- No run was made with a registered seed (7,100,000 to 7,102,119) before registration. The code cannot prove this;
  it is my statement.

## Review before the run (Codex, gpt-6.3-astra, medium, 2027-01-01)

One full review of this text, the runner and the runner's diff against the runner of the test before. No high
finding. The code was found to compute what is registered here: the three windows, the reference, the parts of
test L, the verdict rule and the eight tests outside the verdict; the two outcomes cannot both hold; the margin of
1 part in a million is about 2.2 times the bound for two tallies at this length, and the other margins hold. Three
medium findings, all taken:

- **FALLS was read as a slow fall.** The rule only says that the count of lost runs met the bar over the second
  half and not over rows 21 to 40; one run more at the bar can make that difference, and fuel need not have fallen.
  The text under "What FALLS would and would not mean" now says so, and says where a fall is read from. The
  readings of a failed part 1 and of INVALID are now given as possibilities.
- **The forecast took the chance that part 4b fails by chance for one start, not for both** (about 9%, not 5%; and
  about 98%, not 97%, for part 4a). The reckoning is corrected; the chances in the table did not change.
- **The paired test's minimum of 18 runs was open to two readings** where runs have no difference. The code now
  makes the test only with at least 18 runs that have a difference (it was: 18 runs that did not die out); the mean
  change, and with it part 4b, still counts every run that did not die out. Tests 3, 4 and 6 outside the verdict
  are the only ones this touches.

Low findings, taken: once parts 2 and 4a hold the p value of part 4c follows, and only its difference of 0.10 adds
something (now said); bars are applied to numbers as the computer holds them, and results depended in their last
digits on the order in which the workers wrote the runs (the runs of an arm are now read in the order of their
number, with a test); a start with 3 runs that died out meets the reference without saying anything about helping
(now said; the verdict is then UNDECIDED); the camps are reported for both starts together (now said); the rows on
file, rounded, may not show on which side of a bar a run fell (now said). Also taken from its remarks: the random
fire is the screen's control in the world where newborns start near their mother, not the random-birth world with
the fire changed, and part 4b reads an observed change without a margin of error.

One targeted re-review of the changed lines (gpt-6.3-astra): every finding resolved, no high or medium finding
left, no mismatch between this text and the code in the two changed functions; one wording point ("cannot show" to
"may not show"), taken and not reviewed again.

## What it cannot show

- **What holds helping with random birth**, if it holds: supply by mutation against a small loss, and a return on
  fuel that the controls leave in place, are not told apart (see "What HOLDS would and would not mean").
- **Anything beyond 1,000,000 steps**, or a fall slower than 0.05 in 800,000 steps.
- **One level of following (1), held fixed by hand**; the settings with following at 0.9 or evolving, whose
  random-birth controls stood lower in the test before (fuel 0.13 to 0.19), are not run.
- **Why the random-birth control stands lower than the tested setting**, if it does (test 7): kinship by place of
  birth is what that control removes, but a newborn's ground changes with it too (a newborn hunts where it starts).
- **Traits that travel together, timing, who is there to be counted**, as in the crowding check: the slopes compare
  predators of the same step and do not follow one predator.
- **One fuel cost, one size of world, one set of rules** for prey, warmth and places, as in every follow-up.
- **No level**, and nothing about PredPreyGrass itself: the camps, the fire, the rule for moving and the ground a
  mover keeps are the model's.

## Run (repo root)

```bash
systemd-run --user --unit=camp-fire-random-birth-length --collect \
  /home/doesburg/Projects/EvolvedCooperation/ecological_models/camp_fire_random_birth_length/run_all.sh
```
