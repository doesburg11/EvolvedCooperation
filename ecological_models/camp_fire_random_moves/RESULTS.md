# Camp fire, random moves between camps: results

## The registered test (2026-12-31): PASSED

**Verdict: with hunting on the own ground, helping arose and stayed when predators moved to camps drawn at random at
least as often as they moved to warmer camps at the most; with moves to warmer camps it was lost, as before.** Random
moves were not free: the fuel brought fell with every step up in their rate, and at four times the tested rate helping
missed the bars. A further arm, outside the verdict, lost helping by the same bar as moves to warmer camps did (fuel
at most 0.15 in 20 of 20 runs from each start; mean 0.018 against 0.006): there a predator that had seen a warmer
camp left and landed in a camp drawn at random. Hard stop: one attempt, no retuning.

Registration: [PREREG.md](PREREG.md), code and text at `03831a1`, code hash `34cdd47bec2ee7db`. Run 2026-12-31,
23:16:20 to 23:24:45 (8 minutes on 30 workers, 4.15 CPU-hours; forecast about 5), one attempt, no deviation. The 101
tests passed first. 920 runs; predators died out in none. Command (repo root):
`ecological_models/camp_fire_random_moves/run_all.sh` (Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2). Raw
output: `data/evolve.jsonl`; verdict: `data/judge.json`; log: `data/run.log`.

Every run has hunting on the camp's own ground only, 14 places per camp and the fuel cost of 1.90. **Moves to warmer
camps:** a predator with the evolving trait `move` looks at a camp near by now and then and moves there if it would be
warmer there and the camp has room (the screen's following). **Random moves:** every predator alike, with a fixed
chance per step, draws a camp near by and moves there if it has room, warmer or not; the chance is given as tries per
1,000 predator-steps. **Leaving as for warmth, landing at random:** a predator that has looked and found a warmer camp
with room does not go there but to a second camp drawn at random, if that has room. A run's fuel is the mean fuel
trait over its second half (0 = no help, 1 = full; mutation alone would give about 0.5). Every count below is out of
20 runs; "20 and 20" gives the two starts (from nobody helping, from everybody helping). Moves made are moves to
another camp per 1,000 predator-steps, over all rows of the 40 runs of an arm.

| Moving in the own world | Moves made | Own world: runs with fuel at least 0.25 | Own world: mean fuel | Random fire: runs with fuel at most 0.15 | Random birth, the same | Four checks |
| --- | --- | --- | --- | --- | --- | --- |
| **none** | 0 | **20 and 20** | 0.52 | 20 and 19 | 20 and 20 | hold |
| **to warmer camps** | 0.48 (peak 0.93) | **0 and 0** | 0.006 | | | |
| leaving as for warmth, landing at random | 1.59 (peak 2.86) | 0 and 0 | 0.018 | | | |
| random, 0.15 tries | 0.13 | 20 and 20 | 0.51 | 20 and 20 | 20 and 20 | hold |
| random, 0.3 tries | 0.26 | 20 and 20 | 0.50 | 20 and 20 | 20 and 20 | hold |
| random, 0.6 tries | 0.53 | 20 and 20 | 0.48 | 20 and 20 | 20 and 20 | hold |
| **random, 1.2 tries (the tested rate)** | 1.08 | **20 and 20** | 0.44 | 20 and 20 | 20 and 20 | hold |
| random, 2.4 tries | 2.20 | 18 and 20 | 0.32 | 20 and 20 | 20 and 20 | hold |
| random, 4.8 tries | 4.48 | 2 and 3 | 0.21 | 20 and 20 | 20 and 20 | do not hold |

The two controls were run with no moves and with random moves only, as registered. The peak is the highest mean over
the 20 runs of a start in one row of 5,000 steps; for moves to warmer camps it fell in the third row from everybody
helping.

**Against each registered criterion.**

| Registered test | Result | Numbers (from nobody helping; from everybody helping) |
| --- | --- | --- |
| Reference 1: with no moves helping arises and stays | **holds** | 20 and 20 runs with fuel at least 0.25 (mean 0.522; 0.519) |
| Reference 2: with moves to warmer camps helping is lost | **holds** | fuel at most 0.15 in 20 and 20 runs (mean 0.006 from each start; highest run 0.009) |
| Reference 3: fuel lower with moves to warmer camps than with no moves | **holds** | 0.006 against 0.522 (0.515 lower); 0.006 against 0.519 (0.512 lower); p 3.4e-8 each |
| The rate that is tested: the lowest chance whose random moves made are at least the peak of moves to warmer camps | **1.2 tries** | 1.076 moves made per 1,000 predator-steps against a peak of 0.932 (1.15 times the peak); the chance of 0.6 made 0.532, below the peak |
| Test R: at that rate helping arises and stays | **holds** | 20 and 20 |
| Test R: at that rate fuel is higher than with moves to warmer camps | **holds** | 0.437 against 0.006 (0.431 higher); 0.440 against 0.006 (0.434 higher); p 3.4e-8 each |
| **Verdict** | **PASSED** | the reference and test R hold |
| Outside the verdict 1: the same at the rate matching the mean of moves to warmer camps | **holds** | the rate is 0.6 tries (0.532 moves made against a mean of 0.480): 20 and 20; fuel 0.484 and 0.479 against 0.006 |
| Outside the verdict 2: leaving as for warmth, landing at random: helping arises and stays, with more fuel than with moves to warmer camps | **does not hold** | 0 and 0 runs with fuel at least 0.25; fuel 0.017 and 0.019 against 0.006 (0.011 and 0.012 higher, 0.10 needed; p 3.4e-8 each) |
| Outside the verdict 3: random moves at the tested rate lower fuel against no moves | **not shown** | 0.437 against 0.522 (0.085 lower); 0.440 against 0.519 (0.079 lower); 0.10 needed; p 3.4e-8 and 4.6e-8 |

p 3.4e-8 is the smallest value the test can give with 20 runs against 20: every run on one side is below every run on
the other.

**By the registered reading.**

- **The verdict.** At this cost, world size and run length, on the own ground: random moves at the tested rate did not
  lose helping by the bars, and moves to warmer camps did. Over the whole run predators made 2.2 times as many random
  moves at that rate as moves to warmer camps (1.076 against 0.480 per 1,000 predator-steps). The two rules differ in
  who moves, when and where; the verdict does not say which of these matters, and so does not show that the choice of
  warm camps is the cause.
- **The tested rate.** The registered caution about the chance just below does not apply: random moves at 0.6 tries
  were at 0.57 of the peak, not within 10% of it. Helping arose and stayed there too (outside the verdict 1), so the
  answer does not depend on whether the mean or the peak is taken as the match.
- **Random moves cost fuel** (outside the verdict 3 and the reported rates). At the tested rate fuel was 0.08 lower
  than with no moves, which misses the registered bar of 0.10: not shown by the rule. The runs themselves were
  apart: from nobody helping every run with random moves was below every run with no moves, and from everybody
  helping all but 2 of the 400 pairs of runs were. At 2.4 and 4.8 tries the difference was shown by the rule (0.20
  and 0.31 lower, from each start). These arms differ from the arm with no moves in the one setting and no run died
  out, so the lower fuel at those two rates is an effect of random moves in this model. Helping still met checks 1
  and 2 at 2.4 tries (18 and 20 runs) and missed them at 4.8 (2 and 3 runs; in 34 of the 40 runs there fuel was
  between the two bars, 0.15 and 0.25).
- **Leaving as for warmth, landing at random** (outside the verdict 2). Helping was lost: fuel at most 0.15 in 20 and
  20 runs, 0.018 on average. So in this model helping is also lost when a predator that has seen a warmer camp lands
  in a camp drawn at random. As registered, that arm does not change the landing place alone, and it did not: `move`
  evolved higher (0.92 against 0.66 over the second half), predators moved 3.3 times as often (1.59 against 0.48 per
  1,000 predator-steps), and a move gained far less warmth, though still some on average (0.015 of the ceiling
  against 0.083). What the two arms share is the rule for who may leave and when: a predator that carries `move` and
  has just seen a warmer camp with room. From everybody helping, the mean fuel was below 0.06 by step 15,000 in both
  arms.

**Random moves, rate by rate** (reported; the comparison with no moves is the registered rule, from each start).

| Tries per 1,000 predator-steps | Moves made | Fuel (from nobody; from everybody helping) | Lower than with no moves by | By the rule | Camp-mates | Their relatedness r | Predators |
| --- | --- | --- | --- | --- | --- | --- | --- |
| none | 0 | 0.522; 0.519 | | | 9.5 | 0.42 | 1,323 |
| 0.15 | 0.13 | 0.507; 0.512 | 0.015; 0.007 | not shown | 9.4 | 0.41 | 1,319 |
| 0.3 | 0.26 | 0.498; 0.496 | 0.024; 0.023 | not shown | 9.4 | 0.39 | 1,315 |
| 0.6 | 0.53 | 0.484; 0.479 | 0.038; 0.040 | not shown | 9.3 | 0.36 | 1,309 |
| **1.2** | 1.08 | 0.437; 0.440 | 0.085; 0.079 | not shown | 9.2 | 0.33 | 1,283 |
| 2.4 | 2.20 | 0.317; 0.321 | 0.205; 0.197 | shown | 8.7 | 0.27 | 1,221 |
| 4.8 | 4.48 | 0.208; 0.212 | 0.314; 0.307 | shown | 8.3 | 0.20 | 1,173 |

Fuel, the relatedness of camp-mates and the number of predators all fell step by step with the rate; no rate kept
helping where a lower one lost it. Both controls lost helping at every rate (fuel at most 0.15 in 20 and 20 runs;
highest control run 0.13), and with no moves the random fire was again narrow (20 and 19 runs; one run at 0.152).

**The three kinds of moving side by side** (reported; own world, both starts together; measures over the second half
of the runs unless said otherwise).

| | To warmer camps | Leaving as for warmth, landing at random | Random, 1.2 tries | Random, 2.4 tries |
| --- | --- | --- | --- | --- |
| Runs with fuel at least 0.25 | 0 and 0 | 0 and 0 | 20 and 20 | 18 and 20 |
| Mean fuel | 0.006 | 0.018 | 0.438 | 0.319 |
| Moves made per 1,000 predator-steps, whole run | 0.48 | 1.59 | 1.08 | 2.20 |
| The same in the highest row (mean over a start's runs) | 0.93 | 2.86 | 1.14 | 2.28 |
| Evolved `move` | 0.66 | 0.92 | none | none |
| Share of tries turned away by a full camp | 0.13 | 0.06 | 0.08 | 0.06 |
| Warmth gained by a move, as a share of the ceiling | 0.083 | 0.015 | -0.047 | -0.034 |
| Fuel of the movers, against everybody's | 0.004 against 0.006 | 0.008 against 0.018 | 0.437 against 0.438 | 0.320 against 0.319 |
| Camp-mates | 7.5 | 7.6 | 9.2 | 8.7 |
| Their relatedness r | 0.57 | 0.41 | 0.33 | 0.27 |
| Predators | 996 | 1,046 | 1,283 | 1,221 |
| Newborns starting away from the mother's camp, per 1,000 predator-steps | 0.93 | 0.92 | 1.31 | 1.17 |

Three descriptions, none of them a registered comparison:

- By the number of moves, the arm that lands at random (1.59) lies between random moves at 1.2 tries (1.08) and at 2.4
  tries (2.20). Helping met checks 1 and 2 at both of those and was lost in that arm. These arms differ in several
  things at once (who leaves, when, and an evolved trait against a fixed chance), so this describes them and tests
  nothing.
- A random move lost warmth on average (-0.05 of the ceiling). One plausible reason is that predators sit more often
  in the fuller, warmer camps than a camp drawn at random is; it was not checked.
- Camp-mates were more related with moves to warmer camps (0.57) than with no moves (0.42), as in the join limit
  test, and helping was lost; with random moves at the tested rate they were less related (0.33) and helping stayed.
  On the own ground the competitors are the camp-mates (r equals r_c in every arm), so this relatedness says little
  here about whether helping pays.

**One reading that fits all arms, not tested:** what goes with the loss of helping on the own ground is predators
leaving a camp once a warmer one is in sight, wherever they then land; mixing between camps as such lowers the fuel
brought gradually, and helping misses the bars for arising and staying only at the highest rate tested (where fuel
was still between the two bars in most runs, not lost). No arm changed who leaves while keeping everything else, so
the reading rests on comparisons between arms that differ in more than one way.

All reported measures per arm (the 23 arms, with the evolved `move`, the share that never helps, sorting, warmth, the
share below the ceiling, births and the nine counts) are in `data/judge.json` under "measures, both starts"; fuel,
`move` and moves over time for every run are in `data/evolve.jsonl`. The largest camp any run had was 14.

## Prediction against outcome

| Event | Forecast | Outcome |
| --- | --- | --- |
| The reference holds (all three parts) | 95% | yes |
| With moves to warmer camps helping is lost | 98% | yes (20 and 20) |
| The tested rate is 1.2 | 75% | yes |
| The tested rate is 2.4 | 22% | no |
| No chance is high enough | under 1% | no |
| Test R: helping arises and stays at the tested rate | 55% | yes (20 and 20) |
| Test R | 55% | yes |
| **PASSED** | **50%** | **yes** |
| No verdict | 5% | no |
| Outside the verdict 1: the rate matching the mean is 0.6 | 80% | yes |
| Outside the verdict 1: holds | 72% | yes |
| Outside the verdict 2: leaving as for warmth, landing at random holds | 35% | no (0 and 0) |
| Outside the verdict 3: random moves at the tested rate lower fuel against no moves | 50% | no (0.08 lower, 0.10 needed) |
| The four checks hold at the tested rate | 48% | yes |
| Helping arises and stays at the lowest rate (0.15) | 90% | yes |
| Helping arises and stays at the highest rate (4.8) | 12% | no |
| Helping arises and stays at a rate and not at a lower one | 5% | no |
| No run dies out | 90% | yes |

Every forecast above 50% came out yes. Of the two at 50%, one did (PASSED) and one did not (outside the verdict 3).
Of those below 50%, all came out no but one at 48% (the four checks at the tested rate). Test R was put near even
(55%) and passed with room: 20 and 20 runs, fuel 0.44 where 0.25 was needed. One event does not show whether 55% was
too low. The chance that a pass leads to a design worth proposing for PredPreyGrass was put at about 5%; none is
proposed (see the decision).

## What this does not show

- A framework level: no named invaders against neutral markers were run.
- Which difference between random moves and moves to warmer camps matters. The verdict compares the two rules as
  wholes. The arm that lands at random keeps the screen's rule for who may leave, and helping was lost in it; but it
  also had more moves, a higher evolved `move` and a small gain in warmth per move, so it does not isolate the rule
  for leaving either.
- That the rates were matched in every respect: random moves are spread evenly over the run and over all predators;
  moves to warmer camps come in bursts and are made by the predators that carry `move`.
- Why helping holds on the own ground without moves, or why random moves lower fuel: the measures per arm describe
  the arms and do not separate causes.
- Whether predators would come to move at random: the chance is set by hand, the same for all, and does not evolve.
  Where `move` could evolve, it rose (0.66 and 0.92) and helping was lost.
- Anything about hunting on more grounds, other costs, other limits on joining, a looking range other than 3, or
  another world size or run length.
- That kinship is the cause where helping holds: random birth also changes who competes with whom, and random fire
  also changes where and how evenly the warmth falls.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.

## Decision

Hard stop, as registered: one attempt, no other chances, rules for moving, costs or bars. The line is closed again;
a further step needs the user.

**For PredPreyGrass:** no port and no further step is proposed. The pass weakens the assumption under which helping
held on the own ground from "predators cannot move" to "predators move without regard to warmth". That is still set
by hand: in the two arms where the trait `move` could evolve it rose (to 0.66 and 0.92), and helping was lost in
both, also where a leaver landed at random. In PredPreyGrass predators learn where to go. Whether a design can keep helping there while
predators are free to leave for warmer places is an open obstacle; this test did not isolate leaving, and it measured
the warmth a move gains, not what leaving is worth in offspring. No design is known that meets the entry checks.

## Review of the write-up (Codex, gpt-6.3-astra, medium, 2026-12-31)

Given the write-up, the registered tests and readings, and an independent recount from the raw runs (own code, equal
to `data/judge.json` on every count and number). The review confirmed the verdict PASSED as the registration defines
it, the three tests outside the verdict by their own bars, every number in the write-up and in the README, and the
forecast table; it found the sentence on the effect of random moves at 2.4 and 4.8 tries justified, and the readings
of the pass and of the arm that lands at random within what was registered. Three sentences claimed too much and
were changed: "loses helping only at a much higher rate" (at 4.8 tries helping missed the bars for arising and
staying, with fuel mostly between the bars, which is not the bar for lost); a judgement on the forecast drawn from
one outcome; and "a design would have to make leaving for warmth not pay" (the test does not isolate leaving and
measures warmth gained, not offspring).

A targeted re-review of the changed passages (Codex, gpt-reserve, medium) found the three resolved and two phrases
still too strong, changed without a further review: "lost helping nearly as completely" (now: lost by the same bar,
with the two means) and "where predators could evolve to leave on seeing a warmer camp, they did" (now: the trait
`move` rose in both arms where it could evolve, and helping was lost in both).
