# Camp fire, the random-birth control in runs five times as long: results

## The registered test (2027-01-01): HOLDS

**Verdict: HOLDS.** The reference held, and parts 1, 2 and 4 of test L held (part 3, the other outcome, did not).
With hunting on the own ground, newcomers that keep hunting at home and following held fixed at 1 for every
predator, in runs of 1,000,000 steps read over their second half:

1. in the tested setting helping was kept in 20 of 20 runs from nobody helping and in 20 of 20 from everybody
   helping (fuel 0.55 and 0.55);
2. with a random fire it was lost in 20 of 20 runs from each start (fuel 0.06);
3. with newborns in a random camp it was **lost in no run** (18 of 20 from each start would have been outcome
   FALLS);
4. with newborns in a random camp helping **held** by the three registered parts: fuel was above the bar for lost
   (0.15) in 20 of 20 runs from each start (fuel 0.27 and 0.26); from rows 21 to 40 to the last fifth of the runs
   the mean fuel changed by -0.010 and +0.003, where a fall of 0.05 or more would have failed; and fuel was 0.21 and
   0.19 above the random fire's (p = 3.4e-8 from each start; 0.10 needed).

**What was found, in short.**

- **The miss of the test before came back on new seeds.** Over rows 21 to 40, the rows that test read, helping with
  newborns in a random camp was lost in 1 and 3 of 20 runs (there: 3 and 2), kept in 8 and 10 (there: 8 and 11),
  with fuel 0.26 and 0.27 (there: 0.26 and 0.27).
- **Five times the length did not bring the loss.** Over steps 500,001 to 1,000,000 no run of that control had fuel
  at or below 0.15; the lowest run stood at 0.17. The mean fuel over the last fifth differed by -0.010 and +0.003
  from that over rows 21 to 40, and neither a fall nor a rise was shown (tests 3 and 4 outside the verdict). So, by
  the registered bars, the miss of the test before was not a matter of runs that were five times too short.
- **Helping there is not kept at the screen's bar either.** Over the second half it was kept (fuel at least 0.25)
  in 13 and 8 of 20 runs and lay between the bars in 7 and 12. Its level, 0.26, is about half that of the tested
  setting (0.55; the difference is 0.28 and 0.29, test 7 outside the verdict) and about four times the random
  fire's (0.06).
- **What holds it there was not tested.** Among predators of the same step in that control, more own fuel went with
  a lower balance of food and warmth, by 0.14, 0.12 and 0.06 of the fuel's cost where helping was rare, between and
  common (test 8 outside the verdict; a comparison of predators, not a cost measured by changing one). The
  registration named two things this run cannot tell apart: fuel that keeps arising by mutation against a small
  loss, and a return on fuel that the control leaves in place.
- **A look after the verdict** (below, not registered): in that control fuel swings within every run. In all 40
  runs the rows of the second half went both to 0.15 or less and to 0.25 or more: in every run the lowest row was
  at most 0.13 and the highest at least 0.399, and on average over the runs they were 0.06 and 0.50. The level of
  0.26 is a mean over such swings, not a steady level. What drives them was not looked at.

No framework level is claimed. Hard stop: one attempt, no retuning.

Registration: [PREREG.md](PREREG.md), code and text at `10d8599`, code hash `1f8860175099a11f`. Run 2027-01-01,
15:15:41 to 15:24:51 (the 120 runs took 8.9 minutes on 30 workers, 4.22 CPU-hours; forecast about 7 minutes and
about 3 CPU-hours: a run took 127 CPU-seconds with 30 runs at a time, against 71 to 74 with 12 in the rehearsal),
one attempt. The 66 tests passed first. Predators died out in none of the 120 runs, and the world's own recount
(the members per camp, the hunters per ground, every predator's hearth), made at every row of every run, found no
fault. The verdict stage's checks of the runs on file refused none. Command (repo root):
`ecological_models/camp_fire_random_birth_length/run_all.sh` (Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy
1.16.2). Raw output: `data/evolve.jsonl`; verdict and tables: `data/judge.json`; log: `data/run.log`. A recount
from `data/evolve.jsonl` by a separate script, written before the run and using none of the module's code, agrees
with `data/judge.json` on the verdict, on the reference and every part of test L, on the runs kept, lost and above
the bar per setting, start and window, on the changes of fuel and both p values of the paired test (computed by
hand there), on the differences in fuel between settings, on the counts per fifth and on every test outside the
verdict. No run's fuel over a window was within the rounding of the rows on file (0.0005) of a bar. The recount
shows that the two reckonings agree on the runs on file, not that the runs are right.

**The settings.** Every run has hunting on the camp's own ground, 14 places per camp, the fuel cost of 1.90 (times
the warmth a helper gives itself), newcomers that keep hunting on the ground they started on, and following held
fixed at 1: each step, with chance 1 in 75, a predator looks at one camp drawn among the 49 within 3 camps of its
own (its own among them) and moves there if it is another camp, the fire there would be warmer and the camp has
room; the habit does not mutate. Fuel mutates at birth. Three settings, from each of two
starts (nobody helps, everybody helps) 20 runs of 1,000,000 steps, a row every 5,000 steps:

- **the tested setting** of the test before ([`../camp_fire_fixed_following`](../camp_fire_fixed_following/RESULTS.md)):
  the fire warms the helper's camp and newborns start in or next to their mother's camp;
- **random fire**: a helper keeps its own warmth; the warmth it would give its camp goes to a camp drawn at random
  each step;
- **random birth**: newborns start in a camp drawn at random, which is then their ground.

A run's fuel over a window is the mean of its rows there. Helping is **kept** with fuel of at least 0.25 and
**lost** with at most 0.15; a count needs 18 of 20 runs. The windows: rows 21 to 40 (steps 100,001 to 200,000, what
the test before read), the second half (rows 101 to 200) and the last fifth (rows 161 to 200).

### Reference: held

| Part | Outcome |
| --- | --- |
| With random birth helping is again not lost at the bar over rows 21 to 40 (lost in fewer than 18 of 20 runs from at least one start) | yes: lost in 1 of 20 runs from nobody helping and in 3 of 20 from everybody helping; kept in 8 and 10; in between in 11 and 7 (fuel 0.264 and 0.269) |

### Test L, the second half of the runs: parts 1, 2 and 4 held

| Part | Outcome |
| --- | --- |
| 1. In the tested setting helping is kept | yes: kept in 20 of 20 runs from each start (fuel 0.546 and 0.547) |
| 2. With a random fire helping is lost | yes: lost in 20 of 20 runs from each start (fuel 0.061 and 0.061) |
| 3. With random birth helping is lost | **no**: lost in 0 of 20 runs from each start (18 needed) |
| 4a. With random birth fuel is above the bar for lost in at least 18 of 20 runs from each start | yes: 20 and 20 runs (fuel 0.267 and 0.255; kept in 13 and 8, in between in 7 and 12) |
| 4b. With random birth the mean fuel over the last fifth is less than 0.05 below that over rows 21 to 40, from each start | yes: 0.264 to 0.254 from nobody helping (-0.010) and 0.269 to 0.272 from everybody helping (+0.003) |
| 4c. Fuel is higher with random birth than with a random fire, from each start (p below 0.01, means at least 0.10 apart) | yes: the means differ by 0.206 and 0.195, p = 3.4e-8 from each start |
| 4. With random birth helping holds (4a, 4b and 4c) | **yes** |

### By the registered reading

The registration said what HOLDS would mean: "with newborns in a random camp helping is still there over steps
500,001 to 1,000,000 in at least 18 of 20 runs from each start, its mean level over the last fifth of the run is
less than 0.05 below its level at the length of the test before, and it is at least 0.10 above the level with a
random fire in the same batch; while the tested setting keeps helping and the random fire loses it. The miss of the
test before would then not be a matter of runs that were five times too short. In this setting, helping at that
level would not need newborns to start in or next to their mother's camp." That is the outcome.

It also said what HOLDS would not show, and each point stands: what holds helping there; that it stays there for
good (part 4b reads an observed change of 20 runs, without a margin of error, and nothing is said beyond 1,000,000
steps); that helping arises and stays there by the screen's bar (it does not: test 5 below); a level, or a design
for PredPreyGrass. The random fire is the screen's control in the world where newborns start near their mother; a
world with both a random fire and random birth was not run.

The test before stays not passed: it was registered at 200,000 steps, and its part 3 asked that helping be lost
with random birth. By the bars above, runs five times as long did not bring the loss that part asked for; a fall
slower than those bars can see stays possible.

## Tests outside the verdict (registered, no effect on the verdict)

| Test | Outcome |
| --- | --- |
| 1. Rows 21 to 40, the tested setting: helping arises and stays | holds: kept in 19 of 20 runs from nobody helping (in the one run lost there fuel averaged 0.09 over rows 21 to 40, stood at 0.285 at row 40 and averaged about 0.54 over each later fifth) and in 20 of 20 from everybody helping |
| 2. Rows 21 to 40, random fire: helping is lost | holds: lost in 20 of 20 runs from each start |
| 3. With random birth a fall of fuel is shown, from each start | does not hold: changes of -0.010 and +0.003; p of a fall 0.27 and 0.45 |
| 4. With random birth a rise of fuel is shown, from each start | does not hold: p of a rise 0.74 and 0.57 |
| 5. With random birth helping is kept at the bar over the second half | does not hold: kept in 13 and 8 of 20 runs (18 needed) |
| 6. In the tested setting a fall of fuel is shown, from each start | does not hold: changes of +0.053 and -0.003 (from nobody helping the mean over rows 21 to 40, 0.493, was below that over the last fifth, 0.546; p of a rise 0.011, not below 0.01) |
| 7. Fuel is lower with random birth than in the tested setting, from each start | holds: the means differ by 0.279 and 0.292, p = 3.4e-8 from each start |
| 8. With random birth more own fuel goes with a lower balance of energy, in every state that has a slope | holds: food and warmth less the fuel's cost, per unit of own fuel, -0.145, -0.116 and -0.061 of the fuel's cost where helping is rare, between and common (both starts together) |

Test 7 says that fuel stands lower where newborns start in a random camp than where they start near their mother,
in this setting. That control takes kinship by place of birth away, and changes a newborn's hunting ground with it
(a newborn hunts where it starts), so the difference is not shown to be kinship's.

Test 8 compares predators of the same step. It does not follow one predator and does not change one predator's
fuel, so it is not a measured cost of helping.

## Reported measures (registered, not part of the verdict)

**Fuel over the three windows**, with the runs in which helping was kept, lost and in between (of 20; no run died
out):

| Setting | From | Rows 21 to 40: fuel | kept | lost | in between | Second half (rows 101 to 200): fuel | kept | lost | in between | Last fifth (rows 161 to 200): fuel | kept | lost | in between |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tested setting | nobody helping | 0.493 | 19 | 1 | 0 | 0.546 | 20 | 0 | 0 | 0.546 | 20 | 0 | 0 |
| Tested setting | everybody helping | 0.549 | 20 | 0 | 0 | 0.547 | 20 | 0 | 0 | 0.546 | 20 | 0 | 0 |
| Random fire | nobody helping | 0.062 | 0 | 20 | 0 | 0.061 | 0 | 20 | 0 | 0.063 | 0 | 20 | 0 |
| Random fire | everybody helping | 0.061 | 0 | 20 | 0 | 0.061 | 0 | 20 | 0 | 0.061 | 0 | 20 | 0 |
| Random birth | nobody helping | 0.264 | 8 | 1 | 11 | 0.267 | 13 | 0 | 7 | 0.254 | 12 | 0 | 8 |
| Random birth | everybody helping | 0.269 | 10 | 3 | 7 | 0.255 | 8 | 0 | 12 | 0.272 | 12 | 1 | 7 |

**Fifth by fifth** (a fifth is 200,000 steps):

| Setting | From | Measure | Rows 1 to 40 | 41 to 80 | 81 to 120 | 121 to 160 | 161 to 200 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Tested setting | nobody helping | mean fuel | 0.373 | 0.548 | 0.547 | 0.546 | 0.546 |
| | | runs kept / lost / in between | 17 / 1 / 2 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 |
| Tested setting | everybody helping | mean fuel | 0.533 | 0.546 | 0.549 | 0.548 | 0.546 |
| | | runs kept / lost / in between | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 |
| Random fire | nobody helping | mean fuel | 0.060 | 0.061 | 0.063 | 0.059 | 0.063 |
| | | runs kept / lost / in between | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 |
| Random fire | everybody helping | mean fuel | 0.079 | 0.059 | 0.060 | 0.061 | 0.061 |
| | | runs kept / lost / in between | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 |
| Random birth | nobody helping | mean fuel | 0.231 | 0.237 | 0.298 | 0.252 | 0.254 |
| | | runs kept / lost / in between | 9 / 3 / 8 | 8 / 5 / 7 | 15 / 2 / 3 | 10 / 3 / 7 | 12 / 0 / 8 |
| Random birth | everybody helping | mean fuel | 0.267 | 0.275 | 0.285 | 0.229 | 0.272 |
| | | runs kept / lost / in between | 12 / 1 / 7 | 8 / 2 / 10 | 11 / 1 / 8 | 8 / 4 / 8 | 12 / 1 / 7 |

With random birth helping was lost over single fifths in 0 to 5 of 20 runs, and over the whole second half in none.
Which runs these were from one fifth to the next was not registered; a count is in the look after the verdict.

**Change from rows 21 to 40 to the last fifth** (the same runs; Wilcoxon signed-rank test on the differences per
run, one-sided each way):

| Setting | From | Rows 21 to 40 | Last fifth | Change | p of a fall | p of a rise |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Tested setting | nobody helping | 0.493 | 0.546 | +0.053 | 0.99 | 0.011 |
| Tested setting | everybody helping | 0.549 | 0.546 | -0.003 | 0.14 | 0.86 |
| Random fire | nobody helping | 0.062 | 0.063 | +0.001 | 0.68 | 0.33 |
| Random fire | everybody helping | 0.061 | 0.061 | +0.001 | 0.85 | 0.16 |
| Random birth | nobody helping | 0.264 | 0.254 | -0.010 | 0.27 | 0.74 |
| Random birth | everybody helping | 0.269 | 0.272 | +0.003 | 0.45 | 0.57 |

**Measures over the second half** (means over the 20 runs):

| Setting | From | Fuel | Predators | Moves per 1,000 predator-steps | Looks turned away at a full camp, per 1,000 | Kinship of camp mates | Sorting | Share with fuel below 0.05 | Camp mates | Camps in range that would be warmer | The same, with room | Camps full |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tested setting | nobody helping | 0.546 | 1424 | 2.16 | 1.82 | 0.0949 | 1.64 | 0.01 | 10.8 | 0.31 | 0.17 | 0.30 |
| Tested setting | everybody helping | 0.547 | 1424 | 2.14 | 1.81 | 0.0951 | 1.67 | 0.01 | 10.8 | 0.30 | 0.17 | 0.30 |
| Random fire | nobody helping | 0.061 | 1082 | 5.84 | 0.23 | 0.1722 | 1.19 | 0.72 | 8.0 | 0.47 | 0.45 | 0.04 |
| Random fire | everybody helping | 0.061 | 1081 | 5.85 | 0.23 | 0.1715 | 1.21 | 0.72 | 8.0 | 0.47 | 0.45 | 0.04 |
| Random birth | nobody helping | 0.267 | 1267 | 3.96 | 1.60 | -0.0001 | 0.39 | 0.25 | 9.5 | 0.43 | 0.31 | 0.15 |
| Random birth | everybody helping | 0.255 | 1259 | 3.99 | 1.56 | -0.0002 | 0.39 | 0.27 | 9.4 | 0.43 | 0.31 | 0.15 |

Kinship of camp mates is by descent: the chance that two camp mates descend from the same predator alive 500 steps
earlier, set against that chance for any two predators. With random birth it is close to 0 (-0.0001 and -0.0002), as
the control intends; in the tested setting it is 0.10. Sorting is how much more fuel the others of its camp bring
together per unit of a predator's own fuel: with random birth 0.39, against 1.64 to 1.67 in the tested setting, so
predators that bring more fuel still sat with others that bring more there, with hardly any measured kinship among
camp mates. "Camps in range that would be warmer": of the other camps within a predator's looking range, the share
whose fire, with its own fuel added, would be warmer than the fire of its camp, at the rows of the run.

**Slopes on own fuel, per state** (in fuel's costs; predators of the same step compared; sums over all 1,000,000
steps of the runs that did not die out; rare: mean fuel of all predators at the start of the step at most 0.15;
common: at least 0.25):

| Setting | From | State | Share of the predator-steps | Fuel | Food | Warmth | Food and warmth less the fuel's cost |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Tested setting | both starts | rare | 2.1% | 0.066 | -0.44 | +1.31 | -0.129 |
| Tested setting | both starts | between | 0.6% | 0.197 | -0.31 | +1.29 | -0.017 |
| Tested setting | both starts | common | 97.4% | 0.544 | +0.11 | +0.91 | +0.016 |
| Tested setting | nobody helping | rare | 4.1% | 0.066 | -0.44 | +1.31 | -0.129 |
| Tested setting | nobody helping | between | 1.1% | 0.197 | -0.31 | +1.29 | -0.017 |
| Tested setting | nobody helping | common | 94.8% | 0.542 | +0.10 | +0.92 | +0.020 |
| Tested setting | everybody helping | rare | 0.0% | no slope | | | |
| Tested setting | everybody helping | between | 0.01% | 0.209 | -0.35 | +1.31 | -0.040 |
| Tested setting | everybody helping | common | 100.0% | 0.546 | +0.12 | +0.89 | +0.012 |
| Random fire | both starts | rare | 98.6% | 0.061 | +0.06 | +0.53 | -0.411 |
| Random fire | both starts | between | 0.9% | 0.180 | +0.03 | +0.53 | -0.441 |
| Random fire | both starts | common | 0.5% | 0.626 | +0.11 | +0.37 | -0.523 |
| Random fire | nobody helping | rare | 99.6% | 0.061 | +0.06 | +0.53 | -0.411 |
| Random fire | nobody helping | between | 0.4% | 0.164 | +0.02 | +0.53 | -0.457 |
| Random fire | nobody helping | common | 0.0% | no slope | | | |
| Random fire | everybody helping | rare | 97.7% | 0.061 | +0.06 | +0.53 | -0.411 |
| Random fire | everybody helping | between | 1.3% | 0.185 | +0.04 | +0.53 | -0.436 |
| Random fire | everybody helping | common | 1.0% | 0.626 | +0.11 | +0.37 | -0.523 |
| Random birth | both starts | rare | 23.2% | 0.106 | +0.19 | +0.67 | -0.145 |
| Random birth | both starts | between | 26.9% | 0.197 | +0.17 | +0.71 | -0.116 |
| Random birth | both starts | common | 49.9% | 0.384 | +0.21 | +0.73 | -0.061 |
| Random birth | nobody helping | rare | 25.5% | 0.106 | +0.19 | +0.66 | -0.145 |
| Random birth | nobody helping | between | 27.1% | 0.196 | +0.17 | +0.71 | -0.117 |
| Random birth | nobody helping | common | 47.4% | 0.384 | +0.21 | +0.73 | -0.055 |
| Random birth | everybody helping | rare | 20.9% | 0.106 | +0.19 | +0.67 | -0.145 |
| Random birth | everybody helping | between | 26.6% | 0.198 | +0.17 | +0.71 | -0.115 |
| Random birth | everybody helping | common | 52.5% | 0.383 | +0.21 | +0.73 | -0.066 |

With random birth the predator-steps were spread over the three states (23%, 27% and 50%), and in each of them more
own fuel went with more food and more warmth, together 0.06 to 0.14 of the fuel's cost short of that cost. With a
random fire the shortfall was 0.41 to 0.52. In the tested setting, where helping was common in 97% of the
predator-steps, food and warmth came to 0.02 above the fuel's cost per unit of own fuel. These are comparisons of
predators, as above.

**Warmer against colder camps, per state** (runs of both starts pooled, all steps; a camp is "warmer" in a step if
its warmth is above the mean warmth that predators get in that step; energy per predator-step; the balance is the
food to expect less the upkeep, plus warmth, less the fuel's cost):

| Setting | State | Share of the setting's predator-steps | Camps | Share of the state's predator-steps | Members per camp | Hunters on a predator's ground | Guests | Food to expect | Warmth | Fuel trait | Balance | Births per 1,000 | Deaths per 1,000 | Moved in, net, per camp per 1,000 steps |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tested setting | rare | 2.1% | colder | 67% | 6.3 | 8.6 | 17% | 0.147 | 0.0011 | 0.017 | -0.0023 | 8.11 | 8.47 | -9.5 |
|  |  |  | warmer | 33% | 12.1 | 9.0 | 35% | 0.141 | 0.0134 | 0.166 | +0.0026 | 8.39 | 7.66 | +37.3 |
| Tested setting | between | 0.6% | colder | 56% | 6.4 | 9.1 | 26% | 0.139 | 0.0059 | 0.098 | -0.0058 | 7.49 | 8.59 | -11.6 |
|  |  |  | warmer | 44% | 12.8 | 9.6 | 36% | 0.134 | 0.0267 | 0.323 | +0.0063 | 8.22 | 6.80 | +29.2 |
| Tested setting | common | 97.4% | colder | 31% | 6.2 | 10.0 | 19% | 0.124 | 0.0257 | 0.498 | -0.0068 | 6.30 | 7.92 | -17.2 |
|  |  |  | warmer | 69% | 13.3 | 10.9 | 28% | 0.115 | 0.0442 | 0.564 | +0.0025 | 6.96 | 6.23 | +16.5 |
| Random fire | rare | 98.6% | colder | 62% | 7.5 | 8.7 | 40% | 0.147 | 0.0016 | 0.060 | -0.0022 | 8.29 | 8.40 | -35.5 |
|  |  |  | warmer | 38% | 7.5 | 8.7 | 40% | 0.147 | 0.0062 | 0.063 | +0.0021 | 8.29 | 8.12 | +57.5 |
| Random fire | between | 0.9% | colder | 55% | 8.0 | 9.1 | 42% | 0.141 | 0.0070 | 0.179 | -0.0040 | 7.97 | 8.18 | -44.5 |
|  |  |  | warmer | 45% | 8.0 | 9.1 | 42% | 0.141 | 0.0146 | 0.180 | +0.0036 | 7.99 | 7.73 | +54.2 |
| Random fire | common | 0.5% | colder | 38% | 9.1 | 10.0 | 36% | 0.127 | 0.0227 | 0.513 | -0.0067 | 7.19 | 7.57 | -53.8 |
|  |  |  | warmer | 62% | 9.5 | 10.4 | 27% | 0.122 | 0.0395 | 0.695 | +0.0031 | 6.98 | 6.72 | +34.5 |
| Random birth | rare | 23.2% | colder | 56% | 6.5 | 8.7 | 30% | 0.144 | 0.0035 | 0.068 | -0.0031 | 7.79 | 8.22 | -18.1 |
|  |  |  | warmer | 44% | 11.7 | 8.8 | 44% | 0.143 | 0.0119 | 0.153 | +0.0025 | 8.37 | 7.83 | +41.2 |
| Random birth | between | 26.9% | colder | 52% | 6.6 | 9.1 | 29% | 0.139 | 0.0078 | 0.153 | -0.0048 | 7.40 | 8.15 | -17.8 |
|  |  |  | warmer | 48% | 12.4 | 9.2 | 44% | 0.137 | 0.0197 | 0.245 | +0.0040 | 8.20 | 7.40 | +36.0 |
| Random birth | common | 49.9% | colder | 45% | 6.9 | 9.9 | 26% | 0.128 | 0.0176 | 0.335 | -0.0084 | 6.64 | 8.00 | -17.9 |
|  |  |  | warmer | 55% | 13.0 | 10.0 | 41% | 0.126 | 0.0351 | 0.423 | +0.0061 | 7.73 | 6.61 | +27.8 |

With random birth the warmer camps were about twice as full as the colder ones (11.7 to 13.0 members against 6.5
to 6.9), their members brought more fuel and had the higher balance, more births and fewer deaths, and on balance
predators moved into them; the food to expect was about 0.002 lower in them (0.0017 to 0.0020). The tested setting
shows the same directions, with the food to expect 0.006 to 0.008 lower in the warmer camps. With a random fire,
where helping was rare, both classes averaged 7.5 members per camp. This compares camps, not predators of equal
fuel, and says nothing about why.

Every measure per setting and start is in `data/judge.json` under `table`.

## A look outside the registration (after the verdict)

Not registered, made after the verdict was known, from the rows on file. It describes; it tests nothing.

| Random birth, rows of the second half | From nobody helping | From everybody helping |
| --- | ---: | ---: |
| Mean of the runs' fuel | 0.267 | 0.255 |
| Standard deviation between runs | 0.053 | 0.062 |
| Lowest and highest run | 0.174 and 0.352 | 0.166 and 0.395 |
| Standard deviation of the rows | 0.130 | 0.128 |
| Lowest row of a run: mean over the runs, and the highest among them | 0.061, 0.094 | 0.053, 0.128 |
| Highest row of a run: mean over the runs, and the lowest among them | 0.508, 0.399 | 0.498, 0.412 |
| Runs (of 20) whose rows reached both 0.15 or less and 0.25 or more | 20 | 20 |
| Share of the rows at 0.15 or less | 23% | 25% |
| Share of the rows at 0.25 or more | 50% | 47% |
| Spells of rows at 0.15 or less: number per run (fewest to most), mean length, longest | 6.7 (2 to 12), 17,000 steps, 100,000 steps | 6.7 (1 to 13), 18,000 steps, 90,000 steps |
| Spells of rows at 0.25 or more: number per run (fewest to most), mean length, longest | 7.2 (2 to 13), 35,000 steps, 325,000 steps | 6.8 (3 to 12), 34,000 steps, 305,000 steps |
| Times a run was lost over one of the first four fifths; of these, lost over the next fifth too, and kept over it | 13; 3 and 5 | 8; 0 and 4 |
| Runs lost over at least one fifth, and over two or more | 9 and 4 | 9 and 0 |
| Correlation of rows 5,000, 40,000, 100,000 and 200,000 steps apart | 0.90, 0.48, 0.17, -0.03 | 0.89, 0.54, 0.27, 0.03 |

The correlations are of the rows' differences from the mean of all rows of that start; with each run's own mean
taken out they are lower (0.37 at 40,000 steps, about 0 at 100,000). A spell is a stretch of rows in a row, read
every 5,000 steps, so shorter dips between two rows are not seen.

In the other two settings the rows stayed close to their level: a standard deviation of the rows of 0.02 to 0.03
in both, no row of the tested setting below 0.36, and over 99% of the rows with a random fire at 0.15 or less.

So with newborns in a random camp every run reached both 0.15 or less and 0.25 or more during its second half: in
every run the lowest row was at most 0.13 and the highest at least 0.399. On average over the runs the lowest row was
0.06, about the random fire's level, and the highest 0.50, a little under the tested setting's (0.55). A run had 1
to 13 spells at 0.15 or less, 6.7 on average, and the 0.26 that the verdict reads is a mean over this. A spell at
0.15 or less lasted 17,000 to 18,000 steps on average, about 130 times a predator's mean life there as estimated
from turnover (one birth per 132 predator-steps). A run that was lost over one fifth was lost over the next as well
in 3 of 21 cases. What drives the swings was not looked at. Chance wandering of a trait that is only weakly selected
against, in a population of about 1,260, and a cycle in which camps of helpers form and are run down again are two
possibilities among others; neither was tested, and the rows do not tell them apart.

## Prediction against outcome

| Outcome | Forecast | Found |
| --- | ---: | --- |
| Reference holds | 99% | held |
| Test L part 1: the tested setting keeps helping over the second half | 94% | held (20 and 20) |
| Test L part 2: lost with a random fire | 99% | held (20 and 20) |
| Test L part 3: lost with random birth | 4% | did not hold (0 and 0) |
| Test L part 4a: above the bar for lost in 18 of 20 runs from each start | 84% | held (20 and 20) |
| Test L part 4b: no fall of 0.05 or more | 80% | held (-0.010 and +0.003) |
| Test L part 4c: fuel higher than with a random fire | 91% | held (0.206 and 0.195) |
| Test L part 4: helping holds | 76% | held |
| **HOLDS** | **70%** | **HOLDS** |
| FALLS | 3% | no |
| UNDECIDED | 26% | no |
| INVALID | 1% | no |
| Outside 1: rows 21 to 40, the tested setting arises and stays | 90% | held (19 and 20) |
| Outside 2: rows 21 to 40, lost with a random fire | 99% | held |
| Outside 3: with random birth a fall is shown | 5% | did not hold |
| Outside 4: with random birth a rise is shown | 2% | did not hold |
| Outside 5: with random birth helping is kept at the bar | 4% | did not hold (13 and 8) |
| Outside 6: in the tested setting a fall is shown | 2% | did not hold |
| Outside 7: fuel lower with random birth than in the tested setting | 93% | held |
| Outside 8: with random birth more own fuel goes with a lower balance | 85% | held |
| No run dies out | 97% | none died out |

Every line came out on the side given the higher chance. When the test was proposed a clear answer was given about
65%, and about 4 to 1 that it would be "holds". The reckoning of the noise held up where it can be checked: the
runs' fuel over the second half differed with a standard deviation of 0.053 and 0.062 (forecast about 0.055), and
13 and 8 of 20 runs were kept at 0.25 (forecast about 6 in 10). The duration was underestimated (8.9 minutes and
4.2 CPU-hours, against about 7 and about 3): the rehearsal ran 12 runs at a time, the registered run 30.

## What this does not show

- **What holds helping with newborns in a random camp.** Supply by mutation against a small loss, and a return on
  fuel that the control leaves in place, are not told apart; no setting changed either alone. The swings seen after
  the verdict are a description.
- **That helping stays there beyond 1,000,000 steps**, or that it does not fall more slowly than 0.05 in 800,000
  steps, or by an amount that the spread between runs hides. Part 4b reads the observed change of 20 runs per
  start, without a margin of error.
- **That helping arises and stays there.** By the screen's bar it does not: it was kept in 13 and 8 of 20 runs,
  where 18 are needed, although the mean over the runs (0.27 and 0.26) lies just above 0.25. That mean is one over
  swings.
- **That kinship by place of birth does nothing.** Fuel with random birth was about half that of the tested setting
  (test 7). The control also changes a newborn's ground, so the difference is not shown to be kinship's either.
- **Anything for following that evolves, or held fixed at another level.** Their random-birth controls stood lower
  in the test before (fuel 0.13 to 0.19) and were not run here.
- **What a random fire does where newborns start in a random camp**: the two changes together were not run.
- **One fuel cost, one size of world, one set of rules** for prey, warmth and places, as in every follow-up.
- **No level**, and nothing about PredPreyGrass itself: following is held fixed by hand, so a defector here differs
  from a helper in fuel only, and the rule for the ground is one a predator could not follow at no cost.

## Decision

**HOLDS; closed.** One attempt, as registered; the hard stop holds, and no further step follows without the user.
For the project's question this answers one open point of the test before, by the registered bars, and opens none
towards a design: with following held fixed at 1 and the hunt at home, runs five times as long did not bring the
registered loss with newborns in a random camp. The mean fuel over the second half stayed at about half that of
the tested setting, with no fall since the length of the test before by those bars; a slower fall, or one hidden
by the spread between runs, stays possible. Why helping is still there, and why it swings, was not tested. No
design for PredPreyGrass follows.

## Review of the write-up

Second opinion by Codex (gpt-6.3-astra, medium effort): one full review of this file and the README summary
against the registration and a short file of the run's figures, and one targeted re-review of the changed lines.
It did not open the data.

- **Full review.** No finding of the highest rank: HOLDS is the registered verdict, every part of test L and every
  test outside the verdict is stated as the registration defines it, and no number changed a reading. Six findings
  of the middle rank, all taken: the look after the verdict read averages over runs (the mean lowest and highest
  row, the mean number of spells) as if they held for every run (now stated per run, with the extremes over the
  runs in the table); "a run that is low over one fifth is not low over the next" did not follow from counts per
  fifth (removed; the count is now in the look: 3 of 21 were lost over the next fifth too); the closing reading
  said helping "stayed for 1,000,000 steps" and that the earlier miss "was not for lack of time", stronger than
  second-half means and two windows allow (reworded, with a slower fall left open); the mean with random birth was
  called "between the bars", while it is the count of kept runs that misses (0.26 lies just above 0.25); the
  README tied the changes of -0.010 and +0.003 to the wrong window; and the registered report of warmer against
  colder camps was only pointed at (its table is now in this file). Eight lower findings, all taken: "within 0.01"
  for a change of -0.0101; 0.15 for a slope of -0.145 rounded twice; kinship "0" for -0.0001; two statements on the
  timing of the rise in the tested setting not backed by the figures given; steps for predator-steps; a share
  shown as 0.0% for a state that has a slope; "lifetimes" for an estimate from turnover; and the chance of 1 in 75
  as that of looking at another camp (the predator's own camp can be drawn).
- **Targeted re-review.** Every finding resolved; nothing left at the two higher ranks. Four lower points, taken
  and not reviewed again: "at least 0.40" for 0.399; the wording on the one run that rose late; the scope and
  rounding of the paragraph on warmer camps; and the window of the comparison with the random fire in the README.
- **Where we diverge.** Nowhere: I agreed with every finding. The review could not check from its files the run's
  times, the test count, the recount or every cell of the tables for the other two settings.
