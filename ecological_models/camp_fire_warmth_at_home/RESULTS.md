# Camp fire, warmth at home: results

## The registered test (2027-01-01): NOT PASSED

**Verdict: NOT PASSED.** The reference held. None of the three parts of test W held. With a mover that keeps its
hunting ground and is warmed by its own fuel only:

1. helping did not arise and stay (kept in 0 of 20 runs from nobody helping and in 15 of 20 from everybody helping;
   18 were needed from each start);
2. from nobody helping, fuel was not higher than with the hunt at home alone: it was lower (0.06 against 0.31);
3. in no run was helping kept together with moves at the bar (0 of 20 runs from each start; 18 needed). In the 15
   runs with helping kept, predators moved 0.23 times per 1,000 predator-steps, against a bar of 0.49.

**What was found, in short.**

- **The rule did not bring helping back.** From nobody helping, no run met the bar for helping kept under it (lost
  in 19 of 20 runs, fuel 0.06), where 11 of 20 runs met it with the hunt at home alone (fuel 0.31). From everybody helping
  it stayed in 15 of 20 runs (fuel 0.40), against 14 of 20 with the hunt at home alone (fuel 0.41).
- **Where following evolves, helping and moves at the bar did not go together under the rule.** In the three arms
  of the own world in which following evolves and the fire does not warm newcomers, no run had helping kept
  together with moves at the bar (0 of 120 runs; the registered count). In the arm in which a newcomer's offspring
  are not warmed either (outside the verdict), helping arose and stayed in 20 of 20 runs from each start (fuel
  0.53), with the trait for following at 0.02 and 0.09 moves per 1,000 predator-steps, under a fifth of the bar.
  The registration had named this possibility beforehand: the rule takes away what a mover gains and can end the
  moves. Predators still moved a little in that arm, and its rules are not those of the arm with no moves. A look
  at the runs after the verdict (below) found the runs with helping kept to be those with little following in the
  two other arms as well. That less following is the reason for the helping is not shown.
- **Following held fixed** (outside the verdict): with the hunt at home alone, helping arose and stayed in 19 and
  20 of 20 runs while predators moved 2.2 times per 1,000 predator-steps. The forecast had been that it would miss
  the bar, as it does where following evolves (11 and 14 of 20 in this batch). So that pair had nothing for the rule
  to bring back. With the rule added helping was kept in 12 and 20 of 20 runs.
- **The two control worlds of the test arm** lost helping in 20 of 20 runs from each start (random fire, random
  birth).

No framework level is claimed. Hard stop: one attempt, no retuning.

Registration: [PREREG.md](PREREG.md), code and text at `efc1079` (12:11:11), code hash `9342a11e74764cbf`. Run
2027-01-01, 12:11:17 to 12:17:52 (the 400 runs took 5.2 minutes on 30 workers, 2.51 CPU-hours; forecast about 2.2),
one attempt. The 224 tests passed first. Predators died out in none of the 400 runs, and the world's own recount
(the members per camp, the hunters per ground, and the three rules that tie ground, hearth and camp), made at every
row of every run, found no fault. The verdict stage's checks of the runs on file refused none. Command (repo root):
`ecological_models/camp_fire_warmth_at_home/run_all.sh` (Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2).
Raw output: `data/evolve.jsonl`; verdict and tables: `data/judge.json`; log: `data/run.log`. A recount from
`data/evolve.jsonl` by a separate script, written before the run and using none of the module's code, agrees with
`data/judge.json` on the verdict, on every part of the reference and of test W, on the runs kept and lost per arm
and start, on the rates of moves and the runs with helping kept and moves at the bar, and on every test outside the
verdict. It shows that the two reckonings agree on the runs on file, not that the runs are right.

**The arms.** Every run has hunting on the camp's own ground, 14 places per camp and the fuel cost of 1.90 (times
the warmth a helper gives itself). Ten arms, from each of two starts (nobody helps, everybody helps) 20 runs of
200,000 steps:

- **no moves**; **moves** (the screen's following: a predator with the evolving trait `move` looks at a camp near by
  now and then and moves there if the fire would be warmer and the camp has room; its hunt goes along and the fire
  warms it); **moves, hunt at home** (the rule of the test before this one: a mover keeps, for life, the hunting
  ground of the camp it started in). These three are the reference.
- **moves, hunt at home, own fuel only** (the test arm): besides, the fire of a camp does not warm a predator that
  moved in. It is warmed by what its own fuel gives, whatever burns in the fire; its fuel still burns in that fire
  and warms the members. The children it has in the camp are members.
- the test arm's two control worlds: **random fire** and **random birth**;
- **moves, own fuel only** (the rule for warmth without the rule for the hunt: the hunt goes along);
- **offspring not warmed either**: as the test arm, and a child that starts in its mother's camp takes her hearth;
- **following fixed, hunt at home** and **following fixed, hunt at home, own fuel only**: every predator has `move`
  1 and the trait does not mutate.

A run's fuel is its mean over the second half. Helping is **kept** in a run with fuel of at least 0.25 and **lost**
with at most 0.15; a count needs 18 of 20 runs.

### Reference: held

| Part | Outcome |
| --- | --- |
| 1. Without moves helping arises and stays | yes: kept in 20 of 20 runs from each start (fuel 0.51 and 0.52) |
| 2. With moves to warmer camps helping is lost | yes: lost in 20 of 20 runs from each start (fuel 0.006 and 0.006) |
| 3. Fuel is lower there than with no moves | yes: the means differ by 0.50 and 0.51, p = 3.4e-8 from each start |
| 4. With the hunt at home alone helping does not arise and stay | yes: kept in 11 of 20 runs from nobody helping and in 14 of 20 from everybody helping (lost in 8 and 4) |

The hunt at home alone kept helping in 5 and 16 of 20 runs in the test before this one, with other seeds; here in
11 and 14. Fuel was 0.31 and 0.41 (there 0.20 and 0.44).

### Test W, warmth at home: all three parts missed

| Part | Outcome |
| --- | --- |
| 1. Helping arises and stays | no: kept in 0 of 20 runs from nobody helping (lost in 19) and in 15 of 20 from everybody helping (lost in 5) |
| 2. From nobody helping, fuel is higher than with the hunt at home alone | no: 0.060 against 0.308, lower by 0.248 (the registered one-sided test for "higher": p = 1.0) |
| 3. In at least 18 of 20 runs from each start helping is kept and predators move at least as often as in the arm with moves | no: 0 and 0 runs. The bar was 0.48 and 0.49 moves per 1,000 predator-steps; in the 15 runs with helping kept the moves averaged 0.23 and none reached the bar |

### By the registered reading

The registration listed four readings of a miss. The outcome is the second: *helping does not arise and stay in the
test arm, and does in the arm in which offspring keep the hearth* (20 of 20 runs from each start there). The
registration called that a lead and not a cause: the offspring arm changes more than the warmth, and it is outside
the verdict. The runs add a limit to it. In the offspring arm the third part of test W failed: helping arose and
stayed there while predators hardly moved (0.09 moves per 1,000 predator-steps, with the trait `move` at 0.02). So
in that arm helping went together with very little following. It does not show helping next to moves to warmer
camps at the registered bar.

The registered statement that the fire's warming of newcomers is *not needed* for the loss was kept for one outcome
only: helping lost at the bars in the test arm and in the offspring arm. That did not happen (the test arm lost
helping in 19 and in 5 of 20 runs; the offspring arm in none). The statement is not made.

## Tests outside the verdict (registered, no effect on the verdict)

| Test | Outcome |
| --- | --- |
| 1. The screen's four checks on the test arm | no: helping met the bar in 0 of 20 runs from nobody helping and in 15 of 20 from everybody helping (18 needed); it was lost in 20 of 20 runs from each start with a random fire and with random birth |
| 2. Helping is lost in the test arm | no: lost in 19 of 20 runs from nobody helping and in 5 of 20 from everybody helping |
| 3. Test arm: fuel from everybody helping higher than with the hunt at home alone | no: 0.404 against 0.409 |
| 4. Test arm: predators move at least as often as with the hunt at home alone | no: 1.75 and 0.61 moves per 1,000 predator-steps against 2.21 and 2.15 |
| 5. Test W on the arm with the rule for warmth alone | no. Part 1 no (kept in 0 and 11 of 20 runs); part 2 no (from nobody helping 0.0065 against 0.0063 in the arm with moves); part 3 no (0 and 0 runs) |
| 6. Helping is lost in that arm | no: lost in 20 of 20 runs from nobody helping and in 8 of 20 from everybody helping |
| 7. Test W on the arm in which offspring are not warmed either | no. Part 1 yes (kept in 20 of 20 runs from each start); part 2 yes (from nobody helping 0.529 against 0.308, p = 9.0e-5); part 3 no (0 and 0 runs: 0.09 moves per 1,000 predator-steps against a bar of 0.48 and 0.49) |
| 8. Helping is lost in that arm | no: lost in no run |
| 9. Following held fixed: with the hunt at home alone helping does not arise and stay | no: kept in 19 and 20 of 20 runs |
| 10. Test W on the fixed arm with the rule | no. Part 1 no (kept in 12 and 20 of 20 runs; lost in 6 and 0); part 2 no (from nobody helping 0.384 against 0.508); part 3 no (12 and 20 runs; every run with helping kept had moves above the bar) |
| 11. Helping is lost in that arm | no |
| 12. Slopes where helping is rare, test arm (a to e) | a yes, b yes, c no, d yes, e yes |
| 13. The same, the rule for warmth alone | a yes, b no, c no, d yes, e yes |
| 14. The same, offspring not warmed either | a yes, b yes, c no, d yes, e yes |
| 15. The same, following held fixed | a yes, b yes, c no, d yes, e yes |

The readings: a. the warmth that goes with own fuel is higher than in the arm without the rule for warmth; b. food
and warmth together rise with own fuel; c. helping pays in energy (net above 0); d. those warmed by their own fuel
only have less fuel; e. the warmth that goes with own fuel is above what the fires would give. Readings a and e hold
in part by the rule itself (see the registration).

**The rule for warmth alone** (the hunt goes along). From nobody helping no run met the bar for helping kept (fuel
0.006, as in the arm with moves). From everybody helping it stayed in 11 of 20 runs (fuel 0.28), where it stayed in none with moves
and no rule (fuel 0.006). By the registered method that difference counts (means 0.27 apart, p = 1.6e-5); it is not
one of the registered tests, which read part 2 from nobody helping. In the 11 runs with helping kept predators moved
0.16 times per 1,000 predator-steps.

**Following held fixed.** Test 9 was there to check that the pair had something to bring back. It had not: with the
hunt at home alone and `move` fixed at 1, helping arose and stayed in 19 and 20 of 20 runs, at 2.2 moves per 1,000
predator-steps. With the rule added, from nobody helping it was kept in 12 of 20 runs and lost in 6 (fuel 0.38
against 0.51; the registered one-sided test for "higher" gives p = 0.29), and from everybody helping in 20 of 20
(fuel 0.59 against 0.55: by the registered method p = 6e-7, but the means are 0.05 apart where 0.10 was needed;
like the comparison for the rule for warmth alone above, this one from everybody helping is not among the
registered tests). So in this pair helping did not meet the bar with the rule either, and from nobody helping
fewer runs had it.

## Reported measures (registered, not part of the verdict)

**Per arm.** Each cell gives the runs from nobody helping and from everybody helping, second half of the runs.
`move` is the trait for following (0 to 1). "Kept with moves at the bar": the runs in which helping was kept and
the run's moves were above 0 and at least the rate of the arm with moves from the same start (0.48 and 0.49 per
1,000 predator-steps).

| Arm | Kept | Lost | Fuel | `move` | Moves per 1,000 predator-steps | The same in the runs with helping kept | Kept with moves at the bar | Predators | Share of camps full |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no moves | 20, 20 | 0, 0 | 0.511, 0.516 | 0.00, 0.00 | 0.00, 0.00 | 0.00, 0.00 | 0, 0 | 1323, 1318 | 0.10, 0.10 |
| moves | 0, 0 | 20, 20 | 0.006, 0.006 | 0.65, 0.67 | 0.48, 0.49 | none, none | 0, 0 | 1001, 1002 | 0.02, 0.02 |
| moves, hunt at home | 11, 14 | 8, 4 | 0.308, 0.409 | 0.90, 0.91 | 2.21, 2.15 | 2.23, 2.11 | 11, 14 | 1251, 1320 | 0.20, 0.24 |
| **moves, hunt at home, own fuel only (test arm)** | 0, 15 | 19, 5 | 0.060, 0.404 | 0.79, 0.24 | 1.75, 0.61 | none, 0.23 | 0, 0 | 1048, 1255 | 0.08, 0.10 |
| the same, random fire | 0, 0 | 20, 20 | 0.058, 0.064 | 0.91, 0.91 | 5.26, 5.34 | none, none | 0, 0 | 1063, 1064 | 0.03, 0.03 |
| the same, random birth | 0, 0 | 20, 20 | 0.053, 0.053 | 0.28, 0.26 | 1.45, 1.34 | none, none | 0, 0 | 1124, 1126 | 0.02, 0.02 |
| moves, own fuel only (the hunt goes along) | 0, 11 | 20, 8 | 0.006, 0.279 | 0.64, 0.28 | 0.49, 0.30 | none, 0.16 | 0, 0 | 1000, 1168 | 0.02, 0.06 |
| moves, hunt at home, offspring not warmed either | 20, 20 | 0, 0 | 0.529, 0.529 | 0.02, 0.02 | 0.09, 0.09 | 0.09, 0.09 | 0, 0 | 1317, 1323 | 0.10, 0.11 |
| following fixed, hunt at home | 19, 20 | 0, 0 | 0.508, 0.546 | 1.00, 1.00 | 2.23, 2.15 | 2.20, 2.15 | 19, 20 | 1395, 1416 | 0.28, 0.29 |
| following fixed, hunt at home, own fuel only | 12, 20 | 6, 0 | 0.384, 0.595 | 1.00, 1.00 | 2.32, 2.17 | 2.25, 2.17 | 12, 20 | 1203, 1300 | 0.17, 0.21 |

Kept and lost do not add up to 20 where a run lay in between (fuel above 0.15 and below 0.25).

**How to read the slopes.** For every predator in every step the world notes its fuel trait, the food its hunt can
expect, the warmth it is saved and what the fire of its camp would save it. A slope says how much more of a measure
goes with one unit more of fuel trait among predators that take a turn in the same step. The slopes compare
predators and follow no predator. Tests 12 to 15 above read the sign or the order of some of them, as registered;
no test of statistical significance is made on a slope or on a difference between the slopes of two arms.

**Slopes where helping is rare**, the runs from nobody helping together, in units of the fuel's cost (0.0122 energy
per step for a fuel trait of 1). "Helping rare in": the share of the arm's predator-steps with mean fuel of all
predators at most 0.15. "An outsider misses": what the fire of its camp would give an outsider less what its own
fuel gives, per outsider-step, in the same unit.

| Arm | Helping rare in | Food | Warmth | Fire | Food and warmth | Net | Members of its camp | Being an outsider | Outsiders | Guests | An outsider misses |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no moves | 3% | -1.94 | 3.07 | 3.07 | 1.14 | 0.14 | 2.02 | 0.000 | 0% | 0% | none |
| moves | 100% | -2.63 | 1.46 | 1.46 | -1.17 | -2.17 | 3.64 | 0.000 | 0% | 0% | none |
| moves, hunt at home | 56% | -0.63 | 1.42 | 1.42 | 0.78 | -0.22 | 3.45 | 0.000 | 0% | 19% | none |
| **moves, hunt at home, own fuel only (test arm)** | 95% | -0.92 | 1.64 | 1.60 | 0.71 | -0.29 | 3.71 | -0.149 | 16% | 16% | 0.52 |
| the same, random fire | 100% | 0.07 | 0.53 | 0.53 | 0.60 | -0.40 | -0.04 | -0.019 | 35% | 35% | 0.24 |
| the same, random birth | 100% | -0.08 | 0.57 | 0.57 | 0.50 | -0.50 | 1.52 | -0.026 | 12% | 12% | 0.31 |
| moves, own fuel only (the hunt goes along) | 100% | -2.60 | 1.56 | 1.56 | -1.04 | -2.04 | 3.44 | -0.040 | 4% | 0% | 0.22 |
| moves, hunt at home, offspring not warmed either | 7% | -1.29 | 2.21 | 2.14 | 0.92 | -0.08 | 3.08 | -0.299 | 26% | 10% | 0.46 |
| following fixed, hunt at home | 18% | -0.45 | 1.31 | 1.31 | 0.86 | -0.14 | 3.43 | 0.000 | 0% | 23% | none |
| following fixed, hunt at home, own fuel only | 51% | -0.69 | 1.49 | 1.44 | 0.79 | -0.21 | 3.61 | -0.175 | 22% | 22% | 0.56 |

Three things stand out. Apart from the readings a to e they are not registered, and none is a test of a
difference:

- **The warmth that goes with own fuel rose little under the rule.** In the test arm one unit more of own fuel
  went with 1.64 costs of warmth, against 1.42 with the hunt at home alone and 3.07 with no moves. With the rule for
  warmth alone it was 1.56 against 1.46. Only in the offspring arm did it come closer to the arm with no moves
  (2.21). The registration had said that this slope rises in part by the rule itself.
- **The food slope was lower with the rule than without** in the test arm (-0.92 against -0.63) and in the fixed
  pair (-0.69 against -0.45), so food and warmth together came out no higher (0.71 against 0.78; 0.79 against
  0.86).
- **Net was below 0 in every arm with moves**, also in the two in which helping arose from nobody helping in nearly
  every run (-0.08 in the offspring arm, -0.14 with following fixed and the hunt at home). So this slope of energy
  on own fuel, taken where helping is rare, does not by itself say whether helping arises. These figures come from
  different parts of the runs: helping was rare in 95% of the test arm's predator-steps and in 7% of the offspring
  arm's.

The full tables (every state and start, warmer against colder camps, every run's slopes) are in `data/judge.json`.

## A look outside the registration (after the verdict)

These are looks at the runs on file, made after the verdict was read. None is a registered test, and each
comparison was chosen after seeing the counts.

**Helping and following across runs.** Where following evolves and the fire does not warm newcomers, most runs
from everybody helping were of one of two kinds (one run of the arm with the rule for warmth alone lay in between
and is in neither column):

| Arm, from everybody helping | Runs with helping kept | their `move` | their moves per 1,000 | Runs with helping lost | their `move` | their moves per 1,000 |
| --- | --- | --- | --- | --- | --- | --- |
| test arm | 15 | 0.06 | 0.23 (at most 0.39) | 5 | 0.80 | 1.74 |
| the rule for warmth alone | 11 | 0.04 | 0.16 (at most 0.26) | 8 | 0.62 | 0.48 |
| offspring not warmed either | 20 | 0.02 | 0.09 (at most 0.12) | 0 | | |

With the hunt at home alone there was no such split: `move` was 0.92 in the 14 runs with helping kept and 0.88 in
the 4 with helping lost. The table compares runs. It cannot say which came first in a run: following may have
stayed low because helping stayed (under the rule a move away from a warm fire costs the mover the others' share of
it), or helping may have stayed because following stayed low, or both.

**Over time, means over the 20 runs of a start** (at steps 5,000, 20,000, 70,000 and 200,000):

| Arm and start | `move` | Fuel |
| --- | --- | --- |
| test arm, from nobody helping | 0.19, 0.73, 0.78, 0.81 | 0.06, 0.05, 0.05, 0.06 |
| test arm, from everybody helping | 0.05, 0.10, 0.24, 0.26 | 0.76, 0.46, 0.41, 0.37 |
| hunt at home alone, from nobody helping | 0.34, 0.77, 0.86, 0.91 | 0.06, 0.07, 0.14, 0.36 |
| offspring not warmed either, from nobody helping | 0.16, 0.19, 0.06, 0.02 | 0.12, 0.44, 0.51, 0.53 |

In the test arm from nobody helping following rose early and fuel stayed low throughout. In the offspring arm
following rose briefly (to 0.29 at step 10,000) and then fell as fuel rose. Several arms were still moving at the
end of the runs: with the hunt at home alone, from nobody helping, mean fuel was 0.27 in the third quarter and 0.34
in the last; with following fixed and the rule 0.36 and 0.41; in the test arm from everybody helping it fell from
0.41 to 0.40 while `move` crept up. Another length of run could change the counts in either direction; none was run.

**Fuel from nobody helping was lower with the rule than without.** The registered test asked only whether it was
higher. A two-sided test made afterwards on the same runs (Mann-Whitney) gives p = 6e-7 for the test arm against
the hunt at home alone (0.06 against 0.31; helping kept in 0 against 11 of 20 runs, Fisher's exact test p = 0.0001).
The two arms differ in the rule for warmth only, so in this model, in this batch, adding that rule went with less
helping from nobody helping. Which of the things the rule changes does that is not shown. In the fixed pair the
count of runs points the same way (12 against 19 of 20, p = 0.02). The mean fuel is lower there too (0.38 against
0.51), but a two-sided test on fuel gives p = 0.58: it does not establish a difference in fuel.

**Following that evolves against following held fixed, with the hunt at home alone.** Helping was kept in 19 and 20
of 20 runs with `move` fixed at 1, against 11 and 14 where `move` evolves (Fisher's exact test p = 0.008 and 0.02),
at similar mean rates of moves over the second half (2.23 and 2.15 per 1,000 predator-steps against 2.21 and 2.15).
The registration compares helping and fuel of the fixed arms within their pair only, because the two worlds differ
in more than one way: with `move` fixed every predator follows alike and from the first step on; where it evolves
it starts at 0, rises over tens of thousands of steps and differs between predators. Similar rates over the second
half do not make the histories of moving, or the chances to find a warmer camp, the same. The fixed arm also has no
control worlds of its own. So this is a lead and nothing more: in this batch, helping and frequent moves to warmer
camps went together at the bars where newcomers hunt at home and following is held fixed at 1. The look cannot say
whether that comes from everybody following alike, from following that cannot evolve, from the different start, or
from something else.

## Prediction against outcome

| Outcome | Forecast | What happened |
| --- | --- | --- |
| Reference holds (parts 1 to 3: 96%; part 4: 97%) | 93% | held |
| Test W part 1: helping arises and stays | 30% | no (0 and 15 of 20) |
| Test W part 2: fuel from nobody helping higher than with the hunt at home alone | 45% | no (lower: 0.06 against 0.31) |
| Test W part 3: helping kept with moves at the bar in 18 of 20 runs | 8% | no (0 and 0) |
| **PASSED** | **6%** | **NOT PASSED** |
| Outside 1: the screen's four checks on the test arm | 10% | no |
| Outside 2: helping is lost in the test arm | 3% | no (19 and 5 lost) |
| Outside 3: fuel from everybody helping higher than with the hunt at home alone | 4% | no |
| Outside 4: predators move at least as often as with the hunt at home alone | 12% | no |
| Outside 5: test W on the arm with the rule for warmth alone (parts: 7%, 20%, 2%) | 2% | no (no, no, no) |
| Outside 6: helping is lost in that arm | 50% | no (20 and 8 lost) |
| Outside 7: test W on the arm in which offspring are not warmed either (parts: 55%, 60%, 14%) | 13% | no (yes, yes, no) |
| Outside 8: helping is lost in that arm | 3% | no |
| Outside 9: following held fixed, the hunt at home alone misses the bar | 92% | **no: it met the bar (19 and 20)** |
| Outside 10: test W on the fixed arm with the rule (parts: 15%, 30%, 14%) | 12% | no (no, no, no) |
| Outside 11: helping is lost in that arm | 15% | no |
| Outside 12, test arm: a / b / c / d / e (75 / 75 / 45 / 75 / 80%) | | yes / yes / no / yes / yes |
| Outside 13, the rule for warmth alone (75 / 30 / 10 / 70 / 75%) | | yes / no / no / yes / yes |
| Outside 14, offspring not warmed either (88 / 80 / 55 / 75 / 85%) | | yes / yes / no / yes / yes |
| Outside 15, following held fixed (75 / 70 / 35 / 60 / 70%) | | yes / yes / no / yes / yes |
| No run dies out | 88% | none died out |

**How the estimates did.** The verdict went as forecast (PASSED 6%). When the test was proposed its chance was
given as about 35%, without bars and without a condition on moving; one outcome cannot show that an estimate was
wrong, and the number is recorded here for the tally over tests. Part 2 was given 45% and missed, which that
forecast allows for. Its direction was not forecast at all: fuel was lower with the rule, where my reckoning for
part 1 argued that the rule should raise the count of runs with helping. Test 9 was given 92% and failed: holding
following fixed was expected to leave the hunt at home short of the bar, as it is where following evolves, and it
did not. The registration reckoned that a pass needs helping and moving at once and that the rule can lower the
moves; in the arms in which following evolves, the runs with helping kept had few moves (low, not none), which is
in line with that. Reading c (helping pays in energy where it is rare) was forecast at 45%, 10%, 55% and 35%
and held in none of the four arms.

## What this does not show

- **Why helping did not meet the bar from nobody helping under the rule.** No arm separates the things the rule changes (see "What the rule
  changes besides" in the registration): a newcomer that brings fuel warms the members of the camp it joined and
  gets nothing from their fire beyond what its own fuel gives; a move costs a member the others' share of its
  fire; the children a newcomer has in the camp are members; what being an outsider
  costs depends on its own fuel. Any of these, or several, can be behind the lower fuel from nobody helping.
- **That less following is why helping stayed** where it stayed under the rule. Runs were compared after the
  verdict; the direction is open, and no arm held following low by hand.
- **That the warmth newcomers take is not needed for the loss.** The registered statement to that effect needed
  helping lost at the bars in the test arm and in the offspring arm, which did not happen (and it would not have
  ruled out that this warmth adds to the loss). The test shows that
  taking the fire's warmth from newcomers, in this one way, did not bring helping back at the registered bars. Another way of doing it (a fire that warms a newcomer after a time, or by the fuel it brings; predators
  that move by what they would themselves be saved) was not run.
- **Anything firm about following held fixed.** The comparison with the arms in which following evolves is not
  registered; the fixed arms have no control worlds; similar rates of moves over the second half are not the same
  history of moving; and some arms were still changing at the end of the runs.
- **Helping and moving in the same place at the same time.** Part 3 counts runs; within a run it reads means over
  the second half.
- **That predators "still move" in any strong sense where the bar is met.** The bar is the rate of the arm in which
  helping is lost, which is low, and the moves there are not of the same kind: where the camps are about equally
  cold few looks find a warmer fire (the registered limits of part 3).
- **Traits that travel together, timing, who is there to be counted**, as in the crowding check: the slopes compare
  predators of the same step and do not follow one predator.
- **One fuel cost, one size of world, one length of run, one set of rules** for prey, warmth and places.
- **No level**, and nothing about PredPreyGrass itself: the camps, the fire, the rule for moving, the ground and the
  hearth a mover keeps are the model's, and the two rules for newcomers are set by hand.

## Decision

**Hard stop.** One attempt was registered and made. Whatever follows needs the user.

**For the explanation.** The test before this one left open what the sharing of warmth with newcomers does. Here
the fire's warmth was taken from newcomers by hand. That did not bring helping back next to moves to warmer camps
at the registered bars: from nobody helping there was less helping than with the hunt at home alone, and in the
arms in which following evolves, the runs in which helping stayed or came back under the rule (from everybody
helping; in the arm in which a newcomer's offspring are not warmed either) had few moves, below the bar. With
following held fixed that does not hold: there 12 and 20 runs kept helping under the rule with moves above the bar,
short of 18 from nobody helping. Two settings seen so far had helping at the bars while predators kept moving to
warmer camps more often than in the arm with moves. Both are outside any verdict: the arm of the test before this one in which a newcomer's
offspring keep her hunting ground (20 of 20 runs from each start at 1.4 moves per 1,000 predator-steps; helping was
lost there with a random fire, and the control with random birth missed its bar), and, here, the hunt at home with
following held fixed at 1 (19 and 20 of 20 runs at 2.2 moves; no control worlds were run, and what about fixed
following matters is open). These are two examples, not a count over all earlier follow-ups, and the earlier test
read the moves as a rate over all runs of a start where this one counts runs. Neither is explained.

**For PredPreyGrass:** no port and no further step is proposed. Both rules for newcomers are set by hand; whether
a predator could follow them or a camp enforce them, and at what cost, was not looked at.

## Review of the write-up (Codex, gpt-6.3-astra, medium, 2027-01-01)

One full review, with the numbers of the run in a short file, and one targeted re-review. The verdict, every part
of the reference and of test W, the 15 tests outside the verdict, the 20 readings of the slopes and the forecast
table were found correct against the numbers; no high finding. Seven medium findings on wording, all taken:

1. the statement that helping was kept only where following had nearly stopped was too broad: it now names the
   arms in which following evolves, and keeps the registered count (0 of 120 runs with helping kept and moves at
   the bar) apart from the look after the verdict; with following held fixed it does not hold, and the text says so;
2. few moves are not no moves: the offspring arm is no longer called "the arm with no moves again", and "does not
   show helping next to moves" now says "at the registered bar";
3. two comparisons of fuel from everybody helping (the rule for warmth alone; the fixed pair) are marked as not
   among the registered tests;
4. following held fixed against following that evolves: "the same rate" became "similar mean rates over the second
   half", and the look no longer suggests why the two differ;
5. "two settings so far" is given as two examples, with the different ways of reading the moves noted;
6. "How the estimates did" read more into two forecasts than they hold (a forecast of 45% allows for a miss; no
   chance had been given to fuel being lower);
7. "gives warmth and gets none" (a newcomer keeps what its own fuel gives) and the sentence that the rules could
   not be followed or enforced at no cost (not looked at) were corrected.

Low points taken as well: "never arose" became "no run met the bar"; a highest value from the look after the
verdict was taken out of the table of test W; the slopes are said to be read, not tested; the one run in between
is named; a p of 0.58 "does not establish a difference"; the registered limits of part 3 are listed under "What
this does not show". The re-review found three of these still too strong in the closing sections (the restriction
to arms in which following evolves and "at the registered bar" in the Decision; the two forecasts; "can end the
moves" where the runs show few moves) and two low points; all were corrected after it and not reviewed again.
