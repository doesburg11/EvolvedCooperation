# Camp fire level test: results

**Verdict (2026-12-31): PASSED. Level 1 at fuel cost 1.90, against never-helpers and half-helpers, dilemma: yes.**
Level 1 means: helping starting rare arises and lasts while defectors keep arising. Every registered criterion passed
([PREREG.md](PREREG.md)); one attempt, hard stop.

- **Lasts:** a single never-helper among about 1,420 helpers fixed 0 times in 100,000 trials, against 78 for the
  neutral marker placed beside it; a single half-helper 0 times against 80. With the warmth for others sent to a random
  camp, and with newborns started in a random camp, both invaders out-grew the markers and fixed far more often.
- **Arises:** a single helper among about 1,160 non-helpers that follow warm camps fixed 902 times in 100,000 trials,
  against 115 for the marker. In both controls it never fixed (0 against 21 and 20).
- **The run with invaders arising:** from no helping, with mutation and 499 immigrant cheaters per run, mean fuel rose
  and held to step 1,000,000 in 100 of 100 runs. In each control, 0 of 100 held and 100 of 100 ended low.
- **Dilemma (random birth):** in mixed worlds helpers fell from 4 of 7 to none in 20 of 20 runs, while a world of
  helpers held about 1,440 predators against about 1,160 for a world of non-helpers.

**Scope.** One fuel cost, one size of world, two named invaders, one helper type. In the lasts trials every helper
brings the same fuel. Warmth per unit of fuel is set by hand. Not PredPreyGrass. Section "What this does not show"
lists the limits.

## Run

- Code and registration: EvolvedCooperation commit `190d633`, pushed before the run. Experiment hash
  `4f1d13e4358df34b` on every stage's summary.
- Tests: 37 passed at the start of the run (pytest exit code 0; the launcher runs them first).
- Command, from the repo root: `systemd-run --user --unit=camp-fire-level-test ...
  ecological_models/camp_fire_level_test/run_all.sh`. Started 14:26 CET, finished 15:50 CET on 2026-12-31: 1 hour 24
  minutes on 30 workers, 41.0 CPU-hours of worker jobs (budget 150; forecast 45 to 60).
- No deviation from the registration. No stage was repeated.
- Raw output: `~/simulation_results/camp_fire_level_test/` (`run.log`, the saved resident populations, one line per
  job of trials in `trials_a.jsonl` and `trials_b.jsonl`, one line per long run in `long_runs.jsonl`).
- Summaries committed in `data/`: `residents.json`, `calibration.json`, `interim.json`, `dilemma.json`,
  `verdict.json` (every criterion, every combination, every long run), and the stage markers.
- **Looked at before the end (disclosed).** At 15:42, for a status report, the first half of the trials
  (`interim.json`), the dilemma runs and the 450 long runs finished by then were read. Nothing was changed; the code
  could not change without the hash refusing the next stage.
- The counts and R of all 12 combinations were recounted from the raw files after the run, outside the registered
  code. They match `verdict.json`.

## Gate and calibration

| Residents | Populations | Predators | Mean fuel | Following | Camp-mates' relatedness |
|---|---|---|---|---|---|
| helping | 10 | 1,332 to 1,483 | 0.46 to 0.50 over the second half; 0.40 to 0.52 at the end | 0.82 to 0.88 | 0.09 |
| following | 10 | 1,140 to 1,201 | 0 | 0.45 to 0.63 | 0.38 to 0.40 |
| staying | 10 | 1,095 to 1,181 | 0 | 0 | 0.36 to 0.42 |

**Gate passed:** no population died out; across the helping populations the lowest mean fuel was 0.46 over the second
half and 0.40 at the end (0.25 needed). Before the trials every helper got its population's mean fuel (0.40 to 0.52).

**Calibration passed** (20,000 trials per kind, both founders neutral markers):

| Residents | Founder 1 fixed | Founder 2 fixed | Censored or died out | R [99% interval] |
|---|---|---|---|---|
| helping | 11 | 12 | 0 | 0.96 [0.64, 1.45] |
| following | 17 | 18 | 0 | 1.02 [0.64, 1.65] |
| staying | 16 | 16 | 0 | 1.22 [0.78, 1.89] |

No sign that the two founders differ.

## Interim check

After the first half of every combination the kill rule did not apply: in the own arm neither invader had a fixation
(0 against 36 and 43 for the markers), and helpers were ahead of the markers (430 against 59 among residents that
follow, 3,392 against 38 among residents that stay). CPU-hours spent 12.3, projected 42.4: no budget stop.

## Trials

R is the summed size of the tested lineages over the summed size of the marker lineages at step 15,000, with a 95%
interval from 10,000 resamples. No trial was censored and no population died out in any combination, so no combination
is spoiled. Mutation was off.

### Lasts: single invaders among helpers

| | Invader | Arm | Trials | Invader fixed | Marker fixed | R at 15,000 [95%] |
|---|---|---|---|---|---|---|
| 0 | never-helper | own | 100,000 | 0 | 78 | 0.007 [0.004, 0.012] |
| 1 | half-helper | own | 100,000 | 0 | 80 | 0.108 [0.083, 0.136] |
| 2 | never-helper | random fire | 20,000 | 1,086 | 14 | 48.5 [39.5, 61.8] |
| 3 | half-helper | random fire | 20,000 | 535 | 8 | 16.7 [13.2, 21.7] |
| 4 | never-helper | random birth | 20,000 | 299 | 16 | 8.5 [6.5, 11.2] |
| 5 | half-helper | random birth | 20,000 | 126 | 15 | 3.2 [2.4, 4.3] |

| Criterion | Never-helper | Half-helper |
|---|---|---|
| a, own: upper bound of R below 1 | pass (0.012) | pass (0.136) |
| b, own: fixes less often than the marker | pass (0 against 78, p = 3 x 10<sup>-24</sup>) | pass (0 against 80, p = 8 x 10<sup>-25</sup>) |
| c1, random fire: lower bound of R above 1 | pass (39.5) | pass (13.2) |
| c2, random fire: fixes more often than the marker | pass (1,086 against 14) | pass (535 against 8) |
| c1, random birth: lower bound of R above 1 | pass (6.5) | pass (2.4) |
| c2, random birth: fixes more often than the marker | pass (299 against 16) | pass (126 against 15) |

**Lasts: passed**, for both invaders. The half-helper's lineage shrank more slowly than the never-helper's (R at steps
750, 3,000, 7,500, 15,000 and 30,000: 0.88, 0.60, 0.30, 0.11, 0.03 against 0.79, 0.32, 0.07, 0.007, 0.000), and in the
controls it grew more slowly.

### Arises: single helpers among non-helpers

| | Residents | Arm | Trials | Helper fixed | Marker fixed | R at 15,000 [95%] |
|---|---|---|---|---|---|---|
| 6 | following (label) | own | 100,000 | 902 | 115 | 9.9 [8.8, 11.2] |
| 7 | following | random fire | 20,000 | 0 | 21 | 0.000 [0.000, 0.000] |
| 8 | following | random birth | 20,000 | 0 | 20 | 0.000 [0.000, 0.000] |
| 9 | staying (reported) | own | 100,000 | 6,722 | 64 | 110.5 [99.2, 124.5] |
| 10 | staying | random fire | 20,000 | 0 | 19 | 0.002 [0.000, 0.004] |
| 11 | staying | random birth | 20,000 | 0 | 18 | 0.001 [0.000, 0.003] |

| Criterion | Following (label) | Staying (reported) |
|---|---|---|
| a, own: lower bound of R above 1 | pass (8.8) | pass (99.2) |
| b, own: the helper fixes more often than the marker | pass (902 against 115) | pass (6,722 against 64) |
| b2, own: the helper's fixation rate above each invader's | pass (at least 0.84% against at most 0.004%) | pass (at least 6.6% against at most 0.004%) |
| c1, each control: upper bound of R at or below 1 | pass (0.000 and 0.000) | pass (0.004 and 0.003) |
| c2, each control: lower bound of R(own) / R(control) above 1 | pass | pass |

**Arises: passed**, from both kinds of resident. In the controls among residents that follow, no helper lineage was
left at step 15,000 in any of the 40,000 trials. A helper among residents that follow fixed in 0.9% of trials, among
residents that stay in 6.7%: following by non-helpers goes with a much smaller advantage for the lone helper, but
the advantage over the marker remains.

## Dilemma (mechanism off: random birth)

| Measure | Result | Criterion |
|---|---|---|
| Helpers' share at the end of mixed runs (start 4 of 7) | 0.00 in 20 of 20 runs; upper bound 0.00 | pass (below 0.571) |
| Predators, everybody helps against nobody helps | 1,438 against 1,159; lower bound of the difference 267 | pass (above 0) |

**Dilemma: yes.** In the own arm (reported) the worlds held 1,463 against 1,149 predators. As registered, this is the
change of the helpers' share in whole worlds mixed by random birth, among predators that do not follow; it is not a
count inside single camps.

## The run with invaders arising

1,000,000 steps from no helping; fuel and following mutate; 499 immigrants per run (250 never-helpers, 249
half-helpers). The measure is the mean fuel of the population.

| Start | Arm | Runs | Rise and hold | Lose helping | Mean fuel, last 200,000 steps (range over runs) | Single rows after step 200,000, lowest to highest over all runs |
|---|---|---|---|---|---|---|
| following (label) | own | 100 | **100** | 0 | 0.48 (0.45 to 0.50) | 0.26 to 0.57 |
| following | random fire | 100 | 0 | **100** | 0.05 (0.04 to 0.07) | 0.00 to 0.21 |
| following | random birth | 100 | 0 | **100** | 0.07 (0.05 to 0.11) | 0.01 to 0.33 |
| staying (reported) | own | 100 | **100** | 0 | 0.48 (0.45 to 0.50) | 0.30 to 0.59 |
| staying | random fire | 100 | 0 | **100** | 0.05 (0.04 to 0.08) | 0.01 to 0.18 |
| staying | random birth | 100 | 0 | **100** | 0.07 (0.05 to 0.11) | 0.00 to 0.30 |

| Criterion | Following (label) | Staying (reported) |
|---|---|---|
| L1, own: at least 90 of 100 runs rise and hold | pass (100) | pass (100) |
| L2, each control: at least 90 of 100 runs lose helping | pass (100 and 100) | pass (100 and 100) |
| L3, own holds more often than each control (Fisher) | pass (p = 10<sup>-59</sup>) | pass (p = 10<sup>-59</sup>) |

**The long run: passed**, from both starts. No population died out.
- **How fast it rose.** From residents that follow, mean fuel first reached 0.25 by step 10,000 in the median run and
  by step 20,000 in the slowest. From residents that stay: 5,000 and 10,000.
- **How low it dipped.** After step 200,000 the lowest 50,000-step average in any own-arm run was 0.36 (following)
  and 0.39 (staying); the lowest single row was 0.26 and 0.30. So after step 200,000 no own-arm run was under the floor
  of 0.25 even at a single row.
- **Short rises in the controls.** From residents that follow, mean fuel reached 0.33 at a single row in the highest
  run with random birth (median of the runs' highest rows: 0.17) and 0.21 with random fire (median 0.13). From residents
  that stay: 0.30 (median 0.18) and 0.18 (median 0.13). Every control run ended low (mean fuel over the last 200,000
  steps at most 0.11).
- **Where it settled.** The own-arm runs ended with about 1,450 predators, following at 0.84 and camp-mates'
  relatedness at 0.09, as in the evolved resident populations. The control runs ended with about 1,190.
- **Immigrants' descendants (descriptive).** The tag marks descent, not behaviour: a descendant's fuel mutates. In the
  own arm the largest share that the descendants of all never-helper immigrants together reached was 0.05 in the
  median run (half-helpers: 0.10 to 0.11); in the controls 0.25 to 0.38 (half-helpers 0.20 to 0.29). In 6 own-arm runs
  per start the never-helper immigrants' descendants came to hold half the population or more at some row
  (half-helpers: 7 and 13 runs). The population kept its helping in those runs too. How much fuel these descendants
  themselves brought was not measured.

## Label

By the registered rule: lasts passed, and arises and the long run passed from residents that follow. **Level 1 at cost
1.90, against never-helpers and half-helpers; dilemma: yes.** This is resistance to the invaders tested, not a general
stability claim. The results from residents that stay (reported) agree with the label.

## Prediction against outcome

| Event | Forecast | Outcome |
|---|---|---|
| Gate | 97% | passed |
| Calibration lets the test go on | 92% | passed |
| Lasts against never-helpers | 72% | passed |
| Lasts against half-helpers | 48% | passed |
| Lasts passed | 40% | passed |
| Arises among residents that follow | 30% | passed |
| Arises among residents that stay (reported) | 80% | passed |
| Dilemma: yes | 90% | yes |
| Long run from residents that follow | 35% | passed |
| Long run from residents that stay (reported) | 75% | passed |
| **Label level 1** | **about 10%** (the proposal said 45%) | **level 1** |

The registered forecast was much too low. Its two reasons did not show up in the results. Half-helpers were expected
to be close to helpers that bring about half the possible fuel: their lineages fell to a tenth of the markers' within
15,000 steps. A lone helper among predators that follow warmth was expected to be swamped: it fixed eight times as
often as the marker. Both forecasts were made without a calculation of the payoffs at this cost; the screen's own
measure at this cost (relatedness times benefit 3.8 times the cost, where nobody helps or follows)
pointed the other way for the second.

## What this does not show

- **Other costs.** One cost inside the screen's band of 1.71 to 2.32. The screen found helping lost above it, and
  kept in the random-birth control below it.
- **Other invaders, helpers and sizes.** Two invaders, one helper type (fuel 0.5), one world of 144 camps.
- **Helpers that differ.** In the lasts trials every helper brings its population's mean fuel, and mutation is off.
  In the evolved populations a tenth of the helpers brought less than 0.20 to 0.45 and a tenth more than 0.55 to 0.78
  (range over the ten populations). Invaders among helpers that differ were tested only in the long run, where the
  population's mean fuel held.
- **What the controls are.** Control trials start from populations saved in the own arm: they show invasion in the
  time after the mechanism is switched off.
- **That kinship is the cause.** Random birth also changes who competes with whom, and following also brings helpers
  together. Camp-mates' relatedness in the evolved helping worlds was 0.09. The random-fire control, which keeps
  newborns with the mother, lost helping too, so help reaching the helper's own camp appears needed; which of kinship
  and following does the sorting is not separated.
- **A benefit produced by the ecology.** Warmth per unit of fuel, the 30% saving and the 14 places are set by hand
  (accepted by the owner for the screen, 2026-12-22).
- **Entry checks 9 and 10.** Nobody can refuse a cheater in this model, and the effect of the cost on the number of
  births was not counted.
- **PredPreyGrass.** No learned movement, no grass, prey as a number per ground.

**One oddity, not explained.** In combination 6 the marker fixed 115 times; 86 were expected for a neutral lineage (one
in the number of residents, less the helper's fixations; one-sided Poisson p = 0.001 for this one of 12 cells, found
after the run). Over all 12 combinations markers fixed 468 times against 433 expected (p = 0.05). The two founders
are drawn the same way and the calibration showed no difference between them (17 against 18 among these residents).
The excess remains unexplained; these comparisons were not registered. Arises criterion b compares the helper's 902
fixations with these 115 as observed (p = 2 x 10<sup>-152</sup>), so the excess does not change its outcome.

## Reviews (Codex)

- **Before the run** (gpt-6.3-astra, medium): two reviews, of the design and code and then of the fixes; fourteen
  findings, listed with their handling in [PREREG.md](PREREG.md).
- **After the run** (gpt-6.3-astra, medium), of this file, the READMEs, the re-grade addendum and the site texts,
  against the registration and a table of the numbers: verdict confirmed. Every registered criterion is reported
  correctly, the label is what the registered rule gives, and the numbers and the grade counts agree across the texts.
  Six points of wording, all taken over: what the immigrants' descendants brought was not measured (it had said they
  were mostly helping); the marker oddity is unexplained, not put down to chance; the short rises in the controls are
  given per start; "held" is from step 200,000 to the end, as registered, not for all 1,000,000 steps; the dilemma was
  measured in mixed worlds, not inside mixed groups; and the screen met its checks over a band of costs, which is not
  the same as helping occurring only there. The review also read 1,149.5 as 1,150 predators; the value is 1,149.47, so
  1,149 stands. A second look at the six new sentences (gpt-reserve) asked for two more changes, both made: the
  controls' short rises are no longer said not to have lasted, only that every control run ended low; and the sentence
  on the marker oddity now names the comparison that criterion b makes.
