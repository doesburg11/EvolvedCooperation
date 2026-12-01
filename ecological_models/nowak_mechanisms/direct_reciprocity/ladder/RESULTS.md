# Direct Reciprocity Ladder: Results

Every outcome of the ladder, in dated sections. Plan and pre-registrations: [`README.md`](README.md).

## Rung 0: reproduce the Moran base (2026-11-30)

- **Pre-registration:** `README.md`, section "Rung 0", agreed 2026-11-30 and committed in `58523b6` before the
  runner existed. Runner committed in `07ae7d3` before it was run.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung0_base.run`
  from the repo root, at commit `07ae7d3` (46 s on 16 processes).
- **Raw output:** `rung0_base/data/rung0_replicates.csv` (not committed, as on the other ladders; each row
  records the commit).
- **Result: met.** All three endpoints were met in **100/100** runs (registered bar 95). In every run the final
  history entry had cooperation 1.000, reciprocal share 1.000 and ALLD 0.000: ALLD was lost in all 100 seeds.
- **Exact reproduction:** for all 100 seeds, the four compared fields (final cooperation, reciprocal share, ALLD
  share, success flag) equal the recorded 2026-05-02 file
  (`moran_models/.../well_mixed/data/direct_reciprocity_stability_vs_invasion_20260502_202922_replicates.csv`);
  0 mismatches.
- **What it shows:** the base still behaves as recorded. It is not yet direct reciprocity by the ladder's
  definition, because there is no control that removes the personal history (rung 1).

## Rung 1 theory screen (2026-11-30)

Not a result against a criterion: a calculation before any rung-1 model code. See
`rung1_shuffled/THEORY_SCREEN_RUNG1.md`. Predicted at step 5,000 (deterministic, no drift): test arm met, shuffled
control not met (ALLD 0.936), p0 arm met. Reviewed by Codex twice (full review, then one targeted re-review);
all findings fixed.

## Rung 1: shuffled-memory control (2026-12-01)

- **Pre-registration:** `README.md`, section "Rung 1", agreed 2026-12-01 and committed in `d4687f0` before any
  rung-1 model code. Control, runner and tests committed in `d30504b`; tests added and the pre-run clean-tree
  check widened after the Codex review in `042ccc3`. The run was made at `042ccc3` (clean tree for the ladder and
  the base model).
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung1_shuffled.run`
  from the repo root (158 s on 16 processes, machine shared with another job). Seeds 100-199, three arms.
- **Raw output:** `rung1_shuffled/data/rung1_replicates.csv` (not committed; each row records the commit).
- **Result: met.** Final history entry, all three endpoints:

| Arm | Runs meeting endpoints | Mean final cooperation | Mean reciprocal share | Mean ALLD share |
| --- | --- | --- | --- | --- |
| Test (rung 0 unchanged) | **100/100** (bar ≥ 80) | 1.000 | 1.000 | 0.000 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.000 | 0.007 | 0.993 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 0.997 | 0.998 | 0.002 |

- **Details:**
  - Test: ALLD was lost in all 100 runs.
  - Shuffled: ALLD reached fixation in 78 runs and was at least 0.89 in every run. Cooperation averaged 0.007
    after the 20% burn-in, so the collapse is early, as the theory screen predicted (below 0.60 by about step 50
    there). On average 5.3% of reciprocal reads fell back on the default because the actor had met no one else.
  - p0: ALLD was lost in 97 runs. The lowest final cooperation was 0.74 and the highest ALLD share 0.195.
- **Against the theory screen:** all three directions as predicted (test maintained, control collapses, p0
  maintained). The control's collapse is deeper than the deterministic screen's ALLD 0.936.
- **What it shows:** in this model, maintenance depends on each individual's own history with the partner it is
  playing. When the same records are read against a random other met partner, cooperation collapses. That meets
  the ladder's definition of direct reciprocity at rung-0 settings. The p0 arm shows that persistence across
  steps is not needed here: repeated rounds within a step and kept records of former partners are enough. Rung 3
  must therefore state turns per step and whether former partners' records are kept.
- **Codex review of the code (2026-12-01, gpt-6.1-sol, medium), before the run:** no correctness defect. Codex
  checked the copied game loop against the base class by AST comparison, and checked round visibility, the exact
  shuffle stream and that the main random stream stays untouched. Two non-blocking points, both acted on before
  the run: the clean-tree check covered only the rung folder (now also the ladder README and the base model), and
  tests were missing for round timing, the three replacement branches and real shuffle draws (added; 10 tests
  pass).

## Rung 2: donation-game payoffs (2026-12-01)

- **Pre-registration:** `README.md`, section "Rung 2", drafted with its theory screen in `2829ad3` (revised per
  Codex review), agreed 2026-12-01 and committed in `b755299` before any runner code. Runner and tests in
  `2ace930`. After the Codex review, invalid or missing runs give no verdict (`38ab1f1`), and after the targeted
  re-review non-integer seeds and success flags are rejected (`b823bd0`). The run was made at `b823bd0`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung2_donation.run`
  from the repo root (78 s on 16 processes). Seeds 200-299, three arms, all with T/R/P/S = 1.5/1.0/0.0/−0.5.
- **Raw output:** `rung2_donation/data/rung2_replicates.csv` (not committed; each row records the commit).
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean reciprocal share | Mean ALLD share |
| --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 1.000 | 1.000 | 0.000 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.002 | 0.030 | 0.970 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 1.000 | 1.000 | 0.000 |

- **Details:**
  - Test and p0: ALLD was lost in all 100 runs of each arm.
  - Shuffled: ALLD reached fixation in 54 runs (78 in rung 1), and its lowest final share was 0.755 (0.89 in
    rung 1). Cooperation averaged 0.014 after the burn-in, and 5.3% of reciprocal reads used the default.
- **Against the theory screen:** all directions as predicted. As predicted, the control collapsed a little less
  completely than in rung 1, and the p0 arm held more firmly (ALLD lost in 100 runs against 97 in rung 1).
- **What it shows:** with donation payoffs (benefit 1.5, cost 0.5), the result of rung 1 still holds: maintenance
  depends on each individual's own history with its current partner.
- **Codex review of the runner (2026-12-01, gpt-6.1-sol, medium), before the run:** the registered design was
  implemented correctly. One gap: a non-finite endpoint could still produce a verdict, which the pass rule forbids.
  Fixed with validation and verdict tests. The targeted re-review found that fractional flags or seeds were
  truncated rather than rejected; fixed. A short determinism test had run 100 steps of registered seed 201 (no
  endpoint read); it now uses seed 9201. Rung 1's runner lacked the same validation. All its 300 rows were checked
  after the run (finite, in [0, 1], integer flags), so its verdict stands.

## Rung 3: one-way, alternating acts (2026-12-01)

- **Pre-registration:** `README.md`, section "Rung 3", drafted with its theory screen in `a1a9efe` (revised per
  Codex review), agreed 2026-12-01 and committed in `2160205` before any model code. Model, control, runner and
  tests in `4718854`. After the Codex review, success flags that contradict their endpoints are rejected and
  tests were added (`f6758d2`). After the targeted re-review, two tests were made discriminating (`517dec5`; the
  deferred-write test was checked against a deliberately broken model). The run was made at `517dec5`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung3_alternating.run`
  from the repo root (156 s on 16 processes). Seeds 300-399, three arms, donation game b = 1.5, c = 0.5,
  6 alternating turns per pair per step.
- **Raw output:** `rung3_alternating/data/rung3_replicates.csv` (not committed; each row records the commit).
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean reciprocal share | Mean ALLD share |
| --- | --- | --- | --- | --- |
| Test (alternating model) | **100/100** (bar ≥ 80) | 1.000 | 1.000 | 0.000 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.002 | 0.037 | 0.963 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 1.000 | 1.000 | 0.000 |

- **Details:**
  - Test and p0: ALLD was lost in all 100 runs of each arm.
  - Shuffled: ALLD reached fixation in 54 runs and was at least 0.615 in every run. Cooperation averaged 0.015
    after the burn-in, and 5.3% of reciprocal reads used the default.
- **Against the theory screen:** test and p0 maintained, control collapsed, as predicted. The screen's control
  calculation was the rung-2 one, and the simulation's control looks like rung 2's (ALLD fixed in 54 runs, mean
  ALLD 0.963 against 0.970).
- **What it shows:** with one-way acts taken in turn, as when a catch is shared, the result still depends on each
  individual's own history with its partner. This holds for this schedule (a coin each step, 3 acts each),
  without errors. Whether WSLS and TFT survive errors under alternation is rung 4's question.
- **Codex review of the code (2026-12-01, gpt-6.1-sol, medium), before the run:** the model and control
  implement the registered design; no simulation defect. One validation weakness (flags that contradict the
  endpoints were accepted) and several test gaps (endpoint extraction, the return to a former partner,
  same-turn timing, one WSLS source per decision) were fixed. The targeted re-review found two of the new tests
  could not detect the fault they targeted; both were rewritten. 56 tests pass on the ladder.

## Rung 4: failed help (2026-12-01)

- **Pre-registration:** `README.md`, section "Rung 4", drafted with its theory screen in `2308f81` (revised per
  Codex review), agreed 2026-12-01 and committed in `0747ac5` before any model code. Failure mixin, runner and
  tests in `ad3fa07`; a GTFT draw-order test added after the Codex review in `869eb85`. The run was made at
  `869eb85`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung4_failed_help.run`
  from the repo root (212 s on 16 processes). Seeds 400-499, three arms, alternating donation game (b = 1.5,
  c = 0.5) with failed help e = 0.05 (C → D only). The realized failure rate was 0.050 in every arm.
- **Raw output:** `rung4_failed_help/data/rung4_replicates.csv` (not committed; each row records the commit).
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean TFT | Mean GTFT | Mean WSLS |
| --- | --- | --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 0.830 | 0.000 | 0.038 | 0.887 | 0.074 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.002 | 0.953 | 0.047 | 0.000 | 0.000 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 0.845 | 0.000 | 0.300 | 0.481 | 0.219 |

- **Details:**
  - Test: ALLD was lost in all 100 runs, and GTFT ended above 0.5 in all 100. The lowest final cooperation was
    0.74 (endpoint 0.60), and cooperation averaged 0.81 after the burn-in.
  - Shuffled: ALLD reached fixation in 38 runs and was at least 0.635 in every run. GTFT was lost in 99 runs;
    the surviving reciprocators were TFT.
  - p0: ALLD lost in all 100 runs; the lowest final cooperation was 0.715.
- **Against the theory screen:** the strategy shift was predicted closely. Screen at step 5,000 against the
  simulation mean:

  | Arm | Source | TFT | GTFT | WSLS | Cooperation |
  | --- | --- | --- | --- | --- | --- |
  | Test | Screen | 0.053 | 0.850 | 0.097 | 0.83 |
  | Test | Simulation | 0.038 | 0.887 | 0.074 | 0.83 |
  | p0 | Screen | 0.287 | 0.483 | 0.231 | 0.85 |
  | p0 | Simulation | 0.300 | 0.481 | 0.219 | 0.85 |

  The control collapsed as predicted (screen ALLD 0.897, simulation 0.953).
- **What it shows:** with failed help, the result still depends on each individual's own history with its
  partner. The test arm keeps cooperation by shifting toward the forgiving strategy: TFT-TFT pairs lock into
  mutual defection after a failure, and WSLS-WSLS pairs fall into a defection-heavy pattern under alternation.
  Without forgiveness (GTFT absent), the screen's pair values suggest a much weaker result. That was not tested
  here.
- **Codex review of the code (2026-12-01, gpt-6.1-sol, medium), before the run:** no correctness defect. The
  mixin order, the single failure per intended give, the executed act in records and payoffs, the runner, the
  validation and the pass rule match the registration. One non-blocking gap: no test of GTFT's forgiveness draw
  followed by the failure draw. Added for both arms. 91 tests pass on the ladder.

## Rung 5: mutation (2026-12-01)

- **Pre-registration:** `README.md`, section "Rung 5", drafted with its theory screen in `bca465a` (revised per
  Codex review; μ amended from the plan's 0.001 to 0.01 after the screen), agreed 2026-12-01 and committed in
  `5696d8b` before any runner code. Runner and tests in `2da56e1` (two non-blocking validation and test gaps from
  the Codex review fixed before that commit). The run was made at `2da56e1`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung5_mutation.run`
  from the repo root (87 s on 16 processes). Seeds 500-599, three arms, rung 4's settings (alternating donation
  game b = 1.5, c = 0.5, failed help e = 0.05) plus mutation μ = 0.01. Realized failure rate 0.050 in every arm.
- **Raw output:** `rung5_mutation/data/rung5_replicates.csv` (not committed; each row records the commit).
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 0.813 | 0.007 | 0.038 | 0.069 | 0.729 | 0.157 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.012 | 0.919 | 0.003 | 0.064 | 0.007 | 0.006 |
| p0 (persistence 0, reported) | 99/100 (no bar) | 0.832 | 0.015 | 0.038 | 0.281 | 0.406 | 0.260 |

- **Details:**
  - Test: the lowest final cooperation was 0.655 (endpoint 0.60) and the highest final ALLD 0.085. GTFT survived
    in every run.
  - Shuffled: final ALLD was at least 0.635 in every run, and GTFT was lost in 41 runs. ALLC never exceeded
    0.04: in the control, giving is not rewarded, so ALLC is selected against.
  - p0: one run failed (seed 583: ALLC rose to 0.27, ALLD followed to 0.385, final cooperation 0.45).
- **Reported diagnostics (no bar; ALLC "door" threshold 0.15):**
  - Test: ALLC reached 0.15 in 20 runs (highest 0.205); the mean maximum ALLC was 0.094. ALLD rose above 0.25 in
    one run only (seed 586: ALLC reached 0.15 at step 1,618, ALLD then rose to 0.53 and was pushed back to 0.06
    by the end). In the other 19 crossing runs the highest ALLD afterwards was at most 0.105.
  - p0: ALLC reached 0.15 in 16 runs (highest 0.32). ALLD followed above 0.15 in three of them, and one of these
    (seed 583) is the arm's only failure.
  - Shuffled: ALLC never reached 0.15.
- **Against the theory screen** (step 5,000, screen against simulation mean):

  | Arm | Source | ALLC | ALLD | TFT | GTFT | WSLS | Cooperation |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test | Screen | 0.042 | 0.007 | 0.073 | 0.692 | 0.187 | 0.816 |
  | Test | Simulation | 0.038 | 0.007 | 0.069 | 0.729 | 0.157 | 0.813 |
  | p0 | Screen | 0.049 | 0.007 | 0.264 | 0.399 | 0.281 | 0.849 |
  | p0 | Simulation | 0.038 | 0.015 | 0.281 | 0.406 | 0.260 | 0.832 |

  The control collapsed as predicted (screen ALLD 0.874, simulation 0.919). The screen had no drift, so it
  gave no prediction for the crossings. They happened in a fifth of the test runs and opened the way to ALLD
  once (seed 586), where the reciprocators recovered.
- **What it shows:** with mutation feeding ALLC and ALLD into the population, the result still depends on each
  individual's own history with its partner. ALLC drift is a real but, at this horizon, a recoverable risk in the
  test arm. Without pair persistence (p0) it led to one failure.
- **Codex review of the code (2026-12-01, gpt-6.1-sol, medium), before the run:** no verdict-changing bug and no
  deviation from the registration. Two non-blocking gaps: the validator did not require the ALLD maximum after a
  crossing to be at least the final ALLD share, and no test showed that the overall ALLD maximum includes the
  population after the last replacement. Both fixed, with tests. 136 tests pass on the ladder.

## Rung 6a: larger population (2026-12-01)

- **Pre-registration:** `README.md`, section "Rung 6a", drafted with its theory screen in `b5c7fd5` (revised per
  Codex review), agreed 2026-12-01 and committed in `17a36cd` before any runner code. Runner and tests in
  `0caca56` (Codex review findings fixed before that commit). The run was made at `0caca56`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung6a_large_population.run`
  from the repo root (223 min on 16 processes). Seeds 600-699, three arms, rung 5's configuration frozen at
  `2da56e1` with N = 2,000 and 50,000 steps (25 turnovers). Every row carries the registered model class and
  configuration fingerprint (test and shuffled `14bff23e1c513a6c`, p0 `99d038ed7456dcc6`). Realized failure rate
  0.050 in every arm.
- **Raw output:** `rung6a_large_population/data/rung6a_replicates.csv`, with the per-row log
  `rung6a_partial.jsonl` and `run.log` (not committed; each row records the commit).
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 0.816 | 0.006 | 0.043 | 0.066 | 0.707 | 0.178 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.011 | 0.780 | 0.003 | 0.203 | 0.009 | 0.005 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 0.848 | 0.008 | 0.049 | 0.257 | 0.420 | 0.267 |

- **Details:**
  - Test: final cooperation lay between 0.790 and 0.842 (endpoint 0.60), final ALLD at most 0.024, and the
    reciprocal share at least 0.905. The spread between runs is much narrower than at N = 200 (rung 5: lowest
    cooperation 0.655, highest ALLD 0.085).
  - Shuffled: final ALLD between 0.649 and 0.883, final cooperation at most 0.017. GTFT survived at low shares
    (0.002 to 0.018) in every run; at N = 200 it was lost in 41 runs.
  - p0: final cooperation at least 0.822, final ALLD at most 0.022.
- **Reported diagnostics (no bar; ALLC "door" threshold 0.15):** ALLC never reached 0.15 in any arm. The highest
  ALLC share at any point was 0.095 in the test arm (mean maximum 0.055; rung 5: 0.094, with 20 crossings) and
  0.121 in p0 (rung 5: 16 crossings). The highest ALLD share at any point in the test arm was 0.062.
- **Against the theory screen** (end of 25 turnovers, screen against simulation mean):

  | Arm | Source | ALLC | ALLD | TFT | GTFT | WSLS | Cooperation |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test | Screen | 0.043 | 0.007 | 0.068 | 0.700 | 0.182 | 0.816 |
  | Test | Simulation | 0.043 | 0.006 | 0.066 | 0.707 | 0.178 | 0.816 |
  | p0 | Screen (r = 0.333) | 0.050 | 0.007 | 0.262 | 0.401 | 0.280 | 0.849 |
  | p0 | Simulation | 0.049 | 0.008 | 0.257 | 0.420 | 0.267 | 0.848 |
  | Shuffled | Screen | 0.003 | 0.726 | 0.256 | 0.010 | 0.005 | 0.012 |
  | Shuffled | Simulation | 0.003 | 0.780 | 0.203 | 0.009 | 0.005 | 0.011 |

  The test and p0 arms match the screen to within 0.02 in every share. The control collapsed less far than at
  N = 200 (ALLD 0.78 against 0.92), consistent with the direction the screen gave, though further than the
  screen's value (0.73).
- **What it shows:** at ten times the population, over the same number of turnovers, the test/control contrast
  is unchanged, consistent with the result depending on each individual's own history with its partner. The
  screen expected fewer ALLC crossings with less drift; none were observed in 300 runs (at N = 200: 36 of 200 in
  the test and p0 arms). This is population scaling under the existing update schedule (each individual also
  gets ten times as many interaction steps per lifetime), not a test of drift alone.
- **Codex check of this section (2026-12-01, gpt-reserve, medium):** all numbers match the CSV, the log, the
  screen and the rung-5 section. Two wording points (the screen gave the control's direction, not its value; a
  causal reading of the contrast, and "did not appear" for zero observed crossings) were softened.
