# Camp fire, hunting closer to home: results

## The registered step (2026-12-31): NOT PASSED

**Verdict: the screen's four checks hold at hunting ranges 3 and 2, and not at range 1.** At range 1 helping did not
reliably arise from nobody helping (11 of 20 runs, 18 needed) and was not reliably kept from everybody helping (17 of
20). Both controls lost helping in every run at every range. Hard stop: one attempt, no retuning.

Registration: [PREREG.md](PREREG.md), code and text at `74c3089`, code hash `fbe989d50268978c`. Run 2026-12-31, 17:14:48
to 17:22:20 (7.5 minutes on 30 workers, 3.50 CPU-hours; forecast about 2), one attempt, no deviation. The 47 tests
passed first. 640 evolving runs and 120 runs with fixed types; predators died out in none. Command (repo root):
`ecological_models/camp_fire_hunting_range/run_all.sh` (Python 3.11.13, numpy 2.3.3, numba 0.68.1). Raw output:
`data/evolve.jsonl`, `data/fixed.jsonl`; verdict: `data/judge.json`; log: `data/run.log`.

The hunting range is the number of camps, in each direction, within which a predator's hunting ground is drawn: 49
grounds at range 3, 25 at range 2, 9 at range 1, only its own at range 0. Nothing else changed; the looking range for a
warmer camp stayed 3. Fuel cost 1.90. A run's fuel is the mean fuel trait over its second half (0 = no help, 1 = full;
mutation alone would give about 0.5).

| Hunting range | Own, from nobody helping: runs with fuel at least 0.25 | Own, from everybody helping | Random fire: runs with fuel at most 0.15, from each start | Random birth, the same | Holds |
| --- | --- | --- | --- | --- | --- |
| 3 (reference) | 20 of 20 | 20 of 20 | 20 and 20 | 20 and 20 | **yes** |
| 2 | 20 of 20 | 20 of 20 | 20 and 20 | 20 and 20 | **yes** |
| 1 | **11 of 20** | **17 of 20** | 20 and 20 | 20 and 20 | **no** |
| 0 (reported) | 0 of 20 | 0 of 20 | 20 and 20 | 20 and 20 | no |

Mean fuel over the runs of an arm; where the means of the two starts round differently, both are given:

| Hunting range | Own | Random fire | Random birth | *Own, no following* | *Random birth, no following* |
| --- | --- | --- | --- | --- | --- |
| 3 | 0.47 | 0.05 | 0.07 | 0.55 | 0.05 to 0.06 |
| 2 | 0.46 to 0.47 | 0.05 | 0.07 | 0.54 | 0.05 |
| 1 | 0.29 from nobody, 0.36 from everybody | 0.05 to 0.06 | 0.04 | 0.54 to 0.55 | 0.05 |
| 0 | 0.006 | 0.06 | 0.02 | 0.52 | 0.04 |

The last two columns were registered as reported, not judged (10 runs per start instead of 20).

**By the registered reading.**
- The reference held, so there is a verdict. Range 2 held as range 3 did.
- At range 1 check 1 and check 2 were both missed: helping did not reliably arise and was not reliably kept. No control
  check was missed and no run died out, so the miss is the own arm's.
- **Registered decision: no further step on the route through camps into PredPreyGrass is proposed.** The route failed
  the screen required of it. That is not a finding that helping cannot hold with hunting close to home: at range 1 the
  mean fuel was 0.29 to 0.36, well above both controls.
- No framework level is claimed. The camp fire's level 1 label stays a result at hunting range 3.

## What else the runs show (none of it contributes to the verdict)

The arms without following, the room, the dilemma mark and the evolved traits were registered as reported measures.
The course of fuel within runs and the comparison of runs with and without following are exploratory.

- **At range 0 the own arm lost helping**, as the paper prediction said (room 0): all 40 runs met the bar for lost.
  Mean fuel was 0.006 from either start (no run above 0.008), below the means of both controls. From everybody helping
  it fell to 0.17 by step 10,000 and to 0.01 by step 20,000.
- **Without following, helping stayed at every range, also at range 0** (0.52 to 0.55; all 20 runs per range at 0.25
  or more), and random birth without following lost it everywhere. At range 0 the room is 0, yet helping stayed in
  this arm: the room at the start alone would not have predicted that outcome of 200,000 steps. One plausible reason,
  not tested: a warm camp holds more predators and so sends out more newborns, which the room leaves out.
- **So the loss with hunting close to home went with following.** With following allowed, helping was lost at range 0
  and unreliable at range 1; with following switched off it was kept at both (reported arms, in the same batch). One
  plausible reading: a predator that moves to a warm camp also eats that camp's prey when hunting is local, and
  spreads that burden over many camps when hunting is wide. That reading was not tested.
- **At range 1 fuel varied between low and high values within runs.** In 15 of the 40 own-arm runs the second half held both a row at or
  below 0.15 and a row at or above 0.25; at ranges 3 and 2 no row fell below 0.32. Of all rows in the second half at
  range 1, 74% were at 0.25 or more and 19% at 0.15 or less.
- **The paper room did not tell range 1, which failed, from ranges 2 and 3, which held.** Measured in the runs with
  nobody helping:

| Hunting range | Predators | Camp-mates | r | r_c | Room | r x b over c after competition |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 1,153 | 9.1 | 0.39 | 0.016 | 3.45 | 3.8 |
| 2 | 1,147 | 9.1 | 0.40 | 0.034 | 3.40 | 3.8 |
| 1 | 1,142 | 8.9 | 0.43 | 0.092 | 3.32 | 3.7 |
| 0 | 1,015 | 7.5 | 0.65 | 0.65 | 0 | below 0.001 |

  The room is nearly the same at ranges 3, 2 and 1, yet range 1 failed. It measures the world a rare helper would meet
  with nobody following. The screen's bar for the last column (1.5) was met at ranges 3, 2 and 1 and not at range 0.
- **Dilemma mark: yes at every range.** With newborns in a random camp, helpers fell from 4 of 7 to none in 10 of 10
  mixed runs at each range, and a world of helpers held 27 to 30% more predators than a world of non-helpers.
- **The evolved own arm** (from nobody helping): following 0.83, 0.84, 0.74 and 0.68 at ranges 3, 2, 1 and 0;
  camp-mates 10.9, 10.8, 10.1 and 7.5; their relatedness by ancestry 0.09, 0.09, 0.15 and 0.58; about 1,450, 1,435,
  1,315 and 1,000 predators.
- **Sorting** (camp-mates' summed fuel per unit of own fuel; both starts together):

| Hunting range | Own | Random fire | Random birth | Own, no following | Random birth, no following |
| --- | --- | --- | --- | --- | --- |
| 3 | 1.5 | 1.6 | 0.2 | 2.6 | 0.0 |
| 2 | 1.5 | 1.5 | 0.2 | 2.7 | 0.0 |
| 1 | 1.7 | 1.4 | 0.1 | 2.9 | 0.0 |
| 0 | 1.0 | 1.3 | 0.0 | 5.1 | 0.0 |

## Prediction against outcome

| Prediction (registered) | Chance | Outcome |
| --- | --- | --- |
| Range 3 holds (the reference) | 92% | yes |
| Range 2 holds | 85% | yes |
| Range 1 holds | 60% | **no** (11 and 17 of 20 in the own arm) |
| **PASSED** | **55%** | **no** |
| No verdict (the reference fails) | 8% | no |
| Range 0: the own arm keeps helping | 25% | no (0 of 20 runs from each start) |
| Range 0 holds | 12% | no |
| Dilemma mark at every range | 90% | yes |
| If PASSED: level 1 among predators in PredPreyGrass | about 2% | does not apply |

The forecast leaned on the paper room, which is about the same at ranges 3, 2 and 1. The same room at the start did
not give the same outcome: range 2 held and range 1 did not.

## What it does not show

- A framework level at any range but 3: no named invaders against neutral markers were run here.
- That helping cannot hold with hunting on 9 grounds: it missed a bar of 18 runs in 20, at one cost, one world size and
  one run length.
- Why range 1 fails. The contrast between runs with and without following is descriptive: it rests on two reported
  arms of 10 runs per start, and what following does there was not measured.
- That kinship is the cause where helping holds: random birth also changes who competes with whom, random fire also
  changes where the warmth falls, and following also sorts helpers.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.
- The reported r_c at range 3 slightly undercounts the shared grounds of camps exactly six apart (registration).

**Decision (registered): the step is closed and the camp fire line is at its hard stop again.** No further step on the
route through camps is proposed. Anything more, for instance a cost of moving between camps or a check of what
following does when hunting is local, would be a new step and needs the user.

**Review.** Codex (gpt-6.3-astra, medium) reviewed the registration and the code three times before the run (record in
[PREREG.md](PREREG.md)). After the run every count behind the verdict was recounted from the raw runs with separate
code and agreed with `data/judge.json`. Codex (gpt-6.3-astra, medium) then checked this write-up against the
registration, the verdict file and that recount: it confirmed the verdict, the registered reading and the table of
predictions. Fixed after it: two means that were rounded twice; the range-0 own arm described by its means, not as one
value for all runs; the reading of the arm without following at range 0 (the room alone did not predict it, instead of
"the prediction was wrong"); which measures were registered as reported and which comparisons are exploratory; and
the reported camp-mates, sorting and the ratio's bar, which were missing. A re-review of those changes (gpt-reserve)
found all resolved.
