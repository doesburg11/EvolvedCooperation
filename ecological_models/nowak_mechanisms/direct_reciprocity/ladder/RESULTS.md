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

## Rung 6b: bounded memory (2026-12-02)

- **Pre-registration:** `README.md`, section "Rung 6b", drafted with its theory screen in `6bc37c1` (revised per
  Codex review), agreed 2026-12-01 and committed in `d07eb88` before any model or runner code. Model, runner and
  tests in `2585b30` (Codex review findings fixed before that commit). The run was made at `2585b30`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung6b_bounded_memory.run`
  from the repo root (320 min on 16 processes, under load from other jobs). Seeds 700-799, three arms, rung 6a's
  configuration frozen at `0caca56` plus `memory_capacity` = 5 (N = 2,000, 50,000 steps, 25 turnovers). Every
  row carries the registered model class and configuration fingerprint (test and shuffled `acb75c371c4d507e`, p0
  `2cf2e834cbd32f07`). Realized failure rate 0.050 in every arm.
- **Raw output:** `rung6b_bounded_memory/data/rung6b_replicates.csv`, with the per-row log `rung6b_partial.jsonl`
  and `run.log` (not committed; each row records the commit).
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 0.814 | 0.006 | 0.041 | 0.068 | 0.703 | 0.182 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.013 | 0.727 | 0.003 | 0.254 | 0.011 | 0.005 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 0.872 | 0.008 | 0.050 | 0.332 | 0.345 | 0.265 |

- **Details:**
  - Test: final cooperation between 0.787 and 0.849 (endpoint 0.60), final ALLD at most 0.015, reciprocal share
    at least 0.912. Practically the same as rung 6a with full memory (0.816, ALLD 0.006, GTFT 0.707).
  - Shuffled: final ALLD between 0.569 and 0.874, final cooperation at most 0.022. GTFT survived at low shares
    (at least 0.0025) in every run.
  - p0: final cooperation at least 0.834, final ALLD at most 0.031. With M = 5, p0 rarely remembers its
    re-meetings (0.25% of new pairs); its mix moved from GTFT towards TFT (TFT 0.257 → 0.332, GTFT 0.420 → 0.345 against rung 6a)
    and its cooperation rose slightly (0.848 → 0.872), the direction the screen gave.
- **Memory diagnostics (reported, no bar; means over runs; every share varied by less than 0.0002 across runs):**

  | Arm | Re-meetings, both remember | One remembers | Neither | Immediate re-pairings | Evictions per individual-step | Replacement deletions per individual-step | Mean memory at end |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test | 0.0065 | 0.0010 | 0.9925 | 0.0050 | 0.095 | 0.0049 | 4.93 (max 5) |
  | Shuffled | 0.0065 | 0.0010 | 0.9925 | 0.0050 | 0.095 | 0.0049 | 4.93 (max 5) |
  | p0 | 0.0025 | 0.00001 | 0.9975 | 0.0005 | 0.992 | 0.0050 | 4.99 (max 5) |

  Re-meeting shares are fractions of newly formed pairs; immediate re-pairings (the former partner of the
  previous step) are a subset of them. The share in which both remember (0.0065) is close to the screen's estimate
  r ≈ 0.0070 for the test arm and equals it in p0 (0.0025). Immediate re-pairings account for most of these
  (0.0050, matching the screen's a = 0.0050). In the control, 0.5% of reads found no other remembered partner and
  read the default (C, C).
- **Reported diagnostics (no bar; ALLC "door" threshold 0.15):** ALLC never reached 0.15 in any arm. The highest
  ALLC share at any point was 0.081 in the test arm and 0.123 in p0. The highest ALLD share at any point in the
  test arm was 0.058.
- **Against the theory screen** (end of 25 turnovers, screen against simulation mean):

  | Arm | Source | ALLC | ALLD | TFT | GTFT | WSLS | Cooperation |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test | Screen (M = 5, r = 0.0070) | 0.043 | 0.007 | 0.068 | 0.700 | 0.182 | 0.816 |
  | Test | Simulation | 0.041 | 0.006 | 0.068 | 0.703 | 0.182 | 0.814 |
  | p0 | Screen (M = 5, r = 0.0025) | 0.048 | 0.007 | 0.334 | 0.342 | 0.269 | 0.874 |
  | p0 | Simulation | 0.050 | 0.008 | 0.332 | 0.345 | 0.265 | 0.872 |
  | Shuffled | Screen (M ≥ 2) | 0.003 | 0.726 | 0.256 | 0.010 | 0.005 | 0.012 |
  | Shuffled | Simulation | 0.003 | 0.727 | 0.254 | 0.011 | 0.005 | 0.013 |

  All three arms match the screen to within 0.005 in every share. In rung 6a (full memory) the control had
  collapsed further than the screen (ALLD 0.780 against 0.726); with redirects confined to at most four recent
  records it lands on the screen's value. This rung was not designed to explain that difference.
- **What it shows:** keeping only the five most recently met partners left the test arm unchanged, and the
  control that redirects reads within that bounded memory again collapsed (0/100 meeting the endpoints).
  In the test arm each step's partner is kept from the previous step 90% of the time, so its record is already in
  memory; a newly formed pair is rarely remembered (0.75% of new pairs) and starts from the default (C, C); with full
  memory the screen puts that at about 95% of new pairs (r = 0.048; rung 6a did not count re-meetings). The result is consistent with reciprocity resting on
  each individual's history with its current partner within an ongoing partnership, not on a long record of
  everyone met. As registered, it does not show that the current partner's record alone suffices (M = 5 still
  keeps up to four former partners).
- **Codex check of this section (2026-12-02, gpt-reserve, medium):** all numbers match the CSV, the log, the
  screen and the rung-6a section. Two wording points (p0 "no longer" remembers re-meetings, where it rarely does;
  the control "removes" cooperation and the current partner "almost always" remembered) were made precise.

## Rung 7a: an energy store (2026-12-02)

- **Pre-registration:** `README.md`, section "Rung 7a", drafted with its theory screen in `7d31b73` (revised per
  Codex review), agreed 2026-12-02 and committed in `0a51509` before any model or runner code. Model, runner and
  tests in `7d9919b` (Codex code review findings fixed before that commit). The run was made at `7d9919b`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung7a_energy_store.run`
  from the repo root (291 min on 16 processes). Seeds 800-899, three arms, rung 6b's configuration frozen at
  `2585b30` plus `baseline_income` = 1.0 and `store_leak` = 0.01 (N = 2,000, 50,000 steps, 25 turnovers, M = 5).
  Every row carries the registered model class and configuration fingerprint (test and shuffled
  `42aff82e18b8e74f`, p0 `2a25083e57983853`). Realized failure rate 0.050 in every arm.
- **Raw output:** `rung7a_energy_store/data/rung7a_replicates.csv`, with the per-row log `rung7a_partial.jsonl`
  and `run.log` (not committed; each row records the commit).
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 0.833 | 0.004 | 0.032 | 0.022 | 0.836 | 0.106 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.011 | 0.771 | 0.003 | 0.213 | 0.009 | 0.005 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 0.877 | 0.004 | 0.039 | 0.335 | 0.365 | 0.257 |

- **Details:**
  - Test: final cooperation between 0.801 and 0.858 (endpoint 0.60), final ALLD at most 0.0075, reciprocal share
    at least 0.909, GTFT at least 0.789. Against rung 6b (current-step payoff): ALLD 0.006 → 0.004, GTFT
    0.703 → 0.836, TFT 0.068 → 0.022, WSLS 0.182 → 0.106, cooperation 0.814 → 0.833.
  - Shuffled: final ALLD between 0.659 and 0.877, final cooperation at most 0.019. It collapsed further than in
    rung 6b (ALLD 0.727 → 0.771).
  - p0: final cooperation at least 0.854, final ALLD at most 0.009; practically rung 6b's mix (cooperation 0.872 →
    0.877).
- **Reported diagnostics (no bar; ALLC "door" threshold 0.15):** ALLC never reached 0.15 in any arm. The highest
  ALLC share at any point was 0.091 in the test arm and 0.111 in p0. The highest ALLD share at any point in the
  test arm was 0.066. Memory diagnostics are rung 6b's to three decimals (test: both remember 0.0065 of new pairs,
  0.095 evictions per individual-step, mean memory at the end 4.93; control default reads 0.5%).
- **The store (reported, no bar; means over runs of the per-run values; every strategy was present at the end of
  every run, ALLD included):**

  | Arm | Quantity | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test | Mean δS at the end | 3.34 | 2.24 | 3.23 | 3.39 | 3.36 |
  | Test | Variance of δS across individuals | 0.188 | 0.072 | 0.141 | 0.149 | 0.165 |
  | Test | Mean last-step π | 2.45 | 1.35 | 2.36 | 2.51 | 2.49 |
  | Test | Variance of last-step π | 1.34 | 1.30 | 1.20 | 0.91 | 0.86 |
  | Shuffled | Mean δS at the end | -0.32 | 1.05 | 1.03 | 0.68 | 0.35 |
  | p0 | Mean δS at the end | 3.47 | 2.46 | 3.52 | 3.51 | 3.51 |

  - In the test arm ALLD's average recent income δS is 1.0-1.15 below the reciprocators' (2.24 against
    3.23-3.39), about the gap in the last step's gift balance (1.35 against 2.36-2.51). The spread of δS across
    individuals within a strategy (variance 0.07-0.19) is 5 to 18 times smaller than that of one step's gift
    balance (0.86-1.34; 5-9 times for the reciprocators, 18 for ALLD). Averaging 100 independent steps would shrink it by a factor of about 200, so most of the
    remaining spread is persistent between individuals (for example the partner of the moment, or the age of the
    store); the run does not separate these.
  - Negative stores occurred only in the control (0.3% of individuals at the end, at most 0.65% in a run; ALLC's mean
    δS there is -0.32, but negative stores were not counted by strategy). The overall range of δS was 0.91-4.23 in the test arm and -0.47-3.70 in the
    control.
  - Adjustment period: 11.2% of the population was younger than 230 updates at a parent draw in every arm (the
    screen's stationary estimate was 10.8%). In the test and p0 arms these young individuals were drawn as parents
    half as often as their share (5.6% and 5.4% of draws): they start at δS = y = 1, below the established
    reciprocators' 3.2-3.5. In the control, where the established population's δS is about 1 as well, they were
    drawn about as often as their share (10.4%).
- **Against the theory screen** (δ = 0.01, current-mix, age-averaged approximation; end of 25 turnovers):

  | Arm | Source | ALLC | ALLD | TFT | GTFT | WSLS | Cooperation |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test | Screen | 0.030 | 0.004 | 0.020 | 0.845 | 0.101 | 0.832 |
  | Test | Simulation | 0.032 | 0.004 | 0.022 | 0.836 | 0.106 | 0.833 |
  | p0 | Screen | 0.038 | 0.004 | 0.338 | 0.363 | 0.257 | 0.877 |
  | p0 | Simulation | 0.039 | 0.004 | 0.335 | 0.365 | 0.257 | 0.877 |
  | Shuffled | Screen | 0.003 | 0.762 | 0.221 | 0.009 | 0.005 | 0.011 |
  | Shuffled | Simulation | 0.003 | 0.771 | 0.213 | 0.009 | 0.005 | 0.011 |

  Every share is within 0.01 of the screen; the largest differences are GTFT in the test arm (0.009 lower) and
  ALLD in the control (0.009 higher). The direction of every change from rung 6b that the screen predicted (fewer
  ALLD and more GTFT in the test arm, more ALLD in the control) appeared in the simulation.
- **What it shows:** when reproduction depends on an energy store averaged over about 100 steps instead of the
  current step's payoff, reciprocity with a persistent partner still beats defection (100/100) and the
  shuffled-memory control still fails (0/100). The store did not weaken the contrast; the test arm ended with
  fewer defectors and more GTFT than in rung 6b. This agrees with the screen's account, in which per-step
  selection gives types with a variable income an extra weight and a store averaging over many steps removes it;
  the run does not test that account directly, and how much of that weight the δ = 0.01 store actually removes
  was not computed. Births do not yet cost energy and energy does not affect survival (rung 7b
  onward).
- **Omission (noted 2026-12-02, after the run):** the ladder's definition asks every rung from 7a on for an
  unconditional-sharing arm and for the donor's energy given and its effect on survival and births. Rung 7a's
  pre-registration registered neither, so this result does not include them; they are added from rung 7b on.
- **Codex check of this section (2026-12-02, gpt-reserve, medium):** numbers checked against the CSV, the log, the
  screen and the rung-6b section. Three points fixed: the variance ratio (5 to 18 times, not 6 to 13), "mostly
  ALLC" for negative stores (not counted by strategy), and "the store largely removes" the extra weight (not
  computed).

## Rung 7b: births that need energy (2026-12-02)

- **Pre-registration:** `README.md`, section "Rung 7b", drafted with its theory screen in `2e49aab` (revised per
  Codex review), agreed 2026-12-02 and committed in `216bad8` before any model or runner code. Model, runner and
  tests in `5322274` (Codex code review findings fixed before that commit). The run was made at `5322274`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung7b_birth_cost.run`
  from the repo root (288 min on 16 processes, below the registered estimate of 5-7 hours). Seeds
  900-999, four arms paired on seed, rung 7a's configuration frozen at `7d9919b` plus `birth_cost` = 100.0.
  Every row carries the registered model class and configuration fingerprint (test and shuffled
  `e0b582bc4f5614e3`, p0 `49208aed4930c62b`, unconditional `2e802ed1294984f9`). Realized failure rate 0.050 in
  every arm. First attempt.
- **Raw output:** `rung7b_birth_cost/data/rung7b_replicates.csv`, with the per-row log `rung7b_partial.jsonl` (not
  committed; each row records the commit). *Housekeeping:* a partial copy of the per-row log, written while the
  run was in progress, was committed by mistake in `c7486fc`; it is removed from the index in the results commit
  and the data folder now has rung 7a's `.gitignore`.
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 0.832 | 0.004 | 0.033 | 0.023 | 0.833 | 0.107 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.004 | 0.987 | 0.003 | 0.005 | 0.003 | 0.003 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 0.877 | 0.004 | 0.039 | 0.338 | 0.358 | 0.262 |
| Unconditional sharing (start 100% ALLC, reported) | 0/100 (no bar) | 0.005 | 0.988 | 0.003 | 0.004 | 0.003 | 0.003 |

- **Details:**
  - Test: final cooperation between 0.806 and 0.852 (endpoint 0.60), final ALLD at most 0.008, reciprocal share
    at least 0.922, GTFT at least 0.778. Practically rung 7a's mix (cooperation 0.833 → 0.832, GTFT 0.836 →
    0.833, ALLD 0.004 → 0.004).
  - Shuffled: final ALLD between 0.978 and 0.992, final cooperation at most 0.008. It collapsed much further than
    in rung 7a (ALLD 0.771 → 0.987); TFT, which held 0.213 there, fell to 0.005 (at most 0.012 in a run).
  - p0: final cooperation at least 0.858, final ALLD at most 0.0085; practically rung 7a's mix.
  - Unconditional sharing: ALLC (1.0 at the start) was replaced by ALLD in every run (final ALLD 0.982-0.995);
    mutant reciprocators did not recover (TFT at most 0.0085 at the end).
- **Births (reported, no bar; means over runs):** in every run, funded births and unmutated self-replacements after an
  eligible draw add up to the 50,000 draws; per arm, 49,974.8-49,975.5 funded births and 24.5-25.2
  self-replacements on average (the expected number of self-replacements is 50,000 × (1 − μ) / N = 24.75). No draw found nobody eligible, so there were no fallback draws and no unfunded births in any run.
- **The barred share** (share of individuals with S < κ at a parent draw; over the run / over the last 10,000
  steps):

  | Arm | ALLC | ALLD | TFT | GTFT | WSLS | All |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test | 0.0005 / 0.0004 | 0.001 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 |
  | Shuffled | 0.93 / 1.00 | 0.38 / 0.46 | 0.24 / 0.75 | 0.19 / 0.99 | 0.22 / 1.00 | 0.35 / 0.47 |
  | p0 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 |
  | Unconditional | 0.10 / 1.00 | 0.34 / 0.42 | 0.51 / 0.84 | 0.63 / 0.98 | 0.48 / 1.00 | 0.30 / 0.43 |

  In the test and p0 arms practically nobody was ever barred. In the control and the unconditional arm, late in
  the run nearly every ALLC, GTFT and WSLS individual was barred, and so were 75-84% of TFT individuals against
  42-46% of ALLD individuals.
- **Donor energy (condition 1 of the ladder's definition; per individual-step over the run, means over runs):**

  | Arm | Quantity | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test | Energy given (c per executed give) | 1.43 | 0 | 1.01 | 1.25 | 1.20 |
  | Test | Energy received (b per gift) | 3.80 | 1.19 | 3.16 | 3.73 | 3.54 |
  | Test | Births per individual-step × N | 0.94 | 0.36 | 0.85 | 1.04 | 0.96 |
  | Shuffled | Energy given | 1.43 | 0 | 0.24 | 0.68 | 0.73 |
  | Shuffled | Energy received | 0.26 | 0.10 | 0.74 | 1.35 | 1.39 |
  | Shuffled | Births per individual-step × N | 0.03 | 1.06 | 0.89 | 0.69 | 0.70 |
  | p0 | Births per individual-step × N | 0.97 | 0.37 | 1.01 | 1.01 | 1.00 |
  | Unconditional | Births per individual-step × N | 0.76 | 1.06 | 0.57 | 0.34 | 0.66 |

  "Births per individual-step × N" is a strategy's funded births divided by its individual-steps, times N; 1
  is the population average. In the test arm every strategy that gives received more than it gave (GTFT: 1.25
  given, 3.73 received), and ALLD, which gives nothing, received 1.19 and had about a third of the average
  birth rate (0.36). Survival does not depend on energy at this rung (death is uniform until rung 9a), so the
  donor's energy affects only its births.
- **The store at the end (mean δS per strategy, means over runs; every strategy present at the end of every run,
  except GTFT in one unconditional run):** test ALLC 3.28, ALLD 2.23, TFT 3.20, GTFT 3.34, WSLS 3.31 (rung 7a:
  2.24-3.39); shuffled ALLC −0.35, ALLD 0.97, TFT 0.99, GTFT 0.67, WSLS 0.33. In the control ALLD and TFT both
  sit just below the eligibility line (δS = δκ = 1) on average. Negative stores occurred only in the control and
  the unconditional arm (0.25% of individuals at the end, at most 0.75% in a run). Adjustment period: young
  individuals (11.2% of the population) were 5.8% of parents in the test arm (5.5% in p0) and 15.1% in the
  control (14.0% in the unconditional arm); in rung 7a's control the share was 10.4%.
- **Against the theory screen** (rung 7a's approximation plus eligibility by type and a first-order cost per
  birth; end of 25 turnovers):

  | Arm | Source | ALLC | ALLD | TFT | GTFT | WSLS | Cooperation |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test | Screen | 0.030 | 0.004 | 0.021 | 0.842 | 0.103 | 0.832 |
  | Test | Simulation | 0.033 | 0.004 | 0.023 | 0.833 | 0.107 | 0.832 |
  | p0 | Screen | 0.039 | 0.004 | 0.338 | 0.362 | 0.258 | 0.877 |
  | p0 | Simulation | 0.039 | 0.004 | 0.338 | 0.358 | 0.262 | 0.877 |
  | Shuffled | Screen | 0.003 | 0.804 | 0.189 | 0.003 | 0.003 | 0.006 |
  | Shuffled | Simulation | 0.003 | 0.987 | 0.005 | 0.003 | 0.003 | 0.004 |
  | Unconditional | Screen | 0.003 | 0.925 | 0.068 | 0.003 | 0.003 | 0.007 |
  | Unconditional | Simulation | 0.003 | 0.988 | 0.004 | 0.003 | 0.003 | 0.005 |

  - Test and p0 arms: every share within 0.01 of the screen, as predicted ("practically unchanged").
  - Control and unconditional arm: the direction was right (a further collapse; sharing lost; ALLC, GTFT and
    WSLS barred), but the size was not. The screen kept TFT at 0.19 in the control and growing to 0.07 in the
    unconditional arm; in the simulation TFT fell to 0.005 and 0.004. The screen treats a type as barred only
    when its mean gift balance is negative, so TFT (mean balance +0.01) and ALLD were never barred in it. In the
    simulation both sit just below the eligibility line on average, so whether an individual is eligible depends
    on fluctuations and on how long ago it paid for its last birth, which the screen drops; the pre-registration
    named this as the screen's main gap for the control. Late in the run TFT individuals were barred more often
    than ALLD individuals (0.75 against 0.46), although their mean δS at the end was slightly higher (0.99 against
    0.97); the run does not show why (the barred shares are averages over the last 10,000 steps, the stores a
    snapshot at the end).
- **What it shows:** when a birth costs the parent the newborn's starting store and only individuals who can pay
  can reproduce, reciprocity with a persistent partner still beats defection (100/100) and the shuffled-memory
  control still fails (0/100). In the test arm the cost changes nothing measurable: reciprocators sit far above
  the line and are almost never barred (barred shares below 0.001), while ALLD reproduces at about a third of
  the average rate. In the shuffled-memory control cooperation ended lower than in rung 7a's control (ALLD 0.987 against 0.771, on fresh seeds; the birth cost
  and eligibility are the registered difference): ALLC, GTFT and WSLS were barred late in the run, and TFT was
  barred more often than ALLD. In the registered unconditional-sharing arm, sharing was not maintained against
  mutant defectors. Together with the failing shuffled-memory control, this is consistent with the test arm's
  sharing depending on memory of the partner. The gift is still an explicit conversion (b > c), food does not
  yet come from the environment (rung 8a), and survival does not yet depend on energy (rung 9a).
- **Post-hoc note (2026-12-02, after this section was written; from the rung-8a screen, not registered):** κ = y /
  δ = 100 is exactly the store at which an individual with a zero gift balance settles. A newborn starts there and,
  with π = 0, stays exactly at κ (eligible); once a give or a payment takes it below κ, its store returns towards κ
  from below without reaching it, so with a zero gift balance it stays barred until a gift lifts it to κ (checked
  in floating point). In the control's ALLD world, with stores at or just below κ, eligibility near the line
  therefore keeps a lasting record of whether the last event that crossed κ was a gain or a loss. This
  is a candidate explanation of TFT being barred more often than ALLD and of the screen's miss in the control. A
  store-only simulation (`rung8a_food/THEORY_SCREEN_RUNG8A.md`, point 6) reproduces the direction (TFT barred
  more often than ALLD) but not the levels. The verdict is unaffected: the test arm never came near the line.
- **Codex check of this section (2026-12-02, gpt-reserve, medium):** numbers checked against the CSV, the screen
  output, the pre-registration and the rung-7a section. Fixed: mean final cooperation (test 0.832, control 0.004),
  the unconditional arm's TFT maximum (0.0085), the birth counts (given as ranges of arm means, not as exact
  counts), "never barred" (almost never), and two causal phrasings (the cost "removes" the rest of cooperation;
  sharing "depends on memory"), now stated as what was observed.

## Rung 8a: food from the environment (2026-12-03)

- **Pre-registration:** `README.md`, section "Rung 8a", drafted 2026-12-02 and revised per Codex review; theory
  screen revised with rung 7b's measured values in `82bf5a1`; agreed by the user and committed in `3eb9227` before
  any model or runner code. Model, runner and tests in `15fbb28` (Codex code review findings fixed before that
  commit). The run was made at `15fbb28`; the two later commits on the branch before this section (`4104109`,
  `5e05954`) change only the README's risk-pooling note.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8a_food.run`
  from the repo root (272 min on 16 processes; registered estimate about 5 hours). Seeds 1000-1099, four arms
  paired on seed, rung 7b's configuration frozen at `5322274` plus `food_per_step` = 2000 and `food_distribution` =
  "random". Every row carries the registered model class and configuration fingerprint (test and shuffled
  `5494452f13fbafbf`, p0 `d97b7e26be360547`, unconditional `fcf682b97f4a9fde`). Realized failure rate 0.050 in
  every arm. First attempt.
- **Raw output:** `rung8a_food/data/rung8a_replicates.csv`, with the per-row log `rung8a_partial.jsonl` (not
  committed; each row records the commit).
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 0.831 | 0.004 | 0.035 | 0.022 | 0.829 | 0.110 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.005 | 0.913 | 0.002 | 0.079 | 0.002 | 0.003 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 0.878 | 0.004 | 0.038 | 0.337 | 0.364 | 0.258 |
| Unconditional sharing (start 100% ALLC, reported) | 4/100 (no bar) | 0.065 | 0.832 | 0.006 | 0.111 | 0.035 | 0.016 |

- **Details:**
  - Test: final cooperation between 0.812 and 0.855 (endpoint 0.60), final ALLD at most 0.0095, reciprocal share
    at least 0.900, GTFT at least 0.790. Practically rung 7b's mix (cooperation 0.832 → 0.831, GTFT 0.833 →
    0.829).
  - Shuffled: final ALLD between 0.849 and 0.958, final cooperation at most 0.0095. TFT held more than in rung 7b
    (0.005 → 0.079, at most 0.144 in a run), less than in rung 7a's control (0.213); ALLD 0.987 → 0.913.
  - p0: final cooperation at least 0.850, final ALLD at most 0.008; practically rung 7b's mix.
  - Unconditional sharing: in every run ALLD first took over from ALLC (maximum ALLD frequency 0.948-0.994). At the end
    ALLD was above 0.5 in 86 runs (above 0.9 in 70); in rung 7b it ended above 0.98 in all 100. In 4 runs (seeds 1032, 1047, 1084,
    1099) reciprocators came back after the maximum (maximum ALLD 0.948-0.968) and the run ended meeting the
    endpoints (final cooperation 0.617-0.767, ALLD 0.012-0.088, reciprocal share 0.864-0.970, mostly TFT and GTFT);
    8 runs ended with cooperation above 0.3, and the median run at 0.006. Mean cooperation over the post-burn-in
    history (from 20% of the run to the end) was at most 0.221 in any run, which indicates that these recoveries
    came late (the history is not saved, so their timing
    is not known more precisely). This arm has no bar and starts from all-ALLC; its recoveries start from a
    defector population, which touches side rung S1's question (reciprocity spreading from rare) but is not a
    registered result.
- **Births (reported, no bar; means over runs):** in every run, funded births and unmutated self-replacements after an
  eligible draw add up to the 50,000 draws (per arm 49,975.4-49,975.6 funded births and 24.4-24.6
  self-replacements on average). No draw found nobody eligible, so there were no fallback draws and no unfunded
  births in any run.
- **Food (reported, no bar):** food per individual-step was 1.000 for every strategy in every arm (means over
  runs between 0.9999 and 1.0002), so food carried no strategy bias. The pooled variance of food per
  individual-step was 0.9992-0.9998 (0.9995 on average, against 1 − 1/N = 0.9995). The food stream is the same
  in all four arms of a seed, so the pooled variance is identical across arms (the per-strategy rates are not,
  since the strategy mix differs). Food units per strategy add up to
  F × steps in every row.
- **The barred share** (share of individuals with S < κ at a parent draw; over the run / over the last 10,000
  steps):

  | Arm | ALLC | ALLD | TFT | GTFT | WSLS | All |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test | 0.0006 / 0.0004 | 0.002 / 0.0005 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 |
  | Shuffled | 0.93 / 1.00 | 0.46 / 0.54 | 0.36 / 0.58 | 0.19 / 0.99 | 0.22 / 1.00 | 0.42 / 0.54 |
  | p0 | 0.000 / 0.000 | 0.0004 / 0.0002 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 |
  | Unconditional | 0.10 / 0.88 | 0.45 / 0.49 | 0.43 / 0.47 | 0.56 / 0.78 | 0.44 / 0.83 | 0.38 / 0.48 |

  In the test and p0 arms practically nobody was ever barred, as in rung 7b. In the control, late in the run,
  TFT and ALLD individuals were now barred about equally often (0.58 and 0.54; rung 7b: 0.75 and 0.46).
- **Donor energy (per individual-step over the run, means over runs):**

  | Arm | Quantity | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test | Energy given (c per executed give) | 1.43 | 0 | 1.01 | 1.25 | 1.20 |
  | Test | Energy received (b per gift) | 3.81 | 1.19 | 3.16 | 3.73 | 3.55 |
  | Test | Births per individual-step × N | 0.94 | 0.35 | 0.85 | 1.04 | 0.96 |
  | Shuffled | Energy given | 1.43 | 0 | 0.16 | 0.68 | 0.73 |
  | Shuffled | Energy received | 0.27 | 0.11 | 0.48 | 1.36 | 1.40 |
  | Shuffled | Births per individual-step × N | 0.04 | 1.06 | 0.95 | 0.69 | 0.70 |
  | p0 | Births per individual-step × N | 0.96 | 0.36 | 1.01 | 1.01 | 1.00 |
  | Unconditional | Births per individual-step × N | 0.76 | 1.05 | 0.98 | 0.50 | 0.69 |

  Test arm: practically rung 7b's values (every giving strategy received more than it gave; ALLD reproduced at
  about a third of the average rate). Shuffled: TFT's birth rate rose from 0.89 in rung 7b to 0.95, still below
  ALLD's 1.06.
- **The store at the end (mean δS per strategy, means over runs):** test ALLC 3.3, ALLD 2.3, TFT 3.2, GTFT 3.3,
  WSLS 3.3 (rung 7b: 2.2-3.3); shuffled ALLC −0.3, ALLD 1.0, TFT 1.0, GTFT 0.7, WSLS 0.3. Negative stores occurred
  only in the control and the unconditional arm (0.23% and 0.16% of individuals at the end, at most 0.5% in a
  run). Adjustment period: young individuals (11.2% of the population) were 5.8% of parents in the test arm
  (5.5% in p0) and 10.4% in the control (10.3% in the unconditional arm; rung 7b 15.1% and 14.0%).
- **Against the theory screen** (`rung8a_food/THEORY_SCREEN_RUNG8A.md`):
  - Test and p0 arms "practically where rung 7b left them": met; every final share within 0.01 of rung 7b's.
  - Control and unconditional arm "move back towards rung 7a's control (more TFT, less ALLD than in rung 7b), by
    an amount the screen does not predict", with the control's cooperation near zero: met in direction. Control
    TFT 0.005 → 0.079 and ALLD 0.987 → 0.913 (rung 7a's control: TFT 0.213, ALLD 0.771), cooperation 0.005.
    Unconditional TFT 0.004 → 0.111 and ALLD 0.988 → 0.832; its mean is pulled by the runs that recovered (median
    final cooperation 0.006).
  - Store-only simulation, control, random income (fixed mix of rung 7b's end): barred ALLD 0.50 and TFT 0.49,
    TFT's birth rate 0.95 against ALLD's 1.01. Simulation, last 10,000 steps: barred ALLD 0.54 and TFT 0.58; birth
    rates over the run TFT 0.95, ALLD 1.06. The screen's main claim, that random food removes most of TFT's
    eligibility disadvantage in the control, is consistent with the run: the gap in barred shares fell from
    +0.29 (TFT more often barred, rung 7b) to +0.04. The levels differ by up to 0.09, and the mixes differ (the
    screen kept rung 7b's end mix fixed).
  - The screen did not anticipate the 4 unconditional runs that recovered from near-total ALLD.
- **What it shows:** when the fixed income is replaced by food units dealt out at random each step (same mean,
  variance about 1 per individual-step), reciprocity with a persistent partner still beats defection (100/100)
  and the shuffled-memory control still fails (0/100). In the test arm the final shares, barred shares and birth rates are practically rung 7b's. In the control, TFT is no longer barred much more often than ALLD and holds 8% instead of 0.5%,
  consistent with the screen's candidate explanation that rung 7b's κ = y / δ knife-edge held TFT down there; the
  run does not establish that cause. In the
  registered unconditional-sharing arm, sharing again was not maintained against mutant defectors, but in 4 of 100
  runs reciprocators re-invaded a population of about 95% ALLD and met the endpoints. The food is still uniform in
  space and in time (lumpy food is rung 8b), the gift is still an explicit conversion (b > c), and survival does
  not yet depend on energy (rung 9a).
- **Codex check of this section (2026-12-03, gpt-reserve, medium):** every number checked against the CSV, the
  screen output, the pre-registration and the rung-7b section; the status lines checked. Fixed: the count of
  unconditional runs still dominated by ALLD at the end (86 above 0.5, not 96), the window of the time-averaged
  cooperation (post-burn-in history, not after step 50,000), which food values are identical across arms (only the
  pooled variance), and two causal phrasings ("changes nothing measurable"; the knife-edge "had been suppressing"
  TFT), now scoped to what was measured and to the screen's candidate explanation.

### Rung 8a, exploratory addendum: how the 4 unconditional runs recovered (2026-12-03, not registered)

- **What was run:** `rung8a_food/explore_recoveries.py` (run from the repo root with
  `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8a_food.explore_recoveries`;
  code committed with this addendum) reran the unconditional arm with the registered configuration and code for the
  4 recovered seeds (1032, 1047, 1084, 1099) and 2 seeds without a recovery (1000, 1001), saving strategy shares and,
  per strategy, the mean δS and the share with S < κ every 100 steps. All 6 reruns reproduced their recorded final
  shares exactly. Raw output: `rung8a_food/data/explore_recoveries.npz` (not committed).
- **Course of a recovery** (the same in all 4 runs):
  1. ALLD took over from ALLC and peaked at 0.948-0.967 between steps 16,700 and 21,700.
  2. TFT then rose slowly from about 0.02 to about 0.13 over 10,000-15,000 steps. While TFT was between 0.02 and
     0.10, its mean δS was only 0.007-0.017 above ALLD's and the two were barred about equally often (TFT
     0.46-0.50, ALLD 0.51-0.52): close to neutral.
  3. With TFT between 0.10 and 0.15, its mean δS was 0.042-0.049 above ALLD's and it was barred clearly less
     often (0.36 against 0.49-0.50). Reciprocators passed 0.2 between steps 29,200 and 37,500 and 0.5 between steps
     34,700 and 42,700; GTFT and WSLS followed TFT, and ALLD fell to 0.01-0.09 by the end.
- **Without a recovery** (seeds 1000 and 1001): ALLD reached 0.95 by step 10,000-15,000 and stayed at 0.96-0.99;
  TFT stayed at 0.00-0.03 throughout.
- **Reading (post hoc, 4 + 2 runs):** the recoveries look like slow, nearly neutral growth of TFT in an ALLD
  population up to roughly 0.10-0.13, after which TFT pairs meet often enough for TFT to gain an advantage that
  grows with its share. This is consistent with rung 7b's knife-edge having blocked the first phase (in rung 7b's
  unconditional arm TFT was barred 0.84 of the time late in the run, ALLD 0.42), but it was not tested. The
  addendum does not change rung 8a's verdict and is not a test of spread from rare (side rung S1).

## Rung 8b: lumpy food (2026-12-03)

- **Pre-registration:** `README.md`, section "Rung 8b", drafted 2026-12-03 with its theory screen
  (`rung8b_lumpy_food/THEORY_SCREEN_RUNG8B.md`), revised per Codex review and a targeted re-review, committed in
  `fb78efc` and agreed by the user the same day before any model or runner code. Model, runner and tests in
  `1b4d8e1` (Codex code review and targeted re-review findings fixed before that commit); `f6492db` adds only the
  ignored `data/` folder. The run was made at `f6492db`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8b_lumpy_food.run`
  from the repo root (328 min on 16 processes; measured estimate 4.8-5 hours). Seeds 1100-1199, four arms paired
  on seed, rung 8a's configuration frozen at `15fbb28` plus `catch_size` = 20. Every row carries the registered model
  class and configuration fingerprint (test and shuffled `d0a70ea4fa579536`, p0 `f64377d28be08b91`, unconditional
  `8f49643523e184ca`). Realized failure rate 0.050 in every arm. All 400 rows passed validation. First attempt.
- **Raw output:** `rung8b_lumpy_food/data/rung8b_replicates.csv` and the per-row log
  `rung8b_lumpy_food/data/rung8b_row_log.jsonl` (joint gift-store histograms and thinned share history; both
  committed). The run log and `rung8b_partial.jsonl` are not committed.
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 0.831 | 0.004 | 0.032 | 0.023 | 0.831 | 0.111 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.007 | 0.825 | 0.003 | 0.166 | 0.003 | 0.003 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 0.878 | 0.004 | 0.040 | 0.334 | 0.370 | 0.252 |
| Unconditional sharing (start 100% ALLC, reported) | 2/100 (no bar) | 0.045 | 0.851 | 0.004 | 0.106 | 0.027 | 0.012 |

- **Details:**
  - Test: final cooperation between 0.807 and 0.861 (endpoint 0.60), final ALLD at most 0.008, reciprocal share at
    least 0.908, GTFT at least 0.764. Every mean final share within 0.004 of rung 8a's (cooperation 0.831 in both,
    GTFT 0.829 → 0.831).
  - Shuffled: final ALLD between 0.696 and 0.928, final cooperation at most 0.012. TFT held more than in rung 8a
    (0.079 → 0.166, at most 0.293 in a run; rung 8a at most 0.144), ALLD 0.913 → 0.825. Mean ALLD in the thinned
    history rose through the run (0.55 at step 10,000, 0.74 at 20,000, 0.83 at 50,000).
  - p0: final cooperation at least 0.860, final ALLD at most 0.008; every mean final share within 0.007 of
    rung 8a's.
  - Unconditional sharing: in every run ALLD first took over from ALLC (maximum ALLD frequency 0.943-0.991). At the
    end ALLD was above 0.5 in 92 runs (rung 8a: 86) and above 0.9 in 63 (rung 8a: 70); the reciprocal share was
    above 0.5 in 8 runs (rung 8a: 14), above 0.2 in 17 (rung 8a: 24) and above 0.1 in 37 (rung 8a: 30). 2 runs
    (seeds 1102 and 1158) met the endpoints (final cooperation 0.748 and 0.634, ALLD 0.018 and 0.087); 5 ended with
    cooperation above 0.3; the median run ended at 0.008.
- **Course of the recoveries (thinned history, post-replacement shares every 1,000 steps; reported, no bar):** in the
  17 runs whose reciprocal share passed 0.2, ALLD peaked at 0.946-0.981 between steps 17,000 and 25,000.
  Reciprocators (mostly TFT) then passed 0.1 between steps 25,000 and 43,000 and 0.2 between steps 32,000 and
  50,000. In 8 runs they passed 0.5 (between steps 38,000 and 50,000), GTFT following TFT; the other 9 ended with
  reciprocators at 0.22-0.48, mostly TFT, and cooperation at most 0.13. The two runs that met the endpoints are the
  two with the earliest crossings of 0.5 (steps 38,000 and 44,000). This is the course described in rung 8a's
  addendum for its 4 recovered runs (peak at 16,700-21,700, 0.2 at 29,200-37,500, 0.5 at 34,700-42,700, at a
  resolution of 100 steps there and 1,000 here).
- **Births (reported, no bar; means over runs):** funded births and unmutated self-replacements after an eligible
  draw add up to the 50,000 draws in every run (per arm 49,975.1-49,975.6 funded births and 24.4-24.9
  self-replacements on average). No draw found nobody eligible, so there were no fallback draws and no unfunded
  births in any run.
- **Food (reported, no bar):** food units per strategy are multiples of 20 and add up to F × steps in every row.
  Food per individual-step was 1.000 for every strategy in every arm (means over runs between 0.9992 and 1.0005;
  single runs between 0.978 and 1.021, wider than in rung 8a since each unit now comes in a catch of 20), so food
  carried no strategy bias. The pooled variance of food per individual-step was 19.984-19.997 (19.991 on average,
  against L (1 − 1/N) = 19.990; rung 8a: 0.9995). As in rung 8a the food stream, and so the pooled variance, is
  identical in the four arms of a seed.
- **The barred share** (share of individuals with S < κ at a parent draw; over the run / over the last 10,000
  steps):

  | Arm | ALLC | ALLD | TFT | GTFT | WSLS | All |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test | 0.0009 / 0.0006 | 0.007 / 0.003 | 0.001 / 0.0003 | 0.0002 / 0.0001 | 0.0003 / 0.0001 | 0.0003 / 0.0002 |
  | Shuffled | 0.92 / 1.00 | 0.49 / 0.55 | 0.42 / 0.57 | 0.23 / 0.85 | 0.25 / 0.96 | 0.45 / 0.56 |
  | p0 | 0.0001 / 0.0001 | 0.001 / 0.001 | 0.0001 / 0.0001 | 0.0001 / 0.0001 | 0.0001 / 0.0001 | 0.0001 / 0.0001 |
  | Unconditional | 0.11 / 0.92 | 0.48 / 0.54 | 0.48 / 0.49 | 0.56 / 0.68 | 0.47 / 0.82 | 0.42 / 0.53 |

  In the test and p0 arms practically nobody was ever barred; ALLD in the test arm somewhat more often than in
  rung 8a (late 0.003 against 0.0005). In the control, late in the run, GTFT and WSLS were barred less often than in
  rung 8a (0.85 and 0.96 against 0.99 and 1.00); ALLD and TFT about as in rung 8a (0.55 and 0.57 against 0.54 and
  0.58).
- **Donor energy (per individual-step over the run, means over runs):**

  | Arm | Quantity | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test | Energy given (c per executed give) | 1.43 | 0 | 1.01 | 1.25 | 1.20 |
  | Test | Energy received (b per gift) | 3.80 | 1.19 | 3.16 | 3.73 | 3.55 |
  | Test | Births per individual-step × N | 0.93 | 0.35 | 0.85 | 1.04 | 0.96 |
  | Shuffled | Energy given | 1.43 | 0 | 0.13 | 0.67 | 0.73 |
  | Shuffled | Energy received | 0.29 | 0.13 | 0.40 | 1.29 | 1.37 |
  | Shuffled | Births per individual-step × N | 0.05 | 1.06 | 0.98 | 0.70 | 0.70 |
  | p0 | Births per individual-step × N | 0.96 | 0.36 | 1.01 | 1.01 | 1.00 |
  | Unconditional | Births per individual-step × N | 0.76 | 1.05 | 1.03 | 0.62 | 0.66 |

  Test arm: every birth rate within 0.01 of rung 8a's. Shuffled: TFT's birth rate rose from 0.95 in rung 8a to
  0.98, still below ALLD's 1.06; GTFT and WSLS practically unchanged (0.69 → 0.70, 0.70 → 0.70).
- **The store at the end (mean δS per strategy, means over runs):** test ALLC 3.3, ALLD 2.2, TFT 3.2, GTFT 3.3,
  WSLS 3.3, as in rung 8a; shuffled ALLC −0.3, ALLD 1.0, TFT 1.0, GTFT 0.7, WSLS 0.3, as in rung 8a. Negative stores occurred only in the control and the unconditional
  arm (0.27% and 0.17% of individuals at the end, at most 0.55% in a run; rung 8a 0.23% and 0.16%). Young
  individuals (11.2% of the population) were 5.8% of parents in the test arm (5.5% in p0) and 10.1% in the control
  (9.9% in the unconditional arm; rung 8a 10.4% and 10.3%).
- **Stores at gifts (reported, no bar; pooled over the runs of an arm, every executed give):**

  | Arm | Gifts per run | Donor store mean (sd) | Recipient store mean (sd) | Correlation | Donor < κ | Recipient < κ | Either outside [0, 1,000) |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test | 2.42 × 10⁸ | 327 (52) | 327 (53) | 0.05 | 0.0002 | 0.0002 | 1.3 × 10⁻⁸ |
  | Shuffled | 2.05 × 10⁷ | 163 (78) | 190 (66) | 0.39 | 0.20 | 0.09 | 0.030 |
  | p0 | 2.62 × 10⁸ | 345 (52) | 344 (52) | 0.02 | 0.0001 | 0.0001 | 0 |
  | Unconditional | 5.10 × 10⁷ | 280 (124) | 309 (99) | 0.59 | 0.12 | 0.03 | 0.036 |

  (Shares below κ from the joint histogram, whose bins of 25 store units have an edge at 100.) All stores at
  gifts lay below 1,000 (largest 727), so the gifts outside [0, 1,000) are all gifts with a negative store:
  304 gifts in 10 test runs (smallest store −11.7), none in p0, 3.0% of the control's gifts and 3.6% of the
  unconditional arm's (smallest −139). In the test and p0 arms gifts went between individuals with stores about
  2.3 κ above the bar (means 327-345), and practically never to an individual below it; in the control and the unconditional arm
  donor and recipient stores were positively correlated and donors were more often below κ than recipients.
- **Against the theory screen** (`rung8b_lumpy_food/THEORY_SCREEN_RUNG8B.md`):
  - Test and p0 arms "practically where rung 8a left them": met; every mean final share within 0.007 of rung 8a's,
    birth rates within 0.01. Screen, test arm at L = 20: barred at most 0.003 (ALLD), birth rates changed by at
    most about 0.04; measured late barred ALLD 0.003, birth rates changed by at most 0.01.
  - Control "fails its endpoints again (cooperation stays near zero), with a further small loosening for the giving
    types": met (0/100, cooperation 0.007). The screen's late barred shares at L = 20 (fixed mix of rung 8a's end)
    match the measured ones closely: ALLD 0.56 against 0.55, TFT 0.57 against 0.57, GTFT 0.86 against 0.85, WSLS
    0.98 against 0.96. TFT's birth rate 0.98 (screen 0.98) against ALLD's 1.06 (screen 1.01). The screen's birth
    rates for GTFT and WSLS (0.01 → 0.33 and 0.00 → 0.03) do not match the measured ones, which were already about
    0.7 in rung 8a and did not change. The screen leaves out mutation, partners, memory and selection between
    types; which of these accounts for the gap was not tested. The loosening appeared as more TFT
    (0.079 → 0.166), not as more GTFT or WSLS.
  - Unconditional arm: no prediction was made. The conjecture that lumpy food brings more recoveries than rung 8a is
    not supported: 2 runs met the endpoints (rung 8a: 4) and 8 ended with reciprocators above 0.5 (rung 8a: 14),
    while more runs ended with reciprocators above 0.1 (37 against 30). These counts point in mixed directions,
    come from different seed sets and have no registered comparison, so they alone do not establish a difference
    between the rungs.
- **What it shows:** when the same mean food arrives as catches of 20 units (food variance per individual-step 20
  instead of 1), reciprocity with a persistent partner still beats defection (100/100) and the shuffled-memory
  control still fails (0/100). In the test and p0 arms the mean final shares and birth rates moved by at most 0.007 and 0.01,
  and gifts there practically never reached an individual below the eligibility bar: the reciprocators' stores sat
  far above κ, and the larger food variance did not measurably affect their eligibility or reproduction in these
  runs. In the control, TFT held about twice as large a
  share as in rung 8a (0.17 against 0.08), and the store-only screen reproduced the control's late barred shares.
  In the registered unconditional-sharing arm sharing again was not maintained, and recoveries from near-total ALLD
  followed the course seen in rung 8a's addendum, and were not more frequent by these counts. Lumpy food does not yet give sharing a benefit of its
  own: gifts still create energy (b > c), are not tied to the recipient's state, and survival does not depend on
  energy (rungs 9a and 9b). The recorded joint distribution of donor and recipient stores at gifts is the input
  for that later screen.
- **Codex check of this section (2026-12-03, gpt-reserve, medium):** every number rerun from the CSV and the per-row
  log (histograms and history timings reproduced); the status lines checked. Fixed: the p0 tolerance (within 0.007,
  not 0.006), the store level at gifts (about 2.3 κ above the bar, not three), the explanation of the screen's
  GTFT/WSLS birth-rate mismatch (now left open, since the screen leaves out mutation, partners, memory and
  selection), the comparison of recovery counts with rung 8a (no difference established, rather than "not clearly
  different"), and the summary sentence, now scoped to shares and birth rates (the food variance itself changed
  twentyfold) and to what was measured. It also noted that the raw files were not yet in git; they are committed
  with this section.

## Rung 9a: starvation (2026-12-04)

- **Pre-registration:** `README.md`, section "Rung 9a", drafted 2026-12-03 with its theory screen
  (`rung9a_starvation/THEORY_SCREEN_RUNG9A.md`), revised per Codex review and a targeted re-review, committed in
  `6718023` and agreed by the user the same day before any model or runner code. Model, runner and tests in
  `7695196` (Codex code review and targeted re-review findings fixed before that commit). The run was made at
  `7695196`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9a_starvation.run`
  from the repo root (777 min on 16 processes; measured estimate about 9 hours. The runs of the arms scheduled
  first took about 13 min each, those scheduled later 18-28 min; the cause was not investigated). Seeds 1200-1299,
  six arms paired on seed, rung 8b's configuration frozen at `f6492db` plus `starvation_line` = 25 and
  `eligibility_margin` = 25 (margin-only arms: `starvation_line` = None). Every row carries the registered model
  class and configuration fingerprint (test and shuffled `8031a1f955056b65`, p0 `e471cc487b5f66b3`, unconditional
  `a289aae053a8026b`, both margin-only arms `b6dd2aed45f538da`). Realized failure rate 0.050 in every arm. All 600
  rows passed validation. First attempt.
- **Raw output:** `rung9a_starvation/data/rung9a_replicates.csv` and the per-row log
  `rung9a_starvation/data/rung9a_row_log.jsonl` (joint gift-store histograms and thinned share history; both
  committed in `a92f6b0`). The run log and `rung9a_partial.jsonl` are not committed.
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS | Starvation deaths per run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 0.832 | 0.004 | 0.032 | 0.024 | 0.831 | 0.109 | 0.9 |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.002 | 0.859 | 0.000 | 0.139 | 0.001 | 0.000 | 18,076 |
| p0 (persistence 0, reported) | 100/100 (no bar) | 0.876 | 0.004 | 0.037 | 0.339 | 0.364 | 0.256 | 0.09 |
| Unconditional sharing (start 100% ALLC, reported) | 42/100 (no bar) | 0.377 | 0.438 | 0.017 | 0.194 | 0.267 | 0.085 | 14,859 |
| Margin-only test (σ None, m 25, reported) | 100/100 (no bar) | 0.831 | 0.004 | 0.032 | 0.026 | 0.833 | 0.106 | 0 |
| Margin-only control (σ None, m 25, reported) | 0/100 (no bar) | 0.006 | 0.856 | 0.003 | 0.136 | 0.003 | 0.003 | 0 |

- **Details:**
  - Test: final cooperation between 0.804 and 0.852 (endpoint 0.60), final ALLD at most 0.008, reciprocal share at
    least 0.913. Every mean final share within 0.003 of rung 8b's (cooperation 0.831 → 0.832, GTFT 0.831 in both,
    WSLS 0.111 → 0.109).
  - Shuffled: final ALLD between 0.754 and 0.946, final cooperation at most 0.004.
  - p0: final cooperation at least 0.848, final ALLD at most 0.011; every mean final share within 0.006 of
    rung 8b's.
  - Margin-only arms: met-counts and mean final shares as in the starvation arms of the same type (below).
  - Unconditional sharing: 42 runs met the endpoints (final cooperation 0.605-0.830, ALLD 0.002-0.081). At the
    end ALLD was above 0.5 in 43 runs (rung 8b: 92) and above 0.9 in 33 (rung 8b: 63); the reciprocal share was
    above 0.5 in 57 runs (rung 8b: 8), above 0.2 in 60 (17) and above 0.1 in 67 (37). Median final cooperation 0.400
    (rung 8b: 0.008).
- **Starvation (reported, no bar; per run, means over runs unless pooled):**

  | Arm | Deaths per run | Per step | Steps with ≥ 1 | Share of all deaths | Realized turnovers | Refills funded / unfunded |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test | 0.9 (0-3; 60 runs with any) | 0.00002 | 0.9 | 0.00002 | 25 | 0.9 / 0 |
  | Shuffled | 18,076 (17,374-18,744) | 0.36 | 14,903 | 0.27 | 34 | 18,076 / 0 |
  | p0 | 0.09 (9 runs with one) | < 0.00001 | 0.09 | < 0.00001 | 25 | 0.09 / 0 |
  | Unconditional | 14,859 (6,734-19,009) | 0.30 | 12,048 | 0.23 | 32 | 14,859 / 0 |

  - No refill was unfunded in any run: whenever someone starved, someone had S ≥ κ + σ. Refill mutations were
    about 1% of refills (shuffled 180 per run, unconditional 150), as in the usual replacement.
  - **By strategy** (strategy at death; pooled starvations per individual-step × N; share of the arm's
    starvations):

    | Arm | ALLC | ALLD | TFT | GTFT | WSLS |
    | --- | --- | --- | --- | --- | --- |
    | Shuffled, rate | 12.2 | 0.37 | 0.34 | 0.25 | 0.32 |
    | Shuffled, share | 0.009 | 0.71 | 0.23 | 0.026 | 0.026 |
    | Unconditional, rate | 0.16 | 0.37 | 0.14 | 0.055 | 0.20 |
    | Unconditional, share | 0.078 | 0.86 | 0.041 | 0.009 | 0.013 |

    In the control an ALLC individual starved about 33 times as often as an ALLD individual; TFT, GTFT and WSLS
    about as often as ALLD. ALLD, the most common type, accounted for most starvation deaths in both arms.
  - **Starvation and refills by strategy, net** (refill births by parent strategy minus starvation deaths, per
    run; mutation ignored): shuffled ALLC −157, ALLD +1,004, TFT −13, GTFT −404, WSLS −431; unconditional ALLC
    −1,034, ALLD +1,163, TFT +137, GTFT −102, WSLS −164. The refill parents were mostly ALLD (shuffled 0.77,
    unconditional 0.94), TFT next (0.23 and 0.05).
  - **Who starved (condition 1 of the definition; associations only):** in the control, 6.9% of the starving
    individuals had executed a give in that step, and practically all of these had a negative gift balance in it
    (123,857 of 123,986 over the arm); in the unconditional arm 10.4%. Mean age at starvation about 1,500 steps; 12-13% of the
    starving individuals were below the adjustment age of 230 steps. In the test arm the 86 starvations (60 runs) were mostly of young individuals
    (92% below 230 steps, median per-run mean age 41), 45% with a negative gift balance in that step. The 9 in the
    p0 arm were all of individuals 4-15 steps old with a negative gift balance in that step. The counters do not
    record whether a starving individual had recently paid for a birth.
- **Comparison of each starvation arm with its margin-only arm** (paired on seed):
  - Test against margin-only test: 40 of the 100 seeds had no starvation, and their runs are identical to the
    margin-only runs (as registered: a step without starvation uses rung 8b's draws). Across all 100 seeds the mean
    differences in final shares are at most 0.003 (cooperation +0.0006, GTFT −0.0016, WSLS +0.0025; largest
    single-run difference 0.079 in GTFT, from a different trajectory after a starvation).
  - Shuffled against margin-only control: mean final ALLD +0.004 (sd of the paired differences 0.05), TFT +0.003
    (0.05); cooperation −0.004 (0.002), GTFT −0.002 (0.002), and ALLC, GTFT and WSLS end at 0.000-0.001 instead of
    0.003. Starvation thinned out the residual giving types in the control without changing the ALLD/TFT split.
  - There is no margin-only unconditional arm.
- **Against rung 8b** (different seeds, 1100-1199; unpaired):
  - The control's shift from rung 8b (ALLD 0.825 → 0.859, TFT 0.166 → 0.139) is matched by the margin-only control
    (0.856, 0.136), so it is the shift the higher bar gives without starvation.
  - Late barred shares (S < κ + m now, S < κ in rung 8b): control ALLD 0.55 → 0.84, TFT 0.57 → 0.84; margin-only
    control 0.81 and 0.82. Test arm all types 0.0002 → 0.006 (ALLD 0.003 → 0.018), the same in margin-only test.
- **Course of the unconditional arm (thinned history, every 1,000 steps; reported, no bar):**

  | | Rung 9a | Rung 8b |
  | --- | --- | --- |
  | ALLC below 0.10 (median step, range) | 9,000 (7,000-13,000) | 13,000 (11,000-15,000) |
  | ALLD peak (median step, range) | 12,000 (9,000-33,000) | 22,000 (17,000-47,000) |
  | Runs with reciprocators above 0.1 after the peak (median step) | 67 (35,000) | 37 (43,000) |
  | above 0.2 | 60 (36,500) | 17 (44,000) |
  | above 0.5 | 57 (39,000) | 8 (46,000) |
  | Mean ALLC / ALLD / reciprocal share at step 10,000 | 0.04 / 0.93 / 0.03 | 0.27 / 0.69 / 0.04 |
  | at step 30,000 | 0.000 / 0.88 / 0.12 | 0.003 / 0.96 / 0.04 |
  | at step 50,000 | 0.02 / 0.44 / 0.55 | 0.004 / 0.85 / 0.14 |

  ALLD took over from ALLC in every run (maximum ALLD frequency 0.959-0.998), as in rung 8b, but ALLC fell below
  0.10 about 4,000 steps earlier, and after ALLD's peak reciprocators passed 0.1, 0.2 and 0.5 in more runs and
  earlier. Within the arm, runs that met the endpoints had fewer starvation deaths (11,278 against 17,452 per run;
  correlation of a run's starvation deaths with its final cooperation −0.93), which is what an ALLD-dominated
  population with stores near the bar gives and says nothing about cause. The rise from 2/100 to 42/100 comes with
  both starvation and the margin, against different seeds; this run does not separate them (no margin-only
  unconditional arm). Starvation removed ALLC: 1,159 ALLC starvations per run, against 125 refills with an ALLC
  parent (mean ALLC share 0.000 from step 15,000 to 30,000).
- **Births (reported, no bar; usual replacement only; means over runs):** funded births and unmutated
  self-replacements after an eligible draw add up to the 50,000 draws in every run (49,974-49,976 funded births
  per arm on average). In seeds 1213 and 1258, in every arm, the first parent draw found nobody eligible (all
  stores start at 100, below the bar of 125, and no store reached it in the first step), giving one fallback draw
  and one unfunded birth; there were no other fallback draws. Births per individual-step × N:

  | Arm | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- |
  | Test | 0.93 | 0.35 | 0.85 | 1.04 | 0.96 |
  | Shuffled | 0.21 | 1.03 | 0.97 | 0.75 | 0.82 |
  | p0 | 0.96 | 0.36 | 1.01 | 1.01 | 1.00 |
  | Unconditional | 0.86 | 1.00 | 1.04 | 1.03 | 1.19 |
  | Margin-only test | 0.93 | 0.35 | 0.85 | 1.04 | 0.96 |
  | Margin-only control | 0.03 | 1.06 | 0.97 | 0.67 | 0.68 |

  Test and p0: within 0.01 of rung 8b's. Young individuals (11.2% of the population) were 5.7% of parents in the
  test arm (5.4% in p0); in the control 14.9% of the population and 12.9% of parents (margin-only control 11.2% and
  9.3%).
- **Food (reported, no bar):** food per individual-step 1.000 for every strategy in every arm (means over runs
  between 0.9992 and 1.0014; single runs between 0.906 and 1.077 in the control, 0.967-1.021 elsewhere); pooled
  variance 19.99 in every arm.
- **The store at the end (mean δS per strategy, means over runs):** test and margin-only test ALLC 3.3, ALLD 2.3,
  TFT 3.2, GTFT 3.3, WSLS 3.3 (rung 8b the same within 0.1); control ALLC 0.6, ALLD 1.0, TFT 0.9, GTFT 0.8, WSLS
  0.7; margin-only control ALLC −0.3, ALLD 1.0, TFT 1.0, GTFT 0.7, WSLS 0.3; unconditional 1.5 (ALLD) to 2.5
  (ALLC). Negative stores at the end occurred only in the margin-only control (0.26% of individuals, at most 0.55%
  in a run); in the starvation arms every store at the end was at least 25.
- **Stores at gifts (reported, no bar; pooled over the runs of an arm, every executed give):**

  | Arm | Gifts per run | Donor store mean (sd) | Recipient store mean (sd) | Correlation | Donor < κ | Recipient < κ | Recipient < κ + m |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test | 2.42 × 10⁸ | 327 (52) | 327 (52) | 0.05 | 0.0002 | 0.0002 | 0.007 |
  | Shuffled | 1.51 × 10⁷ | 187 (63) | 204 (63) | 0.27 | 0.10 | 0.047 | 0.11 |
  | p0 | 2.61 × 10⁸ | 344 (52) | 344 (52) | 0.02 | 0.0001 | 0.0001 | 0.006 |
  | Unconditional | 6.44 × 10⁷ | 310 (81) | 318 (81) | 0.42 | 0.016 | 0.009 | 0.026 |
  | Margin-only test | 2.42 × 10⁸ | 327 (52) | 327 (52) | 0.05 | 0.0002 | 0.0002 | 0.007 |
  | Margin-only control | 1.93 × 10⁷ | 166 (78) | 192 (66) | 0.39 | 0.19 | 0.082 | 0.17 |

  (Shares from the joint histogram, bins of 25 store units with edges at 100 and 125.) In the starvation arms no
  gift involved a store below 25 (smallest 25.0); every store was below 1,000 (largest 725). In the margin-only
  arms, as in rung 8b, some gifts involved negative stores (test 2.2 × 10⁻⁹ of gifts, smallest −11.5; control
  3.2%, smallest −136).
- **Against the theory screen** (`rung9a_starvation/THEORY_SCREEN_RUNG9A.md`, eligibility S ≥ κ + σ, σ = 25):
  - Test and p0 "practically where rung 8b left them (no starvation; barred shares up to about 0.02)": met; mean
    final shares within 0.006 of rung 8b's, at most 3 starvations in a run, late barred shares 0.006 (ALLD 0.018;
    screen 0.006-0.017). Screen: ALLD birth rate 0.348 → 0.333; measured 0.348 (rung 8b 0.35).
  - Control "expected to fail again": the endpoint rule's control bar is met (0/100, bar ≤ 20/100). The predicted
    higher starvation risk per individual for the giving types was only partly supported (below). Starvation deaths 0.36 per step (screen 0.45 extra deaths per
    step); ALLD's share of them 0.71 (screen about 0.60). Pooled rates per individual-step × N: ALLD 0.37 (screen
    0.33), TFT 0.34 (0.38), ALLC 12.2 (28.0), GTFT 0.25 (3.2), WSLS 0.32 (11.0). The screen's "much higher
    starvation risk per individual for the giving types" held for ALLC (about 33 times ALLD's rate) but not for GTFT
    and WSLS, which starved about as often as ALLD. The screen held the mix fixed at rung 8b's end mix and drew
    gift balances independently each step; which of its omissions accounts for the gap was not tested. Late
    barred shares of ALLD and TFT 0.84 and 0.84 (screen about 0.83); the margin-only control gives 0.81 and 0.82,
    so most of the rise from rung 8b's 0.55 comes with the bar, not with starvation.
  - Unconditional arm and margin-only arms: no prediction was made.
- **What it shows:** with a starvation line at 25 (a quarter of a newborn's store) and a birth bar raised to
  κ + 25, reciprocity with a persistent partner still beats defection (100/100) and the shuffled-memory control
  still fails (0/100). In the test and p0 arms starvation practically did not occur (at most 3 deaths in a run of
  50,000 steps), and the results closely match those of the margin-only arms (mean final shares within about 0.003); reciprocators' stores at gifts sat about
  300 units above the line (means 327-344). In the control, starvation made up about a quarter of all deaths and fell on ALLC at
  a much higher rate per individual; its effect on the final mix, against the paired margin-only control, was
  to reduce the small residual ALLC, GTFT and WSLS shares further. In the registered unconditional-sharing arm the course
  changed: ALLC was removed sooner, ALLD peaked earlier, and reciprocators recovered in more runs (42/100 met the
  endpoints, rung 8b 2/100). Whether starvation, the higher bar, or the different seeds account for that change is
  not separated by this run. Gifts still create energy (b > c) and are not tied to the recipient's state, so the
  test arm does not yet show sharing that helps a recipient survive; starvation did not reach the test arm's
  population at all. That is the subject of rung 9b (conserved transfer).
- **Codex check of this section (2026-12-04, gpt-reserve, medium):** every number rerun from the CSV, the per-row
  log (histograms and history timings) and rung 8b's data; the verdict and the registered criteria checked. Fixed:
  the paired test/margin-only difference (at most 0.003 with WSLS, not 0.002), "equal" to "closely match" for the
  test arm against the margin-only test arm, "remove" to "reduce" for the control's residual giving types, the
  control's screen prediction split into the endpoint bar (met) and the per-type starvation risk (partly
  supported), and the age sentence (12-13% of starving individuals below 230 steps, not a mean age).

## Rung 9a addendum: what changed the unconditional arm (2026-12-04)

- **Pre-registration:** `README.md`, section "Rung 9a addendum", drafted after rung 9a's result and revised per a
  Codex review and a targeted re-review (`bc2b57a`), agreed by the user the same day before any runner code.
  Runner and tests in `a6673a7` (Codex code review and targeted re-review findings fixed before that commit). The
  run was made at `a6673a7`. **Exploratory:** the starvation-and-bar cell had already been inspected; rung 9a's
  verdict does not depend on this addendum.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9a_starvation.addendum`
  from the repo root (202 min for 201 runs on 16 processes, with another project's run on the same machine;
  measured estimate 3 hours unloaded, up to 5-6 hours loaded). Seeds 1200-1299, two new arms of rung 9a's frozen
  unconditional configuration: `baseline_unconditional` (σ None, m 0, rung 8b's model) and
  `margin_only_unconditional` (σ None, m 25). Python 3.11.13, NumPy 2.3.3 recorded in every row. Realized failure
  rate 0.050 in both arms. All 200 new rows passed validation (no starvation and no refills in either arm). First
  attempt.
- **Checks before the analysis:** all 52 imported repository files unchanged from `7695196`; rung 9a's CSV and row
  log byte-identical to `a92f6b0`, with exactly one unconditional record per seed (run commit `7695196`,
  fingerprint `a289aae053a8026b`); 300 unique cell/seed records. The reproduction check, a full rerun of rung 9a's
  unconditional arm for seed 1200, gave a row and log entry identical to the committed ones.
- **Raw output:** `rung9a_starvation/data/rung9a_addendum_replicates.csv`, the per-row log
  `rung9a_starvation/data/rung9a_addendum_row_log.jsonl` and the analysis
  `rung9a_starvation/data/rung9a_addendum_analysis.json` (with the pinned file list). The run log and
  `rung9a_addendum_partial.jsonl` are not committed.

| Cell (σ, m) | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Neither (None, 0), rung 8b's model | 0/100 | 0.041 | 0.846 | 0.004 | 0.116 | 0.023 | 0.010 |
| Bar only (None, 25) | 4/100 | 0.084 | 0.778 | 0.006 | 0.143 | 0.053 | 0.021 |
| Starvation and bar (25, 25), rung 9a | 42/100 | 0.377 | 0.438 | 0.017 | 0.194 | 0.267 | 0.085 |

- **Decomposition of the historical difference** (42/100 against rung 8b's 2/100 on seeds 1100-1199):
  42 − 2 = (0 − 2) + (4 − 0) + (42 − 4), so seed-set variation of the baseline −2, the bar contrast +4, and the
  starvation contrast given the bar +38. The −2 compares different seeds and is not tested.
- **Registered comparisons** (paired on seed; g = failure → success, l = success → failure; exact two-sided
  McNemar, Holm across the two):

  | Comparison | Both met | Neither | g | l | Difference in met rate | p | p (Holm) |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Bar: neither → bar only | 0 | 96 | 4 | 0 | +0.04 | 0.125 | 0.125 |
  | Starvation given the bar: bar only → both | 3 | 57 | 39 | 1 | +0.38 | 7.5 × 10⁻¹¹ | 1.5 × 10⁻¹⁰ |

  The bar-only arm met in seeds 1225, 1227, 1236 and 1258; the first three also met with starvation, 1258 did
  not. The bar contrast is not significant, which shows neither that the bar has no effect nor that it is small;
  its point estimate (+4 runs) is about a tenth of the starvation contrast given the bar (+38 runs).
- **Paired differences in final shares** (mean, sd, runs positive / negative / zero):
  - Bar: cooperation +0.043 (0.19), 51 / 49 / 0; reciprocal share +0.067 (0.30), 61 / 38 / 1.
  - Starvation given the bar: cooperation +0.293 (0.37), 62 / 38 / 0; reciprocal share +0.329 (0.46),
    69 / 31 / 0.
- **Ranges:** neither: final cooperation 0.002-0.500, final ALLD 0.167-0.981; bar only: cooperation 0.002-0.727,
  ALLD 0.025-0.986.
- **Final-share counts (runs out of 100):**

  | Cell | Reciprocal > 0.1 | > 0.2 | > 0.5 | ALLD > 0.5 | ALLD > 0.9 |
  | --- | --- | --- | --- | --- | --- |
  | Neither | 37 | 22 | 7 | 92 | 62 |
  | Bar only | 46 | 29 | 19 | 81 | 52 |
  | Starvation and bar | 67 | 60 | 57 | 43 | 33 |

- **Course** (saved post-replacement history at steps 1,000, ..., 50,000; median sampled step among the runs in
  which the crossing is observed, with that number of runs):

  | Cell | ALLC < 0.10 | ALLD peak | Reciprocal > 0.1 after the peak | > 0.2 | > 0.5 |
  | --- | --- | --- | --- | --- | --- |
  | Neither | 13,000 (100) | 22,000 (100) | 42,000 (37) | 46,000 (22) | 47,000 (7) |
  | Bar only | 13,000 (100) | 22,000 (100) | 43,000 (46) | 46,000 (29) | 49,000 (19) |
  | Starvation and bar | 9,000 (100) | 12,000 (100) | 35,000 (67) | 36,500 (60) | 39,000 (57) |

  The baseline matches rung 8b's course on other seeds (ALLC below 0.10 at 13,000, ALLD peak at 22,000). The bar
  alone left both medians unchanged; the earlier removal of ALLC and the earlier ALLD peak of rung 9a's arm
  appear only in the cell with starvation.
- **Births per individual-step × N, by parent strategy before mutation** (usual funded births; refill births in
  brackets, starvation cell only; denominators in the analysis file):

  | Cell | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- |
  | Neither | 0.76 | 1.05 | 1.08 | 0.74 | 0.74 |
  | Bar only | 0.76 | 1.05 | 1.11 | 0.96 | 0.81 |
  | Starvation and bar | 0.86 (+0.02) | 1.00 (+0.40) | 1.04 (+0.17) | 1.21 (+0.01) | 1.18 (+0.03) |

  Individual-steps of ALLD: 7.85 × 10⁹, 7.80 × 10⁹ and 6.98 × 10⁹; of GTFT 6.0 × 10⁷, 8.2 × 10⁷ and 4.9 × 10⁸.
  Most refill births had an ALLD or TFT parent; the usual funded birth rates of GTFT and WSLS were higher in the
  starvation cell than in the bar-only cell.
- **Barred shares, late, pooled** (S < κ in the baseline, S < κ + 25 in the other two):

  | Cell | ALLC | ALLD | TFT | GTFT | WSLS | All |
  | --- | --- | --- | --- | --- | --- | --- |
  | Neither | 0.84 | 0.54 | 0.40 | 0.41 | 0.56 | 0.53 |
  | Bar only | 0.68 | 0.80 | 0.54 | 0.25 | 0.33 | 0.76 |
  | Starvation and bar | 0.02 | 0.80 | 0.23 | 0.02 | 0.01 | 0.49 |

  The bars differ between the baseline and the other two cells, so its shares are not directly comparable with
  theirs.
- **Stores at gifts** (mean over every executed give): donor 281 / 282 / 310, recipient 310 / 310 / 318 (neither,
  bar only, starvation and bar). Negative stores at the end occurred in both new arms (means 0.17% and 0.13% of
  individuals, at most 0.5% in a run), as in rung 8b; in the starvation-and-bar cell every store at the end was at
  least 25 (CSV field `end_store_min` holds δS with δ = 0.01, smallest 0.25).
- **Baseline against rung 8b:** 0/100 here against 2/100 on seeds 1100-1199 (seed-set variation, no test).
- **What it shows:** on rung 9a's seeds, rung 8b's model gave 0/100 and the bar alone 4/100 (not significant),
  while the full starvation package with the bar gave 42/100 (39 seeds gained, 1 lost against the bar alone).
  Of the jump from rung 8b's 2/100 to rung 9a's 42/100, the largest term of the path-specific decomposition is the
  starvation contrast given the bar (+38 runs), against +4 for the bar and −2 for the change of seeds. The earlier
  removal of ALLC and the earlier ALLD peak were observed only in the starvation-and-bar cell. The addendum does not separate the parts of that package (the deaths, the refill births
  and their side effects), does not estimate starvation without the bar, and identifies no mechanism. The registered
  contrasts concern only the endpoint indicator at step 50,000; the course summaries do not distinguish faster
  recovery from a higher eventual chance of recovery. It does not show that selective mortality, or a survival benefit of giving, is the mechanism. Because
  the starvation cell had been inspected before this follow-up was specified, the comparison is exploratory.
- **Codex check of this section (2026-12-04, gpt-reserve, medium):** every number rechecked against the analysis
  file, both CSVs and the run log; all consistent. Fixed: the summary now states the decomposition's terms
  instead of saying the jump "comes with" starvation, the course timings are "observed only in the
  starvation-and-bar cell", and the endpoint-only scope is stated for the registered contrasts. Not changed: its
  reading of the end-store minimum (0.25) as a store of 0.25; the field holds δS, i.e. a store of 25.

## Rung 10: population size follows food (2026-12-05)

- **Pre-registration:** `README.md`, section "Rung 10", drafted 2026-12-04 with its theory screen
  (`rung10_population/THEORY_SCREEN_RUNG10.md`), revised per Codex review and a targeted re-review, committed in
  `fee1a51` and agreed by the user the same day before any model or runner code. Model, runner and tests in
  `40f3741` (Codex code review and targeted re-review findings fixed before that commit); `8f50099` only adds the
  data folder's `.gitignore`. The run was made at `8f50099`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung10_population.run`
  from the repo root (496 min on 16 processes, with another project's run on the machine; measured estimate 6-9
  hours). Seeds 1300-1399, four arms paired on seed, rung 9a's test literal frozen at `7695196` plus `upkeep` = 3.0.
  Every row carries the registered model class and configuration fingerprint (test and shuffled
  `4bcefbc0b388d1a9`, p0 `5b8a29fdd10d1543`, unconditional `b42b872846b23554`). Realized failure rate 0.049-0.051
  in every run. All 400 rows passed validation, and every per-step check in the model held (energy residual 0 in
  every run; food 2,000 units in every step). No run went extinct; every run reached step 50,000. First attempt.
- **Raw output:** `rung10_population/data/rung10_replicates.csv` and the per-row log
  `rung10_population/data/rung10_row_log.jsonl` (gift-store histograms, share history with N every 1,000 steps,
  N after every 100th step, age-at-death and lifetime-births histograms). The run log and `rung10_partial.jsonl`
  are not committed.
- **Result: met.**

| Arm | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS | N, last 10,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 0.846 | 0.001 | 0.056 | 0.008 | 0.845 | 0.090 | 1,532 (1,523-1,544) |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.011 | 0.970 | 0.003 | 0.015 | 0.008 | 0.005 | 482 (481-483) |
| p0 (persistence 0, reported) | 100/100 (no bar) | 0.883 | 0.001 | 0.036 | 0.273 | 0.466 | 0.225 | 1,726 (1,691-1,758) |
| Unconditional sharing (start 100% ALLC, reported) | 100/100 (no bar) | 0.845 | 0.001 | 0.052 | 0.008 | 0.851 | 0.089 | 1,531 (1,518-1,541) |

(N: mean of `N_before` over the last 10,000 steps; mean over runs, range of the run means.)

- **Details:**
  - Test: final cooperation 0.823-0.867 (endpoint 0.60), final ALLD at most 0.005, reciprocal share at least 0.888.
    Against rung 9a (seeds 1200-1299, unpaired): cooperation 0.832 → 0.846, GTFT 0.831 → 0.845, WSLS 0.109 →
    0.090, ALLC 0.032 → 0.056.
  - Shuffled: final ALLD 0.928-0.992 (rung 9a 0.859), final cooperation at most 0.025.
  - p0: final cooperation at least 0.867, final ALLD at most 0.004; the reciprocal mix stays split (TFT 0.15-0.48,
    GTFT 0.24-0.62, WSLS 0.16-0.29), as in rungs 8b and 9a.
  - Unconditional sharing: all 100 runs met the endpoints (rung 9a 42/100): final cooperation 0.827-0.868, ALLD at
    most 0.004, and mean final shares within 0.006 of the test arm's.
  - Secondary endpoint diagnostics (no effect on the verdict): the shares after the final step's deaths and births
    agree with the history-entry shares to the third decimal (means over runs) in every arm; cooperation pooled over the last 1,000 steps
    test 0.844, control 0.012, p0 0.883, unconditional 0.844; in the final step about 1 individual was unpaired
    (paired: test 1,533 of 1,533, control 481 of 482) and donor acts were 3 per paired individual.
- **Population size (reported, no bar; means over runs, with ranges over runs where given):**

  | Arm | N final | N min | N max | Births per step | Deaths per step | Turnovers per run | Mutations per run |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test | 1,533 (1,499-1,574) | 1,284 (1,247-1,323) | 2,108 | 7.34 | 7.35 | 240 | 3,668 |
  | Shuffled | 482 (467-504) | 454 | 2,189 | 9.01 | 9.04 | 932 | 4,519 |
  | p0 | 1,724 (1,668-1,769) | 1,658 | 2,142 | 6.61 | 6.61 | 192 | 3,296 |
  | Unconditional | 1,531 (1,489-1,591) | 471 (454-826) | 2,398 | 7.43 | 7.44 | 249 | 3,711 |

  - Every death is a starvation death (no other death exists in the rules). Deaths per run: test 367,442, control
    452,143, p0 330,658, unconditional 371,923; turnovers are deaths divided by mean N. At least one individual
    starved in 49,900-49,997 of the 50,000 steps of every run.
  - Every arm first rises above its start of 2,000 (maxima 2,091-2,432; N recorded every 100 steps is already
    falling at step 100) and then falls. The test arm dips to its minimum (1,247-1,323) around step 200 and is back
    at 1,479 by step 1,000; control and p0 are already near their later levels by step 1,000 (483 and 1,701,
    against final means of 482 and 1,724). Afterwards the
    three drift by at most 55. The unconditional arm reaches its minimum (median 471) around step 1,100.
  - Against the theory screen's reference values for fixed gift balances at u = 3: test 1,532 (screen
    "cooperative" 1,489), p0 1,726 (between "cooperative" and "full cooperation", 2,192), control 482 (screen
    "defecting" 478). The screen did not predict N for the model (it held the balances fixed); the closeness is
    reported, not a test.
- **Course of the unconditional arm (share history every 1,000 steps; reported, no bar):**

  | Step | ALLC | ALLD | Reciprocal | N (range) |
  | --- | --- | --- | --- | --- |
  | 1,000 | 0.005 | 0.892 | 0.102 | 492 (457-851) |
  | 2,000 | 0.027 | 0.433 | 0.540 | 830 (468-1,511) |
  | 3,000 | 0.028 | 0.078 | 0.893 | 1,341 (470-1,597) |
  | 5,000 | 0.037 | 0.001 | 0.963 | 1,519 (1,389-1,563) |
  | 10,000 | 0.053 | 0.001 | 0.945 | 1,532 (1,492-1,573) |
  | 50,000 | 0.052 | 0.001 | 0.947 | 1,531 (1,489-1,591) |

  ALLC fell below 0.10 by step 1,000 in every run (rung 9a: median 9,000). ALLD peaked at the first recorded
  entry in most runs (median step 1,000, range 1,000-3,000; maximum ALLD frequency over all steps median 0.95,
  0.17-0.99), with N near the defecting level (median 484 at the peak). After the peak the reciprocal share passed
  0.1 and 0.5 in all 100 runs (median step 2,000 for both, latest 4,000 and 5,000); rung 9a: 67 and 57 runs, median
  35,000 and 39,000. From step 5,000 on, the arm's sampled shares and N are close to the test arm's (no equivalence test
  was registered or made). With history every 1,000 steps the first phase is coarsely resolved. In an ALLD-dominated population there
  are about 9 births per step here against 1 in rung 9a, so at the same mutation probability (0.01 per birth) there are
  about 9 times as many mutation events per step; this run does not test whether that faster turnover, the threshold births, the population size
  or another part of the package accounts for the change.
- **Births and deaths by strategy (reported, no bar; pooled over the runs of an arm, per 1,000 individual-steps;
  births by parent strategy before mutation, deaths by strategy at death):**

  | Arm | | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test | births | 5.30 | 2.58 | 4.36 | 4.77 | 4.93 |
  | | deaths | 5.45 | 16.6 | 6.31 | 4.71 | 5.06 |
  | Shuffled | births | 12.2 | 18.8 | 14.7 | 12.2 | 11.9 |
  | | deaths | 27.8 | 18.6 | 18.1 | 18.9 | 19.6 |
  | p0 | births | 3.75 | 1.84 | 3.85 | 3.84 | 3.84 |
  | | deaths | 3.97 | 15.0 | 3.84 | 3.81 | 3.84 |
  | Unconditional | births | 4.96 | 16.4 | 6.69 | 4.79 | 5.04 |
  | | deaths | 5.50 | 17.3 | 7.66 | 4.72 | 5.10 |

  - In the test and p0 arms an ALLD individual (mostly a fresh mutant: ALLD's share of individual-steps 0.001) had
    about half the birth rate of a reciprocator and 2.6-4 times the death rate; mean age at death 60 steps
    (reciprocators 158-260), mean lifetime births 0.12-0.16 (reciprocators 0.69-1.01). In the control ALLC
    starved at 1.5 times ALLD's rate and had two thirds of its birth rate; TFT, GTFT and WSLS had lower birth rates than ALLD at about the
    same death rate. In the unconditional arm ALLD's rates are dominated by the early phase, when ALLD was common.
  - Mean age at death: test 207, control 54, p0 259, unconditional 200 steps. The share of deaths below 230 steps
    (rung 9a's adjustment age): test 0.67, control 0.99, p0 0.58, unconditional 0.68.
  - The share of individuals at or above the bar at the birth step was 0.002-0.005 per strategy in test and p0 and
    0.012-0.019 in the control.
- **Who starved (condition 1 of the definition; associations only):** in the test arm 83% of the starving
  individuals had executed a give in the step of death (p0 90%, unconditional 80%, control 2.6%), but only 8.8%
  had a negative gift balance in it (p0 6.9%, unconditional 9.3%, control 2.4%).
- **Food (reported, no bar):** with the food total fixed, food per individual-step is 2,000 / N: test 1.30, p0
  1.16, control 4.1 for ALLC and ALLD, 3.3-3.7 for TFT, GTFT and WSLS (the giving types, at that share, are
  mostly fresh mutants or their recent descendants; the difference was not investigated further); unconditional
  1.26-1.32 for the reciprocal types and ALLC, 3.48 for ALLD (pooled over the run, so weighted to the early phase).
- **Stores (reported, no bar):** every store at the end and at every gift lay between 25 and 125 in every arm
  (births bring any store at 125 or above back below the bar). Mean stores at the end 64-77 per strategy in every
  arm (screen: 67-75). Stores at gifts (pooled over the runs of an arm, every executed give):

  | Arm | Gifts per run | Donor store mean (sd) | Recipient store mean (sd) | Correlation |
  | --- | --- | --- | --- | --- |
  | Test | 1.93 × 10⁸ | 72.4 (23.3) | 72.4 (23.3) | 0.005 |
  | Shuffled | 1.37 × 10⁶ | 75.7 (23.9) | 78.4 (26.2) | 0.056 |
  | p0 | 2.28 × 10⁸ | 71.5 (22.8) | 71.5 (22.8) | 0.000 |
  | Unconditional | 1.87 × 10⁸ | 72.4 (23.3) | 72.4 (23.3) | 0.005 |

  Against rung 9a (test donor store 327): reciprocators now give from stores about 47 units above the starvation
  line instead of about 300.
- **The control's strength (reported, no bar):** default reads (no other remembered partner) 0.198 of the
  control's reciprocal reads (last 10,000 steps 0.214); mean number of redirect candidates 2.00 (1.91). Memory
  occupancy (partners remembered, of M = 5): test 4.36, control 2.97, p0 4.96, unconditional 4.31. Pairs broken by
  a death per run: test 365,323, control 447,469, p0 328,936, unconditional 369,727, close to the number of deaths
  (in each arm about 99%), against 0.9-18,076 starvations per run in rung 9a. Re-meetings of a remembered partner
  per new pair (both remember): test 0.007, control 0.014, p0 0.003.
- **Against the theory screen** (`rung10_population/THEORY_SCREEN_RUNG10.md`):
  - Qualitative hypothesis "the test arm meets the endpoints and the control fails": supported (100/100 and
    0/100).
  - Turnover "about 125-245 turnovers per 50,000 steps in a cooperative population and about 940 in a defecting
    one": measured 192 (p0), 240 (test), 249 (unconditional) and 932 (control).
  - Mean stores 67-75: measured 64-77 per strategy.
  - Selection on a fixed income difference "strong": consistent with ALLD's death rate of 15-17 per 1,000
    individual-steps against about 4-6 for reciprocators in the test and p0 arms, and with the unconditional arm's
    course; the run does not separate starvation from fewer births as the cause.
  - No prediction was made for the p0 and unconditional arms.
- **What it shows:** with the population size set by food (no refills, births at a store of 125, an upkeep of 3
  per individual-step, a fixed food total of 2,000 per step), reciprocity with a persistent partner still beats
  defection (100/100) and the shuffled-memory control still fails (0/100). The test arm's population settles near
  1,530, the control's near 480 (the screen's no-gift level), the p0 arm's near 1,730. Every death is now a
  starvation death; turnover is about 10 times rung 9a's in the test arm and about 27 times in the control, and
  reciprocators give from stores about 47 units above the line. In the registered unconditional-sharing arm ALLD
  still took over from ALLC (in 98 of 100 runs; in seeds 1352 and 1312 it peaked at 0.17 and 0.48; added 2026-12-18), but by the history entry at step 5,000 the population was reciprocal in every run
  (100/100, rung 9a 42/100). These results are about the demographic package as registered; they do not attribute
  an effect to a variable population size as such or to any one of its four parts. Gifts still create energy
  (b > c), so the cooperative arms' larger populations partly reflect that imposed conversion. Space, movement and
  local births come at rung 11.
- **Codex check of this section (2026-12-05, gpt-reserve, medium):** every number rerun from the CSV and the
  per-row log (all 400 rows), the rung 9a comparisons and the verdict against the registered criteria checked; no
  wrong number or verdict found. Fixed: "at their final level" to "near their later levels" for the control and
  p0 at step 1,000; "practically indistinguishable" to "close to" (no equivalence test); "within the first few
  thousand steps" to "by the history entry at step 5,000"; mutation "supplies new strategies 9 times as fast" to
  "9 times as many mutation events per step"; the population table's heading now says ranges are given where
  shown.

## Rung 11a: a grid with random movement (2026-12-05)

- **Pre-registration:** `README.md`, section "Rung 11a", drafted 2026-12-05 with its theory screen
  (`rung11a_grid/THEORY_SCREEN_RUNG11A.md`, committed in `02aa6c5`), revised per Codex review and a targeted
  re-review in `c1ce90e`, and agreed by the user the same day before any model or runner code. Model, runner and
  tests in `44482e5` (Codex code review and targeted re-review findings fixed before that commit); `3ade3a5` adds
  only the measured cost and implementation notes to the README. The run was made at `3ade3a5`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11a_grid.run`
  from the repo root (406 min on 16 processes; measured estimate 3-5 hours). Seeds 1400-1499, four arms paired on
  seed, rung 10's test literal (run commit `8f50099`) plus `grid_side` = 30 and `move_probability` = 0.2. Every row
  carries the registered model class (test `GridTest`, shuffled `GridShuffled`, rematch `GridRematch`,
  unconditional `GridTest`) and configuration fingerprint (test, shuffled and rematch `e2787c837f019aeb`,
  unconditional `cf13035ffa7ebc43`). Realized failure rate 0.0496-0.0505 in every run. All 400 rows passed
  validation, and every per-step check in the model held (pairing and maximality after every matching, positions
  through every death and birth, energy residual at most 6.2 × 10⁻¹⁶). No run went extinct; every run reached step
  50,000. First attempt.
- **Raw output:** `rung11a_grid/data/rung11a_replicates.csv` and the per-row log
  `rung11a_grid/data/rung11a_row_log.jsonl` (rung 10's histograms and histories, plus the contact-spell histogram
  by end reason and the assortment entries every 1,000 steps). The run log and `rung11a_partial.jsonl` are not
  committed.
- **Result: met** (test 100/100 ≥ 80, shuffled control 0/100 ≤ 20). Under the registered spatial encounter package
  the result is **consistent with** direct reciprocity. The measured neighbourhood assortment is near zero (below),
  but no registered control closes a joint contribution from spatial assortment.

| Arm | Runs meeting endpoints | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS | N, last 10,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test | **100/100** (bar ≥ 80) | 0.844 | 0.001 | 0.060 | 0.010 | 0.836 | 0.093 | 1,389 (1,377-1,399) |
| Shuffled-memory control | **0/100** (bar ≤ 20) | 0.013 | 0.965 | 0.003 | 0.018 | 0.008 | 0.006 | 482 (481-483) |
| Rematch (no pair kept, reported) | 100/100 (no bar) | 0.879 | 0.001 | 0.052 | 0.046 | 0.743 | 0.158 | 1,551 (1,537-1,563) |
| Unconditional sharing (start 100% ALLC, reported) | 100/100 (no bar) | 0.843 | 0.001 | 0.056 | 0.010 | 0.840 | 0.093 | 1,389 (1,383-1,400) |

(N: mean of `N_before` over the last 10,000 steps; mean over runs, range of the run means.)

- **Details:**
  - Test: final cooperation 0.816-0.869 (endpoint 0.60), final ALLD at most 0.006, reciprocal share at least 0.880.
    Against rung 10 (seeds 1300-1399, unpaired): cooperation 0.846 → 0.844, GTFT 0.845 → 0.836, WSLS 0.090 →
    0.093, ALLC 0.056 → 0.060.
  - Shuffled: final ALLD 0.916-0.986 (rung 10 0.970 on average), final cooperation at most 0.036.
  - Rematch: final cooperation at least 0.856, final ALLD at most 0.004. Its reciprocal mix is closer to the test
    arm's than rung 10's p0 arm was (GTFT 0.743 against p0's 0.466; TFT 0.046 against 0.273; WSLS 0.158 against
    0.225); in this arm 22% of new pairs are two individuals who remember each other (below), against 0.3% in p0.
    The run does not test whether that re-meeting is the cause.
  - Unconditional sharing: all 100 runs met the endpoints (rung 10 100/100), final cooperation 0.818-0.870, ALLD
    at most 0.004, mean final shares within 0.005 of the test arm's.
  - Cooperation pooled over the last 1,000 steps: test 0.845, control 0.014, rematch 0.879, unconditional 0.845.
    The cooperation endpoint is gives per donor act, which leaves out unpaired individuals. Per individual-step
    (unpaired individuals included): donor acts test 2.86, control 2.62, rematch 2.89, unconditional 2.86 (rung 10:
    about 3); gives 2.42, 0.055, 2.54 and 2.39.
- **Encounters (reported, no bar; pooled over all steps and runs of an arm):**

  | Arm | Retention | Unpaired share | New pairs per individual-step | New pairs where both remember each other | Mean completed spell (steps) | Spells ended by a death |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test | 0.886 | 0.045 | 0.059 | 0.041 | 8.16 | 0.079 |
  | Shuffled | 0.885 | 0.127 | 0.065 | 0.077 | 6.75 | 0.251 |
  | Rematch | 0 (by construction) | 0.037 | 0.48 | 0.217 | 1.06 | 0.008 |
  | Unconditional | 0.886 | 0.046 | 0.059 | 0.041 | 8.14 | 0.081 |

  - Retention: kept pairs over previous pairs whose members are both alive, 0.884-0.886 in every run of the
    keeping arms, and the same over the last 10,000 steps (screen 0.881-0.886).
  - Unpaired: as screened for these densities (screen at L = 30: about 4% at N = 1,530 and 13% at N = 480). Per
    strategy in the test arm 0.045-0.046 for ALLC, TFT, GTFT and WSLS and 0.056 for ALLD (mostly fresh mutants);
    in the control 0.10-0.12 for the giving strategies and 0.128 for ALLD; in the rematch arm 0.037 for every
    strategy. These are associations; the run does not say why ALLD is unpaired slightly more often.
  - Same-dyad contact spells (a spell continues while the same two individuals are paired on consecutive steps):
    in the test arm 13% of completed spells lasted 1 step, 25% 6-10 steps, 20% 11-20 and 7% 21-50; 0.2% lasted
    51-100 and almost none longer. Spells ended by a move: test 3.74 million per run (mean length 8.1), by a death
    0.32 million (8.7). Spells still running at the end (censored): about 660 per run in the test arm.
  - Rematch: 94% of its spells last 1 step; 5.9% of its new pairs are the previous step's pair formed again by the
    matching (2.18 million same-step re-pairings per run).
  - Re-meeting against rung 10 (both remember): test 0.041 (rung 10 0.007), control 0.077 (0.014), rematch 0.217
    (p0 0.003); screen 0.037 (N = 1,530), 0.085 (N = 480) and 0.22 (rematch, N = 1,530). The inherited
    `immediate_repairs` counter (which also counts a reunion after a gap) is test 21,317, control 30,475 and
    rematch 2,256,027 per run.
  - Individuals per cell: mean 1.54 (test), 0.54 (control), 1.72 (rematch); the largest cell held 14-15
    individuals in the cooperative arms and 13 in the control.
- **Assortment (reported, no bar):** every 1,000th step after movement, the share of reciprocators among each
  focal's neighbours within distance 1 (focal excluded), against the population share of reciprocators excluding
  the focal; pooled over entries and runs, weighted by non-isolated focals:

  | Arm | Reciprocator focals: neighbours / population | ALLD focals: neighbours / population | ALLD entries unavailable (no ALLD present) |
  | --- | --- | --- | --- |
  | Test | 0.9466 / 0.9466 | 0.9453 / 0.9457 | 1,232 of 5,000 |
  | Shuffled | 0.0359 / 0.0355 | 0.0321 / 0.0320 | 0 of 5,000 |
  | Rematch | 0.9516 / 0.9516 | 0.9501 / 0.9503 | 1,038 of 5,000 |
  | Unconditional | 0.9440 / 0.9440 | 0.2325 / 0.2330 | 1,179 of 5,000 |

  In every arm the neighbourhood shares lie within 0.0005 of the population shares (no assortment detected at this
  resolution). In the test and rematch arms ALLD focals are rare (about 7,400-8,100 focal observations over 100
  runs), so the ALLD comparison there rests on few individuals. This measure looks only at neighbours within
  distance 1 at the sampled steps; it does not measure assortment of partners over time or exclude every spatial
  route.
- **Population size (reported, no bar; means over runs, with ranges over runs where given):**

  | Arm | N final | N min | N max | Births per step | Deaths per step | Turnovers per run | Mutations per run |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test | 1,390 (1,351-1,426) | 1,178 (1,148-1,208) | 2,083-2,119 | 7.68 | 7.69 | 277 | 3,832 |
  | Shuffled | 481 (464-497) | 454 (447-458) | 2,150-2,198 | 9.01 | 9.04 | 932 | 4,499 |
  | Rematch | 1,552 (1,505-1,595) | 1,434 (1,415-1,451) | 2,106-2,141 | 7.11 | 7.12 | 231 | 3,560 |
  | Unconditional | 1,389 (1,351-1,436) | 465 (454-498) | 2,284-2,351 | 7.75 | 7.76 | 285 | 3,875 |

  - The test arm's population is 9% below rung 10's (1,389 against 1,532), the rematch arm's 10% below rung 10's
    p0 arm (1,551 against 1,726); the control is unchanged (482). The screen predicted a slightly lower N in the
    test arm, because unpaired individuals receive no gifts; it gave no number.
  - Every death is a starvation death. Mean age at death: test 180, control 54, rematch 216, unconditional 175
    steps (rung 10: 207, 54, 259 (p0), 200).
- **Course of the unconditional arm (share history every 1,000 steps; reported, no bar):**

  | Step | ALLC | ALLD | Reciprocal | N (range) |
  | --- | --- | --- | --- | --- |
  | 1,000 | 0.007 | 0.903 | 0.090 | 486 (464-572) |
  | 2,000 | 0.021 | 0.435 | 0.544 | 737 (471-1,326) |
  | 3,000 | 0.033 | 0.055 | 0.912 | 1,239 (484-1,405) |
  | 5,000 | 0.037 | 0.001 | 0.962 | 1,377 (1,326-1,418) |
  | 10,000 | 0.053 | 0.001 | 0.946 | 1,388 (1,354-1,455) |
  | 50,000 | 0.056 | 0.001 | 0.942 | 1,388 (1,353-1,431) |

  As in rung 10, ALLD first took over from ALLC (maximum ALLD frequency median 0.95, range 0.79-0.99) and the
  population was reciprocal in every run by step 5,000.
- **Births and deaths by strategy (reported, no bar; pooled over the runs of an arm, per 1,000 individual-steps;
  births by parent strategy before mutation, deaths by strategy at death):**

  | Arm | | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test | births | 5.98 | 3.02 | 5.03 | 5.51 | 5.64 |
  | | deaths | 6.15 | 16.4 | 6.89 | 5.45 | 5.78 |
  | Shuffled | births | 13.0 | 18.8 | 15.1 | 12.8 | 12.6 |
  | | deaths | 26.9 | 18.6 | 18.3 | 19.0 | 19.5 |
  | Rematch | births | 4.54 | 2.44 | 4.57 | 4.62 | 4.60 |
  | | deaths | 4.70 | 13.7 | 4.80 | 4.57 | 4.63 |
  | Unconditional | births | 5.55 | 16.3 | 7.18 | 5.53 | 5.74 |
  | | deaths | 6.13 | 17.3 | 8.14 | 5.46 | 5.80 |

  The pattern is rung 10's: in the test and rematch arms an ALLD individual had about half a reciprocator's birth
  rate and 2.4-3 times its death rate; in the control ALLC starved at about 1.4 times ALLD's rate.
- **Who starved (associations only):** in the test arm 69% of the starving individuals had executed a give in the
  step of death (rung 10 83%; rematch 75%, unconditional 67%, control 2.6%); 7.3% had a negative gift balance in
  it (rematch 5.8%, unconditional 7.9%, control 2.3%).
- **Stores (reported, no bar):** every store at the end and at every gift lay between 25 and 125 in every arm. At
  gifts (pooled, every executed give): donor and recipient mean 72.7 (sd 23.4) in the test arm, correlation 0.003
  (rung 10 72.4, 0.005); control donor 75.4, recipient 78.0, correlation 0.050; rematch 72.1, correlation 0.000.
- **The control's strength (reported, no bar):** default reads (no other remembered partner) 0.20 of the
  control's reciprocal reads (last 10,000 steps 0.22; rung 10 0.198 and 0.214); mean redirect candidates 1.95
  (1.81; rung 10 2.00 and 1.91). Memory occupancy (of M = 5): test 4.30, control 2.80, rematch 4.94, unconditional
  4.24 (rung 10: 4.36, 2.97, 4.96 (p0), 4.31). Re-meeting is about 5.5 times rung 10's in the control, and the
  control still failed in every run.
- **Against the theory screen and the prediction:**
  - Qualitative hypothesis "the test arm meets the endpoints and the control fails": supported (100/100 and
    0/100).
  - Retention about 0.88: measured 0.885-0.886. Unpaired about 4% (test) and 13% (control): measured 4.5% and
    12.7%. Mean completed partnership about 8.1 steps (L = 30, N = 1,530): measured 8.16 in the test arm.
  - Re-meeting 3.7-8.5% (keeping rule): measured 4.1% (test) and 7.7% (control).
  - "N may be a little lower in the test arm": 9% lower.
  - No prediction was made for the rematch and unconditional arms or for assortment.
- **What it shows:** with partners found by proximity on a 30 × 30 torus and pairs kept while the two stay near
  each other (instead of a persistence draw), the test arm still meets the endpoints (100/100) and the
  shuffled-memory control still fails (0/100). The keeping arms retain 0.886 of surviving pairs per step, about 4.5% (test) and
  12.7% (control) of individual-steps are unpaired, and former partners meet again about five to six times as often as in
  rung 10. The test arm's population settles about 9% below rung 10's. Without kept pairs (rematch) the population
  also stays reciprocal, with a mix closer to the test arm's than rung 10's p0 arm had. No assortment of
  reciprocators was detected among neighbours within distance 1. The result is about the spatial encounter package
  as registered, not about proximity, movement, partnership duration or re-meeting separately; gifts still create
  energy (b > c), and births are still global. Local births come at rung 11b.
- **Codex check of this section (2026-12-05, gpt-reserve, medium):** every aggregate recomputed from the CSV and
  the per-row log (all 400 rows), the rung 10 comparisons and the verdict against the registered criteria checked;
  no wrong number or verdict found. Fixed: energy residual "at most 6 × 10⁻¹⁶" to "6.2 × 10⁻¹⁶"; the
  "consistent with" sentence now says the measured assortment is near zero but no registered control closes that
  route; "reciprocity still beats defection" to "the test arm still meets the endpoints" (the control is shuffled
  memory, not pure defection); one grammar fix.

## Rung 11b: local births (2026-12-06)

- **Pre-registration:** `README.md`, section "Rung 11b", drafted 2026-12-06 with its theory screen
  (`rung11b_local_births/THEORY_SCREEN_RUNG11B.md`), revised per Codex review and a targeted re-review in
  `b0851bc`, and agreed by the user the same day. Model, runner and tests in `0ec406e` (Codex code review and
  targeted re-review findings fixed before that commit); `3d052da` adds only the measured cost to the README. The
  run was made at `3d052da`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11b_local_births.run`
  from the repo root (328 min on 16 processes; measured estimate about 6 hours). Seeds 1500-1599, five arms paired
  on seed, rung 11a's literal (run commit `3ade3a5`) plus `birth_placement`. Every row carries the registered model
  class (`GridTest`, `GridShuffled`, `LocalTest`, `LocalShuffled`, and `LocalTest` for the ALLC start) and
  configuration fingerprint (random-birth arms `d18be875c4a7bb37`, parent-cell test and shuffled
  `6d91305dec13e633`, ALLC start `aa0850e29a8415c6`). Realized failure rate 0.0496-0.0505 in every run. All 500
  rows passed validation, and every per-step check in the model held (rung 11a's checks, every newborn on its
  parent's cell in the parent-cell arms, energy residual at most 6.2 × 10⁻¹⁶). No run went extinct; every run
  reached step 50,000. The first launch stopped at the runner's clean-tree check before any simulation (its log
  file had been created inside the run's input folder); the run reported here is the first that simulated.
- **Raw output:** `rung11b_local_births/data/rung11b_replicates.csv` and the per-row log
  `rung11b_local_births/data/rung11b_row_log.jsonl` (rung 11a's entries plus the family log every 1,000 steps).
  The run log and `rung11b_partial.jsonl` are not committed.
- **Result: met.** Both test arms meet E1 in 100/100 runs (bar ≥ 80) and both shuffled arms meet E1 and E2 in
  0/100 (bar ≤ 20 each). By the registered outcome table the result is **consistent with** direct reciprocity
  under both birth rules. The design does not separate kin from network effects and does not exclude a joint
  contribution of intact memory and spatial structure.

| Arm | E1 | E2 | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS | N, last 10,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test, random births | **100/100** (bar ≥ 80) | 100/100 | 0.845 | 0.001 | 0.054 | 0.009 | 0.842 | 0.094 | 1,389 (1,378-1,398) |
| Shuffled, random births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.013 | 0.965 | 0.003 | 0.017 | 0.008 | 0.007 | 482 (481-483) |
| Test, parent-cell births | **100/100** (bar ≥ 80) | 100/100 | 0.848 | 0.001 | 0.082 | 0.009 | 0.817 | 0.091 | 1,402 (1,388-1,420) |
| Shuffled, parent-cell births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.029 | 0.922 | 0.005 | 0.049 | 0.015 | 0.009 | 487 (485-491) |
| ALLC start, parent-cell births (reported) | 100/100 (no bar) | 100/100 | 0.848 | 0.001 | 0.081 | 0.009 | 0.817 | 0.093 | 1,402 (1,387-1,417) |

(N: mean of `N_before` over the last 10,000 steps; mean over runs, range of the run means.)

- **Details:**
  - Test, random births: final cooperation 0.822-0.867, final ALLD at most 0.004, reciprocal share at least 0.906.
    This arm is rung 11a's test arm on fresh seeds and repeats it (rung 11a: cooperation 0.844, GTFT 0.836, ALLC
    0.060, N 1,389).
  - Test, parent-cell births: final cooperation 0.825-0.871, final ALLD at most 0.005, reciprocal share at least
    0.862.
  - Shuffled, random births: final cooperation at most 0.032, final ALLD 0.917-0.987 (rung 11a: 0.013 and 0.965
    on average).
  - Shuffled, parent-cell births: final cooperation at most 0.082 (endpoint 0.60), final ALLD 0.824-0.977,
    reciprocal share at most 0.176.
  - ALLC start: final cooperation 0.819-0.867, ALLD at most 0.004. ALLD first rose (maximum ALLD frequency median
    0.75, range 0.35-0.96; rung 11a's unconditional arm with random births: median 0.95) and the population fell
    to a minimum of 541 on average (463-708) before it became reciprocal. The run does not test why the ALLD peak
    is lower than in rung 11a (different seeds as well as a different birth rule).
  - Cooperation pooled over the last 1,000 steps: 0.844, 0.014, 0.848, 0.028 and 0.848 (arms in the table's
    order). Gives per individual-step (unpaired individuals included): 2.42, 0.055, 2.43, 0.099 and 2.42.
- **Birth rule, paired on seed (reported, no bar; exploratory, many comparisons, no correction):**

  | Quantity | Test: parent-cell − random | Runs higher / lower | Shuffled: parent-cell − random | Runs higher / lower |
  | --- | --- | --- | --- | --- |
  | Final cooperation | +0.003 | 60 / 40 | +0.016 | 85 / 15 |
  | Cooperation, last 1,000 steps | +0.004 | 81 / 19 | +0.015 | 97 / 3 |
  | Final reciprocal share | −0.028 | 19 / 81 | +0.041 | 89 / 11 |
  | Final ALLC share | +0.028 | 81 / 19 | | |
  | Final ALLD share | | | −0.043 | 10 / 90 |
  | N, last 10,000 steps | +13 | 98 / 2 | +5 | 100 / 0 |

  With parent-cell births the test arm held slightly more ALLC and fewer reciprocators (GTFT 0.842 → 0.817), at
  nearly the same cooperation and a population about 1% larger. The shuffled arm cooperated slightly more (0.013 →
  0.029) and held more reciprocators, mostly TFT (0.017 → 0.049); it stayed far below both endpoints in every
  run. These are differences between birth rules in this setting, not effects of relatedness as such.
- **Family-identity assortment (reported, no bar):** r = (P − Q) / (1 − Q), P the share of pairs whose two members
  share a family and Q the chance that two distinct random living individuals do; pooled over the runs of an arm
  (range of the run values in brackets).

  | Arm | r, pair-steps | r, pair-steps, last 10,000 steps | r, new pairs | P / Q (pair-steps) | Parent-offspring share of pair-steps | r, all pairs within distance 1 | Families at the end |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.000 | 0.000 | 0.000 | 0.063 / 0.063 | 0.0004 | 0.000 | 68 (53-82) |
  | Shuffled, random | 0.000 (−0.002 to 0.001) | −0.001 | 0.002 | 0.454 / 0.454 | 0.0010 | 0.000 | 14 (7-25) |
  | Test, parent-cell | 0.014 (0.014-0.015) | 0.014 | 0.016 | 0.077 / 0.064 | 0.011 | 0.013 | 71 (51-90) |
  | Shuffled, parent-cell | 0.109 (0.096-0.114) | 0.109 | 0.120 | 0.488 / 0.425 | 0.059 | 0.085 | 17 (7-28) |
  | ALLC start, parent-cell | 0.014 (0.009-0.015) | 0.013 | 0.016 | 0.315 / 0.306 | 0.011 | 0.012 | 65 (47-85) |

  - A family is a line without a strategy mutation, so families are few and large: two random individuals share a
    family with probability 0.06 in the test arms and 0.43-0.45 in the shuffled arms (0.58-0.67 over the last
    10,000 steps). r measures the excess over that background, not relatedness by recent descent. The entries
    shown as 0.000 for the random-birth arms are slightly negative (−0.0001 to −0.0004).
  - Per focal strategy, the share of partners of the focal's own family (parent-cell arms): test GTFT 0.089, ALLC
    0.028, WSLS 0.021, TFT 0.009, ALLD 0.004; shuffled ALLD 0.53, TFT 0.13, ALLC, GTFT and WSLS 0.08. The common
    strategy's value mostly reflects the size of its families.
- **Partner strategy assortment (reported, no bar; share of a focal strategy's partners over pair-steps against
  the population share at those steps, pooled over runs):**

  | Arm | Focal | Reciprocator partners / population | ALLC partners / population | ALLD partners / population |
  | --- | --- | --- | --- | --- |
  | Test, random | ALLC, ALLD, TFT, GTFT | within 0.002 of the population shares | | |
  | | WSLS | 0.953 / 0.947 | 0.046 / 0.051 | 0.001 / 0.001 |
  | Shuffled, random | all five | within 0.003 of the population shares | | |
  | Test, parent-cell | ALLC | 0.895 / 0.911 | 0.104 / 0.088 | 0.001 / 0.001 |
  | | GTFT | 0.922 / 0.921 | 0.077 / 0.078 | 0.001 / 0.001 |
  | | WSLS | 0.933 / 0.923 | 0.066 / 0.076 | 0.001 / 0.001 |
  | | ALLD | 0.919 / 0.922 | 0.075 / 0.075 | 0.007 / 0.003 |
  | Shuffled, parent-cell | ALLC | 0.085 / 0.086 | 0.087 / 0.007 | 0.828 / 0.907 |
  | | TFT | 0.262 / 0.165 | 0.004 / 0.004 | 0.734 / 0.831 |
  | | GTFT | 0.342 / 0.271 | 0.004 / 0.004 | 0.654 / 0.725 |
  | | WSLS | 0.382 / 0.315 | 0.004 / 0.004 | 0.614 / 0.681 |
  | | ALLD | 0.072 / 0.080 | 0.004 / 0.004 | 0.924 / 0.916 |

  With random births partner shares followed the population shares, except that WSLS had somewhat fewer ALLC
  partners in the test arm; the same gap appears with parent-cell births (0.066 / 0.076), so it is not a birth-rule
  difference. With parent-cell births the rare strategies met their own kind more often than the population share:
  in the test arm an ALLC's partner was an ALLC 1.6 points more often; in the shuffled arm a reciprocator's partner
  was a reciprocator 7-10 points more often and an ALLC's partner an ALLC 8 points more often. In the shuffled arm
  this went with slightly more cooperation (above) and did not maintain it.
- **Encounters (reported, no bar; pooled over all steps and runs of an arm):**

  | Arm | Retention | Unpaired share | New pairs per individual-step | New pairs where both remember each other | Mean completed spell (steps) | Spells ended by a death |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.886 | 0.045 | 0.059 | 0.041 | 8.16 | 0.079 |
  | Shuffled, random | 0.885 | 0.127 | 0.065 | 0.077 | 6.75 | 0.251 |
  | Test, parent-cell | 0.886 | 0.045 | 0.059 | 0.041 | 8.16 | 0.079 |
  | Shuffled, parent-cell | 0.886 | 0.123 | 0.065 | 0.073 | 6.75 | 0.257 |
  | ALLC start, parent-cell | 0.886 | 0.045 | 0.059 | 0.040 | 8.15 | 0.080 |

  The birth rule left retention, the unpaired share, re-meeting and spell lengths almost unchanged; the
  random-birth arms repeat rung 11a's values.
- **Population (reported, no bar; means over runs):**

  | Arm | N final | N min | Births per step | Deaths per step | Turnovers per run | Mutations per run | Mean age at death |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 1,389 (1,355-1,426) | 1,179 | 7.68 | 7.69 | 277 | 3,839 | 180 |
  | Shuffled, random | 482 (464-499) | 453 | 9.01 | 9.04 | 932 | 4,500 | 54 |
  | Test, parent-cell | 1,400 (1,365-1,436) | 1,177 | 7.68 | 7.69 | 275 | 3,837 | 181 |
  | Shuffled, parent-cell | 487 (467-514) | 456 | 9.01 | 9.04 | 920 | 4,507 | 54 |
  | ALLC start, parent-cell | 1,399 (1,347-1,437) | 541 | 7.73 | 7.74 | 278 | 3,867 | 179 |

  Every death is a starvation death.
- **Births and deaths by strategy (reported, no bar; pooled over the runs of an arm, per 1,000 individual-steps;
  births by parent strategy before mutation, deaths by strategy at death):**

  | Arm | | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, parent-cell | births | 5.91 | 3.22 | 4.99 | 5.44 | 5.65 |
  | | deaths | 5.99 | 16.0 | 6.94 | 5.38 | 5.79 |
  | Shuffled, random | births | 13.0 | 18.8 | 15.1 | 12.8 | 12.6 |
  | | deaths | 26.8 | 18.6 | 18.2 | 19.0 | 19.5 |
  | Shuffled, parent-cell | births | 14.4 | 18.6 | 16.3 | 14.1 | 14.0 |
  | | deaths | 24.8 | 18.4 | 17.3 | 18.0 | 18.5 |

  In the parent-cell test arm an ALLD individual had about 0.6 times a reciprocator's birth rate and about 3 times
  its death rate, as in rung 11a. In the parent-cell shuffled arm the giving strategies had somewhat more births
  and fewer deaths than with random births, and ALLD still out-reproduced each of them (ALLC starved at 1.3 times
  ALLD's rate).
- **The shuffled control (reported, no bar):** default reads (no other remembered partner) 0.200 of the
  reciprocal reads with random births and 0.195 with parent-cell births; mean redirect candidates 1.95 and 1.98.
  At the redirected reads, the source partner was of the current partner's family in 0.317 (random) and 0.322
  (parent-cell) of reads; where the actor also held its own record of the current partner (every redirected read
  in this run), the redirected record equalled it in 0.487 and 0.476, and the source partner's remembered act
  equalled the current partner's in 0.846 and 0.802. So about half the redirected reads carried a different
  record from the true one under both birth rules, and parent-cell births did not make the redirected records
  more like the true ones.
- **Against the theory screen and the prediction:**
  - Qualitative hypothesis "both test arms meet E1, and both shuffled arms fail E1 and E2": supported (100/100,
    100/100, 0/100 and 0/100 on both endpoints).
  - Family-identity assortment among partners "about 0.03" (parent-cell test) and "about 0.2" (parent-cell
    shuffled, N near 480), "0 with random births": measured 0.014 and 0.109, about half the screened values, and
    0.000 with random births. Populations were as assumed (1,402 and 487). The screen had neutral demography and
    no strategies; the run does not say which difference lowers the value.
  - No prediction was made for the ALLC-start arm.
- **What it shows:** with offspring placed on the parent's cell instead of a random cell, the test arm still
  meets the endpoints (100/100) and the shuffled-memory control still fails both the reciprocal endpoint and the
  cooperation-only endpoint (0/100), as with random births. Parent-cell births produced a small measured
  family-identity assortment among partners (0.014 with intact memory, 0.109 with shuffled memory) and some
  assortment of the rare strategies with their own kind. With shuffled memory this went with slightly more giving
  (final cooperation 0.029 against 0.013) and did not maintain cooperation in any run. The result was observed
  under this spatial setting (30 × 30 torus, movement 0.2, global food, gifts that create energy with b = 1.5 and
  c = 0.5) and at the measured assortment levels; the relatedness benchmark c / b = 1/3 was not approached (at movement 0.05 the
  screen gave 0.48), so the rung does not show what happens when relatives stay together longer.
- **Codex check of this section (2026-12-06, gpt-reserve, medium):** every aggregate recomputed from the CSV and
  the per-row log (all 500 rows) and the verdict checked against the registered pass rule and outcome table; the
  verdict and all but one number confirmed. Fixed: gives per individual-step in the parent-cell shuffled arm 0.100
  to 0.099 (pooled value); a note that the 0.000 assortment entries are slightly negative; "the result holds for
  this spatial setting and for assortment of this size" narrowed to "was observed under this spatial setting and
  at the measured assortment levels".

## Rung 11c: slower movement, a side rung (2026-12-07)

- **Pre-registration:** `README.md`, section "Rung 11c", drafted 2026-12-06 with a pilot screen
  (`rung11c_slow_movement/SCREEN_RUNG11C.md`), revised per Codex review and a targeted re-review in `bcc0708`, and
  agreed by the user the same day. Runner and tests in `897698d` (Codex code review and targeted re-review findings
  fixed before that commit); no model code (rung 11b's classes). The run was made at `897698d`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11c_slow_movement.run`
  from the repo root (326 min on 16 processes; the measured estimate was about 4 hours, so the run took about a
  third longer than estimated). Seeds 1600-1699, four arms paired on seed, rung 11b's literal with
  `move_probability` = 0.05. Every row carries the registered model class (`GridTest`, `GridShuffled`, `LocalTest`,
  `LocalShuffled`) and configuration fingerprint (random-birth arms `2110bbd4416df892`, parent-cell arms
  `3e695cc0fbcd021d`). Realized failure rate 0.0497-0.0504 in every run. All 400 rows passed validation, and
  every per-step check in the model held (energy residual at most 6.2 × 10⁻¹⁶). No run went extinct; every run
  reached step 50,000. This is the first and only launch.
- **Raw output:** `rung11c_slow_movement/data/rung11c_replicates.csv` and the per-row log
  `rung11c_slow_movement/data/rung11c_row_log.jsonl`. The run log and `rung11c_partial.jsonl` are not committed.
- **Result: not met (second row of the outcome table), as predicted from the pilot.** Both test arms meet E1 in
  100/100 runs (bar ≥ 80). The shuffled arm with random births meets E1 and E2 in 0/100 (bar ≤ 20 each). The
  shuffled arm with parent-cell births meets E1 in **92/100** and E2 in **96/100** (bar ≤ 20 each). By the
  registered reading: at m = 0.05 with parent-cell births, more shuffled runs than the control allows end
  cooperative; in that setting this test cannot attribute the maintenance specifically to intact partner-indexed
  memory, and the mechanism is unresolved (kin, network, encounter changes or information left in the redirected
  records). This is not evidence against a contribution of direct reciprocity in the test arms. Rungs 0-11b stand.

| Arm | E1 | E2 | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS | N, last 10,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test, random births | **100/100** (bar ≥ 80) | 100/100 | 0.853 | 0.001 | 0.121 | 0.009 | 0.775 | 0.094 | 1,413 (1,395-1,433) |
| Shuffled, random births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.013 | 0.981 | 0.003 | 0.005 | 0.005 | 0.005 | 482 (481-482) |
| Test, parent-cell births | **100/100** (bar ≥ 80) | 100/100 | 0.861 | 0.001 | 0.185 | 0.010 | 0.718 | 0.086 | 1,483 (1,464-1,508) |
| Shuffled, parent-cell births | **92/100** (bar ≤ 20) | **96/100** (bar ≤ 20) | 0.708 | 0.135 | 0.077 | 0.334 | 0.246 | 0.208 | 1,009 (934-1,086) |

(N: mean of `N_before` over the last 10,000 steps; mean over runs, range of the run means.)

- **Details:**
  - Test, random births: final cooperation 0.835-0.876, final ALLD at most 0.004, reciprocal share at least 0.778.
  - Test, parent-cell births: final cooperation 0.830-0.888, final ALLD at most 0.006, reciprocal share at least
    0.671.
  - Shuffled, random births: final cooperation at most 0.028, final ALLD 0.958-0.994.
  - Shuffled, parent-cell births: final cooperation 0.524-0.811 (median 0.715), final ALLD 0.039-0.349 (median
    0.129), reciprocal share 0.244-0.955 (median 0.819). The strategy mix differed widely between runs: each of
    TFT, GTFT and WSLS ranged from about 0.01 to about 0.8 and ALLC from 0.002 to 0.60. The eight runs that
    missed E1: four had cooperation below 0.60 (0.52-0.58, with ALLD 0.24-0.35; these also miss E2), three had a
    reciprocal share below 0.50 (0.24-0.33, cooperation 0.75-0.78, the rest mostly ALLC) and one had ALLD 0.28.
  - Cooperation pooled over the last 1,000 steps: 0.851, 0.013, 0.859 and 0.716 (arms in the table's order; the
    parent-cell shuffled runs 0.62-0.81). Gives per individual-step (unpaired individuals included): 2.44, 0.073,
    2.50 and 2.04.
  - Against rung 11b (movement 0.2, other seeds, so not a paired comparison): the test arms held more ALLC (0.121
    and 0.185 against 0.054 and 0.082) at nearly the same cooperation; the random-birth shuffled arm collapsed
    as before; the parent-cell shuffled arm went from 0/100 to 92/100 on E1 and its population from 487 to 1,009.
- **Stability over the run (reported, no bar):** per run, the number of the 41 share-history entries from step
  10,000 to 50,000 with reciprocal ≥ 0.50 and ALLD ≤ 0.25. These are not counts of E1 over time (the share
  history is recorded after births and deaths and has no cooperation rate).

  | Arm | Mean entries of 41 | Range | Runs with all 41 |
  | --- | --- | --- | --- |
  | Test, random births | 41.0 | 41-41 | 100 |
  | Shuffled, random births | 0.0 | 0-0 | 0 |
  | Test, parent-cell births | 41.0 | 41-41 | 100 |
  | Shuffled, parent-cell births | 36.4 | 11-41 | 13 |

  In the parent-cell shuffled arm 87 runs had at least one entry outside the two share conditions, and the highest
  ALLD share among a run's 41 entries averaged 0.29 (0.19-0.49; the test arms 0.004). The state at the endpoint is therefore
  a fluctuating one: most runs satisfy the share conditions most of the time, few all of the time.
- **Family-identity assortment (reported, no bar):** r = (P − Q) / (1 − Q), as in rung 11b; pooled over the runs
  of an arm (range of the run values in brackets).

  | Arm | r, pair-steps | r, pair-steps, last 10,000 steps | r, new pairs | P / Q (pair-steps) | Parent-offspring share of pair-steps | r, all pairs within distance 1 | Families at the end |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | −0.001 | −0.002 | 0.000 | 0.057 / 0.058 | 0.0003 | 0.000 | 72 (47-91) |
  | Shuffled, random | −0.001 (−0.004 to 0.002) | −0.001 | 0.004 | 0.503 / 0.504 | 0.0010 | −0.001 | 9 (3-17) |
  | Test, parent-cell | 0.025 (0.023-0.027) | 0.023 | 0.028 | 0.091 / 0.068 | 0.012 | 0.018 | 69 (56-84) |
  | Shuffled, parent-cell | 0.215 (0.192-0.238) | 0.218 (0.160-0.277) | 0.162 | 0.414 / 0.254 | 0.041 | 0.177 | 38 (25-49) |

  - In the parent-cell shuffled arm no run reached the benchmark c / b = 1/3 over the last 10,000 steps (highest
    run value 0.277). As in rung 11b, a family is a line without a strategy mutation, so r measures the excess
    over a large background and not relatedness by recent descent; the benchmark is a reference point, not a
    test of Hamilton's rule.
  - Per focal strategy, the share of partners of the focal's own family in the parent-cell shuffled arm: TFT
    0.50, GTFT 0.44, WSLS 0.38, ALLC 0.38, ALLD 0.21. In the parent-cell test arm: GTFT 0.105, ALLC 0.072, WSLS
    0.025, TFT and ALLD 0.009.
- **Partner strategy assortment (reported, no bar; share of a focal strategy's partners over pair-steps against
  the population share at those steps, pooled over runs):**

  | Arm | Focal | Reciprocator partners / population | ALLC partners / population | ALLD partners / population |
  | --- | --- | --- | --- | --- |
  | Test, random | ALLC, ALLD, GTFT | within 0.007 of the population shares | | |
  | | TFT | 0.890 / 0.902 | 0.108 / 0.095 | 0.003 / 0.003 |
  | | WSLS | 0.924 / 0.883 | 0.074 / 0.116 | 0.001 / 0.001 |
  | Shuffled, random | ALLC, ALLD | within 0.006 of the population shares | | |
  | | TFT, GTFT, WSLS | 0.43-0.49 / 0.42-0.47 | 0.003 / 0.003 | 0.51-0.57 / 0.52-0.58 |
  | Test, parent-cell | ALLC | 0.770 / 0.803 | 0.229 / 0.195 | 0.001 / 0.001 |
  | | TFT | 0.834 / 0.851 | 0.164 / 0.147 | 0.003 / 0.003 |
  | | GTFT | 0.824 / 0.823 | 0.175 / 0.175 | 0.001 / 0.001 |
  | | WSLS | 0.894 / 0.827 | 0.104 / 0.172 | 0.002 / 0.001 |
  | | ALLD | 0.819 / 0.822 | 0.167 / 0.175 | 0.014 / 0.003 |
  | Shuffled, parent-cell | ALLC | 0.471 / 0.572 | 0.426 / 0.280 | 0.104 / 0.148 |
  | | TFT | 0.858 / 0.818 | 0.051 / 0.062 | 0.092 / 0.120 |
  | | GTFT | 0.846 / 0.802 | 0.054 / 0.064 | 0.100 / 0.134 |
  | | WSLS | 0.849 / 0.805 | 0.060 / 0.073 | 0.091 / 0.122 |
  | | ALLD | 0.577 / 0.741 | 0.073 / 0.102 | 0.349 / 0.157 |

  In the parent-cell shuffled arm an ALLD's partner was an ALLD in 0.35 of its pair-steps against a population
  share of 0.16, an ALLC's partner an ALLC in 0.43 against 0.28, and a reciprocator's partner a reciprocator 4
  points more often than the population share. Strategies were thus paired with their own kind more often than by
  chance; the run does not say how much of the maintained cooperation this accounts for.
- **Encounters (reported, no bar; pooled over all steps and runs of an arm):**

  | Arm | Retention | Unpaired share | New pairs per individual-step | New pairs where both remember each other | Mean completed spell (steps) | Spells ended by a death |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.970 | 0.044 | 0.019 | 0.026 | 25.4 | 0.248 |
  | Shuffled, random | 0.970 | 0.125 | 0.029 | 0.024 | 15.0 | 0.559 |
  | Test, parent-cell | 0.970 | 0.029 | 0.019 | 0.016 | 25.6 | 0.246 |
  | Shuffled, parent-cell | 0.970 | 0.044 | 0.025 | 0.012 | 19.2 | 0.440 |

  These runs had higher retention and longer spells than rung 11b's at movement 0.2 (retention 0.970 against
  0.886, completed spells about 25 steps against 8 in the test arms; other seeds). This design does not separate
  an effect of movement on partner retention from its effect on how long relatives stay near each other.
- **Population (reported, no bar; means over runs):**

  | Arm | N final | N min | Births per step | Deaths per step | Turnovers per run | Mutations per run | Mean age at death |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 1,410 (1,350-1,467) | 1,173 | 7.79 | 7.80 | 277 | 3,883 | 180 |
  | Shuffled, random | 482 (465-498) | 453 | 9.03 | 9.06 | 929 | 4,520 | 54 |
  | Test, parent-cell | 1,481 (1,414-1,564) | 1,173 | 7.84 | 7.85 | 266 | 3,920 | 187 |
  | Shuffled, parent-cell | 1,017 (791-1,301) | 736 | 11.99 | 12.01 | 593 | 5,995 | 84 |

  Every death is a starvation death. The parent-cell shuffled arm holds about twice the collapsed control's
  population and about two thirds of the test arms', with more turnover than the test arms.
- **Births and deaths by strategy (reported, no bar; pooled over the runs of an arm, per 1,000 individual-steps;
  births by parent strategy before mutation, deaths by strategy at death):**

  | Arm | | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, parent-cell | births | 5.74 | 4.21 | 4.97 | 5.18 | 5.66 |
  | | deaths | 5.72 | 15.2 | 6.78 | 5.12 | 5.80 |
  | Shuffled, random | births | 13.3 | 18.8 | 11.8 | 11.0 | 11.6 |
  | | deaths | 27.1 | 18.6 | 18.0 | 17.8 | 18.5 |
  | Shuffled, parent-cell | births | 11.1 | 13.6 | 11.5 | 11.3 | 12.1 |
  | | deaths | 11.3 | 13.7 | 11.5 | 11.3 | 12.1 |

  In the parent-cell shuffled arm every strategy's births and deaths nearly balance over the run: ALLD had the
  highest birth rate and the highest death rate, and did not take over. With random births ALLD out-reproduced
  every giving strategy, as in rung 11b.
- **The shuffled control (reported, no bar):** default reads (no other remembered partner) 0.530 of the reciprocal
  reads with random births and 0.413 with parent-cell births (rung 11b: 0.200 and 0.195); mean redirect candidates
  0.70 and 1.04 (rung 11b: 1.95 and 1.98). At the redirected reads, the source partner was of the current
  partner's family in 0.200 (random) and 0.400 (parent-cell) of reads; the redirected record equalled the actor's
  own record of the current partner in 0.403 and 0.496, and the source partner's remembered act equalled the
  current partner's in 0.767 and 0.648. These runs had fewer remembered other partners and more default reads
  than rung 11b's (other seeds), so the shuffle redirected a smaller share of the reads here. That is a further
  reason not to read the parent-cell shuffled result as
  showing what maintains the cooperation.
- **Against the pilot and the prediction:**
  - "Both test arms meet E1; the shuffled arm fails E1 and E2 with random births and meets E1 with parent-cell
    births in most runs; verdict not met, second row": observed (100/100, 100/100, 0/100, 92/100). The setting
    was chosen after seeing the pilot, so this is a replication on fresh seeds, not a blind prediction.
  - Family-identity assortment among partners "about 0.21" (parent-cell shuffled) and "about 0.025" (parent-cell
    test): measured 0.215 and 0.025.
  - Pilot values for the parent-cell shuffled arm (cooperation 0.72-0.74, ALLD 0.11-0.13, N about 1,000): the 100
    runs average 0.708, 0.135 and 1,009, with a much wider spread than the three pilot runs showed.
- **What it shows:** at movement 0.05 the shuffled-memory control still collapses with random births (0/100) but
  no longer fails with parent-cell births (E1 92/100, E2 96/100), while both test arms meet the endpoints
  (100/100). So rung 11b's conclusion, that the result is consistent with direct reciprocity under both birth
  rules, was not reproduced at this slower movement for parent-cell births: there, cooperation at the endpoint is
  also reached with reads redirected to other partners' records, and this ladder's test cannot attribute it
  specifically to intact partner-indexed memory. With intact memory the parent-cell arm cooperated more (0.861
  against 0.708), held far less ALLD (0.001 against 0.135), was stable at every recorded entry and supported a
  larger population (1,483 against 1,009); the arms differ in density and encounters as well as in memory, so
  these differences are not an estimate of what intact memory adds. The run does not say which route carries
  cooperation under shuffled memory: the measured family-identity assortment (0.215) stayed below the benchmark
  1/3, partners lasted three times longer, strategies were paired with their own kind, and the shuffle itself
  redirected fewer reads. The result is conditional on L = 30, global food, parent-cell placement, b = 1.5 and
  c = 0.5, and is read at step 50,000 only. There are no arms at movement 0.2 on these seeds; the comparison with
  faster movement rests on rung 11b.
- **Codex check of this section (2026-12-07, gpt-reserve, medium):** every aggregate recomputed from the CSV and
  the per-row log (all 400 rows) and the verdict checked against the registered pass rule and outcome table; the
  verdict and all but one number confirmed. Fixed: the maximum ALLD figure in the stability paragraph (0.39 was
  the whole-run maximum including the start; now the highest share among the 41 entries, 0.29); two comparisons
  with rung 11b reworded as descriptions of these runs, not as effects of slower movement.

## Rung 12: food from local renewable grass (2026-12-07)

- **Pre-registration:** `README.md`, section "Rung 12". Drafted 2026-12-07 with a pilot screen of two local food
  rules (`rung12_grass/SCREEN_RUNG12.md`); the first draft (`899f711`, reviewed by Codex) proposed catches that
  land on cells, and the user chose grass after seeing the pilot. The section was rewritten for the grass rule
  and agreed the same day; model, runner and tests in `534cd35` (Codex code review and targeted re-review
  findings fixed before that commit). The run was made at `534cd35`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung12_grass.run`
  from the repo root (305 min on 16 processes; the measured estimate was about 4 hours, up to about 5.5). Seeds
  1700-1799, four arms paired on seed, rung 11b's literal plus `food_source` = "grass" and `grass_cap` = 20.0.
  Every row carries the registered model class (`GrassGridTest`, `GrassGridShuffled`, `GrassLocalTest`,
  `GrassLocalShuffled`) and configuration fingerprint (random-birth arms `8543389aa8bafc39`, parent-cell arms
  `02d4b3eeefc05230`). Realized failure rate 0.0494-0.0506 in every run. All 400 rows passed validation, and
  every per-step check in the model held (energy residual at most 8.1 × 10⁻¹⁶, grass balance residual at most
  5.5 × 10⁻¹², every individual-step fed). No run went extinct; every run reached step 50,000. This is the first
  and only launch.
- **Raw output:** `rung12_grass/data/rung12_replicates.csv` and the per-row log
  `rung12_grass/data/rung12_row_log.jsonl`. The run log and `rung12_partial.jsonl` are not committed.
- **Result: met, as predicted from the pilot.** Both test arms meet E1 in 100/100 runs (bar ≥ 80) and both
  shuffled arms meet E1 and E2 in 0/100 (bar ≤ 20 each). By the registered outcome table the result is
  **consistent with** direct reciprocity under both birth rules with food from grass. The design does not
  separate kin from network effects and does not exclude a joint contribution of intact memory and spatial
  structure.

| Arm | E1 | E2 | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS | N, last 10,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test, random births | **100/100** (bar ≥ 80) | 100/100 | 0.838 | 0.000 | 0.014 | 0.001 | 0.931 | 0.054 | 1,523 (1,515-1,534) |
| Shuffled, random births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.008 | 0.973 | 0.002 | 0.017 | 0.005 | 0.003 | 262 (259-264) |
| Test, parent-cell births | **100/100** (bar ≥ 80) | 100/100 | 0.838 | 0.000 | 0.020 | 0.001 | 0.928 | 0.051 | 1,518 (1,506-1,536) |
| Shuffled, parent-cell births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.069 | 0.599 | 0.001 | 0.389 | 0.007 | 0.004 | 287 (274-302) |

(N: mean of `N_before` over the last 10,000 steps; mean over runs, range of the run means.)

- **Details:**
  - Test, random births: final cooperation 0.814-0.867, final ALLD at most 0.001, reciprocal share at least 0.962.
  - Test, parent-cell births: final cooperation 0.809-0.863, final ALLD at most 0.001, reciprocal share at least
    0.943.
  - Shuffled, random births: final cooperation at most 0.029, final ALLD 0.919-1.000.
  - Shuffled, parent-cell births: final cooperation 0.016-0.135 (median 0.067), final ALLD 0.427-0.773 (median
    0.587), reciprocal share 0.227-0.573 (median 0.411), almost all of it TFT (0.227-0.570). This arm ends as a
    mix of ALLD and TFT with little cooperation, where rung 11b's parent-cell shuffled arm ended at ALLD 0.92
    (other seeds and another food rule, so a description, not a paired comparison). It fails E1 on cooperation
    and on ALLD in every run.
  - Cooperation pooled over the last 1,000 steps: 0.839, 0.006, 0.840 and 0.068 (arms in the table's order).
    Gives per individual-step (unpaired individuals included): 2.41, 0.050, 2.41 and 0.196.
- **Food (reported, no bar; means over runs, range of the run values in brackets):**

  | Arm | Eaten per step, whole run | Eaten per step, last 10,000 steps | Share of the possible regrowth lost at the cap | Grass standing after the food phase, last 10,000 steps (units; per cell) | Eaten per individual per step, last 10,000 steps | Individuals on the cell per unit eaten |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 1,966 (1,965-1,967) | 1,966 (1,965-1,968) | 0.017 | 1,269 (1,246-1,289); 1.41 | 1.29 | 1.91 |
  | Shuffled, random | 1,032 (1,028-1,035) | 1,026 (1,016-1,034) | 0.484 | 10,871 (10,813-10,940); 12.1 | 3.92 | 1.09 |
  | Test, parent-cell | 1,967 (1,966-1,967) | 1,967 (1,966-1,969) | 0.017 | 1,262 (1,227-1,288); 1.40 | 1.30 | 1.91 |
  | Shuffled, parent-cell | 1,086 (1,072-1,100) | 1,081 (1,044-1,118) | 0.457 | 10,421 (10,133-10,705); 11.6 | 3.76 | 1.10 |

  (Eaten per individual: eaten per step over the last 10,000 steps divided by N over those steps, from the arm
  means. Individuals on the cell per unit eaten: the number of individuals on the eater's cell, weighted by the
  amount eaten, whole run.)

  Food per individual-step by strategy, whole run, pooled over the runs of an arm:

  | Arm | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- |
  | Test, random | 1.29 | 1.21 | 1.35 | 1.29 | 1.30 |
  | Shuffled, random | 4.02 | 3.92 | 3.42 | 2.66 | 2.60 |
  | Test, parent-cell | 1.29 | 1.25 | 1.36 | 1.30 | 1.31 |
  | Shuffled, parent-cell | 3.62 | 3.77 | 3.70 | 2.75 | 2.67 |

  The test arms ate 98% of the possible regrowth and the collapsed controls about half; the rest was lost on
  cells that stood at the cap. An individual in the collapsed controls therefore ate about three times as much per
  step as one in the test arms. The by-strategy figures are whole-run averages: a strategy that was common early,
  when the population was still dense, has a lower figure for that reason (GTFT and WSLS in the shuffled arms),
  so they are not a measure of how well a strategy finds food.
- **Stability over the run (reported, no bar):** per run, the number of the 41 share-history entries from step
  10,000 to 50,000 with reciprocal ≥ 0.50 and ALLD ≤ 0.25 (not counts of E1 over time; see rung 11c).

  | Arm | Mean entries of 41 | Range | Runs with all 41 |
  | --- | --- | --- | --- |
  | Test, random births | 41.0 | 41-41 | 100 |
  | Shuffled, random births | 0.0 | 0-0 | 0 |
  | Test, parent-cell births | 41.0 | 41-41 | 100 |
  | Shuffled, parent-cell births | 0.0 | 0-0 | 0 |

  Among a run's 41 entries the ALLD share was at most 0.002 in the test arms, at least 0.82 in the random-birth
  shuffled arm and at least 0.36 in the parent-cell shuffled arm (where the reciprocal share reached at most
  0.64).
- **Family-identity assortment (reported, no bar):** r = (P − Q) / (1 − Q), as in rung 11b; pooled over the runs
  of an arm (range of the run values in brackets).

  | Arm | r, pair-steps | r, pair-steps, last 10,000 steps | r, new pairs | P / Q (pair-steps) | Parent-offspring share of pair-steps | r, all pairs within distance 1 | Families at the end |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.000 | 0.000 | 0.000 | 0.011 / 0.011 | 0.0005 | 0.000 | 106 (87-122) |
  | Shuffled, random | 0.000 (−0.002 to 0.002) | 0.001 | 0.001 | 0.458 / 0.457 | 0.0020 | −0.001 | 7 (1-12) |
  | Test, parent-cell | 0.002 (0.002-0.002) | 0.002 | 0.002 | 0.011 / 0.010 | 0.0021 | 0.001 | 119 (99-134) |
  | Shuffled, parent-cell | 0.094 (0.088-0.098) | 0.097 (0.087-0.107) | 0.100 | 0.266 / 0.190 | 0.076 | 0.068 | 13 (7-21) |

  - In the parent-cell shuffled arm no run reached the benchmark c / b = 1/3 over the last 10,000 steps (highest
    run value 0.107). As in rung 11b, a family is a line without a strategy mutation, so r measures the excess
    over a background and the benchmark is a reference point, not a test of Hamilton's rule.
  - Per focal strategy, the share of partners of the focal's own family in the parent-cell shuffled arm: ALLD
    0.28, TFT 0.26, ALLC 0.08, GTFT 0.05, WSLS 0.05. In the parent-cell test arm: GTFT 0.012, ALLC 0.010, WSLS
    0.006, TFT 0.001, ALLD 0.000.
- **Partner strategy assortment (reported, no bar; share of a focal strategy's partners over pair-steps against
  the population share at those steps, pooled over runs):**

  | Arm | Focal | Reciprocator partners / population | ALLC partners / population | ALLD partners / population |
  | --- | --- | --- | --- | --- |
  | Test, random | all five | within 0.002 of the population shares | | |
  | Shuffled, random | all five | within 0.006 of the population shares | | |
  | Test, parent-cell | ALLC | 0.973 / 0.977 | 0.027 / 0.023 | 0.000 / 0.000 |
  | | ALLD, TFT, GTFT, WSLS | within 0.002 of the population shares | | |
  | Shuffled, parent-cell | ALLC | 0.382 / 0.405 | 0.081 / 0.004 | 0.537 / 0.591 |
  | | TFT | 0.484 / 0.423 | 0.002 / 0.002 | 0.515 / 0.575 |
  | | GTFT | 0.668 / 0.637 | 0.001 / 0.001 | 0.331 / 0.362 |
  | | WSLS | 0.694 / 0.665 | 0.001 / 0.001 | 0.305 / 0.334 |
  | | ALLD | 0.362 / 0.398 | 0.002 / 0.002 | 0.636 / 0.600 |

  In the parent-cell shuffled arm a TFT's partner was a reciprocator in 0.48 of its pair-steps against a
  population share of 0.42, and an ALLD's partner an ALLD in 0.64 against 0.60: strategies were paired with their
  own kind somewhat more often than by chance. The arm still failed both endpoints in every run.
- **Encounters (reported, no bar; pooled over all steps and runs of an arm):**

  | Arm | Retention | Unpaired share | New pairs per individual-step | New pairs where both remember each other | Mean completed spell (steps) | Spells ended by a death |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.886 | 0.042 | 0.055 | 0.046 | 8.7 | 0.006 |
  | Shuffled, random | 0.883 | 0.223 | 0.051 | 0.202 | 7.6 | 0.125 |
  | Test, parent-cell | 0.886 | 0.042 | 0.055 | 0.046 | 8.7 | 0.006 |
  | Shuffled, parent-cell | 0.884 | 0.204 | 0.052 | 0.190 | 7.7 | 0.127 |

  Retention is as in rung 11b (0.886). In the shuffled arms a fifth of the individual-steps were unpaired (the
  grid holds 0.3 individuals per cell there against 1.7 in the test arms).
- **Population (reported, no bar; means over runs):**

  | Arm | N final | N min | Births per step | Deaths per step | Turnovers per run | Mutations per run | Mean age at death |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 1,524 (1,493-1,550) | 1,239 | 0.61 | 0.62 | 20.4 | 308 | 2,323 |
  | Shuffled, random | 263 (235-282) | 228 | 2.09 | 2.13 | 400 | 1,051 | 125 |
  | Test, parent-cell | 1,518 (1,495-1,549) | 1,233 | 0.61 | 0.62 | 20.5 | 306 | 2,316 |
  | Shuffled, parent-cell | 285 (257-321) | 243 | 2.08 | 2.12 | 363 | 1,044 | 138 |

  The test arms of these runs turned over far more slowly than rung 11b's: about 0.6 births per step against 7.7,
  about 20 population turnovers in the 50,000 steps against about 275, and a mean age at death of about 2,300
  steps against 180 (other seeds, so a description and not a paired estimate of what grass does). The
  pre-registration named the smooth income; a turnover this slow in the test arms was not stated there. The
  endpoint in the test arms is therefore read after about 20
  turnovers and about 310 mutations per run (about 76 of them to ALLD), against about 3,840 mutations in rung
  11b.
- **Births and deaths by strategy (reported, no bar; pooled over the runs of an arm, per 1,000 individual-steps;
  births by parent strategy before mutation, deaths by strategy at death):**

  | Arm | | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | births | 0.76 | 0.06 | 0.43 | 0.39 | 0.46 |
  | | deaths | 0.81 | 17.0 | 2.70 | 0.38 | 0.58 |
  | Test, parent-cell | births | 0.78 | 0.10 | 0.44 | 0.39 | 0.48 |
  | | deaths | 0.81 | 16.6 | 2.64 | 0.38 | 0.60 |
  | Shuffled, random | births | 6.54 | 8.03 | 5.81 | 3.46 | 3.59 |
  | | deaths | 18.4 | 7.93 | 8.09 | 9.80 | 10.1 |
  | Shuffled, parent-cell | births | 4.91 | 7.75 | 6.43 | 3.56 | 3.66 |
  | | deaths | 15.1 | 7.67 | 6.49 | 8.66 | 8.96 |

  In the test arms an ALLD died about 45 times as fast as a GTFT (17 against 0.38 per 1,000 individual-steps)
  and almost never reproduced: in these runs the ALLD mutants that arose had high mortality and very few births.
  In the parent-cell shuffled arm ALLD and TFT each had births and deaths nearly in balance.
- **The shuffled control (reported, no bar):** default reads (no other remembered partner) 0.096 of the reciprocal
  reads with random births and 0.086 with parent-cell births (rung 11b: 0.200 and 0.195); mean redirect candidates
  2.80 and 2.89. At the redirected reads, the source partner was of the current partner's family in 0.231
  (random) and 0.216 (parent-cell) of reads; the redirected record equalled the actor's own record of the current
  partner in 0.569 and 0.611, and the source partner's remembered act equalled the current partner's in 0.801 and
  0.807.
- **Against the pilot and the prediction:**
  - "Met: both test arms meet E1 and both shuffled arms fail E1 and E2": observed (100/100, 100/100, 0/100,
    0/100). The rule was chosen after seeing the pilot, so this is a replication on fresh seeds, not a blind
    prediction.
  - Populations "about 1,520 (test) and 260-290 (shuffled)": measured 1,523 and 1,518; 262 and 287.
  - Eaten per step "about 1,970 (test) and 1,030-1,090 (shuffled)": measured 1,966 and 1,967; 1,026 and 1,081
    (last 10,000 steps).
  - Family-identity assortment among partners "about 0.002 (parent-cell test) and about 0.09 (parent-cell
    shuffled)": measured 0.002 and 0.094.
- **What it shows:** with food that grows on the cells and is eaten by those standing on them, rung 11b's pattern
  holds at the endpoint: with intact partner-indexed memory cooperation is maintained under both birth rules
  (100/100 each), and with reads redirected to other partners' records it is not (0/100 on E1 and E2 under both).
  This is consistent with direct reciprocity when food is local, renewable and depleted by those who eat it. It
  is a statement about the whole grass mechanism (smooth income, food eaten that depends on density, sharing on
  a cell, a standing stock), not about locality alone. The arms differ in more than memory at the endpoint: the
  collapsed controls hold about a sixth of the test arms' population, eat about half the food in total and three
  times as much per head, and turn over about 20 times faster. The test arms' endpoint comes after only about 20
  turnovers; within them ALLD individuals died fast and rarely reproduced, but the run is a shorter test in generations than rung 11b's.
  Gifts still create energy (b = 1.5, c = 0.5), movement is random (individuals do not search for grass), and
  the result is conditional on L = 30, movement 0.2, regrowth 2.22 per cell and cap 20, read at step 50,000 only.
  It does not separate kin from network effects.
- **Codex check of this section (2026-12-07, gpt-reserve, medium):** every aggregate recomputed from the CSV and
  the per-row log (all 400 rows) and the verdict checked against the registered pass rule; the verdict and every
  rung 12 number confirmed. Reworded per the check: the slower turnover is described for these runs and not
  attributed to grass (rung 11b is other seeds), and the ALLD sentence states mortality and births without a
  claim about spread. Its one numerical point (the rung 11b reference values) was not applied: it had read rung
  11c's population table; the values here are rung 11b's (7.68 births per step, 275-277 turnovers, 3,837-3,839
  mutations, age 180-181).

## Rung 13a: prey as food (2026-12-07)

- **Pre-registration:** `README.md`, section "Rung 13a". Drafted 2026-12-07 after rung 12's result (commit
  `87c9840`; a targeted Codex review of the draft found no material defects) and agreed by the user the same day
  as drafted. Its rule is the "packets" rule of rung 12's pilot (`rung12_grass/SCREEN_RUNG12.md`). Model, runner
  and tests in `7f42918` (Codex code review and targeted re-review findings fixed before that commit). The run
  was made at `7f42918`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung13a_prey.run`
  from the repo root (283 min on 16 processes; the measured estimate was about 4 hours, up to about 5.5). Seeds
  1800-1899, four arms paired on seed, rung 11b's literal plus `food_source` = "prey" (100 prey per step, 20
  units per prey). Every row carries the registered model class (`PreyGridTest`, `PreyGridShuffled`,
  `PreyLocalTest`, `PreyLocalShuffled`) and configuration fingerprint (random-birth arms `d54f2f7f37fd55c5`,
  parent-cell arms `ad3bd1bfa5e2b905`). Realized failure rate 0.0495-0.0504 in every run. All 400 rows passed
  validation, and every per-step check in the model held (energy residual at most 6.4 × 10⁻¹⁶; prey appeared =
  prey caught + prey standing; no prey left on a cell with a predator; units handed out = 20 × prey caught). No
  run went extinct; every run reached step 50,000. This is the first and only launch.
- **Raw output:** `rung13a_prey/data/rung13a_replicates.csv` and the per-row log
  `rung13a_prey/data/rung13a_row_log.jsonl`. The run log and `rung13a_partial.jsonl` are not committed.
- **Result: met, as predicted from the pilot.** Both test arms meet E1 in 100/100 runs (bar ≥ 80) and both
  shuffled arms meet E1 and E2 in 0/100 (bar ≤ 20 each). By the registered outcome table the result is
  **consistent with** direct reciprocity under both birth rules with prey as food. The design does not separate
  kin from network effects and does not exclude a joint contribution of intact memory and spatial structure.

| Arm | E1 | E2 | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS | N, last 10,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test, random births | **100/100** (bar ≥ 80) | 100/100 | 0.844 | 0.001 | 0.059 | 0.010 | 0.836 | 0.094 | 1,395 (1,383-1,404) |
| Shuffled, random births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.017 | 0.964 | 0.004 | 0.016 | 0.009 | 0.007 | 471 (470-472) |
| Test, parent-cell births | **100/100** (bar ≥ 80) | 100/100 | 0.849 | 0.001 | 0.079 | 0.009 | 0.821 | 0.090 | 1,400 (1,388-1,411) |
| Shuffled, parent-cell births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.040 | 0.918 | 0.009 | 0.042 | 0.016 | 0.015 | 481 (477-485) |

(N: mean of `N_before` over the last 10,000 steps; mean over runs, range of the run means.)

- **Details:**
  - Test, random births: final cooperation 0.808-0.867, final ALLD at most 0.004, reciprocal share at least 0.887.
  - Test, parent-cell births: final cooperation 0.825-0.872, final ALLD at most 0.005, reciprocal share at least
    0.856.
  - Shuffled, random births: final cooperation at most 0.052, final ALLD 0.916-0.991.
  - Shuffled, parent-cell births: final cooperation 0.009-0.130 (median 0.037), final ALLD 0.773-0.975 (median
    0.925), reciprocal share 0.025-0.219 (median 0.062). It fails E1 on cooperation, on the reciprocal share and
    on ALLD in every run.
  - Cooperation pooled over the last 1,000 steps: 0.845, 0.017, 0.847 and 0.040 (arms in the table's order).
    Gives per individual-step (unpaired individuals included): 2.42, 0.064, 2.43 and 0.129.
- **Food (reported, no bar; means over runs, range of the run values in brackets):**

  | Arm | Units caught per step, whole run | Units caught per step, last 10,000 steps | Prey standing after the food phase, whole run | Prey standing after the food phase, last 10,000 steps | Share of individual-steps with a catch | Units caught per individual per step, last 10,000 steps | Predators on the cell per prey caught |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 2,000.0 | 2,000.0 (1,999.9-2,000.1) | 86 (85-87) | 86 (84-88) | 0.065 | 1.43 | 1.79 |
  | Shuffled, random | 1,999.8 | 2,000.0 (1,999.6-2,000.4) | 629 (627-632) | 632 (627-637) | 0.138 | 4.25 | 1.15 |
  | Test, parent-cell | 2,000.0 | 2,000.0 (1,999.9-2,000.1) | 84 (83-85) | 83 (81-85) | 0.065 | 1.43 | 1.79 |
  | Shuffled, parent-cell | 1,999.7 | 2,000.0 (1,999.5-2,000.5) | 689 (685-693) | 693 (684-701) | 0.132 | 4.16 | 1.16 |

  (Units caught per individual: units caught per step over the last 10,000 steps divided by N over those steps,
  from the arm means. Predators on the cell per prey caught: the number of predators on the catcher's cell,
  weighted by prey, whole run. The whole-run catch is just below 2,000 because some prey still stood at the end.)

  Food per individual-step by strategy, whole run, pooled over the runs of an arm:

  | Arm | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- |
  | Test, random | 1.43 | 1.47 | 1.45 | 1.44 | 1.44 |
  | Shuffled, random | 4.36 | 4.24 | 3.83 | 3.59 | 3.63 |
  | Test, parent-cell | 1.41 | 1.49 | 1.45 | 1.43 | 1.44 |
  | Shuffled, parent-cell | 3.87 | 4.17 | 3.79 | 3.55 | 3.56 |

  Every arm caught the 2,000 units that appeared per step: the amount of food eaten did not depend on the
  population here. In rung 12's runs the collapsed controls ate about half (other seeds and another food rule, so
  a description). What differed was the wait: about
  85 prey stood uncaught in the test arms and 630-690 in the collapsed controls. The controls held about a third
  of the test arms' population on the same food, so an individual there caught about three times as much per
  step. Income is lumpy: an individual had a catch in 6.5% of its steps in the test arms. The by-strategy figures
  are whole-run averages: a strategy that was common early, when the population was still dense, has a lower
  figure for that reason (GTFT and WSLS in the shuffled arms), so they are not a measure of how well a strategy
  finds food.
- **Stability over the run (reported, no bar):** per run, the number of the 41 share-history entries from step
  10,000 to 50,000 with reciprocal ≥ 0.50 and ALLD ≤ 0.25 (not counts of E1 over time; see rung 11c).

  | Arm | Mean entries of 41 | Range | Runs with all 41 |
  | --- | --- | --- | --- |
  | Test, random births | 41.0 | 41-41 | 100 |
  | Shuffled, random births | 0.0 | 0-0 | 0 |
  | Test, parent-cell births | 41.0 | 41-41 | 100 |
  | Shuffled, parent-cell births | 0.0 | 0-0 | 0 |

  Among a run's 41 entries the ALLD share was at most 0.007 in the test arms (reciprocal share at least 0.83 with
  random and 0.79 with parent-cell births), at least 0.87 in the random-birth shuffled arm and at least 0.71 in
  the parent-cell shuffled arm (where the reciprocal share reached at most 0.29).
- **Family-identity assortment (reported, no bar):** r = (P − Q) / (1 − Q), as in rung 11b; pooled over the runs
  of an arm (range of the run values in brackets).

  | Arm | r, pair-steps | r, pair-steps, last 10,000 steps | r, new pairs | P / Q (pair-steps) | Parent-offspring share of pair-steps | r, all pairs within distance 1 | Families at the end |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.000 (−0.001 to 0.000) | −0.001 | 0.000 | 0.091 / 0.092 | 0.0004 | 0.000 | 58 (43-73) |
  | Shuffled, random | −0.001 (−0.004 to 0.003) | −0.003 | 0.008 | 0.761 / 0.761 | 0.0019 | −0.004 | 9 (3-17) |
  | Test, parent-cell | 0.021 (0.020-0.022) | 0.021 | 0.022 | 0.100 / 0.080 | 0.015 | 0.016 | 64 (51-87) |
  | Shuffled, parent-cell | 0.241 (0.227-0.249) | 0.243 (0.207-0.263) | 0.240 | 0.687 / 0.588 | 0.124 | 0.188 | 13 (6-25) |

  - In the parent-cell shuffled arm no run reached the benchmark c / b = 1/3 over the last 10,000 steps (highest
    run value 0.263). As in rung 11b, a family is a line without a strategy mutation, so r measures the excess
    over a background and the benchmark is a reference point, not a test of Hamilton's rule.
  - The parent-cell shuffled arm's 0.241 is about twice rung 11b's 0.109 and above rung 11c's 0.215, where the
    shuffled control no longer failed (other seeds and other rules, so a description). Here the arm still failed
    both endpoints in every run (highest final cooperation 0.130).
  - Per focal strategy, the share of partners of the focal's own family in the parent-cell shuffled arm: ALLD
    0.74, TFT 0.25, ALLC 0.22, WSLS 0.21, GTFT 0.20 (the ALLD figure is high mostly because most of the
    population was one ALLD family: Q = 0.59). In the parent-cell test arm: GTFT 0.116, ALLC 0.035, WSLS 0.027,
    TFT 0.015, ALLD 0.008.
- **Partner strategy assortment (reported, no bar; share of a focal strategy's partners over pair-steps against
  the population share at those steps, pooled over runs):**

  | Arm | Focal | Reciprocator partners / population | ALLC partners / population | ALLD partners / population |
  | --- | --- | --- | --- | --- |
  | Test, random | all five | within 0.007 of the population shares | | |
  | Shuffled, random | all five | within 0.006 of the population shares | | |
  | Test, parent-cell | ALLC | 0.888 / 0.910 | 0.111 / 0.089 | 0.001 / 0.001 |
  | | ALLD | 0.914 / 0.921 | 0.075 / 0.076 | 0.012 / 0.003 |
  | | TFT, GTFT | within 0.002 of the population shares | | |
  | | WSLS | 0.933 / 0.922 | 0.065 / 0.077 | 0.002 / 0.002 |
  | Shuffled, parent-cell | ALLC | 0.068 / 0.080 | 0.227 / 0.015 | 0.705 / 0.905 |
  | | TFT | 0.377 / 0.172 | 0.006 / 0.007 | 0.618 / 0.821 |
  | | GTFT | 0.409 / 0.236 | 0.005 / 0.006 | 0.586 / 0.758 |
  | | WSLS | 0.415 / 0.243 | 0.006 / 0.006 | 0.579 / 0.751 |
  | | ALLD | 0.060 / 0.077 | 0.006 / 0.007 | 0.935 / 0.916 |

  In the parent-cell shuffled arm a TFT's partner was a reciprocator in 0.38 of its pair-steps against a
  population share of 0.17, and an ALLC's partner an ALLC in 0.23 against 0.015: strategies were paired with
  their own kind clearly more often than by chance. The arm still failed both endpoints in every run.
- **Encounters (reported, no bar; pooled over all steps and runs of an arm):**

  | Arm | Retention | Unpaired share | New pairs per individual-step | New pairs where both remember each other | Mean completed spell (steps) | Spells ended by a death |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.886 | 0.045 | 0.059 | 0.040 | 8.1 | 0.087 |
  | Shuffled, random | 0.884 | 0.130 | 0.070 | 0.061 | 6.2 | 0.317 |
  | Test, parent-cell | 0.886 | 0.045 | 0.059 | 0.039 | 8.1 | 0.088 |
  | Shuffled, parent-cell | 0.886 | 0.126 | 0.069 | 0.061 | 6.4 | 0.311 |

  Retention is as in rung 11b (0.886). The grid holds 1.55 individuals per cell in the test arms and 0.53 in the
  shuffled arms.
- **Population (reported, no bar; means over runs):**

  | Arm | N final | N min | Births per step | Deaths per step | Turnovers per run | Mutations per run | Mean age at death |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 1,399 (1,355-1,435) | 1,180 | 8.54 | 8.55 | 307 | 4,273 | 162 |
  | Shuffled, random | 472 (447-507) | 418 | 11.99 | 12.02 | 1,268 | 5,990 | 39 |
  | Test, parent-cell | 1,397 (1,355-1,448) | 1,170 | 8.64 | 8.65 | 310 | 4,322 | 161 |
  | Shuffled, parent-cell | 482 (439-515) | 422 | 11.48 | 11.51 | 1,187 | 5,743 | 42 |

  The slow turnover of rung 12's test arms (about 20 turnovers, mean age at death about 2,300) did not appear
  in these runs (other seeds and another food rule): the test arms turned over about 307-310 times in the 50,000 steps with a mean age at death of about 160
  steps, close to rung 11b's (about 275 turnovers, age 180; other seeds, so a description). The endpoint in the
  test arms is read after about 4,300 mutations per run, about 1,070 of them to ALLD.
- **Births and deaths by strategy (reported, no bar; pooled over the runs of an arm, per 1,000 individual-steps;
  births by parent strategy before mutation, deaths by strategy at death):**

  | Arm | | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | births | 6.46 | 4.57 | 5.86 | 6.10 | 6.24 |
  | | deaths | 6.64 | 17.6 | 7.67 | 6.04 | 6.38 |
  | Test, parent-cell | births | 6.43 | 4.65 | 5.89 | 6.15 | 6.37 |
  | | deaths | 6.52 | 16.9 | 7.84 | 6.08 | 6.52 |
  | Shuffled, random | births | 25.5 | 25.5 | 21.9 | 20.2 | 20.7 |
  | | deaths | 39.2 | 25.2 | 26.3 | 27.5 | 28.2 |
  | Shuffled, parent-cell | births | 22.1 | 24.0 | 21.4 | 19.6 | 20.0 |
  | | deaths | 30.2 | 23.7 | 22.9 | 23.6 | 23.9 |

  In the test arms an ALLD died about three times as fast as a GTFT (17-18 against 6.0-6.1 per 1,000
  individual-steps) and had fewer births (4.6 against 6.1). In the shuffled arms ALLD was the only strategy with
  births at or above its deaths.
- **The shuffled control (reported, no bar):** default reads (no other remembered partner) 0.270 of the reciprocal
  reads with random births and 0.262 with parent-cell births (rung 11b: 0.200 and 0.195, other seeds); mean redirect candidates
  1.56 and 1.58. At the redirected reads, the source partner was of the current partner's family in 0.534
  (random) and 0.380 (parent-cell) of reads; the redirected record equalled the actor's own record of the current
  partner in 0.423 and 0.362, and the source partner's remembered act equalled the current partner's in 0.836 and
  0.707.
- **Against the pilot and the prediction:**
  - "Met: both test arms meet E1 and both shuffled arms fail E1 and E2": observed (100/100, 100/100, 0/100,
    0/100). The prediction came from the pilot's three runs per arm, so this is a replication on fresh seeds, not
    a blind prediction.
  - Populations "about 1,390 (test) and 470-485 (shuffled)": measured 1,395 and 1,400; 471 and 481.
  - "2,000 units caught per step in every arm": measured 2,000.0 in every arm (last 10,000 steps).
  - Family-identity assortment among partners "about 0.02 (parent-cell test) and about 0.24 (parent-cell
    shuffled)": measured 0.021 and 0.241.
  - The part held with least confidence (the parent-cell shuffled arm, because of its high family assortment):
    it failed in 100/100 runs.
  - Turnover (no prediction): about 307-310 turnovers per run in the test arms.
- **What it shows:** with food that appears as prey on the grid and is caught by a predator on the same cell,
  the endpoint counts are as in rung 11b: with intact partner-indexed memory cooperation is maintained under
  both birth rules (100/100 each), and with reads redirected to other partners' records it is not (0/100 on E1
  and E2 under both). This is consistent with direct reciprocity when food comes as prey that must be found on
  the grid. It is a statement about the whole prey mechanism (lumpy income, a standing stock of uncaught prey,
  competition on a cell), not about locality alone. The arms differ in more than memory at the endpoint: the
  collapsed controls hold about a third of the test arms' population on the same total food, catch about three
  times as much per head, and turn over about four times as often. Gifts still create energy (b = 1.5, c = 0.5),
  prey appear at a fixed rate whatever the predators do (they do not move, breed, eat or die), and movement is
  random (predators do not search for prey). The result is conditional on L = 30, movement 0.2, 100 prey per step
  and 20 units per prey, read at step 50,000 only. It does not separate kin from network effects.
- **Codex check of this section (2026-12-07, gpt-reserve, medium):** every number recomputed from the CSV and the
  per-row log (all 400 rows) and the verdict checked against the registered pass rule; no numerical mismatch, and
  the verdict confirmed. Reworded per the check: the comparisons with rungs 11b and 12 say that they are across
  other seeds (and for rung 12 another food rule), and the summary states the endpoint counts instead of "the
  pattern holds".

## Rung 13b: prey that breed (2026-12-08)

- **Pre-registration:** `README.md`, section "Rung 13b". Drafted 2026-12-07 after rung 13a's result with a pilot
  screen (`rung13b_prey_births/SCREEN_RUNG13B.md`; commit `6889f12`, revised per a Codex review of the draft) and
  agreed by the user the same day as drafted (ρ = 0.3, 5 immigrants per step). Model, runner and tests in
  `b8071cd` (Codex code review and targeted re-review findings fixed before that commit). The run was made at
  `b8071cd`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung13b_prey_births.run`
  from the repo root (140 min on 16 processes, started 2026-12-07; the measured estimate was about 2.5 hours, up
  to about 3.25). Seeds 1900-1999, four arms paired on seed, rung 13a's literal with `food_source` =
  "prey_births" (`prey_birth_rate` 0.3, `prey_immigrants` 5, `prey_start` 100, 20 units per prey). Every row
  carries the registered model class (`PreyBirthsGridTest`, `PreyBirthsGridShuffled`, `PreyBirthsLocalTest`,
  `PreyBirthsLocalShuffled`) and configuration fingerprint (random-birth arms `138ef204ba09838c`, parent-cell
  arms `ee0f4cebc63a7f41`). Realized failure rate 0.0494-0.0506 in every run. All 400 rows passed validation,
  and every per-step check in the model held (energy residual at most 6.4 × 10⁻¹⁶; prey appeared = caught + lost
  + standing; no prey left on a cell with a predator; at most one prey per cell after the food phase; units
  handed out = 20 × prey caught). The total store never rose above its starting 200,000 and N not above 2,014
  (bounds 3,610,000 and 144,400). No predator population died out; every run reached step 50,000. This is the
  first and only launch.
- **Raw output:** `rung13b_prey_births/data/rung13b_replicates.csv` and the per-row log
  `rung13b_prey_births/data/rung13b_row_log.jsonl`. The run log and `rung13b_partial.jsonl` are not committed.
- **Result: met, as predicted from the pilot.** Both test arms meet E1 in 100/100 runs (bar ≥ 80) and both
  shuffled arms meet E1 and E2 in 0/100 (bar ≤ 20 each). By the registered outcome table the result is
  **consistent with** direct reciprocity under both birth rules with prey that breed. The design does not
  separate kin from network effects and does not exclude a joint contribution of intact memory and spatial
  structure. ρ = 0.3 was chosen after seeing the pilot, so this is a replication of the pilot on fresh seeds and
  100 runs per arm, not a blind test.

| Arm | E1 | E2 | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS | N, last 10,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test, random births | **100/100** (bar ≥ 80) | 100/100 | 0.845 | 0.002 | 0.060 | 0.013 | 0.825 | 0.100 | 587 (584-592) |
| Shuffled, random births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.015 | 0.964 | 0.004 | 0.016 | 0.009 | 0.008 | 343 (342-344) |
| Test, parent-cell births | **100/100** (bar ≥ 80) | 100/100 | 0.853 | 0.001 | 0.123 | 0.010 | 0.782 | 0.083 | 594 (590-598) |
| Shuffled, parent-cell births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.049 | 0.881 | 0.006 | 0.084 | 0.017 | 0.013 | 352 (348-357) |

(N: mean of `N_before` over the last 10,000 steps; mean over runs, range of the run means.)

- **Details:**
  - Test, random births: final cooperation 0.791-0.893, final ALLD at most 0.008, reciprocal share at least 0.780.
  - Test, parent-cell births: final cooperation 0.814-0.892, final ALLD at most 0.007, reciprocal share at least
    0.770. Final ALLC 0.022-0.224 (mean 0.123, against 0.060 with random births).
  - Shuffled, random births: final cooperation at most 0.039, final ALLD 0.911-0.994.
  - Shuffled, parent-cell births: final cooperation 0.005-0.107 (median 0.048), final ALLD 0.742-0.977 (median
    0.888), reciprocal share 0.020-0.255 (median 0.103). It fails E1 on cooperation, on the reciprocal share and
    on ALLD in every run.
  - Cooperation pooled over the last 1,000 steps: 0.844, 0.015, 0.852 and 0.048 (arms in the table's order).
    Gives per individual-step (unpaired individuals included): 2.26, 0.056, 2.29 and 0.142.
- **Prey (reported, no bar; per step, means over runs, range of the run values in brackets; "late" is the last
  10,000 steps):**

  | Arm | Prey born, whole run / late | Immigrants | Prey caught, whole run / late | Prey lost to crowding, whole run / late | Prey standing after the food phase, whole run / late | Highest prey standing in a run |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 54.1 / 54.0 (53.3-54.5) | 5 | 47.7 / 47.7 (47.4-48.1) | 11.3 / 11.3 (11.0-11.5) | 180 / 180 (177-182) | 623 (555-692) |
  | Shuffled, random | 126.3 / 126.5 (126.2-126.8) | 5 | 71.8 / 71.9 (71.8-72.1) | 59.4 / 59.6 (59.3-59.9) | 421 / 422 (421-423) | 620 (569-688) |
  | Test, parent-cell | 53.6 / 53.4 (52.6-54.1) | 5 | 47.4 / 47.4 (46.9-47.7) | 11.2 / 11.1 (10.7-11.3) | 179 / 178 (176-180) | 645 (565-715) |
  | Shuffled, parent-cell | 129.1 / 129.5 (127.8-130.9) | 5 | 71.9 / 72.0 (71.8-72.2) | 62.2 / 62.5 (60.8-64.0) | 430 / 432 (425-437) | 646 (585-701) |

  | Arm | Share of all prey that were caught | Share lost to crowding | Share of individual-steps with a catch | Units caught per individual per step, late | Predators on the cell per prey caught | Predators per cell |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.808 | 0.192 | 0.078 | 1.63 | 1.24 | 0.65 |
  | Shuffled, random | 0.547 | 0.453 | 0.189 | 4.20 | 1.13 | 0.38 |
  | Test, parent-cell | 0.809 | 0.191 | 0.076 | 1.59 | 1.24 | 0.66 |
  | Shuffled, parent-cell | 0.536 | 0.464 | 0.184 | 4.09 | 1.15 | 0.39 |

  (Shares of all prey that appeared in the arm's 100 runs: the 100 at the start, births and immigrants; the rest
  still stood at the end. Units caught per individual: 20 × prey caught per step over the last 10,000 steps
  divided by N over those steps, from the arm means. Predators on the cell per prey caught: weighted by prey,
  whole run.)

  Food per individual-step by strategy, whole run, pooled over the runs of an arm:

  | Arm | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- |
  | Test, random | 1.61 | 1.63 | 1.56 | 1.62 | 1.62 |
  | Shuffled, random | 4.23 | 4.19 | 3.75 | 3.43 | 3.45 |
  | Test, parent-cell | 1.57 | 1.62 | 1.53 | 1.60 | 1.60 |
  | Shuffled, parent-cell | 3.88 | 4.10 | 3.87 | 3.52 | 3.50 |

  Unlike in rung 13a's runs (other seeds and another prey rule), the amount of food now differs between the arms. The test arms held about 590 predators,
  kept the prey down at about 180 standing, and caught about 48 prey per step (about 950 units). The collapsed
  controls held about 345-350 predators, left about 420-430 prey standing, and caught about 72 per step (about
  1,440 units): fewer predators with more prey and a larger total catch, about 2.6 times as much per head. In
  the test arms about four in five prey that appeared were caught; in the controls about half were lost to the
  crowding limit. Births supplied 91-96% of the prey that appeared and the immigrants the rest. As in rung 13a,
  the by-strategy figures are whole-run averages and not a measure of how well a strategy finds food.
- **The start and steps without prey (reported, no bar):** in every arm the 2,000 starting predators first ate
  the prey down and their own numbers then fell: the lowest N of a run was 153-159 on average in every arm
  (range 106-218 over all 400 runs), and by history entry 1,000 the populations were near their later levels
  (584, 343, 586 and 360 on average). No prey stood after the food phase at some step in 78, 85, 88 and 90 of the
  100 runs (arms in the table's order); the first such step was step 3-49 (medians 12.5-15), and a run had at
  most 21 such steps (median 3-4 among all runs). The prey then returned, which without immigrants they could
  not have done after a step with none standing. When the later steps without prey fell is not recorded.
- **Stability over the run (reported, no bar):** per run, the number of the 41 share-history entries from step
  10,000 to 50,000 with reciprocal ≥ 0.50 and ALLD ≤ 0.25 (not counts of E1 over time; see rung 11c).

  | Arm | Mean entries of 41 | Range | Runs with all 41 |
  | --- | --- | --- | --- |
  | Test, random births | 41.0 | 41-41 | 100 |
  | Shuffled, random births | 0.0 | 0-0 | 0 |
  | Test, parent-cell births | 41.0 | 41-41 | 100 |
  | Shuffled, parent-cell births | 0.0 | 0-0 | 0 |

  Among a run's 41 entries the ALLD share was at most 0.013 (random) and 0.015 (parent-cell) in the test arms
  (reciprocal share at least 0.74 and 0.62), at least 0.88 in the random-birth shuffled arm and at least 0.63 in
  the parent-cell shuffled arm (where the reciprocal share reached at most 0.36).
- **Family-identity assortment (reported, no bar):** r = (P − Q) / (1 − Q), as in rung 11b; pooled over the runs
  of an arm (range of the run values in brackets).

  | Arm | r, pair-steps | r, pair-steps, last 10,000 steps | r, new pairs | P / Q (pair-steps) | Parent-offspring share of pair-steps | r, all pairs within distance 1 | Families at the end |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | −0.001 (−0.002 to 0.000) | −0.001 | 0.000 | 0.184 / 0.185 | 0.0009 | 0.000 | 28 (18-40) |
  | Shuffled, random | −0.001 (−0.005 to 0.002) | −0.003 | 0.004 | 0.645 / 0.645 | 0.0017 | −0.002 | 9 (4-18) |
  | Test, parent-cell | 0.046 (0.045-0.047) | 0.045 (0.040-0.049) | 0.049 | 0.180 / 0.141 | 0.035 | 0.036 | 32 (19-42) |
  | Shuffled, parent-cell | 0.167 (0.162-0.171) | 0.169 (0.153-0.185) | 0.185 | 0.507 / 0.408 | 0.106 | 0.123 | 14 (7-25) |

  - In the parent-cell shuffled arm no run reached the benchmark c / b = 1/3 over the last 10,000 steps (highest
    run value 0.185). As in rung 11b, a family is a line without a strategy mutation, so r measures the excess
    over a background and the benchmark is a reference point, not a test of Hamilton's rule.
  - The parent-cell test arm's 0.046 is about twice rung 13a's 0.021, and the parent-cell shuffled arm's 0.167 is
    below rung 13a's 0.241 (other seeds and another prey rule, so a description).
  - Per focal strategy, the share of partners of the focal's own family in the parent-cell shuffled arm: ALLD
    0.56, TFT 0.23, GTFT 0.16, WSLS 0.16, ALLC 0.16 (the ALLD figure is high mostly because much of the
    population was one ALLD family: Q = 0.41). In the parent-cell test arm: GTFT 0.213, ALLC 0.088, WSLS 0.055,
    TFT 0.032, ALLD 0.017.
- **Partner strategy assortment (reported, no bar; share of a focal strategy's partners over pair-steps against
  the population share at those steps, pooled over runs):**

  | Arm | Focal | Reciprocator partners / population | ALLC partners / population | ALLD partners / population |
  | --- | --- | --- | --- | --- |
  | Test, random | all five | within 0.007 of the population shares | | |
  | Shuffled, random | all five | within 0.004 of the population shares | | |
  | Test, parent-cell | ALLC | 0.805 / 0.851 | 0.193 / 0.147 | 0.002 / 0.002 |
  | | ALLD | 0.857 / 0.872 | 0.121 / 0.123 | 0.022 / 0.005 |
  | | TFT, GTFT | within 0.005 of the population shares | | |
  | | WSLS | 0.900 / 0.878 | 0.098 / 0.120 | 0.002 / 0.002 |
  | Shuffled, parent-cell | ALLC | 0.108 / 0.123 | 0.163 / 0.010 | 0.729 / 0.867 |
  | | TFT | 0.341 / 0.180 | 0.005 / 0.005 | 0.654 / 0.815 |
  | | GTFT | 0.389 / 0.259 | 0.005 / 0.005 | 0.607 / 0.736 |
  | | WSLS | 0.409 / 0.284 | 0.005 / 0.005 | 0.587 / 0.711 |
  | | ALLD | 0.098 / 0.118 | 0.005 / 0.006 | 0.898 / 0.877 |

  In the parent-cell shuffled arm a TFT's partner was a reciprocator in 0.34 of its pair-steps against a
  population share of 0.18, and an ALLC's partner an ALLC in 0.16 against 0.010: strategies were paired with
  their own kind clearly more often than by chance. The arm still failed both endpoints in every run. In the
  parent-cell test arm an ALLC's partner was an ALLC in 0.19 of its pair-steps against 0.15.
- **Encounters (reported, no bar; pooled over all steps and runs of an arm):**

  | Arm | Retention | Unpaired share | New pairs per individual-step | New pairs where both remember each other | Mean completed spell (steps) | Spells ended by a death |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.885 | 0.106 | 0.055 | 0.099 | 8.1 | 0.085 |
  | Shuffled, random | 0.884 | 0.176 | 0.063 | 0.098 | 6.5 | 0.277 |
  | Test, parent-cell | 0.886 | 0.105 | 0.056 | 0.099 | 8.1 | 0.088 |
  | Shuffled, parent-cell | 0.885 | 0.169 | 0.064 | 0.095 | 6.5 | 0.281 |

  Retention is as in rungs 11b and 13a (0.886). The grid is sparser than in rung 13a (0.65 against 1.55
  individuals per cell in the test arms), about one individual-step in ten is unpaired in the test arms (0.045 in
  rung 13a), and about one new pair in ten is between two who remember each other (0.04 in rung 13a's test
  arms). These comparisons are across other seeds and another prey rule.
- **Population (reported, no bar; means over runs):**

  | Arm | N final | N min | Births per step | Deaths per step | Turnovers per run | Mutations per run | Mean age at death |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 588 (551-633) | 153 | 4.10 | 4.13 | 351 | 2,049 | 142 |
  | Shuffled, random | 344 (323-373) | 158 | 7.29 | 7.32 | 1,062 | 3,635 | 47 |
  | Test, parent-cell | 590 (538-634) | 156 | 4.00 | 4.02 | 338 | 1,997 | 147 |
  | Shuffled, parent-cell | 353 (325-376) | 159 | 6.97 | 7.01 | 989 | 3,487 | 51 |

  The lowest N is the trough after the start (see above), not a later low. The endpoint in the test arms is read
  after about 340-350 turnovers and about 2,000 mutations per run, about 500 of them to ALLD.
- **Births and deaths by strategy (reported, no bar; pooled over the runs of an arm, per 1,000 individual-steps;
  births by parent strategy before mutation, deaths by strategy at death):**

  | Arm | | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | births | 7.31 | 5.09 | 6.50 | 6.95 | 7.08 |
  | | deaths | 7.51 | 17.6 | 8.95 | 6.90 | 7.33 |
  | Test, parent-cell | births | 6.86 | 5.07 | 6.21 | 6.68 | 7.02 |
  | | deaths | 6.89 | 16.0 | 9.07 | 6.63 | 7.31 |
  | Shuffled, random | births | 18.0 | 21.4 | 17.6 | 15.5 | 15.6 |
  | | deaths | 31.1 | 21.1 | 22.0 | 23.2 | 24.0 |
  | Shuffled, parent-cell | births | 15.9 | 20.2 | 17.2 | 15.2 | 15.3 |
  | | deaths | 24.5 | 20.0 | 17.9 | 19.2 | 19.5 |

  In the test arms an ALLD died about two and a half times as fast as a GTFT (16-18 against 6.6-6.9 per 1,000
  individual-steps) and had fewer births (5.1 against 6.7-7.0). In the shuffled arms ALLD was the only strategy
  with births at or above its deaths.
- **The shuffled control (reported, no bar):** default reads (no other remembered partner) 0.245 of the reciprocal
  reads with random births and 0.225 with parent-cell births; mean redirect candidates 1.67 and 1.76. At the
  redirected reads, the source partner was of the current partner's family in 0.482 (random) and 0.319
  (parent-cell) of reads; the redirected record equalled the actor's own record of the current partner in 0.485
  and 0.428, and the source partner's remembered act equalled the current partner's in 0.871 and 0.749.
- **Against the pilot and the prediction:**
  - "Met: both test arms meet E1 and both shuffled arms fail E1 and E2": observed (100/100, 100/100, 0/100,
    0/100). The prediction came from the pilot's three runs per arm, so this is a replication on fresh seeds, not
    a blind prediction.
  - Populations "about 590 (test) and 345-350 (shuffled)": measured 587 and 594; 343 and 352.
  - Prey standing "about 180 (test) and 425-430 (shuffled)": measured 180 and 178; 422 and 432.
  - Prey caught per step "about 48 (test) and 72 (shuffled)": measured 47.7 and 47.4; 71.9 and 72.0.
  - Family-identity assortment among partners "about 0.046 (parent-cell test) and about 0.17 (parent-cell
    shuffled)": measured 0.046 and 0.167.
  - "About 340-350 turnovers in the test arms": measured 351 (random) and 338 (parent-cell).
  - "The prey stand at zero at some step in the first 30 or so steps of most runs and return through
    immigration": 78-90 of 100 runs per arm had a step without prey, the first at step 3-49.
  - "No predator population dies out": none did.
  - The part held with least confidence (the parent-cell test arm, because of the share of unconditional
    cooperators at ρ = 0.1 in the pilot): it met E1 in 100/100 runs; its final ALLC share was 0.123 on average
    and at most 0.224.
- **What it shows:** with prey that breed, so that the predators' food depends on how many prey their own
  hunting leaves standing, the endpoint counts are as in rungs 11b and 13a (other seeds and other food rules, so
  a description): with intact partner-indexed memory
  cooperation is maintained under both birth rules (100/100 each), and with reads redirected to other partners'
  records it is not (0/100 on E1 and E2 under both). This is consistent with direct reciprocity when the food is
  a prey population that predation keeps down. The arms differ in more than memory at the endpoint: the
  collapsed controls hold about 0.6 of the test arms' predators, leave more than twice as many prey standing,
  catch about one and a half times as much food in total, and turn over about three times as often. The run
  does not say which of these follows from which. Gifts still create energy (b = 1.5, c = 0.5); prey do not
  move, eat or starve, their offspring land anywhere on the grid, and 5 prey arrive from outside per step
  (the pilot's runs without them died out, at the settings and seeds piloted); movement is random (predators do
  not search for prey). The result is conditional on L = 30, movement 0.2, ρ = 0.3, 5 immigrants per step, one
  prey per predator-free cell and 20 units per prey, read at step 50,000 only, and it says nothing about ρ = 0.1,
  where the pilot's parent-cell arms frayed. It does not separate kin from network effects.
- **Codex check of this section (2026-12-08, gpt-reserve, medium):** every number recomputed from the CSV and the
  per-row log (all 400 rows) and the verdict checked against the registered pass rule; no numerical mismatch, the
  verdict confirmed, and no causal overstatement found. Reworded per the check: the two comparisons with rungs
  11b and 13a that lacked it now say that they are across other seeds and other food rules.

## Rung 13c: prey that move (2026-12-08)

- **Pre-registration:** `README.md`, section "Rung 13c". Drafted 2026-12-08 after rung 13b's result with a pilot
  screen (`rung13c_prey_move/SCREEN_RUNG13C.md`; commit `e5868c6`, revised per a Codex review of the draft) and
  agreed by the user the same day as drafted (prey movement rate μ = 0.2). Model, runner and tests in `97b70f5`
  (Codex code review findings fixed before that commit). The run was made at `97b70f5`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung13c_prey_move.run`
  from the repo root (104 min on 16 processes, started 2026-12-08; the measured estimate was about 1.5 hours, up
  to about 2). Seeds 2000-2099, four arms paired on seed, rung 13b's literal with `food_source` =
  "prey_births_move" and `prey_move_probability` 0.2 (`prey_birth_rate` 0.3, `prey_immigrants` 5, `prey_start`
  100, 20 units per prey). Every row carries the registered model class (`PreyMoveGridTest`,
  `PreyMoveGridShuffled`, `PreyMoveLocalTest`, `PreyMoveLocalShuffled`) and configuration fingerprint
  (random-birth arms `8b462bb0194dd001`, parent-cell arms `485450bafe5a89fd`). Realized failure rate
  0.0494-0.0506 in every run. All 400 rows passed validation, and every per-step check in the model held (energy
  residual at most 8.1 × 10⁻¹⁶; rung 13b's prey checks; at most one prey per cell before the movement and after
  the crowding; movement left the number of prey unchanged; every mover ended at distance 1 from its cell). The
  total store never rose above its starting 200,000 and N not above 2,014 (bounds 3,610,000 and 144,400). No
  predator population died out; every run reached step 50,000. This is the first and only launch.
- **Raw output:** `rung13c_prey_move/data/rung13c_replicates.csv` and the per-row log
  `rung13c_prey_move/data/rung13c_row_log.jsonl`. The run log and `rung13c_partial.jsonl` are not committed.
- **Result: met, as predicted from the pilot.** Both test arms meet E1 in 100/100 runs (bar ≥ 80) and both
  shuffled arms meet E1 and E2 in 0/100 (bar ≤ 20 each). By the registered outcome table the result is
  **consistent with** direct reciprocity under both birth rules with prey that breed and move. The design does
  not separate kin from network effects and does not exclude a joint contribution of intact memory and spatial
  structure. μ = 0.2 was chosen after seeing the pilot, so this is a replication of the pilot on fresh seeds and
  100 runs per arm, not a blind test.

| Arm | E1 | E2 | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS | N, last 10,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test, random births | **100/100** (bar ≥ 80) | 100/100 | 0.845 | 0.002 | 0.067 | 0.012 | 0.816 | 0.103 | 430 (428-433) |
| Shuffled, random births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.015 | 0.966 | 0.004 | 0.015 | 0.008 | 0.007 | 234 (232-235) |
| Test, parent-cell births | **100/100** (bar ≥ 80) | 100/100 | 0.855 | 0.002 | 0.149 | 0.011 | 0.751 | 0.086 | 437 (433-441) |
| Shuffled, parent-cell births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.100 | 0.760 | 0.006 | 0.194 | 0.022 | 0.018 | 247 (238-259) |

(N: mean of `N_before` over the last 10,000 steps; mean over runs, range of the run means.)

- **Details:**
  - Test, random births: final cooperation 0.796-0.899, final ALLD at most 0.011, reciprocal share at least 0.782.
  - Test, parent-cell births: final cooperation 0.803-0.913, final ALLD at most 0.014, reciprocal share at least
    0.671 (bar 0.50). Final ALLC 0.020-0.329 (mean 0.149, against 0.067 with random births).
  - Shuffled, random births: final cooperation at most 0.044, final ALLD 0.932-1.000.
  - Shuffled, parent-cell births: final cooperation 0.014-0.221 (median 0.100), final ALLD 0.529-0.983 (median
    0.758), reciprocal share 0.017-0.452 (median 0.233). It fails E1 on cooperation, on the reciprocal share and
    on ALLD in every run. These margins are narrower than in rung 13b's runs (other seeds and another prey rule),
    where the highest values were 0.107 (cooperation) and 0.255 (reciprocal share) and the lowest ALLD 0.742.
  - Cooperation pooled over the last 1,000 steps: 0.844, 0.016, 0.854 and 0.108 (arms in the table's order).
    Gives per individual-step (unpaired individuals included): 2.17, 0.060, 2.21 and 0.278.
- **Prey (reported, no bar; per step, means over runs, range of the run values in brackets; "late" is the last
  10,000 steps):**

  | Arm | Prey born, whole run / late | Immigrants | Prey caught, whole run / late | Prey lost to crowding, whole run / late | Prey standing after the food phase, whole run / late | Highest prey standing in a run |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 43.7 / 43.6 (43.1-44.1) | 5 | 37.3 / 37.3 (37.0-37.5) | 11.4 / 11.4 (11.0-11.6) | 146 / 145 (144-147) | 434 (378-483) |
  | Shuffled, random | 96.2 / 96.4 (96.0-96.9) | 5 | 48.8 / 48.9 (48.6-49.1) | 52.4 / 52.6 (52.1-53.1) | 321 / 321 (320-323) | 435 (397-486) |
  | Test, parent-cell | 43.1 / 43.0 (42.3-43.9) | 5 | 36.9 / 36.9 (36.6-37.4) | 11.2 / 11.1 (10.7-11.5) | 144 / 143 (141-146) | 450 (395-499) |
  | Shuffled, parent-cell | 95.3 / 95.6 (91.8-98.3) | 5 | 48.6 / 48.7 (48.4-48.9) | 51.7 / 51.9 (48.0-54.7) | 318 / 319 (306-327) | 447 (395-492) |

  | Arm | Share of all prey that were caught | Share lost to crowding | Share of individual-steps with a catch | Units caught per individual per step, late | Predators on the cell per prey caught | Predators per cell |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.765 | 0.235 | 0.082 | 1.73 | 1.20 | 0.48 |
  | Shuffled, random | 0.482 | 0.518 | 0.187 | 4.18 | 1.10 | 0.26 |
  | Test, parent-cell | 0.768 | 0.232 | 0.081 | 1.69 | 1.21 | 0.49 |
  | Shuffled, parent-cell | 0.484 | 0.515 | 0.177 | 3.93 | 1.13 | 0.28 |

  (Shares of all prey that appeared in the arm's 100 runs: the 100 at the start, births and immigrants; the rest
  still stood at the end. Units caught per individual: 20 × prey caught per step over the last 10,000 steps
  divided by N over those steps, from the arm means. Predators on the cell per prey caught: weighted by prey,
  whole run.)

  Prey movement (new in this rung; pooled over the runs of an arm, whole run; the figures for the last 10,000
  steps differ by at most 0.001):

  | Arm | Share of prey-steps with a move | Moves in which the prey was caught in the same step | Share of all prey caught that had moved in that step |
  | --- | --- | --- | --- |
  | Test, random | 0.200 | 0.323 | 0.253 |
  | Shuffled, random | 0.200 | 0.201 | 0.264 |
  | Test, parent-cell | 0.200 | 0.327 | 0.255 |
  | Shuffled, parent-cell | 0.200 | 0.204 | 0.266 |

  (A prey-step is a prey standing at the start of a step's food phase. Per run the share of prey-steps with a
  move was 0.1997-0.2004.) About a third of the prey that moved in the test arms, and about a fifth in the
  shuffled arms, moved onto a cell with a predator and were caught in that step; about a quarter of all prey
  caught had moved in the step of their capture. The run has no arm without prey movement, so it does not
  measure what movement adds to the catch.

  Food per individual-step by strategy, whole run, pooled over the runs of an arm:

  | Arm | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- |
  | Test, random | 1.72 | 1.71 | 1.63 | 1.73 | 1.72 |
  | Shuffled, random | 4.17 | 4.18 | 3.54 | 3.15 | 3.20 |
  | Test, parent-cell | 1.65 | 1.74 | 1.58 | 1.69 | 1.69 |
  | Shuffled, parent-cell | 3.65 | 3.99 | 3.70 | 3.35 | 3.36 |

  As in rung 13b, the amount of food differs between the arms. The test arms held about 430-435 predators, kept
  the prey down at about 145 standing, and caught about 37 prey per step (about 740 units). The collapsed
  controls held about 235-250 predators, left about 320 prey standing, and caught about 49 per step (about 975
  units): fewer predators with more prey and a larger total catch, about 2.3-2.4 times as much per head. In the test
  arms about three in four prey that appeared were caught; in the controls about half were lost to the crowding
  limit. Births supplied 90-95% of the prey that appeared and the immigrants the rest. Against rung 13b's runs
  (other seeds and no prey movement, so a description): fewer predators (about 430 against 590 in the test
  arms), fewer prey standing (145 against 180) and fewer prey caught per step (37 against 48). The by-strategy
  figures are whole-run averages and not a measure of how well a strategy finds food.
- **The start and steps without prey (reported, no bar):** in every arm the 2,000 starting predators first ate
  the prey down and their own numbers then fell: the lowest N of a run was 124-128 on average in every arm
  (range 91-168 over all 400 runs), and by history entry 1,000 the populations were near their later levels
  (426, 234, 429 and 259 on average). No prey stood after the food phase at some step in 100, 99, 99 and 98 of
  the 100 runs (arms in the table's order); the first such step was step 1-45 (medians 9-9.5; within the first
  30 steps in 99, 93, 95 and 95 of these runs), and a run had at most 23 such steps (median 7-8 among all runs).
  The prey then returned, which without immigrants they could not have done after a step with none standing.
  When the later steps without prey fell is not recorded.
- **Stability over the run (reported, no bar):** per run, the number of the 41 share-history entries from step
  10,000 to 50,000 with reciprocal ≥ 0.50 and ALLD ≤ 0.25 (not counts of E1 over time; see rung 11c).

  | Arm | Mean entries of 41 | Range | Runs with all 41 |
  | --- | --- | --- | --- |
  | Test, random births | 41.0 | 41-41 | 100 |
  | Shuffled, random births | 0.0 | 0-0 | 0 |
  | Test, parent-cell births | 41.0 | 41-41 | 100 |
  | Shuffled, parent-cell births | 0.0 | 0-0 | 0 |

  Among a run's 41 entries the ALLD share was at most 0.014 (random) and 0.018 (parent-cell) in the test arms
  (reciprocal share at least 0.70 and 0.52; the ALLC share reached 0.30 and 0.48), and at least 0.87 in the
  random-birth shuffled arm. In the parent-cell shuffled arm the ALLD share was at least 0.33 and the reciprocal
  share reached at most 0.66: 22 of the 100 runs had at least one entry with a reciprocal share of 0.50 or more
  (30 of the 4,100 entries), none together with ALLD ≤ 0.25. In rung 13b's runs this arm's reciprocal share
  reached at most 0.36 (other seeds and no prey movement).
- **Family-identity assortment (reported, no bar):** r = (P − Q) / (1 − Q), as in rung 11b; pooled over the runs
  of an arm (range of the run values in brackets).

  | Arm | r, pair-steps | r, pair-steps, last 10,000 steps | r, new pairs | P / Q (pair-steps) | Parent-offspring share of pair-steps | r, all pairs within distance 1 | Families at the end |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | −0.001 (−0.003 to 0.000) | −0.002 | −0.001 | 0.250 / 0.251 | 0.0013 | 0.000 | 21 (12-32) |
  | Shuffled, random | −0.002 (−0.008 to 0.001) | −0.006 | 0.004 | 0.695 / 0.696 | 0.0024 | −0.004 | 6 (1-11) |
  | Test, parent-cell | 0.063 (0.059-0.065) | 0.062 (0.053-0.068) | 0.067 | 0.228 / 0.176 | 0.047 | 0.052 | 25 (17-40) |
  | Shuffled, parent-cell | 0.223 (0.218-0.229) | 0.228 (0.217-0.246) | 0.238 | 0.485 / 0.337 | 0.143 | 0.171 | 13 (4-22) |

  - In the parent-cell shuffled arm no run reached the benchmark c / b = 1/3 over the last 10,000 steps (highest
    run value 0.246). As in rung 11b, a family is a line without a strategy mutation, so r measures the excess
    over a background and the benchmark is a reference point, not a test of Hamilton's rule.
  - Both parent-cell values are above rung 13b's (0.063 against 0.046 in the test arm, 0.223 against 0.167 in
    the shuffled arm; other seeds and no prey movement, so a description).
  - Per focal strategy, the share of partners of the focal's own family in the parent-cell shuffled arm: ALLD
    0.55, TFT 0.35, GTFT 0.23, WSLS 0.23, ALLC 0.23 (Q = 0.34). In the parent-cell test arm: GTFT 0.272, ALLC
    0.128, WSLS 0.073, TFT 0.041, ALLD 0.027.
- **Partner strategy assortment (reported, no bar; share of a focal strategy's partners over pair-steps against
  the population share at those steps, pooled over runs):**

  | Arm | Focal | Reciprocator partners / population | ALLC partners / population | ALLD partners / population |
  | --- | --- | --- | --- | --- |
  | Test, random | all five | within 0.007 of the population shares | | |
  | Shuffled, random | all five | within 0.005 of the population shares | | |
  | Test, parent-cell | ALLC | 0.746 / 0.805 | 0.252 / 0.192 | 0.002 / 0.002 |
  | | ALLD | 0.814 / 0.836 | 0.153 / 0.159 | 0.033 / 0.006 |
  | | TFT, GTFT | within 0.009 of the population shares | | |
  | | WSLS | 0.879 / 0.848 | 0.119 / 0.150 | 0.002 / 0.003 |
  | Shuffled, parent-cell | ALLC | 0.195 / 0.239 | 0.232 / 0.019 | 0.573 / 0.743 |
  | | TFT | 0.485 / 0.306 | 0.006 / 0.007 | 0.509 / 0.687 |
  | | GTFT | 0.511 / 0.360 | 0.006 / 0.006 | 0.484 / 0.634 |
  | | WSLS | 0.524 / 0.374 | 0.006 / 0.007 | 0.470 / 0.620 |
  | | ALLD | 0.180 / 0.231 | 0.006 / 0.007 | 0.814 / 0.762 |

  In the parent-cell shuffled arm a TFT's partner was a reciprocator in 0.49 of its pair-steps against a
  population share of 0.31, and an ALLC's partner an ALLC in 0.23 against 0.019: strategies were paired with
  their own kind clearly more often than by chance. The arm still failed both endpoints in every run. In the
  parent-cell test arm an ALLC's partner was an ALLC in 0.25 of its pair-steps against 0.19.
- **Encounters (reported, no bar; pooled over all steps and runs of an arm):**

  | Arm | Retention | Unpaired share | New pairs per individual-step | New pairs where both remember each other | Mean completed spell (steps) | Spells ended by a death |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.885 | 0.141 | 0.053 | 0.131 | 8.0 | 0.085 |
  | Shuffled, random | 0.883 | 0.246 | 0.058 | 0.135 | 6.5 | 0.266 |
  | Test, parent-cell | 0.885 | 0.139 | 0.054 | 0.130 | 8.0 | 0.089 |
  | Shuffled, parent-cell | 0.885 | 0.227 | 0.059 | 0.126 | 6.6 | 0.278 |

  Retention is as in rungs 11b to 13b. The grid is sparser than in rung 13b's runs (0.48 against 0.65
  individuals per cell in the test arms), about one individual-step in seven is unpaired in the test arms (one
  in ten in rung 13b), and about 13% of new pairs are between two who remember each other (10% in rung 13b).
  These comparisons are across other seeds and another prey rule.
- **Population (reported, no bar; means over runs):**

  | Arm | N final | N min | Births per step | Deaths per step | Turnovers per run | Mutations per run | Mean age at death |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 429 (392-474) | 125 | 3.22 | 3.26 | 377 | 1,609 | 132 |
  | Shuffled, random | 232 (213-254) | 128 | 4.76 | 4.80 | 1,018 | 2,378 | 49 |
  | Test, parent-cell | 438 (403-479) | 124 | 3.15 | 3.18 | 363 | 1,578 | 137 |
  | Shuffled, parent-cell | 246 (224-284) | 128 | 4.67 | 4.71 | 943 | 2,341 | 53 |

  The lowest N is the trough after the start (see above), not a later low. The endpoint in the test arms is read
  after about 360-380 turnovers and about 1,600 mutations per run, about 400 of them to ALLD.
- **Births and deaths by strategy (reported, no bar; pooled over the runs of an arm, per 1,000 individual-steps;
  births by parent strategy before mutation, deaths by strategy at death):**

  | Arm | | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | births | 7.77 | 5.22 | 6.76 | 7.46 | 7.55 |
  | | deaths | 7.96 | 17.5 | 9.55 | 7.41 | 7.87 |
  | Test, parent-cell | births | 7.23 | 5.82 | 6.46 | 7.16 | 7.55 |
  | | deaths | 7.23 | 15.6 | 9.75 | 7.12 | 7.93 |
  | Shuffled, random | births | 16.8 | 20.5 | 15.9 | 13.5 | 13.9 |
  | | deaths | 29.3 | 20.3 | 21.1 | 22.0 | 22.6 |
  | Shuffled, parent-cell | births | 15.9 | 19.6 | 16.5 | 14.6 | 14.9 |
  | | deaths | 22.0 | 19.4 | 16.8 | 18.0 | 18.1 |

  In the test arms an ALLD died more than twice as fast as a GTFT (15.6-17.5 against 7.1-7.4 per 1,000
  individual-steps) and had fewer births (5.2-5.8 against 7.2-7.5). In the shuffled arms ALLD was the only
  strategy with births above its deaths; in the parent-cell shuffled arm TFT came close (16.5 against 16.8).
- **The shuffled control (reported, no bar):** default reads (no other remembered partner) 0.260 of the reciprocal
  reads with random births and 0.235 with parent-cell births; mean redirect candidates 1.58 and 1.69. At the
  redirected reads, the source partner was of the current partner's family in 0.460 (random) and 0.316
  (parent-cell) of reads; the redirected record equalled the actor's own record of the current partner in 0.472
  and 0.375, and the source partner's remembered act equalled the current partner's in 0.845 and 0.670.
- **Against the pilot and the prediction:**
  - "Met: both test arms meet E1 and both shuffled arms fail E1 and E2": observed (100/100, 100/100, 0/100,
    0/100). The prediction came from the pilot's three runs per arm, so this is a replication on fresh seeds, not
    a blind prediction.
  - Populations "about 430-435 (test) and 235-250 (shuffled)": measured 430 and 437; 234 and 247.
  - Prey standing "about 145 (test) and 315-320 (shuffled)": measured 145 and 143; 321 and 319.
  - Prey caught per step "about 37 (test) and 49 (shuffled)": measured 37.3 and 36.9; 48.9 and 48.7.
  - Family-identity assortment among partners "about 0.063 (parent-cell test) and about 0.22 (parent-cell
    shuffled)": measured 0.063 and 0.223.
  - "About 365-380 turnovers in the test arms": measured 377 (random) and 363 (parent-cell).
  - "The prey stand at zero at some step in the first 30 or so steps of most runs and return through
    immigration": 98-100 of 100 runs per arm had a step without prey, the first at step 1-45 (within the first
    30 steps in 93-99 runs per arm).
  - "No predator population dies out": none did.
  - The part held with least confidence (the parent-cell arms in 100 runs): the test arm met E1 in 100/100 runs,
    with a final ALLC share of 0.149 on average and at most 0.329 (reciprocal share at least 0.671); the
    shuffled arm failed E1 and E2 in 100/100 runs, with final cooperation of 0.100 on average and at most 0.221
    (the pilot's three runs: 0.05-0.15).
- **What it shows:** with prey that breed and move at random, the endpoint counts are as in rungs 11b to 13b
  (other seeds and other food rules, so a description): with intact partner-indexed memory cooperation is
  maintained under both birth rules (100/100 each), and with reads redirected to other partners' records it is
  not (0/100 on E1 and E2 under both). This is consistent with direct reciprocity when the food is a prey
  population that breeds, moves at random and is kept down by predation. As in rung 13b the arms differ in more
  than memory at the endpoint: the collapsed controls hold about 0.55 of the test arms' predators, leave more
  than twice as many prey standing, catch about 1.3 times as much food in total, and turn over about 2.6-2.7 times
  as often. The run does not say which of these follows from which. With parent-cell births the shuffled
  control kept more cooperation and more reciprocators than in rung 13b's runs (final cooperation 0.100 against
  0.049, ALLD 0.760 against 0.881, family assortment 0.223 against 0.167; other seeds and no prey movement, so a description), still
  well below the bars at step 50,000 in every run. Gifts still create energy (b = 1.5, c = 0.5); prey do not
  flee, eat or starve, their offspring land anywhere on the grid, and 5 prey arrive from outside per step;
  predators move at random (they do not search for prey). The result is conditional on L = 30, predator
  movement 0.2, prey movement 0.2, ρ = 0.3, 5 immigrants per step, one prey per predator-free cell and 20 units
  per prey, read at step 50,000 only, and it says nothing about faster prey (μ = 0.5 or 1.0), where the pilot's
  populations were smaller and its margins narrower. It does not separate kin from network effects.
- **Codex check of this section (2026-12-08, gpt-reserve, medium):** every number recomputed from the CSV and the
  per-row log (all 400 rows) and the verdict checked against the registered pass rule; no numerical mismatch, the
  verdict confirmed, and no causal overstatement found. Reworded per the check: the comparison of the parent-cell
  shuffled arm with rung 13b in "What it shows" now says that rung 13b's prey did not move.

## Rung 13d: prey that eat grass and starve (2026-12-08)

- **Pre-registration:** `README.md`, section "Rung 13d". Drafted 2026-12-08 after rung 13c's result with a pilot
  screen (`rung13d_prey_grass/SCREEN_RUNG13D.md`; commit `a7f0cd8`, revised per a Codex review of the draft) and
  agreed by the user the same day as drafted (need m = g, one cell's regrowth). Model, runner and tests in
  `c924ffa` (Codex code review findings fixed before that commit). The run was made at `c924ffa`.
- **Run:** `./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung13d_prey_grass.run`
  from the repo root (146 min on 16 processes, started 2026-12-08; the measured estimate was about 2.3 hours).
  Seeds 2100-2199, four arms paired on seed, rung 13c's literal with `food_source` = "prey_grass", `grass_cap`
  20, `prey_store_cap` 20 and `prey_need_cells` 1 (`prey_birth_rate` 0.3, `prey_move_probability` 0.2,
  `prey_immigrants` 5, `prey_start` 100, 20 units per prey). Every row carries the registered model class
  (`PreyGrassGridTest`, `PreyGrassGridShuffled`, `PreyGrassLocalTest`, `PreyGrassLocalShuffled`) and
  configuration fingerprint (random-birth arms `18d7d55846f63d2c`, parent-cell arms `ee0db5d88f9a16b1`).
  Realized failure rate 0.0493-0.0505 in every run. All 400 rows passed validation, and every per-step check in
  the model held (energy residual at most 6.3 × 10⁻¹⁶; grass balance residual at most 7.3 × 10⁻¹²; prey store
  balance residual at most 4.5 × 10⁻¹²; birth residual at most 1.8 × 10⁻¹²; the correction at the starvation
  threshold summed to at most 2.4 × 10⁻¹² units per run and the grass floor to at most 1.2 × 10⁻¹²; movement left
  the number of prey unchanged; every mover ended at distance 1 from its cell). The prey never stood above
  1,209 (bound 81,450) and their stores never summed above 9,020 (bound 162,900); the predators' total store
  never rose above its starting 200,000 and N not above 2,015 (bounds 325,810,000 and 13,032,400). No predator
  population died out; every run reached step 50,000. This is the first and only launch.
- **Raw output:** `rung13d_prey_grass/data/rung13d_replicates.csv` and the per-row log
  `rung13d_prey_grass/data/rung13d_row_log.jsonl`. The run log and `rung13d_partial.jsonl` are not committed.
- **Result: met, as predicted from the pilot.** Both test arms meet E1 in 100/100 runs (bar ≥ 80) and both
  shuffled arms meet E1 and E2 in 0/100 (bar ≤ 20 each). By the registered outcome table the result is
  **consistent with** direct reciprocity under both birth rules with prey that breed, move, eat grass and
  starve. The design does not separate kin from network effects and does not exclude a joint contribution of
  intact memory and spatial structure. The need m = g was chosen after seeing the pilot, so this is a
  replication of the pilot on fresh seeds and 100 runs per arm, not a blind test.

| Arm | E1 | E2 | Mean final cooperation | Mean ALLD | Mean ALLC | Mean TFT | Mean GTFT | Mean WSLS | N, last 10,000 steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test, random births | **100/100** (bar ≥ 80) | 100/100 | 0.844 | 0.002 | 0.053 | 0.012 | 0.833 | 0.101 | 555 (552-557) |
| Shuffled, random births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.015 | 0.965 | 0.003 | 0.016 | 0.009 | 0.007 | 399 (398-400) |
| Test, parent-cell births | **100/100** (bar ≥ 80) | 100/100 | 0.854 | 0.002 | 0.141 | 0.011 | 0.761 | 0.084 | 557 (554-560) |
| Shuffled, parent-cell births | **0/100** (bar ≤ 20) | **0/100** (bar ≤ 20) | 0.032 | 0.923 | 0.004 | 0.046 | 0.014 | 0.013 | 405 (403-407) |

(N: mean of `N_before` over the last 10,000 steps; mean over runs, range of the run means.)

- **Details:**
  - Test, random births: final cooperation 0.795-0.882, final ALLD at most 0.011, reciprocal share at least 0.817.
  - Test, parent-cell births: final cooperation 0.815-0.897, final ALLD at most 0.006, reciprocal share at least
    0.638 (bar 0.50). Final ALLC 0.024-0.360 (mean 0.141, against 0.053 with random births).
  - Shuffled, random births: final cooperation at most 0.036, final ALLD 0.916-0.993.
  - Shuffled, parent-cell births: final cooperation 0.003-0.082 (median 0.030), final ALLD 0.802-0.982 (median
    0.928), reciprocal share 0.017-0.183 (median 0.067). It fails E1 on cooperation, on the reciprocal share and
    on ALLD in every run. These margins are wider than in rung 13c's runs (other seeds and another prey rule),
    where the highest values were 0.221 (cooperation) and 0.452 (reciprocal share) and the lowest ALLD 0.529.
  - Cooperation pooled over the last 1,000 steps: 0.843, 0.015, 0.854 and 0.035 (arms in the table's order).
    Gives per individual-step (unpaired individuals included): 2.25, 0.053, 2.27 and 0.111.
- **Prey (reported, no bar; per step, means over runs, range of the run values in brackets; "late" is the last
  10,000 steps):**

  | Arm | Prey born, whole run / late | Immigrants | Prey caught, whole run / late | Prey starved, whole run / late | Prey standing after the food phase, whole run / late | Highest prey standing in a run |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 43.8 / 43.7 (43.2-44.2) | 5 | 45.6 / 45.5 (45.1-46.0) | 3.23 / 3.19 (3.08-3.27) | 146 / 146 (144-147) | 942 (700-1,209) |
  | Shuffled, random | 103.6 / 103.8 (103.3-104.1) | 5 | 83.6 / 83.7 (83.6-83.9) | 25.0 / 25.0 (24.7-25.3) | 345 / 346 (345-347) | 896 (720-1,081) |
  | Test, parent-cell | 43.1 / 43.0 (42.3-43.7) | 5 | 45.0 / 44.9 (44.3-45.5) | 3.15 / 3.09 (2.91-3.20) | 144 / 143 (141-146) | 986 (821-1,135) |
  | Shuffled, parent-cell | 105.4 / 105.8 (104.9-106.6) | 5 | 83.8 / 84.0 (83.6-84.3) | 26.6 / 26.8 (26.2-27.3) | 351 / 353 (350-355) | 967 (772-1,111) |

  | Arm | Share of all prey that were caught | Share that starved | Share of individual-steps with a catch | Units caught per individual per step, late | Predators on the cell per prey caught | Predators per cell |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.934 | 0.066 | 0.076 | 1.64 | 1.25 | 0.62 |
  | Shuffled, random | 0.770 | 0.230 | 0.179 | 4.20 | 1.17 | 0.44 |
  | Test, parent-cell | 0.934 | 0.066 | 0.075 | 1.61 | 1.26 | 0.62 |
  | Shuffled, parent-cell | 0.759 | 0.241 | 0.178 | 4.15 | 1.19 | 0.45 |

  (Shares of all prey that appeared in the arm's 100 runs: the 100 at the start, births and immigrants; the rest
  still stood at the end. Units caught per individual: 20 × prey caught per step over the last 10,000 steps
  divided by N over those steps, from the arm means. Predators on the cell per prey caught: weighted by prey,
  whole run.)

  Grass and stores (new in this rung; means over runs, whole run; the figures for the last 10,000 steps differ
  by at most 0.6%; stores pooled over the runs of an arm):

  | Arm | Grass standing (per cell) | Grass eaten per step (share of the 2,000 regrown) | Grass lost at the cap per step | Mean prey store | Mean store of the prey caught | Mean store of the prey starved | Grazing prey that share their cell |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 14,316 (15.9) | 645 (0.32) | 1,355 | 12.1 | 9.1 | 1.57 | 0.284 |
  | Shuffled, random | 9,712 (10.8) | 1,263 (0.63) | 737 | 8.9 | 6.7 | 1.54 | 0.460 |
  | Test, parent-cell | 14,379 (16.0) | 635 (0.32) | 1,364 | 12.2 | 9.1 | 1.57 | 0.282 |
  | Shuffled, parent-cell | 9,611 (10.7) | 1,272 (0.64) | 728 | 8.8 | 6.6 | 1.54 | 0.465 |

  (Grass standing and the mean prey store after the food phase; the store of a prey caught at its capture; the
  store of a prey starved after grazing and before the need, so below m = 2.22; the last column is the share of
  the prey that graze in a step, those left after capture, on a cell with at least one other grazing prey.)
  In the test arms the prey ate about a third of the grass that grew and two thirds were lost at the cap (the
  cells stood at about 16 of 20 units on average); in the shuffled arms they ate about 63% and the cells stood
  at about 11. Starvation was rare in the test arms (about 3 prey per step against 45 caught, 6.6% of all prey
  that appeared) and took about a quarter of the prey in the shuffled arms. As the pre-registration says, this is
  not a test under strong food limitation of the prey. The food chain is not closed in energy: the prey caught
  held 9.1 (test) and 6.6-6.7 (shuffled) units on average and gave the predator 20 each.

  Prey movement (pooled over the runs of an arm, whole run; the figures for the last 10,000 steps differ by at
  most 0.001):

  | Arm | Share of prey-steps with a move | Moves in which the prey was caught in the same step | Share of all prey caught that had moved in that step |
  | --- | --- | --- | --- |
  | Test, random | 0.200 | 0.390 | 0.250 |
  | Shuffled, random | 0.200 | 0.315 | 0.260 |
  | Test, parent-cell | 0.200 | 0.396 | 0.253 |
  | Shuffled, parent-cell | 0.200 | 0.317 | 0.266 |

  (A prey-step is a prey standing at the start of a step's food phase. Per run the share of prey-steps with a
  move was 0.1995-0.2004.)

  Food per individual-step by strategy, whole run, pooled over the runs of an arm:

  | Arm | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- |
  | Test, random | 1.63 | 1.65 | 1.57 | 1.64 | 1.64 |
  | Shuffled, random | 4.19 | 4.19 | 3.78 | 3.47 | 3.50 |
  | Test, parent-cell | 1.58 | 1.67 | 1.55 | 1.62 | 1.62 |
  | Shuffled, parent-cell | 3.91 | 4.15 | 3.88 | 3.56 | 3.54 |

  As in rungs 13b and 13c, the amount of food differs between the arms. The test arms held about 555 predators,
  kept the prey down at about 145 standing, and caught about 45 prey per step (about 905 units). The collapsed
  controls held about 400-405 predators, left about 350 prey standing, and caught about 84 per step (about 1,675
  units): fewer predators with more prey and a larger total catch, about 2.6 times as much per head. In the test
  arms more than nine in ten prey that appeared were caught; in the controls about three in four. Births
  supplied 90-95% of the prey that appeared and the immigrants the rest. Against rung 13c's runs (other seeds
  and a crowding limit in place of grass, so a description): more predators (about 555 against 430 in the test
  arms, about 400 against 235-250 in the controls), about as many prey standing (145 in the test arms in both;
  350 against 320 in the controls) and more prey caught per step (45 against 37; 84 against 49). The
  by-strategy figures are whole-run averages and not a measure of how well a strategy finds food.
- **The start and steps without prey (reported, no bar):** in every arm the 2,000 starting predators first ate
  the prey down and their own numbers then fell: the lowest N of a run was 154-167 on average in every arm
  (range 98-241 over all 400 runs), and by history entry 1,000 the populations were near their later levels
  (554, 400, 553 and 411 on average). No prey stood after the food phase at some step in 96, 97, 99 and 99 of
  the 100 runs (arms in the table's order); the first such step was step 2-46 (medians 9-10; within the first
  30 steps in 94, 93, 96 and 99 of these runs), and a run had at most 23 such steps (median 7 among all runs).
  The prey then returned, which without immigrants they could not have done after a step with none standing.
  When the later steps without prey fell is not recorded. With few predators left, the prey then rose to the
  highest number of the run, 700-1,209 standing, at step 83-92 in every run, and fell back.
- **Stability over the run (reported, no bar):** per run, the number of the 41 share-history entries from step
  10,000 to 50,000 with reciprocal ≥ 0.50 and ALLD ≤ 0.25 (not counts of E1 over time; see rung 11c).

  | Arm | Mean entries of 41 | Range | Runs with all 41 |
  | --- | --- | --- | --- |
  | Test, random births | 41.0 | 41-41 | 100 |
  | Shuffled, random births | 0.0 | 0-0 | 0 |
  | Test, parent-cell births | 41.0 | 41-41 | 100 |
  | Shuffled, parent-cell births | 0.0 | 0-0 | 0 |

  Among a run's 41 entries the ALLD share was at most 0.013 (random) and 0.014 (parent-cell) in the test arms
  (reciprocal share at least 0.75 and 0.62; the ALLC share reached 0.25 and 0.38), and at least 0.89 in the
  random-birth shuffled arm. In the parent-cell shuffled arm the ALLD share was at least 0.74 and the reciprocal
  share reached at most 0.25, so no run had an entry with a reciprocal share of 0.50 or more (in rung 13c's
  runs 22 of 100 had one; other seeds and another prey rule).
- **Family-identity assortment (reported, no bar):** r = (P − Q) / (1 − Q), as in rung 11b; pooled over the runs
  of an arm (range of the run values in brackets).

  | Arm | r, pair-steps | r, pair-steps, last 10,000 steps | r, new pairs | P / Q (pair-steps) | Parent-offspring share of pair-steps | r, all pairs within distance 1 | Families at the end |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | −0.001 (−0.004 to 0.000) | −0.001 | 0.000 | 0.205 / 0.206 | 0.0011 | 0.000 | 25 (14-35) |
  | Shuffled, random | −0.001 (−0.004 to 0.002) | −0.002 | 0.004 | 0.638 / 0.638 | 0.0017 | −0.002 | 10 (3-17) |
  | Test, parent-cell | 0.056 (0.053-0.057) | 0.055 (0.047-0.059) | 0.058 | 0.209 / 0.163 | 0.041 | 0.044 | 30 (19-42) |
  | Shuffled, parent-cell | 0.169 (0.164-0.175) | 0.170 (0.155-0.188) | 0.184 | 0.533 / 0.438 | 0.104 | 0.128 | 14 (7-21) |

  - In the parent-cell shuffled arm no run reached the benchmark c / b = 1/3 over the last 10,000 steps (highest
    run value 0.188). As in rung 11b, a family is a line without a strategy mutation, so r measures the excess
    over a background and the benchmark is a reference point, not a test of Hamilton's rule.
  - Both parent-cell values are below rung 13c's (0.056 against 0.063 in the test arm, 0.169 against 0.223 in
    the shuffled arm; other seeds and another prey rule, so a description).
  - Per focal strategy, the share of partners of the focal's own family in the parent-cell shuffled arm: ALLD
    0.57, TFT 0.20, GTFT 0.16, WSLS 0.16, ALLC 0.15 (Q = 0.44). In the parent-cell test arm: GTFT 0.249, ALLC
    0.104, WSLS 0.064, TFT 0.038, ALLD 0.025.
- **Partner strategy assortment (reported, no bar; share of a focal strategy's partners over pair-steps against
  the population share at those steps, pooled over runs):**

  | Arm | Focal | Reciprocator partners / population | ALLC partners / population | ALLD partners / population |
  | --- | --- | --- | --- | --- |
  | Test, random | all five | within 0.007 of the population shares | | |
  | Shuffled, random | all five | within 0.004 of the population shares | | |
  | Test, parent-cell | ALLC | 0.782 / 0.835 | 0.217 / 0.163 | 0.002 / 0.002 |
  | | ALLD | 0.839 / 0.860 | 0.131 / 0.135 | 0.030 / 0.005 |
  | | TFT, GTFT | within 0.007 of the population shares | | |
  | | WSLS | 0.894 / 0.868 | 0.104 / 0.130 | 0.002 / 0.002 |
  | Shuffled, parent-cell | ALLC | 0.078 / 0.086 | 0.156 / 0.009 | 0.766 / 0.905 |
  | | TFT | 0.310 / 0.148 | 0.005 / 0.005 | 0.685 / 0.846 |
  | | GTFT | 0.355 / 0.223 | 0.005 / 0.005 | 0.641 / 0.772 |
  | | WSLS | 0.373 / 0.245 | 0.005 / 0.005 | 0.622 / 0.750 |
  | | ALLD | 0.068 / 0.082 | 0.005 / 0.005 | 0.927 / 0.913 |

  In the parent-cell shuffled arm a TFT's partner was a reciprocator in 0.31 of its pair-steps against a
  population share of 0.15, and an ALLC's partner an ALLC in 0.16 against 0.009: strategies were paired with
  their own kind clearly more often than by chance. The arm still failed both endpoints in every run. In the
  parent-cell test arm an ALLC's partner was an ALLC in 0.22 of its pair-steps against 0.16.
- **Encounters (reported, no bar; pooled over all steps and runs of an arm):**

  | Arm | Retention | Unpaired share | New pairs per individual-step | New pairs where both remember each other | Mean completed spell (steps) | Spells ended by a death |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 0.885 | 0.111 | 0.055 | 0.103 | 8.0 | 0.088 |
  | Shuffled, random | 0.884 | 0.153 | 0.065 | 0.084 | 6.5 | 0.280 |
  | Test, parent-cell | 0.886 | 0.111 | 0.055 | 0.103 | 8.0 | 0.091 |
  | Shuffled, parent-cell | 0.885 | 0.149 | 0.066 | 0.080 | 6.5 | 0.291 |

  Retention is as in rungs 11b to 13c. The grid is denser than in rung 13c's runs (0.62 against 0.48
  individuals per cell in the test arms) and close to rung 13b's (0.65); about one individual-step in nine is
  unpaired in the test arms (one in seven in rung 13c), and about 10% of new pairs are between two who remember
  each other (13% in rung 13c). These comparisons are across other seeds and another prey rule.
- **Population (reported, no bar; means over runs):**

  | Arm | N final | N min | Births per step | Deaths per step | Turnovers per run | Mutations per run | Mean age at death |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | 555 (471-611) | 155 | 4.07 | 4.10 | 369 | 2,035 | 135 |
  | Shuffled, random | 399 (372-426) | 167 | 8.58 | 8.61 | 1,074 | 4,288 | 47 |
  | Test, parent-cell | 558 (487-614) | 154 | 4.03 | 4.06 | 364 | 2,016 | 137 |
  | Shuffled, parent-cell | 406 (376-429) | 160 | 8.59 | 8.62 | 1,059 | 4,291 | 47 |

  The lowest N is the trough after the start (see above), not a later low. The endpoint in the test arms is read
  after about 365-370 turnovers and about 2,000 mutations per run, about 500 of them to ALLD.
- **Births and deaths by strategy (reported, no bar; pooled over the runs of an arm, per 1,000 individual-steps;
  births by parent strategy before mutation, deaths by strategy at death):**

  | Arm | | ALLC | ALLD | TFT | GTFT | WSLS |
  | --- | --- | --- | --- | --- | --- | --- |
  | Test, random | births | 7.59 | 5.61 | 6.80 | 7.31 | 7.43 |
  | | deaths | 7.80 | 18.3 | 9.35 | 7.25 | 7.69 |
  | Test, parent-cell | births | 7.27 | 6.10 | 6.74 | 7.18 | 7.55 |
  | | deaths | 7.29 | 16.7 | 9.69 | 7.13 | 7.86 |
  | Shuffled, random | births | 18.2 | 21.6 | 18.1 | 16.0 | 16.3 |
  | | deaths | 32.1 | 21.4 | 22.5 | 23.9 | 24.8 |
  | Shuffled, parent-cell | births | 17.1 | 21.5 | 18.3 | 16.3 | 16.4 |
  | | deaths | 26.6 | 21.3 | 19.6 | 20.8 | 21.2 |

  In the test arms an ALLD died more than twice as fast as a GTFT (16.7-18.3 against 7.1-7.3 per 1,000
  individual-steps) and had fewer births (5.6-6.1 against 7.2-7.3). In the shuffled arms ALLD was the only
  strategy with births above its deaths.
- **The shuffled control (reported, no bar):** default reads (no other remembered partner) 0.249 of the reciprocal
  reads with random births and 0.238 with parent-cell births; mean redirect candidates 1.64 and 1.70. At the
  redirected reads, the source partner was of the current partner's family in 0.487 (random) and 0.331
  (parent-cell) of reads; the redirected record equalled the actor's own record of the current partner in 0.479
  and 0.422, and the source partner's remembered act equalled the current partner's in 0.876 and 0.762.
- **Against the pilot and the prediction:**
  - "Met: both test arms meet E1 and both shuffled arms fail E1 and E2": observed (100/100, 100/100, 0/100,
    0/100). The prediction came from the pilot's three runs per arm, so this is a replication on fresh seeds, not
    a blind prediction.
  - Populations "about 555 (test) and 400-405 (shuffled)": measured 555 and 557; 399 and 405.
  - Prey standing "about 145 (test) and 345-355 (shuffled)": measured 146 and 143; 346 and 353.
  - Prey caught per step "about 45 (test) and 84 (shuffled)": measured 45.5 and 44.9; 83.7 and 84.0.
  - Prey starved per step "about 3 (test) and 25-27 (shuffled)": measured 3.2 and 3.1; 25.0 and 26.8.
  - Family-identity assortment among partners "about 0.056 (parent-cell test) and about 0.17 (parent-cell
    shuffled)": measured 0.056 and 0.169.
  - "About 365-370 turnovers in the test arms": measured 369 (random) and 364 (parent-cell).
  - "The prey stand at zero at some step in the first 30 or so steps of most runs and return through
    immigration": 96-99 of 100 runs per arm had a step without prey, the first at step 2-46 (within the first
    30 steps in 93-99 runs per arm).
  - "[The prey] reach their highest number of the run, about 900-1,200, early on (at step 84-91 in the pilot's
    runs)": the highest number was 896-986 on average per arm, at step 83-92 in every run. Over single runs it
    ranged from 700 to 1,209, so below the stated 900 in part of the runs: 100 runs spread wider than the
    pilot's three per arm.
  - "No predator population dies out": none did.
  - The part held with least confidence (the parent-cell arms): the test arm met E1 in 100/100 runs, with a
    final ALLC share of 0.141 on average and at most 0.360 (reciprocal share at least 0.638); the shuffled arm
    failed E1 and E2 in 100/100 runs, with final cooperation of 0.032 on average and at most 0.082.
- **What it shows:** with prey that breed, move at random, eat grass and can starve, the endpoint counts are as
  in rungs 11b to 13c (other seeds and other food rules, so a description): with intact partner-indexed memory
  cooperation is maintained under both birth rules (100/100 each), and with reads redirected to other partners'
  records it is not (0/100 on E1 and E2 under both). This is consistent with direct reciprocity when the food is
  a prey population that breeds, moves at random, lives on grass and can starve. As in rungs 13b and 13c the
  arms differ in more than memory at the endpoint: the collapsed controls hold about 0.72-0.73 of the test arms'
  predators, leave about 2.4-2.5 times as many prey standing, catch about 1.8-1.9 times as much food in total,
  eat about twice as much grass, and turn over about 2.9 times as often. The run does not say which of these
  follows from which. At m = g few prey starved where predators were many: in the test arms about 3 prey
  starved per step against 45 caught and two thirds of the grass that grew were lost at the cap, which is
  consistent with predation being the main proximate pressure on the test arms' prey (no arm without predators
  was run); in the controls about a quarter of the prey starved.
  The result says nothing about a higher need (at 2 g the pilot's parent-cell shuffled arm came close to the
  cooperation bar, and at 4 g its predators died out). Gifts still create energy (b = 1.5, c = 0.5); a prey is
  worth 20 units whatever its store, prey do not flee, their birth rate does not depend on their store, their
  offspring land anywhere on the grid, and 5 prey arrive from outside per step; predators move at random (they
  do not search for prey). The result is conditional on L = 30, predator movement 0.2, prey movement 0.2,
  ρ = 0.3, 5 immigrants per step, m = g, the grass and store values of the pre-registration and 20 units per
  prey, read at step 50,000 only. It does not separate kin from network effects. With this rung the plan's
  "prey dynamics" (prey that eat grass, move, breed and starve) is complete in its simplest form.
- **Codex check of this section (2026-12-08, gpt-reserve, medium):** every number recomputed from the CSV and the
  per-row log (all 400 rows), the verdict checked against the registered pass rule and the comparisons with
  rung 13c checked against that section; no numerical mismatch and the verdict confirmed. One wording finding:
  "the grass limited the prey little" and "held down mainly by predation" in "What it shows" were causal claims
  without a counterfactual; reworded per the check to the counts and "consistent with predation being the main
  proximate pressure".

## Closing of the ladder (2026-12-08)

The ladder is closed (the user's decision; `README.md`, section "Closing decision"). Rungs 0 to 13d are met, each
against a shuffled-memory control on fresh seeds (rung 0 reproduces the base); side rung 11c is not met. Every met
rung uses a gift that costs 0.5 and is worth 1.5 to the recipient. Rung 9b (gifts that only move energy) was never
registered: it was screened twice and piloted three times, last on rung 13d's model on 2026-12-08
(`rung9b_conserved_transfer/THEORY_SCREEN_RUNG9B.md`), and no gift rule kept reciprocity (0 of 36 runs met an
endpoint in the last pilot; 2 of the 36 ended early because the predators died out). The goal row, a PredPreyGrass implementation, is not built.

*Correction (2026-12-19, site fact check):* of the three rung-9b pilots, only the two on rung 10's and rung 13d's models used gifts that move energy one to one; the first, on rung 9a's model, tested gifts on need with the 3 : 1 benefit kept (near neutral at ν = 50, defectors won at ν = 75; `rung9b_conserved_transfer/THEORY_SCREEN_RUNG9B.md`). "Gifts that only move energy failed in three pilots" should read "in both pilots that tested them".

## Goal row: encounter screen in the PredPreyGrass world (2026-12-08): not passed, hard stop

Reopened at the user's request after the closing, with the 3 : 1 gift kept; one screen and at most one registered
run agreed in advance. Statement, code, output and full result are in the PredPreyGrass repository,
`predpreygrass/evolutionary/discrete_space/eco_evolutionary_dr_sharing/` (`README.md`, `RESULTS.md`,
`screen_output.txt`; statement `8469632f` and `d58a404a`, result `59fddd2e`). Summary in this ladder's `README.md`,
"Addendum: the goal row was reopened and stopped at its screen".

- Random-cell births: 0 of 12 runs usable (prey extinct early in 6, predators extinct soon after immigration ended
  in 6).
- Births next to the parent, partner rule, every turn gives: 4 of 4 usable; return probability 0.487 (median; bar
  0.50); kin share 0.517 (median); 25 turnovers in about 7,700 steps.
- All four bars fail. Kill rule applied: the goal rung is not attempted and the closing stands.

## Rung 14a pilot: gifts only at a catch (2026-12-08): stopped at the pilot

Not a registered run. Statement, table and reading: `rung14a_gifts_at_catch/SCREEN_RUNG14A.md` (statement and code
`274a802`). On rung 13d's model a donor turn takes place only if the donor caught a prey in the latest food phase;
gift sizes ×1, ×2, ×4; 4 arms × 3 seeds each, 50,000 steps.

- No size held the pattern: none reached E1 in 3/3 runs of both test arms (neither endpoint occurred in any
  shuffled run).
- Random births: 0/3 in every test arm; ALLD 0.83 to 0.98.
- Births on the parent's cell: test arm 1/3 at ×1, 0/3 at ×2 and ×4; shuffled arms 0/3 at every size.
- Rule applied: rung 14a is not registered; the next step needs the user.

## Rung 14a pilot, second attempt: a looser tie to the catch (2026-12-08): the 7-phase window held

Not a registered run. Statement, table and reading: `rung14a_gifts_at_catch/SCREEN_RUNG14A.md`, "Second attempt"
(statement and code `3193fb8`). Gift size ×1; a donor turn takes place if the donor caught a prey in one of the
last 3 (W3) or 7 (W7) food phases, or has a store of at least 50 (S50); 4 arms × 3 seeds each, 50,000 steps.

- W3: random births 0/3 in the test arm (ALLD 0.84 to 0.94); parent cell 2/3; shuffled arms 0/3. Not held.
- W7: test arms 3/3 under both birth rules (cooperation 0.77 to 0.83, ALLD at most 0.04); shuffled arms 0/3
  (cooperation at most 0.04). Held.
- S50: test arms 3/3, shuffled arms 0/3. Held.
- Rule applied: W7, the tightest tie to a catch that held, is the variant for the registered run of rung 14a.

## End of the ladder (2026-12-08)

Rung 14a's pre-registration (7-phase window) was drafted and reviewed (`README.md`, "Rung 14a", `4def1e7`) and
then **not run, by decision**: the pilot made a pass predictable, and the run would not have brought the goal
closer. Final state: rungs 0 to 13d met (side rung 11c not met); rung 9b failed in three pilots; the goal row's
port stopped at its encounter screen; rung 14a piloted only (strict tie and 3-phase window not held, 7-phase
window held in 3/3 runs per arm). **Direct reciprocity is not established in the PredPreyGrass world.**

