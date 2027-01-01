# Camp fire, newcomers hunt at home: pre-registration

**Status: REGISTERED 2027-01-01, after the Codex reviews below and before any registered run.** Registered code:
hash `cf897bc0f6852972` (in [`registered_hash.txt`](registered_hash.txt); a stage refuses any other code). Approved by the
user on 2027-01-01 ("do the newcomers hunt at home test in the camp fire model"). Reopens the camp fire line (at its
hard stop since the crowding check of 2027-01-01) for this one test (PredPreyGrass CLAUDE.md section 3, point 8). One
attempt, hard stop after it.

**Duration and chance first.** About 2 CPU-hours, about 4 minutes on 30 workers. Chance that the test is **PASSED**
(with hunting on the own ground and moves to warmer camps, when a predator that moves keeps the hunting ground it
started on: helping arises and stays in at least 18 of 20 runs from each start, fuel is higher than where a mover's
hunt goes along, and predators still move at least as often as there): **about 13%**. Chance that a pass leads to a
design worth proposing for PredPreyGrass: about 5%, so below 1% for the chain, before any such design is tested. The
project's target is level 1 among predators in PredPreyGrass: helping that starts rare arises and lasts while
defectors keep arising. The chance of moving it is very low. The run is for the other half of the project's
question: to explain why helping was lost with hunting on the own ground. The crowding check found a pattern that
goes together with that loss and could not show a cause; this is the intervention it named as missing. A miss is
informative as well (see "What NOT PASSED would mean").

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma among predators in PredPreyGrass. This test
  gives no level. It serves the second half of the question every experiment is judged by: "does this help cooperation
  among predators emerge, or explain why it does not?"
- **How:** with hunting on the camp's own ground, helping stayed when nobody moved between camps and was lost when
  predators could move to warmer camps. The crowding check
  ([`../camp_fire_crowding_check/RESULTS.md`](../camp_fire_crowding_check/RESULTS.md)) found that, where helping was
  lost, predators with more fuel sat in fuller camps, that their hunt brought less and that they lost more in food
  than they got in warmth. It was a measurement: no arm changed the food a newcomer takes. Here one rule is changed
  by hand: a predator that moves keeps hunting on the ground it started on, so a move adds no hunter to the ground
  of the camp joined. If helping then arises and stays, the loss depends on that rule; if helping is lost all the
  same, a change of hunting ground on a move is not needed for the loss.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_food_at_home` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_crowding_check` (its world with the counting, its runner and its
  checks on the runs).

**Earlier work** (checked before building): no camp fire module takes apart where a predator warms itself and
where it hunts. The hunting range step ([`../camp_fire_hunting_range`](../camp_fire_hunting_range/README.md)) changed
how many grounds around its camp every predator hunts on; a mover's hunt still went along. The crowding check's
registration names this test as the one it could not be: "an arm in which a newcomer takes no food from the
residents would be the test of the cause; it changes a rule and is not part of this check".

## World

The world of the crowding check ([`../camp_fire_crowding_check/world.py`](../camp_fire_crowding_check/world.py)),
which is that of the random moves test with more counting: 144 camps, living prey on a ground per camp, PredPreyGrass
upkeep, birth threshold and child energy; a full fire saves 30% of upkeep and needs the fuel of 7 full helpers; a
camp has 14 places. Fuel costs 1.8976 times the warmth a helper gives itself, the level test's cost. Every predator
hunts on one ground only (the own ground), in every arm.

Energy, for scale: upkeep is 0.15 per step; a caught prey gives 5; the chance of a catch is 0.0013 times the prey on
the ground (none with less than one prey there); a predator gives birth when it holds 12, and the newborn starts
with 5; a full fire saves 0.045 per step (the ceiling); one full helper saves each member of its camp 0.0064 per step
and pays 0.0122 per step for its fuel.

**Moves to warmer camps** (the screen's following), as before. Every predator has a trait `move` between 0 and 1.
Each step, with chance 1/75 times its `move`, it looks at one camp drawn among the 49 within 3 camps of its own (its
own among them). It moves there if it is another camp, it would be warmer there than at home and that camp has
fewer than 14 members. Any gain in warmth will do, however small. `move` is 0 for everybody at the start and mutates
at birth as fuel does. In the arm without moves `move` stays 0.

**The new rule: a hunting ground of one's own.** Every predator has a ground: the camp on whose ground it hunts.
A setting of the world says what becomes of it ([`world.py`](world.py)):

- **the hunt goes along** (as in every camp fire world so far): the ground is the camp the predator is in. One that
  moves hunts in its new camp from its next turn on.
- **a mover keeps its ground** (the test arm, "newcomers hunt at home"): a predator keeps, for life, the ground of
  the camp it started in (a founder: its first camp; a newborn: the camp it starts in, whoever its mother is). A
  move changes where it warms itself, where its fuel burns, which place it takes and where its children start. It
  does not change where it hunts. The children a newcomer has in the camp it joined start there and hunt there.
- **a mover and its offspring keep its ground** (a second arm, outside the verdict): as above, and a child that
  starts in the camp of its mother takes its mother's ground. So the offspring that a newcomer has in the camp it
  joined hunt where she hunts, and theirs after them, as long as each starts in its mother's camp. A child that
  starts in another camp (one in ten by the rule for newborns, and every child that finds its mother's camp full)
  takes the ground of that camp.

**What the rule takes away, exactly:** the change of hunting ground on a move. A move adds no hunter to the ground
of the camp joined and takes none from the ground of the camp left. It does not take away every contest for food
between the members of one camp. Two predators that started on the same ground and moved to the same camp still
hunt the same prey; a predator that moves back to the camp of its ground hunts there as it did all along; and where
offspring keep the ground, relatives that live in several camps hunt on one ground, and one of them can move to the
camp of a ground it inherited.

A predator is a **guest** while its ground is not the camp it is in. Nothing else differs: warmth, fuel, its cost,
the 14 places, where newborns start and the rule for moving are as they were. A predator decides on a move by
warmth alone, as before; it takes no account of food. The rule draws no random number. With the hunt going along,
a run of this module's world has exactly the rows and the sums of the crowding check's world for the same settings
and seed, and where nobody moves the three settings give the same run (both tested).

**What the rule changes besides the food a newcomer takes** (stated now, because a pass has to be read against it):

1. **The camp left gets no relief.** Where the hunt goes along, a camp that a member leaves has one hunter less.
   Here one that leaves keeps hunting where it hunted (on the ground of the camp it leaves, unless it was a guest
   there already).
2. **A mover's ground no longer depends on where it goes.** Where the hunt goes along, a predator that moves to a
   fuller camp hunts on a ground with more hunters. Here its ground is the same wherever it warms itself. (Its food
   can still differ with where it goes, through what warmth does to who survives and gives birth on that ground.)
3. **A newcomer still takes a place.** A camp has 14 places. A guest holds one without hunting there, and a child
   that finds its mother's camp full starts in a camp near by, on that camp's ground. So the ground of a camp with
   guests can have fewer hunters than the ground of a camp with as many members and no guests: the rule can do more
   than undo what newcomers take. It can make a newcomer good for the food of the members it joins. Where only the
   mover keeps its ground, its children in the camp hunt there; where its offspring keep the ground too, they do
   not, so this is strongest in the second arm.
4. **The number of predators and how they are spread over the grounds** can change.
5. **Who shares a fire and who shares prey are no longer the same predators.** Where the hunt goes along, the
   members of a camp are the ones that hunt its ground. Here a helper's fire can save a guest energy, while what
   that guest then takes (it lives longer, it has more children) falls on another ground, perhaps among the guest's
   own relatives; and relatives of a helper that moved away keep hunting on its ground. So the rule changes how
   kinship, helping and the contest for food hang together, not only how many hunt where. Where offspring keep the
   ground, who hunts where is partly inherited. This is not measured here: the screen's measure of kinship among
   those that hunt the same ground takes a predator to hunt around its camp.

The rule is an intervention on the model, set by hand. A predator that warms itself in one camp and hunts, at no
cost, on the ground of another up to many camps away is not proposed as realistic.

## Runs

Eight arms. From each of two starts (nobody helps, fuel 0; everybody helps, fuel 1), 20 runs of 200,000 steps, a row
every 5,000 steps: 320 runs. Seeds: 6,800,000 + 1,000 x the arm's number (from 0) + 100 x the start + the run's
number. A run **died out** if fewer than two predators were left at some step; it then counts for nothing.

| Number | Arm | Moves | A mover's ground | World | In the verdict |
| --- | --- | --- | --- | --- | --- |
| 0 | no moves | none | (nobody moves) | own | yes, reference |
| 1 | moves, newcomers hunt where they live | to warmer camps | the hunt goes along | own | yes, reference |
| 2 | moves, newcomers hunt at home | to warmer camps | a mover keeps its ground | own | yes, test H |
| 3 | the same, random fire | to warmer camps | a mover keeps its ground | random fire | no |
| 4 | the same, random birth | to warmer camps | a mover keeps its ground | random birth | no |
| 5 | moves, newcomers and their offspring hunt at home | to warmer camps | a mover and its offspring keep it | own | no |
| 6 | the same, random fire | to warmer camps | a mover and its offspring keep it | random fire | no |
| 7 | the same, random birth | to warmer camps | a mover and its offspring keep it | random birth | no |

The worlds are the screen's: **own** (the fire warms the helper's camp; newborns start in the mother's camp, but
for one in ten that starts in a camp next to it); **random fire** (a helper keeps its own warmth; the warmth it would
give its camp goes to a random camp each step); **random birth** (newborns start in a random camp). Arms 0 and 1 are
the crowding check's first two arms with new seeds.

## What is counted

As in the crowding check, per predator-step (every predator that is there at the start of a step takes one turn in
it): the food it could expect from its hunt (the chance of a catch on its ground times the energy of a prey), the
energy it caught, the warmth the fire saved it, the members of its camp, births, deaths, and the predators that
moved into its camp during the step before less those that moved out, itself not counted (a predator that itself
moved in does not count its own arrival). New here:

- **hunters**: the predators whose ground is this predator's ground, at the start of its turn, itself included:
  the ones that hunt the same prey. Where the hunt goes along they are the members of its camp;
- **guest**: whether it is a guest at the start of its turn;
- **born a guest**: whether it is a guest that never moved itself (only where offspring keep the ground).

**Slopes on own fuel, within a step**, as there: how a measure changes per unit of a predator's own fuel trait among
predators that take a turn in the same step (the covariance of the measure with fuel within a step over the
variance of fuel within a step, each summed over the steps with the predators of the step as weight). The **food
slope** is that of the food to expect from the hunt, the **warmth slope** that of the warmth, **net** is food slope
+ warmth slope - the fuel's cost (0.0122 per step for a fuel trait of 1). A set of predator-steps gives slopes only
if it holds at least 1,000,000 predator-steps and the variance of fuel within a step, averaged over them, is at
least 0.000001; otherwise a slope has no value and a reading that needs it counts as not shown.

**States**, as there: a step counts for helping **rare** (mean fuel of all predators at its start at most 0.15),
**common** (at least 0.25) or **between**. The sums are kept apart per state over the whole run, and in a second
tally per state and class of camp (**warmer**: the warmth its fire gives per head is above the mean over all
predators at that moment, by more than 1e-12; else **colder**).

## Checks on the runs on file

The verdict stage first checks the runs, and stops without a verdict if any check fails:

- the runs on file are exactly the 320 registered ones, each once and with its own seed;
- a run that did not die out has all 40 rows and its fuel; one that died out has fewer; no run has a value after its
  last counted row;
- a run's summary agrees with its rows over time: fuel and moves (the means over the second half), the highest
  `move` and the most moves are those of the series on file (fuel and `move` over time are written rounded to three
  decimals, so within 0.0005);
- the two tallies of a run agree: in every state the eight sums of whole numbers that both hold (predator-steps,
  food caught, members, births, deaths, hunters, guests, born guests) are the same to the last digit; the three
  sums that are not whole (fuel, food to expect, warmth) agree to 1 part in 10 million of the sum (of 1 for a sum
  below 1); the moves are those that left and those that came; there are no more guests than predator-steps and no
  more born guests than guests; the members counted per camp are the predators that took a turn; the camps counted
  are 144 times a whole number of steps, and the predator-steps are at least 2 and at most 14 x 144 per step
  counted (a bound on the average over the steps of a state, not on every step). Over the states together the
  steps are the 200,000 of the run, or, for a run that died out, a step after its last row and no later than the
  row after it;
- **the world's own recount**: at every row the world counts the members of each camp and the hunters of each
  ground again from the predators that are there, and where the hunt goes along every predator's ground must be its
  camp. A run in which that recount found anything wrong is refused. The recount shows that the counts add up. It
  cannot show that every predator has the ground the rule gives it: a wrong ground with a matching count would
  pass. The tests of the rule on short runs are for that;
- where the hunt goes along nobody is a guest and the hunters on a predator's ground are the members of its camp
  (the sums and their products with fuel, exactly); where only the mover keeps its ground nobody is born a guest;
- with no moves the trait `move` is 0 throughout and nobody moves, arrives or is turned away;
- no camp had more than 14 members in any row.

**The margin for the three sums, and a rehearsal.** The registered verdict stage of the crowding check stopped at
this check: its margin of 1 part in a billion had been taken from short test runs, and two sums of the same numbers
added in another order differed by 1.12 parts in a billion in one run of full length. Here the margin is taken from
a bound: adding n numbers of one sign one by one, with 53 binary digits, is off by at most n u / (1 - n u) of their
sum (u = 2^-53); a run has at most 144 x 14 x 200,000 = 403.2 million predator-steps, which gives at most 9 parts in
100 million between two tallies; the margin is 1 part in 10 million. Sums of whole numbers get no margin. And before
registration the checks were run on runs of the registered length with seeds that are not registered (see "Seen
before registering").

## The registered tests

A run's fuel is the mean over its second half (rows 21 to 40), as before. Bars as before: helping is **kept** in a
run with fuel of at least 0.25 and **lost** with at most 0.15; a count needs 18 of 20 runs; **helping arises and
stays** in an arm if it is kept in at least 18 of 20 runs from each start (from nobody helping: it arises; from
everybody helping: it stays); **helping is lost** in an arm if it is lost in at least 18 of 20 runs from each
start. A **difference in fuel** between two arms counts if a one-sided Mann-Whitney test (normal approximation,
corrected for ties and continuity, at least 18 runs a side; with fewer the comparison is not made and counts as not
shown) gives p < 0.01 and the means differ by at least 0.10, from each start. **A run's moves** are the mean over
rows 21 to 40 of the moves per predator-step in each row; the **rate of moves from a start** is the mean of that
over the start's runs that did not die out.

**Reference** (the earlier results, in this batch):

1. without moves helping arises and stays;
2. with moves to warmer camps, where a mover's hunt goes along, helping is lost;
3. fuel is lower there than with no moves, from each start.

**Test H** (newcomers hunt at home), on the arm in which a mover keeps its ground, in the own world:

1. helping arises and stays;
2. fuel is higher than in the arm in which a mover's hunt goes along (the difference above, from each start);
3. predators still move: from each start, the rate of moves is above 0 and at least the rate of moves in the arm
   in which a mover's hunt goes along, from the same start.

**Three limits of part 3, stated now** (it is the part used in the travel cost test, with the same limits). The two
rates are not moves of the same kind: where helping is lost the camps are about equally cold and a move gains
little; where helping stays there is more to move for. They are means over the second half and over the runs of a
start, compared as they are, without a margin or a test of the difference. And a warm camp that stays full takes
no newcomer, so the rule itself can lower the rate without any predator being less willing to move; the trait
`move`, the share of camps that are full and the looks turned away are reported next to it.

## Verdict

- **INVALID** if the reference does not hold: the batch does not repeat what is to be explained.
- **PASSED** if the reference and all three parts of test H hold.
- **NOT PASSED** otherwise.

**What PASSED would and would not mean.** It would mean this, and no more: in this world, with hunting on the own
ground, helping arises and stays when a predator that moves keeps hunting on the ground it started on, while
predators move at least as often as in the arm of the same batch in which a mover's hunt goes along and helping is
lost. The two arms differ in one rule only, so the loss of helping in this world would be shown to depend on that
rule: on a mover's hunt going along. It would not show which of the things that rule changes does it. In particular:

- it would not show that the food newcomers take from helpers is the cause, apart from the other changes listed
  under "What the rule changes besides". The food slope and the hunters on the ground are reported for this (tests
  8 and 9 outside the verdict): if, where helping is rare, the food that goes with own fuel in the test arm is
  above what it is in this batch without any moves, or positive, that would fit a rule that does more than undo
  what newcomers take. It is a comparison of slopes and cannot show it;
- it would not show that helping holds for the reason it holds without moves. The screen's four checks on the test
  arm (outside the verdict) say whether helping is lost again when the fire's warmth goes to a random camp and when
  newborns start in a random camp;
- it gives no level and no design for PredPreyGrass: the rule is set by hand and is not proposed as realistic.

**What NOT PASSED would mean.** Only that helping did not arise and stay at the registered bars with the rule, or
that fuel was not higher, or that predators were not shown to move at least as often (a rate of 0, or a rate below
the other arm's, from at least one start). Which reading fits is taken from the tests outside the verdict and the
reported counts, and is given as a reading:

- *helping is lost in the test arm and in the offspring arm* (tests 3 and 7 outside the verdict hold): in this
  world helping is lost although a move does not change where a predator hunts (and, in the second arm, the
  offspring a newcomer has in the camp hunt where she hunts). A change of hunting ground on a move is then not
  needed for the loss, and the pattern of the crowding check goes together with the loss without deciding it. It
  would not show that no contest for food between newcomers and members matters (see "What the rule takes away,
  exactly"). What the rule leaves as it was (a newcomer takes a place and shares the warmth, whatever fuel it
  brings) is not tested here;
- *helping is lost in the test arm and back in the offspring arm*: a lead, not a cause. The offspring arm changes
  more (point 3 above: guests that hold places keep hunters off the ground), and it is outside the verdict;
- *in between* (fuel higher at the bars but helping not kept in 18 runs from each start, or kept from one start
  only): reported as that;
- *helping is back but part 3 fails* (parts 1 and 2 hold; test 1 outside the verdict): reported as that, with the
  rates. Fewer moves then stay a possible reason for the helping. The test would not show that they are the
  reason, nor that moves were rare.

## Tests outside the verdict (registered, reported, no effect on the verdict)

1. **Newcomers hunt at home: helping is back, whatever moving is left.** Parts 1 and 2 of test H.
2. **Newcomers hunt at home: the screen's four checks.** Helping arises (from nobody helping, kept in at least 18
   of 20 runs), is kept (from everybody helping, the same), and is lost, in at least 18 of 20 runs from each start,
   with a random fire and with random birth.
3. **Newcomers hunt at home: helping is lost** (in at least 18 of 20 runs from each start).
4. **Newcomers and their offspring hunt at home: test H** (its three parts, on that arm).
5. **The same arm: helping is back, whatever moving is left.**
6. **The same arm: the screen's four checks.**
7. **The same arm: helping is lost.**
8. **Newcomers hunt at home: five readings of the slopes where helping is rare**, for the 20 runs from nobody
   helping together (the sums of the runs that did not die out are added; the slope stays one within steps):
   - a. the food that goes with own fuel is higher than where a mover's hunt goes along: the food slope is above
     that arm's (less food lost with own fuel, or more gained);
   - b. food and warmth together rise with own fuel: food slope + warmth slope > 0;
   - c. helping pays in energy: net > 0;
   - d. those with more fuel sit in fuller camps with a higher balance of moves in over moves out: members slope
     > 0 and arrivals slope > 0 (fewer departures alone could give the second);
   - e. the hunters on their ground rise less with own fuel than the members of their camp: hunters slope < members
     slope.
9. **Newcomers and their offspring hunt at home: the same five readings.**

The readings use the runs from nobody helping only, as the crowding check did: from everybody helping, steps with
helping rare come, if at all, after a loss. They compare predators; they do not follow one predator. Reading a sets
two pooled slopes side by side without a test of the difference. Reading e compares two slopes, not the numbers of
hunters and members.

**Reported besides:** per arm the runs with helping kept and lost, fuel, the trait `move`, the rate of moves, the
looks turned away, the share of camps that are full, the number of predators and the earlier measures over the
second half; per arm, start and state the slopes for the runs together (also as multiples of the fuel's cost), the
members around a predator, the hunters on its ground and the shares of guests and born guests; for every run the
slopes where helping was rare; per arm and state the table of warmer against colder camps; the runs that died out.
The screen's measure of kinship among those that hunt the same ground (`r_c`) and its Hamilton terms take a
predator to hunt around its camp; they are written to file with every run and are not reported for the arms with
guests.

## Forecast (before any registered data; subjective)

| Outcome | Chance |
| --- | --- |
| Reference holds | 96% |
| Test H part 1: helping arises and stays | 15% |
| Test H part 2: fuel higher than where a mover's hunt goes along | 22% |
| Test H part 3: predators still move | 54% |
| **PASSED** | **13%** |
| Outside 1: helping is back, whatever moving is left | 15% |
| Outside 2: the screen's four checks on the test arm | 12% |
| Outside 3: helping is lost in the test arm | 62% |
| Outside 4: test H on the offspring arm | 28% |
| Outside 5: helping is back in the offspring arm | 30% |
| Outside 6: the four checks on the offspring arm | 24% |
| Outside 7: helping is lost in the offspring arm | 42% |
| Outside 8, test arm: a food slope higher / b food and warmth rise / c net > 0 / d fuller camps / e hunters rise less than members | 82% / 40% / 18% / 90% / 93% |
| Outside 9, offspring arm: a / b / c / d / e | 90% / 60% / 35% / 88% / 96% |
| No run dies out | 88% |

When this test was proposed the chance that helping comes back was given as about 25%, without bars, and the
chance of a design for PredPreyGrass after that as about 5%. The forecast here is lower for the test arm and rests
on a reckoning from the rules, made before any run with the rule was looked at:

- the crowding check's own figures: set against no moves, the warmth that goes with own fuel differed by more
  (1.66 to 1.76 costs lower) than the food did (0.67 to 0.77 costs lower), and helping was also lost in two settings
  where the food lost only about equalled the warmth;
- in the test arm a newcomer still takes a place and the warmth, and its children in the camp are residents that
  hunt there. With about 14 members giving birth at about 0.007 per step and a newcomer arriving about every 17
  steps while the camp has room, about six in ten freed places go to a child of a member and four in ten to a
  newcomer, so the ground of a helper's camp would hold about 9 hunters out of 14 members: fewer than where the
  hunt goes along (14), about as many as a warm camp without moves. The warmth a helper gets back would stay low,
  because, where helping is rare, most guests and their children bring little fuel;
- in the offspring arm the ground of a helper's camp is hunted only by those that started there or inherited that
  ground, wherever they now live, and not by newcomers or their offspring. So point 3 under "What the rule changes
  besides" can turn a newcomer into a gain in food for the helper and its kin. That is why its chance is put
  higher, and why it is outside the verdict.

Whether the runs agree is the question.

## Stops

One attempt, hard stop after it. The run takes minutes, so there is no halfway check. A stage that fails its checks
on the runs on file stops without a verdict; a stage starts once. Whatever the verdict, no further step follows
without the user.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

This is no new line and no new design: the camp fire model with one rule changed by hand, to test an explanation.
The entry checks apply to a design that would follow from it, not to this test. Checks that it touches: 2 (does the
ecology produce the benefit when helping is rare?) and 3 (does helping bring in more food, or move it?): here the
benefit is warmth and the question is whether the food that newcomers take is what takes it back.

## Seen before registering (disclosed)

- The results of every earlier camp fire module, the crowding check among them (its slopes, its table of warmer
  against colder camps and the measures per arm were read again for the forecast).
- From this module's own world, before registration: runs of 20 to 20,000 steps for the tests. They assert what the
  rule and the counting must give (a mover keeps its ground; the tallies agree; with the hunt going along the run
  is that of the crowding check). One set of figures was printed to set a test's thresholds: with the same fuel of
  0.2 for everybody, no evolution and random moves (chance 0.05 and 0.01 per step, 8,000 steps), per class of camp
  the food to expect, the prey on the ground, the members, the hunters and the share of guests, for the three
  settings of the rule. Three test runs let fuel and `move` evolve from everybody at fuel 0.5 for 20,000 steps
  with moves to warmer camps, one per setting of the rule; the tests assert only that predators moved, that the
  warmer camps gained members and that the slopes of arrivals and of members on own fuel were positive, and they
  passed. **That bears on one registered reading outside the verdict:** reading d (tests 8 and 9) asks for exactly
  these two signs. The three runs started from fuel 0.5, ran 20,000 steps and were not limited to the steps with
  helping rare, so they do not give that reading, but the forecast for it (90% and 88%) is informed by them. No
  fuel level, no kept or lost run and no slope of food or warmth of any run with evolving fuel and the new rule was
  printed or asserted.
- A rehearsal at full length, because of what happened in the crowding check: 32 runs of 200,000 steps (every arm,
  both starts, two runs each) with seeds from 9,800,000, not registered. A script of mine put each through the
  checks on a run and printed only: that none of the 32 was refused, that the two tallies differed by at most 1% of
  the margin (about 1 part in a billion), that a run took 20.5 CPU-seconds, and that none died out (the forecast
  that no registered run dies out is informed by that). A second script ran both stages on such runs in a folder
  of their own, with everything the verdict stage prints thrown away, and deleted the folder unread; it printed
  only that both stages ran to their end. After the review below changed the check of the tallies, the first
  script was run once more on the same 32 runs, with the same four figures printed.
- The dry run in the tests (32 runs of 2,000 steps, own seeds) writes a verdict that is not shown; the verdict stage
  was also run on made-up numbers.

## What it cannot show

- **Which part of the rule.** See "What the rule changes besides" and "What PASSED would and would not mean".
- **Nothing about the warmth.** No arm changes what a newcomer gets from the fire or the place it takes. If
  helping is lost with the rule, this test does not show what does it.
- **One version of the rule.** The ground is that of the camp a predator started in, for life. A ground that
  follows a mover after a time, or a cost for hunting away from camp, is not run.
- **Traits that travel together, timing, who is there to be counted**, as in the crowding check: the slopes compare
  predators of the same step and do not follow one predator.
- **One fuel cost, one size of world, one set of rules** for prey, warmth and places, as in every follow-up.
- **No level**, and nothing about PredPreyGrass itself: the camps, the fire, the rule for moving and the ground a
  mover keeps are the model's.

## Run (repo root)

```bash
systemd-run --user --unit=camp-fire-food-at-home --collect \
  /home/doesburg/Projects/EvolvedCooperation/ecological_models/camp_fire_food_at_home/run_all.sh
```

## Review before the run (Codex, gpt-6.3-astra, medium, 2027-01-01)

Given the diff of the world against the crowding check's world, the world, the judging part of the runner and this
registration. No fault was found in the world (the rule for the ground; the counts on birth, death, move and when
the arrays are packed; no random draw added, removed or moved) or in the tests, the readings and the verdict as
coded. Eight points, all handled before registration:

- **HIGH, a loss in both arms was read as more than the rule takes away.** The text said that a newcomer takes no
  food from the members it joins. The rule does not give that: two guests from one ground still hunt the same prey,
  a predator can move back to the camp of its ground, and where offspring keep the ground relatives in several camps
  share one. The registration now says what the rule takes away exactly (a move adds no hunter to the ground of the
  camp joined and takes none from the ground of the camp left), and a loss in both arms is read as: a change of
  hunting ground on a move is not needed for the loss.
- **MEDIUM, a change was missing** from "What the rule changes besides": who shares a fire and who shares prey are
  no longer the same predators, which changes how kinship, helping and the contest for food hang together. Added as
  point 5, with the note that it is not measured here.
- **MEDIUM, two things seen before registering bear on registered outcomes** outside the verdict: the three short
  evolving test runs give the two signs that reading d asks for, and none of the 32 rehearsal runs died out. Both
  are now said to inform their forecasts.
- **MEDIUM, the check of the tallies was weaker than written.** It added camps, steps and camp members over the
  states before comparing them, and asked of a run that died out only that it had no more camps than a full run.
  Now, in every state, the members counted per camp are the predators that took a turn, the camps are 144 times a
  whole number of steps and the predator-steps lie between 2 and 14 x 144 per step counted; and a run that died out
  must have stopped at a step that goes with its rows. The rehearsal was run again on the same 32 runs.
- **MEDIUM, a miss of part 3 is not always fewer moves** (a rate of 0, or a miss from one start only). Reworded.
- **LOW:** arrivals leave out the predator's own arrival (now said); the recount shows that counts add up, not that
  every predator has the right ground (now said); and six statements said more than the definitions give (the one
  that leaves need not have hunted in the camp it leaves; a mover's food can still differ through survival and
  births; newcomers can bring fuel; a food slope above that without moves fits, and does not show, a rule that
  does more; helping kept is not helping never rare; reading e compares slopes, not numbers).

## Second review, of the fixes (Codex, gpt-6.3-astra, medium, 2027-01-01)

Limited to the fixes. Five of the eight findings resolved; the new check of the tallies has no fault, and the
condition for a run that died out has no off-by-one error (stopping at step 1 or at step 5,000 gives no row, at
step 5,001 one row, at step 200,000 39 rows). Three findings were resolved in part, all in the wording, and were
fixed after this review without a third one:

- the reading of a loss in both arms still said that newcomers do not hunt on the ground of the camp they join (a
  predator that moves back does). It now says only: a change of hunting ground on a move is not needed for the
  loss;
- "helping that holds because predators hardly move" said more than a missed part 3 shows. Now: fewer moves stay a
  possible reason, not a shown one;
- the bound on predators per step is one on the average over the steps of a state; a higher food slope can be more
  food gained as well as less lost; a positive arrivals slope is a higher balance of moves in over moves out, which
  fewer departures alone could give; and "the resident line" in the forecast is now "those that started there or
  inherited that ground, wherever they now live". The names of readings a and d in the code follow.
