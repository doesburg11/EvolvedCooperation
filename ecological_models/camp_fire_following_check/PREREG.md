# Camp fire, what following does when hunting is local: pre-registration

**Status: REGISTERED 2026-12-31, after the Codex reviews below and before any registered run.** Registered code:
hash `54b82487c4110754` (in [`registered_hash.txt`](registered_hash.txt); a stage refuses any other code). Approved by
the user on 2026-12-31 ("do the following check in the camp fire model"). Reopens the camp fire line (at its hard stop since the hunting range step of 2026-12-31) for this one check
(PredPreyGrass CLAUDE.md section 3, point 8). One attempt, hard stop after it.

**Duration and chance first.** About 4 CPU-hours, about 10 minutes on 30 workers. Chance that the check is **PASSED**
(on 9 hunting grounds and on the own ground, the screen's four checks hold when nobody can follow, and fuel is lower
when predators can): **about 70%**. Chance that a pass moves the project's target (level 1 among predators in
PredPreyGrass: helping that starts rare arises and lasts while defectors keep arising): about 1%. Predators in
PredPreyGrass move freely, so a world in which nobody can move to a warmer camp is not a design for it. The check is
for the other half of the project's question: to explain why helping failed with hunting close to home.

The proposal gave about 60% for the four checks without following on 9 grounds. It is higher here for two reasons seen
since (both disclosed below): in the hunting range step the reported arm without following had little spread (fuel
0.50 to 0.57 in all 60 runs at ranges 3, 1 and 0), and the pilot of the one arm never run before lost helping in 12 of
12 runs. The verdict asks more than the proposal did (two ranges, and a comparison), which is why it is not higher.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma among predators in PredPreyGrass. This check
  gives no level. It serves the second half of the question every experiment is judged by: "does this help cooperation
  among predators emerge, or explain why it does not?"
- **How:** in the hunting range step ([`../camp_fire_hunting_range/RESULTS.md`](../camp_fire_hunting_range/RESULTS.md))
  helping was lost on the own ground and unreliable on 9 grounds, while two reported arms without following kept it at
  every range. That contrast was not registered as a test, had 10 runs per start, and had no random-fire control
  without following. This check runs it as a registered comparison: the same batch and code, and between the compared
  arms only one switch differs, whether the trait for following can evolve from 0.
- **Where:** `EvolvedCooperation/ecological_models/camp_fire_following_check` (this folder), cloned from
  `EvolvedCooperation/ecological_models/camp_fire_hunting_range` (its world, used unchanged, its runner and its checks).

## World and the one switch

The world of the hunting range step ([`../camp_fire_hunting_range/world.py`](../camp_fire_hunting_range/world.py)),
imported and not changed: 144 camps of at most 14 places, living prey on a ground per camp, PredPreyGrass upkeep, birth
threshold and child energy; a full fire saves 30% of upkeep. One newborn in ten draws its camp from the nine made up of
its mother's camp and the eight around it; a newborn that finds its camp full goes to one with room near by. A
predator hunts on a ground drawn at random within `hunt` camps of its own: 49 grounds at hunting range 3, 9 at range 1,
only its own at range 0.

**Following in this world.** Every predator has a trait `move` between 0 and 1. Each step, with chance 1/75 times its
`move`, it looks at one camp drawn among the 49 within 3 camps of its own (the looking range is 3 at every hunting
range, as in the hunting range step). It moves there if it would be warmer there than at home and that camp has a free
place. `move` is 0 for everybody at the start and mutates at birth as fuel does (1% per birth: half the time a new
value drawn evenly between 0 and 1, half the time a step of 0.1 up or down).

**The switch: no following.** `move` stays 0 for everybody: it does not mutate, so no predator ever changes camp after
its birth. Nothing else differs. The switch takes away two things at once, the moving between camps and the choice of
warmer camps; this check does not separate them.

**One cost: 1.4 x 1.5^(3/4) = 1.8976** times the warmth a helper gives itself, written 1.90 below: the cost of the
level test and of the hunting range step.

**Hunting ranges: 3, 1 and 0.** Range 3 is the reference (the screen's and the level test's world). Ranges 1 and 0 are
the tested ones, called local below. Range 2 is not run: there the checks held with following.

## Runs

**Evolving runs** (the screen's): 200,000 steps, fuel mutates, nobody follows at the start. Starts: nobody helps
(fuel 0) and everybody helps fully (fuel 1). One row per 5,000 steps holds the mean fuel trait of the predators alive
at that step. **A run's fuel** is the mean of the 20 rows from step 105,000 to step 200,000.

Three worlds, each with following and without: six arms, 20 runs per hunting range, arm and start.

| World | What it is |
| --- | --- |
| **own** | the fire warms the helper's camp; newborns start in the mother's camp, but for the one in ten above |
| **random fire** | a helper keeps its own warmth; the warmth it would give its camp goes to a random camp each step. One time in 144 that is its own camp, which then gets it on top of the helper's own warmth, up to the ceiling |
| **random birth** | newborns start in a random camp |

Seed: 2,700,000 + 10,000 x place of the range (3, 1, 0 are places 0 to 2) + 1,000 x place of the arm (own, random
fire, random birth with following are 0 to 2; the same three without following are 3 to 5) + 100 x start + run (runs
count from 0). 720 runs.

**Runs with fixed types** (the screen's): 20,000 steps, nobody follows, no mutation, one row per 1,000 steps, measures
over rows 6 to 20. Per range 10 runs each with nobody helping, with everybody helping at fuel 0.5, and mixed (4 of 7
founders help at 0.5, newborns in a random camp). Seed: 2,800,000 + 10,000 x place of the range + 1,000 x kind
(0 nobody, 1 everybody, 2 mixed) + run. 90 runs. They are reported only.

The verdict stage first checks that the runs on file are exactly these 810, each once and with its own seed. A run
that did not die out must have a value in every row, and an evolving one its fuel. In every run without following (the
three arms without it and all runs with fixed types) the mean of `move` must be 0 in every row that has a value; a run
that died out stops filling rows, and only one with no row at all may lack the value. If any of this fails, the stage
stops without a verdict.

## The screen's four checks (bars as before; 18 of 20 runs is the screen's share of 9 in 10)

**Died out:** the number of predators fell below two at some step of the run, the last one included. Such a run counts
for no check and is left out of the comparisons below. The comparisons are then between the runs that lasted; if
following changes how many last, the write-up says so and reads the comparison with that in mind. (No run died out in
the hunting range step.)

| | Check | Criterion |
| --- | --- | --- |
| 1 | arises | own world from nobody helping: fuel at least 0.25 in at least 18 of 20 runs |
| 2 | kept | own world from everybody helping: fuel at least 0.25 in at least 18 of 20 runs |
| 3 | lost with a random fire | fuel at most 0.15 in at least 18 of 20 runs, from each start |
| 4 | lost with random birth | fuel at most 0.15 in at least 18 of 20 runs, from each start |

**The checks hold** at a range, with or without following, if all four hold on the three arms of that kind there.

## The registered tests

- **Reference.** At hunting range 3, with following, the four checks hold (as in the screen, the level test and the
  hunting range step).
- **Test A, helping without following.** At a local range, without following, the four checks hold.
- **Test B, following lowers fuel.** At a local range, the own world's fuel is lower with following than without, from
  each start: 20 runs against 20, one-sided Mann-Whitney test (normal approximation with correction for ties and
  continuity, scipy's `mannwhitneyu(..., alternative="less", method="asymptotic")`), **p below 0.01**, and the mean
  fuel **at least 0.10 lower**. Both starts must show it. With fewer than 18 runs left on a side the comparison is not
  made and counts as not shown. The two bars together are a working rule: the test says the runs with following tend
  to be lower, the second bar that the observed means are at least 0.10 apart. It is not a test that the true means
  differ by 0.10.

## Verdict

- **No verdict (INVALID)** if the reference fails. The batch then does not reproduce the screen's four checks at this
  cost by this batch's rule; that alone would not show that the earlier runs were wrong.
- **PASSED** if the reference holds and tests A and B both hold at range 1 and at range 0.
- **NOT PASSED** otherwise.

**A second registered test, outside the verdict: is the drop larger than with wide hunting?** For each local range,
with both starts together (40 runs per arm): the drop in mean fuel that goes with following (own world without
following less own world with following) at that range, less the same drop at range 3. Its standard error adds the
four variances of a mean; the test is one-sided by the normal approximation. **Shown** if p is below 0.01 and the
extra drop is at least 0.10. With every run lasting, taking both starts together leaves the difference between starts
in the spread, which makes the test a little harder to meet; if runs die out unevenly the arms hold unequal shares of
the two starts, and the write-up then says so. With fewer than 36 runs left in an arm, or a standard error of at most
1e-12 (no spread between runs), it is not made and counts as not shown.

**Reported, not part of the verdict:**
- the four checks with following at ranges 1 and 0 (a repeat of the hunting range step with new seeds), and without
  following at range 3;
- per arm, both starts together: mean fuel, the evolved following, the share that never helps, camp-mates, their
  relatedness by ancestry r, the relatedness of competitors r_c, the room n (r - r_c) / (1 - r_c) from those means,
  sorting (camp-mates' fuel per unit of own fuel), warmth, the share below the ceiling and the number of predators;
- from the runs with fixed types, as in the hunting range step: the room and the screen's ratio in a world without
  helpers, and the dilemma mark (helpers fall in at least 9 of 10 mixed runs, and a world of helpers holds more
  predators than one of non-helpers; both also need that no run with nobody or everybody helping died out). In these
  runs nobody follows, so they are the same for both halves of the comparison;
- runs that died out, per arm and start; fuel and following over time in every run.

A reported measure that has no value (a division by zero) is written as missing and does not stop the verdict.

**What each outcome means.**
- **PASSED:** at this cost, world size and run length, with hunting on 9 grounds and on the own ground only, helping
  arises, is kept and is lost in both controls when nobody can follow, and fuel is lower when predators can follow.
  The compared arms differ in the one switch. If no run dies out in either arm (none did in the hunting range
  step), the lower fuel is an effect of that switch in this model. If any run of the compared arms dies out, the
  comparison is between the runs that lasted, and the write-up says that instead. The switch covers the
  moving between camps and the choice of warmer camps together; which of the two does it, and by what route (for
  instance who the camp-mates then are, or whose prey a newcomer eats), is not shown.
- **NOT PASSED:** read from the part that failed, and no more:
  - test A fails at a range: without following the four checks are not shown to hold together there. Check 1 or 2
    missed: helping is not shown to arise or stay reliably when nobody can follow. That is a missed bar of 18 runs in
    20, not a finding that something besides following stands in the way. Check 3 or 4 missed: helping is not shown
    to be reliably lost in that control (the bar for lost is 0.15, the bar for kept 0.25), so the checks cannot tell
    there whether the camp's own fire and kin are what keeps it;
  - test B fails at a range or start: fuel is not shown to be lower with following there. The reading of the hunting
    range step ("the loss with hunting close to home went with following") is then not confirmed for that range;
  - runs that died out are named, because a count can also be missed through them.
- **The second test** says whether following lowers fuel more with local hunting than with wide hunting. If it is not
  shown, the write-up does not say that following matters more when hunting is local.
- **For PredPreyGrass.** No port and no further step is proposed by this check, whatever the verdict. A pass says
  that following lowers fuel with local hunting; it does not by itself say that helping fails with following. That is
  read from checks 1 and 2 with following at ranges 1 and 0 (does the own world still get and keep helping), which
  are reported; a miss of check 3 or 4 there would say nothing about it. Only if check 1 or 2 is again missed with
  following would a pass count against the route through camps as it stands: predators in PredPreyGrass eat where
  they walk and can move. Even then the two are not the same thing: following here is rare (at most one look per 75 steps), goes
  only to a warmer camp and only where a place is free, while movement in PredPreyGrass is free and learned. A pass
  would also not show that some limit on following could not help; that would be a new design and needs the user.

No framework level is claimed from this check, whatever the outcome.

## Forecast (before any registered data; subjective)

| Event | Chance |
| --- | --- |
| The reference holds (range 3, with following) | 95% |
| Test A at range 1 | 92% |
| Test A at range 0 | 85% |
| Test B at range 1 (both starts) | 95% |
| Test B at range 0 (both starts) | 99% |
| **PASSED** | **70%** |
| No verdict (the reference fails) | 5% |
| The drop is larger than at range 3: shown at range 1 | 90% |
| The drop is larger than at range 3: shown at range 0 | 97% |
| With following, the four checks again do not hold at range 1 | 93% |
| With following, the four checks again do not hold at range 0 | 99% |
| Without following, the four checks hold at range 3 | 92% |
| Dilemma mark at every range | 95% |

These are judgements. They lean on the hunting range step, where with following the own arm met the bar in 11 and 17
of 20 runs at range 1 and in none at range 0, and where fuel without following was 0.50 to 0.57 in every run. The
weakest point by the pilot is check 3 at range 0: with a random fire and nobody following, fuel was 0.09 to 0.12 in
its four runs, against a bar of 0.15.

## Stops

- **No interim check and no first look.** The whole batch takes about 10 minutes, so there is nothing to stop halfway.
  This departs from the default of an interim check with a kill rule (PredPreyGrass CLAUDE.md section 3, point 6).
- **Order:** the tests, the runs with fixed types, the evolving runs, the verdict, started with the launcher
  [`run_all.sh`](run_all.sh). The launcher is what runs the tests first; a stage itself checks the hash, the order of
  the stages and the one-run rule.
- **One run only.** A stage refuses to start if the code is not the registered code (one hash over both world files,
  the runner and the launcher, kept in `registered_hash.txt`), before the earlier stages are complete, or if it was
  started before, also after an interruption. The marker of a started stage can be made by one process only and is
  never removed; a stage's output files are made the same way, so none can be written twice.
- **Hard stop:** one attempt. No other costs, ranges, looking ranges, bars, seeds, lengths or mutation rates. Whatever
  the verdict, a further step needs the user's approval.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

The level test's table stands ([`../camp_fire_level_test/PREREG.md`](../camp_fire_level_test/PREREG.md)). What this
check adds or leaves open:

| | Check | Here |
| --- | --- | --- |
| 6 | The first screen has evolving traits and every part of the protection | fuel evolves in every arm; following evolves in half of them and is switched off in the other half, which is the comparison |
| 8 | The control loses cooperation, also with newborns next to the parent | both controls are run at every range, with and without following; random fire places newborns as the own world does |
| 9 | Refusing pays the refuser | **missing**, as before: nobody can refuse, and a camp cannot keep a newcomer out except by being full |
| 10 | The cost of helping changes the number of births | **unknown**, as before |
| 11 | Helping can spread while rare | route a (like next to like): the relatedness of camp-mates is reported per arm, with and without following |

## Seen before registering (disclosed)

- **The screen, the level test and the hunting range step**, all of it. From the hunting range step in particular:
  with following the own arm met the bar in 20 and 20 of 20 runs at range 3, 11 and 17 at range 1, 0 and 0 at range
  0; both controls with following lost helping in every run; the two reported arms without following (10 runs per
  start) gave fuel 0.50 to 0.57 in the own world and at most 0.07 with random birth. The tests, bars and forecast
  above were written knowing this. The registered runs here use new seeds.
- **The screen's first trial** ([`../camp_fire_screen/README.md`](../camp_fire_screen/README.md)): without a limit on
  places, followers gathered in camps of 130 to 240 and helping wore down; the 14 places were the repair. One reading
  of the hunting range step, not tested here: with local hunting a camp's own ground feeds fewer than 14, so camps do
  not fill and the limit no longer keeps newcomers out.
- **The pilot** ([`pilot.py`](pilot.py), `data/pilot.json`; seeds 950,000 and up): the one arm of this check that was
  never run before, a random fire with nobody following, 2 runs per range and start at full length. Fuel was 0.05 to
  0.07 at ranges 3 and 1 and 0.09 to 0.12 at range 0; no run died out. The decision to register the check as it is
  leaned on this: had helping stayed in this arm at range 1 or 0, a pass would have been unlikely and the check would
  not have been registered unchanged.
- **Dry runs of the code** inside the tests: every stage on a tiny scale (2 runs per range, arm and start, of 2,000
  steps; 2 runs per range and kind with fixed types, of 7,000 steps), with their own seeds (9,500,000 and up). Their
  numbers were not read. One more test runs two worlds of 6,000 steps (seed 21, hunting range 1, from everybody
  helping), one with following and one without, and reads only whether `move` stayed 0 or rose above it.
- The two stages that run simulations and the pilot each first run 1,000 steps of an evolving world with seed 0, to
  compile the code.

## What it cannot show

- A framework level at any range: no named invaders against neutral markers here.
- Which part of following matters (moving between camps, or choosing warmer ones), or by what route: more mixed
  camps, newcomers that eat the host camp's prey, or camps that no longer fill. The reported measures describe the
  arms; they do not separate these.
- That helping would hold with local hunting under a milder limit on following (a cost of moving, a waiting time, a
  camp that can refuse): only all or nothing is compared.
- That kinship is the cause where helping holds: random birth also changes who competes with whom, and random fire
  also changes where and how evenly the warmth falls.
- Anything beyond this cost, this size of world, this looking range and this run length.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.
- The reported r_c at range 3 slightly undercounts the shared grounds of camps exactly six apart (as registered in the
  hunting range step); the runs and the tests do not use it.

## Run (repo root)

    ecological_models/camp_fire_following_check/run_all.sh        # the tests, then every stage

Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2. Output in `data/` (`fixed.jsonl`, `evolve.jsonl`, one summary
and one `.started` marker per stage, `judge.json` with the verdict, `run.log`). Numbers without a value are written as
`null`.

## Review before the run (Codex, gpt-6.3-astra, medium, 2026-12-31)

The review found the comparison sound for its question: between the compared arms only the switch differs (in the
world it decides whether a newborn's `move` can mutate; founders start at 0), fuel mutates in both, and the rule for
moving is the same. It found the arms, the seeds (720 and 90, distinct, in their own blocks), the four checks, test B,
the verdict rule and the second test coded as registered, and no reported measure that can change the verdict. Its
findings, all handled before registration:
1. **The check that nobody follows in a run without following was weaker than the text.** It left out the runs with
   fixed types and accepted a missing value in a run that lasted. It now covers every run without following, and a
   run that lasted must have a value in every row.
2. **A pass was read as "helping failed with following".** Test B asks only that fuel is lower. The reading for
   PredPreyGrass now takes that from checks 1 and 2 with following, which are reported, and names how following here
   differs from free movement.
3. **A miss of test A was read as "something besides following stands in the way".** It is now read as a missed bar.
4. Smaller points: the tolerance of the second test is in the text; a short simulation inside the tests is disclosed;
   the pilot's part in the decision to register is worded as that; comparisons are between runs that lasted, and the
   causal reading is kept for the case that none died out; what taking both starts together does; test B is a working
   rule, not a test of a difference of 0.10 in the true means; the launcher, not a stage, runs the tests.
5. Tests made stronger: every run exactly at its bar; a large drop with a p that is not small; the hand count through
   the runner's own function; the second test with four different arms; a failing reference comes first; the switch
   per arm in the dry run; the whole verdict stage from made-up files to the verdict on file.

## Second and third review, of the fixes (Codex, gpt-6.3-astra, medium, 2026-12-31)

Limited to the changed parts. The second review found four findings resolved and no new error in the verdict logic.
Two were partly open and were fixed: a row without a value inside a run that lasted could still pass the check on
following (a run now records how many rows have a value), and a miss of the four checks with following could come
from a control alone (the reading now uses checks 1 and 2 only). It also asked that the causal reading of a pass
depend on the runs lasting. The third review, of those three fixes, found the first and the last resolved and asked
that the causal reading be kept for the case that no run died out in either arm; that wording was adopted. The code
did not change after the third review.
