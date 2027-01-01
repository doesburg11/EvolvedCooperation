# Camp fire, warmth at home: pre-registration

**Status: REGISTERED 2027-01-01, before any registered run** (code hash `9342a11e74764cbf`, in
[`registered_hash.txt`](registered_hash.txt); the run refuses to start on other code). Approved by the user on
2027-01-01 ("do the warmth at home test in the camp fire model"). Reopens the camp fire line (at its hard stop since
the test with newcomers that hunt at home, 2027-01-01) for this one test (PredPreyGrass CLAUDE.md section 3, point
8). One attempt, hard stop after it.

**Duration and chance first.** About 2.2 CPU-hours, about 5 minutes on 30 workers. Chance that the test is **PASSED**
(with hunting on the own ground and moves to warmer camps, when a predator that moves keeps hunting on the ground it
started on and is warmed by its own fuel only: helping arises and stays in at least 18 of 20 runs from each start,
fuel from nobody helping is higher than with the hunt at home alone, and in at least 18 of 20 runs from each start
helping is kept while predators move at least as often as in the arm with moves and no new rule): **about 6%**. Chance that a pass leads to a design worth proposing for
PredPreyGrass: about 5%, so below 1% for the chain, before any such design is tested. The project's target is level 1
among predators in PredPreyGrass: helping that starts rare arises and lasts while defectors keep arising. The chance
of moving it is very low. The run is for the other half of the project's question: to explain why helping is lost
with hunting on the own ground. The chance of PASSED is low mostly because of its third part: the rule takes away
what a mover gains, so where it brings helping back it may also end the moves (see the forecast). Two arms outside
the verdict hold following fixed for that case. What a miss would and would not say is under "What NOT PASSED would
mean".

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma among predators in PredPreyGrass. This test
  gives no level. It serves the second half of the question every experiment is judged by: "does this help cooperation
  among predators emerge, or explain why it does not?"
- **How:** with hunting on the camp's own ground, helping stayed when nobody moved between camps and was lost when
  predators could move to warmer camps. The test before this one
  ([`../camp_fire_food_at_home/RESULTS.md`](../camp_fire_food_at_home/RESULTS.md)) let a newcomer keep hunting on the
  ground it started on: fuel was higher (0.20 from nobody helping and 0.44 from everybody helping, against 0.006), but
  helping was kept in 5 and 16 of 20 runs where 18 were needed. Where helping was rare, the warmth that goes with a
  predator's own fuel stayed about as low as where the hunt goes along (1.4 times the fuel's cost, against 3.1 with no
  moves), and no camp fire world had changed what a newcomer gets from the fire. Here that is changed by hand: the
  fire of a camp does not warm a predator that moved in; it is warmed by its own fuel only. If helping then arises
  and stays while predators still move, what is left of the loss depends on that rule. A miss says less. Only if
  helping is lost at the registered bars with the rule, in the test arm and in the arm in which a newcomer's
  offspring are not warmed either, would the fire's warming of newcomers be shown not to be needed for helping to be
  lost in this model; any other miss says neither.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_warmth_at_home` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_food_at_home` (its world with the ground a mover keeps and the
  counting, its runner and its checks on the runs).

**Earlier work** (checked before building): no camp fire module changes who the fire warms. The test with newcomers
that hunt at home says so under "What it cannot show": "Nothing about the warmth. No arm changes what a newcomer gets
from the fire". Two modules come near and do something else. The gate trial
([`../camp_fire_gate`](../camp_fire_gate/README.md)) let camps refuse or expel predators seen to bring too little
fuel, by an evolving strictness, with hunting on the 49 grounds around a camp: who may be in the camp, by what it
brings. The travel cost test ([`../camp_fire_travel_cost`](../camp_fire_travel_cost/README.md)) put a flat price in
energy on a move; a newcomer that paid it was warmed like any member.

## World

The world of the test with newcomers that hunt at home
([`../camp_fire_food_at_home/world.py`](../camp_fire_food_at_home/world.py)), which is that of the crowding check with
a hunting ground per predator: 144 camps, living prey on a ground per camp, PredPreyGrass upkeep, birth threshold and
child energy; a full fire saves 30% of upkeep and needs the fuel of 7 full helpers; a camp has 14 places. Fuel costs
1.8976 times the warmth a helper gives itself, the level test's cost. Every predator hunts on one ground only, in
every arm.

Energy, for scale: upkeep is 0.15 per step; a caught prey gives 5; the chance of a catch is 0.0013 times the prey on
the ground (none with less than one prey there); a predator gives birth when it holds 12, and the newborn starts
with 5; a full fire saves 0.045 per step (the ceiling); one full helper saves each predator that its fire warms
0.0064 per step and pays 0.0122 per step for its fuel.

**Moves to warmer camps** (the screen's following), as before. Every predator has a trait `move` between 0 and 1.
Each step, with chance 1/75 times its `move`, it looks at one camp drawn among the 49 within 3 camps of its own (its
own among them). It moves there if it is another camp, the fire there with its own fuel added would be warmer than
the fire of the camp it is in, and that camp has fewer than 14 members. Any difference will do, however small. `move`
is 0 for everybody at the start and mutates at birth as fuel does. In the arm without moves `move` stays 0.

**The hunting ground** (the rule of the test before this one), in two settings: **the hunt goes along** (the ground is
the camp the predator is in) or **a mover keeps its ground** (a predator keeps, for life, the ground of the camp it
started in; a newborn takes the ground of the camp it starts in, whoever its mother is).

**The new rule: a hearth of one's own.** Every predator has a hearth: the one camp whose fire warms it. In any other
camp it is warmed by its own fuel only: it is saved what one helper with its fuel gives one predator (0.0064 per step
for a fuel trait of 1), whatever burns in the fire of that camp. A setting of the world says what becomes of the
hearth ([`world.py`](world.py)):

- **the fire warms whoever is there** (as in every camp fire world so far): the hearth is the camp the predator is
  in.
- **a mover keeps its hearth** (the test arm): a predator keeps, for life, the hearth of the camp it started in (a
  founder: its first camp; a newborn: the camp it starts in, whoever its mother is). The fire of a camp it moves to
  does not warm it. If it moves back to the camp it started in, that fire warms it again. The children a newcomer has
  in the camp it joined start there and are warmed by that fire like any member.
- **a mover and its offspring keep its hearth** (an arm outside the verdict): as above, and a child that starts in
  the camp of its mother takes its mother's hearth. So the offspring that a newcomer has in the camp it joined are
  not warmed by that fire either, and theirs after them, as long as each starts in its mother's camp. A child that
  starts in another camp (one in ten by the rule for newborns, and every child that finds its mother's camp full)
  takes that camp as its hearth.

A predator is an **outsider** while its hearth is not the camp it is in (and a **guest**, as in the test before
this one, while its ground is not the camp it is in). In the test arm a mover keeps both, so the outsiders are the
guests.

**What the rule changes, exactly:** what warms a predator. Two things stay as they were, and both are choices:

- **Its fuel burns where it is.** The fuel of an outsider burns in the fire of the camp it is in and warms the
  members there, as before. Only what the outsider itself is saved changes.
- **It moves by the fires.** A predator decides on a move as before: by the fire of the camp it looks at, with its
  own fuel added, against the fire of the camp it is in, whether or not those fires warm it. So under the rule a
  predator can move to a warmer fire and be colder for it. Whether predators go on doing so is left to the trait
  `move`, which evolves as before. (A rule by which a predator moves only where it would itself be warmer would end
  all moves under the new rule: the first move away from the camp it started in never gains.)

Nothing else differs: fuel, its cost, the 14 places, where newborns start and the rule for the ground are as they
were. The rule draws no random number. With the fire warming whoever is there, a run of this module's world has
exactly the rows and the sums of the world of the test before this one for the same settings and seed, and where
nobody moves the settings of the hearth give the same run (both tested).

**What the rule changes besides the warmth a newcomer takes** (stated now, because a pass has to be read against it):

1. **A move now costs a member the others' share of the fire it had.** A member of a warm camp that moves to a
   warmer one keeps what its own fuel gives, loses what the fuel of the others in its camp gave it, and gets nothing
   from the fuel of the others in the new camp, for as long as it is away from the camp it started in (if it moves
   back, that fire warms it again). For a predator whose camp's fire gives it no more than its own fuel does, a move
   costs nothing and gains nothing. So the rule changes what following is worth, and through the trait `move` it
   can change how often predators move and which predators move. Where it ends the moves, the arm is the arm with
   no moves again, in which helping arose and stayed in every earlier test.
2. **The offspring a newcomer has in the camp are members** (in the test arm). They are warmed by the fire and, by
   the rule for the ground, hunt there. So the rule puts off the share that a newcomer's line takes of the fire by
   one birth; it does not end it. The arm in which offspring keep the hearth ends it for those that start in their
   mother's camp, and theirs after them as long as each does; a descendant that starts in another camp takes that
   camp as its hearth and is a member there.
3. **A newcomer that brings fuel gives and does not get.** Its fuel warms the members of the camp it joined; their
   fire does not warm it.
4. **A helper that leaves:** the camp it left, its relatives there among them, loses its fuel, and it loses what
   their fuel gave it (it keeps what its own gives).
5. **A newcomer still takes a place.** A camp has 14 places. An outsider holds one; a child that finds its mother's
   camp full starts in a camp near by.
6. **An outsider is saved no more than a member with the same fuel in the same camp**, and less wherever the fuel
   of the others there adds to what its own gives. So outsiders can die sooner and give birth later than members of
   the same camp: the number of predators, how long newcomers hold places and how many children they have there can
   all change.
7. **In the test arm the two rules fall on the same predators.** The outsiders are the guests, so within that arm
   the rule for warmth and the rule for the hunt cannot be told apart; the arm with the hunt at home alone and the
   arm with the rule for warmth alone do that across arms.
8. **What being an outsider costs depends on its own fuel.** An outsider misses what the fire of its camp would
   give it less what its own fuel gives. Next to the same fuel of others that is the others' share, whatever it
   brings itself, as long as the fire is below its ceiling. At the ceiling it misses less the more fuel it brings:
   its own fuel still counts in full for it, where for a member fuel beyond what brings the fire to its ceiling
   adds nothing to what the member is saved. And between
   fires that would give the same, the outsider that brings less misses more (all of it if it brings none). So the
   rule can change selection on fuel among those that moved, and the children they leave, apart from what newcomers
   take from the members.

The rule is an intervention on the model, set by hand. A fire that warms only those that started in its camp, and a
predator that follows fires that do not warm it, are not proposed as realistic.

**Following held fixed** (two arms outside the verdict). Every predator has `move` 1 from the start and the trait
does not mutate: each step, with chance 1/75, it looks, and it moves whenever the fire seen would be warmer and has
room. That fixes how often predators look, whatever a move brings them. It does not fix how often they move: where
no fire seen is warmer, or the camps seen are full, a look brings no move. So the moves are counted in these arms
too. These arms are for one reading: whether helping comes back under the new rule where predators keep looking
and, by the count, keep moving. They differ from the other arms in how following comes about, not only in the rule.
Helping and fuel are compared within the pair only. The rate of moves is set against that of the arm with moves and
no new rule, in which following evolves, as for every arm: a bar from another world of following.

## Runs

Ten arms. From each of two starts (nobody helps, fuel 0; everybody helps, fuel 1), 20 runs of 200,000 steps, a row
every 5,000 steps: 400 runs. Seeds: 6,900,000 + 1,000 x the arm's number (from 0) + 100 x the start + the run's
number. A run **died out** if fewer than two predators were left at some step; it then counts for nothing.

| Number | Arm | Following | A mover's ground | A mover's hearth | World | In the verdict |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | no moves | none | (nobody moves) | (nobody moves) | own | yes, reference |
| 1 | moves | evolves | the hunt goes along | the fire warms whoever is there | own | yes, reference |
| 2 | moves, newcomers hunt at home | evolves | a mover keeps it | the fire warms whoever is there | own | yes, reference |
| 3 | moves, newcomers hunt at home and are warmed by their own fuel only | evolves | a mover keeps it | a mover keeps it | own | yes, test W |
| 4 | the same, random fire | evolves | a mover keeps it | a mover keeps it | random fire | no |
| 5 | the same, random birth | evolves | a mover keeps it | a mover keeps it | random birth | no |
| 6 | moves, newcomers are warmed by their own fuel only | evolves | the hunt goes along | a mover keeps it | own | no |
| 7 | moves, newcomers hunt at home, they and their offspring are warmed by their own fuel only | evolves | a mover keeps it | a mover and its offspring keep it | own | no |
| 8 | following held fixed, newcomers hunt at home | fixed at 1 | a mover keeps it | the fire warms whoever is there | own | no |
| 9 | following held fixed, newcomers hunt at home and are warmed by their own fuel only | fixed at 1 | a mover keeps it | a mover keeps it | own | no |

The worlds are the screen's: **own** (the fire warms the helper's camp; newborns start in the mother's camp, but
for one in ten that starts in a camp next to it); **random fire** (a helper keeps its own warmth; the warmth it would
give its camp goes to a random camp each step; an outsider there is warmed by its own fuel only, a member also by
what lands in its camp); **random birth** (newborns start in a random camp, which is then their hearth). Arms 0, 1
and 2 are the first three arms of the test before this one, with new seeds.

Each arm with the new rule is **set against** the arm that differs from it in that rule only: arms 3 and 7 against
arm 2, arm 6 against arm 1, arm 9 against arm 8.

## What is counted

As in the test before this one, per predator-step (every predator that is there at the start of a step takes one
turn in it): the food it could expect from its hunt, the energy it caught, the warmth it was saved, the members of
its camp, births, deaths, the predators that moved into its camp during the step before less those that moved out
(itself not counted), the hunters on its ground, and whether it is a guest. New here:

- **fire**: the energy that the fire of its camp would save it if that fire warmed it (what a member there gets);
- **outsider**: whether it is an outsider at the start of its turn. Its warmth is then what its own fuel gives;
  otherwise its warmth is the fire;
- **born an outsider**: whether it is an outsider that never moved itself (only where offspring keep the hearth).

**Slopes on own fuel, within a step**, as there: how a measure changes per unit of a predator's own fuel trait among
predators that take a turn in the same step (the covariance of the measure with fuel within a step over the
variance of fuel within a step, each summed over the steps with the predators of the step as weight). The **food
slope** is that of the food to expect from the hunt, the **warmth slope** that of the warmth a predator was saved,
the **fire slope** that of what the fire of its camp would save it, **net** is food slope + warmth slope - the
fuel's cost (0.0122 per step for a fuel trait of 1). A set of predator-steps gives slopes only if it holds at least
1,000,000 predator-steps and the variance of fuel within a step, averaged over them, is at least 0.000001; otherwise
a slope has no value and a reading that needs it counts as not shown.

**States**, as there: a step counts for helping **rare** (mean fuel of all predators at its start at most 0.15),
**common** (at least 0.25) or **between**. The sums are kept apart per state over the whole run, and in a second
tally per state and class of camp (**warmer**: what the fire of the camp gives, up to the ceiling, is above the mean
of that over all predators at that moment, by more than 1e-12; else **colder**. The classes go by the camps' fires,
not by what each predator is saved; with a random fire they go by what lands in the camp, without the own warmth
that a member there keeps besides).

## Checks on the runs on file

The verdict stage first checks the runs, and stops without a verdict if any check fails:

- the runs on file are exactly the 400 registered ones, each once and with its own seed;
- a run that did not die out has all 40 rows and its fuel; one that died out has fewer; no run has a value after its
  last counted row;
- a run's summary agrees with its rows over time: fuel and moves (the means over the second half), the highest and
  the lowest `move` of a row and the most moves are those of the series on file (fuel and `move` over time are
  written rounded to three decimals, so within 0.0005);
- the two tallies of a run agree: in every state the ten sums of whole numbers that both hold (predator-steps, food
  caught, members, births, deaths, hunters, guests, born guests, outsiders, born outsiders) are the same to the last
  digit; the four sums that are not whole (fuel, food to expect, warmth, fire) agree to 1 part in 10 million of the
  sum (of 1 for a sum below 1); the ten sums of whole numbers and the moves are whole numbers; the moves are those
  that left and those that came; there are no more guests or
  outsiders than predator-steps, no more born guests than guests and no more born outsiders than outsiders; the
  spread of fuel (the squares of fuel about the mean of the step, summed over the steps) is not below 0 and not
  above the sum of the squares of fuel, to 1 part in 10 million of that sum (of 1 for a sum below 1); the
  members counted per camp are the predators that took a turn; the camps counted are 144 times a whole number of
  steps, and the predator-steps are at least 2 and at most 14 x 144 per step counted (a bound on the average over
  the steps of a state, not on every step). Over the states together the steps are the 200,000 of the run, or, for a
  run that died out, a step after its last row and no later than the row after it;
- **the world's own recount**: at every row the world counts the members of each camp and the hunters of each
  ground again from the predators that are there; where the hunt goes along every predator's ground must be its
  camp; where the fire warms whoever is there every predator's hearth must be its camp; and where a mover keeps
  both, every predator's ground must be its hearth. A run in which that recount found anything wrong is refused.
  The recount shows that the counts add up and that these three hold at the rows. It cannot show that every
  predator has the hearth the rule gives it, nor that an outsider was saved what the rule says. The tests of the
  rule on short runs are for that;
- guests and outsiders are those the arm allows, in every state (the sums, and how each goes with fuel within a
  step as the world sums it, exactly):
  where the hunt goes along nobody is a guest and the hunters on a predator's ground are the members of its camp; no
  arm has born guests; where the fire warms whoever is there nobody is an outsider and the warmth is the fire; where
  only the mover keeps its hearth nobody is born an outsider; where a mover keeps both, the outsiders are the
  guests; and in every arm the sum of the warmth is at most the sum of the fires (what a fire would give a predator
  always holds what its own fuel gives: its fuel burns in that fire, or, with a random fire, it keeps its own warmth
  next to what lands in its camp. So nobody is saved more than a member in its place would be);
- with no moves the trait `move` is 0 throughout and nobody moves, arrives, is turned away, is a guest or is an
  outsider; where following is held fixed `move` is 1 throughout: the highest and the lowest mean of a row, as
  computed before rounding, and every row on file;
- no camp had more than 14 members in any row.

**The margin for the four sums, and a rehearsal.** As in the test before this one, the margin is taken from a bound:
adding n numbers of one sign one by one, with 53 binary digits, is off by at most n u / (1 - n u) of their sum
(u = 2^-53); a run has at most 144 x 14 x 200,000 = 403.2 million predator-steps, which gives at most 9 parts in 100
million between two tallies; the margin is 1 part in 10 million. Sums of whole numbers get no margin. The spread
of fuel has its own bound: the spread of a step is a difference of two sums over at most 2,016 predators and can come
out a little below 0 where fuel hardly varies, and a state adds at most 200,000 of them; to first order that is
off by (3 x 2,016 + 200,000) u, about 2 parts in 100 billion of the sum of the squares of fuel, and with every
rounding counted (also that of the sum of squares it is set against) by less than 1 part in 10 billion, against a
margin of 1 part in 10 million. And before
registration the checks were run on runs of the registered length with seeds that are not registered (see "Seen
before registering").

## The registered tests

A run's fuel is the mean over its second half (rows 21 to 40), as before. Bars as before: helping is **kept** in a
run with fuel of at least 0.25 and **lost** with at most 0.15; a count needs 18 of 20 runs; **helping arises and
stays** in an arm if it is kept in at least 18 of 20 runs from each start (from nobody helping: it arises; from
everybody helping: it stays); **helping is lost** in an arm if it is lost in at least 18 of 20 runs from each
start. A **difference in fuel** between two arms from one start counts if a one-sided Mann-Whitney test (normal
approximation, corrected for ties and continuity, at least 18 runs a side; with fewer the comparison is not made and
counts as not shown) gives p < 0.01 and the means differ by at least 0.10. **A run's moves** are the mean over rows
21 to 40 of the moves per predator-step in each row; the **rate of moves from a start** is the mean of that over the
start's runs that did not die out; the **rate of moves in the runs with helping kept** (reported, in no test) is
the mean of that over the start's runs in which helping was kept (none of them died out: a run that died out counts
for nothing).

**Reference** (the earlier results, in this batch):

1. without moves helping arises and stays;
2. with moves to warmer camps and no new rule, helping is lost;
3. fuel is lower there than with no moves (the difference above, from each start);
4. where newcomers only hunt at home, helping does not arise and stay: it is kept in fewer than 18 of 20 runs from
   at least one start.

Part 4 is what this test sets out to explain. If the hunt at home alone met the bar in this batch, the earlier miss
would not repeat and the rule for warmth would have nothing left to bring back.

**Test W** (warmth at home), on the arm in which a mover keeps its ground and its hearth, in the own world:

1. helping arises and stays;
2. from nobody helping, fuel is higher than in the arm in which newcomers only hunt at home (the difference above,
   from that start);
3. predators still move where helping is kept: from each start, in at least 18 of 20 runs helping is kept and the
   run's moves are above 0 and at least the rate of moves (over all its runs) in the arm with moves and no new rule,
   from the same start.

Part 3 counts runs, as part 1 does, so that a pass shows helping and moving in the same runs. With a rate over all
runs of a start, helping could be kept in 18 runs in which nobody moves any more while two runs without helping
carry the rate; with a mean over the runs with helping kept, two of those could carry it. Part 3 cannot hold
without part 1; the two are kept apart so that the report says which failed. (Part 3 was changed twice before
registration, after the review and after the re-review; see "Review before the run".)

**Why part 2 reads one start.** From everybody helping the bar could hardly be met: in the test before this one the
arm with the hunt at home had fuel 0.44 from that start and the arm with no moves 0.52, so a difference of 0.10
would ask for more fuel than without any moves. From nobody helping the hunt at home alone had fuel 0.20 and helping
kept in 5 of 20 runs; that is where the rule has something to add. The difference from everybody helping is
reported outside the verdict (test 3 there).

**Four limits of part 3, stated now** (the two tests before this one used the same bar with a rate over all runs of
a start; the first three limits are theirs).
The moves of a run with helping kept and the bar are not moves of the same kind: where helping is lost the camps
are about equally cold and few looks find a warmer fire; where helping stays many do. A run's moves are set against
the bar as they are, without a margin or a test of the difference. The bar is the rate of the arm in which
helping is lost, which is low (0.49 and 0.48 per 1,000 predator-steps in the test before this one, against 2.24 and
2.12 where newcomers hunt at home): meeting it does not show that predators move as often as where newcomers only
hunt at home (test 4 outside the verdict asks that, with the rate over all runs). And a run's moves and a run's fuel
are both means over its second half: within a run with helping kept, the moves and the helping can still fall in
different stretches of time or in different camps. The rate over all runs, the rate in the runs with helping kept,
the trait `move`, the share of camps that are full and the looks turned away are reported next to it.

## Verdict

- **INVALID** if the reference does not hold: the batch does not repeat what is to be explained.
- **PASSED** if the reference and all three parts of test W hold.
- **NOT PASSED** otherwise.

**What PASSED would and would not mean.** It would mean this, and no more: in this world, with hunting on the own
ground and newcomers that hunt at home, helping arises and stays when the fire of a camp does not warm a predator
that moved in: in at least 18 of 20 runs from each start helping is kept while predators move at least as often as
in the arm of the same batch in which helping is lost; and
from nobody helping fuel is higher than in the arm of the same batch without the rule for warmth, in which helping
does not arise and stay. Those two arms differ in one rule only, so what was left of the loss of helping there would
be shown to depend on that rule: on the fire warming a newcomer. It would not show which of the things that rule
changes does it. In particular:

- it would not show that the warmth newcomers take is the cause, apart from the other changes listed under "What
  the rule changes besides": above all that a move costs a member the others' share of its own fire, which can change who
  moves and how often while 18 runs still have moves at the bar of part 3;
- it would not show that the rule for warmth is enough without the hunt at home. The arm with the rule for warmth
  alone (tests 5 and 6 outside the verdict) is for that;
- it would not show that helping holds for the reason it holds without moves. The screen's four checks on the test
  arm (outside the verdict) say whether helping is lost again when the fire's warmth goes to a random camp and when
  newborns start in a random camp;
- it gives no level and no design for PredPreyGrass: both rules are set by hand and are not proposed as realistic.

**What NOT PASSED would mean.** Only that at least one part of test W was not shown: helping did not arise and
stay at the registered bars with the rule; or fuel from nobody helping was not shown to be higher than with the hunt
at home alone (means less than 0.10 apart, or a test that does not reach p < 0.01); or helping was not kept
together with moves at the bar (above 0 and at least the rate of the arm with moves) in at least 18 of 20 runs from
each start. A miss does not by itself show that helping was
lost or that the rule did nothing: helping can be back with fewer moves, fuel can be up by less than the bar, and a
count can miss 18 by one run. Which reading fits is taken from the tests outside the verdict and the reported
counts, and is given as a reading:

- *helping is back but part 3 fails* (parts 1 and 2 hold): reported as that, with the rates and the trait `move`.
  Fewer moves then stay a possible reason for the helping: the rule takes away what a mover gains and can end the
  moves, and without moves helping arises and stays. The test would not show that fewer moves are the reason. The
  arms with following held fixed are then looked at (tests 9 to 11 outside the verdict): if there helping arises and
  stays with the rule and not without it, in runs in which the moves counted meet the bar (part 3 of test 10),
  helping came back while predators kept moving, under a habit set by hand; that is a lead, outside the
  verdict, and not shown for following that evolves;
- *helping does not arise and stay in the test arm, and does in the arm in which offspring keep the hearth* (test 7
  outside the verdict, part 1): a lead, not a cause. It would fit the share that a newcomer's offspring take of the
  fire being part of the loss; that arm changes more than that (a line that came by a move is not warmed by the
  fire of the camp it lives in as long as each child starts in its mother's camp, so it can die out there), and it
  is outside the verdict;
- *helping is lost in both* (lost in at least 18 of 20 runs from each start in the test arm and in the arm in which
  offspring keep the hearth; tests 2 and 8 outside the verdict): in this model helping is then lost although the
  fire warms neither newcomers nor the offspring they have in their mother's camp. Under these two rules, set by
  hand, the fire's warming of newcomers and of those offspring is then not needed for helping to be lost. It would
  not show that helping is lost there in the same way as without the rules, which change more than the warmth (see
  "What the rule changes besides"). What the rules leave as they were (a newcomer takes a place; its offspring in
  the camp hunt there; a child that starts in another camp is a member there) is not tested here;
- *anything else* (helping kept from one start only, or in fewer than 18 runs without being lost in 18, in either
  arm): reported as in between, with the counts and with part 2 (whether fuel from nobody helping is higher than
  with the hunt at home alone). It says neither that the rule brings helping back nor that a newcomer's share of the
  fire is not needed for the loss.

## Tests outside the verdict (registered, reported, no effect on the verdict)

On the test arm:

1. **The screen's four checks.** Helping arises (from nobody helping, kept in at least 18 of 20 runs), is kept (from
   everybody helping, the same), and is lost, in at least 18 of 20 runs from each start, with a random fire and with
   random birth.
2. **Helping is lost** (in at least 18 of 20 runs from each start).
3. **Fuel from everybody helping is higher than where newcomers only hunt at home** (the difference above, from
   that start).
4. **Predators move at least as often as where newcomers only hunt at home**: from each start the rate of moves
   (over all runs of the start) is above 0 and at least that arm's rate from the same start.

On the arm with the rule for warmth alone (the hunt goes along; set against the arm with moves and no new rule):

5. **Test W on that arm** (its three parts; part 2 against the arm with moves).
6. **Helping is lost.**

On the arm in which a newcomer's offspring in the camp are not warmed either (set against the hunt at home alone):

7. **Test W on that arm.**
8. **Helping is lost.**

On the two arms with following held fixed:

9. **Where newcomers only hunt at home, helping does not arise and stay** (kept in fewer than 18 of 20 runs from at
   least one start): what the pair needs for the rule to have something to bring back.
10. **Test W on the arm with the rule** (part 2 against the fixed arm with the hunt at home alone; part 3, its
    runs with helping kept and moves at the bar, against the rate of the arm with moves and no new rule, in which
    following evolves).
11. **Helping is lost** in the arm with the rule.

12 to 15. **Five readings of the slopes where helping is rare**, for the 20 runs from nobody helping together (the
sums of the runs that did not die out are added; the slope stays one within steps), on the test arm (12), the arm
with the rule for warmth alone (13), the arm in which offspring are not warmed either (14) and the fixed arm with
the rule (15):

- a. the warmth that goes with own fuel is higher than in the arm without the rule for warmth: the warmth slope is
  above that of the arm it is set against;
- b. food and warmth together rise with own fuel: food slope + warmth slope > 0;
- c. helping pays in energy: net > 0;
- d. those warmed by their own fuel only have less fuel: the slope of being an outsider on own fuel is below 0;
- e. the warmth that goes with own fuel is above what the fires would give: the warmth slope is above the fire
  slope.

The readings use the runs from nobody helping only, as before: from everybody helping, steps with helping rare
come, if at all, after a loss. They compare predators; they do not follow one predator. Reading a sets two pooled
slopes side by side without a test of the difference. Readings a and e hold in part by the rule itself: an outsider
with more fuel is saved more (its own fuel is all that warms it), and between fires that would give the same, an
outsider misses more the less fuel it brings (point 8 under "What the rule changes besides"). They say whether the slopes moved as the rule would make them move, not why helping did or did not
come back.

**Reported besides:** per arm the runs with helping kept and lost, fuel, the trait `move`, the rate of moves over
all runs and in the runs with helping kept, the runs with helping kept and moves at the bar, the looks turned away, the share of camps that are full, the number of predators and the earlier measures over the
second half; per arm, start and state the slopes for the runs together (also as multiples of the fuel's cost), the
members around a predator, the hunters on its ground, the shares of guests, of outsiders and of born outsiders, the
warmth per predator-step, what the fires would give, and what an outsider misses per outsider-step; for every run
the slopes where helping was rare; per arm and state the table of warmer against colder camps; the runs that died
out. Two of the earlier measures keep their old meaning and are not what a predator gets under the rule: the gain
in warmth per move is the difference between the two fires, and the share of looks that find a warmer camp goes by
the fires. The screen's measure of kinship among those that hunt the same ground (`r_c`) and its Hamilton terms take
a predator to hunt around its camp and to be warmed by its fire; they are written to file with every run and are not
reported for the arms with guests or outsiders.

## Forecast (before any registered data; subjective)

| Outcome | Chance |
| --- | --- |
| Reference holds (parts 1 to 3: 96%; part 4: 97%) | 93% |
| Test W part 1: helping arises and stays | 30% |
| Test W part 2: fuel from nobody helping higher than with the hunt at home alone | 45% |
| Test W part 3: predators still move where helping is kept (it needs part 1) | 8% |
| **PASSED** | **6%** |
| Outside 1: the screen's four checks on the test arm | 10% |
| Outside 2: helping is lost in the test arm | 3% |
| Outside 3: fuel from everybody helping higher than with the hunt at home alone | 4% |
| Outside 4: predators move at least as often as with the hunt at home alone | 12% |
| Outside 5: test W on the arm with the rule for warmth alone (part 1: 7%; part 2: 20%; part 3: 2%) | 2% |
| Outside 6: helping is lost in that arm | 50% |
| Outside 7: test W on the arm in which offspring are not warmed either (part 1: 55%; part 2: 60%; part 3: 14%) | 13% |
| Outside 8: helping is lost in that arm | 3% |
| Outside 9: following held fixed, the hunt at home alone misses the bar | 92% |
| Outside 10: test W on the fixed arm with the rule (part 1: 15%; part 2: 30%; part 3: 14%) | 12% |
| Outside 11: helping is lost in that arm | 15% |
| Outside 12, test arm: a warmth slope higher / b food and warmth rise / c net > 0 / d outsiders have less fuel / e warmth above the fires | 75% / 75% / 45% / 75% / 80% |
| Outside 13, the rule for warmth alone: a / b / c / d / e | 75% / 30% / 10% / 70% / 75% |
| Outside 14, offspring not warmed either: a / b / c / d / e | 88% / 80% / 55% / 75% / 85% |
| Outside 15, following held fixed: a / b / c / d / e | 75% / 70% / 35% / 60% / 70% |
| No run dies out | 88% |

When this test was proposed the chance that it passes was given as about 35%, without bars and without a condition
on moving, and the chance of a design for PredPreyGrass after that as about 5%. The forecast here is lower and rests
on a reckoning from the rules, made before any run with evolving fuel and the new rule was looked at:

- **part 1.** In the test arm a newcomer from a camp without a fire loses nothing by moving to a warm camp and is
  not warmed there, but the children it has there are members. At about one child per remaining life that puts
  perhaps half as many free members into a warm camp per move as where the newcomer itself is warmed and breeds
  faster. The hunt at home alone kept helping in 5 and 16 of 20 runs; half the inflow should raise that, and 18 of
  20 from nobody helping is a high bar;
- **part 3.** For a member of a warm camp a move to a warmer fire costs up to 0.045 energy per step for as long as
  it stays away, so where helping is common I expect the trait `move` to be selected against and kept up mostly by
  mutation (1 in 100 births, half of those a new value drawn between 0 and 1); a predator that has moved once loses
  nothing more by moving on, which works the other way. If helping arises and stays I expect `move` well
  below 0.2 and moves near or below the bar (0.49 per 1,000 predator-steps in the test before this one). Part 3
  asks for helping kept and moves at the bar in 18 of 20 runs from each start, so it holds only where part 1 does
  (30%), and then in about one case in four: about 8%. So a pass needs helping and moving in the same runs, which
  is why its chance is low: 93% x 30% x about 92% (part 2 given part 1) x about 25%, about 6%. Part 3 was changed
  twice before registration, and the forecast with it. For the rate over all runs of a start it was 60% by itself
  (predators in cold camps go on moving) and about 30% given parts 1 and 2, with PASSED at 8%; for the rate over the
  runs with helping kept 35% by itself, PASSED 8%; for the count of runs, which asks that the moves are spread over the runs with helping kept (a mean
  does not), as given here. The third parts of tests 5, 7 and 10 outside the verdict were revised the same way (from 70%, 35% and 97%
  at first);
- **the arm with the rule for warmth alone.** Newcomers still hunt on the ground of the camp they join. The travel
  cost test found that a price on a move did not bring helping back there;
- **the arm in which offspring are not warmed either.** A line that came by a move is never warmed by the fire of
  the camp it lives in, so newcomers and their offspring there breed no faster than in a camp without a fire, while
  members do. I expect that to keep them a minority; a move gains nobody anything, so I expect following to drift
  or fall;
- **following held fixed.** With `move` at 1, by a rough count about four in ten members of a warm camp would leave
  for a warmer fire at some point in their lives and be warmed by their own fuel only while away, so the rule takes
  warmth from the relatives of helpers as well as from free riders. In runs with helping kept there the fires
  differ, so I expect many looks to end in a move (part 3 about 93% given part 1).

Whether the runs agree is the question.

## Stops

One attempt, hard stop after it. The run takes minutes, so there is no halfway check. A stage that fails its checks
on the runs on file stops without a verdict; a stage starts once. Whatever the verdict, no further step follows
without the user.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

This is no new line and no new design: the camp fire model with one rule changed by hand, to test an explanation.
The entry checks apply to a design that would follow from it, not to this test. Checks that it touches: 2 (does the
ecology produce the benefit when helping is rare?), 4 (can the protection act before a cheater has reproduced?) and
9 (does refusing a cheater pay the refuser?): here the fire refuses every newcomer, whatever fuel it brings, at no
cost to anybody that refuses, which is why a pass would give no design.

## Seen before registering (disclosed)

- The results of every earlier camp fire module, the test with newcomers that hunt at home among them (its counts,
  rates of moves, slopes and the look outside its registration were read again for the forecast and for the choice
  to read part 2 from nobody helping only).
- From this module's own world, before registration: runs of 20 to 20,000 steps for the tests. They assert what the
  rule and the counting must give (an outsider is saved what its own fuel gives; the moves are the same with and
  without the rule while nobody is born or dies; the tallies agree; with the fire warming whoever is there the run
  is that of the world before). Four thresholds in these tests were set too high at first; the failures printed the
  number of moves in two runs of 20 and 30 steps without evolution (4,044 and 177), and the first rows of one run of
  3,000 steps **without** the new rule (following from 1, fuel from 0.5: `move` fell to 0.84, fuel stayed near 0.50).
  Three test runs let fuel evolve from everybody at fuel 0.5 for 20,000 steps with following held at 1 (no new rule;
  a mover keeps ground and hearth; offspring keep the hearth too); the tests assert only that predators moved, that
  the warmer camps gained members and that the slopes of arrivals and of members on own fuel were positive, and they
  passed. No registered test or reading asks for these signs. No fuel level, no kept or lost run, no rate of moves
  and no slope of food, warmth or fire of any run with evolving fuel and the new rule was printed or asserted.
- A rehearsal at full length: 40 runs of 200,000 steps (every arm, both starts, two runs each) with seeds from
  9,900,000, not registered. A script of mine put each through the checks on a run and printed only: that none of
  the 40 was refused, that the two tallies differed by at most 1.6% of the margin, that a run took about 20
  CPU-seconds, and that none died out (the forecast that no registered run dies out is informed by that). A second
  script ran both stages on such runs in a folder of their own, with everything the verdict stage prints thrown
  away, and deleted the folder unread; it printed only that both stages ran to their end. Both were run twice, with
  the same seeds and the same print-out: before the review, and again after the checks were changed for it (the
  spread of fuel, the whole numbers, the lowest `move`), with the same outcome.
- The dry run in the tests (40 runs of 2,000 steps, own seeds) writes a verdict that is not shown; the verdict stage
  was also run on made-up numbers, and a recount script of mine (no code of the module) was checked against it on
  seven made-up cases.

## Review before the run (Codex, gpt-6.3-astra, medium, 2027-01-01)

One full review of the world, the runner, the two diffs against the test before this one and the draft of this
text. No high finding. No fault found in the world (the rule for warmth, the hearth at birth and after a move, the
packing, the random draws, the counting, the world's own recount), in the verdict code, or in the exact check that
nobody is saved more than its fire would give; reading part 2 from nobody helping only was judged defensible; no
leak of registered outcomes was found. Five medium findings and a list of low ones, all taken:

1. *A check that was not in this text could refuse a valid run* (the spread of fuel not below -0.000001): a step's
   spread is a difference of two sums and can come out below 0 where fuel hardly varies. The check now has a margin
   that comes from a bound, and is registered under "Checks on the runs on file".
2. *Part 1 counts runs while part 3 averaged the moves over all runs of a start*, so a pass would not have shown
   helping and moving in the same runs. Part 3 was changed to the rate over the runs with helping kept, and after
   the re-review (below) to a count of runs. This changes a registered test before registration: no registered run
   existed, and no run with the new rule and evolving fuel had been looked at. The forecast was revised with it
   (see the forecast).
3. *The opening and "What NOT PASSED would mean" said more than a miss can show.* Reworded: the statement that the
   fire's warming of newcomers is not needed is kept for one outcome only (helping lost at the bars in the test arm
   and in the arm in which offspring are not warmed either); anything else says neither.
4. *The arms with following held fixed are not "compared with each other only"* (part 3 of test 10 reads the arm
   with moves), and `move` at 1 fixes the looks, not the moves. Reworded; the reading of those arms now asks for the
   moves counted.
5. *A change that was missing from the list*: what being an outsider costs depends on its own fuel. Added as point
   8. My wording differs from the reviewer's, who put it as "low-fuel outsiders lose more": next to the same fuel of
   others an outsider misses the same whatever it brings, below the ceiling; the dependence is at the ceiling and
   between fires that would give the same.
6. *Low:* statements of mechanism that were too firm (a mover keeps its own warmth; a return to the hearth brings
   the fire back; an outsider is not always saved less; a descendant that starts elsewhere gets a new hearth;
   selection against following is a forecast) were softened; the class of a camp under a random fire and the reason
   why nobody is saved more than its fire would give there were corrected; "products with fuel" became "how each
   goes with fuel within a step"; following held fixed is now also checked on the lowest `move` as computed, not
   only on the rounded rows; the sums of whole numbers are checked to be whole; the runner's opening text no longer
   says more than reference part 4. One point was left as it is and is a limit of the checks: the rows on file are
   checked for missing values and against the run's summary, not one by one for values that no run could give.

**Re-review of the fixes (Codex, gpt-6.3-astra, medium, 2027-01-01).** No high finding. The statement about what
a miss shows, the text on the arms with following held fixed and the new checks (whole numbers, the lowest `move`,
the spread of fuel) were found in order; no way was found for a check to refuse a valid run. One medium finding:
with a mean over the runs with helping kept, the moves could still sit in a few of those runs (two of 18 moving a
lot, 16 not at all). **Part 3 was therefore made a count of runs**: helping kept and moves at the bar in the same
run, in at least 18 of 20 from each start. Two low findings, both taken: the bound for the spread of fuel was a
first-order estimate (now stated as that, with the fuller bound), and point 8 was loose about the ceiling (a
member's fuel can be needed to reach it; reworded).

**Last check of part 3 as a count (Codex, gpt-6.3-astra, medium, 2027-01-01).** Made because the registered test
changed once more. No high or medium finding: the code was found to do what part 3 says, also for tests 5, 7 and 10
outside the verdict, and the forecast to add up. Two sentences still written for a rate were corrected (under "What
PASSED would and would not mean" and in the forecast: a count is not stricter than a mean in every case; it asks
that the moves are spread over the runs).

## What it cannot show

- **Which part of the rule.** See "What the rule changes besides" and "What PASSED would and would not mean".
- **The cause of the loss where the hunt goes along.** The test arm has both rules. Its comparison is with the hunt
  at home alone; the arm with the rule for warmth alone is outside the verdict.
- **One version of the rule.** The hearth is that of the camp a predator started in, for life; an outsider's fuel
  burns in the fire of the camp it is in; predators move by the fires. A fire that warms a newcomer after a time, or
  by the fuel it brings, or a predator that moves by what it would itself be saved, is not run.
- **Following that evolves and following held fixed are different worlds.** Helping and fuel of the fixed arms
  are compared within the pair only; their moves are set against the arm with moves, in which following evolves.
  Holding `move` at 1 fixes the looks, not the moves.
- **Helping and moving in the same place at the same time.** Part 3 counts the runs with both; within such a run it
  reads means over the second half.
- **Traits that travel together, timing, who is there to be counted**, as in the crowding check: the slopes compare
  predators of the same step and do not follow one predator.
- **One fuel cost, one size of world, one set of rules** for prey, warmth and places, as in every follow-up.
- **No level**, and nothing about PredPreyGrass itself: the camps, the fire, the rule for moving, the ground and the
  hearth a mover keeps are the model's.

## Run (repo root)

```bash
systemd-run --user --unit=camp-fire-warmth-at-home --collect \
  /home/doesburg/Projects/EvolvedCooperation/ecological_models/camp_fire_warmth_at_home/run_all.sh
```
