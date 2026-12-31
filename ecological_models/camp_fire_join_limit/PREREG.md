# Camp fire, a limit on joining a camp: pre-registration

**Status: REGISTERED 2026-12-31, after the Codex reviews below and before any registered run.** Registered code: hash
`63c524bbbd8b3b5a` (in [`registered_hash.txt`](registered_hash.txt); a stage refuses any other code). Approved by the
user on 2026-12-31 ("do the join limit test in the camp fire model"). Reopens the camp fire line (at its hard stop
since the following check of 2026-12-31) for this one test (PredPreyGrass CLAUDE.md section 3, point 8). One attempt,
hard stop after it.

**Duration and chance first.** About 8 CPU-hours, about 16 minutes on 30 workers. Chance that the test is **PASSED**
(with wide hunting fuel is lower when camps take every newcomer, and with hunting on 9 grounds and on the own ground a
limit of 7 on joining gives the screen's four checks and more fuel than the limit of 14): **about 35%**. Chance that a
pass leads to a design worth proposing for PredPreyGrass: about 10%; so about 3 to 4% for the whole chain, before any
such design is tested. The project's target is level 1 among predators in PredPreyGrass: helping that starts rare arises
and lasts while defectors keep arising. The chance of moving it is low. The run is mainly for the other half of the
project's question: to explain why helping failed with hunting close to home.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma among predators in PredPreyGrass. This test
  gives no level. It serves the second half of the question every experiment is judged by: "does this help cooperation
  among predators emerge, or explain why it does not?"
- **How:** the following check ([`../camp_fire_following_check/RESULTS.md`](../camp_fire_following_check/RESULTS.md))
  showed that with hunting on 9 grounds or on the own ground the screen's four checks held when nobody could move to a
  warmer camp, and that fuel was lower when predators could. It did not test which part of following does it. One
  reading was left open: in the screen a camp has 14 places, and a full camp takes no newcomer; with wide hunting warm
  camps fill and so keep followers out, with local hunting camps stay below 14 and stay open. This test makes the
  limit on joining a setting of its own and varies it: taken away with wide hunting, tightened with local hunting.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_join_limit` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_following_check` (its runner and its checks) with the world of
  `EvolvedCooperation/ecological_models/camp_fire_hunting_range` (one test in it changed, and counting added).

**Earlier work on who a camp lets in** (checked before building): the screen's first trial had no limit of any kind
and lost helping; the 14 places were its repair. [`../camp_fire_gate`](../camp_fire_gate/README.md) (2026-12-24, STOP)
let camps refuse or expel predators seen to bring too little fuel, by an evolving strictness, in a variant with
crowding at the fire; it asked whether refusing by fuel can protect helping at higher costs. Neither varied a limit
by number alone, and neither was run with local hunting.

## World and the one new setting

The world of the hunting range step ([`../camp_fire_hunting_range/world.py`](../camp_fire_hunting_range/world.py)):
144 camps, living prey on a ground per camp, PredPreyGrass upkeep, birth threshold and child energy; a full fire saves
30% of upkeep and needs the fuel of 7 full helpers. A predator hunts on a ground drawn at random within `hunt` camps of
its own: 49 grounds at hunting range 3, 9 at range 1, only its own at range 0.

In that world one number, 14 places, is used twice. A newborn starts in its mother's camp only if that has fewer than
14 members (else in a camp with room near by; one newborn in ten draws its camp from the nine around the mother's
anyway). And a predator that looks at a warmer camp moves there only if that camp has fewer than 14 members.

**The new setting: the limit on joining.** Here ([`world.py`](world.py)) the second use has its own number. A camp
takes a newcomer only while it has fewer members than the limit. Newborns go by the 14 places in every arm. Nothing
else differs: the loop is that of the hunting range step line for line but for this one test, and with the limit at 14
the rows equal that world's rows exactly (tested for the three worlds at ranges 3, 1 and 0, with and without
following).

Four limits:

| Limit | What it is |
| --- | --- |
| **none** | a camp takes every newcomer. It can then grow beyond 14; its newborns find it full and start in a camp with room near by, by the screen's rule. This side effect is part of the arm and is not separated |
| **14** | as in every earlier run since the screen's first trial |
| **10** | in between |
| **7** | the number of full helpers that a full fire needs. A camp of 7 or more takes no newcomer; it can still grow to 14 by births |

The limits 10 and 7 were set from the model's constants before any run with them; none was tried first.

**Following** is as before. Every predator has a trait `move` between 0 and 1. Each step, with chance 1/75 times its
`move`, it looks at one camp drawn among the 49 within 3 camps of its own (the looking range is 3 at every hunting
range). It moves there if it would be warmer there than at home and that camp is below the limit on joining. `move` is
0 for everybody at the start and mutates at birth as fuel does. In the one arm **without following**, `move` stays 0
and does not mutate; the limit is then idle (it is set to 14 there, which only matters for the counting below).

**Counting** (six more numbers per row; they draw no random number and change nothing that happens):

- *moves*: moves to another camp per predator-step, since the last row;
- *turned away*: looks at a warmer camp that was at or above the limit, per predator-step, since the last row;
- *warmer*: at the moment of the row, of the 48 other camps a predator could look at, the share where it would be
  warmer than at home, averaged over all predators alike, whether or not they ever look;
- *open and warmer*: of those same 48, the share where it would be warmer and the camp is below the limit on joining;
- *closed*: at the moment of the row, the share of the 144 camps at or above the limit;
- *largest*: the most members any camp had at any moment since the last row.

Two shares are made from them per run, each from the means over the run's rows from step 105,000 on:

- **Turned away**: (turned away) / (turned away + moves): of the looks at a warmer camp that predators really made,
  the share that found it closed. Every row weighs the same in the two means, whatever its number of predators. It
  exists only where predators follow.
- **Kept out**: 1 less (open and warmer) / (warmer): of the warmer camps in sight at the moments of the rows, the
  share that would take no newcomer. It counts chances, not looks: every predator and every camp in sight weighs the
  same. In a run without following it says what a predator picked at random would find if it started to look; one
  lineage of followers could meet something else. A run in which no camp is warmer for anybody has no value for it.

**One cost: 1.4 x 1.5^(3/4) = 1.8976** times the warmth a helper gives itself, written 1.90 below: the cost of the
level test, the hunting range step and the following check.

**Hunting ranges: 3, 1 and 0.** Range 3 is the reference (the screen's and the level test's world). Ranges 1 and 0 are
the ones where helping failed with following, called local below.

## Runs

The screen's evolving runs: 200,000 steps, fuel mutates, nobody follows at the start. Starts: nobody helps (fuel 0)
and everybody helps fully (fuel 1). One row per 5,000 steps. **A run's fuel** is the mean, over the 20 rows from step
105,000 to step 200,000, of the mean fuel trait of the predators alive at the row.

Thirteen arms at every hunting range, 20 runs per range, arm and start: the three worlds below with following at each
of the four limits, and the own world without following.

| World | What it is |
| --- | --- |
| **own** | the fire warms the helper's camp; newborns start in the mother's camp, but for the one in ten above |
| **random fire** | a helper keeps its own warmth; the warmth it would give its camp goes to a random camp each step |
| **random birth** | newborns start in a random camp |

Seed: 3,700,000 + 20,000 x place of the range (3, 1, 0 are places 0 to 2) + 1,000 x place of the arm + 100 x start +
run (runs count from 0). Places of the arms: own, random fire, random birth without a limit are 0 to 2, with limit 14
they are 3 to 5, with limit 10 they are 6 to 8, with limit 7 they are 9 to 11; the own world without following is 12.
3 x 13 x 2 x 20 = **1,560 runs**.

No runs with fixed types are made here. They measure the dilemma mark in a world where nobody follows; it was measured
at these three ranges in the hunting range step and again in the following check, and the limit on joining does not
enter them.

The verdict stage first checks that the runs on file are exactly these 1,560, each once and with its own seed. A run's
rows are counted from the first on, as long as each has a value for the number of predators, fuel, `move` and the six
counts. A run that did not die out must have all 40 rows and its fuel; a run that died out has fewer; and no run may
have any value in a row after its last counted row. In a run without following, `move`, the moves and the looks
turned away must be 0 in every row (a run that died out before its first row has none to check). With a limit of 14,
10 or 7, and without following, no camp may have had more than 14 members at any moment up to the run's last row. If
any of this
fails, the stage stops without a verdict.

## The screen's four checks (bars as before; 18 of 20 runs is the screen's share of 9 in 10)

**Died out:** the number of predators fell below two at some step of the run, the last one included. Such a run counts
for no check and is left out of the comparisons below. The comparisons are then between the runs that lasted; if a
limit changes how many last, the write-up says so and reads the comparison with that in mind. (No run died out in the
hunting range step or the following check.) The means reported per arm are over the runs that lasted too.

| | Check | Criterion |
| --- | --- | --- |
| 1 | arises | own world from nobody helping: fuel at least 0.25 in at least 18 of 20 runs |
| 2 | kept | own world from everybody helping: fuel at least 0.25 in at least 18 of 20 runs |
| 3 | lost with a random fire | fuel at most 0.15 in at least 18 of 20 runs, from each start |
| 4 | lost with random birth | fuel at most 0.15 in at least 18 of 20 runs, from each start |

**The checks hold** at a range and a limit if all four hold on the three arms with that limit there.

**A comparison of fuel** between two arms, here always the own world at two limits at the same range: from each
start, 20 runs against 20, one-sided Mann-Whitney test (normal approximation with correction for ties and continuity,
scipy's `mannwhitneyu(..., alternative="less", method="asymptotic")`), **p below 0.01**, and the mean fuel **at least
0.10 lower** on the side named as lower. Both starts must show it. With fewer than 18 runs left on a side the
comparison is not made and counts as not shown. The two bars together are a working rule: the test says the runs on
one side tend to be lower, the second bar that the observed means are at least 0.10 apart. It is not a test that the
true means differ by 0.10.

## The registered tests

- **Reference.** At hunting range 3 with the limit of 14 the four checks hold (as in the screen, the level test, the
  hunting range step and the following check).
- **Test W, without the limit fuel is lower when hunting is wide.** At hunting range 3 the own world's fuel is lower
  without a limit than with the limit of 14 (the comparison above, from each start).
- **Test L, with a tighter limit the checks hold and fuel is higher when hunting is local.** At a local range, with
  the limit of 7: the four checks hold, and the own world's fuel is higher than with the limit of 14 (the comparison
  above, from each start).

## Verdict

- **No verdict (INVALID)** if the reference fails. The batch then does not reproduce the screen's four checks at this
  cost by this batch's rule; that alone would not show that the earlier runs were wrong.
- **PASSED** if the reference holds, test W holds, and test L holds at range 1 and at range 0.
- **NOT PASSED** otherwise.

**A second registered test, outside the verdict: is a smaller share of the warmer camps closed when hunting is
local?** In the own world without following, for each local range against range 3: the share kept out is lower at the
local range, by the same rule as a comparison of fuel (from each start, one-sided Mann-Whitney, p below 0.01, and the
mean share at least 0.10 lower; fewer than 18 runs with a value on a side: not made, not shown). It is outside the
verdict because the verdict asks what the limit does, and this asks why the limit of 14 would do less; the two can
come apart. Lower by 0.10 is not the same as open: the write-up gives the shares themselves.

**Reported, not part of the verdict:**

- the four checks and the mean fuel per start at every limit and range (also none and 10 at the local ranges, and 10
  and 7 at range 3), and the two other comparisons of the own world's fuel at each range (14 against 10; none against
  14 at the local ranges; 14 against 7 at range 3);
- per arm, both starts together: mean fuel, the evolved following, the share that never helps, camp-mates, their
  relatedness by ancestry r, the relatedness of competitors r_c, the room n (r - r_c) / (1 - r_c) from those means,
  sorting, warmth, the share below the ceiling, the number of predators, and the six counts above with the two shares
  (turned away, kept out);
- runs that died out, per arm and start; fuel, following and moves over time in every run; the largest camp a run
  ever had.

A reported measure that has no value (a division by zero) is written as missing and does not stop the verdict.

**What each outcome means.**

- **PASSED:** at this cost, world size and run length: with wide hunting, taking the limit away lowers fuel; with
  local hunting, a limit of 7 gives helping that arises, is kept and is lost in both controls, and more fuel than the
  limit of 14. The compared arms differ in the one setting. If no run of the compared arms dies out, the difference
  in fuel is an effect of that setting in this model; if any does, the comparison is between the runs that lasted,
  and the write-up says that instead. A pass by itself says no more than that. Two further statements depend on
  reported results and are made only if those come out so, in these words: "with wide hunting helping met the
  registered checks with the limit of 14 and missed check 1 or 2 without a limit", and "at this local range helping
  met the registered checks with the limit of 7 and missed check 1 or 2 with the limit of 14". Neither says that
  helping needs a limit or that a limit brings it back in general: a missed bar is a missed bar at these settings.
  Three limits on the reading, stated now:
  - the arm without a limit also changes where newborns of over-full camps start (see the table of limits), so test W
    does not separate the newcomers from that;
  - a limit of 7 may leave almost no moving at all. Test L then says little more than the following check did (helping
    holds when nobody moves), with the difference that here the rule sits at the camp and predators still try. The
    reported moves and the share of looks turned away show how much moving was left; the write-up reads test L
    against them;
  - a pass does not show *why* the limit of 14 does less with local hunting. That is the second test and the two
    reported shares. Only if the second test is also shown does the write-up say that the results are consistent with
    "the limit of 14 closes a smaller share of the warmer camps when hunting is local", and it gives the shares
    themselves (a drop from 0.80 to 0.65 would meet the bar and would not mean that camps are open). Consistent is
    the word, since the second test compares hunting ranges, which differ in more than how full camps are.
- **NOT PASSED:** read from the part that failed, and no more:
  - test W fails: fuel is not shown to be lower without a limit when hunting is wide. In this world newborns still go
    by 14 places, unlike the screen's first trial, which had no limit of any kind; the reading "the limit on joining is
    what protects helping with wide hunting" is then not confirmed;
  - test L fails on the four checks at a range. Check 1 or 2 missed: a limit of 7 is not shown to bring helping back
    there. Check 3 or 4 missed: helping is not shown to be reliably lost in that control, so the checks cannot tell
    there whether the camp's own fire and kin are what keeps it (in the following check the random fire on the own
    ground was the narrowest: lost in 19 and 20 of 20 runs without following);
  - test L fails on the comparison at a range: fuel is not shown to be higher with the limit of 7 than with 14 there;
  - runs that died out are named, because a count can also be missed through them.
- **The second test** not shown at a range: the reading "the limit of 14 closes fewer of the warmer camps there" is
  not supported by this measure, whatever the verdict.
- **For PredPreyGrass.** No port and no further step is proposed by this test, whatever the verdict. The limit is set
  by hand and applies to every newcomer alike: no predator decides it, pays for it or can cheat it, so entry check 9
  (refusing pays the refuser) stays missing. A pass would say that in this model a limit on newcomers by number alone
  can protect helping when hunting is local. Whether predators could come to keep such a limit themselves is a
  different question, and a design for it would be a new line that needs the user and the entry checks. The earlier
  trial with camps that refuse by fuel seen ([`../camp_fire_gate`](../camp_fire_gate/README.md)) was stopped.

No framework level is claimed from this test, whatever the outcome.

## Forecast (before any registered data; subjective)

| Event | Chance |
| --- | --- |
| The reference holds (range 3, limit 14) | 95% |
| Test W (both starts) | 82% |
| Test L at range 1: the four checks hold at limit 7 | 82% |
| Test L at range 1: fuel higher at limit 7 than at 14 (both starts) | 85% |
| Test L at range 1 | 75% |
| Test L at range 0: the four checks hold at limit 7 | 57% |
| Test L at range 0: fuel higher at limit 7 than at 14 (both starts) | 85% |
| Test L at range 0 | 55% |
| **PASSED** | **35%** |
| No verdict (the reference fails) | 5% |
| Second test, kept out less often than at range 3: shown at range 1 | 40% |
| Second test: shown at range 0 | 80% |
| With limit 14, the four checks again do not hold at range 1 | 80% |
| With limit 14, the four checks again do not hold at range 0 | 99% |
| With limit 10, the four checks hold at range 1 | 50% |
| With limit 10, the four checks hold at range 0 | 30% |
| Without a limit, the own world misses check 1 or 2 at range 3 | 78% |
| Without a limit, own-world fuel below 0.15 on average at every range | 75% |
| No run dies out | 85% |

These are judgements. They lean on the following check: with the limit of 14 and following, fuel was 0.48, 0.35 and
0.006 at ranges 3, 1 and 0, and without following 0.55, 0.55 and 0.51. A limit of 7 should end up between the two,
nearer to "without following" the fewer camps are below 7. Camps held about 10 members on average at ranges 3 and 1
and 7 to 9 at range 0, so at range 0 a limit of 7 leaves more camps open; that and the narrow random-fire control
there are why range 0 is the weakest point. Test W leans on the screen's first trial, which differs from this arm
(no limit on births either, other costs), which is why it is not higher. The chance for PASSED is the joint chance of
all four required events (the reference, test W, test L at range 1 and at range 0): their product is about 32%, and
35% allows for their going together.

## Stops

- **No interim check and no first look.** The whole batch takes about 16 minutes, so there is nothing to stop halfway.
  This departs from the default of an interim check with a kill rule (PredPreyGrass CLAUDE.md section 3, point 6).
- **Order:** the tests, the runs, the verdict, started with the launcher [`run_all.sh`](run_all.sh). The launcher is
  what runs the tests first; a stage itself checks the hash, the order of the stages and the one-run rule.
- **One run only.** A stage refuses to start if the code is not the registered code (one hash over the screen's world
  file, this folder's world file, the runner and the launcher, kept in `registered_hash.txt`), before the earlier
  stage is complete, or if it was started before, also after an interruption. The marker of a started stage can be
  made by one process only and is never removed; a stage's output files are made the same way, so none can be written
  twice.
- **Hard stop:** one attempt. No other limits, costs, ranges, looking ranges, bars, seeds, lengths or mutation rates.
  Whatever the verdict, a further step needs the user's approval.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

The level test's table stands ([`../camp_fire_level_test/PREREG.md`](../camp_fire_level_test/PREREG.md)). What this
test adds or leaves open:

| | Check | Here |
| --- | --- | --- |
| 4 | The protection can act many times per life | the limit acts at every look at a warmer camp; the moves made, the looks turned away and the share of warmer camps closed at the rows are reported |
| 6 | The first screen has evolving traits and every part of the protection | fuel and following evolve in every arm but one; the limit itself does **not** evolve: it is set by hand at four values |
| 7 | Protection that has run down can recover | not tested: the limit cannot run down, because nobody keeps it |
| 8 | The control loses cooperation, also with newborns next to the parent | both controls are run at every range and limit; random fire places newborns as the own world does |
| 9 | Refusing pays the refuser | **missing**, as before: nobody refuses; a camp is closed by its number alone |
| 10 | The cost of helping changes the number of births | **unknown**, as before |
| 11 | Helping can spread while rare | route a (like next to like): the relatedness of camp-mates is reported per arm and limit |

## Seen before registering (disclosed)

- **The screen, the gate trial's write-up, the level test, the hunting range step and the following check**, all of
  it. From the following check in particular: the fuel values in the forecast's note; the own world's camp-mates with
  and without following (10.9 and 10.7 at range 3, 10.4 and 10.4 at range 1, 7.5 and 9.4 at range 0); the random fire
  without following at range 0, lost in 19 and 20 of 20 runs. The tests, bars, limits and forecast above were written
  knowing this. The registered runs here use new seeds.
- **The screen's first trial** ([`../camp_fire_screen/README.md`](../camp_fire_screen/README.md)): without any limit,
  followers gathered in camps of about 130 to 240 and fuel ended at 0.02 to 0.10; the 14 places were the repair.
- **No pilot of the new setting.** No run at full length, or at any length whose numbers were read, was made with a
  limit other than 14.
- **Dry runs of the code** inside the tests: both stages on a tiny scale (2 runs per range, arm and start, of 2,000
  steps), with their own seeds (9,300,000 and up); their numbers were not read. The tests of the world run short
  worlds (3,000 to 20,000 steps, seeds 11 to 14, cost 1.9) with limits of none, 14, 10, 7 and 0 and read only what
  they assert: that rows equal the hunting range step's at limit 14, that a limit changes a run only where predators
  follow, that nobody moves at limit 0 (every look at a warmer camp is turned away) and predators do move at limit 14,
  that no camp exceeds 14 with a limit of 14 or less, and that without a limit camps do exceed it and no look is
  turned away. The counting of warmer and open camps is checked against a count
  by hand on made-up camps, not on a run.
- The stage that runs simulations first runs 1,000 steps of an evolving world with seed 0, to compile the code.

## What it cannot show

- A framework level at any range or limit: no named invaders against neutral markers here.
- Whether predators could come to keep a limit themselves: it is set by hand, costs nothing and cannot be cheated.
- Which newcomers matter. The limit is by number alone; it does not tell a helper from a non-helper, or kin from
  others.
- Why a limit works where it does: fewer newcomers may also change how related camp-mates are and how many eat from
  the camp's ground when hunting is local. The reported measures describe the arms; they do not separate these.
- That the limit of 14 does less with local hunting *because* camps do not fill: the second test compares hunting
  ranges, which differ in more than that.
- Anything about a limit between the four values, or one that changes with the camp's warmth or its food.
- That kinship is the cause where helping holds: random birth also changes who competes with whom, and random fire
  also changes where and how evenly the warmth falls.
- Anything beyond this cost, this size of world, this looking range and this run length.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.
- The reported r_c at range 3 slightly undercounts the shared grounds of camps exactly six apart (as registered in the
  hunting range step); the runs and the tests do not use it.

## Run (repo root)

    ecological_models/camp_fire_join_limit/run_all.sh        # the tests, then both stages

Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2. Output in `data/` (`evolve.jsonl`, one summary and one
`.started` marker per stage, `judge.json` with the verdict, `run.log`). Numbers without a value are written as `null`.

## Review before the run (Codex, gpt-6.3-astra, medium, 2026-12-31)

The review found the decision logic coded as registered: one change in what happens in the world (the limit on joining
in place of the 14 places where a predator moves), counting that draws no random number and changes no state, the
seeds (1,560, distinct, in their own block), the four checks, the comparisons, the reference, tests W and L, INVALID
before any other verdict, the second test outside the verdict, and no way for a reported measure without a value to
change the verdict. It judged the design sound for the question of what a limit set from outside does in this model,
test L informative also if almost no moving is left (with the limit on what it adds that is stated above), and the side
effect of the arm without a limit disclosed. Its findings, all handled before registration:

1. **The largest camp was read at the rows only**, so a camp could have been larger in between. The world now keeps
   the most members any camp had since the last row, updated at every birth and every move.
2. **A pass was read as "the limit decides the outcome in both directions".** Test W asks for lower fuel, not for lost
   helping, and test L does not ask that the limit of 14 fails in this batch. The reading of a pass was narrowed to
   what the tests ask.
3. **The entry checks spoke of looks turned away, which were not counted.** They are counted now, inside the existing
   branch for moving, and the share turned away is reported. The share kept out is described as what it is: chances
   at the moments of the rows, not looks.
4. **Reported means per arm took in runs that died out.** They are now over the runs that lasted, as the comparisons
   are.
5. Two sentences on the mechanism were worded too strongly (a share that drops by 0.10 need not mean open camps;
   fewer newcomers need not mean more related camp-mates). Reworded.
6. **The integrity checks could miss a missing value.** A run's rows are now counted on every needed column; a run
   died out if and only if it has fewer than all rows; the check on runs without following also covers looks turned
   away.
7. The note under the forecast now says that 35% is the joint chance of the four required events.

## Second review, of the fixes (Codex, gpt-6.3-astra, medium, 2026-12-31)

Limited to the changed parts. It confirmed that the rewritten branch for moving leaves the run as it was apart from
the limit, that the two new counters change no state and draw no random number, and that births and moves are the only
ways a camp grows, so the running maximum is right. Three points remained and were fixed without a further review,
since none touches the verdict logic: a row that is partly filled after a run's last counted row now also fails the
integrity check (one function, tested on made-up rows); the text says that every row weighs the same in the share
turned away; and the two further statements after a pass are worded as bars met and missed, not as "needs" or "brings
back". After the second review the code changed only in that integrity function.
