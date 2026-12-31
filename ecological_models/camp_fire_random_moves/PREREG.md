# Camp fire, random moves between camps: pre-registration

**Status: REGISTERED 2026-12-31, after the Codex reviews below and before any registered run.** Registered code: hash
`34cdd47bec2ee7db` (in [`registered_hash.txt`](registered_hash.txt); a stage refuses any other code). Approved by the
user on 2026-12-31 ("do the random moves test in the camp fire model"). Reopens the camp fire line (at its hard stop
since the join limit test of 2026-12-31) for this one test (PredPreyGrass CLAUDE.md section 3, point 8). One attempt,
hard stop after it.

**Duration and chance first.** About 5 CPU-hours, about 10 minutes on 30 workers. Chance that the test is **PASSED**
(on the own ground helping arises and stays when predators move between camps at random as often as they moved to
warmer camps at the most, and fuel is then higher than with moves to warmer camps): **about 50%**. Chance that a pass
leads to a design worth proposing for PredPreyGrass: about 5%; so about 2 to 3% for the whole chain, before any such
design is tested. The project's target is level 1 among predators in PredPreyGrass: helping that starts rare arises
and lasts while defectors keep arising. The chance of moving it is low. The run is mainly for the other half of the
project's question: to explain why helping failed with hunting on the own ground.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma among predators in PredPreyGrass. This test
  gives no level. It serves the second half of the question every experiment is judged by: "does this help cooperation
  among predators emerge, or explain why it does not?"
- **How:** with hunting on the own ground only, helping stayed when nobody could move between camps and was lost when
  predators could move to warmer camps, at every limit on joining a camp
  ([`../camp_fire_following_check/RESULTS.md`](../camp_fire_following_check/RESULTS.md),
  [`../camp_fire_join_limit/RESULTS.md`](../camp_fire_join_limit/RESULTS.md)). Why was not tested. Moving to warmer
  camps does two things at once: newcomers arrive in a camp, and they arrive where it is warm. This test lets
  predators move to a camp drawn at random, at about the same rate, so that newcomers arrive without choosing.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_random_moves` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_join_limit` (its world, runner and checks; two settings and three
  counts added to the world).

**Earlier work on moving between camps** (checked before building): the screen's following (moves to warmer camps),
its first trial without any limit, [`../camp_fire_gate`](../camp_fire_gate/README.md) (camps that refuse by fuel
seen, stopped), the following check (no moves at all) and the join limit test (a limit by number). None let predators
move without regard to warmth.

## World and the two new settings

The world of the join limit test ([`../camp_fire_join_limit/world.py`](../camp_fire_join_limit/world.py)): 144 camps,
living prey on a ground per camp, PredPreyGrass upkeep, birth threshold and child energy; a full fire saves 30% of
upkeep and needs the fuel of 7 full helpers; a camp has 14 places. **Every run here has hunting on the camp's own
ground only** (hunting range 0), the limit on joining at 14 (the screen's rule) and the looking range at 3, as before.

**Newborns** are placed as before in every arm: in the mother's camp if it has fewer than 14 members, else in a camp
with room near by; one newborn in ten draws its camp anyway, from the mother's camp and the eight around it.

**Moves to warmer camps (the screen's following)**, as before. Every predator has a trait `move` between 0 and 1. Each
step, with chance 1/75 times its `move`, it looks at one camp drawn among the 49 within 3 camps of its own. It moves
there if it would be warmer there than at home and that camp has fewer than 14 members. `move` is 0 for everybody at
the start and mutates at birth as fuel does.

**New setting 1, random moves** (`wander` in [`world.py`](world.py)): a chance per predator-step, the same for every
predator and fixed for the run. With that chance a predator draws one camp among the same 49 and moves there if it is
not its own camp and has fewer than 14 members, warmer or not. A draw of the own camp does nothing; a draw of another
camp that is full is counted as turned away. A predator that starves in a step does not draw in it, as it does not
look in it under the screen's rule. In the arms with random moves nobody has the trait `move`: it stays 0 and does
not mutate.

**New setting 2, leaving as for warmth, landing at random** (`shuffle`): the screen's following, but a predator that
has looked and found a warmer camp with room does not move there. It draws a second camp among the 49 and moves there
if that is not its own camp and has room, warmer or not; else it stays. Who may leave, and when, is then decided as
in the screen's rule, and where a leaver lands is random. Three things to know about this arm: a predator whose
second draw is its own camp or a full camp stays, so of the predators that have found a warmer camp with room a
smaller share leaves than under the screen's rule, by how much depending on how full the camps are; `move` still
evolves in it, so how often predators try, and with it how many leave in all, is whatever evolves (it can come out
below or above the screen's rule); and a leaver may still gain warmth on average, since it has just seen a camp
warmer than its own (in one short test run the gain was about half that of a move to the warmer camp, see below;
nothing makes that so in every run). The arm therefore does not change the landing place alone.

With both settings off the world is that of the join limit test, and its first 20 columns equal that world's rows
exactly (tested for the three worlds, with and without following, at hunting ranges 3, 1 and 0). A random number is
drawn for a setting only where it is on.

**Six chances of a random move: 0.15, 0.3, 0.6, 1.2, 2.4 and 4.8 tries per 1,000 predator-steps.** They were set to
bracket how often predators moved to warmer camps on the own ground in the join limit test (0.47 per 1,000
predator-steps on average over a run's rows, 0.95 in the row where the mean over the runs of a start was highest).
The moves really made are fewer than the tries: 1 draw in 49 is the own camp, and full camps turn a draw away. For
scale: a predator lived about 144 steps there without following (6.9 births per 1,000 predator-steps), so 1.2 tries
per 1,000 predator-steps is about one try per six lives; and by the one-in-ten rule for newborns alone about 9% of
newborns start in another camp than their mother's (about 0.6 per 1,000 predator-steps; about one in five in a short
test run, because full camps also send newborns out). Random moves at the rates here come on top of that.

**Counting** (nine numbers per row; they draw no random number and change nothing that happens). The six of the join
limit test: *moves* (moves to another camp per predator-step since the last row, of every kind), *turned away* (tries
that found the camp full, per predator-step), *warmer*, *open and warmer*, *closed* (the share of the 144 camps with
14 members at the row) and *largest* (the most members any camp had since the last row). Three more:

- *fuel of movers*: the mean fuel trait of the predators that moved, since the last row;
- *gain*: the mean warmth a move gained (warmth in the new camp less warmth at home, as the rule for moving reckons
  them, as a share of the ceiling), since the last row;
- *born away*: newborns that started in another camp than their mother's, per predator-step, since the last row.

**One cost: 1.4 x 1.5^(3/4) = 1.8976** times the warmth a helper gives itself, written 1.90 below: the cost of the
level test and of every step after it.

## Runs

The screen's evolving runs: 200,000 steps, fuel mutates. Starts: nobody helps (fuel 0) and everybody helps fully
(fuel 1). One row per 5,000 steps. **A run's fuel** is the mean, over the 20 rows from step 105,000 to step 200,000,
of the mean fuel trait of the predators alive at the row.

| World | What it is |
| --- | --- |
| **own** | the fire warms the helper's camp; newborns start in the mother's camp, but for the one in ten above |
| **random fire** | a helper keeps its own warmth; the warmth it would give its camp goes to a random camp each step |
| **random birth** | newborns start in a random camp |

**23 arms**, 20 runs per arm and start:

| Places | Arms |
| --- | --- |
| 0 to 2 | **no moves**: own, random fire, random birth |
| 3 | own world, **moves to warmer camps** |
| 4 | own world, **leaving as for warmth, landing at random** |
| 5 to 22 | **random moves** at 0.15, 0.3, 0.6, 1.2, 2.4, 4.8 (in that order), each in own, random fire, random birth |

Seed: 4,700,000 + 1,000 x place of the arm + 100 x start + run (runs count from 0). 23 x 2 x 20 = **920 runs**.

No runs with fixed types are made here. They measure the dilemma mark in a world where nobody moves; it was measured
on the own ground in the hunting range step and again in the following check.

The verdict stage first checks that the runs on file are exactly these 920, each once and with its own seed. A run's
rows are counted from the first on, as long as each has a value for the number of predators, fuel, `move`, the six
counts of the join limit test and *born away*. A run that did not die out must have all 40 rows and its fuel; a run
that died out has fewer; and no run may have any value in a row after its last counted row. Where an arm has no
following (no moves, random moves), `move` must be 0 in every row; with no moves, the moves and the tries turned away
must be 0 too. Every run with random moves that has a row must have moves (a run that died out before its first row
has none to check). No camp may have had more than 14 members at any moment. A run's summary must agree with what is
on file for it over time: fuel, `move` and the moves have one entry per row, with values in exactly the rows counted,
and the run's fuel, its highest `move` and its most moves are those of these series (fuel and `move` over time are
written rounded to three decimals, so within 0.0005). Where `move` or the moves must be 0, every row on file must be
exactly 0. If any of this fails, the stage stops without a verdict.

Dying out is read from the rows: the world fills a row whole or not at all and stops filling when fewer than two
predators are left. There is no separate flag for it, as in the earlier steps.

## Checks and comparisons (bars as before; 18 of 20 runs is the screen's share of 9 in 10)

**Died out:** the number of predators fell below two at some step of the run, the last one included. Such a run counts
for no check and is left out of the comparisons below; the means reported per arm are over the runs that lasted. (No
run died out in the hunting range step, the following check or the join limit test.)

| | Check | Criterion |
| --- | --- | --- |
| 1 | arises | own world from nobody helping: fuel at least 0.25 in at least 18 of 20 runs |
| 2 | kept | own world from everybody helping: fuel at least 0.25 in at least 18 of 20 runs |
| 3 | lost with a random fire | fuel at most 0.15 in at least 18 of 20 runs, from each start |
| 4 | lost with random birth | fuel at most 0.15 in at least 18 of 20 runs, from each start |

**Helping arises and stays** in an own-world arm if checks 1 and 2 hold on it.

**A comparison of fuel** between two own-world arms: from each start, 20 runs against 20, one-sided Mann-Whitney test
(normal approximation with correction for ties and continuity, scipy's `mannwhitneyu(..., alternative="less",
method="asymptotic")`), **p below 0.01**, and the mean fuel **at least 0.10 lower** on the side named as lower. Both
starts must show it. With fewer than 18 runs left on a side the comparison is not made and counts as not shown. The
two bars together are a working rule; it is not a test that the true means differ by 0.10.

**How often predators moved** in an own-world arm, from the *moves* of its 40 runs (both starts):

- the **mean rate**: the mean over every row of every run that has a value (also the rows of a run that died out
  later);
- the **peak rate** (used for moves to warmer camps only): per start and row, the mean over that start's runs that
  have the row; the highest of these 80 means. It is where moving was at its most for the runs of a start together,
  not the highest row of one run.

## The registered tests

- **Reference**, three parts. In the own world with no moves, helping arises and stays (checks 1 and 2). In the own
  world with moves to warmer camps, helping is lost: fuel at most 0.15 in at least 18 of 20 runs, from each start
  (the bar of checks 3 and 4). And fuel is lower with moves to warmer camps than with no moves (the comparison above,
  from each start). All three were so in the join limit test. Without them there is no loss to explain.
- **The rate that is tested.** The lowest of the six chances at which the own world's mean rate of random moves is at
  least the peak rate of moves to warmer camps. So random moves are, over the whole run, at least as frequent as
  moves to warmer camps were at their most.
- **Test R, random moves keep helping.** At that rate, in the own world with random moves: helping arises and stays
  (checks 1 and 2), and fuel is higher than with moves to warmer camps (the comparison above, from each start).

The verdict uses checks 1 and 2 only, not the four checks. The question here is whether helping arises and stays when
newcomers arrive; checks 3 and 4 ask something else, whether the camp's own fire and kin are what keeps it. The four
checks are reported at every rate. This departs from the earlier steps, whose verdicts used all four.

**Four limits of the rule for the tested rate, stated now.**

- It is a demanding match. The mean rate of random moves over the whole run is set against the peak of moves to
  warmer camps, which lasts a few rows; over a run, random moves at the tested rate are then about twice as many as
  moves to warmer camps were (by the earlier numbers). A pass is the informative outcome; a miss can also come from
  that surplus.
- The six chances double, so the rate at the tested chance can be well above the peak: about twice it, or more if
  the lowest chance already exceeds it. The write-up gives the rate at the tested chance as a multiple of the peak.
- The peak is the highest of 80 means, each over the up to 20 runs that have the row, so it leans upward by chance.
- How many random moves are made depends a little on how full the camps are (a full camp turns a draw away), and
  that can depend on whether helping is kept. So which chance is tested is not wholly independent of the outcome.
  If helping arises and stays at the chance just below the tested one, and that chance's rate is within 10% of the
  peak, the write-up says so next to the verdict.

The p-values of the comparisons are part of a working rule; with a rate chosen from the data, no claim is made that
the rule errs in 1% of cases.

## Verdict

- **No verdict (INVALID)** if the reference fails, or if none of the six chances gives a mean rate of random moves as
  high as the peak rate of moves to warmer camps.
- **PASSED** if the reference holds and test R holds.
- **NOT PASSED** otherwise.

**Three registered tests outside the verdict:**

1. **Random moves as often as moves to warmer camps on average.** The same as test R at the lowest chance at which
   the mean rate of random moves is at least the *mean* rate of moves to warmer camps.
2. **Leaving as for warmth, landing at random.** In that arm helping arises and stays, and fuel is higher than with
   moves to warmer camps (the comparison above).
3. **Do random moves at the tested rate lower fuel?** Fuel is lower with random moves at the tested rate than with no
   moves (the comparison above).

They are outside the verdict because the verdict asks one question. The first shows whether the answer depends on
which rate is taken as the match; the second keeps the screen's rule for who may leave and makes the landing place
random (with the three limits named under the setting); the third shows whether a pass hides a loss of fuel, and
whether a miss comes with one. A test that needs a rate which no chance reaches is not made and has no outcome.

**Reported, not part of the verdict:**

- the four checks and the mean fuel per start at every rate of random moves and with no moves; checks 1 and 2 for the
  two arms with following; test R's two parts at every rate; the comparison with no moves at every rate;
- per arm, both starts together: mean fuel, the evolved `move`, the share that never helps, camp-mates, their
  relatedness by ancestry r, the relatedness of competitors r_c, sorting, warmth, the share below the ceiling, the
  number of predators, births, and the nine counts above with the share of tries turned away;
- the mean and peak rate of moves in every own-world arm;
- runs that died out, per arm and start; fuel, `move` and moves over time in every run; the largest camp a run had.

A reported measure that has no value (a division by zero) is written as missing and does not stop the verdict.

**What each outcome means.**

- **PASSED:** at this cost, world size and run length, on the own ground: helping is lost with moves to warmer camps
  (the reference), and it arises and stays when predators move to camps drawn at random at least as often as they
  moved to warmer camps at the most, with more fuel than with moves to warmer camps. Random moves at that rate then
  do not lose helping by the bars, and moves to warmer camps do. The two rules differ in more than where a mover
  lands:
  - who moves: every predator alike, against predators that carry `move` and have seen a warmer camp;
  - when: evenly through the run, against mostly while some camps are warmer than others;
  - where: any camp with room, against a warmer one.
  A pass does not say which of these does it, and so does not show that the choice of warm camps is the cause. The
  second test outside the verdict is read by its own bars and is not folded into the verdict. A pass also does not
  say that random moves cost nothing: the third test and the fuel per rate show that.
- **NOT PASSED:**
  - check 1 or 2 missed at the tested rate: helping missed the registered bar for arising or staying with random
    moves at that rate. That is all the verdict says: 17 of 20 runs is a miss, and so is a count missed through runs
    that died out. Only if the third test outside the verdict is shown as well (fuel lower than with no moves by the
    rule, from each start) does the write-up say that random moves at that rate lowered fuel in this model; the arm
    differs from the arm with no moves in that one setting. Even then two things do not follow. That moves to warmer
    camps lose helping in the same way: random moves mix kin (in the join limit test camp-mates were more related
    with moves to warmer camps than without, 0.58 against 0.42, and helping was lost all the same), so the two kinds
    of moving may lose helping by different routes. And that the matched rate is the right one: the tested rate is a
    demanding match (see the four limits above). The write-up gives the first test outside the verdict next to it:
    if helping arises and stays at the rate matching the mean and not at the tested rate, the answer depends on
    which rate is the match, and the write-up says so and leaves it open;
  - checks 1 and 2 met but fuel not higher by the rule: can hardly happen once the reference holds (it needs a few
    runs with moves to warmer camps far above the rest); reported as it is;
  - runs that died out are named.
- **INVALID:** the reference fails (this batch does not reproduce the earlier result on the own ground; that alone
  would not show the earlier runs wrong), or no chance is high enough (the six chances were set from the earlier
  rates and would have missed).
- **For PredPreyGrass.** No port and no further step is proposed by this test, whatever the verdict. The following
  check kept helping on the own ground only with predators that cannot move at all, an assumption that favours
  helpers. A pass would weaken that assumption to "predators move, but not towards warmth". In PredPreyGrass
  predators learn where to go, and a predator that moves to a warmer camp gains by it, so moving without regard to
  warmth would again be set by hand. A design that makes moving to warmth not pay would be a new line that needs the
  user and the entry checks.

No framework level is claimed from this test, whatever the outcome.

## Forecast (before any registered data; subjective)

| Event | Chance |
| --- | --- |
| The reference holds (all three parts) | 95% |
| The tested rate is 1.2 | 75% |
| The tested rate is 2.4 | 22% |
| No chance is high enough | under 1% |
| Test R: helping arises and stays at the tested rate | 55% |
| Test R | 55% |
| **PASSED** | **50%** |
| With moves to warmer camps helping is lost (the reference's second part) | 98% |
| No verdict | 5% |
| Outside the verdict 1: the rate matching the mean is 0.6 | 80% |
| Outside the verdict 1: holds | 72% |
| Outside the verdict 2: leaving as for warmth, landing at random holds | 35% |
| Outside the verdict 3: random moves at the tested rate lower fuel against no moves | 50% |
| The four checks hold at the tested rate | 48% |
| Helping arises and stays at the lowest rate (0.15) | 90% |
| Helping arises and stays at the highest rate (4.8) | 12% |
| Helping arises and stays at a rate and not at a lower one | 5% |
| No run dies out | 90% |

These are judgements. What they lean on, all from the join limit test on the own ground: with no moves fuel was 0.52
with 9.5 camp-mates related by 0.42; with moves to warmer camps fuel was 0.006. On the own ground the competitors
are the camp-mates (r equals r_c), so helping there is not kept by kin faring better than their competitors inside a
camp; a reading is that warm camps as wholes do better (they hold more predators and send out more newborns), which
needs camps to stay different from one another. Random moves make camps more alike. At the rate of 1.2 they roughly
double the mixing that newborns already give, and how much mixing the model stands at this cost is not known: with
every newborn in a random camp (the control) helping is lost. That is why test R is near even and not higher. If the
tested rate comes out as 2.4, test R is less likely (about 35%) than at 1.2 (about 60%). The chance for PASSED is
the chance of the reference and test R together.

## Stops

- **No interim check and no first look.** The whole batch takes about 10 minutes, so there is nothing to stop halfway.
  This departs from the default of an interim check with a kill rule (PredPreyGrass CLAUDE.md section 3, point 6).
- **Order:** the tests, the runs, the verdict, started with the launcher [`run_all.sh`](run_all.sh). The launcher is
  what runs the tests first; a stage itself checks the hash, the order of the stages and the one-run rule.
- **One run only.** A stage refuses to start if the code is not the registered code (one hash over the screen's world
  file, this folder's world file, the runner and the launcher, kept in `registered_hash.txt`), before the earlier
  stage is complete, or if it was started before, also after an interruption. The marker of a started stage can be
  made by one process only and is never removed; a stage's output files are made the same way, so none can be written
  twice.
- **Hard stop:** one attempt. No other chances, rules for moving, costs, hunting ranges, limits, bars, seeds, lengths
  or mutation rates. Whatever the verdict, a further step needs the user's approval.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

The level test's table stands ([`../camp_fire_level_test/PREREG.md`](../camp_fire_level_test/PREREG.md)). What this
test adds or leaves open:

| | Check | Here |
| --- | --- | --- |
| 1 | Cheating pays at the level of cooperation really reached | measured before with nobody moving (the dilemma mark on the own ground); not measured again |
| 6 | The first screen has evolving traits and every part of the protection | fuel evolves in every arm, `move` in the two arms with following; the chance of a random move does **not** evolve: it is set by hand at six values |
| 7 | Protection that has run down can recover | each arm is started from nobody helping and from everybody helping |
| 8 | The control loses cooperation, also with newborns next to the parent | both controls are run with no moves and at every rate of random moves; random fire places newborns as the own world does |
| 9 | Refusing pays the refuser | **missing**, as before: nobody refuses |
| 10 | The cost of helping changes the number of births | **unknown**, as before; births per predator-step are reported per arm |
| 11 | Helping can spread while rare | route a (like next to like): the relatedness of camp-mates is reported per arm and rate |

## Seen before registering (disclosed)

- **The screen, the gate trial's write-up, the level test, the hunting range step, the following check and the join
  limit test**, all of it. From the join limit test on the own ground in particular (limit 14, its runs with other
  seeds): with moves to warmer camps, fuel 0.006, 0.47 moves per 1,000 predator-steps on average over all rows (0.49
  over the second half), 0.95 in the highest row-mean of a start (an early row from everybody helping), 1.74 in the
  highest row of one run, 7.5 camp-mates related by 0.58, about 1,000 predators, 8.4 births per 1,000
  predator-steps; with no moves, fuel 0.52, 9.5 camp-mates related by 0.42, about 1,320 predators, 6.9 births per
  1,000 predator-steps, and 10% of the camps full at the rows. The six chances, the rule for the tested rate, the
  tests, the bars and the forecast were written knowing this. The registered runs here use new seeds.
- **No pilot of the new settings.** No run at full length, or at any length whose fuel was read, was made with
  random moves or with landing at random.
- **Short runs inside the tests of the world** (3,000 to 20,000 steps, seeds 11 to 18, cost 1.9, hunting ranges 3 and
  0, chances of a random move of 0.5 and 2 per 1,000 predator-steps). They read what they assert: that rows equal the
  join limit test's with both settings off; that random moves are tried at the set chance (moves and tries turned
  away together within a few percent of the chance less the draws of the own camp); that their mean gain in warmth
  is near 0;
  that the fuel of movers is the population's; that nobody moves into a camp that takes no newcomer. Two numbers
  were read because a first version of a test expected them wrongly: with landing at random the mean gain of a move
  was 0.12 of the ceiling against 0.26 for moves to the warmer camp (hunting range 3, 20,000 steps, seed 13; 0.41
  against 1.44 moves per 1,000 predator-steps), and newborns starting away from the mother's camp were 19 to 27% of
  births on the own ground (seed 18, first 6,000 steps). The counting of warmer and open camps is checked against a
  count by hand on made-up camps.
- **Dry runs of the code** inside the tests: both stages on a tiny scale (2 runs per arm and start, of 2,000 steps),
  with their own seeds (9,400,000 and up). They assert that the moves made are between 0.6 and 1.1 times the chance
  at every rate; no other number of theirs was read.
- The stage that runs simulations first runs 1,000 steps of an evolving world with seed 0, to compile the code.

## What it cannot show

- A framework level: no named invaders against neutral markers here.
- Which difference between random moves and moves to warmer camps matters (who moves, when, or where they land): the
  verdict compares the two rules as wholes. The arm that lands at random keeps the screen's rule for who may leave,
  but a smaller share of them leaves (a second draw of the own camp or a full camp), `move` evolves to its own
  level, and a leaver may still gain warmth on average.
- That moves to warmer camps lose helping by the route random moves would: see the note under NOT PASSED.
- That the rates are matched in every respect. The tested rate matches a mean over the whole run with a peak; moves
  to warmer camps come in bursts and are made by the predators that carry `move`.
- Why helping holds on the own ground without moves. The reading in the note under the forecast (camps as wholes) is
  not tested here; the measures per arm describe the arms and do not separate causes.
- Anything about hunting on more grounds, other costs, other limits, a looking range other than 3, or another world
  size or run length.
- Whether predators would come to move at random: the chance is set by hand, the same for all, and does not evolve.
- That kinship is the cause where helping holds: random birth also changes who competes with whom, and random fire
  also changes where and how evenly the warmth falls.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.

## Run (repo root)

    ecological_models/camp_fire_random_moves/run_all.sh        # the tests, then both stages

Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2. Output in `data/` (`evolve.jsonl`, one summary and one
`.started` marker per stage, `judge.json` with the verdict, `run.log`). Numbers without a value are written as `null`.

## Review before the run (Codex, gpt-6.3-astra, medium, 2026-12-31)

The review found the verdict coded as registered (the 23 arms and their settings, 920 distinct seeds, checks 1 and 2,
the comparison rule, the mean and peak rate of moves, the rule for the tested rate, test R, INVALID before any other
verdict, the three tests outside the verdict) and no bug in the world: the two settings do what is described, a
predator cannot move twice in a step, camp sizes and the largest camp are kept right, the three new counts change
nothing, and with both settings off the draws of random numbers are those of the join limit test. It judged the match
of a mean rate to a peak rate defensible as a demanding test whose pass is the informative outcome, and checks 1 and 2
alone defensible for the question. Its findings, all handled before registration:

1. **A pass did not require helping to be lost with moves to warmer camps.** The reference asked only for lower fuel
   there. It now has a second part: with moves to warmer camps fuel is at most 0.15 in at least 18 of 20 runs, from
   each start. Without it there is no verdict.
2. **A miss was read as "random arrivals are enough to lose helping".** 17 of 20 runs is a miss. The reading now says
   that a miss is a missed bar, and that lowered fuel is stated only if the third test outside the verdict is shown
   as well.
3. **The arm that lands at random changes more than the landing place.** A second draw of the own camp or a full camp
   keeps a predator at home. Said now where the arm is described, at the tests outside the verdict and under what
   the test cannot show.
4. **The check that a run with random moves has moves skipped runs without a row.** The text now says so.
5. **A run's summary could disagree with what is on file for it over time**, which decides the tested rate. The
   verdict stage now checks the three series against the rows counted and against the run's fuel, highest `move` and
   most moves.
6. **Dying out is read from missing rows, without a separate flag.** Disclosed above; unchanged, as in the earlier
   steps.
7. A test outside the verdict that cannot be made (no chance reaches the rate) now has no outcome instead of "no".
8. Wording: a draw of the own camp is not a try turned away; a predator that starves in a step does not draw; the
   one-in-ten rule for newborns sends about 9% elsewhere, not 10%; the rows of a run that died out later count for
   the rates of moves. Added from its assessment of the design: the four limits of the rule for the tested rate.

## Second review, of the fixes (Codex, gpt-6.3-astra, medium, 2026-12-31)

Limited to the changed parts. It found findings 1, 2, 4 and 7 resolved and the new check on a run's summary right
for runs that died out before their first row, in the first half and in the second half. Three points remained and
were fixed without a further review, since none touches the verdict logic: the margin of that check was 0.001 where
rounding to three decimals allows 0.0005 (now 0.0005, and where `move` or the moves must be 0 every row on file must
be exactly 0); the text said that a leaver who lands at random gains warmth and that fewer leave, where one short run
showed a gain and the number that leave depends on the evolved `move` (reworded); and the rate at the tested chance
is not bounded by twice the peak (reworded). After the second review the code changed only in that check.
