# Camp fire, a limit on joining a camp: results

## The registered test (2026-12-31): NOT PASSED

**Verdict: a tighter limit on joining a camp gave the screen's four checks with hunting on 9 grounds, and not with
hunting on the own ground only, where helping was lost at every limit.** With wide hunting (49 grounds) fuel was lower
when camps took every newcomer, as registered, but helping still met the checks there. The reading that was tested,
"a full camp is what keeps followers out, and with local hunting camps do not fill", is not confirmed as a whole. Hard
stop: one attempt, no retuning.

Registration: [PREREG.md](PREREG.md), code and text at `bed41df`, code hash `63c524bbbd8b3b5a`. Run 2026-12-31,
21:49:24 to 22:06:33 (17 minutes on 30 workers, 8.30 CPU-hours; forecast about 8), one attempt, no deviation. The 76
tests passed first. 1,560 runs; predators died out in none. Command (repo root):
`ecological_models/camp_fire_join_limit/run_all.sh` (Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2). Raw
output: `data/evolve.jsonl`; verdict: `data/judge.json`; log: `data/run.log`.

The hunting range is the number of camps, in each direction, within which a predator's hunting ground is drawn: 49
grounds at range 3, 9 at range 1, only its own at range 0. Following: a predator can move to a warmer camp. **The
limit on joining:** a camp takes a newcomer only while it has fewer members than the limit; "none" means it takes
everyone. Newborns go by the 14 places in every arm. Fuel cost 1.90. A run's fuel is the mean fuel trait over its
second half (0 = no help, 1 = full; mutation alone would give about 0.5). Every count below is out of 20 runs; "20 and
20" gives the two starts (from nobody helping, from everybody helping). Moves are moves to another camp per 1,000
predator-steps; turned away is the share of the looks at a warmer camp that found it closed; both over the second
half of the runs, both starts together.

| Hunting range | Limit on joining | Own world: runs with fuel at least 0.25 | Random fire: runs with fuel at most 0.15 | Random birth, the same | Four checks | Own world: mean fuel | Moves | Turned away |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 (reference) | none | 20 and 20 | 20 and 20 | 20 and 20 | hold | 0.32 | 4.4 | 0 |
| 3 | **14** | 20 and 20 | 20 and 20 | 20 and 20 | **hold** | 0.48 | 2.1 | 0.54 |
| 3 | 10 | 20 and 20 | 20 and 20 | 20 and 20 | hold | 0.55 | 0.23 | 0.91 |
| 3 | 7 | 20 and 20 | 20 and 20 | 20 and 20 | hold | 0.55 | 0.05 | 0.98 |
| 3 | (no following) | | | | | 0.55 | 0 | |
| 1 | none | 0 and 1 | 20 and 20 | 20 and 20 | do not hold | 0.09 | 2.2 | 0 |
| 1 | 14 | 17 and 16 | 20 and 20 | 20 and 20 | do not hold | 0.36 | 2.2 | 0.45 |
| 1 | 10 | 20 and 20 | 20 and 20 | 20 and 20 | hold | 0.54 | 0.31 | 0.90 |
| 1 | **7** | 20 and 20 | 20 and 20 | 20 and 20 | **hold** | 0.54 | 0.07 | 0.97 |
| 1 | (no following) | | | | | 0.55 | 0 | |
| 0 | none | 0 and 0 | 20 and 20 | 20 and 20 | do not hold | 0.006 | 0.55 | 0 |
| 0 | 14 | 0 and 0 | 20 and 20 | 20 and 20 | do not hold | 0.006 | 0.49 | 0.12 |
| 0 | 10 | 0 and 0 | 20 and 20 | 20 and 20 | do not hold | 0.007 | 0.27 | 0.57 |
| 0 | **7** | **0 and 0** | 20 and 20 | 20 and 20 | **do not hold** | 0.015 | 0.14 | 0.85 |
| 0 | (no following) | | | | | 0.52 | 0 | |

**Against each registered criterion.**

| Registered test | Result | Numbers (from nobody helping; from everybody helping) |
| --- | --- | --- |
| Reference: the four checks hold at range 3 with the limit of 14 | **holds** | 20 and 20 kept; both controls lost in 20 and 20 |
| Test W: at range 3 fuel is lower without a limit than with 14 | **holds** | 0.327 against 0.475 (0.148 lower); 0.321 against 0.478 (0.157 lower); p 3.4e-8 each |
| Test L at range 1, the four checks hold at limit 7 | **holds** | 20 and 20 kept; both controls lost in 20 and 20 |
| Test L at range 1, fuel higher at limit 7 than at 14 | **holds** | 0.545 against 0.361 (0.184 higher); 0.544 against 0.355 (0.189 higher); p 3.4e-8 each |
| Test L at range 0, the four checks hold at limit 7 | **fails** | 0 and 0 kept (18 needed); both controls lost in 20 and 20 |
| Test L at range 0, fuel higher at limit 7 than at 14 (by at least 0.10) | **fails** | 0.015 against 0.007 (0.008 higher, 0.10 needed); 0.015 against 0.006 (0.009 higher); p 3.4e-8 each |
| **Verdict** | **NOT PASSED** | the reference and test W hold, test L holds at range 1 and fails at range 0 |
| Second test, outside the verdict: without following, a smaller share of the warmer camps is closed than at range 3 | range 1: **not shown**; range 0: **shown** | range 1: 0.333 against 0.364 (0.03 lower, 0.10 needed; p 9.0e-7) and 0.330 against 0.364 (p 1.3e-7); range 0: 0.166 against 0.364 (0.20 lower) from each start, p 3.4e-8 |

p 3.4e-8 is the smallest value the test can give with 20 runs against 20: every run on one side is below every run on
the other.

**By the registered reading.**

- **The verdict is read from the part that failed.** With hunting on the own ground a limit of 7 did not bring helping
  back: no run met the bar of 0.25. Fuel was higher with 7 than with 14 from both starts, in every run, but by 0.008
  and 0.009, far below the registered 0.10. Fuel was at most 0.022 in all 40 runs with the limit of 7 and below 0.010
  with the limits of 14 and 10 and without one, against 0.49 to 0.55 in the 40 runs without following. The limit of 7
  turned away 85% of the looks at a warmer camp there, and helping was lost all the same.
- **Test W.** No run died out, so by the registered reading the lower fuel without a limit is an effect of that one
  setting in this model. The arm without a limit also changes where newborns of over-full camps start; the two are not
  separated. The registered further statement ("helping met the registered checks with the limit of 14 and missed
  check 1 or 2 without a limit") is **not made**: without a limit helping also met the checks at range 3, in 20 and
  20 runs (the lowest run had fuel 0.255, the bar is 0.25).
- **Test L at range 1.** The higher fuel with the limit of 7 is an effect of the setting in this model (no run died
  out), and the registered further statement is made: at this local range helping met the registered checks with the
  limit of 7 and missed checks 1 and 2 with the limit of 14 (17 and 16 of 20 runs, 18 needed). The limit registered
  for this reading applies: with the limit of 7 almost no moving was left (0.07 moves per 1,000 predator-steps, 97% of
  the looks at a warmer camp turned away), so at this range test L says little more than the following check did.
  The reported limit of 10 adds a little: 90% turned away, 0.31 moves per 1,000 predator-steps, and the four checks
  held in 20 and 20 runs.
- **The second test.** With 9 grounds the share of the warmer camps that the limit of 14 would close was 0.33,
  against 0.36 with 49 grounds (in the world without following): lower in the test, but by 0.03, where 0.10 was
  registered. So the reading "with 9 grounds the limit of 14 closes fewer of the warmer camps" is not supported by
  this measure. With the own ground only the share was 0.17, which is consistent with that reading there. There,
  however, tightening the limit to 7 did not bring helping back. These tests do not show why.
- **For PredPreyGrass.** No port and no further step is proposed. With 9 hunting grounds the two limits that met all
  four checks turned away 90% and 97% of the looks at a warmer camp. With hunting on the own ground only, the setting
  nearest to predators in PredPreyGrass that eat where they walk, none of the tested limits met the checks. With wide
  hunting the checks held even without a limit.

No framework level is claimed.

## What else the runs show (none of it contributes to the verdict)

The tables in this file are a selection. `data/judge.json` holds, per hunting range, the four checks at every limit,
the mean fuel per arm and start, the runs that died out per arm and start, and every reported measure for all
thirteen arms, the controls included; `data/evolve.jsonl` holds every run with its fuel, following and moves over
time and its largest camp. Between the two starts the own world's mean fuel differed by at most 0.006 in any arm, so
the tables give both starts together.

**Reported comparisons of the own world's fuel** (the registered rule: p below 0.01 and at least 0.10 apart, from each
start):

| Hunting range | None below 14 | 14 below 10 | 14 below 7 |
| --- | --- | --- | --- |
| 3 | shown (test W) | not shown (0.07 apart) | not shown (0.07 apart) |
| 1 | shown (0.27 and 0.26 apart) | shown (0.17 and 0.18 apart) | shown (test L) |
| 0 | not shown (under 0.001 apart) | not shown (0.001 apart) | not shown (test L) |

**The own world per limit**, both starts together, second half of the runs. Following: the evolved mean of the trait.
Kept out: of the warmer camps in sight at the moments of the rows, the share at or above the limit (chances, not
looks). Closed: the share of all camps at or above the limit. Largest: the most members any camp had between two
rows, averaged over the rows. Room: n (r - r_c) / (1 - r_c) from the means.

| Hunting range | Limit | Fuel | Following | Never help | Kept out | Closed | Largest | Camp-mates | r | r_c | Room | Sorting | Predators |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | none | 0.32 | 0.92 | 0.08 | 0 | 0 | 36.0 | 12.0 | 0.05 | 0.003 | 0.5 | 1.1 | 1,373 |
| 3 | 14 | 0.48 | 0.83 | 0.01 | 0.54 | 0.32 | 14 | 10.9 | 0.09 | 0.005 | 0.9 | 1.5 | 1,452 |
| 3 | 10 | 0.55 | 0.57 | 0.003 | 0.91 | 0.67 | 14 | 10.7 | 0.18 | 0.008 | 1.9 | 2.5 | 1,474 |
| 3 | 7 | 0.55 | 0.48 | 0.003 | 0.98 | 0.81 | 14 | 10.7 | 0.19 | 0.008 | 2.0 | 2.6 | 1,477 |
| 3 | no following | 0.55 | 0 | 0.003 | 0.36 | 0.25 | 14 | 10.7 | 0.19 | 0.008 | 2.0 | 2.6 | 1,474 |
| 1 | none | 0.09 | 0.52 | 0.70 | 0 | 0 | 22.9 | 9.6 | 0.20 | 0.05 | 1.6 | 1.6 | 1,190 |
| 1 | 14 | 0.36 | 0.75 | 0.11 | 0.44 | 0.24 | 14 | 10.4 | 0.12 | 0.03 | 1.0 | 1.7 | 1,355 |
| 1 | 10 | 0.54 | 0.64 | 0.004 | 0.90 | 0.65 | 14 | 10.5 | 0.20 | 0.05 | 1.7 | 2.7 | 1,455 |
| 1 | 7 | 0.54 | 0.52 | 0.003 | 0.97 | 0.81 | 14 | 10.5 | 0.22 | 0.05 | 1.9 | 2.9 | 1,461 |
| 1 | no following | 0.55 | 0 | 0.003 | 0.33 | 0.22 | 14 | 10.5 | 0.22 | 0.05 | 1.9 | 2.9 | 1,462 |
| 0 | none | 0.006 | 0.65 | 0.98 | 0 | 0 | 19.3 | 7.5 | 0.57 | 0.57 | 0 | 0.9 | 997 |
| 0 | 14 | 0.006 | 0.65 | 0.98 | 0.12 | 0.02 | 14 | 7.5 | 0.58 | 0.58 | 0 | 1.0 | 1,000 |
| 0 | 10 | 0.007 | 0.69 | 0.98 | 0.56 | 0.23 | 14 | 7.5 | 0.60 | 0.60 | 0 | 1.5 | 1,010 |
| 0 | 7 | 0.015 | 0.70 | 0.96 | 0.85 | 0.59 | 14 | 7.5 | 0.62 | 0.62 | 0 | 2.7 | 1,023 |
| 0 | no following | 0.52 | 0 | 0.01 | 0.17 | 0.10 | 14 | 9.5 | 0.42 | 0.42 | 0 | 5.0 | 1,322 |

- **With wide hunting helping did not need the limit on joining to meet the checks.** Without a limit camps grew to
  36 members at their largest on average (48 at most in any run), fuel ended near 0.32 from both starts, and all 40
  runs had a mean fuel over the second half of at least 0.25 (the lowest 0.255). The screen's first trial, without
  any limit, had camps of about 130 to 240 and fuel of 0.02 to 0.10; there births had no limit either and the costs
  were other ones. Here mean fuel was 0.32, 0.48, 0.55 and 0.55 at none, 14, 10 and 7: the limit of 14 gave more fuel
  than no limit (test W), and both met all four checks.
- **With 9 grounds the outcome followed the limit step by step:** fuel 0.09, 0.36, 0.54 and 0.54, and the own world
  met the bar in 0 and 1, 17 and 16, 20 and 20, and 20 and 20 runs. With the limit of 14 the lowest run had fuel 0.11
  and the highest 0.47.
- **No tested limit brought helping back on the own ground:** fuel 0.006, 0.006, 0.007 and 0.015, and 96 to 98% of
  the predators never help. In the runs from everybody helping, fuel fell in much the same way with the limit of 7 as
  with the limit of 14: 0.70 at step 5,000, 0.25 at step 10,000 and 0.02 at step 20,000 (limit of 14: 0.68, 0.25,
  0.03; without following: 0.73, 0.52, 0.47). Between steps 5,000 and 10,000, while mean fuel with the limit of 7 fell
  from 0.70 to 0.25, the predators made 0.19 moves per 1,000 predator-steps. Over 5,000 steps that rate comes to
  about one move per predator present (a rate, not a count of how many different predators moved).
- **How much moving went together with helping differed by hunting range.** With 49 grounds helping met the checks at
  4.4 moves per 1,000 predator-steps (no limit). With 9 grounds it was lost at 2.2 (no limit), unreliable at 2.2
  (limit of 14) and kept at 0.31 (limit of 10). With the own ground it was lost at 0.14 (limit of 7). This is a
  description and not a comparison of settings: these are rates over the second half of the runs, measured alongside
  the outcome, and how many camps were warmer differed a lot between the arms (7 to 10% of the camps in sight at
  range 0 with following, against 33 to 44% in every other arm).
- **The measured room alone does not tell where helping holds.** With the limit of 14 the room was 0.9 at range 3 and
  1.0 at range 1, the share of looks turned away 0.54 and 0.45, and the moves 2.1 and 2.2; yet fuel was 0.48 against
  0.36 and the checks held at range 3 only. At range 0 the room is 0 in every arm, also without following, where helping
  held: there the competitors for prey are the camp-mates. One possible reading, not tested, and the same that the
  following check left open: on the own ground helping does not pay inside the camp and stays only because camps with
  more fuel do better as camps (more members on the same ground; newborns sent out were not measured); a small flow
  of newcomers into the warmer camps that are still open could be enough to undo that.
- **Both controls lost helping in every run at every limit and range:** the highest fuel in any run was 0.104 with a
  random fire and 0.141 with random birth (bar 0.15).
- **Following evolved in every arm that allowed it** (mean trait 0.48 to 0.92 in the own world), also where 97 to
  98% of the looks at a warmer camp were turned away.
- **Integrity.** All 1,560 runs had their 40 rows; in the 120 runs without following nobody followed, moved or was
  turned away; with a limit of 14, 10 or 7 and without following no camp ever had more than 14 members.

## Prediction against outcome

| Prediction (registered) | Chance | Outcome |
| --- | --- | --- |
| The reference holds (range 3, limit 14) | 95% | yes |
| Test W (both starts) | 82% | yes |
| Test L at range 1: the four checks hold at limit 7 | 82% | yes |
| Test L at range 1: fuel higher at limit 7 than at 14 | 85% | yes |
| Test L at range 1 | 75% | yes |
| Test L at range 0: the four checks hold at limit 7 | 57% | **no** (0 and 0 of 20) |
| Test L at range 0: the registered comparison of fuel is met (higher at limit 7 than at 14) | 85% | **no** (0.015 against 0.006 to 0.007: higher by under 0.01, 0.10 needed) |
| Test L at range 0 | 55% | **no** |
| **PASSED** | **35%** | **no: NOT PASSED** |
| No verdict (the reference fails) | 5% | no |
| Second test: shown at range 1 | 40% | not shown |
| Second test: shown at range 0 | 80% | shown |
| With limit 14, the four checks again do not hold at range 1 | 80% | yes (17 and 16 of 20) |
| With limit 14, the four checks again do not hold at range 0 | 99% | yes |
| With limit 10, the four checks hold at range 1 | 50% | yes |
| With limit 10, the four checks hold at range 0 | 30% | no |
| Without a limit, the own world misses check 1 or 2 at range 3 | 78% | **no** (20 and 20 of 20) |
| Without a limit, own-world fuel below 0.15 on average at every range | 75% | **no** (0.32 at range 3) |
| No run dies out | 85% | yes |
| If PASSED: a design worth proposing for PredPreyGrass | about 10% | does not apply |

The registered chance of PASSED was 35% (the proposal before it had given the same number); the test did not pass.
Five forecasts came out on their less likely side, and they cluster around two
surprises, so they are not five separate pieces of evidence. On the own ground the limit of 7 missed both parts of
test L, the comparison of fuel given 85% included. With wide hunting helping met the checks even without a limit,
against the 78% given to its missing check 1 or 2. Both surprises point the same way: the forecast gave too much
weight to what a limit by number does.

## What it does not show

- A framework level at any range or limit: no named invaders against neutral markers were run here.
- Why helping is lost on the own ground at every limit. The reading above (helping there is carried by differences
  between camps, which a few newcomers undo) is a possibility; no arm separates it from others, such as newcomers
  eating the host camp's prey.
- Why the limit of 14 does less with 9 grounds than with 49: the share of looks turned away, the moves and the room
  were about the same in the two.
- That no limit could work on the own ground: only limits by number were tried, down to 7. A limit that looks at what
  a newcomer brings is a different rule; the one trial of that kind ([`../camp_fire_gate`](../camp_fire_gate/README.md),
  with wide hunting) was stopped.
- Whether predators could come to keep a limit themselves: it is set by hand, costs nothing and cannot be cheated.
- The size of the true differences: the second bar of a comparison is about the observed means (registration).
- That kinship is the cause where helping holds: random birth also changes who competes with whom, and random fire
  also changes where and how evenly the warmth falls.
- Anything beyond this cost, this size of world, this looking range and this run length.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.
- The reported r_c at range 3 slightly undercounts the shared grounds of camps exactly six apart (registration). It
  is a reported measure only: the runs and the tests do not use it.

**Decision (registered): the test is closed and the camp fire line is at its hard stop again.** No port and no further
step is proposed. Anything more would be a new step and needs the user.

**Review.** Codex (gpt-6.3-astra, medium) reviewed the registration and the code twice before the run (record in
[PREREG.md](PREREG.md)). After the run every count behind the verdict, every comparison (fuel and the share kept out)
and every mean fuel of the own world were recomputed from the raw runs with separate code and agreed with
`data/judge.json`. Codex (gpt-6.3-astra, medium) then checked this write-up against the registration and that
recount. It confirmed the verdict, every row of the table of registered criteria, both tables of measures, the
integrity counts and the table of predictions, and found the causal sentences for test W and for test L at range 1
within the registered reading. Fixed after it: the paragraph for PredPreyGrass had said that a limit protected helping
"only when it turned away about nine looks in ten", which the wide-hunting arms contradict; the second test had been
read as showing what does not decide the outcome on the own ground, where it only shows that a tighter limit was not
enough; the failed comparison at range 0 now says that fuel was higher, by far too little; the note under the
predictions no longer credits the forecast with an expectation it had not registered; four rounded numbers; and
several descriptive sentences that could be read as more than descriptions. A second look at the changed passages
(Codex, gpt-reserve, medium) found them resolved but for one sentence under the predictions, which was reworded.
