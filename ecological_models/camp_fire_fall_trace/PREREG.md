# Camp fire: what a fall of helping is made of (pre-registration)

**Status: REGISTERED 2027-01-01, before any registered run.** Hash of the registered code: `c8cccc0c99cf5f84`
(`run_trace.experiment_hash()`; also in `registered_hash.txt`). One attempt, hard stop after it (the owner's
approval of 2027-01-01, "do the fall trace in the camp fire model"). Whatever the verdict, no further step without
the owner.

## 1. The question

In `camp_fire_random_birth_cause` (verdict MOVES) helping with newborns in a random camp was neither kept nor lost.
The fuel brought kept falling from the bar for kept (0.25) to the bar for lost (0.15) and rising again: 2.6 and 2.7
falls per run over the second half at the usual rate of fuel mutations, 0.35 and 0.45 with a tenth of them, and
with a tenth the fuel stood higher (0.44 against 0.28). That test could not say why. Its look after the verdict
pointed to one reading: a fall is started by a mutant that brings little fuel and spreads among helpers, so fewer
mutants give fewer falls.

This module asks two things of those two settings, with no rule of the world changed:

- **A. What is a fall made of?** Do the predators that bring little fuel at the bottom of a fall descend from
  low-fuel mutants that appeared after helping last came up, or from low-fuel lines that were already there?
- **B. Do such mutants leave more descendants than newborns whose fuel did not change?** A number of descendants
  alone shows no selection; it must be set against a reference made the same way.

- **Goal:** the second half of the project's question, why cooperation does not last (here: why helping with
  newborns in a random camp stays below the bar). No level is tested.
- **How:** the same world with a record of descent that only watches; for every fuel mutant a twin, a newborn of
  about the same moment whose fuel did not change; two registered tests.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_fall_trace` (this module), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_random_birth_cause` (it has these settings and the rate of fuel
  mutations as a setting).
- **Chance (registered):** a verdict other than UNDECIDED or INVALID 63%; if so, a step towards a level in
  PredPreyGrass about 2% (the run can explain, it cannot give a design: following is held fixed by hand).

## 2. What is run

Hunting on the camp's own ground, newcomers keep hunting at home, every predator follows warm camps at the highest
rate (held fixed), fuel cost 1.8976 times the warmth a helper gives itself: the world of
`camp_fire_random_birth_cause`, for the same settings and seed the same run to the last digit (test). A row every
5,000 steps.

| Arm | Fire warms | Newborns start | Fuel mutations | Fuel of everybody at the start | Runs per start | Steps | Read after step |
|---|---|---|---|---|---|---|---|
| **usual** (judged) | its own camp | in a random camp | usual rate (0.01 per birth) | 0, and 1 | 40 | 1,000,000 | 200,000 |
| **tenth** (judged) | its own camp | in a random camp | a tenth, from step 1 | 0, and 1 | 100 | 1,000,000 | 200,000 |
| **near mother** (beside) | its own camp | near their mother | usual rate | 0, and 1 | 20 | 1,000,000 | 200,000 |
| **random fire** (check of the method) | a random camp | near their mother | usual rate | 0.5 | 400 | 20,000 | 0 |

720 runs. Seeds: 7,300,000 + 10,000 x arm (0 to 3, in this order) + 1,000 x start (0 or 1, in the order given) +
run. The arm with a tenth has more runs because it has fewer falls per run. The arm with a random fire is short
because the fuel brought falls below the bar for kept there within about 15,000 steps, and it is read from step 1;
its start at 0.5 (about where helping stands with newborns in a random camp when it is up) is made up for this
check.

## 3. The record of descent (`world.py`)

- **Fuel line.** Fuel changes only at a birth at which it mutates. Every newborn whose fuel differs from its
  mother's starts a fuel line; every other newborn is of its mother's line. All predators of a line bring the same
  fuel. The predators of the start are line 0.
- **Twin.** For every fuel line a later newborn whose fuel is its mother's is marked as its twin: the next such
  newborn that is not yet the twin of an earlier line (the lines that wait are served in the order they started,
  one newborn each). A twin is born after its line, in the same step or a later one (there is no longest wait; the
  longest one of each run is on file), it is placed by the same rule, and its fuel did not change. The state of
  the world is read at the line's birth only: it need not be the same at the twin's.
- **Descendants.** For every fuel line and every twin: the predators alive 1,000, 2,000, 5,000, 10,000 and 20,000
  steps after its start that descend from its first predator (that predator included, whatever their fuel became
  later). The same count for both, so mutations later in the line take nothing from either.
- **Who is there.** At every row, every fuel line with a living predator, and how many.

The record draws no random number and changes no value of the world. Tests: the rows, sums and counts of a run are
those of the earlier world for the same seed (for runs in which everybody starts with the same fuel, as here); and
on short runs the lines, the twins and the rows of who is there are recounted from a full pedigree (mother, birth
and death of every predator), and the counts of descendants for a sample of up to 300 lines and 300 twins per run,
at horizons of 150, 600 and 2,000 steps.

## 4. Definitions

- **Low** fuel: at most 0.15 (the screen's bar for lost). A **helper**: at least 0.25 (its bar for kept).
- **Fall** (on a run's fuel row by row; the row means are read with six decimals). Helping is up from the first row
  at 0.25 or more until the first row at 0.15 or less. A fall is that row at 0.15 or less (its **low row**); its
  **last high row** is the last row at 0.25 or more before it; its **time up** began at the first row at 0.25 or
  more after the row at 0.15 or less before it, or at step 0 when there was none. A fall is read when its low row is
  after the step from which its arm is read.
- **Entry** of a low predator: the birth at which its line of descent came to low fuel and stayed low since (the
  first of the unbroken run of low fuel lines that ends with its own; for predators low since the start of the run,
  step 0). The fuel of a predator and of its mother are read as they are, not rounded.
- **New line**: an entry after the step at which the fall's time up began. Otherwise the line is old: it was low
  before helping came up, and is still there.
- **Low mutant of a helper**: a fuel line with fuel of at most 0.15 whose mother brought at least 0.25.
- **Helping up, low fuel rare** (the state of the world at the start of the step of a birth): the mean fuel of all
  predators is at least 0.25 and at most 5% of them bring at most 0.15.
- **Ratio** (test B): over the low mutants of helpers started in that state after the step from which the arm is
  read, that have a twin and whose descendants and whose twin's were counted 5,000 steps later (about 38 lifetimes:
  a predator gives a birth about every 133 steps): the descendants of the lines together, divided by the
  descendants of their twins together.
- **Interval**: 95%, by resampling the runs of each start with replacement, 10,000 times with a fixed seed: the
  2.5th and 97.5th percentile of the resampled ratio (for test A: the falls made of new lines over the falls). A
  resample whose bottom is 0 (no fall, or no descendant of a twin) has no ratio; with any such resample there is
  no interval. The two starts are read together (per start: reported).

## 5. The two tests (each of the two judged arms)

**Test A, what a fall is made of.** Per fall read: the share of its low predators, at its low row, that are of new
lines. A fall is *made of new lines* when that share is above a half.

- **NEW:** at least 75% of the falls are made of new lines, and the interval of that share of falls is above 50%.
- **OLD:** at most 25%, and the interval is below 50%.
- **BOTH:** the interval lies within 25% and 75% (the ends included). The three are tried in this order: a share
  of exactly 75% or 25% with an interval that ends there is NEW or OLD.
- **UNCLEAR:** anything else. **TOO FEW:** fewer than 30 falls, or no interval.

**Test B, do low mutants of helpers leave more descendants than their twins.** It counts the descendants alive
5,000 steps after the start of each; it does not say when in those steps a difference arose.

- **MORE:** the interval of the ratio is above 1.
- **FEWER:** it is below 1.
- **SAME:** it holds 1 and lies within 0.5 and 2.
- **NOT SHOWN:** it holds 1 and is wider. **TOO FEW:** fewer than 1,000 pairs, or no interval.

**Reading of an arm.**

- **NEW AND MORE:** B is MORE and A is NEW. Most falls are made of new low-fuel lines, and low mutants of helpers
  born while low fuel was rare left more descendants than their twins. Two findings side by side: the tests do not
  say that those mutants are the lines the falls are made of.
- **NO EXCESS FOUND:** B is SAME or FEWER, whatever A is. For low mutants of helpers born while helping was up and
  low fuel rare, no excess of descendants over their twins was found 5,000 steps later: the interval of the ratio
  holds 1 and lies within a half and double (an excess of more than double lies outside it; a smaller one can lie
  inside it), or it lies below 1. What a fall is made of is then given by A beside it.
- **UNDECIDED:** anything else (B MORE without A NEW; B NOT SHOWN or TOO FEW).

**Check of the method** (the arm with a random fire). There the fire a predator's fuel makes warms a camp drawn at
random; the predator keeps only the warmth it gives itself, about half of what the fuel costs it (the cost is 1.8976
times that warmth), and helping was lost there in every earlier run. So a low mutant of a helper is expected to
gain. The check passes when test B is MORE there and the whole interval is above 2 (the margin of SAME). If it
fails, the method is not shown to see a large excess, and the verdict is UNDECIDED. Passing shows that the method
can see a large excess; it does not show that it can see a small one, nor that the twin is an unbiased reference in
the judged arms (that arm also differs in where newborns start, the fuel at the start, its length and the step it
is read from).

**Verdict.**

- **INVALID:** more than a tenth of the runs of an arm and start died out. (A data check that fails stops the
  stage: then there is no verdict at all.)
- **UNDECIDED:** the check of the method failed, or an arm's reading is UNDECIDED.
- **NEW AND MORE** or **NO EXCESS FOUND:** both judged arms have that reading.
- **READINGS DIFFER:** both have a reading, and they differ.

### What each verdict would and would not say

- **NEW AND MORE.** It would be consistent with the reading of the earlier look (a fall is started by a low-fuel
  mutant that gains among helpers): most falls are of newly entered low-fuel descent, and low mutants of helpers
  left more descendants than their twins. It would not show that those mutants are what the falls are made of (test
  A counts every low line that entered after helping came up, also from mothers between the bars and after low fuel
  was common; test B counts only low mutants of helpers born while low fuel was rare, whether or not they take part
  in a fall), nor when in the 5,000 steps the excess arose, nor why helping comes back.
- **NO EXCESS FOUND.** The reading of the earlier look is then not supported: for low-fuel mutants among helpers no
  excess of descendants over newborns whose fuel did not change was found at 5,000 steps, and one of more than
  double lies outside the interval. With SAME a smaller excess stays possible (an interval of 0.95 to 1.9 is SAME);
  only FEWER says that such mutants left fewer. It would not say that helping is protected (that needs FEWER, and
  a cost to the mutant shown), nor what makes a line take over later: test B reads one moment, 5,000 steps after a
  line's start, for lines born in the state in which low fuel is rare, a state that need not last those 5,000
  steps.
- **READINGS DIFFER.** The two rates of fuel mutation got different registered readings. That is not a test of a
  difference between them: two ratios close to each other can fall on either side of a bar.

No verdict gives a level, and none gives a design for PredPreyGrass: following is held fixed by hand.

## 6. Beside the verdict (registered, reported, no part of it)

1. **Test B with newborns near their mother** (where helping was kept in 20 of 20 runs before). Expected: FEWER.
   If so, the method gives fewer descendants to low mutants in the setting in which helping was kept.
2. **Apart:** the interval of test B's ratio with newborns in a random camp (each judged arm) lies above that with
   newborns near their mother, without overlap; and the interval with a random fire lies above that of each judged
   arm.
3. Test A and test B **per start**.
4. The ratio at the **other horizons** (1,000, 2,000, 10,000, 20,000 steps), and the lines alive and the lines with
   at least 20 descendants, for lines and twins.
5. The ratio per class of mean fuel and of low share; for low lines whose mother brought between 0.15 and 0.25; for
   helpers whose line moved to a lower or to a higher fuel among helpers.
6. **The way back:** the ratio for helpers that arise from low mothers while helping is down (mean fuel at most
   0.15).
7. **The falls:** their number and the runs with one; the rows from the last high row to the low row; how many lines
   hold nine tenths of the low predators, and the share of the largest; its age at the last high row; whether it
   came by a new value drawn for the child of a helper; the share of low predators at the last high row; the rows
   of the time up before falls of new lines and before the others (from the row at which it began, or from the
   first row of the run where no row at 0.15 or less came before, to the row before the low row); the low mutants
   of helpers during the time up (to the step of the low row); falls per 1,000 such mutants.
8. **The times:** rows up and down, falls per 100 rows up, and mean fuel, low share and spread of fuel in each.
   (Rows before a run's first row at 0.25 or more or at 0.15 or less count as neither here, while a fall's time up
   is taken from step 0 when no row at 0.15 or less came before it.)

## 7. Data checks (a failure stops the stage)

The checks are made at the start of the stage that judges, on all runs on file, before any test: a failure stops
that stage, and there is then no verdict. (The stage that runs the worlds does not check; it only writes.)

The runs on file are the 720 registered ones, each once, with its own seed. Per run: it died out if and only if it
lacks rows, and if and only if the world itself counted fewer than two predators at its end (the world stops early
in no other case), and its rows are those of the last step the world ran; the world's own recount found nothing
wrong (members, hunters and hearths add up; every predator's fuel is that of its fuel line at every row) and
everything fitted in the tables; the mean fuel and the number of predators of every row are those of its fuel lines
(to 1e-9); its falls are those of its fuel on file; each fall's low predators are those its lines hold and those
the low share of its row gives (also at its last high row), each line low with a mother above low or low from the
start; its births are those of the sums and its fuel mutations what the births and the arm's chance allow (six
standard errors and 3); at most 10 fuel lines have no twin; the cells of the fates are each there once, with classes
and a horizon that exist, whole numbers only and none below 0, with no more pairs than lines started in that cell
or than pairs at the horizon before, no more lines alive than pairs or than descendants, and 20 descendants for
every line counted as large. These checks set what is on file against itself and against the world's own counts;
they are not a second count of descent (that is what the tests with a pedigree are for, on short runs). A run that
died out is left out of the tests.

## 8. What was looked at before registering

- **The runs of `camp_fire_random_birth_cause`** (registered there, finished): fuel row by row. Falls per 100 rows up
  about 4.2 at the usual rate and 0.5 with a tenth; a fall takes 2 to 3 rows from the last high row to the low row;
  about 1,300 predators; a birth per predator about every 133 steps. This set the length of the horizons and the
  number of runs per arm.
- **A rehearsal on unregistered seeds** (from 9,800,000; 20 runs of each judged arm, 16 with newborns near their
  mother, 200 with a random fire, at full length). It was run before the review of section 12 and, with the code as
  registered, again after it on the same seeds: the runs and the figures of both tests came out the same, and all
  256 runs passed the data checks as registered (the stronger ones of section 12 included); none died out. The
  figures below are those of the second time.
  - Usual rate: 86 falls, 48 made of new lines (interval 47% to 66%): A would be BOTH. Ratio 1.00 (0.77 to 1.37,
    12,558 pairs): B would be SAME. Per start 1.47 (1.08 to 2.19) and 0.78 (0.53 to 1.21): the starts differ more
    than I expected, so the pooled figure may move.
  - A tenth: 11 falls in 20 runs, 8 made of new lines (too few for A). Ratio 0.89 (0.69 to 1.20, 8,525 pairs): SAME.
  - Newborns near their mother: ratio 0.53 (0.46 to 0.59, 70,176 pairs): FEWER.
  - Random fire: ratio 5.33 (4.11 to 7.18, 8,379 pairs): MORE, the check would pass.
  - Falls: nine tenths of the low predators at the bottom were of 2 lines (usual) and 1 line (a tenth); the largest
    line was about 33,000 and 27,000 steps old at the last high row, where low predators already were 46% and 51%;
    falls of new lines came after a time up of 23 and 87 rows, the others after 4 and 3 (helping had come over the
    bar for a short time only).
- **What the rehearsal changed in the design.** Before it the plan had the two judged arms only, A with NEW, OLD
  and MIXED, and B with MORE, FEWER (then called FASTER and SLOWER) and "no difference shown". After it: the
  outcome BOTH for A (a share of falls clearly between the bars is a finding, not a failure to decide); the outcome
  SAME for B with a margin of a half and double, so that "no difference" is a statement with a size; and the two
  arms beside the verdict, so that a SAME can be set against something (the random fire gives a ratio where low
  fuel is known to take over, newborns near their mother one where helping was kept). The bars of 25%, 50% and
  75%, the horizon of 5,000 steps, the bar of 5% for "rare" and the classes were set before the rehearsal and not
  changed after it.
- The forecast below rests on that rehearsal. It is a rehearsal on other seeds, not a result.

## 9. Forecast (registered before the run)

| | Forecast |
|---|---|
| The check of the method passes (random fire: MORE, interval above 2) | 97% |
| Usual rate, test B | SAME 65%, MORE 20%, NOT SHOWN 10%, FEWER 5% |
| Usual rate, test A | BOTH 75%, UNCLEAR 15%, NEW 8%, OLD 2% |
| A tenth, test B | SAME 50%, FEWER 40%, NOT SHOWN 7%, MORE 3% |
| A tenth, test A | NEW 45%, UNCLEAR 38%, BOTH 15%, other 2% |
| Reading, usual rate | NO EXCESS FOUND 70%, UNDECIDED 28%, NEW AND MORE 2% |
| Reading, a tenth | NO EXCESS FOUND 90%, UNDECIDED 9%, NEW AND MORE 1% |
| **Verdict** | **NO EXCESS FOUND 61%**, UNDECIDED 36%, READINGS DIFFER 2%, NEW AND MORE under 1%, INVALID 1% |
| Newborns near their mother, test B | FEWER 95% |
| Apart: random birth above near mother | usual 85%, a tenth 90% |
| Apart: random fire above random birth | each 95% |
| No run dies out | 97% |

The verdict's row follows from the rows above it when the two arms, the check and the runs dying out are taken as
independent of each other (an assumption; they are not tested for it). The earlier proposal gave "a clear
registered reading about 50%"; with the rehearsal it is 63%.

## 10. Length, first look, stop rules

About 11 CPU-hours, about 25 minutes on 30 workers. The run is far below the length that asks for a first look at a
tenth of it; there is none, and no interim check. A stage stops when a data check fails; the tests run first and a
failing test stops the run (`run_all.sh`). A stage starts once.

## 11. Limits known beforehand

- A twin is a reference of about the same moment, not a neutral copy of the mutant. Its mother is any predator that
  gave a birth then (of any fuel, low ones and those between the bars included; how many is not bounded by the 5%
  of predators with low fuel), the mutant's mother is a helper. A twin is born after its line, in the same step or
  a later one, when places in the camps may have changed, and the state of the world at its birth is not checked.
  A newborn whose fuel mutation left the value as it was (a step cut off at 0 or 1) can be a twin. In the judged
  arms newborns get a fixed energy and a camp drawn at random and following is the same for all, which leaves a
  mother little to pass on besides her fuel; what is left of these differences can move the ratio either way, and
  its size is not known.
- Descendants are counted by descent, whatever their fuel became: a low mutant's line counts also where a later
  descendant became a helper, and a twin's also where a later descendant became a low mutant. So a difference in
  how low fuel itself fares can be hidden in SAME, and the ratio cannot tell such routes apart.
- The ratio is one of totals, read at one moment (5,000 steps): it is dominated by the few lines and the few runs
  that grow large, so its interval is wide, opposite differences in the two starts can add up to SAME (the
  rehearsal gave 1.47 and 0.78), and 1,000 pairs are not 1,000 independent observations. The interval is over
  runs for that reason.
- Tests A and B read different sets of lines (see section 5): together they are two findings, not one chain of
  cause.
- Test B reads the state in which low fuel is rare. At the usual rate that is about a quarter of the rows up in the
  rehearsal: there the population is often a standing mix, and what happens in that mix is reported, not tested.
- The bars (0.15, 0.25, 5%, 25%, 50%, 75%, a half and double, 5,000 steps) are set by hand.
- New against old is read against the time up of a fall. After a short time up the low lines from before it are
  still there, and a fall is then of new lines only if such lines arose and grew in the few rows to the low row;
  the rows of the time up before each kind of fall are reported.
- The two starts are pooled. Following is held fixed by hand, as in the earlier tests of this setting.
- Differences from what the owner approved ("rerun the two random-birth settings with a record of which lineage
  spreads before each fall, with a registered test of whether falls follow new low-fuel mutants"): the tenth is
  taken from step 1, not from step 200,001; the twins (a reference whose fuel did not change) and test B are
  added; two arms are run beside the verdict; the arms have unequal numbers of runs.

## 12. Review before the run

Second opinion by Codex (gpt-6.3-astra), on the registration, `world.py`, `run_trace.py` and the tests, before any
registered run; then one targeted re-review of the changes by the same model.

**First review.** No fault found in the record of descent (the same draws in the same order as the world before,
births, deaths and descendants counted at the right moments), in the tests' decision rules, in the resampling or in
the verdict rule; the forecast's arithmetic holds to rounding. Findings, all taken:

- *High, code:* the fuel of a fall's lines and of their mothers was saved with six decimals, so a mother a hair
  above 0.15 could be read as low and a valid run stopped by a data check. Now saved as they are.
- *High, wording:* the reading then called INVADERS joined two findings into one cause (tests A and B read different
  sets of lines), and the one then called NO LEAD said more than an interval within a half and double can. The
  readings were renamed and reworded: NEW AND MORE (two findings side by side), NO EXCESS FOUND (no excess found at
  5,000 steps, more than double outside the interval), READINGS DIFFER (different registered readings, not a tested
  difference); test B's outcomes FASTER and SLOWER became MORE and FEWER, because the test counts descendants at one
  moment and measures no speed. The rules behind the names did not change.
- *Medium, code:* the data checks were weaker than the text said. Added: the world's own count of predators at its
  end and its last step, set against the rows (dying out); a fall's low predators against the low share of its row;
  the cells of the fates (each once, valid classes and horizon, nothing below 0, no more pairs than at the horizon
  before, 20 descendants per large line). The text now says at which stage the checks run and what they are not.
- *Medium, code:* the figures reported per fall counted the time up to the last high row, not to the low row as the
  definition says. Now to the low row (reported figures only; test A was right).
- *Medium, text:* test A's TOO FEW also holds without an interval (now said, with the rule for no interval); the
  order in which twins are given out and that a twin can be born in a later step (now said); the test of the
  descendants against a pedigree is a sample (now said).
- *Medium, text:* the claim that a predator gets nothing for its own fuel with a random fire was wrong (it keeps the
  warmth it gives itself); the check of the method is now described as what it is, a check that a large excess can
  be seen.
- *Limits added (section 11):* how a twin differs from a neutral copy (the "at most about 5% of twins have a low
  mother" did not follow and is gone), descendants counted whatever their fuel, a ratio of totals at one moment,
  1,000 pairs not 1,000 independent observations.
- *Forecast:* UNDECIDED 36% (was 35%), with the assumption of independence stated.

After these changes the full-length rehearsal was run again on its unregistered seeds (section 8): the same runs
and the same figures for both tests, and all 256 runs pass the stronger checks.

**Targeted re-review.** All findings resolved; no new check found that could stop a valid run. Four further points,
all taken: a sentence in section 11 said a time up of one row makes a fall old by definition (it does not; reworded);
"double or more lies outside" is now "more than double"; the order in which NEW, OLD and BOTH are tried is now
stated; the cells of the fates must hold whole numbers (check added). No further review: the last code change is
that one check.
