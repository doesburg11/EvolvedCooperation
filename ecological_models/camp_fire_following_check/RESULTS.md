# Camp fire, what following does when hunting is local: results

## The registered check (2026-12-31): PASSED

**Verdict: with hunting on 9 grounds and on the own ground only, the screen's four checks hold when nobody can follow
warm camps, and fuel is lower when predators can.** No run died out, so by the registered reading the lower fuel is an
effect of the one switch (following on or off) in this model. Which part of following does it, and by what route, was
not tested. Hard stop: one attempt, no retuning.

Registration: [PREREG.md](PREREG.md), code and text at `a5d42b3`, code hash `54b82487c4110754`. Run 2026-12-31, 20:48:49
to 20:56:16 (7.5 minutes on 30 workers, 3.58 CPU-hours; forecast about 4), one attempt, no deviation. The 39 tests
passed first. 720 evolving runs and 90 runs with fixed types; predators died out in none. Command (repo root):
`ecological_models/camp_fire_following_check/run_all.sh` (Python 3.11.13, numpy 2.3.3, numba 0.68.1, scipy 1.16.2). Raw
output: `data/evolve.jsonl`, `data/fixed.jsonl`; verdict: `data/judge.json`; log: `data/run.log`.

The hunting range is the number of camps, in each direction, within which a predator's hunting ground is drawn: 49
grounds at range 3, 9 at range 1, only its own at range 0. Following: a predator can move to a warmer camp that has a
free place; without following nobody changes camp after birth. Fuel cost 1.90. A run's fuel is the mean fuel trait
over its second half (0 = no help, 1 = full; mutation alone would give about 0.5). Every count below is out of 20
runs; "20 and 20" gives the two starts (from nobody helping, from everybody helping).

| Hunting range | Following | Own world: runs with fuel at least 0.25 | Random fire: runs with fuel at most 0.15 | Random birth, the same | Four checks |
| --- | --- | --- | --- | --- | --- |
| 3 (reference) | with | 20 and 20 | 20 and 20 | 20 and 20 | **hold** |
| 3 | without | 20 and 20 | 20 and 20 | 20 and 20 | hold |
| 1 | with | 18 and **17** | 20 and 20 | 20 and 20 | do not hold |
| 1 | **without** | 20 and 20 | 20 and 20 | 20 and 20 | **hold** |
| 0 | with | **0 and 0** | 20 and 20 | 20 and 20 | do not hold |
| 0 | **without** | 20 and 20 | 19 and 20 | 20 and 20 | **hold** |

The registered tests:

| Test | Range 1 | Range 0 |
| --- | --- | --- |
| **Reference:** with following the four checks hold at range 3 | yes | |
| **A:** without following the four checks hold | yes | yes |
| **B:** own world's fuel lower with following, from nobody helping | 0.35 against 0.55: 0.19 lower, p 3 in 100 million | 0.006 against 0.52: 0.51 lower, same p |
| **B:** the same, from everybody helping | 0.36 against 0.55: 0.19 lower, same p | 0.006 against 0.51: 0.51 lower, same p |
| *Second test (outside the verdict):* the drop is larger than at range 3 | 0.12 larger (standard error 0.015): shown | 0.44 larger (standard error 0.003): shown |

The bars for test B were p below 0.01 and at least 0.10 lower. In all four comparisons every run with following had
less fuel than every run without, which is what that p means for 20 runs against 20. At range 3 following also went
with less fuel (0.48 against 0.55, the same complete separation), by 0.07, which is under test B's bar of 0.10. The
second test asked that the drop at a local range be at least 0.10 larger than this drop at range 3, with p below
0.01.

Mean fuel over the 40 runs of an arm (both starts):

| Hunting range | Own | Random fire | Random birth | Own, no following | Random fire, no following | Random birth, no following |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 0.48 | 0.05 | 0.07 | 0.55 | 0.05 | 0.05 |
| 1 | 0.35 | 0.05 | 0.05 | 0.55 | 0.06 | 0.05 |
| 0 | 0.006 | 0.06 | 0.02 | 0.51 | 0.11 | 0.04 |

**By the registered reading.**
- The reference held, so there is a verdict.
- **Without following, helping arose from nobody helping and was kept from everybody helping in every run at both
  local ranges**, and both controls lost it. At range 0 one run with a random fire ended above the bar for lost (0.163;
  19 of 20 from nobody helping, 18 needed). That control was the weakest point named in the forecast: its fuel was
  0.07 to 0.16 there, against at most 0.11 in every other control arm.
- **With following, fuel was lower**: by 0.19 on 9 grounds and by 0.51 on the own ground, where almost no help was
  left (98% of predators had a fuel trait under 0.05; a reported measure). No run died out in any arm, so the
  comparison is between all runs and the difference is an effect of the switch in this model.
- **The drop was larger with local hunting than with wide hunting** (second test): 0.19 and 0.51 against 0.07.
- **For PredPreyGrass, as registered.** Whether helping fails with following is read from checks 1 and 2 with
  following. On the own ground both were missed (0 of 20). On 9 grounds helping was again not reliably kept (17 of 20,
  18 needed), but this time it arose in 18 of 20 runs, which meets the bar (11 of 20 in the hunting range step). So by
  the registered reading the pass counts against the route through camps as it stands: predators in PredPreyGrass eat
  where they walk and can move. The two are not the same thing: following here is rare (a look with a chance of at
  most 1 in 75 per step; the registration's "at most one look per 75 steps" was loose), goes only to a warmer camp and
  only where a place is free, while movement in PredPreyGrass is free and learned. No port and no further step is
  proposed by this check.
- No framework level is claimed. The camp fire's level 1 label stays a result at hunting range 3, with following.

## What else the runs show (none of it contributes to the verdict)

Registered as reported: the checks with following at the local ranges, the measures per arm, the runs with fixed
types and the course of fuel and following. The tables here are a selection; every arm's measures, with warmth and the
share below the ceiling, are in `data/judge.json`. Exploratory: the pooling with the earlier batch, the count of runs
whose fuel crossed both bars, what is said about the room, and every proposed reason.

- **On 9 grounds with following, how often helping arose differed between the two batches.** From nobody helping it
  met the bar in 18 of 20 runs here and in 11 of 20 in the hunting range step (the same setting, other seeds; 29 of 40
  together); from everybody helping in 17 of 20 both times. No test between the batches was registered. Mean fuel was
  0.35 and 0.36 here, 0.29 and 0.36 there. Fuel again varied within runs: in 11 of the 40 runs the second half held
  both a row at or below 0.15 and a row at or above 0.25. Without following no row fell below 0.45.
- **On the own ground with following, helping went quickly.** From everybody helping, mean fuel was 0.65 at step
  5,000, 0.20 at step 10,000 and 0.01 at step 20,000, while the mean of the following trait rose from 0 to 0.09, 0.25
  and 0.37. Without following it settled at about 0.5 from step 10,000 on.
- **The own world, both starts together:**

| Hunting range | Following | Fuel | Following trait | Fuel under 0.05 | Camp-mates | r of camp-mates | r_c | Room now | Sorting | Predators |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | with | 0.48 | 0.83 | 1% | 10.9 | 0.09 | 0.005 | 0.9 | 1.5 | 1,455 |
| 3 | without | 0.55 | 0 | under 1% | 10.7 | 0.19 | 0.008 | 2.0 | 2.6 | 1,475 |
| 1 | with | 0.35 | 0.76 | 14% | 10.4 | 0.12 | 0.03 | 1.0 | 1.7 | 1,358 |
| 1 | without | 0.55 | 0 | under 1% | 10.4 | 0.22 | 0.05 | 1.9 | 2.9 | 1,455 |
| 0 | with | 0.006 | 0.65 | 98% | 7.5 | 0.58 | 0.58 | 0 | 1.0 | 999 |
| 0 | without | 0.51 | 0 | 1% | 9.4 | 0.42 | 0.42 | 0 | 5.1 | 1,315 |

  r is the relatedness of camp-mates by ancestry, r_c that of the predators one competes with for prey, the room
  n (r - r_c) / (1 - r_c) from these means, and sorting the camp-mates' summed fuel per unit of own fuel. With
  following, camp-mates were about half as related at ranges 3 and 1, and helpers sorted together less (1.5 to 1.7
  against 2.6 to 2.9). These are descriptions of the arms; they do not show the route.
- **On the own ground, helping stayed without following although the room is 0** (camp-mates are the only
  competitors, so r equals r_c). This repeats the reported arm of the hunting range step, now with 40 runs and both
  controls. The room is 0 in both arms there, so it does not tell the arm that kept helping from the arm that lost it.
  One possibility, not tested here: warmer camps support more predators and may therefore send out more newborns,
  which the room leaves out. The two arms averaged 9.4 camp-mates (without following, helping kept) and 7.5 (with
  following, helping lost). Whether warmer camps sent out more newborns was not measured.
- **The world a rare helper would meet** (runs with nobody helping, nobody following): room 3.42, 3.26 and 0 at
  ranges 3, 1 and 0; the screen's ratio r x b over c after competition 3.8, 3.6 and about 0 (-0.003), with its bar
  of 1.5 met at ranges 3 and 1. As in the hunting range step.
- **Dilemma mark: yes at every range.** With newborns in a random camp, helpers fell in 10 of 10 mixed runs at each
  range (the registered mark), from 4 of 7 to none at the last row of every run (`data/fixed.jsonl`), and a world of
  helpers held 27 to 31% more predators than a world of non-helpers. Nobody follows in these runs.

## Prediction against outcome

| Prediction (registered) | Chance | Outcome |
| --- | --- | --- |
| The reference holds (range 3, with following) | 95% | yes |
| Test A at range 1 | 92% | yes |
| Test A at range 0 | 85% | yes (random fire: 19 and 20 of 20) |
| Test B at range 1 (both starts) | 95% | yes |
| Test B at range 0 (both starts) | 99% | yes |
| **PASSED** | **70%** | **yes** |
| No verdict (the reference fails) | 5% | no |
| The drop is larger than at range 3: shown at range 1 | 90% | yes (0.12, bar 0.10) |
| The drop is larger than at range 3: shown at range 0 | 97% | yes |
| With following, the four checks again do not hold at range 1 | 93% | yes, by one run: 18 and 17 of 20 |
| With following, the four checks again do not hold at range 0 | 99% | yes |
| Without following, the four checks hold at range 3 | 92% | yes |
| Dilemma mark at every range | 95% | yes |
| If PASSED: level 1 among predators in PredPreyGrass | about 1% | does not apply: no step is proposed |

The proposal had given about 60% for the four checks without following on 9 grounds; they held. Every forecast
evaluated here came out as its more likely side, so this check says little about whether the estimates are well set;
the forecast of the hunting range step (PASSED 55%) had missed.

## What it does not show

- A framework level at any range: no named invaders against neutral markers were run here.
- Which part of following matters (moving between camps, or choosing warmer ones), or by what route: more mixed
  camps, newcomers that eat the host camp's prey, or camps that no longer fill so that the 14 places stop keeping
  newcomers out (the screen's first trial lost helping when places had no limit). The measures above describe the
  arms and do not separate these.
- That helping would hold with local hunting under a milder limit on following (a cost of moving, a waiting time, a
  camp that can refuse): only all or nothing was compared. Predators that cannot move to a warmer camp are an
  assumption that favours helpers, as the screen already said.
- How often helping arises on 9 grounds with following: 18 of 20 here and 11 of 20 before.
- That the true means differ by 0.10 or more: test B's second bar is about the observed means (registration).
- That kinship is the cause where helping holds: random birth also changes who competes with whom, and random fire
  also changes where and how evenly the warmth falls.
- Anything beyond this cost, this size of world, this looking range and this run length.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.
- The reported r_c at range 3 slightly undercounts the shared grounds of camps exactly six apart (registration). It
  is a reported measure only: the runs and the tests do not use it.

**Decision (registered): the check is closed and the camp fire line is at its hard stop again.** No port and no
further step is proposed. Anything more, for instance a test of which part of following does it, or of a limit on
following, would be a new step and needs the user.

**Review.** Codex (gpt-6.3-astra, medium) reviewed the registration and the code three times before the run (record in
[PREREG.md](PREREG.md)). After the run every count behind the verdict, both comparisons and every mean fuel were
recomputed from the raw runs with separate code and agreed with `data/judge.json`. Codex (gpt-6.3-astra, medium) then
checked this write-up against the registration, the verdict file and that recount: it confirmed the verdict, the
registered reading (the causal sentence and the paragraph for PredPreyGrass), every number and the table of
predictions. Fixed after it: the reason offered for helping at range 0 was worded as more than a possibility (camp
size was measured, newborns sent out were not); what the second test compares; the heading of the comparison between
batches; which parts are registered as reported and which exploratory; two shares shown as 0% that are under 1%; and
two limits that were missing. Its doubt about "to none" in the mixed runs was checked in the raw runs, and the
sentence stands. A re-review of those changes (gpt-reserve) found them resolved and one phrase in the README too
strong ("explains the failure"), which was reworded.
