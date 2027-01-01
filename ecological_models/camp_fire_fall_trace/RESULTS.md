# Camp fire, what a fall of helping is made of: results

## The registered measurement (2027-01-01): NO EXCESS FOUND

**Verdict: NO EXCESS FOUND.** By the registered rule ([PREREG.md](PREREG.md), section 5):

- **Data checks:** passed for all 720 runs; none died out (so not INVALID).
- **Check of the method** (random fire): passed. Low mutants of helpers left 4.90 times the descendants of their
  twins (interval 4.06 to 6.02, the whole of it above 2; 17,521 pairs): test B is MORE there.
- **Random birth, usual rate of fuel mutations:** test B **SAME**, ratio 0.97 (0.86 to 1.10; 47,818 pairs); test A
  **BOTH**, 172 of 325 falls made of new lines (53%; 48% to 58%). Reading: NO EXCESS FOUND.
- **Random birth, a tenth of the fuel mutations:** test B **FEWER**, ratio 0.87 (0.78 to 0.97; 82,839 pairs); test
  A **UNCLEAR**, 99 of 133 falls made of new lines (74%; 68% to 81%: above a half, but under the 75% that NEW asks
  and not within 25% to 75%). Reading: NO EXCESS FOUND.
- Both judged settings have the same reading, so that is the verdict.

**What was found, in short.**

- Where newborns start in a random camp, **no excess of descendants was found** for low-fuel newborns of helpers
  born while helping was up and few predators brought low fuel (at most 5%), set against newborns of about the same
  moment whose fuel did not change: 5,000 steps later they had 0.97 times as many descendants at the usual rate of
  fuel mutations (0.86 to 1.10) and 0.87 times as many with a tenth of them (0.78 to 0.97). At the usual rate the
  figure was near 1 at every time it was counted, from 1,000 to 20,000 steps (1.04, 1.00, 0.97, 1.01, 1.06), each
  with an interval that holds 1.
- The same count in the same batch did find a difference where one was expected. Where the fire warms a random
  camp such mutants left 4.9 times as many descendants as their twins (4.06 to 6.02), and where newborns start
  near their mother about half as many (0.52; 0.48 to 0.56). The intervals for random birth lie between those two,
  apart from both.
- **What a fall is made of:** at the usual rate about half of the falls (53%) had more than half of their low-fuel
  predators in lines that came to low fuel after helping last came up; in the other falls at least half were of
  low-fuel lines from before. With a tenth of the mutations about three quarters of the falls (74%) were made of
  new lines. At the median, nine tenths of a fall's low-fuel predators were of 2 lines at the usual rate and of 1
  line with a tenth, and the largest line had come to low fuel about 50,000 and 42,000 steps before the last row at
  which helping was still up (some 375 and 315 lifetimes). Only the age of the largest line was measured, not its
  course over those steps.
- So the reading the test before pointed to, that a fall is started by a low-fuel mutant that gains among helpers
  from the moment it is rare, is **not supported**: no excess was found for such mutants, and one of more than
  double lies outside both intervals (the largest excess inside them is 10%, at the usual rate). The reading is
  not excluded: the test counts descendants at one moment, and the two tests read different sets of lines. Nor is
  this the same as showing that helping is protected there: at the usual rate the interval holds 1, and with a
  tenth the shortfall is small next to the one with newborns near their mother.
- What does make a low-fuel line take over is not resolved. Two things in the reported figures may bear on it, and
  neither was a registered test: at the usual rate, low mutants of helpers born when low fuel was no longer rare
  (10% to 20% of predators) left 1.27 times the descendants of their twins (1.09 to 1.50); and falls came about
  eight times less often with a tenth of the mutations (0.48 against 3.83 per 100 rows with helping up).

**Run.** Registered code at commit `1d56e44` (hash `c8cccc0c99cf5f84`; registration in [PREREG.md](PREREG.md)).
Command, from the repository root:

```bash
systemd-run --user --unit=camp-fire-fall-trace --collect \
  /home/doesburg/Projects/EvolvedCooperation/ecological_models/camp_fire_fall_trace/run_all.sh
```

Started 2027-01-01 18:36:21 with the module's tests (47 passed); the runs took from 18:36:42 to 19:03:07 on 30
workers (13.08 CPU-hours; about 140 CPU-seconds per run of 1,000,000 steps); the stage that judges ended 19:03:09.
Raw output: [`data/evolve.jsonl`](data/evolve.jsonl) (one line per run: its rows, its falls with their lines, and
the fates of its fuel lines and twins per class), [`data/judge.json`](data/judge.json) (the tests, the verdict and
every table) and [`data/run.log`](data/run.log). All 720 registered runs are on file; none died out; the world's
own recount found nothing wrong in any run and everything fitted in the tables; every check on the runs on file
passed (the stage that judges stops without a verdict otherwise). No twin was born more than 2 steps after its
line.

A recount script of mine that uses no code of the module read the files after the verdict and agrees with the
stage that judges on every point it recounts: the falls, which of them are made of new lines, the pairs and
descendants of test B, both intervals of every setting (and, with another seed for the resamples, intervals that
differ by 0.005 at most, and by 0.015 for the random fire), the outcomes, the readings, the check of
the method, the verdict and the four comparisons beside it. It shows that two reckonings agree on the runs on
file, not that the runs are right.

**The settings.** Every run has hunting on the camp's own ground, 14 places per camp, the fuel cost of 1.90 (times
the warmth a helper gives itself), newcomers that keep hunting at home, and every predator following warm camps at
the highest rate (held fixed): the world of
[`../camp_fire_random_birth_cause`](../camp_fire_random_birth_cause/README.md), with a record of descent that only
watches. Four settings: newborns in a random camp at the usual rate of fuel mutations (80 runs) and with a tenth of
them from the first step (200 runs), both judged; newborns near their mother (40 runs) and a fire that warms a
random camp (400 runs of 20,000 steps, everybody starting with fuel 0.5), both beside the verdict. The long runs
have 1,000,000 steps and are read after step 200,000. A row is 5,000 steps.
**Low** fuel is at most 0.15, a **helper** brings at least 0.25. A **fall** is the first row with mean fuel at
0.15 or less after helping was up (a row at 0.25 or more). A **twin** of a newborn whose fuel changed is a later
newborn whose fuel is its mother's (the next one not yet taken). Intervals are 95%, by resampling the runs of each
start.

### Test A, what a fall is made of

**Test A, what a fall is made of** (falls read: low row after step 200,000; for the random fire from step 1).

| Setting | Runs | Falls read | Made of new lines | Share | Interval (95%) | Outcome |
|---|---|---|---|---|---|---|
| **Random birth, usual rate** | 80 | 325 | 172 | 53% | 48% to 58% | BOTH |
| &nbsp;&nbsp;from 0 | 40 | 166 | 84 | 51% | 43% to 59% | (BOTH) |
| &nbsp;&nbsp;from 1 | 40 | 159 | 88 | 55% | 49% to 62% | (BOTH) |
| **Random birth, a tenth of the fuel mutations** | 200 | 133 | 99 | 74% | 68% to 81% | UNCLEAR |
| &nbsp;&nbsp;from 0 | 100 | 68 | 49 | 72% | 61% to 82% | (UNCLEAR) |
| &nbsp;&nbsp;from 1 | 100 | 65 | 50 | 77% | 69% to 85% | (NEW) |
| **Newborns near their mother** | 40 | 0 | 0 | - | - | TOO FEW |
| &nbsp;&nbsp;from 0 | 20 | 0 | 0 | - | - | (TOO FEW) |
| &nbsp;&nbsp;from 1 | 20 | 0 | 0 | - | - | (TOO FEW) |
| **Random fire** | 400 | 237 | 237 | 100% | 100% to 100% | NEW |

A fall is *made of new lines* when more than half of its low-fuel predators, at its low row, descend from a birth
that brought their line to low fuel after the fall's time up began. At the usual rate the share of such falls is
close to a half from both starts, and its interval lies inside 25% to 75%: the registered outcome BOTH. With a
tenth of the mutations it is 74%: the interval is above a half, but the share is a hair under the 75% that NEW
asks (99 of 133; 100 would have reached it), so the outcome is UNCLEAR; from everybody helping alone it is NEW (50 of
65), from nobody helping UNCLEAR (49 of 68). With newborns near their mother there was no fall. With a random
fire every fall is of new lines, as it must be: those runs start with nobody at low fuel.

### Test B, do low mutants of helpers leave more descendants than their twins

**Test B, descendants of low mutants of helpers per descendant of their twins** (born after the step from which the
setting is read, while helping was up and low fuel rare; counted 5,000 steps later).

| Setting | Pairs | Descendants of the mutants | Descendants of the twins | Ratio | Interval (95%) | Outcome |
|---|---|---|---|---|---|---|
| **Random birth, usual rate** | 47,818 | 42,041 | 43,449 | 0.97 | 0.86 to 1.10 | SAME |
| &nbsp;&nbsp;from 0 | 25,061 | 21,190 | 23,216 | 0.91 | 0.76 to 1.11 | (SAME) |
| &nbsp;&nbsp;from 1 | 22,757 | 20,851 | 20,233 | 1.03 | 0.88 to 1.22 | (SAME) |
| **Random birth, a tenth of the fuel mutations** | 82,839 | 64,848 | 74,578 | 0.87 | 0.78 to 0.97 | FEWER |
| &nbsp;&nbsp;from 0 | 39,632 | 31,441 | 34,176 | 0.92 | 0.78 to 1.09 | (SAME) |
| &nbsp;&nbsp;from 1 | 43,207 | 33,407 | 40,402 | 0.83 | 0.72 to 0.95 | (FEWER) |
| **Newborns near their mother** | 175,119 | 77,339 | 149,305 | 0.52 | 0.48 to 0.56 | FEWER |
| &nbsp;&nbsp;from 0 | 86,156 | 39,601 | 72,400 | 0.55 | 0.50 to 0.60 | (FEWER) |
| &nbsp;&nbsp;from 1 | 88,963 | 37,738 | 76,905 | 0.49 | 0.44 to 0.55 | (FEWER) |
| **Random fire** | 17,521 | 75,778 | 15,454 | 4.90 | 4.06 to 6.02 | MORE |

Read: at the usual rate the 47,818 low mutants of helpers born while helping was up and low fuel was rare had
42,041 living descendants 5,000 steps later, their twins 43,449. With a tenth of the mutations 64,848 against
74,578: fewer, with an interval that ends just below 1 (0.97); per start one interval holds 1 (0.78 to 1.09) and
one does not (0.72 to 0.95). The difference between the two starts seen in the rehearsal at the usual rate (1.47
and 0.78) did not come back (0.91 and 1.03).

### Check of the method, and the two settings beside the verdict

With a random fire the fire made with a predator's fuel warms a camp drawn at random, and helping was lost there
in every earlier run. Low mutants of helpers left 4.90 times the descendants of their twins there (4.06 to 6.02):
the check passes, so the method can see a large excess. With newborns near their mother, where helping was kept
in every earlier run, they left 0.52 times as many (0.48 to 0.56): FEWER, as forecast. The four registered
comparisons all hold: the interval with random birth lies above the one with newborns near their mother, at the
usual rate (0.86 to 1.10 against 0.48 to 0.56) and with a tenth (0.78 to 0.97), and the interval with a random
fire (4.06 to 6.02) lies above both. That places random birth between the two: no excess as with a random fire,
and not the shortfall by half seen with newborns near their mother. (The setting with newborns near their mother
differs from random birth in a newborn's hunting ground too, so the difference between them is not shown to be
kinship's.)

## Reported beside the verdict (registered, no part of it)

**The ratio at each horizon** (the same rule for which lines count; a pair enters where both follow-ups are
available, so the pairs differ a little by row; 5,000 is the registered one).

| Setting | 1,000 steps | 2,000 | 5,000 | 10,000 | 20,000 |
|---|---|---|---|---|---|
| Random birth, usual rate | 1.04 (0.97 to 1.12) | 1.00 (0.92 to 1.09) | 0.97 (0.86 to 1.10) | 1.01 (0.84 to 1.22) | 1.06 (0.82 to 1.38) |
| Random birth, a tenth of the fuel mutations | 1.02 (0.97 to 1.07) | 0.98 (0.92 to 1.05) | 0.87 (0.78 to 0.97) | 0.78 (0.66 to 0.91) | 0.85 (0.68 to 1.06) |
| Newborns near their mother | 0.90 (0.87 to 0.93) | 0.79 (0.75 to 0.83) | 0.52 (0.48 to 0.56) | 0.31 (0.28 to 0.35) | 0.17 (0.14 to 0.21) |
| Random fire | 1.54 (1.40 to 1.69) | 2.12 (1.86 to 2.43) | 4.90 (4.06 to 6.02) | 11.73 (9.00 to 15.79) | - (-) |

At the usual rate the ratio is near 1 at every horizon, each interval holding 1. With a tenth the interval lies
below 1 at 5,000 and 10,000 steps (0.87 and 0.78) and holds 1 at 1,000, 2,000 and 20,000; with newborns near their
mother it falls from 0.90 at 1,000 steps to 0.17 at 20,000; with a random fire
it rises from 1.54 to 11.7 at 10,000 (those runs end at 20,000 steps, so nothing is counted that late).

**Lines with a living descendant, and with at least 20, at each horizon** (share of the pairs counted then: mutants
/ twins).

| Setting | | 1,000 steps | 2,000 | 5,000 | 10,000 | 20,000 |
|---|---|---|---|---|---|---|
| Random birth, usual rate | a living descendant | 7.8% / 7.5% | 4.1% / 3.9% | 1.6% / 1.7% | 0.8% / 0.9% | 0.5% / 0.4% |
|  | at least 20 | 1.4% / 1.3% | 1.6% / 1.6% | 1.2% / 1.2% | 0.7% / 0.7% | 0.4% / 0.4% |
| Random birth, a tenth of the fuel mutations | a living descendant | 8.0% / 8.0% | 4.0% / 4.1% | 1.6% / 1.7% | 0.7% / 0.9% | 0.4% / 0.5% |
|  | at least 20 | 1.4% / 1.3% | 1.6% / 1.7% | 1.1% / 1.2% | 0.6% / 0.8% | 0.3% / 0.4% |
| Newborns near their mother | a living descendant | 7.9% / 7.8% | 3.9% / 4.1% | 1.2% / 1.7% | 0.5% / 0.9% | 0.1% / 0.4% |
|  | at least 20 | 1.0% / 1.2% | 1.2% / 1.6% | 0.7% / 1.2% | 0.3% / 0.7% | 0.1% / 0.4% |
| Random fire | a living descendant | 10.2% / 8.1% | 6.3% / 4.2% | 4.0% / 1.8% | 3.2% / 0.8% | - |
|  | at least 20 | 2.3% / 1.2% | 3.4% / 1.6% | 3.5% / 1.2% | 3.1% / 0.6% | - |

The same in numbers of lines: with random birth about as many mutants as twins still had a living descendant, and
about as many had at least 20 (at 5,000 steps 555 mutants and 590 twins at the usual rate, 905 and 1,025 with a
tenth). With newborns near their mother fewer mutants than twins did (1,283 against 2,047), with a random fire
about three times as many (608 against 207).

**The ratio by the state of the world at the mutant's birth** (5,000 steps; low mutants of helpers).

| Setting | Mean fuel 0.25 to 0.35 | 0.35 to 0.45 | 0.45 or more | Low share at most 2% | 2 to 5% | 5 to 10% | 10 to 20% | 20 to 50% | above 50% | Helping up, any low share |
|---|---|---|---|---|---|---|---|---|---|---|
| Random birth, usual rate | 0.57 (0.23 to 1.25; 1,359) | 0.83 (0.67 to 1.03; 15,265) | 1.06 (0.92 to 1.23; 31,194) | 0.89 (0.76 to 1.06; 25,003) | 1.06 (0.90 to 1.25; 22,815) | 1.08 (0.91 to 1.31; 28,571) | 1.27 (1.09 to 1.50; 39,549) | 1.15 (0.99 to 1.33; 48,276) | 0.97 (0.65 to 1.45; 3,699) | 1.10 (1.03 to 1.19; 167,913) |
| Random birth, a tenth of the fuel mutations | 0.93 (0.42 to 1.89; 2,488) | 1.04 (0.70 to 1.53; 6,915) | 0.86 (0.77 to 0.96; 73,436) | 0.86 (0.77 to 0.97; 78,556) | 1.06 (0.71 to 1.62; 4,283) | 1.70 (0.98 to 2.95; 2,966) | 0.72 (0.35 to 1.42; 2,301) | 0.64 (0.30 to 1.31; 1,763) | 3.18 (-; 188) | 0.88 (0.79 to 0.99; 90,057) |
| Newborns near their mother | - (-; 0) | - (-; 6) | 0.52 (0.48 to 0.56; 175,113) | 0.52 (0.48 to 0.56; 118,274) | 0.52 (0.46 to 0.59; 56,845) | 0.56 (0.47 to 0.66; 28,729) | 0.66 (0.50 to 0.88; 10,542) | 0.74 (0.35 to 1.56; 1,241) | - (-; 3) | 0.53 (0.50 to 0.57; 215,634) |
| Random fire | - (-; 63) | 3.19 (1.75 to 6.78; 1,655) | 5.11 (4.20 to 6.29; 15,803) | 4.90 (3.95 to 6.19; 12,460) | 4.91 (3.61 to 7.02; 5,061) | 3.04 (1.97 to 5.14; 4,187) | 2.97 (1.98 to 4.66; 4,409) | 1.60 (1.06 to 2.49; 4,722) | 0.21 (-; 173) | 3.84 (3.35 to 4.45; 31,012) |

The registered test reads the first two classes of low share together (at most 5%). Where low fuel was rarest (at
most 2%) the two rates of mutation give about the same figure, 0.89 and 0.86. At the usual rate one class has an
interval above 1: births with low fuel at 10% to 20% of predators, 1.27 (1.09 to 1.50). The classes on either side
of it have 1.08 and 1.15 with intervals that hold 1, and the class above 50% has 0.97. Over all births with
helping up, the rare ones included, the ratio is 1.10 (1.03 to 1.19). With a tenth those classes hold few pairs
and their intervals are wide. This is a comparison of classes of births, not a test: a state in which low fuel is
at 10% to 20% may be one in which low-fuel lines were already growing, and in that state more twins may have
low-fuel mothers themselves.

**Other kinds of fuel lines against their twins** (5,000 steps; helping up and low fuel rare, but for the last
column: helping down, mean fuel at most 0.15).

| Setting | Low line from a mother between the bars | Helper to a lower fuel among helpers | Helper to a higher fuel | Helper from a low mother, helping down |
|---|---|---|---|---|
| Random birth, usual rate | 0.94 (0.80 to 1.12; 28,254) | 0.98 (0.92 to 1.03; 208,389) | 0.90 (0.85 to 0.95; 317,593) | 0.53 (0.50 to 0.56; 358,097) |
| Random birth, a tenth of the fuel mutations | 1.04 (0.83 to 1.31; 15,995) | 0.96 (0.91 to 1.01; 398,429) | 0.95 (0.92 to 0.99; 544,164) | 0.92 (0.79 to 1.07; 44,497) |
| Newborns near their mother | 0.56 (0.44 to 0.72; 19,272) | 0.97 (0.93 to 1.00; 930,401) | 0.83 (0.81 to 0.86; 1,086,794) | - (-; 0) |
| Random fire | 5.94 (3.64 to 11.10; 2,538) | 1.53 (1.39 to 1.68; 84,661) | 0.49 (0.44 to 0.54; 116,924) | 0.11 (0.06 to 0.19; 5,822) |

The kinds of change in fuel registered for report, each set against newborns whose fuel did not change. With
newborns near their mother a change to low fuel left about half as many descendants (0.52 from a helper, 0.56 from
a mother between the bars) and a change to a higher fuel among helpers fewer (0.83), each with an interval below
1; a change to a lower fuel among helpers gave 0.97, with an interval that reaches 1. With random birth the figures
are closer to 1: to low fuel 0.97 and 0.87, to low fuel from a mother between the bars 0.94 and 1.04, to a lower
fuel among helpers 0.98 and 0.96 (these intervals hold 1, but for the 0.87), to a higher fuel 0.90 and 0.95 (both
intervals below 1). With a random fire less fuel went with more descendants and more fuel with fewer, in each of
these classes.

**Helpers from low mothers while helping is down, at each horizon** (the way back).

| Setting | 1,000 steps | 2,000 | 5,000 | 10,000 | 20,000 |
|---|---|---|---|---|---|
| Random birth, usual rate | 0.83 (0.81 to 0.85; 359,590) | 0.73 (0.71 to 0.76; 359,223) | 0.53 (0.50 to 0.56; 358,097) | 0.35 (0.33 to 0.38; 356,160) | 0.24 (0.21 to 0.29; 350,504) |
| Random birth, a tenth of the fuel mutations | 1.00 (0.94 to 1.07; 44,719) | 1.04 (0.95 to 1.13; 44,670) | 0.92 (0.79 to 1.07; 44,497) | 0.76 (0.62 to 0.93; 44,246) | 0.63 (0.47 to 0.83; 43,777) |

The way back, as registered: helpers born to low-fuel mothers while helping was down left fewer descendants than
their twins at the usual rate (0.53 at 5,000 steps, 0.24 at 20,000), and with a tenth about as many at first and
fewer later (0.92, then 0.63 at 20,000). So the figures do not show helping coming back through a gain of such
new helpers either. Two cautions. By the rule for mutation nearly all such helpers carry a value drawn anew
between 0.25 and 1, on average 0.625, more than the mean fuel of the rows with helping up (0.35 and 0.48). And a
ratio sets a new line
against an average newborn of its moment; it does not say whether the helpers that are still there gain on the
low-fuel predators around them. How helping comes back is not resolved.

**The falls read** (medians over falls unless said).

| | Usual, from 0 | Usual, from 1 | Usual, together | A tenth, from 0 | A tenth, from 1 | A tenth, together |
|---|---|---|---|---|---|---|
| Falls | 166 | 159 | 325 | 68 | 65 | 133 |
| Runs with a fall | 39 of 40 | 40 of 40 | 79 of 80 | 50 of 100 | 49 of 100 | 99 of 200 |
| Rows from the last high row to the low row | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 |
| Lines holding nine tenths of the low predators | 2.0 | 2.0 | 2.0 | 1.0 | 1.0 | 1.0 |
| Share of the largest line | 86% | 86% | 86% | 100% | 100% | 100% |
| Age of the largest line at the last high row (steps) | 56,644 | 41,541 | 49,765 | 40,878 | 45,061 | 42,025 |
| Share of falls whose largest line started after the last high row | 2% | 2% | 2% | 4% | 3% | 4% |
| Share of falls whose largest line is a new value drawn for a helper's child | 54% | 51% | 53% | 60% | 78% | 69% |
| Low share at the last high row | 44% | 44% | 44% | 48% | 46% | 48% |
| Share of low predators in new lines | 57% | 100% | 72% | 100% | 100% | 100% |
| Rows of the time up, falls made of new lines | 33.0 | 35.5 | 34.0 | 58.0 | 102.0 | 83.0 |
| Rows of the time up, other falls | 3.0 | 4.0 | 4.0 | 7.0 | 4.0 | 5.5 |
| Fuel lines started during the time up | 4,976 | 5,901 | 5,212 | 2,075 | 3,469 | 2,598 |
| Low mutants of helpers during the time up | 136.0 | 189.0 | 169.0 | 114.5 | 221.0 | 157.0 |
| Falls per 1,000 low mutants of helpers | 2.2 | 1.9 | 2.0 | 6.2 | 4.0 | 4.9 |

At the median a fall took 2 rows from the last row at 0.25 or more to the row at 0.15 or less, and at that last
high row low-fuel predators already were 44% and 48% of all: by then much of the change in who brings low fuel had
taken place. Falls made of new lines came after long times up (34 and 83 rows at the median), the others after
short ones (4 and 5.5 rows: helping had come up for a short time, and the low-fuel lines from before were still
there). In about half of the falls at the usual rate, and about seven in ten with a tenth, the largest line began
with a value drawn anew for the child of a helper. Per 1,000 low mutants of helpers born during the times up that
ended in a fall there were 2.0 falls at the usual rate and 4.9 with a tenth.

**The rows read** (rows of 5,000 steps).

| Setting | Rows up | Rows down | Rows before either | Falls per 100 rows up | Fuel, rows up | Low share, rows up | Spread of fuel, rows up | Fuel, rows down | Low share, rows down | Spread, rows down |
|---|---|---|---|---|---|---|---|---|---|---|
| Random birth, usual rate | 8,491 | 4,309 | 0 | 3.83 | 0.35 | 25% | 0.22 | 0.14 | 72% | 0.19 |
| Random birth, a tenth of the fuel mutations | 27,792 | 4,208 | 0 | 0.48 | 0.48 | 3% | 0.10 | 0.12 | 75% | 0.10 |
| Newborns near their mother | 6,400 | 0 | 0 | 0.00 | 0.55 | 3% | 0.15 | - | - | - |
| Random fire | 1,263 | 337 | 0 | 18.76 | 0.35 | 25% | 0.17 | 0.11 | 79% | 0.15 |

With a tenth of the mutations helping was up in 87% of the rows read, with low fuel at 3% of predators in those
rows; at the usual rate in 66%, with low fuel at 25% in those rows, a standing mix. This goes with how much of
the births the registered test reads: the state "helping up, low fuel at most 5%" holds 92% of the low mutants of
helpers born with helping up in the one setting (82,839 of 90,057 pairs) and 28% in the other (47,818 of
167,913). Falls per 100 rows with
helping up: 3.83 at the usual rate and 0.48 with a tenth, and the fuel over the second half of the runs was 0.28
and 0.45, as in the test before (0.28 and 0.44).

**The runs.**

| Setting | Start | Runs | Died out | Fuel, second half of the run | Predators | Fuel lines per run | Longest wait for a twin (steps) | CPU-s per run |
|---|---|---|---|---|---|---|---|---|
| Random birth, usual rate | 0 | 40 | 0 | 0.276 | 1,266 | 91,365 | 2 | 137 |
| Random birth, usual rate | 1 | 40 | 0 | 0.281 | 1,273 | 92,024 | 2 | 136 |
| Random birth, a tenth of the fuel mutations | 0 | 100 | 0 | 0.448 | 1,327 | 9,437 | 2 | 144 |
| Random birth, a tenth of the fuel mutations | 1 | 100 | 0 | 0.449 | 1,362 | 9,613 | 2 | 146 |
| Newborns near their mother | 0 | 20 | 0 | 0.546 | 1,404 | 94,391 | 2 | 148 |
| Newborns near their mother | 1 | 20 | 0 | 0.547 | 1,420 | 95,626 | 2 | 152 |
| Random fire | 0.5 | 400 | 0 | 0.192 | 1,231 | 1,861 | 2 | 3 |

## A look outside the registration (after the verdict)

Two counts made after the verdict was known, on the registered runs on file. They are no part of the registered
tests and were chosen after seeing the results.

**Run by run.** In how many runs did the low mutants of helpers of test B together leave more descendants than
their twins? With random birth in 34 of 80 runs at the usual rate and in 80 of 200 with a tenth; with newborns
near their mother in 0 of 40; with a random fire in 344 of 400. No single run carries the totals: the run with the
most descendants holds 3% to 4% of them at the usual rate and 1% to 2% with a tenth.

**New helpers from low-fuel mothers, by the mean fuel at their birth** (5,000 steps; any low share). At the usual
rate: 0.53 (0.50 to 0.56) with mean fuel at most 0.15; 0.64 (0.61 to 0.68) between the bars; 0.79 (0.72 to 0.86)
at 0.25 to 0.35; 0.95 (0.84 to 1.08) at 0.35 to 0.45; 0.81 (0.64 to 1.02) at 0.45 or more. With a tenth: 0.92
(0.79 to 1.07), 1.10 (0.88 to 1.38), 0.97 (0.61 to 1.54), 0.82 (0.45 to 1.31) and 0.70 (0.41 to 1.22). At the
usual rate the intervals of the first three classes lie below 1 and those of the last two hold 1; with a tenth all
five intervals hold 1. The cautions given with the way back above hold here too.

## Prediction against outcome

| Forecast (PREREG.md, section 9) | Chance given | Outcome |
| --- | ---: | --- |
| The check of the method passes | 97% | yes: 4.90 (4.06 to 6.02) |
| Usual rate, test B: SAME | 65% | yes: 0.97 (0.86 to 1.10) |
| Usual rate, test B: MORE / NOT SHOWN / FEWER | 20% / 10% / 5% | no |
| Usual rate, test A: BOTH | 75% | yes: 53% (48% to 58%) |
| Usual rate, test A: UNCLEAR / NEW / OLD | 15% / 8% / 2% | no |
| A tenth, test B: SAME | 50% | **no** |
| A tenth, test B: FEWER | 40% | **yes**: 0.87 (0.78 to 0.97) |
| A tenth, test B: NOT SHOWN / MORE | 7% / 3% | no |
| A tenth, test A: NEW | 45% | **no** (74%, under the bar of 75%) |
| A tenth, test A: UNCLEAR | 38% | **yes** |
| A tenth, test A: BOTH / other | 15% / 2% | no |
| Reading, usual rate: NO EXCESS FOUND | 70% | yes |
| Reading, usual rate: UNDECIDED / NEW AND MORE | 28% / 2% | no |
| Reading, a tenth: NO EXCESS FOUND | 90% | yes |
| Reading, a tenth: UNDECIDED / NEW AND MORE | 9% / 1% | no |
| **Verdict: NO EXCESS FOUND** | 61% | **yes** |
| Verdict: UNDECIDED / READINGS DIFFER / NEW AND MORE / INVALID | 36% / 2% / under 1% / 1% | no |
| Newborns near their mother, test B: FEWER | 95% | yes: 0.52 (0.48 to 0.56) |
| Apart: random birth above newborns near their mother (usual, a tenth) | 85%, 90% | yes, yes |
| Apart: random fire above random birth (each) | 95% | yes, yes |
| No run dies out | 97% | none died out |

**Against the proposal.** When the measurement was proposed it was given "a clear registered reading about 50%"
(63% in the registration, after the rehearsal) and, if clear, a step towards a level in PredPreyGrass about 2%.
The reading is clear by the registered rule. It is no step towards a level: it leaves one reading of a fall in
this setting without support, inside a model in which following is set by hand.

**What it says about the estimates.** The verdict and both readings came out as the most likely forecast, and so
did both tests at the usual rate. With a tenth both tests came out as the second most likely forecast (FEWER at
40%, UNCLEAR at 38%). The forecast was made after a full-length rehearsal on other seeds, the proposal before it
(nearer to even); whether the rehearsal is why the forecast came this close was not tested. The one thing the
rehearsal suggested and the run did not repeat is the difference between the two starts at the usual rate.

## What this does not show

- **That low-fuel mutants have no advantage.** SAME is an interval that holds 1 within a half and double; here it
  ends at 1.10, so an excess of up to a tenth is not ruled out at the usual rate. With a tenth the interval is
  below 1, by a little, and from one of the two starts it holds 1.
- **That helping is protected where newborns start in a random camp.** The shortfall with a tenth is small (0.87,
  against 0.52 with newborns near their mother), no cost to the mutant was measured, and at the usual rate no
  shortfall was found (the interval holds 1).
- **A comparison of kinds of predators.** The test sets a new line against a newborn of about the same moment whose
  fuel did not change. That twin is not a neutral copy: its mother can bring any fuel, it is born a little later
  (at most 2 steps here), and its descendants are counted whatever fuel they came to bring, as are the mutant's. A
  ratio of totals at one moment says nothing about when a difference arose, and the state "low fuel rare" is read
  at the mutant's birth only.
- **What starts a fall, or what makes a low-fuel line take over.** Test A says which lines a fall is made of, test
  B what becomes of low mutants born while low fuel is rare; they read different sets of lines and are not one
  chain of cause. In about half of the falls at the usual rate at least half of the low-fuel predators were of
  low-fuel lines that were already there when helping came up. The higher ratio in one class of births where low
  fuel was no longer rare is a comparison of classes, and the conditioning named above is not excluded.
- **Why a tenth of the mutations gives fewer falls and more fuel.** Fewer falls with fewer mutants is what one
  would see if each low-fuel line has a small chance of growing large whatever its gain, and also if something
  else about the rarer mutations matters (with a tenth the fuel brought is less spread, and low fuel is rarer
  while helping is up). The run does not tell these apart.
- **How helping comes back after a fall.**
- **Anything where following can evolve**, or at other costs, ranges or rates. Every predator follows warm camps
  at one rate set by hand; the bars (0.15, 0.25, 5%, 5,000 steps, a half and double) are set by hand too. No level
  is tested and no design for PredPreyGrass follows.

## Decision

**NO EXCESS FOUND; closed.** One attempt, as registered; the hard stop holds, and no further step follows without
the owner.

For the project's question (why cooperation does not last) this leaves one reading without support and describes
the setting more exactly; it excludes nothing. In this world, with newborns in a camp drawn at random, helping is
neither kept nor lost, and the test before pointed to low-fuel mutants that gain among helpers as what brings it
down. Counted against newborns whose fuel did not change, no excess of descendants was found for low-fuel newborns
of helpers born while helping was up and few predators brought low fuel: 0.97 times as many at the usual rate of
mutation, with an interval that holds 1, and 0.87 times as many at a tenth of it. Where helping was lost in every
earlier run (a random fire) the same count gave nearly five times as many, and where it was kept in every earlier
run (newborns near their mother) about half as many. Falls still come. At the median nine tenths of a fall's
low-fuel predators were of one or two lines, the largest of which had come to low fuel tens of thousands of steps
before; in about half of the falls (usual rate) to three quarters (a tenth) most of them were of lines new since
helping came up; and falls were rarer per row with helping up when fewer mutants arose. What carries a low-fuel
line from rare to common, and what brings helping back, stays open. No level is claimed and no design for
PredPreyGrass follows.

## Review of the write-up

A second opinion by Codex (gpt-6.3-astra, medium effort): one full review of this file and of the summary in the
README against the registration and a file of figures made by script, and one targeted re-review of the changed
passages. It confirmed the verdict and found no figure that did not match. All its points were taken:

- the text said that the measurement "closes" a reading; it now says that the reading is left without support and
  that nothing is excluded;
- "no more descendants", "the same" and "no shortfall" became "no excess of descendants was found", and only for
  low-fuel newborns of helpers born while helping was up and few predators brought low fuel;
- a fall was called the work of one or two lines; the text now gives the medians as they are, and says that only the
  age of the largest line was measured;
- the ratios by low share at birth (1.27 and the pooled 1.10) are described exactly, and the look outside the
  registration says which intervals hold 1;
- the README gives falls per 100 rows with helping up instead of "eight times fewer falls";
- smaller points of wording, other readings of the same figures in the table of predictions, and the heading of the
  table by horizon (the pairs are not one fixed group: 48,093 at 1,000 steps and 46,905 at 20,000 at the usual rate).

Claude's own assessment does not differ from it on any point. The reviewer worked from the file of figures and did not
open the data. What it could not check there (the totals per start, the fuel and the fuel lines per start, the
computing time) was recounted from `data/evolve.jsonl` after the review, by a script that uses no code of the module:
no difference.
