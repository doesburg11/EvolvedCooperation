# Camp fire, a price on moving between camps: pre-registration

**Status: REGISTERED 2027-01-01, after the Codex reviews below and before any registered run.** Registered code: hash
`987db9ea05695cf3` (in [`registered_hash.txt`](registered_hash.txt); a stage refuses any other code). Approved by the
user on 2027-01-01
("do the travel cost test in the camp fire model"). Reopens the camp fire line (at its hard stop since the random
moves test of 2026-12-31) for this one test (PredPreyGrass CLAUDE.md section 3, point 8). One attempt, hard stop
after it.

**Duration and chance first.** About 5 CPU-hours, about 10 minutes on 30 workers. Chance that the test is **PASSED**
(on the own ground, at one of five prices for a move, helping arises and stays, with more fuel than with free moves,
while predators move at least as often as they did with free moves): **about 17%**. That is lower than the 45% given
when the test was proposed. The proposal said "helping arises and stays at a cost where predators still move"
without a bar for "still move"; written down as a bar (as many moves as with free moves), it is the hard part. The
chance that some price brings helping back, whatever moving is left (a registered test outside the verdict): about
78%. Chance that a pass leads to a design worth proposing for PredPreyGrass: about 8%; so about 1 to 2% for the
whole chain, before any such design is tested. The project's target is level 1 among predators in PredPreyGrass:
helping that starts rare arises and lasts while defectors keep arising. The chance of moving it is low. The run is
mainly for the other half of the project's question: to explain why helping failed with hunting on the own ground,
and whether an ordinary cost of travel is enough to stop that.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma among predators in PredPreyGrass. This test
  gives no level. It serves the second half of the question every experiment is judged by: "does this help cooperation
  among predators emerge, or explain why it does not?"
- **How:** with hunting on the own ground only, helping stayed when nobody could move between camps and when
  predators moved to camps drawn at random, and was lost when predators could move to warmer camps or left on seeing
  one ([`../camp_fire_following_check/RESULTS.md`](../camp_fire_following_check/RESULTS.md),
  [`../camp_fire_random_moves/RESULTS.md`](../camp_fire_random_moves/RESULTS.md)). In all of these a move was free.
  A ban on moving and moves without regard to warmth are both set by hand and favour helpers. A price on a move is
  not that kind of assumption: travel costs time and energy in any world with distance. This test puts a price on a
  move to a warmer camp and asks whether helping then arises and stays, and how much moving is left.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_travel_cost` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_random_moves` (its world, runner and checks; its two settings for
  random moves removed, two settings and two counts added to the world).

**Earlier work on moving between camps** (checked before building): the screen's following (free moves to warmer
camps), its first trial without any limit, [`../camp_fire_gate`](../camp_fire_gate/README.md) (camps that refuse by
fuel seen, stopped), the following check (no moves at all), the join limit test (a limit by number) and the random
moves test (moves without regard to warmth). In none did a move cost the mover anything.

## World and the two new settings

The world of the join limit test ([`../camp_fire_join_limit/world.py`](../camp_fire_join_limit/world.py)): 144 camps,
living prey on a ground per camp, PredPreyGrass upkeep, birth threshold and child energy; a full fire saves 30% of
upkeep and needs the fuel of 7 full helpers; a camp has 14 places. **Every run here has hunting on the camp's own
ground only** (hunting range 0), the limit on joining at 14 (the screen's rule) and the looking range at 3, as before.

Energy, for scale: upkeep is 0.15 per step; a caught prey gives 5; a predator gives birth when it holds 12, and the
newborn starts with 5; a full fire saves 0.045 per step (the ceiling). Without moves a predator lived about 145 steps
in the earlier runs on the own ground.

**Newborns** are placed as before in every arm, free of charge: in the mother's camp if it has fewer than 14
members, else in a camp with room near by; one newborn in ten draws its camp anyway, from the mother's camp and the
eight around it.

**Free moves to warmer camps (the screen's following)**, as before. Every predator has a trait `move` between 0 and
1. Each step, with chance 1/75 times its `move`, it looks at one camp drawn among the 49 within 3 camps of its own.
It moves there if it would be warmer there than at home and that camp has fewer than 14 members. `move` is 0 for
everybody at the start and mutates at birth as fuel does.

**New setting 1, a price on a move** (`cost` in [`world.py`](world.py)): an amount of energy, the same for every
move and fixed for the run. A predator that has looked and found a warmer camp with room moves only if it holds more
energy than the price; it then pays the price from its energy and moves. One that holds the price or less stays and
is counted as *too poor*. The price buys nothing and goes to nobody. It does not depend on how far away the camp is
(any of the 49 camps costs the same). A predator does not set the price against what the move gains: under the
screen's rule it moves for any gain in warmth, however small, if it can pay.

**Five prices: the upkeep of 1, 2, 4, 8 and 16 steps**, which is 0.15, 0.3, 0.6, 1.2 and 2.4 energy. They are written
as "price 1" to "price 16" below. They were set by a rough reckoning, not by a run: a move that gains a quarter of
the ceiling and is enjoyed for 70 steps is worth about 0.8 energy; the mean gain of a free move in the random moves
test was lower (0.08 of the ceiling over a run's second half, when helping was lost), and a gain can be as large as
the whole ceiling. So the lowest prices are below what a fair move plausibly gains and the highest is above it. The
highest is about half the energy a newborn starts with.

**New setting 2, choosy followers** (`choosy`): every predator has a second trait `pick` between 0 and 1. It moves to
the camp it looks at only if the warmth it would gain there is more than `pick` times the ceiling (and the camp has
room and it can pay). `pick` is 0 for everybody at the start, which is the screen's rule, and mutates at birth as
fuel and `move` do. This is there because the screen's follower cannot avoid moves that are not worth their price:
with it alone, a price that brings helping back might do so only because followers waste energy on small gains.
Choosy followers can evolve to move only where the gain in warmth is large. That is all they can do: the bar is on
the warmth gained at the moment of looking, the same at every price; they do not reckon the price, how long they
would stay, or the energy a move returns.

With the price at 0 and nobody choosy the world is that of the join limit test and of the random moves test with its
settings off, and the rows are equal to theirs exactly (tested for the three worlds, with and without following, at
hunting ranges 3, 1 and 0). A random number is drawn for the new settings only where followers are choosy (the
mutation of `pick` at a birth).

**Counting** (eleven numbers per row; they draw no random number and change nothing that happens). The nine of the
random moves test: *moves* (moves to another camp per predator-step since the last row), *turned away* (looks at a
camp that was warm enough and full, per predator-step), *warmer*, *open and warmer*, *closed*, *largest* (the most
members any camp had since the last row), *fuel of movers*, *gain* (the mean warmth a move gained, as a share of the
ceiling, as the rule for moving reckons it) and *born away*. Two more:

- *too poor*: looks at a camp that was warm enough and had room, by a predator that could not pay, per predator-step,
  since the last row;
- *pick*: the mean of the trait `pick` at the row.

A look that finds a camp warm enough for the looker ends in one of three ways: turned away (the camp is full), too
poor, or a move. Per run two shares of these looks are reported: *turned away* and *could not pay*. They are worked
out from the run's mean rates per row over its second half, so each row counts the same whatever its number of
predators; they are close to, not exactly, the shares of the looks counted one by one. *Warmer* and
*open and warmer* are not counts of looks: they say what share of the camps in sight is warmer (and has room) for
the average predator at the row, whether or not anybody looks and whatever its `pick`. *Gain* and *fuel of movers*
are means per row; a run's value is the mean over its rows that have one, not weighted by the number of moves.

**One cost of fuel: 1.4 x 1.5^(3/4) = 1.8976** times the warmth a helper gives itself, written 1.90 below: the cost
of the level test and of every step after it.

## Runs

The screen's evolving runs: 200,000 steps, fuel mutates. Starts: nobody helps (fuel 0) and everybody helps fully
(fuel 1). One row per 5,000 steps. **A run's fuel** is the mean, over the 20 rows from step 105,000 to step 200,000,
of the mean fuel trait of the predators alive at the row. A run's `move` is the same mean of the trait `move`, and
**a run's moves** the mean over the same 20 rows of the moves per predator-step in each row (each row counts the
same, whatever the number of predators in it; it is not all moves divided by all predator-steps).

| World | What it is |
| --- | --- |
| **own** | the fire warms the helper's camp; newborns start in the mother's camp, but for the one in ten above |
| **random fire** | a helper keeps its own warmth; the warmth it would give its camp goes to a random camp each step |
| **random birth** | newborns start in a random camp |

**27 arms**, 20 runs per arm and start:

| Places | Arms |
| --- | --- |
| 0 to 2 | **no moves** (nobody has the trait `move`): own, random fire, random birth |
| 3 to 5 | **free moves** to warmer camps: own, random fire, random birth |
| 6 to 20 | **moves at price 1, 2, 4, 8, 16** (in that order), each in own, random fire, random birth |
| 21 | own world, **choosy followers, free moves** |
| 22 to 26 | own world, **choosy followers, moves at price 1, 2, 4, 8, 16** |

Seed: 5,700,000 + 1,000 x place of the arm + 100 x start + run (runs count from 0). 27 x 2 x 20 = **1,080 runs**.

No runs with fixed types are made here. They measure the dilemma mark in a world where nobody moves; it was measured
on the own ground in the hunting range step and again in the following check.

When a run is made, its rows are counted from the first on, as long as each has a value for the number of
predators, fuel, `move`, the six counts of the join limit test, *born away*, *too poor* and *pick*; the count is
written with the run, with the number of later rows that hold any value (there should be none). The rows themselves
are not kept, but for four series: fuel, `move`, `pick` and the moves over time.

The verdict stage first checks that the runs on file are exactly these 1,080, each once and with its own seed. A run
that did not die out must have all 40 rows and its fuel; a run that died out has fewer; and no run may have a value
after its last counted row. With no moves, `move` must be 0 in every row and nobody may move, be turned away or be
too poor. Where a move is free nobody may be too poor. Where followers are not choosy `pick` must be 0 in every row.
No camp may have had more than 14 members in any row. A run's summary must agree with what is on file for it over
time: the four series have one entry per row, with values in exactly the rows counted, and the run's fuel, `move`,
`pick` and moves (the means over the second half), its highest `move`, its highest `pick` and its most moves are
those of these series (fuel, `move` and `pick` over time are written rounded to three decimals, so within 0.0005;
0.000501 in the code, to leave room for the last binary digit). If any of this fails, the stage stops without a
verdict.

Three limits of these checks. Dying out is read from the rows: the world fills a row whole or not at all and stops
filling when fewer than two predators are left; there is no separate flag for it, as in the earlier steps, so a run
that lost its last rows through a fault in writing would look like one that died out. The largest camp is known per
row: what happened between a run's last row and its dying out is not on file, and a run that died out before its
first row has nothing to check. And the counts that are not among the four series (turned away, too poor, the
largest camp) are checked as the run's summary gives them.

## Checks and comparisons (bars as before; 18 of 20 runs is the screen's share of 9 in 10)

**Died out:** the number of predators fell below two at some step of the run, the last one included. Such a run counts
for no check, for no rate of moves used in a test and is left out of the comparisons below; the means reported per
arm are over the runs that lasted. (No
run died out in the hunting range step, the following check, the join limit test or the random moves test.)

| | Check | Criterion |
| --- | --- | --- |
| 1 | arises | own world from nobody helping: fuel at least 0.25 in at least 18 of 20 runs |
| 2 | kept | own world from everybody helping: fuel at least 0.25 in at least 18 of 20 runs |
| 3 | lost with a random fire | fuel at most 0.15 in at least 18 of 20 runs, from each start |
| 4 | lost with random birth | fuel at most 0.15 in at least 18 of 20 runs, from each start |

**Helping arises and stays** in an own-world arm if checks 1 and 2 hold on it. **Helping is lost** in an own-world
arm if its fuel is at most 0.15 in at least 18 of 20 runs, from each start (the bar of checks 3 and 4).

**A comparison of fuel** between two own-world arms: from each start, 20 runs against 20, one-sided Mann-Whitney test
(normal approximation with correction for ties and continuity, scipy's `mannwhitneyu(..., alternative="less",
method="asymptotic")`), **p below 0.01**, and the mean fuel **at least 0.10 lower** on the side named as lower. Both
starts must show it. With fewer than 18 runs left on a side the comparison is not made and counts as not shown. The
two bars together are a working rule; it is not a test that the true means differ by 0.10.

**How often predators moved** in an own-world arm:

- the **rate of moves from a start** (what the tests use): the mean, over that start's runs that did not die out,
  of the run's moves. It covers the second half of the run, the same 20 rows as a run's fuel, so that moving and
  helping are read over the same steps;
- reported as well, over every row that has a value (the first half and runs that died out included): the mean per
  start and over both starts, and the peak (per start and row, the mean over that start's runs; the highest of these
  80 means).

## The registered tests

- **Reference**, three parts. In the own world with no moves, helping arises and stays (checks 1 and 2). In the own
  world with free moves, helping is lost. And fuel is lower with free moves than with no moves (the comparison
  above, from each start). All three were so in the join limit test and in the random moves test. Without them there
  is no loss for a price to undo.
- **Test T, at some price helping arises and stays while predators still move.** At one of the five prices at least,
  all three of these hold in the own world with the screen's followers:
  1. helping arises and stays (checks 1 and 2);
  2. fuel is higher than with free moves (the comparison above, from each start);
  3. predators still move: from each start, the rate of moves at that price is above 0 and at least the rate of
     moves with free moves from the same start.

  The three must hold at the same price. A price at which the first two hold is said to **bring helping back**.

The verdict uses checks 1 and 2 only, not the four checks, as in the random moves test: the question is whether
helping arises and stays where predators may move at a price. The four checks are reported at every price.

**Five limits of part 3, stated now.**

- It is a demanding bar. It asks that the price does not lower the rate of moves at all, from either start. A price
  that brings helping back with, say, half the moves misses it, and so does one that keeps the rate from one start
  and not from the other. That case is what the first test outside the verdict is for; the moves made at each price
  are written as a share of the free rate, from each start.
- The two rates are not moves of the same kind. With free moves helping is lost, the camps are then about equally
  cold and a move gains little; where helping stays, camps differ and there is more to move for. So the bar can be
  met although a predator at a price moves less readily than one for whom moving is free, and the comparison is not
  one of willingness to move. The trait `move`, the share of camps in sight that are warmer and have room, the
  shares of looks turned away and too poor, and the gain per move are reported next to it.
- It is a mean over the second half of the run and over the runs of a start. It says that moves were made, on
  average, over the steps in which helping is read. It does not say that the runs or camps with the most helping
  are the ones with the moves, or that moving had settled: it could still be falling at the end of the run. The
  moves over time are on file, and the write-up says so if the rate over the last five rows is below the bar.
- The rate is a mean of rates per row, not all moves divided by all predator-steps, so equal rates are not exactly
  equal numbers of moves.
- Both rates come from this batch (20 runs per start each) and are compared as they are, without a margin or a
  test of the difference. A rate just above or just below the bar is reported as such.

## Verdict

- **No verdict (INVALID)** if the reference fails. The tests outside the verdict are then still worked out and
  written to file, but they are not read: without the reference there is no loss for a price to undo.
- **PASSED** if the reference holds and test T holds.
- **NOT PASSED** otherwise.

**Three registered tests outside the verdict:**

1. **A price brings helping back, whatever moving is left.** At one of the five prices at least, parts 1 and 2 of
   test T hold. The lowest such price is called **the price that brings helping back**.
2. **Choosy followers.** Four outcomes in the own world with choosy followers:
   - with free moves, helping is lost (the reference for this test; if it fails, the other three are not made:
     the loss is then not established for choosy followers, so there is nothing for a price to undo. A failure
     does not by itself show that they keep helping);
   - at the price that brings helping back with the screen's followers, helping is back with choosy followers too
     (checks 1 and 2 on the choosy arm at that price, and its fuel higher than with the screen's free moves);
   - the lowest price that brings helping back with choosy followers;
   - test T for choosy followers: at some price helping is back with them and their rate of moves is, from each
     start, above 0 and at least that of the screen's followers with free moves.
3. **Following is kept at the price that brings helping back.** With the screen's followers at that price, a run's
   `move` is at least 0.25 in at least 18 of 20 runs, from each start. (0.25 is the bar for fuel, used here for the
   other trait; `move` was 0.66 with free moves in the random moves test.)

They are outside the verdict because the verdict asks one question. The first shows whether a price undoes the
loss at any of the five prices; the second whether that depends on followers that take any gain in warmth; the
third whether the trait for following stays at or above the bar at that price. A miss of the third does not show
that following was selected against: mutation, drift, values in between and runs that differ can all give it. A
test that cannot be made (no price brings helping back; or the reference for choosy followers fails) has no outcome.

**Reported, not part of the verdict:**

- the four checks with no moves, with free moves and at every price; checks 1 and 2 and the runs in which helping is
  lost for every own-world arm; the three parts of test T at every price, for the screen's followers and for choosy
  ones, with the moves made as a share of the free rate; the comparison of fuel with no moves for every own-world
  arm;
- per arm, both starts together: mean fuel, the evolved `move` and `pick`, the share that never helps, camp-mates,
  their relatedness by ancestry r, the relatedness of competitors r_c, sorting, warmth, the share below the ceiling,
  the number of predators, births, and the eleven counts above with the shares of looks turned away and too poor;
- per own-world arm: the rate of moves from each start, the mean and peak over the whole run, and the share of the
  rows of the second half with fuel at most 0.15 and with fuel at least 0.25 (to show a run that swings between the
  two; from the fuel over time as written, rounded to three decimals);
- runs that died out, per arm and start; fuel, `move`, `pick` and moves over time in every run; the largest camp a
  run had.

A reported measure that has no value (a division by zero) is written as missing and does not stop the verdict.

**What each outcome means.**

- **PASSED:** at this fuel cost, world size and run length, on the own ground: helping is lost with free moves to
  warmer camps (the reference), and at a registered price it arises and stays, with more fuel than with free moves,
  while the rate of moves over the second half was at least that with free moves. A price on a move then undid the
  loss by the bars without a lower rate of moves. The arms differ in the price alone, so within this model the
  difference follows from the price; which of its consequences does it is not shown: the price takes energy from
  movers, keeps predators low on energy at home, and may change which predators move and when. And it does not make
  the price realistic: it is set by hand and flat, and the screen's follower takes any gain (the second test outside
  the verdict says whether the result holds for followers that can evolve a bar for the gain).
- **NOT PASSED:**
  - *no price brings helping back* (the first test outside the verdict fails too): at none of the five prices did a
    price on a move undo the loss by the bars. A missed bar only: 17 of 20 runs is a miss. Other prices were not
    run.
  - *a price brings helping back, but part 3 fails at every such price*: the loss was undone at that price, and
    from at least one start the rate of moves was below the free rate, or no move was made at all. That says no
    more than that: a rate just below
    the bar leaves a good deal of moving, and the rate from the other start may be above it. The write-up gives the
    moves made as a share of the free rate from each start, `move`, and the looks by predators too poor to move.
    Only if few moves are left (the write-up says how few) is the result close to that of the following check,
    where helping stayed with nobody moving. That the lower rate of moves is what undid the loss is not shown
    either way: the price also takes energy from those who move.
  - *helping arises and stays at a price but its fuel is not higher by the rule*: can hardly happen once the
    reference holds; reported as it is.
  - runs that died out are named.
- **INVALID:** the reference fails: this batch does not reproduce the earlier result on the own ground. That alone
  would not show the earlier runs wrong.
- **For PredPreyGrass.** No port and no further step is proposed by this test, whatever the verdict. The camp fire's
  result on the own ground so far needed predators that cannot move, or that move without regard to warmth; both are
  assumptions set by hand. A price on travel would be a weaker assumption, since distance costs steps and upkeep in
  PredPreyGrass as it is. Which of the five prices would be realistic there depends on how far apart camps would be,
  which no design has fixed; the write-up names the lowest price that brings helping back in steps of upkeep and
  leaves that judgement open. The paper note found no room for the camp fire's rule in PredPreyGrass as it is
  (PredPreyGrass `research_notes/camp_fire_in_predpreygrass`); a design with camps would be a new line that needs
  the user and the entry checks.

No framework level is claimed from this test, whatever the outcome.

## Forecast (before any registered data; subjective)

| Event | Chance |
| --- | --- |
| The reference holds (all three parts) | 95% |
| Outside the verdict 1: some price brings helping back | 78% |
| The price that brings helping back is 1 | 5% |
| ... is 2 | 12% |
| ... is 4 | 25% |
| ... is 8 | 23% |
| ... is 16 | 13% |
| Test T; **PASSED** | **17%** |
| No verdict | 5% |
| At price 1 helping is lost | 70% |
| At price 16 helping arises and stays | 72% |
| Helping arises and stays at a price and not at a higher one | 8% |
| The four checks hold at the price that brings helping back | 68% |
| Outside the verdict 2: with choosy followers and free moves helping is lost | 60% |
| Outside the verdict 2: helping is back with choosy followers at the same price | 24% (holds), 23% (does not), 53% (not made) |
| Outside the verdict 2: test T for choosy followers | 10% |
| Outside the verdict 3: following is kept at the price that brings helping back | 10% |
| No run dies out | 90% |

These are judgements. What they lean on, all from the earlier tests on the own ground: with free moves helping was
lost in 20 of 20 runs from each start in two batches, with 0.48 moves per 1,000 predator-steps and `move` at 0.66;
it was also lost when predators left on seeing a warmer camp and landed at random; it stayed with random moves at
more than twice that number. A reading of those results, not a tested cause: helping is lost where moving pays the
mover, because those who bring little fuel gain most from a warm camp. A price that makes a typical move a loss
should then lower `move` and bring helping back; that is why a price is expected to work at 4 or 8 steps of
upkeep, and why few moves are then expected to be left (`move` kept up only by mutation). The bar of part 3 could
still be met because camps differ more in warmth where helping stays, so each look finds more to move for; that is
the 17%. Choosy followers are less certain in both directions: a bar for the gain could let moving keep paying at a
higher price, and with free moves a bar that drifts upward while camps are cold might by itself let helping come
back now and then.

**Against the proposal.** The proposal gave "test passes about 45%". The registered forecast for PASSED is 17%
because the bar for "predators still move" is strict; the nearest thing to the proposal's looser wording is the
first test outside the verdict, at 78%. Both numbers will be set against the outcome in RESULTS.md.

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
- **Hard stop:** one attempt. No other prices, rules for the price or for moving, fuel costs, hunting ranges, limits,
  bars, seeds, lengths or mutation rates. Whatever the verdict, a further step needs the user's approval.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

The level test's table stands ([`../camp_fire_level_test/PREREG.md`](../camp_fire_level_test/PREREG.md)). What this
test adds or leaves open:

| | Check | Here |
| --- | --- | --- |
| 1 | Cheating pays at the level of cooperation really reached | measured before with nobody moving (the dilemma mark on the own ground); not measured again |
| 6 | The first screen has evolving traits and every part of the protection | fuel evolves in every arm, `move` where predators follow, `pick` where they are choosy; the price does **not** evolve: it is set by hand at five values |
| 7 | Protection that has run down can recover | each arm is started from nobody helping and from everybody helping |
| 8 | The control loses cooperation, also with newborns next to the parent | both controls are run with no moves, with free moves and at every price; random fire places newborns as the own world does |
| 9 | Refusing pays the refuser | **missing**, as before: nobody refuses |
| 10 | The cost of helping changes the number of births | **unknown**, as before; births per predator-step are reported per arm |
| 11 | Helping can spread while rare | route a (like next to like): the relatedness of camp-mates is reported per arm and price |

## Seen before registering (disclosed)

- **The screen, the gate trial's write-up, the level test, the hunting range step, the following check, the join
  limit test and the random moves test**, all of it. From the random moves test on the own ground in particular (its
  runs with other seeds): with no moves, fuel 0.52 from each start, kept in 20 of 20 runs; with free moves to warmer
  camps, fuel 0.006, lost in 20 of 20 runs from each start, 0.48 moves per 1,000 predator-steps on average (0.93 at
  the peak; 0.49 over the second half, from each start), `move` 0.66, a mean gain of 0.08 of the ceiling per move; with random moves at 1.08 per 1,000
  predator-steps, fuel 0.44 and kept in 20 of 20; with leaving on seeing a warmer camp and landing at random, fuel
  0.018, 1.59 moves per 1,000 predator-steps and `move` 0.92. The five prices, the tests, the bars and the forecast
  were written knowing this. The registered runs here use new seeds.
- **No pilot of the new settings.** No run with a price or with choosy followers was made at hunting range 0, at any
  length, apart from the dry runs below; and none at any range whose fuel was read.
- **Short runs inside the tests of the world** (3,000 to 30,000 steps, seeds 11 to 18, fuel cost 1.9). With free
  moves and nobody choosy they compare rows with the two earlier worlds (hunting ranges 3, 1 and 0). With the new
  settings on they run at hunting range 3 only, with prices that are not registered (a price nobody can pay; a price
  of 6; a price below zero, which is a gift, to check its sign) and with bars for the gain fixed at 0.3, 0.5 and 1.
  They assert what the settings should do: nobody moves at a price nobody can pay; a gift to movers gives more
  predators and a higher `move`; at a price of 6 some are too poor, moves are fewer and `move` is below half of what
  it is with free moves; with a bar every move gains more than the bar; `pick` changes only where followers are
  choosy. These assertions were written before the runs and held at the first attempt (two comparisons of decimals
  had to be loosened); none of their numbers was read beyond pass or fail. One of them is a first sign for the
  forecast: at a price of 6, well above the registered ones, `move` ended below half of what it was with free moves
  after 30,000 steps (hunting range 3, one seed).
- **Dry runs of the code** inside the tests: both stages on a tiny scale (2 runs per arm and start, of 2,000 steps),
  with their own seeds (9,500,000 and up). They assert that the files and the checks on them work; no number of
  theirs was read.
- The stage that runs simulations first runs 1,000 steps of an evolving world with seed 0, to compile the code.

## What it cannot show

- A framework level: no named invaders against neutral markers here.
- How a price brings helping back, if it does: it lowers the energy of movers, may reduce moves, and may change who
  moves; no arm separates these.
- That a price in PredPreyGrass would do the same: the price here is flat, paid at once, goes to nobody, and a move
  takes no time; in a world with distance a move takes steps in which a predator also does not hunt or sit at a fire.
- That the moves compared in part 3 of test T are alike, or that moving had settled: see the five limits there.
- Anything about prices between or beyond the five, a price by distance, or a price on newborns' placement (newborns
  are placed free; in a short test run of the random moves test about one in five started in another camp than the
  mother's).
- Why helping holds on the own ground without moves, or why free moves lose it. The reading under the forecast is
  not tested here; the measures per arm describe the arms and do not separate causes.
- Anything about hunting on more grounds, other fuel costs, other limits, a looking range other than 3, or another
  world size or run length.
- That kinship is the cause where helping holds: random birth also changes who competes with whom, and random fire
  also changes where and how evenly the warmth falls.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.

## Run (repo root)

    ecological_models/camp_fire_travel_cost/run_all.sh        # the tests, then both stages

Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2. Output in `data/` (`evolve.jsonl`, one summary and one
`.started` marker per stage, `judge.json` with the verdict, `run.log`). Numbers without a value are written as `null`.

## Review before the run (Codex, gpt-6.3-astra, medium, 2027-01-01)

The review found no bug in the world (the price is taken once from the mover and only from a predator that holds
more than the price; a full camp is counted as turned away before the price is looked at; the bar for the gain is
strict and mutates only where followers are choosy; nobody moves twice in a step; camp sizes and the largest camp are
kept right; newborns pay nothing; with the price at 0 and nobody choosy the draws of random numbers are those of the
earlier world) and found the arms, the 1,080 distinct seeds, the reference, test T with its three parts at one
price, INVALID before any other verdict and the tests outside the verdict coded as written. Its findings, all
handled before registration:

1. **Test T could pass with moving over before helping is read.** Fuel is read over the second half of a run; the
   moves were read over the whole run. Part 3 now uses the moves over the second half, the same 20 rows as fuel,
   of the runs that did not die out, and asks that the rate is above 0 (two rates of 0 would otherwise meet the
   bar). The limits of part 3 went from three to five (a mean that could still be falling; a mean of rates per row).
2. **The share of looks turned away left the too-poor looks out of its denominator.** It is now over every look that
   found a camp warm enough (turned away, too poor or moved), with a second share for those who could not pay. The
   text no longer calls *warmer* and *open and warmer* shares of looks: they describe the camps in sight.
3. **Choosy followers were described as able to weigh the price.** They evolve a bar for the warmth gained, no more;
   said so. A failed reference for them is now read as "loss not established", not as "they keep helping".
4. **Two readings were stronger than the design supports.** NOT PASSED with helping back says only that the rate of
   moves missed the free rate from at least one start; it is close to the following check's result only if few
   moves are left. A miss of the third test outside the verdict does not show selection against following.
5. **The verdict stage did not check the second-half means it uses for `move`, `pick` and the moves.** It now checks
   them against the series on file. Three limits of the checks are stated (dying out read from rows; the largest
   camp known per row only; some counts checked as the summary gives them).
6. Smaller points, all in the text: the shares of rows by fuel use the rounded series; the margin is 0.000501 in the
   code; a run that died out counts for no rate; the moves made as a share of the free rate are written to file;
   the tests outside the verdict are not read if the reference fails; "at none of the five prices" instead of "up
   to the upkeep of 16 steps"; *gain* and *fuel of movers* are means of row means.

## Second review, of the fixes (Codex, gpt-6.3-astra, medium, 2027-01-01)

Limited to the changed parts. It found every finding resolved, part 3 coded as written, and the new checks on a
run's summary sound for runs that died out before, in or after the first half. Two points remained, both in the text
and fixed without a further review: the two shares of looks are ratios of mean rates per row, so not exactly shares
of the looks counted one by one (said now); and part 3 can also fail with no move made at all, so "below the free
rate" was too narrow (reworded). After the second review the code did not change.
