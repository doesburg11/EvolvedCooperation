# Camp fire, following held fixed: pre-registration

**Status: REGISTERED 2027-01-01, before any registered run** (code hash `411f872573cb10fc`, in
[`registered_hash.txt`](registered_hash.txt); the run refuses to start on other code). Approved by the user on
2027-01-01 ("do the fixed following test in the camp fire model"). Reopens the camp fire line (at its hard stop since the test with newcomers that the fire does not
warm, 2027-01-01) for this one test (PredPreyGrass CLAUDE.md section 3, point 8). One attempt, hard stop after it.

**Duration and chance first.** About 3.1 CPU-hours, about 7 minutes on 30 workers. Chance that the test is **PASSED**
(with hunting on the own ground, newcomers that keep hunting at home and following held fixed at 1 for every
predator: helping arises and stays in at least 18 of 20 runs from each start, is lost in at least 18 of 20 runs from
each start in both control worlds, and in at least 18 of 20 runs from each start helping is kept while predators
move at least as often as in the arm with moves): **about 18%**. When the test was proposed this was given as about
40%; the reckoning under "Forecast" is lower, mostly because the control with newborns in a random camp missed its
bar in earlier settings with the hunt at home. Chance that a pass leads to a design worth proposing for
PredPreyGrass: about 5%, so about 1% for the chain, before any such design is tested. The project's target is
level 1 among predators in PredPreyGrass: helping that starts rare arises and lasts while defectors keep arising.
The chance of moving it is very low. The run is for the other half of the project's question: to explain why
helping is lost with hunting on the own ground. What a miss would and would not say is under "What NOT PASSED would
mean".

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma among predators in PredPreyGrass. This test
  gives no level. It serves the second half of the question every experiment is judged by: "does this help cooperation
  among predators emerge, or explain why it does not?"
- **How:** with hunting on the camp's own ground, helping stayed when nobody moved between camps and was lost when
  predators could move to warmer camps. When a newcomer kept hunting on the ground it started on, helping was kept
  in 5 and 16 of 20 runs in one test and in 11 and 14 of 20 in the next, where 18 were needed from each start. In
  that last test ([`../camp_fire_warmth_at_home/RESULTS.md`](../camp_fire_warmth_at_home/RESULTS.md)) one arm
  outside the verdict held following fixed: every predator looked at another camp whenever it could, and the habit
  could not change. There helping was kept in 19 and 20 of 20 runs while predators kept moving. The forecast had
  been a miss. That arm had no control worlds, and it differs from the arm in which following evolves in three ways
  at once (see "What differs"). This test repeats it on new seeds with its two control worlds, and adds arms that
  change one of the three ways at a time. If the arm passes, moves to warmer camps as such do not end helping where
  newcomers hunt at home, and what is left to explain is what evolving following adds.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_fixed_following` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_warmth_at_home` (its world, which already has the setting for
  following held fixed, its runner and its checks on the runs).

**Earlier work** (checked before building): following held fixed above 0 was run once, in the two arms of the test
before this one (with the hunt at home, and with the hunt at home and the rule for warmth), at one value (1), without
control worlds. No other camp fire module has it: everywhere else the trait for following starts at 0 and evolves,
or nobody can move. The following check ([`../camp_fire_following_check`](../camp_fire_following_check/README.md))
compared following that evolves with no following at all.

## World

The world of the test with newcomers that hunt at home
([`../camp_fire_food_at_home/world.py`](../camp_fire_food_at_home/world.py)): 144 camps, living prey on a ground per
camp, PredPreyGrass upkeep, birth threshold and child energy; a full fire saves 30% of upkeep and needs the fuel of 7
full helpers; a camp has 14 places. Fuel costs 1.8976 times the warmth a helper gives itself, the level test's cost.
Every predator hunts on one ground only, in every arm. The fire of a camp warms whoever is in it, in every arm (the
rule of the test before this one, a fire that does not warm newcomers, is not used).

Energy, for scale: upkeep is 0.15 per step; a caught prey gives 5; the chance of a catch is 0.0013 times the prey on
the ground (none with less than one prey there); a predator gives birth when it holds 12, and the newborn starts
with 5; a full fire saves 0.045 per step (the ceiling); one full helper saves each predator in its camp 0.0064 per
step and pays 0.0122 per step for its fuel.

**Moves to warmer camps** (the screen's following). Every predator has a trait `move` between 0 and 1. Each step,
with chance 1/75 times its `move`, it looks at one camp drawn among the 49 within 3 camps of its own (its own among
them). It moves there if it is another camp, the fire there with its own fuel added would be warmer than the fire of
the camp it is in, and that camp has fewer than 14 members. Any difference will do, however small.

**The hunting ground**, in two settings: **the hunt goes along** (the ground is the camp the predator is in) or **a
mover keeps its ground** (a predator keeps, for life, the ground of the camp it started in; a newborn takes the
ground of the camp it starts in, whoever its mother is). A predator is a **guest** while its ground is not the camp
it is in.

**How following comes about**, in four settings. No rule of the world differs between them; they differ in the
trait `move` at the start and in whether it can change:

- **none**: `move` is 0 for everybody and cannot change. Nobody moves.
- **evolves from 0** (every camp fire test so far): `move` is 0 for everybody at the start and mutates at birth as
  fuel does (1 birth in 100; half of those a new value drawn between 0 and 1, half a step of 0.1 up or down).
- **held fixed** at 1 or at 0.9: every predator has that value from the start and the trait does not mutate. At 1 a
  predator looks with chance 1/75 per step; at 0.9 with nine tenths of that. That fixes how often predators look.
  It does not fix how often they move: where no fire seen is warmer, or the camps seen are full, a look brings no
  move. So the moves are counted in these arms too.
- **evolves from 1**: `move` is 1 for everybody at the start and mutates at birth as above. The mean falls below 1
  by mutation alone (a value cannot go above 1).

0.9 is the value the trait had reached, on average over the second half of the runs, where it evolved from 0 with
the hunt at home in the test before this one (0.90 and 0.91 from the two starts).

**What differs** between following held fixed at 1 and following that evolves from 0, with everything else the
same. Three things at once:

1. **The level.** Everybody at 1, against a mean that starts at 0 and had reached about 0.9 in the second half.
2. **The differences among predators.** Held fixed, everybody follows alike. Where the trait evolves predators
   differ in it, it is inherited together with fuel, and so following can go together with fuel (those with less
   fuel following more, or the reverse) and with descent.
3. **The history.** From 0 nobody moves at first and following has to arise; held fixed, everybody looks from the
   first step.

The arm held fixed at 0.9 differs from the test arm in the level only. The arm that evolves from 1 differs from the
arm that evolves from 0 in the start only, and from the test arm in that the trait can change (which brings
differences among predators and a level that can fall). No arm changes the second point alone.

Following held fixed is an intervention on the model, set by hand. A habit of looking for warmer camps that no
predator can lose, whatever it brings, is not proposed as realistic, and it takes a trait away from evolution: a
defector here cannot follow more or less than a helper does.

The world of this module ([`world.py`](world.py)) is that of the test before this one with one thing more counted
(the trait for following of every predator that takes a turn). A run has exactly the rows and the sums of that world
for the same settings and seed (tested).

## Runs

Thirteen arms. From each of two starts (nobody helps, fuel 0; everybody helps, fuel 1), 20 runs of 200,000 steps, a
row every 5,000 steps: 520 runs. Seeds: 7,000,000 + 1,000 x the arm's number (from 0) + 100 x the start + the run's
number. A run **died out** if fewer than two predators were left at some step; it then counts for nothing.

| Number | Arm | Following | A mover's ground | World | In the verdict |
| --- | --- | --- | --- | --- | --- |
| 0 | no moves | none | (nobody moves) | own | yes, reference |
| 1 | moves | evolves from 0 | the hunt goes along | own | yes, reference and the bar for moves |
| 2 | moves, newcomers hunt at home | evolves from 0 | a mover keeps it | own | no |
| 3 | following held fixed at 1, newcomers hunt at home | fixed at 1 | a mover keeps it | own | yes, test F |
| 4 | the same, random fire | fixed at 1 | a mover keeps it | random fire | yes, test F |
| 5 | the same, random birth | fixed at 1 | a mover keeps it | random birth | yes, test F |
| 6 | following held fixed at 0.9, newcomers hunt at home | fixed at 0.9 | a mover keeps it | own | no |
| 7 | the same, random fire | fixed at 0.9 | a mover keeps it | random fire | no |
| 8 | the same, random birth | fixed at 0.9 | a mover keeps it | random birth | no |
| 9 | following evolves from 1, newcomers hunt at home | evolves from 1 | a mover keeps it | own | no |
| 10 | the same, random fire | evolves from 1 | a mover keeps it | random fire | no |
| 11 | the same, random birth | evolves from 1 | a mover keeps it | random birth | no |
| 12 | following held fixed at 1 | fixed at 1 | the hunt goes along | own | no |

The worlds are the screen's: **own** (the fire warms the helper's camp; newborns start in the mother's camp, but
for one in ten that starts in a camp next to it, and for those that find it full); **random fire** (a helper keeps
its own warmth; the warmth it would give its camp goes to a camp drawn at random each step, which can be its own);
**random birth** (newborns start in a camp drawn at random, which can be their mother's, and which is then their
ground). Arms 0, 1 and 2 are the first three arms of the two tests before this one, with new seeds; arm 3 is
the arm "following held fixed, newcomers hunt at home" of the test before this one, with new seeds.

## What is counted

As in the test before this one, per predator-step (every predator that is there at the start of a step takes one
turn in it): the food it could expect from its hunt, the energy it caught, the warmth it was saved, the members of
its camp, births, deaths, the predators that moved into its camp during the step before less those that moved out
(itself not counted), the hunters on its ground, and whether it is a guest. New here:

- **the trait for following** (`move`) of the predator that takes the turn.

**Slopes on own fuel, within a step**, as there: how a measure changes per unit of a predator's own fuel trait among
predators that take a turn in the same step (the covariance of the measure with fuel within a step over the
variance of fuel within a step, each summed over the steps with the predators of the step as weight). New is the
**slope of following on own fuel**: below 0 where those with more fuel have a lower trait for following. A set of
predator-steps gives slopes only if it holds at least 1,000,000 predator-steps and the variance of fuel within a
step, averaged over them, is at least 0.000001; otherwise a slope has no value.

**States**, as there: a step counts for helping **rare** (mean fuel of all predators at its start at most 0.15),
**common** (at least 0.25) or **between**. The sums are kept apart per state over the whole run, and in a second
tally per state and class of camp (warmer or colder than the mean; that tally is as in the test before this one and
does not hold the trait for following).

## Checks on the runs on file

The verdict stage first checks the runs, and stops without a verdict if any check fails:

- the runs on file are exactly the 520 registered ones, each once and with its own seed;
- a run that did not die out has all 40 rows and its fuel; one that died out has fewer; no run has a value after its
  last counted row;
- a run's summary agrees with its rows over time: fuel and moves (the means over the second half), the highest and
  the lowest `move` of a row and the most moves are those of the series on file (fuel and `move` over time are
  written rounded to three decimals, so fuel and the highest and lowest `move` within 0.000501: the 0.0005 that
  rounding can do and a little for the arithmetic; the moves, written in full, within 0.000000000001);
- the two tallies of a run agree: in every state the ten sums of whole numbers that both hold (predator-steps, food
  caught, members, births, deaths, hunters, guests, born guests, outsiders, born outsiders) are the same to the last
  digit; the four sums that are not whole (fuel, food to expect, warmth, fire) agree to 1 part in 10 million of the
  sum (of 1 for a sum below 1); the ten sums of whole numbers and the moves are whole numbers; the moves are those
  that left and those that came; there are no more guests than predator-steps; the sum of the trait for following
  is not below 0 and not above the predator-steps; the spread of fuel (the squares of fuel about the mean of the
  step, summed over the steps) is not below 0 and not above the sum of the squares of fuel, to 1 part in 10 million
  of that sum (of 1 for a sum below 1); the members counted per camp are the predators that took a turn; the camps
  counted are 144 times a whole number of steps, and the predator-steps are at least 2 and at most 14 x 144 per step
  counted (a bound on the average over the steps of a state, not on every step). Over the states together the steps
  are the 200,000 of the run, or, for a run that died out, a step after its last row and no later than the row after
  it;
- **the world's own recount**: at every row the world counts the members of each camp and the hunters of each
  ground again from the predators that are there; where the hunt goes along every predator's ground must be its
  camp; and every predator's hearth (the camp whose fire warms it) must be its camp. A run in which that recount
  found anything wrong is refused;
- guests are those the arm allows, in every state (the sums, and how each goes with fuel within a step as the world
  sums it, exactly): where the hunt goes along nobody is a guest and the hunters on a predator's ground are the
  members of its camp; no arm has born guests; no arm has outsiders (predators that the fire of their camp does not
  warm), and in every arm the warmth is the fire;
- with no moves the trait `move` is 0 throughout (every row, and the sums of the trait exactly 0) and nobody moves,
  arrives, is turned away or is a guest;
- **where following is held fixed the trait has its value throughout**: the highest and the lowest mean of a row, as
  computed before rounding, are within 0.000000001 of it; every row on file, as rounded, is it; in every state the
  sum of the trait is the value times the predator-steps (to 1 part in 10 million); and the trait does not go with
  fuel (the sum of its covariance with fuel within a step is 0 to 1 part in a billion of the sum of fuel, of 1 for
  a sum below 1);
- no camp had more than 14 members in any row.

**The margins, and a rehearsal.** The margin for two sums of the same numbers is taken from a bound, as before:
adding n numbers of one sign one by one, with 53 binary digits, is off by at most n u / (1 - n u) of their sum
(u = 2^-53); a run has at most 144 x 14 x 200,000 = 403.2 million predator-steps, which gives at most 9 parts in 100
million between two tallies; the margin is 1 part in 10 million. Sums of whole numbers get no margin. The spread of
fuel has the bound of the test before this one (less than 1 part in 10 billion of the sum of the squares of fuel).
The two margins for following held fixed are new. The mean of at most 2,016 equal numbers is off by at most 2,017 u
of the value, 3 parts in 10^13, against a margin of 1 in 10^9; one predator whose trait is 0.1 off moves such a mean
by 0.1 / 2,016, about 5 parts in 100,000, or more with fewer predators. A step's covariance of a constant trait with fuel is a difference of two sums over
at most 2,016 predators and is off by at most (3 x 2,016 + 4) u times the fuel of the step, 7 parts in 10^13,
against a margin of 1 in 10^9 of the sum of fuel. (At 1 the trait is a whole number and these come out exact or
nearly so; at 0.9 it is not.) Before registration the checks were run on runs of the registered length with seeds
that are not registered (see "Seen before registering").

## The registered tests

A run's fuel is the mean over its second half (rows 21 to 40), as before. Bars as before: helping is **kept** in a
run with fuel of at least 0.25 and **lost** with at most 0.15; a count needs 18 of 20 runs; **helping arises and
stays** in an arm if it is kept in at least 18 of 20 runs from each start (from nobody helping: it arises; from
everybody helping: it stays); **helping is lost** in an arm if it is lost in at least 18 of 20 runs from each
start. A **difference in fuel** between two arms from one start counts if a one-sided Mann-Whitney test (normal
approximation, corrected for ties and continuity, at least 18 runs a side; with fewer the comparison is not made and
counts as not shown) gives p < 0.01 and the means differ by at least 0.10. **A run's moves** are the mean over rows
21 to 40 of the moves per predator-step in each row; the **rate of moves from a start** is the mean of that over the
start's runs that did not die out.

**Reference** (the earlier results, in this batch):

1. without moves helping arises and stays;
2. with moves to warmer camps (following evolves from 0, the hunt goes along), helping is lost;
3. fuel is lower there than with no moves (the difference above, from each start).

**Test F** (following held fixed), on the arm with following held fixed at 1 and newcomers that hunt at home, and
its two control worlds:

1. helping arises and stays in the arm;
2. helping is lost with a random fire;
3. helping is lost with random birth;
4. predators still move where helping is kept: from each start, in at least 18 of 20 runs of the arm helping is kept
   and the run's moves are above 0 and at least the rate of moves (over all its runs) in the arm with moves, from
   the same start.

Parts 1 to 3 are the screen's checks. Part 4 counts runs, as part 1 does, so that a pass shows helping and moving
in the same runs (the form of part 3 of the test before this one). It cannot hold without part 1; the two are kept
apart so that the report says which failed.

**Three limits of part 4, stated now** (they are those of the test before this one). The moves of a run with
helping kept and the bar are not moves of the same kind: where helping is lost the camps are about equally cold and
few looks find a warmer fire; where helping stays many do. The bar is the rate of an arm in which helping is lost
and in which following evolves, which is low (0.48 and 0.49 per 1,000 predator-steps in the test before this one,
against 2.23 and 2.15 in the arm that is now the test arm): it asks that predators have not stopped moving, not that
they move much. And a run's moves and a run's fuel are both means over its second half: within a run the moves and
the helping can still fall in different stretches of time or in different camps.

## Verdict

- **INVALID** if the reference does not hold: the batch does not repeat the earlier results.
- **PASSED** if the reference and all four parts of test F hold.
- **NOT PASSED** otherwise.

**What PASSED would and would not mean.** It would mean this, and no more: in this world, with hunting on the own
ground and newcomers that hunt at home, when every predator looks at another camp every time it may and that habit
cannot change, helping arises and stays in at least 18 of 20 runs from each start, in runs in which predators move
at least as often as in the arm of the same batch in which helping is lost; and it is lost when the warmth a helper
gives goes to a random camp and when newborns start in a random camp. The result outside the verdict of the test
before this one would then have repeated on new seeds, with the controls it lacked. Moves to warmer camps, at that
rate of looking, would then not by themselves end helping where newcomers hunt at home. It would not show:

- why helping misses the bar where following evolves. The arm held fixed differs from it in three ways at once
  ("What differs"); the arms that change one of them are outside the verdict and are read as leads (below);
- that holding following fixed protects helping in any other setting (other levels than 1 and 0.9, the hunt going
  along, other fuel costs);
- that helping holds for the reason it holds without moves. The two control worlds say that it is lost when the
  fire's warmth goes to a camp drawn at random and when newborns start in a camp drawn at random; they do not say
  how the hunt at home and the moves work together;
- a level, or a design for PredPreyGrass: the habit is set by hand and following cannot evolve, so the defectors
  that arise here differ from helpers in fuel only. A framework level asks that every part of the protection can
  evolve.

**What NOT PASSED would mean.** Only that at least one part of test F was not shown. Which one decides the
reading:

- *part 1 fails* (helping is kept in fewer than 18 of 20 runs from a start): the earlier result (19 and 20 of 20)
  did not repeat at the bar. With counts just below the bar that is weak evidence against it; with counts far below
  it, it is evidence that the earlier counts were a favourable draw. Either way reported with the counts;
- *part 1 holds and a control is not lost*: helping arises and stays with following held fixed, but the run does
  not show that it needs the fire to warm the helper's own camp (random fire) or newborns to start in or next to
  their mother's camp (random birth). A control can miss because helping holds there for another reason, or because it falls too slowly
  for runs of this length (from everybody helping it has to fall to 0.15 on average over the second half). The
  counts of kept, lost and in-between runs of the control are reported; the run does not tell these two apart;
- *parts 1 to 3 hold and part 4 fails*: helping holds, but in too few runs together with moves at the bar. That is
  all it says: one run just under the bar can do it, and the bar is the rate of another arm in this batch, which can
  come out high. Reported with the rates, the share of looks that find a warmer camp and the looks turned away.

A miss on a control does not take away part 1, and a pass of part 1 alone is not the test passed.

## Tests outside the verdict (registered, reported, no effect on the verdict)

1. **Where following evolves from 0, helping does not arise and stay** with newcomers that hunt at home (kept in
   fewer than 18 of 20 runs from at least one start): the earlier miss, in this batch. It is the other side of what
   is to be explained. It is outside the verdict because test F asks whether helping holds with following held
   fixed, which does not depend on it.
2. **Test F on the arm with following held fixed at 0.9** and its two control worlds (all four parts).
3. **Test F on the arm in which following evolves from 1** and its two control worlds (all four parts).
4. **With following held fixed at 1 and the hunt going along, helping arises and stays.**
5. **With following held fixed at 1 and the hunt going along, helping is lost.**

Five differences in fuel, each from each start (the difference above; a test holds if both starts show it):

6. fuel is higher with following held fixed at 1 than where it evolves from 0 (arm 3 above arm 2);
7. fuel is higher with following held fixed at 0.9 than where it evolves from 0 (arm 6 above arm 2);
8. fuel is higher with following held fixed at 1 than where it evolves from 1 (arm 3 above arm 9);
9. fuel is higher where following evolves from 1 than where it evolves from 0 (arm 9 above arm 2);
10. with following held fixed at 1, fuel is higher where newcomers hunt at home than where the hunt goes along (arm
    3 above arm 12).

Two readings of the slope of following on own fuel:

11. **where following evolves from 0, those with more fuel follow less** (arm 2): for its runs from both starts
    together (the sums of the runs that did not die out are added; the slope stays one within steps), the slope of
    following on own fuel is below 0 in every state that has a slope, and at least one state has one;
12. the same **where following evolves from 1** (arm 9).

In tests 11 and 12, and in the counts of runs reported besides, a slope counts as below 0 only if it is below
-0.000001. Rounding alone cannot give that: where everybody has the same trait, a step's covariance of the trait
with fuel is off by at most 7 parts in 10^13 of the fuel of the step, fuel is at most 1 per predator, and a slope
needs a spread of fuel of at least 0.000001 per predator-step, so rounding gives a slope of at most 0.0000007. The
slopes are reported with their size.

**How the arms outside the verdict are read**, fixed now. Each reading is a lead and no more: the arms compared
differ as stated under "What differs", no arm changes the differences among predators alone, every arm has its own
seeds, and a bar met in one arm and missed in another can be 18 runs against 17. So a reading is made only where the
two arms also differ by the registered difference in fuel from each start (tests 6 to 10); without that the two are
reported as not told apart, with their counts. A reading that is not made says nothing either way: two arms that
both miss the bar, or that are not told apart, can still differ.

- *the level*: if helping arises and stays with following held fixed at 0.9 (part 1 of test 2) and not where it
  evolves from 0 (test 1), and fuel is higher at 0.9 than where it evolves from 0 (test 7): a level of 0.9 held by
  everybody can be enough. That does not rule the level out where following evolves: the evolved trait starts at 0,
  its mean in this batch is reported and not assumed to be 0.9, and the same mean can hide differences over time,
  between camps and between predators;
- *the start*: if helping arises and stays where following evolves from 1 (part 1 of test 3) and not where it
  evolves from 0, and fuel is higher from 1 than from 0 (test 9): a lead that the start of following matters in
  runs of this length;
- *evolving*: if helping arises and stays with following held fixed at 1 and at 0.9, misses the bar where it
  evolves from 1 and from 0, and fuel is higher held fixed at 1 than evolving from 1 and from 0 (tests 6 and 8):
  the miss then goes with a trait that can change, from either start. Differences among predators in following, a
  link of following with fuel or descent, and the level the trait takes (reported for both arms) would all be left
  as candidates. Tests 11 and 12 and the counts of runs with a slope below 0 describe the link with fuel; they
  compare predators of the same step and show no cause;
- *the hunt at home* (tests 4, 5 and 10): the two arms differ in the rule for the ground only. If with following
  held fixed at 1 helping is lost where the hunt goes along and arises and stays where newcomers hunt at home, and
  fuel is higher with the hunt at home (test 10): with following held fixed at 1, helping met the bar with the hunt
  at home and not without it, in this model. If helping arises and stays in both, following held fixed met the bar
  without the hunt at home too; that is a statement of the two counts, and it is made whatever test 10 gives (the
  condition above is for readings of a difference between two arms). Anything else is reported as in between.

**Reported besides:** per arm the runs with helping kept and lost, fuel, the trait `move`, the rate of moves over
all runs and in the runs with helping kept, the runs with helping kept and moves at the bar, the looks turned away,
the share of camps that are full, the number of predators and the earlier measures over the second half; per arm,
start and state the slopes for the runs together (also as multiples of the fuel's cost), the members around a
predator, the hunters on its ground, the share of guests, the warmth per predator-step and the mean trait for
following; for the five arms in which following evolves, per start and state, the number of runs that have a slope
of following on own fuel and in how many it is below 0; for every run the slopes where helping was rare; per arm
and state the table of warmer against colder camps; the runs that died out. The screen's measure of kinship among
those that hunt the same ground (`r_c`) and its Hamilton terms take a predator to hunt around its camp; they are
written to file with every run and are not reported for the arms with guests.

## Forecast (before any registered data; subjective)

| Outcome | Chance |
| --- | --- |
| Reference holds | 96% |
| Test F part 1: helping arises and stays with following held fixed at 1 | 62% |
| Test F part 2: helping is lost with a random fire | 92% |
| Test F part 3: helping is lost with random birth | 35% |
| Test F part 4: predators still move where helping is kept (it needs part 1) | 60% |
| **PASSED** | **18%** |
| Outside 1: where following evolves from 0, helping does not arise and stay | 93% |
| Outside 2: test F at 0.9 (part 1: 55%; part 2: 92%; part 3: 35%; part 4: 53%) | 15% |
| Outside 3: test F where following evolves from 1 (part 1: 30%; part 2: 92%; part 3: 40%; part 4: 29%) | 9% |
| Outside 4: fixed at 1, the hunt goes along: helping arises and stays | 8% |
| Outside 5: fixed at 1, the hunt goes along: helping is lost | 75% |
| Outside 6: fuel higher fixed at 1 than evolving from 0 | 45% |
| Outside 7: fuel higher fixed at 0.9 than evolving from 0 | 35% |
| Outside 8: fuel higher fixed at 1 than evolving from 1 | 30% |
| Outside 9: fuel higher evolving from 1 than evolving from 0 | 15% |
| Outside 10: fixed at 1, fuel higher with the hunt at home than with the hunt going along | 75% |
| Outside 11: evolving from 0, those with more fuel follow less | 45% |
| Outside 12: evolving from 1, those with more fuel follow less | 45% |
| No run dies out | 90% |

The reckoning, made before any run of this module with evolving fuel at the registered length was looked at:

- **part 1.** The arm is the one that kept helping in 19 and 20 of 20 runs. One batch of 20 runs a start leaves the
  chance per run wide open: with 19 of 20 seen, a chance per run near 0.9 from nobody helping is nearly as likely as
  0.95, and at 0.9 a new batch reaches 18 of 20 about two times in three. From everybody helping I put a new batch at 18
  or more at about 88%, from nobody helping at about 72%; together about 62%.
- **part 2.** With a random fire a helper keeps its own warmth and what it would give its camp lands in a camp
  drawn at random, its own one time in 144. Its own warmth is about half of what the fuel costs. Helping was lost in
  20 of 20 runs from each start in the three earlier arms with the hunt at home that had this control.
- **part 3.** The weak spot. With newborns in a random camp and the hunt at home, helping was lost in 17 and 16 of
  20 runs in one earlier arm and in 18 and 14 in another (following evolving from 0; 18 needed from each start), and
  in 20 and 20 with the rule for warmth added. In the two arms that missed, mean fuel was 0.11 to 0.14, just under
  the bar for lost, and one run of 80 kept helping: the control sat near its bar. How following held fixed changes
  that is unknown; I put it at about one in three.
- **part 4.** In the earlier run of this arm predators moved 2.23 and 2.15 times per 1,000 predator-steps, four
  times the bar. Given part 1, about 97%.
- **PASSED**: 96% x 62% x 92% x 35% x 97% is about 19%; a little less because a setting that holds helping well may
  also lose it more slowly in a control: about 18%.
- **0.9 and evolving from 1.** Nothing earlier speaks to these. At 0.9 predators look one time in ten less, which I
  expect to change little, with more doubt than at 1 (55%). Where following evolves from 1, I expect the trait to
  fall to about where it ended from 0 (0.9) and the arm to look like the arm that evolves from 0 in its second half
  (kept in 11 and 14 of 20 before), with a better start: 30%.
- **the hunt going along with following held fixed.** Where the hunt goes along, a helper's camp fills with
  newcomers that hunt its ground, and with following evolving from 0 helping was lost there in 20 of 20 runs from
  each start in the three tests before this one. Holding following at 1 makes predators look more often than the
  evolved 0.65 there. I expect helping to be lost (75%).
- **the differences in fuel.** In the earlier run fuel was 0.51 and 0.55 held fixed against 0.31 and 0.41 evolving
  from 0: means 0.20 and 0.14 apart, so the bar of 0.10 from each start is near from everybody helping.
- **those with more fuel follow less.** No earlier count. A lineage that brings fuel gains from staying among its
  own, one that brings none gains from a warmer fire, which suggests a slope below 0; but the test asks for it in
  every state that has a slope, over both starts, and the trait mutates without regard to fuel: 45%.

Whether the runs agree is the question.

## Stops

One attempt, hard stop after it. The run takes minutes, so there is no halfway check. A stage that fails its checks
on the runs on file stops without a verdict; a stage starts once. Whatever the verdict, no further step follows
without the user.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

This is no new line and no new design: the camp fire model with one trait held fixed by hand, to test an
explanation. The entry checks apply to a design that would follow from it, not to this test. The check it touches
most is 6 (the first screen already has evolving traits, every part of the protection among them): here a trait is
taken away from evolution on purpose, which is why a pass would give no level and no design.

## Seen before registering (disclosed)

- The results of every earlier camp fire module. From the test before this one in particular: the two arms with
  following held fixed (with the hunt at home: helping kept in 19 and 20 of 20 runs, fuel 0.51 and 0.55, moves 2.23
  and 2.15 per 1,000 predator-steps; with the rule for warmth added: 12 and 20), the arm evolving from 0 (11 and 14
  of 20; the trait at 0.90 and 0.91), the rates of moves, and the looks after its verdict. This test exists because
  of them; arm 3 repeats the first of them on new seeds. The counts of the random-birth control in earlier arms with
  the hunt at home were read again for the forecast.
- From this module's own world, before registration: runs of 2,000 to 30,000 steps for the tests. They assert that
  a run equals that of the world before, that a trait held fixed is counted as fixed, and that a trait that evolves
  is counted between its bounds. One test failed at first on its own mistake (rows asked for every 200 steps) and
  printed, for one run of 8,000 steps with following evolving from 1 and fuel evolving from 0.5 (hunt at home): the
  mean of the trait at three rows (0.98, 0.93, 0.96) and over the run (0.96). The test before this one had disclosed
  a like run of 3,000 steps (the trait fell to 0.84). No fuel level, no kept or lost run, no rate of moves and no
  slope of any run of this module with evolving fuel was printed or asserted.
- A rehearsal at full length: 52 runs of 200,000 steps (every arm, both starts, two runs each) with seeds from
  9,900,000, not registered. A script of mine put each through the checks on a run and printed only: that none of
  the 52 was refused; that the two tallies differed by at most 0.9% of the margin; that the checks on following held
  fixed were far inside their margins (a row's mean 0.002% of its margin, the sum of the trait 0.00002%, the trait
  going with fuel 0.003%); that a run took about 21 CPU-seconds; and that none died out (the forecast that no
  registered run dies out is informed by that). A second script ran both stages on such runs in a folder of their
  own, with everything the verdict stage prints thrown away, and deleted the folder unread; it printed only that
  both stages ran to their end. Both were run twice, with the same seeds and the same print-out: before the review,
  and again after the last change to the code (the smallest slope that counts as below 0).
- The dry run in the tests (52 runs of 2,000 steps, own seeds) writes a verdict that is not shown; the verdict stage
  was also run on made-up numbers, and a recount script of mine (no code of the module) was checked against it on
  eleven made-up cases.
- No run was made with a registered seed (7,000,000 to 7,012,119) before registration: the tests use seeds 3 and
  5, the step that compiles the world seed 0, the dry run seeds from 9,800,000, the rehearsals seeds from 9,900,000,
  and the made-up runs of the tests carry registered seed numbers without running anything. The code cannot prove
  this; it is my statement.

## Review before the run (Codex, gpt-6.3-astra, medium, 2027-01-01)

One full review of this text, the runner, and the two diffs against the test before this one (world and runner). No
high finding. The code was found to compute what is registered here: the reference, the four parts of test F, the
verdict rule and the twelve tests outside the verdict, the five differences in fuel in the right direction. No way
was found for a check to refuse a valid run, the new checks on following held fixed at 0.9 among them (the stated
bounds were found right or on the safe side). The two lines of counting in the world were found correct, with every
random draw and every other sum unchanged. No leak of registered outcomes was found, with the note that code cannot
prove that no registered seed was run before (my statement on that is now under "Seen before registering"). Three
medium findings and six low ones, all taken:

1. *The readings "the level", "the start" and "evolving" said more than the comparisons can carry*: a bar met in one
   arm and missed in another can be 18 runs against 17, and the evolved level near 0.9 was assumed. Each reading
   now also asks for the registered difference in fuel between its two arms, names what it leaves open, and takes
   the level of the trait from this batch.
2. *A failed part 4 was read as "few looks find a warmer fire"*; it only says that too few runs had helping and
   moves at the bar together. Reworded.
3. *"The hunt at home is needed for the result"* was too strong. Reworded to what the two counts say, with test 10.
4. *Low:* the size by which one deviating predator moves a mean (about, not at least, 5 parts in 100,000); the two
   tolerances for a run's summary are now stated as the code has them (0.000501 and 0.000000000001); "as likely as"
   became "nearly as likely as"; the control worlds are described with their exceptions (a random camp can be the
   helper's own or the mother's); "a matter of those seeds" became evidence of a favourable draw; a docstring of the
   verdict rule said "no verdict" where the code gives INVALID.

**Re-review of the fixes (Codex, gpt-6.3-astra, medium, 2027-01-01)**, limited to the changed lines. No high
finding; the three medium findings and the low ones were found resolved, and the tests named in the readings were
found to be the right ones. One new medium finding and two low ones, all taken and not reviewed again (they touch
no part of the verdict):

- *the condition on readings contradicted one of them*: "helping arises and stays in both arms" (with and without
  the hunt at home) is a statement of two counts and cannot wait for a difference in fuel. It is now exempt in so
  many words;
- *a slope within rounding of 0 had no numerical criterion*. It has one now, in the code as well: in tests 11 and 12
  and in the counts of runs, a slope counts as below 0 only below -0.000001, with the bound that gives that number.
  This changed the code of two tests outside the verdict after the first review; the tests, the recount check and
  both rehearsals were run again on the changed code;
- *"pure cost"* for helping with a random fire was too firm (the random camp can be the helper's own). Reworded.

## What it cannot show

- **Which of the three differences.** See "What differs" and "How the arms outside the verdict are read". No arm
  changes the differences among predators alone.
- **Following that evolves and following held fixed are different worlds.** In the fixed arms a defector cannot
  differ from a helper in following. Holding `move` fixed fixes the looks, not the moves.
- **Two fixed values, one rate of looking** (1 step in 75), one looking range.
- **Why a control is not lost**, if it is not: too slow a fall and another reason for helping are not told apart.
- **Helping and moving in the same place at the same time.** Part 4 counts the runs with both; within such a run it
  reads means over the second half.
- **Traits that travel together, timing, who is there to be counted**, as in the crowding check: the slopes compare
  predators of the same step and do not follow one predator.
- **One fuel cost, one size of world, one set of rules** for prey, warmth and places, as in every follow-up.
- **No level**, and nothing about PredPreyGrass itself: the camps, the fire, the rule for moving and the ground a
  mover keeps are the model's.

## Run (repo root)

```bash
systemd-run --user --unit=camp-fire-fixed-following --collect \
  /home/doesburg/Projects/EvolvedCooperation/ecological_models/camp_fire_fixed_following/run_all.sh
```
