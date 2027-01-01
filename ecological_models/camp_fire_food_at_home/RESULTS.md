# Camp fire, newcomers hunt at home: results

## The registered test (2027-01-01): NOT PASSED

**Verdict: NOT PASSED.** The reference held. Of the three parts of test H, two held and one did not: with a mover
keeping the hunting ground it started on, fuel was higher than where a mover's hunt goes along (part 2) and
predators still moved (part 3), but helping did not arise and stay at the registered bars (part 1: kept in 5 of 20
runs from nobody helping and in 16 of 20 from everybody helping; 18 were needed from each start).

**What was found, in short.** With hunting on the camp's own ground and moves to warmer camps, helping was lost again
where a mover's hunt goes along (fuel 0.006, 20 of 20 runs lost from each start). With the one rule changed, so that
a move no longer changes where a predator hunts, mean fuel was 0.20 from nobody helping and 0.44 from everybody
helping, and helping was lost in 13 and in 3 of 20 runs. That is the outcome the registration calls **in between**:
fuel higher at the bars, helping not kept in 18 runs from each start. In a second arm, outside the verdict, the
offspring that a newcomer has in the camp it joined keep her ground as well; there helping arose and stayed in 20 of
20 runs from each start (fuel 0.58). With the fire's warmth going to a random camp both arms met the registered bar
for helping lost (20 of 20 runs from each start). With newborns starting in a random camp helping was kept in 1 of
80 runs, but the count of lost runs missed its bar in both arms (17 and 16, and 18 and 14, of 20; 18 needed from
each start), so the screen's four checks hold in neither. No framework level is claimed. Hard stop: one attempt, no
retuning.

Registration: [PREREG.md](PREREG.md), code and text at `fae716d` (09:54:12), code hash `cf897bc0f6852972`. Run
2027-01-01, 09:54:19 to 09:58:57 (the 320 runs took 4.0 minutes on 30 workers, 1.94 CPU-hours; forecast about 2), one
attempt. The 138 tests passed first. Predators died out in none of the 320 runs, and the world's own recount of the
members per camp and the hunters per ground, made at every row of every run, found no fault. The verdict stage's
checks of the runs on file refused none. Command (repo root): `ecological_models/camp_fire_food_at_home/run_all.sh`
(Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2). Raw output: `data/evolve.jsonl`; verdict and tables:
`data/judge.json`; log: `data/run.log`. A recount from `data/evolve.jsonl` by a separate script, written before the
run and using none of the module's code, agrees with `data/judge.json` on the verdict, on every part of the
reference and of test H, on the runs kept and lost per arm and start and on every test outside the verdict. It shows
that the two reckonings agree on the runs on file, not that the runs are right.

**The arms.** Every run has hunting on the camp's own ground, 14 places per camp and the fuel cost of 1.90. Eight
arms, from each of two starts (nobody helps, everybody helps) 20 runs of 200,000 steps:

- **no moves**; **moves, newcomers hunt where they live** (the screen's following: a predator with the evolving
  trait `move` looks at a camp near by now and then and moves there if it would be warmer there and the camp has
  room; its hunt goes along). These two are the reference.
- **moves, newcomers hunt at home** (the test arm): the same moves, but a predator keeps for life the ground of the
  camp it started in. A move adds no hunter to the ground of the camp joined and takes none from the ground of the
  camp left. The children a newcomer has in the camp it joined start there and hunt there.
- **moves, newcomers and their offspring hunt at home** (outside the verdict): as the test arm, and a child that
  starts in its mother's camp takes her ground.
- For each of the last two, the screen's two controls, outside the verdict: **random fire** (the warmth a helper
  would give its camp goes to a random camp) and **random birth** (newborns start in a random camp).

A predator is a **guest** while its ground is not the camp it is in. A run's fuel is the mean fuel trait over its
second half (0 = no help, 1 = full; mutation alone would give about 0.5). Helping is **kept** in a run with fuel of
at least 0.25 and **lost** with at most 0.15; a count needs 18 of 20 runs.

### Reference: held

| Part | From nobody helping | From everybody helping | Holds |
| --- | --- | --- | --- |
| 1 Without moves helping arises and stays | kept 20 of 20 (fuel 0.518) | kept 20 of 20 (fuel 0.518) | yes |
| 2 With moves, where a mover's hunt goes along, helping is lost | lost 20 of 20 (fuel 0.006) | lost 20 of 20 (fuel 0.006) | yes |
| 3 Fuel lower there than with no moves | gap 0.51, p 3.4e-8 | gap 0.51, p 3.4e-8 | yes |

The batch repeats what was to be explained (no moves 0.52 and moves to warmer camps 0.006 in the crowding check).

### Test H, newcomers hunt at home: part 1 missed

| Part | Bar | From nobody helping | From everybody helping | Holds |
| --- | --- | --- | --- | --- |
| 1 Helping arises and stays | kept in at least 18 of 20 runs | kept 5, lost 13, between 2 | kept 16, lost 3, between 1 | **no** |
| 2 Fuel higher than where a mover's hunt goes along | p < 0.01 and means at least 0.10 apart | 0.199 against 0.006 (gap 0.19, p 3.4e-8) | 0.443 against 0.006 (gap 0.44, p 3.4e-8) | yes |
| 3 Predators still move | rate above 0 and at least the other arm's | 2.24 against 0.49 moves per 1,000 predator-steps | 2.12 against 0.48 | yes |

In part 2 every run of the test arm has more fuel than every run of the other arm from the same start (the lowest
0.044 against the highest 0.008). Part 3 holds with room: with the rule predators moved four to five times as often,
the trait `move` was higher (0.89 and 0.90 against 0.65 and 0.64), more looks at a warmer camp were turned away
because the camp was full (1.43 against 0.07 per 1,000 predator-steps) and more camps were full (20% against 2%).
The three registered limits of part 3 stand: the two rates are not moves of the same kind (where helping is lost the
camps are about equally cold); they are compared as they are, without a margin or a test of the difference; and a
warm camp that stays full takes no newcomer, so a rate of moves does not say how willing predators were to move.

### By the registered reading

The registration gave four readings for a NOT PASSED. The one that applies is the third, **in between**: "fuel
higher at the bars but helping not kept in 18 runs from each start". It is reported as that:

- **What the intervention shows.** The two arms differ in one rule, set by hand, in the same batch. In this model,
  with moves to warmer camps on the own ground, changing whether a mover keeps its hunting ground raised the mean
  fuel of the second half of the runs from 0.006 to 0.199 (from nobody helping) and to 0.443 (from everybody
  helping), by the registered comparison from each start. The test arm met neither the registered bar for helping
  lost (lost in 13 and in 3 of 20 runs, against 20 and 20 where the hunt goes along) nor the bar for helping that
  arises and stays. Only the fuel was compared by a registered test; the counts of lost runs are set side by side.
- **What it does not show.** That a mover's hunt going along is the whole of the loss: with the rule changed helping
  did not arise and stay at the bars, and it was lost in 16 of the 40 runs although no move changed a hunting
  ground there. Nor which of the things the rule changes raised the fuel. Besides the food a newcomer takes, the
  rule changes the relief a camp gets when a member leaves, the tie between where a mover goes and its own food,
  what a newcomer's place in the camp does to the hunters on the ground, the number of predators and how they are
  spread over the grounds, and who shares a fire against who shares prey (the five points under "What the rule
  changes besides the food a newcomer takes" in the registration).
- The first registered reading ("helping is lost in the test arm and in the offspring arm") does not apply: tests
  3 and 7 outside the verdict do not hold. The second names the offspring arm "a lead, not a cause"; that caution
  holds here too (below). The fourth ("helping is back but part 3 fails") does not apply.

## Tests outside the verdict (registered, no effect on the verdict)

| Test | Outcome |
| --- | --- |
| 1 Newcomers hunt at home: helping is back, whatever moving is left | no (kept 5 and 16) |
| 2 The same arm: the screen's four checks | no: arises no (5), kept no (16), lost with a random fire yes (20 and 20), lost with random birth no (17 and 16) |
| 3 The same arm: helping is lost | no (lost 13 and 3) |
| 4 Newcomers and their offspring hunt at home: test H | **yes**: kept 20 and 20; fuel 0.584 and 0.576 against 0.006 (p 3.4e-8); 1.41 and 1.41 moves per 1,000 predator-steps against 0.49 and 0.48 |
| 5 The same arm: helping is back, whatever moving is left | yes |
| 6 The same arm: the screen's four checks | no: arises yes, kept yes, lost with a random fire yes (20 and 20), lost with random birth no (18 and 14) |
| 7 The same arm: helping is lost | no (lost 0 and 0) |
| 8 Newcomers hunt at home, slopes where helping is rare: a / b / c / d / e | yes / yes / no / yes / yes |
| 9 Newcomers and their offspring hunt at home, the same: a / b / c / d / e | yes / yes / yes / yes / yes |

The readings of tests 8 and 9: a, the food that goes with own fuel is higher than where a mover's hunt goes along;
b, food and warmth together rise with own fuel; c, helping pays in energy (net above 0); d, those with more fuel sit
in fuller camps with a higher balance of moves in over moves out; e, the hunters on their ground rise less with own
fuel than the members of their camp. These are the registration's names. Each is an association between predators of
the same step, not what one predator gains by bringing more fuel; "helping pays in energy" stands for a net slope
above 0.

**The controls.** With a random fire both arms met the registered bar for helping lost: 20 of 20 runs from each
start (fuel 0.065 and 0.083). With random birth no run of the test arm kept helping and one of 40 did in the
offspring arm (fuel 0.115 and 0.126 for the two arms; in the own world 21 of 40 and 40 of 40 runs kept it). But
several runs ended between the bars: the runs not counted as lost have fuel between 0.15 and 0.19 in the test arm (7
runs) and between 0.15 and 0.29 in the offspring arm (8 runs). So neither arm passes all four checks. The missed bar
is no sign that where newborns start matters little: fuel was far lower with random birth in both arms. Whether
helping in these arms has the reasons it has without moves is not settled by these controls.

**The offspring arm is a lead, not a cause.** It is outside the verdict and it changes more than the test arm: by
the rule, a guest's offspring that start in her camp take her ground, so they hold places in the camp without
hunting on its ground either. That can lower the number of hunters on the ground of a camp with guests, set against
a camp with as many members and no guests. The registration says of this that the rule "can do more than undo what
newcomers take. It can make a newcomer good for the food of the members it joins", and that this is strongest in
the second arm. The slopes below are in line with that (where helping is common in the offspring arm, food rises
with own fuel and the hunters on the ground fall with it). They do not show how much it adds to the outcome.

## Reported measures (registered, not part of the verdict)

**Per arm, both starts together, second half of the runs.**

| Arm | Kept (0 and 1) | Lost (0 and 1) | Fuel (0 and 1) | `move` | Moves per 1,000 predator-steps | Looks turned away per 1,000 | Camps full | Predators | Kinship among camp members | Predator-steps with helping rare, whole run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no moves | 20 and 20 | 0 and 0 | 0.518 and 0.518 | 0 | 0 | 0 | 10% | 1,319 | 0.42 | 1.3% |
| moves, newcomers hunt where they live | 0 and 0 | 20 and 20 | 0.006 and 0.006 | 0.64 | 0.48 | 0.07 | 2% | 1,002 | 0.58 | 96.3% |
| moves, newcomers hunt at home | 5 and 16 | 13 and 3 | 0.199 and 0.443 | 0.90 | 2.18 | 1.43 | 20% | 1,262 | 0.15 | 39.1% |
| - random fire | 0 and 0 | 20 and 20 | 0.065 and 0.064 | 0.92 | 5.43 | 0.21 | 4% | 1,081 | 0.18 | 93.3% |
| - random birth | 0 and 0 | 17 and 16 | 0.111 and 0.118 | 0.75 | 3.48 | 0.64 | 8% | 1,168 | 0.00 | 78.0% |
| moves, newcomers and their offspring hunt at home | 20 and 20 | 0 and 0 | 0.584 and 0.576 | 0.70 | 1.41 | 1.03 | 29% | 1,425 | 0.12 | 0.8% |
| - random fire | 0 and 0 | 20 and 20 | 0.081 and 0.084 | 0.23 | 1.35 | 0.08 | 6% | 1,083 | 0.34 | 91.0% |
| - random birth | 0 and 1 | 18 and 14 | 0.114 and 0.138 | 0.77 | 3.53 | 0.70 | 8% | 1,178 | 0.00 | 73.8% |

The kinship here is among the members of a camp. The screen's measure of kinship among those that hunt the same
ground takes a predator to hunt around its camp and is not reported for the arms with guests, as registered. In the
offspring arm fuel (0.58) and the number of predators (1,425) are above those without any moves (0.52; 1,319); no
registered test compares them.

**How to read the slopes.** For every predator in every step the world notes its fuel trait, the food its hunt can
be expected to bring, the warmth it gets and the other measures. A slope says how much more of something goes with
one unit more of own fuel, among predators that take a turn in the same step. The slopes of food and warmth are in
units of the fuel's cost: +1 means that one unit more of fuel goes with as much energy per step as that fuel costs
(0.0122). "Food" is the energy a predator can expect from its hunt; "net" is food plus warmth less the fuel's cost
of 1. "Rare" are the steps in which the mean fuel of the population was at most 0.15, "common" those with at least
0.25. The slopes compare predators; they do not follow one predator. The runs of a start are added up, so a run that
spends longer in a state counts for more, and the many predator-steps are not so many separate trials: the same
predators, camps and runs come back step after step.

**Slopes where helping is rare** (the runs of a start together; the readings of tests 8 and 9 use the runs from
nobody helping).

| Arm | Start | Predator-steps (million) | Food | Warmth | Net | Members of its camp | Hunters on its ground | Share of guests | Moved in, per 1,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no moves | 0 | 141 | -1.97 | +3.05 | +0.09 | +2.04 | +2.04 | 0 | 0 |
| moves, newcomers hunt where they live | 0 | 4,003 | -2.67 | +1.45 | -2.23 | +3.65 | +3.65 | 0 | +61.3 |
| | 1 | 3,770 | -2.72 | +1.38 | -2.34 | +3.72 | +3.72 | 0 | +63.6 |
| moves, newcomers hunt at home | 0 | 3,116 | -0.61 | +1.40 | -0.21 | +3.47 | +0.66 | 19% | +43.1 |
| | 1 | 742 | -0.59 | +1.38 | -0.21 | +3.59 | +0.63 | 21% | +45.8 |
| - random fire | 0 | 4,279 | +0.08 | +0.53 | -0.39 | -0.04 | -0.06 | 36% | +0.2 |
| - random birth | 0 | 3,906 | +0.09 | +0.63 | -0.28 | +2.15 | -0.12 | 26% | +47.8 |
| moves, newcomers and their offspring hunt at home | 0 | 85 | -0.94 | +2.33 | +0.39 | +2.77 | +1.02 | 6% | +9.3 |
| - random fire | 0 | 4,225 | +0.20 | +0.53 | -0.28 | -0.07 | -0.19 | 32% | +0.3 |
| - random birth | 0 | 3,838 | +0.09 | +0.63 | -0.28 | +2.14 | -0.13 | 27% | +47.7 |

The columns from "Members" on are slopes too, except the share of guests, which is the share of predator-steps
spent as a guest. Without moves and in the offspring arm there are no steps with helping rare in the runs from
everybody helping; in the test arm such steps come, from that start, after a fall (7 of the 20 runs have them).

What the slopes show where helping is rare, as comparisons of slopes without a test of a difference:

1. **Food.** In the test arm one unit more of own fuel goes with 0.61 and 0.59 costs less food to expect, against
   2.67 and 2.72 where a mover's hunt goes along and 1.97 without any moves. So the food slope is not only back to
   what it is without moves: it is above it. The registration named this beforehand as what would fit "a rule that
   does more than undo what newcomers take", and said that the comparison cannot show it. The slopes of the members
   of the camp are close to those where the hunt goes along (3.5 and 3.6 against 3.7); the slopes of the hunters on
   the ground are far smaller (0.66 and 0.63).
2. **Warmth.** The rule leaves the sharing of warmth as it was: a newcomer still takes a place at the fire, whatever
   fuel it brings. The warmth slopes in the test arm (1.40 and 1.38 costs) are close to those where a mover's hunt
   goes along (1.45 and 1.38) and less than half of the one without moves (3.05).
3. **Net.** Food and warmth together come to 0.79 costs in the test arm, so the net slope is -0.21 from both starts;
   it is negative in every one of the 20 runs from nobody helping (-0.31 to -0.16). More own fuel went with a lower
   balance of energy in these steps. Where a mover's hunt goes along the net is -2.2 and -2.3. In the offspring arm
   it is +0.39 (positive in 20 of 20 runs), on the steps there are: 85 million predator-steps, 1.5% of that
   start's.
4. **Set against no moves**, the test arm's food slope is 1.36 and 1.37 costs higher and its warmth slope 1.65 and
   1.67 costs lower, so the warmth outweighs the food in the net. This repeats a limit of the crowding check (the
   warmth differed by more than the food). Why the warmth slope is lower was not tested here either; warmth shared
   with newcomers that bring little fuel is a reading that fits, not a finding.

These comparisons are of different moments. Helping is rare in 96.3% of the predator-steps where the hunt goes
along, in 39.1% in the test arm, in 1.3% without moves and in 0.8% in the offspring arm (both starts together). The
rule itself changes which steps count as rare, so the slopes set side by side come from different parts of the
runs, with different histories.

**The other two states** (in fuel's costs). Where helping is common the net is about zero in the three arms that
reach it often: +0.03 and -0.02 without moves, -0.01 and -0.03 in the test arm, +0.03 and +0.00 in the offspring
arm. In the offspring arm food then rises with own fuel (+0.36 and +0.35; warmth +0.67 and +0.65), the hunters on
the ground fall with it (-0.48 and -0.47) and so does being a guest (-0.49 and -0.47); 28 to 29% of the
predator-steps are spent as a guest and 12% by predators that were born as one. In the test arm food is about level
there (-0.12 and -0.06) and warmth +1.10 and +1.03. In between (mean fuel from 0.15 to 0.25) the net in the test arm
is -0.08 and -0.10. The full table per arm, start and state is in `data/judge.json` ("slopes, runs pooled").

**Warmer against colder camps where helping is rare** (runs of both starts pooled; a camp is "warmer" in a step if
its warmth is above the mean warmth that predators get in that step; energy per predator-step; the balance is the
food to expect less the upkeep, plus warmth, less the fuel's cost).

| Arm | Camps | Share of predator-steps | Members per camp | Members around a predator | Hunters on its ground | Guests | Prey on the ground | Food to expect | Warmth | Fuel trait | Balance | Births per 1,000 | Deaths per 1,000 | Moved in, net, per camp per 1,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no moves | colder | 80% | 7.0 | 8.4 | 8.4 | 0 | 25.2 | 0.149 | 0.0004 | 0.008 | -0.0005 | 8.41 | 8.38 | 0 |
| | warmer | 20% | 9.0 | 9.9 | 9.9 | 0 | 21.8 | 0.133 | 0.0180 | 0.292 | -0.0027 | 7.50 | 7.62 | 0 |
| moves, newcomers hunt where they live | colder | 90% | 6.7 | 8.2 | 8.2 | 0 | 25.7 | 0.151 | 0.0000 | 0.0003 | +0.0013 | 8.57 | 8.29 | -3.0 |
| | warmer | 10% | 10.1 | 10.9 | 10.9 | 0 | 20.8 | 0.129 | 0.0049 | 0.072 | -0.0170 | 6.83 | 9.35 | +40.3 |
| moves, newcomers hunt at home | colder | 69% | 6.3 | 8.5 | 8.5 | 14% | 25.0 | 0.148 | 0.0008 | 0.013 | -0.0016 | 8.19 | 8.46 | -7.9 |
| | warmer | 31% | 11.8 | 12.4 | 9.1 | 32% | 21.9 | 0.141 | 0.0128 | 0.160 | +0.0017 | 8.30 | 7.73 | +33.0 |
| moves, newcomers and their offspring hunt at home | colder | 79% | 6.9 | 8.5 | 8.5 | 3% | 24.9 | 0.148 | 0.0005 | 0.010 | -0.0017 | 8.32 | 8.42 | -0.8 |
| | warmer | 21% | 10.1 | 11.0 | 9.5 | 16% | 22.2 | 0.138 | 0.0157 | 0.224 | +0.0007 | 7.98 | 7.47 | +4.5 |

With the rule the warmer camps are fuller than where the hunt goes along (11.8 members per camp against 10.1). A
predator in one of them has on average 12.4 members in its camp and 9.1 hunters on its own ground; these are not the
same predators (a guest hunts elsewhere, and a hunter on a ground can live elsewhere). The food to expect there is
0.007 below that in colder camps, against 0.022 where the hunt goes along. The balance is higher in the warmer
camps in both arms with the rule, and lower there in the two arms without it.

## A look outside the registration (after the verdict)

Made after the verdict was read, on the rows of the runs on file (the mean fuel of each of the 40 rows of 5,000
steps). Nothing here is a registered test and no bar is applied to it.

- **The runs of the test arm.** From everybody helping, 16 runs have fuel 0.51 to 0.55 and 4 have 0.05 to 0.17. From
  nobody helping, 4 runs have 0.47 to 0.54, one 0.28, two 0.21 and 0.245, and 13 have 0.04 to 0.15. So there is a
  cluster of runs with high fuel and a spread of lower ones, with some in between from nobody helping. The means of
  0.44 and 0.20 are means over these, not a level at which runs sit.
- **Higher in each quarter from nobody helping.** The mean fuel of that start over the four quarters of the run was
  0.06, 0.13, 0.18 and 0.22, and 14 of the 20 runs had more fuel in rows 31 to 40 than in rows 21 to 30. From everybody
  helping it was 0.38, 0.43, 0.44 and 0.45. Whether either start had come near a lasting spread of levels is not
  known.
- **Falls and rises both occur.** From nobody helping, 9 of the 20 runs reached a row of 0.40 or more, and 3 of
  those later had a row of 0.15 or less. From everybody helping, 7 of the 20 runs had a row of 0.15 or less, and 4
  of those later a row of 0.40 or more again (one of them then fell a second time).
- In the offspring arm every run reached 0.25 by row 2 and no run had a row of 0.15 or less afterwards.

So in the test arm some runs crossed both lines within a run. A run's fuel is a mean over its second half: a run
counted as kept can hold stretches with little helping, and one counted as lost can have had much helping earlier.
Another length of run could change the counts of runs kept in either direction. What a longer run gives, and
whether the two starts would end alike, was not run; the length was registered, and this is one attempt.

## Prediction against outcome

| Forecast | Chance | Outcome |
| --- | --- | --- |
| Reference holds | 96% | held |
| Test H part 1: helping arises and stays | 15% | no (kept 5 and 16) |
| Test H part 2: fuel higher than where a mover's hunt goes along | 22% | yes (*) |
| Test H part 3: predators still move | 54% | yes |
| **PASSED** | **13%** | NOT PASSED |
| Outside 1: helping is back, whatever moving is left | 15% | no |
| Outside 2: the screen's four checks on the test arm | 12% | no |
| Outside 3: helping is lost in the test arm | 62% | no (*) (lost 13 and 3) |
| Outside 4: test H on the offspring arm | 28% | yes (*) |
| Outside 5: helping is back in the offspring arm | 30% | yes (*) |
| Outside 6: the four checks on the offspring arm | 24% | no |
| Outside 7: helping is lost in the offspring arm | 42% | no |
| Outside 8, test arm: a / b / c / d / e | 82 / 40 / 18 / 90 / 93% | yes / yes (*) / no / yes / yes |
| Outside 9, offspring arm: a / b / c / d / e | 90 / 60 / 35 / 88 / 96% | yes / yes / yes (*) / yes / yes |
| No run dies out | 88% | none died out |

NOT PASSED was the more likely outcome and it occurred. Six outcomes, marked (*), fell on the side I held less
likely (forecast below 50% and it happened, or above 50% and it did not). All six point the same way: more fuel, or
a better balance of energy with own fuel, than I expected. I held it more likely than not that helping would be
lost in the test arm all the same (62%) and gave the rule a 22% chance of raising fuel at the bars. Several of the
six share runs or bars (tests 4 and 5 outside the verdict above all), so they are not independent, and one batch
does not show whether the estimates are well set. For the tally of estimates this batch adds: a verdict on the
likelier side, and six related outcomes on the less likely side, all towards more helping than forecast.

When the test was proposed the chance that helping comes back was put at about 25%, without bars, and the chance of
a design for PredPreyGrass after that at about 5%. The test arm missed the registered bar for helping; the offspring
arm, forecast apart, met it. The one does not stand in for the other. No design for PredPreyGrass follows (see
Decision).

The reckoning behind the forecast said that the ground of a helper's camp would hold about 9 hunters out of 14
members, and that the warmth a helper gets back would stay low. The low warmth slope (1.40, close to the 1.45 where
the hunt goes along) agrees with the second in kind; the reckoning gave no figure for it. For the first, the runs
give 9.1 hunters on the ground of a predator that sits in a warmer camp, which has 12.4 members on average. That is
near the figure, but it is not the same count: a predator's ground need not be that of its camp. So the reckoning
was not tested as it stood. The forecast that came out of it gave higher fuel at the bars a 22% chance.

## What this does not show

- **Which part of the rule.** The rule changes several things at once (see "By the registered reading"). An
  intervention that changes several things isolates none of them. The test shows that the level of fuel depends on
  the rule as a whole, in this model.
- **That the food newcomers take is the cause of the loss.** The food slope in the test arm is above the one without
  any moves, as it would be under a rule that does more than undo what newcomers take; the comparison cannot show
  that. And with the rule helping still did not arise and stay at the bars.
- **That no contest for food is left.** The rule takes away the change of hunting ground on a move, not every
  contest between newcomers and members: two predators that started on one ground and moved to the same camp hunt
  the same prey, and one that moves back to the camp of its ground hunts there as it did all along.
- **What the warmth does.** The test arm leaves the sharing of warmth as it was. Whether warmth shared with
  newcomers is why helping did not come back at the bars was not tested.
- **Why the offspring arm differs.** It is outside the verdict and changes more than the test arm. That a guest's
  offspring in the camp take her ground is the rule; whether that is why fuel is higher there was not tested. The
  rule could also change kinship among those that hunt the same ground; that was not measured.
- **That helping holds for the reasons it holds for without moves.** With random birth the count of lost runs
  missed its bar in both arms.
- **Lasting, or an end state.** A run's fuel is a mean over its second half. It shows neither that helping held
  without a break in a run counted as kept, nor where the runs end: from nobody helping the mean fuel of the test arm
  was higher in the last quarter of the run than in the one before.
- **Willingness to move.** The rates of moves are compared as they are, without a margin; they are not moves of the
  same kind, and full camps can hold the rate down (part 3's registered limits).
- **The same moments.** The slopes where helping is rare come from very different shares of the runs (96% of the
  predator-steps where the hunt goes along, 39% in the test arm, about 1% without moves and in the offspring arm),
  and the rule changes which steps those are.
- **So many trials.** The slopes add up the predator-steps of all runs of a start. The same predators, camps and
  runs return in them, and a run that is longer in a state counts for more.
- **Energy, not offspring; predators compared, not followed.** A slope weighs every predator-step alike and does
  not say what a unit of energy was worth in offspring to whom. Mutation, which pushes fuel towards 0.5 in this
  model, is not measured by the slopes.
- **One version of the rule, one fuel cost, one size of world, one set of rules** for prey, warmth and places.
- **No level**, and nothing about PredPreyGrass itself: the camps, the fire, the rule for moving and the ground a
  mover keeps are the model's. A predator that warms itself in one camp and hunts, at no cost, on the ground of
  another up to many camps away is not proposed as realistic.

## Decision

Hard stop, as registered: one attempt, and no further step without the user. The camp fire line stays at its hard
stop. Level 1 with a dilemma stays a result with hunting on the 49 grounds around a camp
([`../camp_fire_level_test`](../camp_fire_level_test/RESULTS.md)).

**For the explanation.** The crowding check found that, where helping was lost, predators with more fuel sat in
fuller camps and lost more in food than they got in warmth, and could not show a cause. This test adds an
intervention: when a move no longer changed where a predator hunts, the mean fuel of the second half of the runs was
higher from each start (the registered comparison). Fewer runs met the bar for helping lost (13 and 3 of 20, against
20 and 20; counts set side by side, not a test), and helping still fell short of the registered bars for arising
and staying. The explanation is left incomplete: with the rule, where helping is rare, more own fuel still goes with a
lower balance of energy, with a food slope above the one without moves and a warmth slope close to the one where the
hunt goes along. Of the arms with moves, only the offspring arm met the bar for helping that arises and stays; its
further rule can change the hunters on a ground by more than a move does.

**For PredPreyGrass:** no port and no further step is proposed. The rule that raised the fuel is set by hand and is
not one a predator could follow at no cost. The slopes describe how food and warmth go together with own fuel under
each rule; they do not show what raised the fuel. The test gives no rule that keeps helping in a world where
predators move freely and hunt where they live, and such a world is what PredPreyGrass is.

## Review of the write-up (Codex, gpt-6.3-astra, medium, 2027-01-01)

Codex read this file against the registered tests and readings and a list of the numbers taken from the data,
without the data. Its verdict: NOT PASSED is correct and "in between" is the registered reading that applies; the
outcomes of the reference, of test H and of the nine tests outside the verdict agree with the registration and the
numbers; the hard stop stands. Its main finding was that the first draft let the result about the level of fuel
slide into a statement about the loss of helping. Taken over:

- **The intervention.** "The loss depends on that rule" went too far: the registered comparison is of fuel, zero
  was never a bar, and helping was still lost in 16 of 40 runs with the rule. Now: the rule raised the mean fuel of
  the second half of the runs; the counts of lost runs are set side by side and not tested. "This test gives no
  support to ..." was too broad and is dropped.
- **The list of what the rule changes** left out the number of predators and how they are spread over the grounds,
  and is now the registration's.
- **The slopes** are worded as what goes together with own fuel among predators of the same step, not as what a
  predator gains or loses; "helping pays in energy" is marked as the registration's name for a net slope above 0;
  "the rule does more than undo what newcomers take" is what the comparison would fit and cannot show; hunters on a
  predator's ground and members of its camp are named as different predators; the food noted is the food to expect.
- **The offspring arm**: that a camp with guests has fewer hunters on its ground was stated as a fact and is now a
  possibility; the arm is the only one with moves that met the bar, not the only one at all.
- **The controls**: "lost again" suggested that helping had first been kept; a missed bar with random birth is no
  sign that where newborns start matters little.
- **The look outside the registration**: "two groups", "not settled" and "the count depends on the length of the
  run" said more than a look at row means can.
- **Limits added**: a run's fuel is a mean over time; the slopes where helping is rare come from very different
  shares of the runs; predator-steps are not separate trials; full camps and the rate of moves; the contest for food
  the rule leaves in place.
- **Numbers**: "fuel fell to 0.006 in all 40 runs" was a mean, not every run; the warmth slope differs from the one
  without moves by 1.65 and 1.67 costs, not 1.7; the misses of the forecast are six, not five, and the bold type on
  the verdict did not follow the rule given for it. Nine figures that sit on a rounding tie in the list were checked
  against the unrounded values and stand.
- **Prediction against outcome**: the offspring arm does not stand in for the test arm; the reckoning's figure of 9
  hunters out of 14 members was not tested as it stood.

A second, targeted review of the changes found every point resolved or partly resolved and no new wrong number. Its
remaining points were wording and were taken over without a third review: the Decision still tied the counts of lost
runs to the rule; "still rising at the end" said more than a comparison of quarters; one batch does not show that
the estimates were too low; the forecast had given the higher fuel a 22% chance, so "did not foresee" was wrong; a
change of kinship among hunters was asserted without a measure; and a sentence that placed the offspring arm's rare
steps in the first 10,000 steps of a run rested on row means and is dropped. Two statements it could not check from
its list were checked here against the rows of the runs on file: one run of the test arm fell a second time, and
every run of the offspring arm reached 0.25 by row 2 with no row of 0.15 or less after it. Codex also noted what
its list did not hold (times, versions, the recount, the figures of earlier modules); those come from the log, the
registration and the earlier RESULTS.md files.
