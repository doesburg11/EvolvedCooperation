# Camp fire, following held fixed: results

## The registered test (2027-01-01): NOT PASSED

**Verdict: NOT PASSED.** The reference held. Three of the four parts of test F held; part 3 did not. With hunting on
the own ground, newcomers that keep hunting at home and following held fixed at 1 for every predator:

1. helping arose and stayed (kept in 20 of 20 runs from nobody helping and in 20 of 20 from everybody helping; fuel
   0.51 and 0.55);
2. it was lost with a random fire (lost in 20 of 20 runs from each start; fuel 0.06);
3. it was **not lost with newborns in a random camp**: lost in 3 of 20 runs from nobody helping and in 2 of 20 from
   everybody helping, where 18 were needed from each start. It was kept in 8 and 11 runs and lay in between in 9
   and 7 (fuel 0.26 and 0.27);
4. in 20 of 20 runs from each start helping was kept and predators moved at least as often as in the arm with
   moves, which is the registered bar (2.27 and 2.15 moves per 1,000 predator-steps, against 0.48 from each start).

**What was found, in short.**

- **The earlier result repeated at the bar on new seeds.** In the test before this one the same setting, outside
  the verdict and without control worlds, kept helping in 19 and 20 of 20 runs. Here it did in 20 and 20, at more
  than four times the rate of moves of the arm in which helping is lost.
- **One of the two control worlds did not lose helping.** With the fire's warmth going to a random camp helping was
  lost in every run. With newborns starting in a random camp it was neither lost nor kept at the bars: fuel was
  0.26 and 0.27, half of the 0.51 and 0.55 of the test arm. So the run does not show that helping in the test arm
  needs newborns to start in or next to their mother's camp. The registration named two ways a control can miss
  (helping holds there for another reason, or it falls too slowly for runs of this length) and said the run does
  not tell them apart. A look after the verdict (below) does not settle it either: the mean fuel of that control
  was not lower in the fourth quarter of the runs than in the third, but in 7 and 10 of the 20 runs it was.
- **The hunt at home** (outside the verdict; the one registered reading that is made). With following held fixed at
  1 and the hunt going along, helping was lost in 20 of 20 runs from each start (fuel 0.005). The two arms differ
  in the rule for the ground only, and fuel was higher with the hunt at home by 0.50 and 0.54 (p = 3.4e-8 from each
  start). So with following held fixed at 1, helping met the bar with the hunt at home and not without it, in this
  model.
- **Which of the three differences between following held fixed and following that evolves** (its level, the
  differences among predators, its history): none of the three registered readings is made. From everybody helping
  all four arms with the hunt at home met the bar of 18 (20 held fixed at 1, 20 held fixed at 0.9, 19 evolving from
  1, 18 evolving from 0). From nobody helping only the arm held fixed at 1 did (20, against 13, 14 and 15).
- **Following and fuel** (tests 11 and 12 outside the verdict). Where following evolves with the hunt at home,
  predators with more fuel had a lower trait for following, in every state, whether following started at 0 or at
  1. The slopes compare predators of the same step and show no cause.

No framework level is claimed. Hard stop: one attempt, no retuning.

Registration: [PREREG.md](PREREG.md), code and text at `6b60925` (13:59:31), code hash `411f872573cb10fc`. Run
2027-01-01, 13:59:37 to 14:07:11 (the 520 runs took 7.1 minutes on 30 workers, 3.48 CPU-hours; forecast about 3.1),
one attempt. The 83 tests passed first. Predators died out in none of the 520 runs, and the world's own recount
(the members per camp, the hunters per ground, and the rules that tie ground, hearth and camp), made at every row
of every run, found no fault. The verdict stage's checks of the runs on file refused none. Command (repo root):
`ecological_models/camp_fire_fixed_following/run_all.sh` (Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2).
Raw output: `data/evolve.jsonl`; verdict and tables: `data/judge.json`; log: `data/run.log`. A recount from
`data/evolve.jsonl` by a separate script, written before the run and using none of the module's code, agrees with
`data/judge.json` on the verdict, on every part of the reference and of test F, on the runs kept and lost per arm
and start, on the rates of moves and the runs with helping kept and moves at the bar, on the differences in fuel
and on every test outside the verdict. It shows that the two reckonings agree on the runs on file, not that the
runs are right.

**The arms.** Every run has hunting on the camp's own ground, 14 places per camp and the fuel cost of 1.90 (times
the warmth a helper gives itself). The fire of a camp warms whoever is in it, in every arm. Thirteen arms, from
each of two starts (nobody helps, everybody helps) 20 runs of 200,000 steps:

- **no moves**; **moves** (the screen's following: a predator with the trait `move` looks at a camp near by with
  chance 1/75 times its `move` per step, and moves there if the fire would be warmer and the camp has room; the
  trait starts at 0 and evolves; the hunt goes along). These two are the reference, and the arm with moves gives
  the bar for moves.
- **moves, newcomers hunt at home**: a mover keeps, for life, the hunting ground of the camp it started in;
  following evolves from 0 (the arm that missed the bar in the two tests before this one).
- **following held fixed at 1, newcomers hunt at home** (the test arm): every predator has `move` 1 from the first
  step and the trait does not mutate. Every predator looks at another camp with chance 1/75 per step; whether it
  moves still depends on what it finds.
- the same **held fixed at 0.9** (nine tenths of the looks; 0.9 is about where the trait ends where it evolves) and
  **evolving from a start at 1**;
- each of these three with its two control worlds: **random fire** (the warmth a helper would give its camp goes to
  a camp drawn at random each step) and **random birth** (newborns start in a camp drawn at random, which is then
  their ground);
- **following held fixed at 1** with the hunt going along.

A run's fuel is its mean over the second half. Helping is **kept** in a run with fuel of at least 0.25 and **lost**
with at most 0.15; a count needs 18 of 20 runs.

### Reference: held

| Part | Outcome |
| --- | --- |
| 1. Without moves helping arises and stays | yes: kept in 20 of 20 runs from each start (fuel 0.51 and 0.51) |
| 2. With moves to warmer camps helping is lost | yes: lost in 20 of 20 runs from each start (fuel 0.006 and 0.006) |
| 3. Fuel is lower there than with no moves | yes: the means differ by 0.51 and 0.51, p = 3.4e-8 from each start |

### Test F, following held fixed: three parts held, one missed

| Part | Outcome |
| --- | --- |
| 1. Helping arises and stays | yes: kept in 20 of 20 runs from each start (fuel 0.510 and 0.547) |
| 2. Helping is lost with a random fire | yes: lost in 20 of 20 runs from each start (fuel 0.060 and 0.061) |
| 3. Helping is lost with random birth | **no**: lost in 3 of 20 runs from nobody helping and in 2 of 20 from everybody helping (18 needed); kept in 8 and 11; in between in 9 and 7 (fuel 0.257 and 0.273) |
| 4. In at least 18 of 20 runs from each start helping is kept and the run's moves are above 0 and at least the rate of moves of the arm with moves (over all its runs from the same start) | yes: 20 and 20 runs. The bar was 0.481 and 0.482 moves per 1,000 predator-steps; the runs averaged 2.27 and 2.15 |

### By the registered reading

The registration listed three readings of a miss. The outcome is the second: *part 1 holds and a control is not
lost*. In its words: "helping arises and stays with following held fixed, but the run does not show that it needs
the fire to warm the helper's own camp (random fire) or newborns to start in or next to their mother's camp (random
birth)." Here the first of the two was shown (helping was lost in every run with a random fire) and the second was
not. The registration went on: "A control can miss because helping holds there for another reason, or because it
falls too slowly for runs of this length [...] the run does not tell these two apart." And: "A miss on a control
does not take away part 1, and a pass of part 1 alone is not the test passed."

The three limits of part 4 stated in the registration stand: the bar is the rate of an arm in which helping is lost
and is low; the moves of a run with helping kept are not of the same kind as those of the bar; and a run's moves
and its fuel are both means over its second half.

## Tests outside the verdict (registered, no effect on the verdict)

| Test | Outcome |
| --- | --- |
| 1. Where following evolves from 0 (newcomers hunt at home), helping does not arise and stay | yes: kept in 15 of 20 runs from nobody helping and in 18 of 20 from everybody helping (lost in 5 and 2) |
| 2. Test F on the arm held fixed at 0.9 | no. Part 1 no (kept in 13 and 20 of 20 runs; lost in 6 and 0); part 2 yes (lost in 20 and 20 with a random fire); part 3 no (lost in 9 and 7 with random birth; kept in 2 and 4); part 4 no (13 and 20 runs; every run with helping kept had moves above the bar) |
| 3. Test F on the arm in which following evolves from 1 | no. Part 1 no (kept in 14 and 19 of 20 runs; lost in 6 and 1); part 2 yes (lost in 20 and 20); part 3 no (lost in 13 and 12 with random birth; kept in 1 and 2); part 4 no (14 and 19 runs; every run with helping kept had moves above the bar) |
| 4. Held fixed at 1, the hunt goes along: helping arises and stays | no: kept in no run |
| 5. Held fixed at 1, the hunt goes along: helping is lost | yes: lost in 20 of 20 runs from each start (fuel 0.005) |
| 6. Fuel higher held fixed at 1 than evolving from 0 | no. From nobody helping yes (0.510 against 0.375, p = 0.0012); from everybody helping the means are 0.092 apart (0.547 against 0.455, p = 2.3e-5), where 0.10 was needed |
| 7. Fuel higher held fixed at 0.9 than evolving from 0 | no. From nobody helping 0.320 against 0.375 (lower; p = 0.82); from everybody helping 0.540 against 0.455 (0.085 apart, p = 0.003) |
| 8. Fuel higher held fixed at 1 than evolving from 1 | no. From nobody helping yes (0.510 against 0.374, p = 0.0036); from everybody helping 0.547 against 0.517 (0.030 apart, p = 0.016) |
| 9. Fuel higher evolving from 1 than evolving from 0 | no. From nobody helping 0.374 against 0.375 (p = 0.36); from everybody helping 0.517 against 0.455 (0.062 apart, p = 0.007) |
| 10. Held fixed at 1: fuel higher with the hunt at home than with the hunt going along | yes: 0.510 against 0.005 and 0.547 against 0.005, p = 3.4e-8 from each start |
| 11. Evolving from 0: those with more fuel follow less (both starts together, the slope of following on own fuel is below 0 in every state that has a slope, and at least one has one) | yes: all three states have a slope: -0.026 where helping is rare, -0.024 in between and -0.086 where it is common |
| 12. The same where following evolves from 1 | yes: all three states have a slope: -0.035, -0.026 and -0.065 |

A difference in fuel counts, as registered, with p < 0.01 in a one-sided Mann-Whitney test (normal approximation,
corrected for ties and continuity; at least 18 runs a side, and every comparison here had 20) and means at least
0.10 apart; a test holds only if both starts show it.

**The registered readings of these arms.** Each reading of a difference between two arms was to be made only where
the two also differ by the registered difference in fuel from each start.

- *The level* (a level of 0.9 held by everybody can be enough): **not made.** Held fixed at 0.9, helping did not
  arise and stay (13 of 20 runs from nobody helping), and test 7 did not hold.
- *The start* (the start of following matters in runs of this length): **not made.** Where following evolves from 1
  helping did not arise and stay (14 and 19 of 20), and test 9 did not hold.
- *Evolving* (the miss goes with a trait that can change, from either start): **not made.** It needed helping to
  arise and stay held fixed at 1 and at 0.9; at 0.9 it did not. Tests 6 and 8 held from nobody helping only.
- *The hunt at home*: **made.** With following held fixed at 1, helping was lost where the hunt goes along and
  arose and stayed where newcomers hunt at home, and test 10 held: with following held fixed at 1, helping met the
  bar with the hunt at home and not without it, in this model. The two arms differ in the rule for the ground
  only. Which of the things that rule changes does it (who hunts a helper's ground, how full the camps get, who
  lives next to whom) is not shown.

By the registration, two arms without the registered difference in fuel from each start are reported as **not told
apart**, with their counts. That holds for all four pairs among the arms with the hunt at home: held fixed at 1
against evolving from 0 (kept in 20 and 20 against 15 and 18 of 20 runs), held fixed at 0.9 against evolving from 0
(13 and 20 against 15 and 18), held fixed at 1 against evolving from 1 (20 and 20 against 14 and 19), and evolving
from 1 against evolving from 0 (14 and 19 against 15 and 18). A reading that is not made says nothing either way.

## Reported measures (registered, not part of the verdict)

**Per arm.** Each cell gives the runs from nobody helping and from everybody helping, second half of the runs.
`move` is the trait for following (0 to 1). "Kept with moves at the bar": the runs in which helping was kept and
the run's moves were above 0 and at least the rate of the arm with moves from the same start (0.48 per 1,000
predator-steps). "In between": fuel above 0.15 and below 0.25.

| Arm | Kept | Lost | In between | Fuel | `move` | Moves per 1,000 predator-steps | The same in the runs with helping kept | Kept with moves at the bar | Looks turned away at a full camp, per 1,000 predator-steps | Predators | Share of camps full |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no moves | 20, 20 | 0, 0 | 0, 0 | 0.512, 0.513 | 0.00, 0.00 | 0.00, 0.00 | 0.00, 0.00 | 0, 0 | 0.00, 0.00 | 1322, 1319 | 0.10, 0.10 |
| moves | 0, 0 | 20, 20 | 0, 0 | 0.006, 0.006 | 0.65, 0.65 | 0.48, 0.48 | none, none | 0, 0 | 0.07, 0.07 | 998, 1002 | 0.02, 0.02 |
| moves, newcomers hunt at home (following evolves from 0) | 15, 18 | 5, 2 | 0, 0 | 0.375, 0.455 | 0.90, 0.91 | 2.23, 2.19 | 2.26, 2.19 | 15, 18 | 1.55, 1.66 | 1297, 1351 | 0.23, 0.25 |
| **following held fixed at 1, newcomers hunt at home (test arm)** | 20, 20 | 0, 0 | 0, 0 | 0.510, 0.547 | 1.00, 1.00 | 2.27, 2.15 | 2.27, 2.15 | 20, 20 | 1.86, 1.81 | 1398, 1423 | 0.28, 0.30 |
| the same, random fire | 0, 0 | 20, 20 | 0, 0 | 0.060, 0.061 | 1.00, 1.00 | 5.85, 5.88 | none, none | 0, 0 | 0.23, 0.23 | 1082, 1083 | 0.04, 0.04 |
| the same, random birth | 8, 11 | 3, 2 | 9, 7 | 0.257, 0.273 | 1.00, 1.00 | 3.99, 3.95 | 3.64, 3.74 | 8, 11 | 1.55, 1.63 | 1261, 1271 | 0.15, 0.15 |
| following held fixed at 0.9, newcomers hunt at home | 13, 20 | 6, 0 | 1, 0 | 0.320, 0.540 | 0.90, 0.90 | 2.24, 2.05 | 2.24, 2.05 | 13, 20 | 1.45, 1.65 | 1259, 1417 | 0.20, 0.29 |
| the same, random fire | 0, 0 | 20, 20 | 0, 0 | 0.058, 0.062 | 0.90, 0.90 | 5.23, 5.31 | none, none | 0, 0 | 0.20, 0.21 | 1080, 1081 | 0.04, 0.04 |
| the same, random birth | 2, 4 | 9, 7 | 9, 9 | 0.166, 0.193 | 0.90, 0.90 | 3.95, 3.87 | 3.70, 3.51 | 2, 4 | 1.03, 1.13 | 1204, 1223 | 0.11, 0.12 |
| following evolves from 1, newcomers hunt at home | 14, 19 | 6, 1 | 0, 0 | 0.374, 0.517 | 0.91, 0.91 | 2.25, 2.07 | 2.27, 2.08 | 14, 19 | 1.58, 1.66 | 1296, 1403 | 0.22, 0.28 |
| the same, random fire | 0, 0 | 20, 20 | 0, 0 | 0.066, 0.065 | 0.92, 0.93 | 5.42, 5.44 | none, none | 0, 0 | 0.22, 0.22 | 1081, 1080 | 0.04, 0.04 |
| the same, random birth | 1, 2 | 13, 12 | 6, 6 | 0.130, 0.153 | 0.74, 0.79 | 3.41, 3.57 | 3.36, 3.55 | 1, 2 | 0.68, 0.83 | 1180, 1201 | 0.08, 0.10 |
| following held fixed at 1 (the hunt goes along) | 0, 0 | 20, 20 | 0, 0 | 0.005, 0.005 | 1.00, 1.00 | 0.64, 0.65 | none, none | 0, 0 | 0.14, 0.15 | 995, 994 | 0.02, 0.02 |

Two things to read with care. Holding `move` fixed fixes the looks, not the moves: at the same chance of looking,
predators moved 2.2 times per 1,000 predator-steps in the test arm, 5.9 with a random fire, 4.0 with random birth
and 0.64 with the hunt going along. And where following evolves from 1 its mean over the second half was 0.91 in
the own world (by mutation alone a mean that starts at 1 must fall), about what it was from a start at 0 (0.90 and
0.91); with random birth it was lower (0.74 and 0.79).

**Other measures per arm**, both starts together, second half of the runs. Kinship among camp mates is by descent
(the chance that two camp mates descend from the same predator alive 500 steps earlier, set against that chance for
any two predators). Sorting is how much more fuel the others of its camp bring together per unit of a predator's own
fuel. "Camps that would be warmer": of the other camps within a predator's looking range, the share whose fire, with
its own fuel added, would be warmer than the fire of its camp, at the rows of the run.

| Arm | Kinship among camp mates | Sorting | Camp mates | Camps that would be warmer | The same, with room | Share with fuel under 0.05 | Fuel of those that moved |
| --- | --- | --- | --- | --- | --- | --- | --- |
| no moves | 0.42 | 5.08 | 9.5 | 0.44 | 0.37 | 0.01 | none |
| moves | 0.58 | 1.02 | 7.5 | 0.06 | 0.06 | 0.98 | 0.00 |
| moves, newcomers hunt at home (following evolves from 0) | 0.13 | 1.64 | 10.3 | 0.32 | 0.19 | 0.23 | 0.37 |
| **following held fixed at 1, newcomers hunt at home (test arm)** | 0.10 | 1.59 | 10.7 | 0.31 | 0.17 | 0.04 | 0.49 |
| the same, random fire | 0.17 | 1.17 | 8.0 | 0.47 | 0.45 | 0.71 | 0.06 |
| the same, random birth | 0.00 | 0.39 | 9.5 | 0.43 | 0.31 | 0.28 | 0.25 |
| following held fixed at 0.9, newcomers hunt at home | 0.12 | 1.66 | 10.3 | 0.32 | 0.18 | 0.22 | 0.39 |
| the same, random fire | 0.18 | 1.28 | 8.0 | 0.47 | 0.45 | 0.73 | 0.06 |
| the same, random birth | 0.00 | 0.32 | 9.1 | 0.43 | 0.34 | 0.37 | 0.17 |
| following evolves from 1, newcomers hunt at home | 0.12 | 1.66 | 10.4 | 0.32 | 0.18 | 0.19 | 0.41 |
| the same, random fire | 0.18 | 1.31 | 8.0 | 0.47 | 0.46 | 0.70 | 0.07 |
| the same, random birth | 0.00 | 0.27 | 8.8 | 0.43 | 0.36 | 0.44 | 0.13 |
| following held fixed at 1 (the hunt goes along) | 0.56 | 0.67 | 7.5 | 0.06 | 0.05 | 0.99 | 0.00 |

In the test arm kinship among camp mates was 0.10, against 0.42 with no moves; with random birth it was 0.00, as
that world is built to give.

**How to read the slopes.** For every predator in every step the world notes its fuel trait, the food its hunt can
expect, the warmth it is saved and its trait for following. A slope says how much more of a measure goes with one
unit more of fuel trait among predators that take a turn in the same step. The slopes compare predators and follow
no predator. Tests 11 and 12 read the sign of one of them, as registered; no test of statistical significance is
made on a slope or on a difference between the slopes of two arms.

**Slopes on own fuel**, the runs of both starts together, in units of the fuel's cost (0.0122 energy per step for a
fuel trait of 1). "Share": the share of the arm's predator-steps in that state (rare: mean fuel of all predators at
most 0.15; common: at least 0.25; the steps in between are in `data/judge.json`). Net is food and warmth together
less the cost.

| Arm | Rare: share | Food | Warmth | Food and warmth | Net | Common: share | Food | Warmth | Food and warmth | Net |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no moves | 1% | -2.09 | 3.17 | 1.08 | 0.08 | 98% | -1.50 | 2.50 | 1.01 | 0.01 |
| moves | 96% | -2.69 | 1.39 | -1.30 | -2.30 | 3% | -0.95 | 1.54 | 0.58 | -0.42 |
| moves, newcomers hunt at home (following evolves from 0) | 29% | -0.62 | 1.41 | 0.79 | -0.21 | 68% | -0.05 | 1.04 | 0.98 | -0.02 |
| **following held fixed at 1, newcomers hunt at home (test arm)** | 11% | -0.45 | 1.31 | 0.87 | -0.13 | 86% | 0.04 | 0.96 | 1.00 | -0.005 |
| the same, random fire | 96% | 0.06 | 0.53 | 0.59 | -0.41 | 2% | 0.10 | 0.36 | 0.46 | -0.54 |
| the same, random birth | 27% | 0.19 | 0.66 | 0.85 | -0.15 | 47% | 0.20 | 0.72 | 0.91 | -0.09 |
| following held fixed at 0.9, newcomers hunt at home | 23% | -0.53 | 1.35 | 0.81 | -0.19 | 74% | -0.04 | 1.02 | 0.99 | -0.01 |
| the same, random fire | 96% | 0.07 | 0.53 | 0.59 | -0.41 | 2% | 0.10 | 0.36 | 0.46 | -0.54 |
| the same, random birth | 51% | 0.16 | 0.66 | 0.82 | -0.18 | 20% | 0.16 | 0.69 | 0.85 | -0.15 |
| following evolves from 1, newcomers hunt at home | 19% | -0.53 | 1.35 | 0.82 | -0.18 | 77% | -0.02 | 1.01 | 0.99 | -0.01 |
| the same, random fire | 95% | 0.07 | 0.53 | 0.59 | -0.41 | 2% | 0.12 | 0.36 | 0.48 | -0.52 |
| the same, random birth | 60% | 0.13 | 0.64 | 0.77 | -0.23 | 14% | 0.15 | 0.67 | 0.82 | -0.18 |
| following held fixed at 1 (the hunt goes along) | 99% | -3.09 | 1.08 | -2.00 | -3.00 | 1% | -1.23 | 1.06 | -0.16 | -1.16 |

Where helping is rare, the net slope was below 0 in every arm with moves, also in the test arm (-0.13), in which
helping arose from nobody helping in every run. The test before this one found the same: this slope of energy on
own fuel does not by itself say whether helping arises. With the hunt going along and following held fixed at 1 the
food that goes with own fuel was lowest of all (-3.09 of the fuel's cost where helping is rare, against -0.45 with
the hunt at home).

**The slope of following on own fuel**, the five arms in which following evolves, both starts together (below 0:
those with more fuel have a lower trait for following). In brackets: the runs in which the slope is below 0 (it
counts as below 0 under -0.000001) out of the runs that have a slope in that state.

| Arm | Helping rare | In between | Common |
| --- | --- | --- | --- |
| moves (the hunt goes along) | -0.010 (29 of 40 runs) | -0.238 (11 of 13) | -0.142 (20 of 20) |
| moves, newcomers hunt at home (following evolves from 0) | -0.026 (20 of 26) | -0.024 (14 of 26) | -0.086 (34 of 38) |
| following evolves from 1, newcomers hunt at home | -0.035 (18 of 21) | -0.026 (19 of 26) | -0.065 (35 of 39) |
| the same, random fire | -0.002 (24 of 40) | 0.011 (13 of 27) | 0.011 (14 of 20) |
| the same, random birth | -0.037 (25 of 39) | -0.019 (25 of 40) | -0.022 (16 of 30) |

Tests 11 and 12 read the second and third row. The slopes are small against the range of the trait (0 to 1): where
helping is common, one unit more of fuel went with a trait for following lower by 0.09 and 0.07.

The same per start (the registered tests read the starts together). "none": no run of that start has a slope in
that state.

| Arm | Start | Helping rare | In between | Common |
| --- | --- | --- | --- | --- |
| moves (the hunt goes along) | nobody helping | -0.0071 (15 of 20 runs) | none | none |
| | everybody helping | -0.0129 (14 of 20) | -0.2377 (11 of 13) | -0.1420 (20 of 20) |
| moves, newcomers hunt at home (following evolves from 0) | nobody helping | -0.0155 (16 of 20) | -0.0043 (8 of 19) | -0.0579 (15 of 18) |
| | everybody helping | -0.0522 (4 of 6) | -0.0834 (6 of 7) | -0.1075 (19 of 20) |
| following evolves from 1, newcomers hunt at home | nobody helping | -0.0378 (18 of 20) | -0.0196 (15 of 20) | -0.0630 (15 of 19) |
| | everybody helping | 0.0103 (0 of 1) | -0.0556 (4 of 6) | -0.0659 (20 of 20) |
| the same, random fire | nobody helping | -0.0017 (14 of 20) | -0.0127 (4 of 7) | none |
| | everybody helping | -0.0033 (10 of 20) | 0.0160 (9 of 20) | 0.0108 (14 of 20) |
| the same, random birth | nobody helping | -0.0450 (13 of 20) | 0.0283 (10 of 20) | -0.0055 (4 of 10) |
| | everybody helping | -0.0257 (12 of 19) | -0.0487 (15 of 20) | -0.0250 (12 of 20) |

In the two arms of tests 11 and 12 the slope was below 0 in all six cells from nobody helping and in five of the
six from everybody helping; the one above 0 (evolving from 1, from everybody helping, helping rare) rests on a
single run.

The full tables are in `data/judge.json`: the slopes and the measures that go with them per arm, start and state
(`slopes, runs pooled`), every run's slopes where helping was rare (`slopes per run, helping rare`), warmer against
colder camps per arm and state (`camps, runs pooled`), and the runs with a slope of following below 0 per arm,
start and state (`runs in which following falls with own fuel`).

## A look outside the registration (after the verdict)

These are looks at the runs on file, made after the verdict was read. None is a registered test, each comparison
was chosen after seeing the counts, and the p-values are not corrected for the number of comparisons looked at.

**The control with random birth over time.** Means over the 20 runs of a start (at steps 10,000, 50,000, 100,000
and 200,000, and over the third and fourth quarter of the run):

| Control with random birth | Start | Fuel at four moments | Third quarter | Fourth quarter | Runs with the fourth quarter below the third |
| --- | --- | --- | --- | --- | --- |
| following held fixed at 1 | nobody helping | 0.087, 0.166, 0.241, 0.247 | 0.238 | 0.275 | 7 of 20 |
| following held fixed at 1 | everybody helping | 0.310, 0.285, 0.290, 0.277 | 0.270 | 0.275 | 10 of 20 |
| following held fixed at 0.9 | nobody helping | 0.083, 0.128, 0.120, 0.213 | 0.157 | 0.174 | 9 of 20 |
| following held fixed at 0.9 | everybody helping | 0.236, 0.182, 0.198, 0.214 | 0.189 | 0.198 | 13 of 20 |
| following evolves from 1 | nobody helping | 0.075, 0.115, 0.113, 0.131 | 0.128 | 0.132 | 12 of 20 |
| following evolves from 1 | everybody helping | 0.246, 0.217, 0.143, 0.153 | 0.152 | 0.154 | 8 of 20 |

In the control of the test arm mean fuel fell from everybody helping to 0.31 within 10,000 steps and was 0.28 at
the end (0.29 at step 100,000); from nobody helping it rose to 0.25. The mean over the fourth quarter was not below
that over the third from either start (0.238 then 0.275; 0.270 then 0.275), while in 7 and 10 of the 20 runs it
was, and from everybody helping the mean at the rows went from 0.290 at step 100,000 to 0.277 at the end. So this
look does not settle whether fuel there falls slowly: both ways of missing that the registration named stay open,
and longer runs were not made. Within a run fuel went up and
down: in 15 and 14 of the 20 runs the rows of the second half reached both 0.15 or less and 0.25 or more, so
"kept", "lost" and "in between" there describe the mean of a series that swings. Why helping was not lost there
was not tested (see "What this does not show").

**The controls with random birth, by how much predators follow.** Fuel was 0.26 and 0.27 with following held fixed
at 1, 0.17 and 0.19 held fixed at 0.9, and 0.13 and 0.15 where following evolves from 1 (the trait at 0.74 and
0.79 there). Held fixed at 1 against 0.9, a two-sided Mann-Whitney test gives p = 0.004 and 0.006; against evolving
from 1, p = 2.6e-5 and 7.4e-5. In the test with newcomers that hunt at home, the same control with following
evolving from 0 had fuel of 0.11 to 0.14 in two arms (the trait at 0.75 and 0.77 there). So in the world with
random birth, more following went with more fuel, in this batch. The arms held
fixed at 1 and at 0.9 differ in the chance of looking only.

**Held fixed at 1 against the three arms near 0.9, from nobody helping.** Helping was kept in 20 of 20 runs held
fixed at 1, against 13 held fixed at 0.9, 14 evolving from 1 (trait 0.91) and 15 evolving from 0 (trait 0.90):
Fisher's exact test p = 0.008, 0.02 and 0.047. Fuel was 0.51 against 0.32, 0.37 and 0.37 (two-sided Mann-Whitney
p = 0.0002, 0.007 and 0.002). Among the three arms near 0.9 these looks found no difference from nobody helping
(kept in 13, 14 and 15 runs; on fuel p = 0.36, 0.36 and 0.71 for the three pairs). That does not show them to be
alike: 20 runs per arm can miss a difference. From everybody helping the counts are 20 against 20, 19 and 18. The
arm held fixed at 0.9 differs from the test arm in the chance of looking only, by one tenth. The forecast had been
that this changes little. If the difference between 1 and 0.9 is more than chance, then helping can miss the bar
from nobody helping without differences among predators in following and without a history in which following has
to arise, since the arm at 0.9 has neither. That would not show that those two play no part where following
evolves. The look does not show why one tenth fewer looks would matter, and it rests on one batch of 20 runs per
arm.

**When helping arose, from nobody helping.** In each of the four arms with the hunt at home 19 or 20 of the 20
runs had fuel of 0.25 or more at some row. Half of those runs had reached it by step 60,000 held fixed at 1, by
95,000 held fixed at 0.9, by 75,000 evolving from 0 and by 70,000 evolving from 1. Runs that had reached 0.25 at
some row and ended with at most 0.15 (mean over the last 25,000 steps): 0 held fixed at 1, 4 held fixed at 0.9, 4
evolving from 0 and 3 evolving from 1. So from nobody helping the arms near 0.9 did not lack runs in which helping
arose; in several runs it rose and fell back again. Several arms were still changing at the end: mean fuel from
nobody helping was 0.26 in the third quarter and 0.38 in the fourth held fixed at 0.9, 0.34 and 0.41 evolving from
0, 0.36 and 0.39 evolving from 1, 0.48 and 0.54 held fixed at 1. Another length of run could change the counts in
either direction; none was run.

**The same arms in the batches so far.** Newcomers that hunt at home with following evolving from 0: helping kept
in 5 and 16 of 20 runs, then 11 and 14, here 15 and 18 (each batch with its own seeds; 31 of 60 from nobody helping
and 48 of 60 from everybody helping). With following held fixed at 1: 19 and 20, here 20 and 20 (39 of 40 and 40 of
40).

## Prediction against outcome

| Outcome | Forecast | What happened |
| --- | --- | --- |
| Reference holds | 96% | held |
| Test F part 1: helping arises and stays with following held fixed at 1 | 62% | yes (20 and 20 of 20) |
| Test F part 2: helping is lost with a random fire | 92% | yes (20 and 20 lost) |
| Test F part 3: helping is lost with random birth | 35% | **no** (3 and 2 lost; 8 and 11 kept) |
| Test F part 4: predators still move where helping is kept | 60% (97% given part 1) | yes (20 and 20) |
| **PASSED** | **18%** | **NOT PASSED** |
| Outside 1: where following evolves from 0, helping does not arise and stay | 93% | yes (15 and 18 kept) |
| Outside 2: test F at 0.9 (parts: 55%, 92%, 35%, 53%) | 15% | no (no, yes, no, no) |
| Outside 3: test F where following evolves from 1 (parts: 30%, 92%, 40%, 29%) | 9% | no (no, yes, no, no) |
| Outside 4: held fixed at 1, the hunt goes along: helping arises and stays | 8% | no (0 and 0 kept) |
| Outside 5: held fixed at 1, the hunt goes along: helping is lost | 75% | yes (20 and 20 lost) |
| Outside 6: fuel higher held fixed at 1 than evolving from 0 | 45% | no (from nobody helping yes; from everybody helping 0.092 apart) |
| Outside 7: fuel higher held fixed at 0.9 than evolving from 0 | 35% | no |
| Outside 8: fuel higher held fixed at 1 than evolving from 1 | 30% | no (from nobody helping yes) |
| Outside 9: fuel higher evolving from 1 than evolving from 0 | 15% | no |
| Outside 10: held fixed at 1, fuel higher with the hunt at home than with the hunt going along | 75% | yes |
| Outside 11: evolving from 0, those with more fuel follow less | 45% | yes |
| Outside 12: evolving from 1, those with more fuel follow less | 45% | yes |
| No run dies out | 90% | none died out |

**How the estimates did.** The verdict went as forecast (PASSED 18%), and the part that missed was the one given the
lowest chance (the control with random birth, 35%). When the test was proposed its chance was given as about 40%;
one outcome cannot show that an estimate was wrong, and the number is recorded here for the tally over tests. Part 1
was given 62% and held in every run. Part 3 missed by more than the earlier controls had: those sat just under the
bar for lost (fuel 0.11 to 0.14), this one had fuel of 0.26 and 0.27 and more runs kept than lost. The reckoning had
said that a setting that holds helping well may lose it more slowly in a control; whether that is what happened is
open (the look after the verdict does not settle it). At 0.9 I expected little change from 1 (55% for part 1) and
from nobody helping 13 of 20 runs kept helping against 20. Where following evolves from 1 I expected the trait to
fall to about 0.9 and the arm to look like the one evolving from 0: the trait's mean over the second half was 0.91
and the counts were close (kept in 14 and 19 against 15 and 18; the registered test does not tell the two arms
apart, which is not the same as showing them alike). Test 1 held as forecast (93%), with the arm closer to its bar
than in the two batches before.

## What this does not show

- **Why the control with random birth was not lost.** The registered test does not tell "helping holds there for
  another reason" from "it falls too slowly". The look after the verdict does not settle it: the mean of the fourth
  quarter was not below that of the third, and a slow fall is not ruled out. Two candidate reasons, if there is
  one, that were not tested. In that control one unit more of own fuel went with food and warmth worth 0.85 to 0.91
  of the fuel's cost (0.46 to 0.59 with a random fire); that compares predators of the same step and does not
  measure what a predator would gain or lose by bringing more fuel, but if helping costs little there, mutation,
  which keeps bringing in new values of fuel (half of the mutations draw a value between 0 and 1), could keep fuel
  up. And predators were still sorted somewhat by fuel there (sorting 0.39, with kinship among camp mates at
  0.00), which moves to warmer camps might bring about. Neither is shown.
- **That helping in the test arm does not need newborns near their mother.** The control had half the fuel of the
  test arm (0.26 and 0.27 against 0.51 and 0.55) and kept helping in 8 and 11 of 20 runs against 20 and 20. The
  run shows neither that it is needed nor that it is not.
- **Which of the three differences** between following held fixed at 1 and following that evolves from 0 matters.
  None of the registered readings is made; by the registered rule the four pairs are not told apart. The look at
  the arm at 0.9 is unregistered and rests on one batch.
- **That holding following fixed protects helping elsewhere.** With the hunt going along it did not (lost in every
  run). Other levels than 1 and 0.9, other fuel costs and other rates of looking were not run.
- **What the rule for the ground changes** that makes the difference at following held fixed at 1.
- **That helping holds in the test arm for the reason it holds without moves.** Kinship among camp mates was 0.10
  there against 0.42 with no moves.
- **Helping and moving in the same place at the same time.** Part 4 counts the runs with both; within such a run it
  reads means over the second half. The bar for moves is the rate of an arm in which helping is lost, which is low.
- **Traits that travel together, timing, who is there to be counted**, as in the crowding check: the slopes compare
  predators of the same step and do not follow one predator.
- **One fuel cost, one size of world, one length of run, one set of rules** for prey, warmth and places. Several
  arms were still changing at the end of the runs.
- **No level**, and nothing about PredPreyGrass itself. Following held fixed is set by hand and takes a trait away
  from evolution: a defector here cannot follow more or less than a helper does. The camps, the fire, the rule for
  moving and the ground a mover keeps are the model's.

## Decision

**Hard stop.** One attempt was registered and made. Whatever follows needs the user.

**For the explanation.** The test before this one had one setting, outside its verdict, in which helping met the
bars while predators kept moving to warmer camps: newcomers that hunt at home with following held fixed at 1. That
repeated here on new seeds (20 of 20 runs from each start), and it went together with two things. Helping was lost
there when the fire's warmth went to a random camp, and it was lost when the hunt went along with the mover. So in
this model, with every predator looking for a warmer camp every time it may, helping met the bar where a mover
keeps its hunting ground and was lost where its hunt goes along. The test is not passed, because the second control
did not lose helping: with newborns in a random camp, where kinship among camp mates by descent was 0.00, fuel over
the second half of the runs was about half that of the test arm. Why it was not lost there is open, and so is what
the nearness of newborns to their mother adds in the test arm. Where following can evolve, or is held a tenth lower,
helping missed the bar from nobody helping (13 to 15 of 20 runs) and met it from everybody helping (18 to 20); the
registered readings of why are not made.

**For PredPreyGrass:** no port and no further step is proposed. Following held fixed and the rule for the ground
are both set by hand; whether a predator could follow them or a camp enforce them, and at what cost, was not looked
at.

## Review of the write-up (Codex, gpt-6.2-sol, medium, 2027-01-01)

One full review, with the numbers of the run in a short file, and one targeted re-review. (The reviewing model is
gpt-6.2-sol and not gpt-6.3-astra as for the registration: the rule for the choice of model gives it from 50% of
the usage window.) The verdict, every part of the reference and of test F, the 12 tests outside the verdict, the
four registered readings with their condition, the numbers and the forecast table were found correct; no high
finding. Four medium findings on wording and reporting, all taken:

1. the look at the control with random birth over time said more than it holds ("found no fall", "a level reached
   from both sides", "what holds it at that level"): it now gives the comparison of the two quarters, the 7 and 10
   of 20 runs in which the fourth quarter was lower, and says that both registered ways of missing stay open;
2. the Decision said that moves to warmer camps ended helping where the hunt goes along; the two arms differ in the
   rule for the ground, so it now says what the registered reading says (helping met the bar with the hunt at home
   and was lost with the hunt going along);
3. the look at the three arms near 0.9 said they "came out alike" and drew a lead against two of the three
   candidates from it; no difference found is not a likeness shown, the third pair's p-value was missing, and the
   lead is now stated as what would follow if the difference between 1 and 0.9 is more than chance;
4. the slopes and counts per start, and where each promised table is in `data/judge.json`, were not in the write-up;
   both are added.

Low points taken as well: the criteria of part 4, of a difference in fuel and of tests 11 and 12 are given in full;
"about 0.26 from both starts" became 0.26 and 0.27; "for the reason the forecast gave" became the part given the
lowest chance; the README names the third part of the reference. The re-review found the four findings resolved
and the new table per start right against the numbers, and five points on the changed lines, all taken and not
reviewed again (wording only, no part of the verdict): "did not fall over the second half" in two places is now
the comparison of the quarters; "helping cost little there" read a comparison of predators as a cost, and is
reworded; the tally under the table per start was wrong (six of six cells below 0 from nobody helping, five of six
from everybody helping); "the trait ended at 0.91" is a mean over the second half; and the opening summary gave
part 4 as "more often" where the bar is "at least as often".
