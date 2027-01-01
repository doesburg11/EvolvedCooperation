# Camp fire, crowded warm camps: results

## The registered check (2027-01-01): no verdict from the registered stage; PASSED by the amended stage

**Registered verdict stage: no verdict.** It stopped at one of its own checks of the data, over a margin of rounding,
before it reckoned anything.

**Amended stage: PASSED**, on the registered runs, with the registered tests and bars, after a change to the margin
of that one check. The change was made after a limited look at the figures of that check and before any registered
slope, count of runs or verdict was reckoned or seen ([PREREG.md](PREREG.md), "Amendment after the runs"). It is a
deviation from the registration, so this is not the verdict of a fully blind, unamended registration.

**What the amended stage found.** With hunting on the camp's own ground and moves to warmer camps, helping was lost
in 20 of 20 runs from each start, and in every one of those runs the registered pattern held where helping was rare:
among predators of the same step, those with more fuel sat in camps with a higher balance of predators moving in
over predators moving out, with more members and with a hunt that brought less, and the food they lost was larger
than the warmth they got.
Without moves, and with moves to camps drawn at random, helping arose and stayed (20 of 20 runs from each start) and
food and warmth together rose with own fuel. This is a pattern that goes together with the loss of helping. It is not
shown to be the cause, and four findings below limit it. No framework level is claimed. Hard stop: one attempt, no
retuning.

Registration: [PREREG.md](PREREG.md), code and text at `f07101c`, code hash `7bc3e0d5bd594e44`. Runs 2027-01-01,
01:58:13 to 02:01:36 (3.4 minutes on 30 workers, 1.60 CPU-hours; forecast about 1), one attempt. The 126 tests passed
first. 280 runs; predators died out in none. Command (repo root):
`ecological_models/camp_fire_crowding_check/run_all.sh` (Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2).
Raw output: `data/evolve.jsonl`; log: `data/run.log`.

**The deviation.** The registered verdict stage started at 02:01:36 and stopped with "a run's tallies do not agree":
in one run of the 280 (49 grounds, from everybody helping, run 13; an arm outside the verdict) two sums of the same
fuel values, added up in another order, differ by 1.12 parts in a billion, and I had set the margin at 1. The five
sums of whole numbers that both tallies hold (predator-steps, members, births, deaths, food caught) are the same in
both in all 280 runs, and so are the moves, which the registered check already required. A registered stage starts
once, so it left no verdict (`data/judge.started`, no `data/judge.json`). The amended stage
([`judge_amended.py`](judge_amended.py)) runs the registered verdict stage with that margin at 1 part in 10 million
(above the 9 parts in 100 million that rounding can reach in a run of this length), with those five sums required to
be the same to the last digit, and with its own marker and output. No registered file changed. The amended stage and
the runs on file were fixed by hash and committed (`00aaa54`, `amended_hash.txt`: `063a5aaf1c824ae0`) before it ran,
at 02:14:56, and the amendment was reviewed by Codex before that ([PREREG.md](PREREG.md), "Review of the
amendment"). It ran once. Its output: `data/judge_amended.json`. A recount from `data/evolve.jsonl` by a separate
script that uses none of the module's code agrees with that file on the verdict, the counts of runs kept and lost,
the counts per part of the pattern and the outcome of every test.

Every run has 14 places per camp and the fuel cost of 1.90. Seven settings that were run before are run again:

- **own ground, no moves**; **own ground, to warmer camps** (the screen's following: a predator with the evolving
  trait `move` looks at a camp near by now and then and moves there if it would be warmer there and the camp has
  room); **own ground, random moves** (a try to move to a camp drawn at random, with chance 0.0012 per step). These
  three carry the verdict.
- Outside the verdict: **lands at random** (leaves on seeing a warmer camp, lands at a camp drawn at random), **limit
  7** (to warmer camps, but only camps with fewer than 7 members can be joined), and moves to warmer camps with
  hunting on **9 grounds** and on **49 grounds** around the camp.

**How to read the slopes.** For every predator in every step the world notes its fuel trait and what it got in that
step. A slope says how much more of something goes with one unit more of own fuel, among predators that take a turn
in the same step. The slopes of food and warmth are given in units of the fuel's cost: +1 means that one unit more of
fuel goes with as much energy per step as that fuel costs (0.0122). "Food" is the energy a predator can expect from
its hunt. "Together" is food plus warmth; "net" is that less the fuel's cost of 1. "Rare" are the steps in which the
mean fuel of the population was at most 0.15. A run's fuel is the mean fuel trait over its second half (0 = no help,
1 = full; mutation alone would give about 0.5). Helping is **kept** in a run with fuel of at least 0.25 and **lost**
with at most 0.15; a run in between counts as neither. Counts are out of 20 runs; "20 and 20" gives the two starts
(from nobody helping, from everybody helping).

**Against each registered criterion.**

| Criterion | Bar | Outcome | Holds |
| --- | --- | --- | --- |
| Reference 1: without moves helping arises and stays | kept in 18 of 20, each start | 20 and 20 (fuel 0.52) | yes |
| Reference 2: with moves to warmer camps helping is lost | lost in 18 of 20, each start | 20 and 20 (fuel 0.006) | yes |
| Reference 3: with random moves helping arises and stays | kept in 18 of 20, each start | 20 and 20 (fuel 0.44, 0.45) | yes |
| Reference 4: fuel lower with moves to warmer camps than with no moves | p < 0.01 and gap of 0.10, each start | 0.006 against 0.517, p = 3e-8, each start | yes |
| C1: with moves to warmer camps helping is lost and the pattern holds | 18 of 20, each start | 20 and 20 | yes |
| - a the balance of moves into its camp over moves out of it is higher (arrivals slope > 0) | | 20 and 20 | |
| - b its camp holds more members (members slope > 0) | | 20 and 20 | |
| - c its hunt brings less (food slope < 0) | | 20 and 20 | |
| - d the food lost is at least the warmth received (warmth slope > 0 and together <= 0) | | 20 and 20 | |
| C2: without moves food and warmth together rise with own fuel | together > 0, runs from nobody helping pooled | +1.13 costs (20 of 20 single runs) | yes |
| C3: with random moves the same | together > 0, runs from nobody helping pooled | +1.01 costs (20 of 20 single runs) | yes |

**What goes with one unit more of own fuel, where helping is rare** (runs of a start pooled; food, warmth, together
and net in fuel's costs; members in members of the camp; arrivals in predators that moved into the camp in the step
before, less those that moved out, per 1,000 steps; births less deaths per 1,000 predator-steps; the last column is
the fuel over the second half of the runs. Together is food plus warmth, and net is together less 1; food and warmth
are each rounded from the full figure, so their sum can differ from together by 0.01).

| Setting | Start | Predator-steps | Food | Warmth | Together | Net | Members | Arrivals | Births less deaths | Fuel at the end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| own ground, no moves | 0 | 130 million | -1.98 | +3.11 | +1.13 | +0.13 | +2.05 | 0 | +0.21 | 0.517 |
| own ground, to warmer camps | 0 | 4,000 million | -2.65 | +1.45 | -1.19 | -2.19 | +3.63 | +60.6 | -5.31 | 0.006 |
| | 1 | 3,790 million | -2.75 | +1.36 | -1.39 | -2.39 | +3.80 | +66.2 | -5.78 | 0.006 |
| own ground, random moves | 0 | 251 million | -1.31 | +2.32 | +1.01 | +0.01 | +1.46 | -2.5 | -0.10 | 0.442 |
| lands at random | 0 | 4,180 million | -2.02 | +2.14 | +0.12 | -0.88 | +2.26 | +17.0 | -2.11 | 0.018 |
| | 1 | 3,940 million | -2.03 | +2.09 | +0.06 | -0.94 | +2.27 | +18.2 | -2.27 | 0.018 |
| limit 7 | 0 | 4,090 million | -2.22 | +2.25 | +0.04 | -0.96 | +2.15 | +8.0 | -2.35 | 0.014 |
| | 1 | 3,840 million | -2.25 | +2.21 | -0.05 | -1.05 | +2.17 | +8.6 | -2.58 | 0.015 |
| 9 grounds | 0 | 1,010 million | -0.71 | +1.52 | +0.80 | -0.20 | +2.65 | +41.3 | -0.52 | 0.335 |
| | 1 | 315 million | -0.69 | +1.49 | +0.80 | -0.20 | +2.67 | +43.4 | -0.56 | 0.359 |
| 49 grounds | 0 | 65 million | -0.24 | +1.85 | +1.61 | +0.61 | +1.75 | +6.3 | +1.21 | 0.476 |

Without moves and with 49 grounds, helping is never rare in the runs from everybody helping, so those rows do not
exist. With random moves the registration expected the same, and that was wrong: helping is rare there for 1.2
million predator-steps over the 20 runs together (food -1.16, warmth +2.47, net +0.30), too few for a slope per
run. Part 3 reads the runs from nobody helping, as registered. With 9 grounds, 7 of the 20 runs from everybody
helping have slopes of their own where helping is rare, and all 20 from nobody helping.

Single runs with moves to warmer camps (40 runs): food -2.93 to -2.51, warmth +1.25 to +1.70, together -1.65 to
-0.82, members +3.3 to +4.1, arrivals +48 to +76. No run is near a bar. With the food as it was caught instead of
the food to expect, together is -1.19 and -1.39, the same to two decimals.

**By the registered reading.** The registration said beforehand how to read one figure in the arm with moves to
warmer camps: the warmth slope less the fuel's cost. It is positive, +0.45 and +0.36 costs for the runs pooled and
+0.25 to +0.70 in every single run. So in this reckoning a predator with more fuel gets more warmth than its fuel
costs, and the fall in food is what turns its balance: -2.19 and -2.39 costs. That is the registered pattern, and it
fits the explanation that was to be checked.

**What limits that reading** (comparisons between arms, made after the run; they are descriptions, not registered
tests).

1. **Less food with more fuel is not special to moves.** Without any moves the hunt of a predator with more fuel also
   brings less, by 1.98 costs, and its camp also holds more members (+2.05). One way this can come about: the camps
   of helpers grow by their own births. With moves to warmer camps the food slope is more negative by 0.67 to 0.77
   costs.
2. **The larger difference between the two arms is in the warmth slope.** Set against no moves, the warmth slope is
   lower by 1.66 to 1.76 costs with moves to warmer camps (+1.45 and +1.36 against +3.11), and the food slope by 0.67
   to 0.77. Without moves helping is rare only in the runs from nobody helping, so the second figure of each pair
   compares runs from different starts. One reading that fits, and that the check did not measure: warmth goes less
   with own fuel when predators with little fuel sit at the warm fires too, and food goes down as a camp fills. (Over
   the second half of the runs, a later period, the sorting of fuel over camps is 1.0 with moves to warmer camps and
   5.0 without.) How much of either difference comes from newcomers is not shown.
3. **Helping is also lost where the food lost only about equals the warmth.** With a random landing and with the
   limit of 7, helping was lost in 20 of 20 runs from each start, yet part d of the pattern held in 0 and 4 runs and
   in 5 and 15: food and warmth together are about level with own fuel there (+0.12 and +0.06, +0.04 and -0.05
   costs). What these arms share with moves to warmer camps is that food and warmth together fall short of the fuel's
   cost by about one cost or more (net -0.88 to -1.05; -2.19 and -2.39 with moves to warmer camps).
4. **The net in energy does not sort every arm.** With 9 grounds the net is negative where helping is rare (-0.20 for
   the runs pooled; above zero in 7 of the 20 single runs from nobody helping and in none of the 7 from everybody
   helping that have slopes) and births less deaths fall with own fuel (-0.52 and -0.56; in 13 of 20 and 6 of 7
   single runs), yet helping was kept in 17 of 20 runs from each start. With random moves the net is about zero
   (+0.01; above zero in 13 of 20 single runs) and births less deaths fall slightly with own fuel (-0.10; in 10 of 20
   single runs), yet helping arose and stayed in 20 of 20 runs. Mutation also pushes fuel up from zero in this model
   (1% per trait and birth; half of the mutations draw a new value between 0 and 1). These slopes do not measure what
   mutation changes, and how much it adds to keeping helping was not measured. Over the seven settings the fuel at
   the end runs in nearly the same order as the net (one pair swapped: no moves and 49 grounds), which is a
   description of seven points, not a test.

**Tests outside the verdict** (registered, no effect on the verdict).

| Test | Forecast | Outcome |
| --- | --- | --- |
| 1 A random landing: the pattern in 18 of 20 runs from each start | 45% | no: 0 and 4 runs (parts a, b, c in 20 and 20; part d in 0 and 4) |
| 2 A limit of 7 on joining: the same | 40% | no: 5 and 15 runs (parts a, b, c in 20 and 20; part d in 5 and 15) |
| 3 49 grounds: arrivals rise with fuel, and food and warmth together rise with it | 75% | yes: arrivals +6.3, together +1.61 |
| 4 9 grounds: the same | 45% | yes: arrivals +41.3, together +0.80 (below the fuel's cost: net -0.20) |
| 5 Food as caught says the same with moves to warmer camps | 72% | yes: together -1.19 and -1.39 |
| 6 Births less deaths fall with own fuel with moves to warmer camps and rise without moves | 55% | yes: -5.31 and -5.78; +0.21 |
| 7 Without moves helping pays in energy where it is rare | 65% | yes: net +0.13 costs (above zero in 18 of 20 single runs) |

## Reported measures (registered, not part of the verdict)

**Warmer against colder camps where helping is rare** (runs of both starts pooled; a camp is "warmer" in a step if
its warmth is above the mean warmth that predators get in that step; energy per predator-step; the balance is the
food to expect less the upkeep, plus warmth, less the fuel's cost).

| Setting | Camps | Share of predator-steps | Members per camp | Prey on the ground | Food to expect | Warmth | Fuel trait | Balance | Births per 1,000 | Deaths per 1,000 | Moved in, net, per camp per 1,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| own ground, no moves | colder | 80% | 7.0 | 25.2 | 0.149 | 0.0004 | 0.009 | -0.0007 | 8.41 | 8.36 | 0 |
| | warmer | 20% | 9.0 | 21.7 | 0.133 | 0.0183 | 0.297 | -0.0026 | 7.47 | 7.59 | 0 |
| own ground, to warmer camps | colder | 90% | 6.7 | 25.7 | 0.151 | 0.0000 | 0.0003 | +0.0013 | 8.57 | 8.29 | -3.0 |
| | warmer | 10% | 10.2 | 20.8 | 0.129 | 0.0049 | 0.071 | -0.0172 | 6.82 | 9.35 | +41.1 |
| own ground, random moves | colder | 74% | 7.0 | 24.9 | 0.149 | 0.0010 | 0.021 | +0.0002 | 8.44 | 8.36 | +0.6 |
| | warmer | 26% | 9.1 | 21.8 | 0.134 | 0.0148 | 0.237 | -0.0039 | 7.56 | 7.75 | -2.1 |
| lands at random | colder | 85% | 7.0 | 25.1 | 0.151 | 0.0001 | 0.001 | +0.0007 | 8.51 | 8.33 | -1.0 |
| | warmer | 15% | 8.9 | 22.2 | 0.136 | 0.0075 | 0.119 | -0.0077 | 7.48 | 8.47 | +6.7 |
| limit 7 | colder | 88% | 6.9 | 25.4 | 0.150 | 0.0000 | 0.001 | +0.0004 | 8.49 | 8.35 | -0.8 |
| | warmer | 12% | 9.0 | 21.8 | 0.136 | 0.0080 | 0.129 | -0.0075 | 7.42 | 8.43 | +7.4 |
| 9 grounds | colder | 67% | 7.1 | 23.2 | 0.147 | 0.0015 | 0.026 | -0.0014 | 8.10 | 8.32 | -7.5 |
| | warmer | 33% | 11.9 | 21.4 | 0.140 | 0.0127 | 0.160 | +0.0009 | 8.15 | 7.68 | +25.9 |
| 49 grounds | colder | 77% | 7.7 | 22.8 | 0.146 | 0.0006 | 0.010 | -0.0032 | 8.09 | 8.38 | -0.7 |
| | warmer | 23% | 11.0 | 22.0 | 0.144 | 0.0150 | 0.197 | +0.0061 | 8.44 | 7.12 | +3.6 |

With moves to warmer camps on the own ground the warmer camps hold 10.2 members against 6.7, gain 41 predators by
moves per 1,000 steps, have 19% less prey on their ground, and their members have fewer births and more deaths than
those of colder camps (6.8 and 9.4 against 8.6 and 8.3 per 1,000). On the own ground the balance is lower in the
warmer camps in every setting, also without moves; with 9 and 49 grounds it is higher there.

**Per setting, both starts together, second half of the runs.**

| Setting | Kept (0 and 1) | Lost (0 and 1) | Fuel | `move` | Moves per 1,000 predator-steps | Predators | Sorting | Kinship r | Predator-steps with helping rare, whole run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| own ground, no moves | 20 and 20 | 0 and 0 | 0.517 | 0 | 0 | 1,322 | 5.03 | 0.42 | 1.2% |
| own ground, to warmer camps | 0 and 0 | 20 and 20 | 0.006 | 0.65 | 0.48 | 999 | 1.00 | 0.58 | 96.7% |
| own ground, random moves | 20 and 20 | 0 and 0 | 0.447 | 0 | 1.07 | 1,297 | 3.47 | 0.32 | 2.5% |
| lands at random | 0 and 0 | 20 and 20 | 0.018 | 0.92 | 1.63 | 1,048 | 2.59 | 0.40 | 96.5% |
| limit 7 | 0 and 0 | 20 and 20 | 0.014 | 0.72 | 0.14 | 1,022 | 2.56 | 0.61 | 96.1% |
| 9 grounds | 17 and 17 | 2 and 0 | 0.347 | 0.76 | 2.27 | 1,354 | 1.72 | 0.13 | 12.4% |
| 49 grounds | 20 and 20 | 0 and 0 | 0.477 | 0.84 | 2.11 | 1,452 | 1.48 | 0.09 | 0.6% |

These levels repeat the earlier tests of the same settings (no moves 0.52, moves to warmer camps 0.006, random moves
0.44, a random landing 0.018 in [`../camp_fire_random_moves`](../camp_fire_random_moves/RESULTS.md)).

**The other two states** (runs of both starts pooled, in fuel's costs). Where helping is common (mean fuel of at
least 0.25), the net is about zero in the settings that keep it: +0.01 without moves, -0.03 with random moves, -0.07
with 9 grounds, -0.03 with 49 grounds. With moves to warmer camps 3% of the predator-steps are in that state, with
food -0.93, warmth +1.54, net -0.39; in the runs from everybody helping the mean fuel of a row of 5,000 steps is at
or below 0.15 from row 2 or 3 of 40 on and never above it again. In between (mean fuel from 0.15 to 0.25, 0.3 to 3%
of the predator-steps on the own ground) the net is +0.12 without moves, +0.02 with random moves, -0.98 with moves to
warmer camps, -1.01 with a random landing and -0.71 with the limit of 7; -0.06 with 9 grounds and +0.15 with 49. The
full table per setting, start and state is in `data/judge_amended.json` ("slopes, runs pooled").

## Prediction against outcome

| Forecast | Chance | Outcome |
| --- | --- | --- |
| Reference holds | 95% | held |
| Part 1: helping lost and the pattern, 18 of 20 runs from each start | 72% | held (20 and 20) |
| - a arrivals | 90% | 20 and 20 |
| - b members | 90% | 20 and 20 |
| - c food | 88% | 20 and 20 |
| - d food lost at least the warmth | 78% | 20 and 20 |
| Part 2: without moves food and warmth together rise with own fuel | 88% | held (+1.13) |
| Part 3: with random moves the same | 85% | held (+1.01) |
| **PASSED** | **50%** | **PASSED by the amended stage; the registered stage gave no verdict** |
| Outside 1 to 7 | 45, 40, 75, 45, 72, 55, 65% | no, no, yes, yes, yes, yes, yes |
| No run dies out | 90% | none died out |

Not forecast: that the registered verdict stage would stop at its own check. The margin was mine and too narrow for
runs of this length. For the tally of estimates: the overall 50% is the product of its parts (0.95 x 0.72 x 0.88 x
0.85 = 0.51). Every part held, with two runs to spare (20 of 20 where 18 were needed) and with slopes of one sign in
every single run of part 1, part d included, the one I held least likely. One outcome says little about the
estimates; of the seven tests outside the verdict, the two forecast below 50% that failed (45% and 40%) and the one
forecast at 45% that held are the ones to note.

When the check was proposed the chances were "a clear pattern about 50%; if so, a design for PredPreyGrass follows
about 10%". The pattern is clear in the registered arm. No design for PredPreyGrass follows from it (see Decision).

The reckoning behind the forecast said that each extra member lowers a member's food by about 0.0135 per step once
the prey has settled. The runs give food slopes of -0.0323 and -0.0335 energy per step per unit of fuel next to
members slopes of +3.63 and +3.80 with moves to warmer camps: a loss of 0.009 per member if the two are divided, and
of 0.012 without moves. That is a ratio of two slopes, not a measured effect of one member. With 9 and 49 grounds
the same ratio is a loss of 0.003 and of 0.002.

## What this does not show

- **No cause.** The slopes compare predators of the same step; they do not follow one predator, and they do not show
  that the members that moved in are the ones that lowered the food. No arm changes the food a newcomer takes while
  leaving all else as it is. Such an arm would be the test of the cause; it changes a rule and was not part of this
  check.
- **Which of the two parts matters.** Set against no moves, both the food slope and the warmth slope are lower with
  moves to warmer camps, the warmth slope by more. That camps fill up and that warmth is shared with those who bring
  little are readings that fit these differences; the check measures neither, and does not separate them.
- **Not a rule for when helping is lost.** The registered pattern held where it was tested, but helping was also
  lost in two settings where part d missed its bar (it failed in 36 of 40 runs with a random landing and in 20 of 40
  with the limit of 7), and it was kept with 9 grounds where the net in energy is negative for the runs pooled.
- **Not the same moments.** Without moves and with random moves helping is rare in 1 to 3% of the predator-steps,
  early in the runs from nobody helping (the mean fuel of a row of 5,000 steps is above 0.15 from row 1 or 2 of 40
  on without moves, and by row 7 at the latest with random moves, where 3 runs have a later row at or below it).
  Where helping is lost it is rare in 96 to 97%. The prey, the number of predators, the trait for moving and the
  history differ between those moments.
- **Energy, not offspring.** A slope weighs every predator-step alike. It says how energy went together with fuel,
  not what a unit of energy was worth in offspring to whom. Births less deaths are reported. They have the sign of
  the net without moves and with moves to warmer camps, and not with random moves (net +0.01, births less deaths
  -0.10).
- **Mutation is not measured** by these slopes, and it pushes fuel towards 0.5 in this model.
- **Unmatched moves.** The rate of random moves (1.07 per 1,000 predator-steps) is not matched to that of moves to
  warmer camps in this batch (0.48).
- **One fuel cost, one size of world, one set of rules** for prey, warmth and places; the steps in which helping is
  rare only.
- **A verdict after an amendment.** See the top of this file.
- **No level**, and nothing about PredPreyGrass itself: the camps, the fire and the rule for moving are the model's.

## Decision

Hard stop, as registered: one attempt, and no further step without the user. The camp fire line stays at its hard
stop. Level 1 with a dilemma stays a result with hunting on the 49 grounds around a camp
([`../camp_fire_level_test`](../camp_fire_level_test/RESULTS.md)).

**For the explanation.** The explanation "predators pile up in the warmer camps and a helper loses in food what it
saves in warmth" is supported as a pattern in the arm it was made for, and it is incomplete: set against no moves,
the warmth slope differs by more than the food slope (1.66 to 1.76 against 0.67 to 0.77 costs), and food falls with
more fuel without moves as well. What lies behind the lower warmth slope was not measured.

**For PredPreyGrass:** no port and no further step is proposed. The check describes where the return on fuel goes in
this model when predators can follow warmth and hunt where they live. It does not give a rule that would keep helping
in a world where predators move freely, and such a world is what PredPreyGrass is.

## Review of the write-up (Codex, gpt-6.3-astra, medium, 2027-01-01)

Codex read this file against a list of the numbers and the registered tests and readings, without the data. Its
verdict: the PASSED of the amended stage is supported, the section "By the registered reading" applies the
registered text correctly, the two verdicts are labelled correctly throughout, and no discrepancy changes the verdict
or the outcome of a test outside it. Its corrections, all taken over:

- one sentence was wrong: births less deaths do not have the sign of the net in every arm of the verdict (with
  random moves the net is +0.01 and births less deaths -0.10); it contradicted point 4 and is now corrected;
- the comparison with no moves (point 2) said more than was measured. The figures show that the warmth slope differs
  by more than the food slope; that this comes from warmth shared with those who bring little, and the food from a
  fuller camp, is a reading, and is now worded as one, here and in "What this does not show" and the Decision. Also
  added: without moves there are rare steps from one start only, and the sorting is of a later period;
- numbers: "three findings" was four; a rounding (+0.12, not +0.13); part d failed in 20 of 40 runs with the limit
  of 7, which is not "mostly"; the share of rare steps is of the whole run, and 1 to 3% holds for two settings only;
  both food slopes are now given; "far from its bar" is now "two runs to spare";
- wording: arrivals are a balance of moves in over moves out, and a slope says that the balance is higher for
  those with more fuel, not that it is above zero; part d includes a warmth slope above zero; "at the start" and
  "after its loss" now rest on the rows over time; what mutation does is not measured by the slopes;
- added: the bars for kept and lost, the spread over single runs with 9 grounds (7 of 20 runs with slopes from
  everybody helping), that helping did become rare in the runs from everybody helping with random moves, which the
  registration had not expected, and the state in between.

Targeted re-review of the corrections: three small points left, fixed (the wording of the arrivals slope, as above;
the note on rounding under the table of slopes; the ratios of the food slope to the members slope are losses and now
say so).

A wording review of the site text for this check (Codex, gpt-reserve) asked that this file name the review of the
amendment, which PREREG.md records; it is now named under "The deviation".
