# Camp fire, a price on moving between camps: results

## The registered test (2027-01-01): NOT PASSED

**Verdict: with hunting on the own ground, no price on a move among the five tested brought helping back.** Up to the
upkeep of 8 steps, helping was lost as with free moves (fuel at most 0.15 in at least 19 of 20 runs from each start).
At the highest price, the upkeep of 16 steps, helping never arose from nobody helping (0 of 20 runs); from
everybody helping 9 of 20 runs met the bar over the second half, and only 6 were above it at the last row, so
lasting is not shown there either. Up to price 8 the price lowered the rate of moves little, to 91 to 99% of the
free rate; at 16 it lowered it to 82% and 63%. Followers that can evolve a bar for the warmth a move must gain also
missed the registered bars, with higher counts at the highest price (2 and 16 of 20 runs). Hard stop: one attempt,
no retuning.

Registration: [PREREG.md](PREREG.md), code and text at `8bf4f0b`, code hash `987db9ea05695cf3`. Run 2027-01-01,
00:43:25 to 00:53:10 (10 minutes on 30 workers, 4.47 CPU-hours; forecast about 5), one attempt, no deviation. The 103
tests passed first. 1,080 runs; predators died out in none. Command (repo root):
`ecological_models/camp_fire_travel_cost/run_all.sh` (Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2). Raw
output: `data/evolve.jsonl`; verdict: `data/judge.json`; log: `data/run.log`.

Every run has hunting on the camp's own ground only, 14 places per camp and the fuel cost of 1.90. **Free moves:** a
predator with the evolving trait `move` looks at a camp near by now and then and moves there if it would be warmer
there and the camp has room (the screen's following). **A price:** the same, but the mover pays energy for the move,
the upkeep of 1, 2, 4, 8 or 16 steps (0.15 to 2.4 energy; a prey gives 5, a newborn starts with 5), and moves only
if it holds more than the price. **Choosy followers** also carry an evolving bar `pick`: they move only if the
warmth gained is more than `pick` times the ceiling. A run's fuel is the mean fuel trait over its second half (0 = no
help, 1 = full; mutation alone would give about 0.5). Every count below is out of 20 runs; "20 and 20" gives the two
starts (from nobody helping, from everybody helping). Moves are moves to another camp per 1,000 predator-steps over
the second half of the runs, the rows the fuel is read from.

**The screen's followers, own world.**

| Price of a move (steps of upkeep) | Runs with fuel at least 0.25 | Runs with fuel at most 0.15 | Mean fuel, from none and from full | Moves made | As a share of the free rate | Evolved `move` | Both controls lose helping |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **no moves** | **20 and 20** | 0 and 0 | 0.510 and 0.515 | 0 | | 0 | yes: the four checks hold |
| **free (0)** | 0 and 0 | **20 and 20** | 0.007 and 0.006 | 0.491 and 0.478 | | 0.65 | yes |
| 1 | 0 and 0 | 20 and 20 | 0.006 and 0.007 | 0.483 and 0.474 | 98% and 99% | 0.64 | yes |
| 2 | 0 and 0 | 20 and 20 | 0.007 and 0.007 | 0.472 and 0.473 | 96% and 99% | 0.63 | yes |
| 4 | 0 and 0 | 20 and 20 | 0.007 and 0.007 | 0.461 and 0.463 | 94% and 97% | 0.61 | yes |
| 8 | 0 and 0 | 20 and 19 | 0.007 and 0.019 | 0.450 and 0.434 | 92% and 91% | 0.56 | yes |
| 16 | 0 and 9 | 20 and 11 | 0.010 and 0.210 | 0.400 and 0.301 | 82% and 63% | 0.39 | yes |

In both controls (the fire's warmth to a random camp; newborns in a random camp) fuel was at most 0.15 in 20 of 20
runs from each start, with no moves, with free moves and at every price (highest single run 0.14).

**Choosy followers, own world** (a registered test outside the verdict).

| Price of a move (steps of upkeep) | Runs with fuel at least 0.25 | Runs with fuel at most 0.15 | Mean fuel, from none and from full | Moves made | As a share of the screen's free rate | Evolved `move` | Evolved `pick` | Mean gain of a move |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| free (0) | 0 and 0 | 20 and 20 | 0.008 and 0.008 | 0.355 and 0.353 | 72% and 74% | 0.67 | 0.20 | 0.10 |
| 1 | 0 and 0 | 20 and 20 | 0.008 and 0.008 | 0.337 and 0.348 | 69% and 73% | 0.64 | 0.19 | 0.10 |
| 2 | 0 and 0 | 20 and 20 | 0.008 and 0.008 | 0.339 and 0.343 | 69% and 72% | 0.65 | 0.20 | 0.10 |
| 4 | 0 and 0 | 20 and 20 | 0.009 and 0.009 | 0.328 and 0.332 | 67% and 69% | 0.65 | 0.22 | 0.11 |
| 8 | 0 and 1 | 20 and 19 | 0.012 and 0.039 | 0.288 and 0.279 | 59% and 58% | 0.59 | 0.27 | 0.14 |
| 16 | 2 and 16 | 18 and 4 | 0.079 and 0.410 | 0.183 and 0.083 | 37% and 17% | 0.41 | 0.54 | 0.37 |

The gain is the warmth a move gained as a share of the ceiling (0.08 for the screen's followers with free moves,
0.14 at price 16).

**Against each registered criterion.**

| Registered test | Outcome |
| --- | --- |
| Reference 1: without moves helping arises and stays | **holds**: 20 and 20 runs, fuel 0.510 and 0.515 |
| Reference 2: with free moves helping is lost | **holds**: fuel at most 0.15 in 20 and 20 runs (highest run 0.009) |
| Reference 3: fuel lower with free moves than with no moves | **holds**: lower by 0.503 and 0.509, p 3.4e-08 from each start |
| Test T, part 1: helping arises and stays at a price | **at no price**; nearest: price 16 with 0 and 9 runs (18 needed from each start) |
| Test T, part 2: fuel higher than with free moves by the rule | **at no price**; at price 16 higher by 0.003 from none and by 0.204 from full (0.10 needed from each) |
| Test T, part 3: as many moves as with free moves, from each start | **at no price**; nearest: price 1 with 98% and 99% of the free rate |
| **Test T** | **does not hold** |
| **Verdict** | **NOT PASSED** |
| Outside the verdict 1: a price brings helping back, whatever moving is left | **no**: parts 1 and 2 hold at no price |
| Outside the verdict 2: with choosy followers and free moves helping is lost | **yes**: fuel at most 0.15 in 20 and 20 runs |
| Outside the verdict 2: helping back with choosy followers at the price that brings it back with the screen's followers | **not made**: there is no such price |
| Outside the verdict 2: lowest price that brings helping back with choosy followers | **none**; nearest: price 16 with 2 and 16 runs |
| Outside the verdict 2: test T for choosy followers | **does not hold** |
| Outside the verdict 3: following is kept at the price that brings helping back | **not made**: there is no such price |

An independent recount from the raw runs (own code, reading only `data/evolve.jsonl`) gave every count and number of
`data/judge.json`: the 1,080 runs with 1,080 distinct seeds, 40 rows in every run, no value where an arm allows none,
no camp above 14 members, the kept and lost runs, the rates of moves, the comparisons and the verdict.

**By the registered reading.** This is the first of the registered NOT PASSED cases: *no price brings helping back*.
At none of the five prices did a price on a move undo the loss by the bars. That is a missed bar only, and other
prices were not run. Part 3 was missed at every price as well, at the lowest prices by a little (98% and 99% of the
free rate at price 1); the registration says such a rate is to be reported as it is, and with parts 1 and 2 missed
at every price it changes nothing.

**What the highest price showed** (reported; the registered bars are missed here too).

- *The screen's followers at price 16.* From nobody helping, helping did not arise in any run (highest run 0.013).
  From everybody helping, 9 runs had fuel of at least 0.25 over the second half and 11 at most 0.15, none in
  between. The number of runs with fuel of at least 0.25 at single rows fell through the run: 18 at step 25,000, 12
  at step 50,000, 10 at step 100,000, 9 at step 150,000 and 6 at step 200,000 (counts per row; which runs they are
  was not followed). So the result does not show that helping lasts there.
- *Choosy followers at price 16.* From everybody helping, 16 of 20 runs had fuel of at least 0.25 over the second
  half (18 needed), and 16 runs were above it at each of the three rows read (steps 100,000, 150,000 and 200,000).
  From nobody helping, 2 of 20 runs reached it (0.51 each); the other 18 had a fuel over the second half below
  0.07. The bar `pick` rose to 0.54 there (0.67
  from everybody helping, 0.41 from nobody), against 0.20 with free moves, and the moves fell to 37% and 17% of the
  screen's free rate. This arm differs from the screen's followers at the same price in one setting (the evolving
  bar), and from choosy followers with free moves in the price; both differences go with more fuel from the full
  start (0.410 against 0.210, and against 0.008). No test of these two differences was registered.
- At price 8 one run in 20 from everybody helping stood out in each kind of follower (fuel over the second half
  0.233 and 0.496); the others were below 0.07.

**How much the price lowered moving** (reported). With the screen's followers the evolved `move` went from 0.65
with free moves to 0.64, 0.63, 0.61 and 0.56 at prices 1 to 8, a small fall, and to 0.39 at price 16, a fall of
about two fifths (0.49 from nobody helping, 0.28 from everybody helping). The rate of moves over the last five rows
was below the free arm's at every price too (at price 16: 0.41 and 0.32 per 1,000 predator-steps against 0.50 and
0.49). Of the looks that found a camp warm enough, 1%, 2%, 3%, 7% and 16% were by a predator that could not pay, at
prices 1 to 16.

**One reading of why the price did so little up to price 8, worked out after the run and not tested.** Moves are
rare in a life. With free moves there were 0.48 moves and 8.4 births per 1,000 predator-steps, so about one move for
every 17 lives (a life is about 120 steps there). Averaged over all followers, what was paid per life was then
small: about 0.06 energy at price 8 and about 0.10 at price 16, against 5 for one prey and about 18 of upkeep in a
life. That small average could help explain why `move` stayed at 0.56 to 0.64 up to price 8. It is an average: the
price falls on those who move, and what it costs them in offspring was not measured, so it does not give the
strength of selection on `move`. Next to it stands a result of the random moves test: helping stayed there with
random moves at more than twice the rate of the free moves that went with its loss. Together the two suggest that
where and when predators move may matter more than how often; neither shows it, and no arm here separates it from
other readings, such as the price changing who can move (predators that hold little energy cannot).

## Reported measures (registered, not part of the verdict)

All of these are in `data/judge.json` under `table`; the per-run series (`fuel over time`, `move over time`,
`pick over time`, `moves over time`) and each run's `largest camp ever` are in `data/evolve.jsonl`. The gaps and
p-values of the comparison with free moves come from the recount, by the registered rule; the verdict file holds
their yes or no.

**The three parts of test T at every price, and the comparison with no moves** (own world; gaps in mean fuel
from nobody helping and from everybody helping, with the p of the one-sided test; a comparison is shown if p is
below 0.01 and the gap at least 0.10, from each start).

| Followers, price | Part 1: runs with fuel at least 0.25 | Part 2: fuel higher than with free moves, gap (p) | Part 2 shown | Part 3: moves as a share of the free rate | Part 3 | Fuel lower than with no moves, gap (p) | Shown |
| --- | --- | --- | --- | --- | --- | --- | --- |
| screen's, free | 0 and 0 | | | | | 0.503 (3.4e-08) and 0.509 (3.4e-08) | yes |
| choosy, free | 0 and 0 | | | | | 0.502 (3.4e-08) and 0.507 (3.4e-08) | yes |
| screen's, price 1 | 0 and 0 | -0.0003 (0.89) and 0.0006 (0.04) | no | 98% and 99% | no | 0.503 (3.4e-08) and 0.509 (3.4e-08) | yes |
| screen's, price 2 | 0 and 0 | -0.0002 (0.86) and 0.0007 (0.01) | no | 96% and 99% | no | 0.503 (3.4e-08) and 0.509 (3.4e-08) | yes |
| screen's, price 4 | 0 and 0 | 0.0001 (0.43) and 0.0011 (8.9e-04) | no | 94% and 97% | no | 0.503 (3.4e-08) and 0.508 (3.4e-08) | yes |
| screen's, price 8 | 0 and 0 | 0.001 (0.12) and 0.013 (2.3e-06) | no | 92% and 91% | no | 0.502 (3.4e-08) and 0.496 (3.4e-08) | yes |
| screen's, price 16 | 0 and 9 | 0.003 (9.0e-07) and 0.204 (3.4e-08) | no | 82% and 63% | no | 0.500 (3.4e-08) and 0.305 (2.6e-07) | yes |
| choosy, price 1 | 0 and 0 | 0.001 (0.001) and 0.002 (3.9e-08) | no | 69% and 73% | no | 0.502 (3.4e-08) and 0.507 (3.4e-08) | yes |
| choosy, price 2 | 0 and 0 | 0.001 (0.002) and 0.002 (1.5e-07) | no | 69% and 72% | no | 0.502 (3.4e-08) and 0.507 (3.4e-08) | yes |
| choosy, price 4 | 0 and 0 | 0.002 (2.0e-06) and 0.003 (1.7e-07) | no | 67% and 69% | no | 0.501 (3.4e-08) and 0.506 (3.4e-08) | yes |
| choosy, price 8 | 0 and 1 | 0.005 (4.6e-08) and 0.033 (3.4e-08) | no | 59% and 58% | no | 0.498 (3.4e-08) and 0.476 (3.9e-08) | yes |
| choosy, price 16 | 2 and 16 | 0.072 (3.4e-08) and 0.404 (3.4e-08) | no | 37% and 17% | no | 0.431 (5.2e-07) and 0.105 (6.7e-04) | yes |

At some prices the fuel was higher than with free moves by the test alone (p below 0.01) while the gap was far
below 0.10: a few thousandths. By the registered rule these are not shown.

**Traits and population per arm** (both starts together, means over the second half of the runs; births per
1,000 predator-steps; r is the relatedness of camp-mates by ancestry, r_c that of competitors).

| Arm | Fuel | `move` | `pick` | Never helps | Camp-mates | r | r_c | Sorting | Warmth | Below the ceiling | Predators | Births |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| own, no moves | 0.512 | 0.00 | 0.00 | 0.01 | 9.4 | 0.42 | 0.42 | 5.09 | 0.74 | 0.78 | 1314 | 7.0 |
| random fire, no moves | 0.109 | 0.00 | 0.00 | 0.55 | 7.8 | 0.62 | 0.62 | 4.79 | 0.13 | 1.00 | 1074 | 8.2 |
| random birth, no moves | 0.041 | 0.00 | 0.00 | 0.80 | 7.5 | 0.00 | 0.00 | 0.01 | 0.05 | 1.00 | 1121 | 8.2 |
| own, free | 0.006 | 0.65 | 0.00 | 0.98 | 7.5 | 0.58 | 0.58 | 1.02 | 0.01 | 1.00 | 1001 | 8.4 |
| random fire, free | 0.056 | 0.94 | 0.00 | 0.75 | 7.8 | 0.19 | 0.19 | 1.28 | 0.07 | 1.00 | 1094 | 8.3 |
| random birth, free | 0.022 | 0.11 | 0.00 | 0.91 | 7.4 | 0.00 | 0.00 | 0.01 | 0.03 | 1.00 | 1109 | 8.3 |
| own, price 1 | 0.007 | 0.64 | 0.00 | 0.98 | 7.5 | 0.58 | 0.58 | 1.08 | 0.01 | 1.00 | 1000 | 8.4 |
| random fire, price 1 | 0.059 | 0.94 | 0.00 | 0.73 | 7.7 | 0.20 | 0.20 | 1.31 | 0.07 | 1.00 | 1083 | 8.3 |
| random birth, price 1 | 0.024 | 0.09 | 0.00 | 0.90 | 7.4 | 0.00 | 0.00 | 0.02 | 0.03 | 1.00 | 1107 | 8.3 |
| own, price 2 | 0.007 | 0.63 | 0.00 | 0.98 | 7.5 | 0.58 | 0.58 | 1.00 | 0.01 | 1.00 | 1000 | 8.4 |
| random fire, price 2 | 0.057 | 0.93 | 0.00 | 0.74 | 7.6 | 0.21 | 0.21 | 1.36 | 0.07 | 1.00 | 1069 | 8.4 |
| random birth, price 2 | 0.025 | 0.08 | 0.00 | 0.89 | 7.4 | 0.00 | 0.00 | 0.01 | 0.03 | 1.00 | 1108 | 8.3 |
| own, price 4 | 0.007 | 0.61 | 0.00 | 0.98 | 7.5 | 0.58 | 0.58 | 1.18 | 0.01 | 1.00 | 998 | 8.4 |
| random fire, price 4 | 0.058 | 0.90 | 0.00 | 0.73 | 7.5 | 0.22 | 0.22 | 1.48 | 0.07 | 1.00 | 1052 | 8.4 |
| random birth, price 4 | 0.028 | 0.06 | 0.00 | 0.87 | 7.4 | 0.00 | 0.00 | 0.01 | 0.04 | 1.00 | 1110 | 8.3 |
| own, price 8 | 0.013 | 0.56 | 0.00 | 0.97 | 7.5 | 0.59 | 0.59 | 1.33 | 0.02 | 1.00 | 1000 | 8.4 |
| random fire, price 8 | 0.066 | 0.77 | 0.00 | 0.69 | 7.4 | 0.27 | 0.27 | 1.76 | 0.08 | 1.00 | 1024 | 8.5 |
| random birth, price 8 | 0.033 | 0.04 | 0.00 | 0.84 | 7.4 | 0.00 | 0.00 | 0.01 | 0.04 | 1.00 | 1114 | 8.3 |
| own, price 16 | 0.110 | 0.39 | 0.00 | 0.77 | 7.8 | 0.57 | 0.57 | 2.42 | 0.16 | 0.96 | 1054 | 8.1 |
| random fire, price 16 | 0.072 | 0.44 | 0.00 | 0.66 | 7.3 | 0.42 | 0.42 | 2.66 | 0.08 | 1.00 | 1006 | 8.6 |
| random birth, price 16 | 0.037 | 0.03 | 0.00 | 0.82 | 7.4 | 0.00 | 0.00 | 0.00 | 0.05 | 1.00 | 1116 | 8.3 |
| own, choosy, free | 0.008 | 0.67 | 0.20 | 0.98 | 7.5 | 0.59 | 0.59 | 1.30 | 0.01 | 1.00 | 1007 | 8.4 |
| own, choosy, price 1 | 0.008 | 0.64 | 0.19 | 0.98 | 7.5 | 0.60 | 0.60 | 1.35 | 0.01 | 1.00 | 1005 | 8.4 |
| own, choosy, price 2 | 0.008 | 0.65 | 0.20 | 0.98 | 7.5 | 0.60 | 0.60 | 1.36 | 0.01 | 1.00 | 1004 | 8.4 |
| own, choosy, price 4 | 0.009 | 0.65 | 0.22 | 0.97 | 7.5 | 0.60 | 0.60 | 1.59 | 0.01 | 1.00 | 1003 | 8.4 |
| own, choosy, price 8 | 0.025 | 0.59 | 0.27 | 0.94 | 7.5 | 0.60 | 0.60 | 1.96 | 0.04 | 0.99 | 1015 | 8.4 |
| own, choosy, price 16 | 0.244 | 0.41 | 0.54 | 0.49 | 8.4 | 0.53 | 0.53 | 3.96 | 0.35 | 0.91 | 1146 | 7.7 |

**Moving per arm** (both starts together, second half; rates per 1,000 predator-steps. Warmer, open and warmer:
the share of the camps in sight that is warmer, and warmer with room, for the average predator. Closed: the share
of camps with 14 members. Gain: the warmth a move gained as a share of the ceiling. Turned away and could not pay:
shares of the looks that found a camp warm enough).

| Arm | Moves | Turned away, rate | Too poor, rate | Warmer | Open and warmer | Closed | Largest camp | Fuel of movers | Gain | Born away | Turned away, share | Could not pay, share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| own, no moves | 0.000 | 0.000 | 0.000 | 0.441 | 0.368 | 0.099 | 14.0 |  |  | 1.41 |  |  |
| random fire, no moves | 0.000 | 0.000 | 0.000 | 0.495 | 0.486 | 0.019 | 14.0 |  |  | 0.89 |  |  |
| random birth, no moves | 0.000 | 0.000 | 0.000 | 0.456 | 0.450 | 0.008 | 14.0 |  |  | 8.19 |  |  |
| own, free | 0.484 | 0.070 | 0.000 | 0.066 | 0.058 | 0.019 | 14.0 | 0.004 | 0.082 | 0.93 | 0.125 | 0.000 |
| random fire, free | 5.555 | 0.130 | 0.000 | 0.465 | 0.455 | 0.022 | 14.0 | 0.056 | 0.063 | 0.96 | 0.023 | 0.000 |
| random birth, free | 0.423 | 0.008 | 0.000 | 0.336 | 0.330 | 0.009 | 14.0 | 0.024 | 0.049 | 8.23 | 0.019 | 0.000 |
| own, price 1 | 0.478 | 0.067 | 0.004 | 0.066 | 0.058 | 0.019 | 14.0 | 0.004 | 0.083 | 0.93 | 0.121 | 0.008 |
| random fire, price 1 | 5.491 | 0.124 | 0.048 | 0.466 | 0.456 | 0.021 | 14.0 | 0.060 | 0.065 | 0.95 | 0.022 | 0.009 |
| random birth, price 1 | 0.362 | 0.006 | 0.003 | 0.353 | 0.348 | 0.008 | 14.0 | 0.026 | 0.050 | 8.23 | 0.017 | 0.008 |
| own, price 2 | 0.473 | 0.063 | 0.008 | 0.069 | 0.061 | 0.018 | 14.0 | 0.004 | 0.083 | 0.93 | 0.115 | 0.016 |
| random fire, price 2 | 5.323 | 0.113 | 0.096 | 0.460 | 0.451 | 0.019 | 14.0 | 0.057 | 0.064 | 0.94 | 0.020 | 0.017 |
| random birth, price 2 | 0.341 | 0.006 | 0.006 | 0.363 | 0.358 | 0.008 | 14.0 | 0.027 | 0.049 | 8.23 | 0.017 | 0.017 |
| own, price 4 | 0.462 | 0.058 | 0.017 | 0.068 | 0.061 | 0.018 | 14.0 | 0.004 | 0.087 | 0.92 | 0.107 | 0.032 |
| random fire, price 4 | 5.080 | 0.099 | 0.194 | 0.461 | 0.453 | 0.017 | 14.0 | 0.060 | 0.064 | 0.93 | 0.018 | 0.036 |
| random birth, price 4 | 0.267 | 0.004 | 0.010 | 0.389 | 0.384 | 0.008 | 14.0 | 0.030 | 0.049 | 8.22 | 0.015 | 0.036 |
| own, price 8 | 0.442 | 0.049 | 0.037 | 0.078 | 0.071 | 0.017 | 14.0 | 0.009 | 0.093 | 0.92 | 0.092 | 0.070 |
| random fire, price 8 | 4.267 | 0.073 | 0.365 | 0.471 | 0.464 | 0.015 | 14.0 | 0.066 | 0.066 | 0.92 | 0.015 | 0.078 |
| random birth, price 8 | 0.180 | 0.003 | 0.015 | 0.413 | 0.407 | 0.008 | 14.0 | 0.033 | 0.051 | 8.22 | 0.014 | 0.076 |
| own, price 16 | 0.351 | 0.035 | 0.075 | 0.162 | 0.143 | 0.032 | 14.0 | 0.090 | 0.139 | 1.01 | 0.084 | 0.161 |
| random fire, price 16 | 2.204 | 0.037 | 0.480 | 0.475 | 0.469 | 0.014 | 14.0 | 0.073 | 0.070 | 0.90 | 0.014 | 0.176 |
| random birth, price 16 | 0.108 | 0.002 | 0.023 | 0.435 | 0.429 | 0.008 | 14.0 | 0.038 | 0.051 | 8.21 | 0.013 | 0.177 |
| own, choosy, free | 0.354 | 0.037 | 0.000 | 0.078 | 0.072 | 0.016 | 14.0 | 0.005 | 0.101 | 0.91 | 0.094 | 0.000 |
| own, choosy, price 1 | 0.343 | 0.035 | 0.003 | 0.080 | 0.074 | 0.017 | 14.0 | 0.004 | 0.103 | 0.91 | 0.090 | 0.008 |
| own, choosy, price 2 | 0.341 | 0.034 | 0.006 | 0.081 | 0.075 | 0.016 | 14.0 | 0.005 | 0.105 | 0.91 | 0.088 | 0.016 |
| own, choosy, price 4 | 0.330 | 0.031 | 0.012 | 0.084 | 0.078 | 0.016 | 14.0 | 0.005 | 0.108 | 0.90 | 0.084 | 0.033 |
| own, choosy, price 8 | 0.283 | 0.025 | 0.024 | 0.113 | 0.105 | 0.019 | 14.0 | 0.015 | 0.141 | 0.91 | 0.078 | 0.071 |
| own, choosy, price 16 | 0.133 | 0.020 | 0.028 | 0.308 | 0.271 | 0.053 | 14.0 | 0.186 | 0.372 | 1.14 | 0.150 | 0.150 |

**Moves over the whole run and the time course of fuel, own world** (moves per 1,000 predator-steps over every
row, the first half included: from nobody helping, from everybody helping, both, and the peak, which is the
highest mean over the runs of a start in one row; then the share of the rows of the second half with fuel at
most 0.15 and at least 0.25).

| Arm | Whole run, from none | From full | Both | Peak | Rows with fuel at most 0.15 | Rows with fuel at least 0.25 |
| --- | --- | --- | --- | --- | --- | --- |
| own, no moves | 0.000 | 0.000 | 0.000 | 0.000 | 0.0% | 100.0% |
| own, free | 0.466 | 0.484 | 0.475 | 0.872 | 100.0% | 0.0% |
| own, price 1 | 0.461 | 0.472 | 0.466 | 0.926 | 100.0% | 0.0% |
| own, price 2 | 0.454 | 0.468 | 0.461 | 0.722 | 100.0% | 0.0% |
| own, price 4 | 0.439 | 0.456 | 0.447 | 0.714 | 100.0% | 0.0% |
| own, price 8 | 0.428 | 0.409 | 0.418 | 0.562 | 98.8% | 1.2% |
| own, price 16 | 0.377 | 0.266 | 0.321 | 0.434 | 78.5% | 20.9% |
| own, choosy, free | 0.340 | 0.359 | 0.349 | 0.703 | 100.0% | 0.0% |
| own, choosy, price 1 | 0.331 | 0.356 | 0.343 | 0.783 | 100.0% | 0.0% |
| own, choosy, price 2 | 0.327 | 0.346 | 0.337 | 0.677 | 100.0% | 0.0% |
| own, choosy, price 4 | 0.315 | 0.329 | 0.322 | 0.534 | 100.0% | 0.0% |
| own, choosy, price 8 | 0.284 | 0.271 | 0.277 | 0.401 | 97.0% | 2.5% |
| own, choosy, price 16 | 0.190 | 0.088 | 0.139 | 0.241 | 54.1% | 45.0% |

## Prediction against outcome

| Event | Forecast | Outcome |
| --- | --- | --- |
| The reference holds (all three parts) | 95% | yes |
| Outside the verdict 1: some price brings helping back | 78% | **no** |
| The price that brings helping back is 1 | 5% | no |
| ... is 2 | 12% | no |
| ... is 4 | 25% | no |
| ... is 8 | 23% | no |
| ... is 16 | 13% | no |
| Test T; **PASSED** | **17%** | **no** |
| No verdict | 5% | no |
| At price 1 helping is lost | 70% | yes (20 and 20) |
| At price 16 helping arises and stays | 72% | **no** (0 and 9) |
| Helping arises and stays at a price and not at a higher one | 8% | no |
| The four checks hold at the price that brings helping back | 68% | no (no such price) |
| Outside the verdict 2: with choosy followers and free moves helping is lost | 60% | yes (20 and 20) |
| Outside the verdict 2: helping is back with choosy followers at the same price | 24% holds, 23% does not, 53% not made | not made |
| Outside the verdict 2: test T for choosy followers | 10% | no |
| Outside the verdict 3: following is kept at the price that brings helping back | 10% | not made (counts as no) |
| No run dies out | 90% | yes |

The verdict went as forecast (PASSED 17%, not passed), but the forecast behind it was wrong: three events put at 68
to 78% did not happen, all resting on the same expectation, that a price of 4 to 16 steps of upkeep would bring
helping back. They are one miss counted three times, not three. The expectation leaned on a reading (a price that
makes a typical move a loss lowers `move`). `move` did fall with the price, little up to price 8 and by about two
fifths at 16; what was overestimated is that it would fall far enough to bring helping back. The proposal for this
test gave "test passes about 45%"; by the registered bar it
did not pass, and it would not have passed by the looser wording either (some price brings helping back). The chance
that a pass leads to a design worth proposing for PredPreyGrass was put at about 8%; there is no pass and none is
proposed. In the four camp fire tests before this one, the forecasts of PASSED were 55% (no), 70% (yes), 35% (no)
and 50% (yes); here the verdict went as forecast and the expectation behind it did not.

## What this does not show

- A framework level: no named invaders against neutral markers were run.
- That no price would bring helping back. Five prices were run, the highest the upkeep of 16 steps; at that one
  helping was partly held from a full start. Higher prices were not run.
- Why the price did so little. The reading above (moves are rare in a life, so the price is a small cost) was worked
  out after the run from numbers the run reports; no arm tests it.
- That choosy followers keep helping at the highest price: 16 of 20 runs from a full start is below the bar of 18,
  and from nobody helping it arose in 2 of 20. Which runs stayed above the bar from row to row was not followed.
- That a price in PredPreyGrass would do as little, or as much: the price here is flat, paid at once and goes to
  nobody, and a move takes no time; in a world with distance a move takes steps in which a predator also does not
  hunt or sit at a fire.
- Anything about a price by distance, or a price on newborns' placement (newborns are placed free).
- Why helping holds on the own ground without moves, or why free moves lose it: the measures per arm describe the
  arms and do not separate causes.
- Anything about hunting on more grounds, other fuel costs, other limits on joining, a looking range other than 3,
  or another world size or run length.
- That kinship is the cause where helping holds: random birth also changes who competes with whom, and random fire
  also changes where and how evenly the warmth falls.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.

## Decision

Hard stop, as registered: one attempt, no other prices, rules for the price or for moving, fuel costs or bars. The
line is closed again; a further step needs the user.

**For PredPreyGrass:** no port and no further step is proposed. On the own ground the camp fire's helping has so far
held only where predators cannot move to a warmer camp, or move without regard to warmth; both are set by hand. This
test asked whether an ordinary cost of travel could stand in for them. At the prices run it did not: up to the
upkeep of 8 steps a price changed little, and at 16 steps helping did not arise with the screen's followers (in 2
of 20 runs with choosy ones). So the route "a realistic cost of travel removes the obstacle" is not supported by
this test, within its limits (a flat price, five values). The paper note found no room for the camp fire's rule in
PredPreyGrass as it is (PredPreyGrass `research_notes/camp_fire_in_predpreygrass`); this test does not change that.

## Review of the write-up (Codex, gpt-6.3-astra, medium, 2027-01-01)

Given the write-up, the registered tests and readings, and an independent recount from the raw runs (own code, equal
to `data/judge.json` on every count and number). The review confirmed the verdict NOT PASSED as the registration
defines it, every row of the table against the registered criteria, the numbers in the write-up and in the README,
the arithmetic of the reading after the run and the forecast table. Its findings, all handled:

1. **"Still being lost" said more than the counts show.** The counts of runs above 0.25 at single rows fell, but
   which runs they were was not followed. The text now gives the counts and says that lasting is not shown.
2. **The reading after the run drew too much from an average.** What followers paid per life on average does not
   give the strength of selection on `move`, and one move per 17 lives is a rate seen where helping was lost, not a
   rate shown to be enough for it. Reworded as a possible part of the explanation.
3. **Registered measures were missing from the write-up.** Added as the section "Reported measures": the three parts
   of test T and the comparison with no moves at every price for both kinds of follower, the traits and the moving
   per arm, the moves over the whole run and the shares of rows by fuel, with where the series per run are on file.
4. **"Only a little" and "`move` hardly fell" fit the prices up to 8 only.** At 16 moves fell to 82% and 63% and
   `move` by about two fifths; said so, also under the forecast: the fall of `move` held in direction, and what was
   overestimated is that it would bring helping back.
5. Smaller points: the choosy followers "also missed the bars" (their counts at the highest price are higher); the
   numbers below 0.07 are means over the second half; the three missed forecasts are one miss counted three times;
   the note for PredPreyGrass names the screen's followers and cites the paper note instead of "no design is known".

A second review limited to the changed passages (gpt-reserve, medium) found all of these resolved, no sentence in
them stronger than the facts support and no number at odds with the recount.
