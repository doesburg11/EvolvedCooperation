# Indirect Reciprocity Ladder: Results

> **CLOSED (2026-12-02, decided by the user).** The ladder met its registered contrast in the abstract setting
> through rung 17a2; no step towards the predator-prey-grass ecology established a reputation contrast (living prey: kept in one of two
> prey settings of a screen, corrected 2026-12-18; surplus benefit and PPG port: none), and helping in the PPG port is consistent with kin selection or spatial assortment. See "Conclusion of the ladder" at the end.
> Not pursued at closing: emergence from zero (17c, later run, see below), learning predators, and a PPG screen with more information (e.g. a larger
> observation radius); the last would be the one remaining check of why reputations failed there.
>
> Later tests by the framework of 2026-12-19, not rungs: **arises passed** (level 3, 2,000 cells; [`level3_markers/`](level3_markers/), results in `ecological_models/level3_arises/RESULTS.md`) and **lasts passed** (level 2 at 320 cells against unconditional defectors and half-helpers, 2026-12-22; [`level2_lasts/`](level2_lasts/), results in [`ecological_models/level2_lasts_ir/RESULTS.md`](../../../level2_lasts_ir/RESULTS.md)), and then **level 1 at 320 cells**
> (2026-12-22, helping holds once risen from a rare start, under the user's reading; [`level1/`](level1/), results in
> [`ecological_models/level1_ir/RESULTS.md`](../../../level1_ir/RESULTS.md)).
> Rung 17c (emergence from no helping at all, the strict reading of level 1, approved by the user): **passed
> (2026-12-23)**: from 320 defectors, helping arose and held without a break to state 600,000 in 177 of 200 runs (bar
> 160), with shuffled reputations in none; the level-1 label at 320 cells now holds under the strict reading as well
> ([`rung17c_emergence/RESULTS.md`](rung17c_emergence/RESULTS.md)).

## Rung 1: sampled encounters, oracle-label baseline (2026-11-26)

**Verdict: MET (attempt 1).** With sampled encounters (k = 10 donor turns per generation, random recipients) and
the strategy label as reputation, discriminators were maintained from a 90% start at q = 0.6 in 20/20 seeds, and in
0/20 when reputations were shuffled. As registered, this is an **oracle-label baseline**, a plumbing check: it is
**not** indirect reciprocity by the ladder's definition, because reputation is not yet earned by actions.

- Pre-registration: `README.md`, "Rung 1" (agreed 2026-11-26 before model code; plan and draft revised after a
  Codex review). Code at d0cf869 (Codex code review gpt-6.1-sol: no bug in the simulation; data validation
  tightened before the run). Registered run 16:34 CET, 120 runs in 1.0 s.
- Command: `./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung1.run`.
  Raw output: `rung1/data/rung1_runs.csv`, `rung1_traj.npz`, `rung1_verdict.txt`.

| Condition | Arm | Seeds with DISC ≥ 0.8 after generation 500 | Mean final DISC | Mean DISC, generation 100 | Theory, generation 100 |
| --- | --- | --- | --- | --- | --- |
| **Main: q = 0.6, start 90%** | **test** | **20/20** | 1.000 | 1.000 | 0.99987 |
| | **shuffled** | **0/20** | 0.000 | 0.034 | 0.0287 |
| q = 0.2, start 90% (reported) | test | 0/20 | 0.000 | 0.046 | 0.0283 |
| | shuffled | 0/20 | 0.000 | 0.001 | |
| Rare start 5%, q = 0.6 (reported) | test | 0/20 | 0.000 | 0.000 | 0.00103 |
| | shuffled | 0/20 | 0.000 | 0.002 | |

Theory column: deterministic recursion with expected payoffs (`rung1/theory.py`). The simulated values follow it in
every condition, within what Wright-Fisher sampling allows (the generation-100 means are seed means of stochastic
runs, not tests).

**What this establishes.** The sampled-encounter machinery reproduces rung 0's behaviour: discriminators resist
defectors above the threshold (q\* ≈ 0.36 at a 90% start), lose below it, and do not spread from rare, and the gain
depends on reputations being linked to the recipient (the shuffled arm collapses). It does not test whether helping
earns a reputation that brings help back; that starts at rung 2.

**Next:** rung 2 (reputation earned from actions, standing norm), which needs its own theory screen and
pre-registration, agreed with the user before code.

## Rung 2: reputation earned from actions, simple standing (2026-11-26)

**Verdict: MET (attempt 1).** With a public good/bad record updated by every act under simple standing,
discriminators were maintained from a 90% start at q = 0.6 in 20/20 seeds, and in 0/20 when the record a donor saw
was shuffled. The registered sanity check held (no discriminator was ever assessed bad in any test-arm run). This
is the ladder's first rung that meets its definition of indirect reciprocity: helping is costly, the record is
earned by acts, discriminators help according to the record, and cutting the link between record and recipient
removes the advantage. As on every rung, it shows maintenance over 500 generations from a 90% start at these
settings, not spread from rare or general stability.

- Pre-registration: `README.md`, "Rung 2" (agreed 2026-11-26 before model code; draft revised after a Codex review).
  Code at 022add7 (Codex code review gpt-6.1-sol: no bug in the mechanism; counter validation added before the
  run). Registered run 17:31 CET, 180 runs in 3.6 s.
- Command: `./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung2.run`.
  Raw output: `rung2/data/rung2_runs.csv`, `rung2_traj.npz`, `rung2_verdict.txt`.

| Condition | Arm | Seeds with DISC ≥ 0.8 after generation 500 | Mean final DISC | Mean DISC, generation 100 | Screen, generation 100 |
| --- | --- | --- | --- | --- | --- |
| **Main: q = 0.6, start 90%** | **test** | **20/20** | 1.000 | 0.999 | 0.9996 |
| | **shuffled** | **0/20** | 0.000 | 0.009 | 0.0058 (Codex) |
| q = 0.45, start 90% (reported) | test | 18/20 | 0.900 | 0.946 | 0.971 |
| | shuffled | 0/20 | 0.000 | 0.003 | |
| q = 0.2, start 90% (reported) | test | 0/20 | 0.000 | 0.008 | 0.006 |
| | shuffled | 0/20 | 0.000 | 0.000 | |
| Rare start 5%, q = 0.6 (reported) | test | 0/20 | 0.000 | 0.000 | 0.00003 |
| | shuffled | 0/20 | 0.000 | 0.000 | |
| Image scoring, q = 0.6, start 90% (reported) | image | 20/20 | 1.000 | 1.000 | |

**Descriptive (not tests).** Among encounters of a consulting discriminator with a defector, the share in which the
defector's record was good, pooled over each run until fixation: 0.10 in the main test arm (the screen's
0.13-0.14 is for the starting population; the pooled value includes later generations with fewer defectors), 0.17
at q = 0.45, 0.05 under image scoring.

**Reading (descriptive).** The simulated values follow the theory screen's direction across the listed
conditions; apart from the main test, these comparisons are descriptive, not registered tests. At q = 0.45, near
the screen's threshold of about 0.41, 18/20 seeds met the maintenance criterion; in the image-scoring arm, 20/20
did. That pattern is consistent with the implemented error-free rules: under image scoring a defector's record,
once bad, cannot become good again (every refusal is bad), while a discriminator that refuses a bad defector gets
an occasional bad record. This result does not evaluate image scoring with errors or unconditional cooperators
(Leimar & Hammerstein 2001; Panchanathan & Boyd 2003); those settings are rungs 3-4.

**Next:** rung 2b (below).

## Rung 2b: partial observation (2026-11-26)

**Verdict: MET (attempt 1).** With each act observed with probability o = 0.5 (q = 0.6, start 90%),
discriminators were maintained in 20/20 seeds, and in 0/20 with shuffled records. The registered sanity check held
(no discriminator assessed bad in any test-arm run). As before, this shows maintenance over 500 generations from a
90% start at these settings, not spread from rare or general stability.

- Pre-registration: `README.md`, "Rung 2b" (agreed 2026-11-26 before model code; draft revised after a Codex
  review, whose refined mean field is the comparison column below). Code at 3e72da8 (Codex code review
  gpt-6.1-sol: no mechanism bug; counter validation extended before the run). Registered run 18:01 CET, 140 runs
  in 5.9 s. One note was added to the pre-registration before the run: at o = 1 the code makes no observation draw,
  so those runs reproduce rung 2's runs exactly (unit-tested), not only its distribution.
- Command: `./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung2b.run`.
  Raw output: `rung2b/data/rung2b_runs.csv`, `rung2b_traj.npz`, `rung2b_verdict.txt`.

| Condition | Arm | Seeds DISC ≥ 0.8 at gen 500 | Mean DISC, gen 100 | Refined screen, gen 100 | Gen 1: consulted ALLD with good record | Refined screen g |
| --- | --- | --- | --- | --- | --- | --- |
| **Main: q = 0.6, o = 0.5** | **test** | **20/20** | 0.994 | 0.998 | 0.216 | 0.214 |
| | **shuffled** | **0/20** | 0.006 | 0.005 | (0.259) | |
| q = 0.6, o = 1 (= rung 2) | test | 20/20 | 0.999 | 0.9996 | 0.132 | 0.132 |
| q = 0.6, o = 0.25 | test | 16/20 | 0.940 | 0.953 | 0.365 | 0.368 |
| q = 0.6, o = 0.1 | test | 0/20 | 0.044 | 0.035 | 0.631 | 0.630 |
| q = 1.0, o = 0.1 | test | 16/20 | 0.884 | 0.933 | 0.628 | 0.630 |
| q = 0.45, o = 0.5 | test | 7/20 | 0.781 | 0.881 | 0.216 | 0.214 |

All rows except the main test are reported conditions, not tests. In the shuffled arm the generation-1 share is in
brackets: there the good-record share also changes because discriminators can turn bad, so it is not comparable
with the screen's g. Share of defectors with no observed act during generation 1: 0.000 (o = 0.5), 0.055
(o = 0.25), 0.346 (o = 0.1), against (1 − o)^10 = 0.001, 0.056, 0.349.

**Reading (descriptive).** The generation-1 diagnostics agree closely with the refined mean field at every o
(within 0.004 for the good-record share), which is consistent with the screen's account that partial observation
helps defectors by letting them keep their good birth record until their first observed refusal; these diagnostics
do not isolate that mechanism. In the reported conditions, maintenance was lower at smaller o: 16/20 seeds met the
criterion at o = 0.25, none at o = 0.1 with q = 0.6. With full consultation (q = 1), 16/20 met it at o = 0.1,
directionally consistent with the refined screen (the original script had predicted failure). At q = 0.45,
o = 0.5, near the refined threshold of about 0.456, 7/20 seeds met the criterion and the generation-100 mean was
below the screen's value; because this condition is near the threshold, its outcome may be sensitive to
Wright-Fisher noise and finite-population effects. None of these reported rows is a registered test.

**Next:** rung 3a (below).

## Rung 3a: execution errors (2026-11-26)

**Verdict: MET (attempt 1).** With intended helps failing with probability e = 0.1 (on rung 2b: q = 0.6, o = 0.5,
start 90%), discriminators met the maintenance criterion in 19/20 seeds, and in 0/20 with shuffled records. The
registered two-way sanity check held: in every test-arm act of a discriminator, its record turned bad exactly when
an observed intended help to a good recipient failed (0 violations; qualifying failures occurred both with and
without consultation). As before, this shows maintenance over 500 generations from a 90% start at these settings,
not spread from rare or general stability.

- Pre-registration: `README.md`, "Rung 3a" (agreed 2026-11-26 before model code; draft revised after a Codex
  review). Code at 1155e60 (Codex code review gpt-6.1-sol: no mechanism bug; the unobserved-act monitor and counter
  checks were added before the run). Registered run 18:30 CET, 160 runs in 8.8 s.
- Command: `./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung3a.run`.
  Raw output: `rung3a/data/rung3a_runs.csv`, `rung3a_traj.npz`, `rung3a_verdict.txt`.

| Condition | Arm | Seeds DISC ≥ 0.8 at gen 500 | Mean final DISC | Mean DISC, gen 100 | Screen, gen 100 | Gen 1: DISC records good (screen) | Gen 1: ALLD records good (screen) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Main: e = 0.1** | **test** | **19/20** | 0.950 | 0.979 | 0.982 | 0.927 (0.926) | 0.269 (0.265) |
| | **shuffled** | **0/20** | 0.000 | 0.016 | 0.011 | (0.861) | (0.301) |
| e = 0 (= rung 2b) | test | 20/20 | 1.000 | 0.994 | 0.998 | 1.000 (1.000) | 0.216 (0.214) |
| e = 0.05 | test | 20/20 | 1.000 | 0.991 | 0.993 | 0.960 (0.962) | 0.234 (0.240) |
| e = 0.2 | test | 12/20 | 0.596 | 0.840 | 0.908 | 0.860 (0.862) | 0.311 (0.309) |
| e = 0.3 | test | 5/20 | 0.250 | 0.734 | 0.756 | 0.804 (0.805) | 0.346 (0.349) |
| Image scoring, e = 0.1 | image | 20/20 | 1.000 | 0.984 | | 0.793 | 0.157 |
| Image scoring, e = 0 | image | 20/20 | 1.000 | 0.998 | | 0.930 | 0.148 |

All rows except the main test are reported conditions, not tests. Shuffled-arm record shares are in brackets
(not comparable with the screen's test-arm values). The e = 0 row's generation-100 mean equals rung 2b's main
test (0.994), as expected from the exact replay.

**Reading (descriptive).** The generation-1 record shares agree with the screen within 0.006 at every e. In the
reported conditions, maintenance became less frequent as e rose: 20/20 at e = 0.05, 12/20 at e = 0.2 (where the
screen puts the boundary at 89%, just below the 90% start) and 5/20 at e = 0.3, where the deterministic screen
indicated loss under its assumptions; finite-population runs near or beyond the boundary may vary because of
Wright-Fisher noise. In the reported image-scoring conditions, all 20 seeds met the same numerical endpoint with
and without errors. Their discriminators' records were good less often than under simple standing (0.79 against
0.93 at e = 0.1), consistent with the rule, under which justified refusals and failed helps are both recorded as
bad; their defectors' records were also good less often (0.16 against 0.27), since under this implementation every
observed refusal is recorded as bad. These arms contain no unconditional cooperators, so they do not test image
scoring in the mixed-strategy setting planned for rung 4a. None of these reported rows is a registered test.

**Next:** rung 3b (below).

## Rung 3b: assessment errors (2026-11-26)

**Verdict: MET (attempt 1), narrowly.** With observed acts assessed wrongly (record flipped) with probability
a = 0.02, on rung 3a's base (q = 0.6, o = 0.5, e = 0.1, start 90%), discriminators met the maintenance criterion in
17/20 seeds (16 needed), and in 0/20 with shuffled records. The registered sanity check held (0 violations: for
every observed act of a discriminator its record ended bad exactly when a qualifying failure or a flip occurred,
not both; unobserved acts changed no record). As before, this shows maintenance over 500 generations from a 90%
start at these settings, not spread from rare or general stability.

- Pre-registration: `README.md`, "Rung 3b" (agreed 2026-11-26 before model code; draft revised after a Codex
  review). Code at 54464ed (Codex code review gpt-6.1-sol: no implementation bug). Registered run 18:38 CET, 120
  runs in 8.5 s.
- Command: `./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung3b.run`.
  Raw output: `rung3b/data/rung3b_runs.csv`, `rung3b_traj.npz`, `rung3b_verdict.txt`.

| Condition | Arm | Seeds DISC ≥ 0.8 at gen 500 | Mean final DISC | Mean DISC, gen 100 | Screen, gen 100 | Gen 1: DISC records good (screen) | Gen 1: ALLD records good (screen) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Main: a = 0.02** | **test** | **17/20** | 0.850 | 0.938 | 0.969 | 0.915 (0.913) | 0.279 (0.285) |
| | **shuffled** | **0/20** | 0.000 | 0.014 | 0.011 | (0.849) | (0.326) |
| a = 0 (= rung 3a) | test | 19/20 | 0.950 | 0.979 | 0.982 | 0.927 (0.926) | 0.269 (0.265) |
| a = 0.05 | test | 13/20 | 0.650 | 0.887 | 0.932 | 0.895 (0.893) | 0.318 (0.314) |
| a = 0.1 | test | 5/20 | 0.253 | 0.713 | 0.766 | 0.857 (0.859) | 0.355 (0.360) |
| a = 0.2 | test | 0/20 | 0.000 | 0.331 | 0.199 | 0.792 (0.791) | 0.440 (0.440) |

All rows except the main test are reported conditions, not tests. Shuffled-arm record shares are in brackets. The
a = 0 row reproduces rung 3a's main test exactly (19/20, same means), as expected from the code making no flip
draw.

**Reading (descriptive).** The generation-1 record shares agree with the screen within 0.006. The seed counts fell
with a in the reported conditions (19, 17, 13, 5, 0 out of 20 at a = 0, 0.02, 0.05, 0.1, 0.2), For a = 0.02-0.1 the
deterministic screen's generation-100 values were above the simulated means; the reverse occurred at a = 0.2. None of these reported rows is a registered test.

**Margin across the ladder so far.** On fixed base settings (b = 3, c = 1, q = 0.6), the main-test seed counts have
been 20, 20, 20, 19 and 17 out of 20 for rungs 1, 2, 2b, 3a and 3b, across successive rungs that introduced partial
observation, execution errors and assessment errors. The next rungs (unconditional cooperators, mutation, private
assessment) may reduce the remaining margin; their effects are for their own theory screens to assess, and whether to keep the base settings fixed is a decision to take
before rung 4a's pre-registration.

**Next:** rung 4a (below).

## Rung 4a: unconditional cooperators (2026-11-26), attempt 1

**Verdict: NOT MET (attempt 1).** With unconditional cooperators added (start 10% ALLC, 80% DISC, 10% ALLD) on rung
3b's fixed base (b = 3, c = 1, q = 0.6, o = 0.5, e = 0.1, a = 0.02), cooperators (ALLC + DISC) stayed at 0.8 or above
in 14/20 seeds, short of the 16 required; the shuffled control held in 0/20. The registered sanity check held
(0 violations). Under the ladder's rules a second attempt needs its own pre-registration, agreed with the user; after
two failed attempts the rung gets a hard stop.

- Pre-registration: `README.md`, "Rung 4a" (agreed 2026-11-26 before model code; base settings kept fixed by the
  user's decision; draft revised after a Codex review). Code at 519a4c4 (Codex code review gpt-6.1-sol: no mechanism
  bug; validation extended before the run). Registered run 18:50 CET, 120 runs in 13.1 s.
- Command: `./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung4a.run`.
  Raw output: `rung4a/data/rung4a_runs.csv`, `rung4a_traj.npz` (shares of ALLD, ALLC, DISC per generation),
  `rung4a_verdict.txt`.

| Condition | Arm | Seeds cooperators ≥ 0.8 at gen 500 | Mean final ALLC / DISC / ALLD | Mean cooperators, gen 100 | Mean peak ALLD | Help rate, gen 1 / pooled | Gen 1 good records: ALLC / DISC / ALLD (screen) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Main: 0.1 / 0.8 / 0.1** | **test** | **14/20** | 0.036 / 0.664 / 0.300 | 0.850 | 0.397 | 0.745 / 0.706 | 0.908 / 0.915 / 0.286 (0.913 / 0.913 / 0.285) |
| | **shuffled** | **0/20** | 0 / 0 / 1.000 | 0.017 | 1.000 | 0.724 / 0.222 | |
| No ALLC: 0 / 0.9 / 0.1 (= rung 3b) | test | 17/20 | 0 / 0.850 / 0.150 | 0.938 | 0.271 | 0.737 / 0.708 | — / 0.914 / 0.279 |
| 0.3 / 0.6 / 0.1 | test | 2/20 | 0.002 / 0.098 / 0.900 | 0.456 | 0.913 | 0.761 / 0.447 | 0.915 / 0.912 / 0.282 |
| No ALLD: 0.2 / 0.8 / 0 | test | 20/20 | 0.021 / 0.979 / 0 | 1.000 | 0 | 0.860 / 0.857 | 0.908 / 0.910 / — |
| Image scoring, main start | image | 15/20 | 0.034 / 0.716 / 0.250 | 0.919 | 0.346 | 0.698 / 0.696 | 0.905 / 0.793 / 0.176 |

All rows except the main test are reported conditions, not tests. The no-ALLC row reproduces rung 3b's main test
(17/20, same mean), as the exact-replay design requires. The screen's main-start help rate was 0.745, as observed in
generation 1.

**Per-seed outcomes (main test arm).** The outcome was all-or-nothing: in 14 seeds cooperators took over completely
(final cooperators 1.0; peak ALLD 0.10-0.27), and in the other 6 (seeds 4, 7, 10, 14, 18, 19) defectors did (final
ALLD 1.0).

**Reading (descriptive, not tested).** The diagnostics agree with the theory screen (generation-1 records within
0.006, the help rate exactly), and the sanity check and exact rung-3b replay held; these checks found no
implementation fault, though they cannot rule out every one. The screen indicated that defectors were briefly
favoured at the main start while unconditional cooperators were common; in a bistable finite-population system,
Wright-Fisher noise could contribute to divergence between runs, and 6 of 20 runs ended in the all-defector state.
In the reported comparisons, the maintenance count was 17/20 without ALLC (the same base, reproduced here), 14/20 at
10% ALLC and 2/20 at 30% ALLC; these are descriptive and do not establish a general monotonic effect of ALLC
frequency. In the reported no-ALLD condition, discriminators replaced unconditional cooperators in all 20 runs,
consistent with the screen's prediction for that condition. Image scoring reached 15/20. The deterministic screen
predicted near-complete cooperation by generation 500 but does not estimate the fraction of stochastic runs that
reach the all-defector state, because it omits Wright-Fisher sampling noise.

**Options for a second attempt (for the user to decide; none is registered).** (1) A smaller step towards the same
ingredient, as the ladder's rules prescribe: fewer unconditional cooperators at the start (for example 5%). (2) A
change of the fixed base (higher q or b/c), which the user decided against before this attempt. (3) A hard stop at
rung 4a.

## Rung 4a, attempt 2: 5% unconditional cooperators (2026-11-26)

**Verdict: NOT MET (attempt 2, the last).** With the start changed to 5% ALLC, 85% DISC, 10% ALLD (everything else
as attempt 1), cooperators stayed at 0.8 or above in **11/20** seeds, short of the 16 required; the shuffled control
held in 0/20. The registered sanity check held (0 violations). As registered, **rung 4a now has a hard stop**: no
further change of composition, parameters, seeds, horizon or threshold; the user decides how the ladder continues.

- Pre-registration: `README.md`, "Rung 4a, attempt 2" (chosen by the user after attempt 1, agreed 2026-11-26 before
  the runner was written; draft revised after a Codex review). Runner `rung4a/run_attempt2.py` at b0c4718 (Codex
  review gpt-6.1-sol: no bug), model unchanged from attempt 1. Registered run 19:09 CET, 40 runs in 3.1 s.
- Command: `./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung4a.run_attempt2`.
  Raw output: `rung4a/data/rung4a_attempt2_runs.csv`, `_traj.npz`, `_verdict.txt`.

| Arm | Seeds cooperators ≥ 0.8 at gen 500 | Mean final ALLC / DISC / ALLD | Mean cooperators, gen 100 | Mean peak ALLD | Help rate, gen 1 / pooled | Gen 1 good records: ALLC / DISC / ALLD |
| --- | --- | --- | --- | --- | --- | --- |
| **test** | **11/20** | 0.000 / 0.550 / 0.450 | 0.830 | 0.527 | 0.742 / 0.625 | 0.915 / 0.916 / 0.291 |
| **shuffled** | **0/20** | 0 / 0 / 1.000 | 0.014 | 1.000 | 0.718 / 0.244 | |

Per seed (test arm), the outcome was again all-or-nothing: cooperators took over in seeds 0, 3, 4, 8, 9, 13, 14, 16,
17, 18, 19 and defectors in seeds 1, 2, 5, 6, 7, 10, 11, 12, 15. The screen (no defector-favoured phase at this
start; cooperators ≈ 0.995 by generation 500) does not estimate the share of stochastic runs that are lost.

**Reading (descriptive, post hoc, not tested).** In this fixed-seed sample the observed counts were 17/20 without
ALLC (rung 3b), 14/20 with 10% ALLC (attempt 1) and 11/20 with 5% ALLC (attempt 2), so the 5% condition gave a lower
count than the 10% condition here; this ordering does not establish a monotonic or causal effect of ALLC frequency.
As an illustration only: for runs that each end in one of two absorbing states, a count out of 20 spreads widely.
If the underlying chance of keeping cooperation were 0.7, a count of 11 or fewer would occur about 11% of the time
and 16 or more about 24%; the registered threshold of 16/20 would be met about 63% of the time at a chance of 0.8
and about 83% at 0.85. With 20 seeds per condition, differences of the size seen between these three conditions are
hard to resolve. This calculation was made after the result and is not part of any test.

**Where the ladder stands.** The registered criteria were met for rungs 1 (oracle-label baseline, not yet indirect
reciprocity by the ladder's definition), 2 (the first rung meeting that definition: reputation earned by actions,
simple standing), 2b (partial observation), 3a (execution errors) and 3b (assessment errors, narrowly). Rung 4a
(unconditional cooperators) was not met in either of its two permitted attempts and is hard-stopped. These results
are conditional on the fixed base (b = 3, c = 1, q = 0.6), kept fixed by the user's decision before rung 4a, and do
not establish performance under other base settings.

## Rebase to q = 0.8, Stage R and rung 4a attempt 3 (2026-11-26)

**Verdict: Stage R met (all four rungs); rung 4a attempt 3 MET.** Pre-registration: `README.md`, "Rebase to q = 0.8
and rung 4a, attempt 3" (agreed with the user 2026-11-26, after the rung-4a hard stop and before any rebase code or
run; an outcome-informed new branch). Theory screen: `rebase/THEORY_SCREEN_REBASE.md`. Runner `rebase/run.py` (commit
dd64e61; two Codex code reviews), reusing the registered rung runners unchanged at q = 0.8, seeds 1000-1099 paired
across arms; thresholds test ≥ 80/100, shuffled ≤ 20/100. Raw output and summaries: `rebase/data/`.

**Stage R** (20:18 CET, 800 runs in 23 s; commit 60dcbec): rungs 2, 2b, 3a and 3b each **100/100** in the test arm
(DISC ≥ 0.8 after generation 500) and **0/100** in the shuffled control; the registered sanity rules found no
violation (the runners' verdicts check them; the violation counters are 0 in the run files).

**Stage 4a, rung 4a attempt 3** (20:19 CET, 700 runs in 76 s): start 10% ALLC / 80% DISC / 10% ALLD, endpoint
cooperators (ALLC + DISC) ≥ 0.8 after generation 500.

| Condition (test arm unless stated) | Runs at endpoint | Final ALLC / DISC / ALLD (mean) | Mean peak ALLD | Help rate, gen 1 / pooled | Gen-1 good records, consulted ALLC / DISC / ALLD |
| --- | --- | --- | --- | --- | --- |
| **main** | **100/100** | 0.015 / 0.985 / 0.000 | 0.113 | 0.724 / 0.822 | 0.912 / 0.913 / 0.285 |
| **main, shuffled** | **0/100** | 0 / 0 / 1.000 | 1.000 | 0.687 / 0.214 | |
| 5% ALLC (85/10) | 100/100 | 0.003 / 0.997 / 0.000 | 0.111 | 0.718 / 0.815 | 0.918 / 0.912 / 0.283 |
| no ALLC (0/90/10) | 100/100 | 0 / 1.000 / 0 | 0.108 | 0.713 / 0.784 | – / 0.912 / 0.287 |
| 30% ALLC (30/60/10) | 89/100 | 0.009 / 0.881 / 0.110 | 0.246 | 0.745 / 0.768 | 0.911 / 0.913 / 0.283 |
| no ALLD (20/80/0) | 100/100 | 0.018 / 0.982 / 0 | 0 | 0.848 / 0.842 | 0.907 / 0.909 / – |
| image scoring, main start | 100/100 | 0.243 / 0.757 / 0.000 | 0.112 | 0.633 / 0.786 | 0.899 / 0.733 / 0.167 |

- **Classification:** test 100/100 (bar 80), shuffled 0/100 (bar 20) → **met**. Sanity: no violation in any test-arm
  run. The no-ALLC runs replayed Stage R's rung-3b test runs exactly (integer strategy counts in every generation and
  all 12 shared counters) for all 100 seeds.
- **Descriptive.** Unconditional cooperators declined towards zero in every condition with defectors, as the screen
  predicted. Defectors rose a little above their 10% start (mean peak 0.108-0.113), which the noise-free screen did
  not show; mean final ALLD was 0 in every condition with defectors except 30% ALLC. From a 30% ALLC start the
  endpoint was met in 89/100 runs; in the other 11, defectors took over (final ALLD 1.0 in all 11).

**Reading.** On the rebased setting (reputation consulted with probability 0.8 instead of 0.6), the registered
maintenance endpoint of indirect reciprocity under simple standing was met in every test run of every rung from 2
to 3b, and with unconditional cooperators present from the start (rung 4a), while the shuffled-reputation control
missed it in every run. This is finite-horizon maintenance from a 90% cooperative start, not invasion from rare or a stable
mixture against reintroduced defectors (that is rung 4b, mutation). The branch was chosen after rung 4a failed twice
on q = 0.6; those failures stand, and this result applies to the new base only. The screen chose the base without
simulation, but the choice was made knowing that q = 0.6 had failed.

**Next, under the agreed line hard stop:** the ladder may continue on q = 0.8 up to rung 5b at most (rung 4b mutation,
5a private assessment, 5b gossip), each with a theory screen, its own agreement and at most two attempts, with no
further rebase; two valid failures at any rung end the line.

## Rung 4b: mutation, on the rebased setting q = 0.8 (2026-11-26)

**Verdict: MET.** With mutation at μ = 0.001 (each offspring switches to one of the other two strategies with
probability 0.001), from the start 10% ALLC / 80% DISC / 10% ALLD, **96/100** test runs met both endpoints
(cooperators ≥ 0.8 at generation 500, and a mean cooperator share ≥ 0.8 over generations 1,501-2,000); the shuffled
control met the generation-500 endpoint in **0/100** and the late-window endpoint in **0/100**. Pre-registration:
`README.md`, "Rung 4b" (agreed 2026-11-26 before any rung-4b code). Model and runner at 6d8a74d (two Codex code
reviews). Registered run 20:55 CET, 800 runs in 47 s; all 800 passed validation (mutation audit, encounters per
generation, counters, recomputed endpoints) and the test-arm sanity rule found no violation. Raw output:
`rung4b/data/` (runs CSV, counts and audit NPZ, summary JSON).

| Condition (test arm unless stated) | Gen 500 / late window / both | Mean cooperators, gen 500 / window | Window ALLC / ALLD | Runs ever below 0.5 | Screen (gen 500 / window) |
| --- | --- | --- | --- | --- | --- |
| **main, μ = 0.001** | 98 / 96 / **96** | 0.962 / 0.946 | 0.079 / 0.054 | 4 | 0.988 / 0.988 |
| **main, shuffled** | 0 / 0 / **0** | 0.015 / 0.014 | 0.005 / 0.986 | 100 | 0.014 / 0.014 |
| μ = 0.002 | 92 / 77 / 76 | 0.900 / 0.761 | 0.097 / 0.239 | 24 | 0.970 / 0.970 |
| μ = 0.004 | 45 / 10 / 10 | 0.569 / 0.157 | 0.038 / 0.843 | 91 | 0.903 / 0.903 |
| μ = 0.005 | 19 / 1 / 1 | 0.315 / 0.082 | 0.030 / 0.918 | 99 | 0.734 / 0.074 |
| all-DISC start, μ = 0.001 | 100 / 96 / 96 | 0.986 / 0.954 | 0.073 / 0.046 | 5 | 0.988 / 0.988 |
| all-ALLD start, μ = 0.001 | 0 / 0 / 0 | 0.015 / 0.015 | 0.006 / 0.985 | 100 | 0.014 / 0.014 |
| image scoring, main start | 71 / 14 / 13 | 0.761 / 0.191 | 0.055 / 0.809 | 88 | – |

- **The four failed test runs** (seeds 2022, 2042, 2048, 2075) each fell below half cooperators once (at generations
  278, 294, 963 and 619) and ended with ALLD at 0.98-0.99: escapes from the cooperative state to the
  defector-dominated one, which did not reverse within the run.
- **Mutation counts** matched their binomial expectation (about 2,000 per run at μ = 0.001; no run outside its
  99.9% range).

**Reading.** At μ = 0.001, on the rebased setting, the registered maintenance endpoints were met: cooperative
strategies (mostly discriminators, with about 8% unconditional cooperators kept in by mutation) held from a cooperative start for 2,000 generations with mutation active throughout (late-window mean ALLC 0.079), and the shuffled-reputation control
lost every run. Starting from all-ALLD, no run reached either registered cooperation endpoint (0/100; mutation kept cooperators near 1.5%), as the screen's second basin predicted:
this is maintenance, not recovery or spread from rare. The stochastic outcomes were less favourable than the noise-free screen suggested: the screen put the cliff near μ = 0.0046 and predicted cooperators near 0.97 at
μ = 0.002 and 0.90 at 0.004, but in the stochastic runs both endpoints were met in 76/100 runs at μ = 0.002 and
10/100 at 0.004; stochastic runs escaped to the defector-dominated basin even at mutation rates below the deterministic fold. Image scoring, which held without
mutation (rung 4a: 100/100), mostly did not hold under mutation (13/100). These are descriptive comparisons at one
setting, not tests.

**Next, under the agreed line hard stop:** rung 5a (private assessment), then 5b (gossip), each with a theory screen,
its own agreement and at most two attempts; two valid failures end the line.

## Separate gossip follow-up after private assessment (2026-11-27)

**Verdict: NOT MET (valid).** This separately registered follow-up kept rung 5a's fixed base and inserted one
mid-generation, target-specific gossip phase: receivers could copy one source's view of the *same* third party.
Across 100 seed-paired runs per arm, the target-specific arm met both maintenance endpoints in **44/100** runs,
below the registered bar of 80. Against fresh no-gossip runs it had 23 wins and 16 losses (net +7; exact one-sided
McNemar p = 0.168), short of the registered +20 and p < 0.01 rule. The run was complete (300/300), with no
stored-view or standing-audit failures; it used 13.61 CPU-hours. Raw output: `rung5b/data/`.

| Arm (100 runs each) | Both endpoints | Mean cooperators, generation 500 / late window | Midpoint agreement, before / after gossip |
| --- | --- | --- | --- |
| **Target-specific gossip** | **44/100** | 0.788 / 0.460 | 0.703 / 0.893 |
| No gossip | 37/100 | 0.783 / 0.387 | 0.696 / 0.696 |
| Sham gossip (wrong target copied) | 11/100 | 0.417 / 0.140 | 0.604 / 0.844 |

**Reading.** The registered target-specific gossip rule synchronized private views and outperformed the sham arm
(41 wins versus 8 losses; p < 0.000001), so its target identity mattered in this design. But it did not clear either
the absolute maintenance bar or the paired comparison with no gossip. This is a valid failure of this particular
gossip rule and setting, not evidence that gossip generally cannot support indirect reciprocity.

## Rung 5a: private assessment, on rung 4b's base (2026-11-26)

**Verdict: NOT MET (valid).** With private views (every individual keeps its own view of every other and judges each
act it observes by simple standing using its own view of the recipient), at the fixed base (q = 0.8, μ = 0.001,
start 10% ALLC / 80% DISC / 10% ALLD), **45/100** test runs met both endpoints (registered bar 80); the component that
failed is the test count. The shuffled control met the generation-500 endpoint in 0/100 and the late-window endpoint
in 0/100, so the control criterion held. Pre-registration: `README.md`, "Rung 5a" (agreed 2026-11-26 before any
rung-5a code). Model and runner at 0de0715 (three Codex code reviews). Benchmark (seed 9999, 100 generations):
6.5 CPU-s, projected 21.6 CPU-hours. Registered run 21:32-22:34 CET, 600 runs, 28.2 CPU-hours; all 600 passed
validation, with no stored-view check mismatch and no sanity violation. Raw output: `rung5a/data/` (runs CSV, counts
and audit NPZ, summary JSON; per-run files in `data/runs/`).

| Condition (test arm unless stated) | Gen 500 / late window / both | Mean cooperators, gen 500 / window | Window ALLC / ALLD | Runs ever below 0.5 | Screen (gen 500 / window) |
| --- | --- | --- | --- | --- | --- |
| **main, μ = 0.001** | 78 / 45 / **45** | 0.780 / 0.476 | 0.073 / 0.524 | 57 | 0.948 / 0.932 |
| **main, shuffled** | 0 / 0 / **0** | 0.014 / 0.014 | 0.006 / 0.986 | 100 | 0.014 / 0.014 |
| μ = 0.002 | 51 / 4 / 4 | 0.541 / 0.082 | 0.021 / 0.918 | 97 | – / 0.029 |
| all-DISC start | 94 / 53 / 53 | 0.932 / 0.605 | 0.088 / 0.395 | 48 | 0.961 / 0.934 |
| all-ALLD start | 0 / 0 / 0 | 0.016 / 0.015 | 0.006 / 0.985 | 100 | – |
| image scoring, main start | 70 / 13 / 13 | 0.777 / 0.187 | 0.050 / 0.813 | 88 | – |

- **How runs failed.** In the main test, 57 runs fell below half cooperators at some point (the first time at a median
  generation of 746; quartiles 377 and 1,427) and ended with ALLD above 0.5; the remaining 43 runs never fell below 0.5 cooperators.
- **Disagreement.** Of the observations of an intentional DISC refusal (a consulting discriminator that saw the
  recipient as bad), 58% were by observers who saw that recipient as good, so the refusing discriminator lost standing
  in their eyes. Generation-1 good views of DISC averaged 0.861 (as reported for rung 4b's public records, 0.913 when consulted; in the rung-5a screen, 0.840).
- **Mutation counts** matched their binomial expectation (one main-test run outside its 99.9% range, a diagnostic
  only).

**Reading.** At this fixed setting, private assessment was associated with a lower share of runs that maintained cooperation to both endpoints: 45/100, below the registered 80/100, against 96/100 as reported for rung 4b with public records; the shuffled control still lost every run. Because the two rungs used different random streams and seeds, this comparison is descriptive, not a causal estimate. It is consistent with the pre-registered expectation, and with theory (Hilbe et al. 2018), that private disagreement would reduce cooperation under simple standing, but this experiment does not establish that indirect reciprocity cannot work with private information:
other norms, gossip and other settings were not tested. As in rungs 4b, the noise-free screen was too optimistic
(cooperators 0.93 in the late window against 0.48 in the stochastic runs). 

**The line ends here.** Under the hard stop agreed on 2026-11-26 (a valid failure, with no permitted second attempt
that changes a parameter, ends the line; a failed rung 5a cannot be bypassed by moving to rung 5b), the
indirect-reciprocity ladder stops at rung 4b: met through rung 4b on the rebased setting (q = 0.8), not met at rung
5a. Rung 5b (gossip) and the ecological rungs were not built.

## Bridge to rung 5a (2026-11-27)

Reopened by the user for at most two steps after the external gossip check. B1 (b/c 5): **not met**, 59/100 (bar 80). B2 (b/c 5, e 0.02, q 1): **not met**, 60/100. Shuffled 0/100 in both. Hard stop reached; the line stays ended at rung 4b. Details: `bridge5a/RESULTS.md`.

## Rung 5a′: private views before mutation (2026-11-27)

Reordered branch agreed by the user after the bridge: rung 4a attempt 3 setting (no mutation) plus private views. **Met**: 94/100 test runs against 0/100 shuffled. ALLD went extinct early in all 94 passing runs; discriminators about 0.92. Mutation on top remains the open, already-failed combination (rung 5a). Details: `rung5a_nomut/RESULTS.md`.

## Rung 5b′: empathetic judging with mutation (2026-11-27)

Rung 5a's setting (private views, mutation 0.001) with observers judging by the donor's view of the recipient (Radzvilavicius, Stewart and Plotkin 2019). **Met**: 95/100 test runs against 0/100 shuffled (rung 5a: 45/100). Discriminators about 0.88 over the late window. Details: `rung5b_empathy/RESULTS.md`.

## Rung 5c: partial empathy (2026-11-28)

Rung 5b′ with each observation empathetic with probability p. C1 (p 0.5): **not met**, 71/100. C2 (p 0.75): **met**, 92/100. Shuffled 0/100 in both. Lowest p that met: 0.75. Details: `rung5c_partial_empathy/RESULTS.md`.

## Rung 6a: overlapping generations (2026-11-28)

Rung 5c C2 with half the population replaced each generation, horizon scaled to equal births. **Met, narrowly**: 82/100 test runs against 0/100 shuffled (rung 5c C2: 92/100). Details: `rung6a_overlap/RESULTS.md`.

## Rung 6b: survivor memory (2026-11-28)

Rung 6a with survivors keeping their views of other survivors. **Met**: 82/100 test runs against 0/100 shuffled, the same count as rung 6a without memory. Carried views about defectors were good 44% of the time (cooperators about 90%). Details: `rung6b_memory/RESULTS.md`.

## Diagnostic D6: rung 6b at N = 500 (2026-11-29)

Not a rung. Rung 6b at half the population size: 60/100 test runs met both endpoints against 82/100 at N = 1,000 (one-sided Fisher p = 0.0005); shuffled 0/100. Consistent with chance fluctuations driving the late erosion, not isolating drift. Details: `diag6b_n500/RESULTS.md`.

## Rung 6b at N = 2,000 (2026-11-29)

Rung 6b with population 2,000: **met**, 98/100 test runs against 0/100 shuffled; higher than N = 1,000 (82/100; one-sided Fisher p = 0.0001). Pass rates across sizes 500 / 1,000 / 2,000: 60 / 82 / 98. Details: `rung6b_n2000/RESULTS.md`.

## Rung 6c: an energy store (2026-11-29)

Rung 6b at N = 2,000 with energy = payoff + 0.5 × carried energy, reproduction by energy. **Met**: 100/100 test runs against 0/100 shuffled (rung 6b at N = 2,000: 98/100). Details: `rung6c_energy/RESULTS.md`.

## Rung 6d1: parents drawn individually (2026-11-29)

Sampling refactor before birth costs; small regression check (20 + 20 runs). **Met**: 20/20 test runs against 0/20 shuffled. Births per individual per generation: about 61% none, 30% one, 9% two or more (max 8). Details: `rung6d1_parents/RESULTS.md`.

## Rung 6d2: births that need energy (2026-11-30)

Rung 6d1 with a birth budget floor(E / 1) and a cost of 1 per birth. **Met**: 100/100 test runs against 0/100 shuffled; late ALLD 0.001; defectors barred from breeding 36% of the time against 14% for discriminators; no unfunded births in the test arm. Details: `rung6d2_birth_cost/RESULTS.md`.

## Rung 7: food from the environment (2026-11-30)

Rung 6d2 with 2,000 food units per generation (f = 1) handed one at a time to random individuals and added to their energy. **Met**: 100/100 test runs against 0/100 shuffled; late ALLD 0.004; defectors barred from breeding 10% of the time, discriminators 5% (descriptively, rung 6d2 on other seeds: 0.001 and 36%). Details: `rung7_food/RESULTS.md`.

## Rung 8: starvation (2026-12-01)

Rung 7 with starvation: individuals with energy below θ = 1 at reproduction cannot survive; the half that survives is drawn at random among the rest. **Met**: 100/100 test runs against 0/100 shuffled; late ALLD 0.002; defectors starved 11% of the time, discriminators 5%; starvation never removed more than half the population. Details: `rung8_starvation/RESULTS.md`.

## Rung 9: births into free space (2026-12-01)

Rung 8 with a variable population: capacity 2,000, half of the population survives (among the non-starved), and births fill free slots only as far as energy budgets allow (cost 4 per birth; no unfunded births). **Met**: 100/100 test runs against 0/100 shuffled, no extinctions; the test arm settled near 1,080 individuals and the all-defector shuffled arm near 610; budgets, not space, limited births in every generation; late ALLD 0.001. κ changed too, so differences from rung 8 are not attributable to free space alone. Details: `rung9_free_space/RESULTS.md`.

## Rung 10: movement in space (2026-12-01)

Rung 9 on a 50 × 40 wrap-around grid: recipients are drawn among the 8 neighbouring cells, offspring are placed next to the parent, everyone takes a random step each generation; observation stays global. **Met**: 100/100 test runs against 0/100 shuffled, no extinctions; test population about 1,100; ALLC higher than in rung 9 (0.14 against 0.02, other seeds), DISC 0.86, ALLD 0.003; 0.8% of donor turns found no neighbour. The full spatial setting did not maintain cooperation in the shuffled arm. Details: `rung10_movement/RESULTS.md`.

## Rung 11: local observation (2026-12-01)

Rung 10 with observation limited to the donor's 8 neighbouring cells (each occupant other than the recipient observes with probability 0.5; about 1.9 observers per encounter instead of about 546 with global observation in the screen). **Met**: 100/100 test runs against 0/100 shuffled, no extinctions; test population about 1,100; ALLC rose further (0.20 against 0.14 in rung 10, other seeds), DISC 0.80 (below 0.8 in 47 runs), ALLD 0.004; nearly all views carried by survivors were good, including views about ALLD. Details: `rung11_local_observation/RESULTS.md`.

## Rung 12: food located on cells (2026-12-01)

Rung 11 with food falling on random cells (stock per cell capped at 4, units above lost, stocks persist; each individual eats its own cell's stock). **Met**: 100/100 test runs against 0/100 shuffled, no extinctions; populations smaller than in rung 11 (test about 950, shuffled about 390; the shuffled arm lost 47% of the food to full cells, the test arm 14%); ALLC 0.03, DISC 0.97, ALLD 0.003 (the ALLC rise of rungs 10-11 did not appear, cause not shown). Details: `rung12_located_food/RESULTS.md`.

## Rung 13: help paid from stored food (2026-12-01)

Rung 12 with eating before play and help as a transfer from the donor's store (0.1 given, 0.3 received); a donor below 0.1 cannot help and observers judge that as a refusal. **Met**: 100/100 test runs against 0/100 shuffled, no extinctions; 2.4% of intended helps in the test arm were unable; test population about 884 (rung 12: 949, other seeds), shuffled about 390; ALLC 0.045, DISC 0.95, ALLD 0.004. Details: `rung13_food_sharing/RESULTS.md`.

## Side check: spread from rare on rung 13's setting (2026-12-01, screen only)

Simplified probe, 4 seeds per cell, 1,500 generations, discriminators placed at random among defectors: from 1%, 5% or 20% discriminators no run became cooperative; from 50%, 3 of 4 did (shuffled arm: none). Consistent with bistability with a threshold between 20% and 50%. No registered test was run (user's choice: predictable). Details: `side13_spread_from_rare/RESULTS.md`.

## Rung 14: foraging movement (2026-12-01)

Rung 13 with each individual stepping to the empty neighbouring cell with the most food (ties at random). **Met**: 100/100 test runs against 0/100 shuffled, no extinctions; in these separate runs, populations larger than in rung 13 (test about 1,003, shuffled about 577, other seeds) and far less food lost to full cells (test 4.9%, shuffled 13.5%); ALLC 0.033, DISC 0.96, ALLD 0.004; cooperators' neighbours still 99.7% cooperators. Details: `rung14_foraging/RESULTS.md`.

## Rung 15: death by starvation or background risk (2026-12-01)

Rung 14 without the survivor target floor(n / 2): each non-starved individual survives a step with probability 0.9. **Met**: 100/100 test runs against 0/100 shuffled, no extinctions; in these separate runs the test arm's late-window mean population was at full capacity (2,000; smallest 1,593) with mostly background deaths, turnover about 0.12 births per individual per step (rung 14: about 0.5); shuffled about 1,078 with starvation the main cause of death; ALLC 0.079, DISC 0.92, ALLD 0.001. Details: `rung15_energy_death/RESULTS.md`.

## Rung 16a: food as large catches (2026-12-02)

Rung 15 with each step's food arriving as 250 catches of 8 units on random cells (a catch on a cell still holding food is lost). **Met**: 100/100 test runs against 0/100 shuffled, no extinctions; in these separate runs the test arm again filled the grid (smallest 756), with more starvation than rung 15 (0.044 against 0.017 deaths per individual-step); shuffled about 616 with starvation deaths about 0.63 per individual-step; ALLC 0.30, DISC 0.70, ALLD 0.002 (DISC below 0.8 in 99/100 test runs). Details: `rung16_prey_catches/RESULTS.md`.

## Rung 17a: evolving help probabilities (2026-12-02)

Rung 16a with the fixed strategies replaced by two heritable genes, g (help probability towards a recipient seen as good, and when not consulting) and b (towards one seen as bad), mutating by normal(0, 0.05) at μ = 0.001 from the old strategy corners. **Met**: 100/100 test runs against 0/100 shuffled, no extinctions; test mean g 0.999, shuffled 0.087 (all defectors). Mean b did not fall: 0.30 in the test arm, with an unconditional class of 0.30 over the late window, the same share as the unconditional founder lineage; both gene-level forecasts (b below 0.1, discriminators above 0.9) were wrong. Details: `rung17a_evolving_help/RESULTS.md`.

**Note added 2026-12-02 (after the registered 17a run; screen-level evidence).** The registered model places a
step's offspring in the frozen layout order of rung 10 (offspring of the ALLD-, then ALLC-, then DISC-founder
lineage), so on a nearly full grid DISC-lineage offspring are placed last and more often away from their parents.
Changing only this order in the screen probe (`../rung17a_evolving_help/probe_placement_order.py`,
`probe_placement_output.txt`; 3 seeds, 400 steps) changed the unconditional share at step 400 from 0.00-0.03
(below the start of 0.10) to 0.12-0.33 (above it in all three seeds, although trajectories varied), closer to the registered model. This is consistent with placement order contributing
substantially to the roughly 30% unconditional share in rungs 16a and 17a; that share should not be read as a result
about reputations or selection on b until the follow-up below. The
verdicts are unaffected (unconditional helpers count as cooperative; shuffled arms collapsed). A follow-up step with
offspring placed in random order is planned (rung 17a2).

## Rung 17a2: offspring placed in random order (2026-12-02)

Rung 17a with each step's offspring placed in a uniformly random order instead of the frozen layout order (ALLD-, ALLC-, then DISC-founder lineage) used since rung 10. **Met**: 100/100 test runs against 0/100 shuffled, no extinctions. The unconditional class disappeared in every test run (registered estimand 0.000 against rung 17a's 0.299; mean b at step 4,000 below 0.1 in 100/100 runs, rung 17a 0/100). Different seeds, not paired: this descriptively supports the screen-level finding that the placement order contributed to the unconditional share in rungs 17a and probably 16a. Details: `rung17a2_random_placement/RESULTS.md`.

## Rung 17b: lifetime imitation, spread from 2% (2026-12-02)

Rung 17a2 started from 2% discriminators and 98% defectors; imitation (each step, with probability P = 0.2, copy both genes of a random occupied neighbour with more carried energy, with probability min(1, d / 4)) against no imitation on the same 100 seeds, plus a shuffled arm with imitation. **Not met**: discriminator takeover 71/100 with imitation vs 73/100 without (both 56, neither 12, imitation only 15, no imitation only 17; exact one-sided McNemar p = 0.70); shuffled 0/100; no extinctions. Imitation was active (0.047 copies per individual-step), and every run that met the late-window takeover criterion had also met it at step 1,000 (median first step with mean g ≥ 0.8: 45 without, 41 with imitation). Not shown: that imitation has no effect (power about 97-100% for a 25-point gain, only 36-51% for a 10-point gain). Hard stop; imitation is not added to the stack. Details: `rung17b_imitation/RESULTS.md`.

## Rung 18a: prey as agents (2026-12-02, screens only)

Rung 17a2 with the random catches replaced by prey agents (death δ, births into empty neighbour cells β, random movement; a predator on a prey's cell catches it with probability p_catch). With certain catches the full predator grid ate every prey within 10 steps and went extinct at step 26. With escape, runs coexisted mainly at β = 0.9 (plus one test run at β = 0.3); every coexisting test run ended with discriminators at 99.9 to 100% (corrected 2026-12-18: two column labels in the probe's output were swapped, and this text said unconditional helpers were dominant). Surviving shuffled runs kept helping at p_catch 0.1 (mean g 0.88-1.0, no defectors) and ended with about half defectors and a third fewer predators at p_catch 0.3 (mean g 0.47). With global birth placement (diagnostic) shuffled arms died out within 54 steps and the one surviving test setting was all discriminators on a full grid. Two seeds per cell. **Stopped at the screen:** the reason recorded then, that living prey did not preserve the discriminator-versus-shuffled contrast, holds in one of the two prey settings only; 18b and 18c not started. Details: `rung18a_prey_agents/RESULTS.md`.

## Rung 18b: benefit from surplus (2026-12-02, theory screen)

Replacing the assumed b / c = 3 by a storage cap (food above the cap spoils, so giving it costs nothing) gives an effective b / c of about 1 / (1 − p), with p the share of help acts made by donors above the cap. Births need a store of 4, so the cap is at least 4, and predators are above it mainly after a recent catch (p about 0.17-0.25 in 18a's coexisting setting, allowing for carried energy): b / c about 1.2-1.33, below the threshold of about 1.6. Helping only from surplus makes help free (no dilemma). **Failed; hard stop for the ladder.** Details: `rung18b_surplus_benefit/THEORY_SCREEN.md`.

## PPG port screen (2026-12-02, PredPreyGrass `eco_evolutionary_ir_sharing`)

The stack (heritable g and b, standing norm, private views, local observation, q 0.8, o 0.5, e 0.1, a 0.02) ported to the PredPreyGrass erl_coevolution step-1 world (learning prey, hand-coded carnivores regulated by prey supply, 150 × 150) with b / c = 3 assumed: after each carcass bite a carnivore meets a random carnivore within 2 cells and helps (cost c, benefit 3c) by its view. 8 runs (c 0.5 / 1.0 × test / shuffled × 2 seeds, 40,000 steps). Helping stayed high (mean g 0.93-0.99) in every surviving run with real or shuffled reputations, and no defectors were left late; which of discriminators or unconditional helpers remained differed by seed, not by arm. One shuffled run lost its prey at step 739. The screen shows no sign that reputations sustain helping in this setting. **Stopped at the screen.** Follow-up drift check (4 seeds per arm; in the neutral condition every donor acted as a discriminator, genes still inherited): among runs that survived the warm-up, defectors were last sampled at similarly early times in both conditions (steps 17,400-21,000, around the end of immigration), during a period when carnivore counts repeatedly reached 0-3, consistent with loss by drift rather than selection; the setting could not test reputations. Invasion test (30% of living carnivores set to defectors at step 20,000; test / shuffled / neutral, 8 seeds): defectors were lost in all 6 test and all 7 shuffled runs that reached the invasion point, with earlier observed loss times than in the neutral reference (test median about 24,000, shuffled about 23,500, versus 29,000-33,000 among the three of four neutral runs that lost them), so selection against defectors appears not to depend on reputations here. Kin check (same, but the recipient drawn from all living carnivores on the grid instead of within 2 cells; encounter gate kept local): defectors took over (100% at step 40,000) in all 7 surviving test and all 7 surviving shuffled runs, also where none were observed just before the conversion, versus 3 of 4 surviving neutral runs, generally later; consistent with a role for local recipient targeting (kin selection or spatial assortment remain unmeasured hypotheses), with no evidence for a role of reputations. Relatedness measured directly (regression of recipient g on donor g over encounters, steps 20,000-25,000): median r 0.88 with local recipients (above the assumed c / b = 1/3 in all 6 runs with data; about half of encounters between parent and offspring or siblings) versus 0.08 with global recipients; consistent with kin selection or spatial assortment contributing to the maintenance of helping (r measures assortment of g and does not distinguish descent from spatial clustering); no evidence that reputations are required. Recipient ages (logging only): help to relatives was not mainly help to newborns; 45% of parent-to-offspring help went to offspring under 20 steps old, offspring helped parents almost as often as the reverse (18% vs 22% of encounters), and about half of sibling help occurred at ages of 100 steps or more, so relatives were often neighbours at older ages (why was not measured). PPG line stopped. Details: PredPreyGrass `predpreygrass/evolutionary/discrete_space/eco_evolutionary_ir_sharing/RESULTS.md`.

## Conclusion of the ladder (2026-12-02)

The ladder is closed. In the abstract setting it met its registered contrast through rung 17a2: with help assumed to be worth three times its cost, reputation-based helping was maintained through rung 17a2 (evolving tendencies on a full 50 × 40 grid with local observation, energy, food, starvation and movement), against shuffled-reputation controls that failed. The steps towards a realistic ecology did not keep that result:

- **Living prey (18a, screen):** in the screen, the difference between real and shuffled reputations was lost in one of the two prey settings and kept in the other (two seeds each; corrected 2026-12-18, when two swapped column labels were found: this line said it was not preserved).
- **A benefit from the ecology (18b, theory screen):** giving away surplus food gives an effective benefit-to-cost ratio of only about 1.2-1.3, far below the assumed 3.
- **The predator-prey-grass port (screens):** with the threefold benefit assumed, helping was maintained with real and with shuffled reputations alike. With help to random carnivores anywhere on the grid instead of neighbours, defectors took over with both. The donor-recipient trait-association statistic r (regression of the recipient's helping tendency on the donor's) was 0.88 with neighbours and 0.08 with random recipients, so helping there is consistent with kin selection or spatial assortment, and gives no evidence that reputations are required.

**Information density.** A last measurement compared how much information donors have in the two worlds (analogous information-density metrics, no new dynamics; the informed-share definitions differ):

| | Ladder (rung 17a2; `side_info_density/probe_info.py`, 4 seeds, 1,000 steps) | PPG port (PredPreyGrass `eco_evolutionary_ir_sharing/info_density_check.py`, 6 runs, steps 20,000-25,000) |
| --- | --- | --- |
| Help decisions per individual per step | 10 | 0.02 |
| Observers per act (besides the recipient) | 3.5 | 0.3 |
| Decisions where the donor had itself seen the recipient act | 82% (same step only: a lower bound) | 37% (whole lifetime: an upper bound) |

Even comparing the ladder's lower bound with the predator-prey-grass upper bound, donors in the predator-prey-grass world had fewer direct observations of the individuals they met. This is a plausible reason, not a tested cause, why reputations had little to work with there.

**In short:** indirect reciprocity was maintained in a dense world where help is valuable and acts are seen often. In the predator-prey-grass world, the modelled ecological benefit of help was far below the assumed threefold benefit, acts are rarely seen, and helping is consistent with local assortment, including help to relatives, rather than dependence on reputations. Not tested: emergence from no discrimination at all (17c, left open at closing; run later and passed on 2026-12-23, see the note at the top), and the planned step to learning predators, which was not started because fixed rules showed no role for reputations in that world.

**Closing decision (2026-12-02, the user's decision).** The ladder is closed. Reasons: the core question is answered
for this project (indirect reciprocity is maintained in a dense abstract world; in the predator-prey-grass world it
showed no detectable role in five checks); making reputations work there would need further added ingredients
(observation at a distance, gossip, higher density), and the benefit of help would still have to be assumed, since the
modelled ecological benefit was about 1.2-1.3 times the cost. Not pursued at closing: 17c (emergence from zero; run later and passed, 2026-12-23), learning
predators, and a final PPG screen with random recipients and more information, the one cheap check left of whether
sparse information was the obstacle. The more promising direction for cooperation in the predator-prey-grass world is
the one this line ended on: help to neighbours consistent with kin selection or spatial assortment (see the kin ladder).

## Diagnostic after closing: must the protection act often? (2026-12-13)

Not a rung; the ladder stays closed. In rung 17a2's model helping was kept in 20 of 20 runs when neighbours saw at least 5% of acts, and in 0 of 20 at 2% or less; also lost when help came as one large act per step. Details and limits: [`diag_decisions_per_life/RESULTS.md`](diag_decisions_per_life/RESULTS.md).
