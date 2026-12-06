# Rung 11c screen: rung 11b's model at lower movement (2026-12-06)

Script: `screen.py` in this folder; outputs: `screen_output_sweep.txt` and `screen_output_full.txt`. Run from the
repo root with
`./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11c_slow_movement.screen sweep`
(about 3 min) and `... screen full` (about 15 min).

**Why a screen with the model:** rung 11b's neutral screen (no strategies, fixed N) gave a family-identity
assortment among partners of 0.48 at movement m = 0.05 with parent-cell births at the control-like density, above
the reference benchmark c / b = 1/3. Rung 11b then measured about half the screened values at m = 0.2 (0.014 and
0.109 against 0.03 and 0.2). The neutral screen is therefore not a good guide to the model at m = 0.05, and this
screen runs rung 11b's model itself, with only `move_probability` changed.

**It is a pilot, not a neutral screen:** it shows outcomes as well as assortment. It uses unregistered seeds
(14960-14962), two or three runs per setting, and is exploratory. The prediction in the pre-registration is
informed by it, and the registered seeds (1600-1699) were not used.

## What was run

- **Sweep** (10,000 steps, seeds 14960-14961): the parent-cell test and shuffled arms at m = 0.1, 0.05, 0.02 and
  0.01, and the random-birth test and shuffled arms at m = 0.05.
- **Full** (50,000 steps, the registered horizon, seeds 14960-14962): the four arms (test / shuffled × random /
  parent-cell births) at m = 0.05.

## Points

1. **At m = 0.05 the shuffled arm with parent-cell births did not collapse** (full, 50,000 steps): all three runs
   met E1 at the last history entry (cooperation 0.716-0.738, reciprocal 0.817-0.884, ALLD 0.105-0.126), with a
   population near 1,000 (970-1,026 over the last 10,000 steps), about twice the collapsed control's 482.
   Cooperation over the last 1,000 steps was 0.665-0.730. The state fluctuates: of the 41 history entries from
   step 10,000 on, 36, 29 and 41 had reciprocal ≥ 0.50 and ALLD ≤ 0.25 (shares recorded after births and deaths,
   without the cooperation rate; E1 uses the shares before them, so these are not counts of E1 over time).
2. **With random births the shuffled arm collapsed at m = 0.05** as at m = 0.2: cooperation at most 0.019, ALLD
   0.978-0.990, N 481-482, in all three runs. Slower movement alone (retention 0.969-0.970 instead of 0.886) did not keep
   cooperation under shuffled memory in these runs.
3. **Both test arms met E1 at m = 0.05** in all three runs (random births: cooperation 0.837-0.850; parent-cell
   births: 0.853-0.878). ALLC was higher than at m = 0.2 (random births 0.106-0.176, parent-cell births
   0.180-0.240; rung 11b 0.054 and 0.082), and the reciprocal share stayed at 0.759 or more.
4. **Pooled family-identity assortment was below the benchmark 1/3:** among partners in the parent-cell shuffled
   arm 0.210-0.219 pooled over the run (0.181-0.248 over the last 10,000 steps), not the 0.48 of the neutral
   screen (pooled values; they do not show that it never passed 1/3 at some time). The
   neutral screen assumed N = 482; here the population about doubled, and rung 11b's neutral screen showed
   assortment falling with density. In the parent-cell test arm it was 0.024-0.025 (neutral screen 0.10).
5. **Across movement rates** (sweep, 10,000 steps, parent-cell births; a shorter horizon, so the states may not
   have settled):

   | m | Shuffled: cooperation | Shuffled: ALLD | Shuffled: r | Test: ALLC | Test: reciprocal | Test: r |
   | --- | --- | --- | --- | --- | --- | --- |
   | 0.1 | 0.418-0.524 | 0.185-0.321 | 0.163-0.183 | 0.122-0.148 | 0.851-0.876 | 0.022 |
   | 0.05 | 0.629-0.638 | 0.184-0.284 | 0.210-0.216 | 0.116-0.192 | 0.807-0.884 | 0.028 |
   | 0.02 | 0.888-0.895 | 0.014-0.015 | 0.146-0.147 | 0.384-0.460 | 0.538-0.615 | 0.035-0.050 |
   | 0.01 | 0.917-0.920 | 0.006-0.012 | 0.129-0.136 | 0.610-0.616 | 0.382-0.386 | 0.054-0.128 |

   (Rung 11b at m = 0.2, 50,000 steps: shuffled cooperation 0.029, ALLD 0.922, r 0.109; test ALLC 0.082.)
   The shuffled arm cooperated more the slower the movement. At m = 0.02 and below the test arm held so much ALLC
   that its reciprocal share came near or below E1's 0.50 (both runs at m = 0.01 failed E1 at step 10,000), so a
   rung at those rates would also put the test arm's endpoint in question.
6. **About half the redirected records differed from the true one:** at the redirected reads of the parent-cell
   shuffled arm (full), the redirected record equalled the actor's own record of the current partner in both
   remembered acts in 0.477-0.518 of reads (rung 11b at m = 0.2: 0.476); the partner's remembered act alone, which
   is all TFT and GTFT read, was equal in 0.627-0.666; the source partner was of the current partner's family in
   0.341-0.457. These shares compare records, not decisions.
7. **Encounters at m = 0.05:** retention 0.969-0.970; unpaired share 0.044 (random-birth test), 0.029 (parent-cell
   test), 0.124-0.125 (random-birth shuffled) and 0.042-0.046 (parent-cell shuffled); in 1.2-2.6% of new pairs the
   two remembered each other (rung 11b at m = 0.2: 4.1% and 7.3-7.7%; possibly because pairs separate less often,
   which the screen does not test).

## What it means for the rung

- **The premise "relatedness clears the 1/3 benchmark at m = 0.05" does not hold in the model** (about 0.21 in
  these runs). The shuffled control nevertheless stopped failing with parent-cell births.
- **Expected outcome of the registered 2 × 2 at m = 0.05:** both test arms meet E1; the shuffled arm fails with
  random births and passes with parent-cell births. By rung 11b's outcome table that is "not met: maintenance
  enabled by parent-cell births under shuffled memory; mechanism unresolved". Three runs per arm; the registered
  run would give the counts.
- **What the screen does not show:** which route keeps cooperation in the parent-cell shuffled arm (help reaching
  relatives, clusters of givers, or records that still carry local information although they are read against the
  wrong partner). The 2 × 2 does not separate these, at m = 0.05 as at m = 0.2.
- **m = 0.05, not lower:** it is the rate named in rung 11b's screen and write-up, and at m ≤ 0.02 the test arm's
  own endpoint is in doubt, which would make a failure harder to read.

## Limits of the saved outputs

The screen does not call rung 11b's setup check or row validators, and the text outputs hold the ratios, not the
underlying counts. The numbers can be reproduced by rerunning the script (same seeds, deterministic).

## Codex review (2026-12-06, gpt-6.1-sol, medium)

`screen.py` checked against rung 11b's runner (same configuration builder, classes, stepping and row building,
only `move_probability` changed; E1 and E2 including extinction; four 1,000-step equivalence checks) with no
computation error; all numbers checked against the saved outputs. Fixed here: the share-history counts are not
E1 over time (recorded after births and deaths, no cooperation rate); "about half wrong" narrowed to records
that differ, with the partner-act equality added; retention 0.969-0.970 and unpaired 0.124-0.125; pooled
assortment "was below", not "stayed below"; the re-meeting explanation given as a possibility. Pre-registration
changes are listed in the README's rung 11c section.

