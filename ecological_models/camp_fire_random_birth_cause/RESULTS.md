# Camp fire, what holds helping where newborns start in a random camp: results

## The registered test (2027-01-01): MOVES

**Verdict: MOVES.** The reference held, test A (a tenth of the fuel mutations) came out HOLDS and test B (no
moves) came out LOST. With hunting on the own ground, newcomers that keep hunting at home and newborns in a camp
drawn at random, in runs of 1,000,000 steps read over their second half:

1. **Reference, held.** At the usual rate of fuel mutations and with following held fixed at 1, helping was kept
   in the tested setting (20 of 20 runs from nobody helping and 20 of 20 from everybody helping, fuel 0.547 and
   0.546) and lost with a random fire (20 of 20 from each start, fuel 0.059 and 0.061). With newborns in a random
   camp fuel was above the bar for lost (0.15) in 20 of 20 runs from each start (0.274 and 0.285), and 0.21 and
   0.22 above the random fire's (p = 3.4e-8 from each start). So what the test set out to explain was there again.
2. **Test A, HOLDS.** With a tenth of the fuel mutations from step 200,001, helping with random birth was lost in
   1 and 0 of 20 runs (18 from each start is the first of the three parts of LOST). The three parts of HOLDS were
   met: fuel was above
   the bar for lost in 19 and 20 of 20 runs; its mean was 0.439 and 0.435, which is 0.166 and 0.150 **above** the
   mean at the usual rate, where the rule asks for less than 0.05 below; and from the third to the last fifth of
   the runs it changed by +0.050 and +0.004, where a fall of 0.05 or more would have failed.
3. **Test B, LOST.** With nobody able to move, helping with random birth was lost in 20 of 20 runs from each start
   (fuel 0.042 and 0.041), 0.23 and 0.24 below the level with moves (p = 3.4e-8 from each start), while with no
   moves and newborns near their mother it was kept in 20 of 20 runs from each start (fuel 0.517 and 0.517).

**What was found, in short.**

- **The level with random birth did not need the usual supply of fuel mutations, and the fall that was forecast
  did not come.** The registration's forecast expected that a tenth of the supply would hold about a tenth of the
  fuel. Over the window read, fuel was higher with a tenth of the fuel mutations instead (0.44 against 0.28).
  Within the runs it changed from rows 21 to 40 to the second half by +0.173 and +0.154 (p of a rise 5.6e-5 and
  2.4e-4; the registration asked for this change to be reported with both p values and registered a test for a
  fall only). Helping was then kept at the screen's bar (fuel of at least 0.25) in 19 and 18 of 20 runs. These are
  a registered report and registered counts, not registered tests. What part the remaining mutations play, and
  what holds the level, is not settled by this.
- **With a tenth of the fuel mutations from the start** (outside the verdict) the same was seen: over the second
  half helping was kept in 20 of 20 runs from nobody helping (fuel 0.450) and in 18 of 20 from everybody helping
  (0.427; the other two were lost). So from nobody helping, with newborns in a random camp, fuel rose and was kept
  there.
- **It went with moves.** Without moves, helping with random birth was lost in every run (fuel 0.04), as in the
  following check at a fifth of the length. With random birth the measured kinship of camp mates was close to
  zero on average (-0.0002 to +0.0001 per setting and start, by descent over 500 steps), so where helping was
  kept there it was kept without newborns being placed near their mother (a newborn can still land in her camp by
  chance).
- **With a random fire the level did fall with the supply**: fuel 0.008 with a tenth of the fuel mutations against
  0.059 and 0.061 at the usual rate, lost in 20 of 20 runs from each start either way.
- **The tested setting kept helping with a tenth of the fuel mutations** in 20 and 19 of 20 runs (fuel 0.557 and
  0.535). In the one other run fuel fell to about 0.01 after step 400,000 and had not come back by the end of the
  run (seen in a look after the verdict).
- **Among predators of the same step more own fuel still went with a lower balance of energy and with fewer births
  less deaths**, in every state, with random birth at the usual rate (tests 5 and 6 outside the verdict held). So
  the run does not show that fuel pays the predator that brings it. With a tenth of the fuel mutations these
  slopes were nearer to zero, and still below it (or at it) where the runs are pooled (see the table of slopes).
- **The forecast missed.** MOVES was given 6%, and BOTH (lost with either change) 57%. The forecast's reading,
  that fuel there falls in step with the supply of fuel mutations, is not what the run found for this setting.

What MOVES does and does not mean is under "By the registered reading" and "What this does not show". In one
sentence: in this model, with following held fixed by hand, helping with newborns in a random camp goes with moves
to warmer camps and stood higher when fuel mutated a tenth as often; what about moving matters, and whether fuel
pays those who bring it, was not tested.

**Run.** Registered code at commit `ef9f3bd` (hash `a3fb3fd883f658bb`; registration in [PREREG.md](PREREG.md)).
Command, from the repository root:

```bash
systemd-run --user --unit=camp-fire-random-birth-cause --collect \
  /home/doesburg/Projects/EvolvedCooperation/ecological_models/camp_fire_random_birth_cause/run_all.sh
```

Started 2027-01-01 16:54:43 with the module's tests (102 passed); the runs took from 16:55:43 to 17:21:40 on 30
workers (12.53 CPU-hours, 125 CPU-seconds per run); the verdict stage ended 17:21:41. Raw output:
[`data/evolve.jsonl`](data/evolve.jsonl) (one line per run, with its fuel over time),
[`data/judge.json`](data/judge.json) (the tests, the verdict and every table) and [`data/run.log`](data/run.log).
All 360 registered runs are on file; none died out; the world's own recount found nothing wrong in any run; every
check on the runs on file passed (the verdict stage stops without a verdict otherwise). In the two new checks:
with no moves nobody moved, and the fuel mutations drawn were well inside their margin from the number to expect
(at most 0.67 of it by the recount, which uses the tighter allowance of before the review; 10.00 per 1,000 births
at the usual rate and 1.00 with a tenth, table below).

A recount script of mine that uses no code of the module (see the registration) read the files after the verdict
and agrees with the verdict stage on every point it recounts: the verdict, each part of the reference and of both
tests, the counts per window and the six tests outside the verdict. One value on file is within the rounding of
the rows (0.0005) of a bar: in setting 8, from everybody helping, one run's fuel over the third fifth is 0.1502
against the bar of 0.15. It enters no test, only a reported count for that fifth. The recount shows that two
reckonings agree on the runs on file, not that the runs are right.

**The settings.** Every run has hunting on the camp's own ground, 14 places per camp, the fuel cost of 1.90 (times
the warmth a helper gives itself) and newcomers that keep hunting on the ground they started on. Following is held
fixed by hand: at 1 (each step, with chance 1 in 75, a predator looks at one camp drawn among the 49 within 3
camps of its own, its own among them, and moves there if it is another camp, the fire there would be warmer and
the camp has room) or at 0 (no moves: nobody changes camp after birth). Fuel mutates at birth: at the usual rate
at 1 birth in 100, with a tenth at 1 birth in 1,000. Nine settings, from each of two starts (nobody helps,
everybody helps) 20 runs of 1,000,000 steps, a row every 5,000 steps:

| Number | Setting | Newborns start | Fire warms | Following | Fuel mutations | Read by |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Tested setting of the two tests before | in or next to the mother's camp | the helper's camp | 1 | usual | reference |
| 1 | Random fire | in or next to the mother's camp | a camp drawn at random | 1 | usual | reference |
| 2 | Random birth | in a camp drawn at random | the helper's camp | 1 | usual | reference; tests A and B |
| 3 | Random birth, a tenth from step 200,001 | in a camp drawn at random | the helper's camp | 1 | a tenth from step 200,001 | test A |
| 4 | Tested setting, a tenth from step 200,001 | in or next to the mother's camp | the helper's camp | 1 | a tenth from step 200,001 | test A (contrast) |
| 5 | Random fire, a tenth from step 200,001 | in or next to the mother's camp | a camp drawn at random | 1 | a tenth from step 200,001 | outside the verdict |
| 6 | No moves, random birth | in a camp drawn at random | the helper's camp | 0 | usual | test B |
| 7 | No moves | in or next to the mother's camp | the helper's camp | 0 | usual | test B (contrast) |
| 8 | Random birth, a tenth from the start | in a camp drawn at random | the helper's camp | 1 | a tenth from step 1 | outside the verdict |

A run's fuel over a window is the mean of its rows there. Helping is **kept** with fuel of at least 0.25 and
**lost** with at most 0.15; a count needs 18 of 20 runs. The windows: rows 21 to 40 (steps 100,001 to 200,000, the
last rows before the change in settings 3, 4 and 5), the third fifth (rows 81 to 120), the second half (rows 101
to 200, which every registered test reads) and the last fifth (rows 161 to 200).

### Reference: held

| Part | Nobody helping | Everybody helping | Needed | Held |
| --- | ---: | ---: | --- | --- |
| 1. Tested setting (0): runs with helping kept | 20 of 20 | 20 of 20 | 18 from each start | yes |
| 2. Random fire (1): runs with helping lost | 20 of 20 | 20 of 20 | 18 from each start | yes |
| 3. Random birth (2): runs with fuel above 0.15 | 20 of 20 | 20 of 20 | 18 from each start | yes |
| 4. Random birth (2) higher than random fire (1): means apart; p | 0.214; 3.4e-8 | 0.224; 3.4e-8 | at least 0.10; p below 0.01 | yes |

With random birth at the usual rate helping was kept in 12 and 14 of 20 runs and lost in none, so by the screen's
bars it was again neither kept nor lost (18 needed), as in the two tests before; the lowest runs stood at 0.161
and 0.168.

### Test A, a tenth of the fuel mutations with random birth: HOLDS

| Part | Nobody helping | Everybody helping | Needed | Held |
| --- | ---: | ---: | --- | --- |
| LOST 1. Setting 3: runs with helping lost | 1 of 20 | 0 of 20 | 18 from each start | no |
| LOST 2. Setting 3 lower than setting 2: means apart; p | -0.166; 1.0 | -0.150; 1.0 | at least 0.10 lower; p below 0.01 | no |
| LOST 3. Contrast, setting 4: runs with helping kept | 20 of 20 | 19 of 20 | 18 from each start | yes |
| HOLDS 1. Setting 3: runs with fuel above 0.15 | 19 of 20 | 20 of 20 | 18 from each start | yes |
| HOLDS 2. Mean fuel of setting 3 less that of setting 2 | +0.166 | +0.150 | above -0.05 | yes |
| HOLDS 3. Setting 3: last fifth less third fifth (mean over the runs) | +0.050 | +0.004 | above -0.05 | yes |

Mean fuel over the second half was 0.439 and 0.435 in setting 3 against 0.274 and 0.285 in setting 2. The minus
signs in LOST 2 mean that setting 3 was the higher one.

### Test B, no moves with random birth: LOST

| Part | Nobody helping | Everybody helping | Needed | Held |
| --- | ---: | ---: | --- | --- |
| LOST 1. Setting 6: runs with helping lost | 20 of 20 | 20 of 20 | 18 from each start | yes |
| LOST 2. Setting 6 lower than setting 2: means apart; p | 0.232; 3.4e-8 | 0.244; 3.4e-8 | at least 0.10 lower; p below 0.01 | yes |
| LOST 3. Contrast, setting 7: runs with helping kept | 20 of 20 | 20 of 20 | 18 from each start | yes |
| HOLDS 1. Setting 6: runs with fuel above 0.15 | 0 of 20 | 0 of 20 | 18 from each start | no |
| HOLDS 2. Mean fuel of setting 6 less that of setting 2 | -0.232 | -0.244 | above -0.05 | no |

Mean fuel over the second half was 0.042 and 0.041 without moves against 0.274 and 0.285 with them; the highest
run without moves stood at 0.047.

### By the registered reading

The registration said what MOVES would and would not mean, and what the design can tell apart. Applied to the
outcome:

- **What was seen when each thing was changed alone.** Starting from the setting of the two tests before (random
  birth, following at 1, the usual rate), taking the moves away was followed by the loss of helping, and cutting
  the fuel mutations to a tenth was not: the runs' fuel over steps 500,001 to 1,000,000 was then above the bar for
  lost in 19 and 20 of 20 runs, and its mean was not lower than at the usual rate. "Moves matter for helping
  there, and a tenfold cut of the supply did not bring it to the bar for lost in that time" is the registered
  wording, and it holds.
- **The outcome went further than HOLDS asks, in a direction the registration did not foresee.** HOLDS is a rule
  with a tolerance on one side; it would also have been met by fuel 0.04 lower. Here fuel was 0.15 to 0.17
  higher. The registered report of the change within the runs gives +0.173 and +0.154, and the registered counts
  give helping kept in 19 and 18 of 20 runs. Neither is a registered test: for the change within the runs the
  registration tested a fall only, and a test of "higher than at the usual rate" between the two settings was not
  registered; that one is in the look after the verdict and labelled as such.
- **Not shown: that moving makes fuel pay those who bring it, or a second route to helping.** The registration
  named other readings that fit MOVES, and they still stand: moves may weaken the selection against fuel, change
  the part of chance, or change who competes with whom. Tests 5 and 6 outside the verdict held alongside MOVES, as
  the registration said they could: among predators of the same step, more own fuel went with a lower balance of
  energy and fewer births less deaths.
- **Not shown: how the two changes work together.** No moves with a tenth of the fuel mutations was not run.
- **Not shown: a level, or anything where following can evolve.** Following is held fixed by hand, and a tenth is
  one factor.

One reading in the registration is not supported by the outcome in the form the forecast gave it: that the level
with random birth is what the usual supply of new fuel holds against a loss from fuel that stays as it is, so that
a tenth of the supply holds about a tenth of the fuel. With a random fire fuel did fall about that much. With
random birth it stood higher. That does not show that the supply plays no part: among the readings that fit
MOVES the registration named a selection against fuel weak enough for a tenth of the supply to hold it. The rough
account in the look after the verdict finds a weaker pull down on fuel with a tenth of the fuel mutations; it
compares two rates of mutation with moves in both, so it does not say that moves are what weakens it, or why.
What holds the level is not resolved.

## Tests outside the verdict (registered, no effect on the verdict)

| Test | Outcome | Figures |
| --- | --- | --- |
| 1. With a tenth of the fuel mutations the three checks of the test before hold | **not held** | tested setting kept in 20 and 19 of 20 runs (held); random fire lost in 20 and 20 (held); random birth lost in 1 and 0 (18 needed: not held) |
| 2. With random birth and a tenth, a fall of fuel is shown | **not held** | change from rows 21 to 40 to the second half +0.173 and +0.154 (a rise); p of a fall above 0.99 from each start |
| 3. In the tested setting with a tenth, a fall of fuel is shown | **not held** | change +0.041 and -0.006; p of a fall above 0.99 from each start |
| 4. With random birth and a tenth from the start helping is lost | **not held** | lost in 0 and 2 of 20 runs; kept in 20 and 18 |
| 5. With random birth more own fuel goes with a lower balance of energy | **held** | slope of food and warmth less the fuel's cost, in fuel's costs: -0.147 (rare), -0.115 (between), -0.058 (common) |
| 6. With random birth more own fuel goes with fewer births less deaths | **held** | slope per 1,000 steps: -0.414 (rare), -0.264 (between), -0.121 (common) |

Test 1 bears on the test with following held fixed: its third check asks that helping is lost with newborns in a
random camp, and with a tenth of the fuel mutations it was lost in 1 and 0 of 20 runs and kept in 19 and 18. This
is an observation at another setting and another length of run, not a re-grading of that test.

Tests 5 and 6 compare predators of the same step, not one predator with more and with less fuel.

## Reported measures (registered, not part of the verdict)

**Fuel over the four windows**, with the runs in which helping was kept, lost and in between (of 20; no run died
out). "From" is the start: nobody helping or everybody helping.

| Setting | From | Rows 21 to 40: fuel | kept / lost / between | Third fifth: fuel | kept / lost / between | Second half: fuel | kept / lost / between | Last fifth: fuel | kept / lost / between |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0. Tested setting | nobody | 0.493 | 19 / 1 / 0 | 0.547 | 20 / 0 / 0 | 0.547 | 20 / 0 / 0 | 0.547 | 20 / 0 / 0 |
| 0. Tested setting | everybody | 0.544 | 20 / 0 / 0 | 0.543 | 20 / 0 / 0 | 0.546 | 20 / 0 / 0 | 0.546 | 20 / 0 / 0 |
| 1. Random fire | nobody | 0.060 | 0 / 20 / 0 | 0.060 | 0 / 20 / 0 | 0.059 | 0 / 20 / 0 | 0.059 | 0 / 20 / 0 |
| 1. Random fire | everybody | 0.065 | 0 / 20 / 0 | 0.061 | 0 / 20 / 0 | 0.061 | 0 / 20 / 0 | 0.062 | 0 / 20 / 0 |
| 2. Random birth | nobody | 0.277 | 11 / 2 / 7 | 0.287 | 13 / 2 / 5 | 0.274 | 12 / 0 / 8 | 0.278 | 11 / 0 / 9 |
| 2. Random birth | everybody | 0.267 | 11 / 4 / 5 | 0.284 | 13 / 2 / 5 | 0.285 | 14 / 0 / 6 | 0.301 | 12 / 2 / 6 |
| 3. Random birth, a tenth from step 200,001 | nobody | 0.266 | 12 / 3 / 5 | 0.398 | 16 / 0 / 4 | 0.439 | 19 / 1 / 0 | 0.449 | 18 / 1 / 1 |
| 3. Random birth, a tenth from step 200,001 | everybody | 0.281 | 12 / 3 / 5 | 0.436 | 17 / 1 / 2 | 0.435 | 18 / 0 / 2 | 0.440 | 18 / 0 / 2 |
| 4. Tested setting, a tenth from step 200,001 | nobody | 0.516 | 20 / 0 / 0 | 0.559 | 20 / 0 / 0 | 0.557 | 20 / 0 / 0 | 0.556 | 20 / 0 / 0 |
| 4. Tested setting, a tenth from step 200,001 | everybody | 0.541 | 20 / 0 / 0 | 0.532 | 19 / 1 / 0 | 0.535 | 19 / 1 / 0 | 0.536 | 19 / 1 / 0 |
| 5. Random fire, a tenth from step 200,001 | nobody | 0.059 | 0 / 20 / 0 | 0.008 | 0 / 20 / 0 | 0.008 | 0 / 20 / 0 | 0.008 | 0 / 20 / 0 |
| 5. Random fire, a tenth from step 200,001 | everybody | 0.061 | 0 / 20 / 0 | 0.007 | 0 / 20 / 0 | 0.008 | 0 / 20 / 0 | 0.007 | 0 / 20 / 0 |
| 6. No moves, random birth | nobody | 0.040 | 0 / 20 / 0 | 0.042 | 0 / 20 / 0 | 0.042 | 0 / 20 / 0 | 0.042 | 0 / 20 / 0 |
| 6. No moves, random birth | everybody | 0.042 | 0 / 20 / 0 | 0.040 | 0 / 20 / 0 | 0.041 | 0 / 20 / 0 | 0.041 | 0 / 20 / 0 |
| 7. No moves | nobody | 0.518 | 20 / 0 / 0 | 0.514 | 20 / 0 / 0 | 0.517 | 20 / 0 / 0 | 0.521 | 20 / 0 / 0 |
| 7. No moves | everybody | 0.517 | 20 / 0 / 0 | 0.518 | 20 / 0 / 0 | 0.517 | 20 / 0 / 0 | 0.519 | 20 / 0 / 0 |
| 8. Random birth, a tenth from the start | nobody | 0.228 | 9 / 7 / 4 | 0.427 | 17 / 0 / 3 | 0.450 | 20 / 0 / 0 | 0.487 | 20 / 0 / 0 |
| 8. Random birth, a tenth from the start | everybody | 0.359 | 15 / 2 / 3 | 0.416 | 17 / 2 / 1 | 0.427 | 18 / 2 / 0 | 0.416 | 14 / 0 / 6 |

**Fifth by fifth** (a fifth is 200,000 steps; in settings 3, 4 and 5 the change comes at the end of the first):

| Setting | From | Measure | Rows 1 to 40 | 41 to 80 | 81 to 120 | 121 to 160 | 161 to 200 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 0. Tested setting | nobody | mean fuel | 0.368 | 0.544 | 0.547 | 0.547 | 0.547 |
| | | runs kept / lost / in between | 16 / 1 / 3 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 |
| 0. Tested setting | everybody | mean fuel | 0.532 | 0.548 | 0.543 | 0.548 | 0.546 |
| | | runs kept / lost / in between | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 |
| 1. Random fire | nobody | mean fuel | 0.058 | 0.062 | 0.060 | 0.059 | 0.059 |
| | | runs kept / lost / in between | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 |
| 1. Random fire | everybody | mean fuel | 0.081 | 0.062 | 0.061 | 0.060 | 0.062 |
| | | runs kept / lost / in between | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 |
| 2. Random birth | nobody | mean fuel | 0.221 | 0.291 | 0.287 | 0.260 | 0.278 |
| | | runs kept / lost / in between | 6 / 3 / 11 | 11 / 1 / 8 | 13 / 2 / 5 | 8 / 2 / 10 | 11 / 0 / 9 |
| 2. Random birth | everybody | mean fuel | 0.271 | 0.249 | 0.284 | 0.264 | 0.301 |
| | | runs kept / lost / in between | 11 / 1 / 8 | 8 / 2 / 10 | 13 / 2 / 5 | 11 / 1 / 8 | 12 / 2 / 6 |
| 3. Random birth, a tenth from step 200,001 | nobody | mean fuel | 0.228 | 0.302 | 0.398 | 0.446 | 0.449 |
| | | runs kept / lost / in between | 8 / 3 / 9 | 11 / 4 / 5 | 16 / 0 / 4 | 18 / 1 / 1 | 18 / 1 / 1 |
| 3. Random birth, a tenth from step 200,001 | everybody | mean fuel | 0.280 | 0.342 | 0.436 | 0.432 | 0.440 |
| | | runs kept / lost / in between | 12 / 1 / 7 | 15 / 3 / 2 | 17 / 1 / 2 | 17 / 2 / 1 | 18 / 0 / 2 |
| 4. Tested setting, a tenth from step 200,001 | nobody | mean fuel | 0.388 | 0.557 | 0.559 | 0.558 | 0.556 |
| | | runs kept / lost / in between | 18 / 0 / 2 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 |
| 4. Tested setting, a tenth from step 200,001 | everybody | mean fuel | 0.528 | 0.549 | 0.532 | 0.536 | 0.536 |
| | | runs kept / lost / in between | 20 / 0 / 0 | 20 / 0 / 0 | 19 / 1 / 0 | 19 / 1 / 0 | 19 / 1 / 0 |
| 5. Random fire, a tenth from step 200,001 | nobody | mean fuel | 0.060 | 0.010 | 0.008 | 0.009 | 0.008 |
| | | runs kept / lost / in between | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 |
| 5. Random fire, a tenth from step 200,001 | everybody | mean fuel | 0.076 | 0.010 | 0.007 | 0.008 | 0.007 |
| | | runs kept / lost / in between | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 |
| 6. No moves, random birth | nobody | mean fuel | 0.040 | 0.042 | 0.042 | 0.041 | 0.042 |
| | | runs kept / lost / in between | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 |
| 6. No moves, random birth | everybody | mean fuel | 0.054 | 0.041 | 0.040 | 0.040 | 0.041 |
| | | runs kept / lost / in between | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 | 0 / 20 / 0 |
| 7. No moves | nobody | mean fuel | 0.497 | 0.517 | 0.514 | 0.514 | 0.521 |
| | | runs kept / lost / in between | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 |
| 7. No moves | everybody | mean fuel | 0.519 | 0.522 | 0.518 | 0.515 | 0.519 |
| | | runs kept / lost / in between | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 |
| 8. Random birth, a tenth from the start | nobody | mean fuel | 0.162 | 0.356 | 0.427 | 0.433 | 0.487 |
| | | runs kept / lost / in between | 2 / 10 / 8 | 14 / 2 / 4 | 17 / 0 / 3 | 17 / 2 / 1 | 20 / 0 / 0 |
| 8. Random birth, a tenth from the start | everybody | mean fuel | 0.320 | 0.445 | 0.416 | 0.445 | 0.416 |
| | | runs kept / lost / in between | 14 / 3 / 3 | 17 / 1 / 2 | 17 / 2 / 1 | 17 / 2 / 1 | 14 / 0 / 6 |

**Change from rows 21 to 40 to the second half** (the same runs; Wilcoxon signed-rank test on the differences per
run, one-sided each way; a change is shown with p below 0.01 and a mean change of at least 0.05):

| Setting | From | Rows 21 to 40 | Second half | Change | p of a fall | p of a rise | Shown |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0. Tested setting | nobody | 0.493 | 0.547 | +0.053 | 0.98 | 0.017 | neither |
| 0. Tested setting | everybody | 0.544 | 0.546 | +0.002 | 0.72 | 0.29 | neither |
| 1. Random fire | nobody | 0.060 | 0.059 | -0.001 | 0.64 | 0.38 | neither |
| 1. Random fire | everybody | 0.065 | 0.061 | -0.003 | 0.099 | 0.91 | neither |
| 2. Random birth | nobody | 0.277 | 0.274 | -0.003 | 0.36 | 0.65 | neither |
| 2. Random birth | everybody | 0.267 | 0.285 | +0.018 | 0.69 | 0.32 | neither |
| 3. Random birth, a tenth from step 200,001 | nobody | 0.266 | 0.439 | +0.173 | 1 | 5.6e-05 | a rise |
| 3. Random birth, a tenth from step 200,001 | everybody | 0.281 | 0.435 | +0.154 | 1 | 0.00024 | a rise |
| 4. Tested setting, a tenth from step 200,001 | nobody | 0.516 | 0.557 | +0.041 | 1 | 0.00024 | neither |
| 4. Tested setting, a tenth from step 200,001 | everybody | 0.541 | 0.535 | -0.006 | 1 | 0.00091 | neither |
| 5. Random fire, a tenth from step 200,001 | nobody | 0.059 | 0.008 | -0.051 | 4.8e-05 | 1 | a fall |
| 5. Random fire, a tenth from step 200,001 | everybody | 0.061 | 0.008 | -0.054 | 4.8e-05 | 1 | a fall |
| 6. No moves, random birth | nobody | 0.040 | 0.042 | +0.002 | 0.9 | 0.11 | neither |
| 6. No moves, random birth | everybody | 0.042 | 0.041 | -0.002 | 0.13 | 0.88 | neither |
| 7. No moves | nobody | 0.518 | 0.517 | -0.001 | 0.33 | 0.68 | neither |
| 7. No moves | everybody | 0.517 | 0.517 | -0.001 | 0.29 | 0.72 | neither |
| 8. Random birth, a tenth from the start | nobody | 0.228 | 0.450 | +0.222 | 1 | 0.00016 | a rise |
| 8. Random birth, a tenth from the start | everybody | 0.359 | 0.427 | +0.068 | 0.92 | 0.081 | neither |

**Change from the third fifth to the last fifth** (as above):

| Setting | From | Third fifth | Last fifth | Change | p of a fall | p of a rise | Shown |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0. Tested setting | nobody | 0.547 | 0.547 | +0.000 | 0.52 | 0.49 | neither |
| 0. Tested setting | everybody | 0.543 | 0.546 | +0.003 | 0.92 | 0.081 | neither |
| 1. Random fire | nobody | 0.060 | 0.059 | -0.000 | 0.49 | 0.52 | neither |
| 1. Random fire | everybody | 0.061 | 0.062 | +0.001 | 0.61 | 0.4 | neither |
| 2. Random birth | nobody | 0.287 | 0.278 | -0.009 | 0.42 | 0.6 | neither |
| 2. Random birth | everybody | 0.284 | 0.301 | +0.017 | 0.76 | 0.26 | neither |
| 3. Random birth, a tenth from step 200,001 | nobody | 0.398 | 0.449 | +0.050 | 0.95 | 0.056 | neither |
| 3. Random birth, a tenth from step 200,001 | everybody | 0.436 | 0.440 | +0.004 | 0.55 | 0.46 | neither |
| 4. Tested setting, a tenth from step 200,001 | nobody | 0.559 | 0.556 | -0.003 | 0.03 | 0.97 | neither |
| 4. Tested setting, a tenth from step 200,001 | everybody | 0.532 | 0.536 | +0.003 | 0.89 | 0.12 | neither |
| 5. Random fire, a tenth from step 200,001 | nobody | 0.008 | 0.008 | -0.001 | 0.65 | 0.36 | neither |
| 5. Random fire, a tenth from step 200,001 | everybody | 0.007 | 0.007 | +0.000 | 0.81 | 0.2 | neither |
| 6. No moves, random birth | nobody | 0.042 | 0.042 | +0.001 | 0.67 | 0.35 | neither |
| 6. No moves, random birth | everybody | 0.040 | 0.041 | +0.001 | 0.65 | 0.36 | neither |
| 7. No moves | nobody | 0.514 | 0.521 | +0.007 | 0.97 | 0.035 | neither |
| 7. No moves | everybody | 0.518 | 0.519 | +0.001 | 0.55 | 0.46 | neither |
| 8. Random birth, a tenth from the start | nobody | 0.427 | 0.487 | +0.060 | 0.98 | 0.017 | neither |
| 8. Random birth, a tenth from the start | everybody | 0.416 | 0.416 | -0.000 | 0.42 | 0.6 | neither |

**The five comparisons of fuel between settings** (second half; one-sided Mann-Whitney test in the direction
named; shown with p below 0.01 and means at least 0.10 apart). "Apart" is the higher less the lower as named, so a
minus sign means the direction named was not the one found:

| Comparison (second half) | From | Setting named as the lower | Setting named as the higher | Apart | p | Shown |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| fuel higher with random birth than with a random fire | nobody | 0.059 | 0.274 | +0.214 | 3.4e-08 | yes |
| fuel higher with random birth than with a random fire | everybody | 0.061 | 0.285 | +0.224 | 3.4e-08 | yes |
| fuel lower with a tenth of the fuel mutations than at the usual rate, with random birth | nobody | 0.439 | 0.274 | -0.166 | 1 | no |
| fuel lower with a tenth of the fuel mutations than at the usual rate, with random birth | everybody | 0.435 | 0.285 | -0.150 | 1 | no |
| fuel lower with no moves than with moves, with random birth | nobody | 0.042 | 0.274 | +0.232 | 3.4e-08 | yes |
| fuel lower with no moves than with moves, with random birth | everybody | 0.041 | 0.285 | +0.244 | 3.4e-08 | yes |
| fuel lower with a tenth of the fuel mutations than at the usual rate, in the tested setting | nobody | 0.557 | 0.547 | -0.010 | 1 | no |
| fuel lower with a tenth of the fuel mutations than at the usual rate, in the tested setting | everybody | 0.535 | 0.546 | +0.011 | 1 | no |
| fuel higher with random birth than with a random fire, both with a tenth of the fuel mutations | nobody | 0.008 | 0.439 | +0.431 | 3.4e-08 | yes |
| fuel higher with random birth than with a random fire, both with a tenth of the fuel mutations | everybody | 0.008 | 0.435 | +0.428 | 3.4e-08 | yes |

**Births and fuel mutations** (runs of both starts together; the check on the runs compares the mutations drawn
with the number to expect per run and phase):

| Setting | Births up to step 200,000 | Fuel mutations per 1,000 births | Births after it | Fuel mutations per 1,000 births |
| --- | ---: | ---: | ---: | ---: |
| 0. Tested setting | 75,719,998 | 9.997 | 306,907,631 | 10.006 |
| 1. Random fire | 71,885,560 | 10.000 | 287,038,521 | 10.013 |
| 2. Random birth | 76,339,646 | 10.008 | 306,261,779 | 10.004 |
| 3. Random birth, a tenth from step 200,001 | 76,427,850 | 10.004 | 308,320,235 | 1.001 |
| 4. Tested setting, a tenth from step 200,001 | 75,858,753 | 10.015 | 305,901,631 | 1.000 |
| 5. Random fire, a tenth from step 200,001 | 71,879,102 | 9.994 | 278,825,781 | 1.003 |
| 6. No moves, random birth | 74,018,596 | 10.004 | 295,793,491 | 10.005 |
| 7. No moves | 73,277,199 | 9.990 | 293,581,030 | 10.004 |
| 8. Random birth, a tenth from the start | 0 | none | 384,631,693 | 0.996 |

**Measures over the second half** (means over the 20 runs):

| Setting | From | Fuel | Predators | Moves per 1,000 predator-steps | Looks turned away at a full camp, per 1,000 | Kinship of camp mates | Sorting | Share with fuel below 0.05 | Camp mates | Camps in range that would be warmer | The same, with room | Camps full |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0. Tested setting | nobody | 0.547 | 1421 | 2.15 | 1.82 | 0.0951 | 1.66 | 0.01 | 10.8 | 0.31 | 0.17 | 0.30 |
| 0. Tested setting | everybody | 0.546 | 1424 | 2.16 | 1.83 | 0.0950 | 1.65 | 0.01 | 10.8 | 0.31 | 0.17 | 0.30 |
| 1. Random fire | nobody | 0.059 | 1081 | 5.84 | 0.23 | 0.1720 | 1.20 | 0.73 | 8.0 | 0.47 | 0.45 | 0.04 |
| 1. Random fire | everybody | 0.061 | 1082 | 5.85 | 0.23 | 0.1713 | 1.17 | 0.72 | 8.0 | 0.47 | 0.45 | 0.04 |
| 2. Random birth | nobody | 0.274 | 1272 | 3.94 | 1.63 | -0.0002 | 0.39 | 0.24 | 9.5 | 0.43 | 0.30 | 0.15 |
| 2. Random birth | everybody | 0.285 | 1278 | 3.90 | 1.66 | -0.0001 | 0.40 | 0.23 | 9.6 | 0.43 | 0.30 | 0.16 |
| 3. Random birth, a tenth from step 200,001 | nobody | 0.439 | 1371 | 3.24 | 2.00 | -0.0002 | 0.62 | 0.05 | 10.1 | 0.40 | 0.25 | 0.22 |
| 3. Random birth, a tenth from step 200,001 | everybody | 0.435 | 1372 | 3.24 | 1.96 | -0.0001 | 0.54 | 0.03 | 10.1 | 0.40 | 0.25 | 0.22 |
| 4. Tested setting, a tenth from step 200,001 | nobody | 0.557 | 1434 | 1.90 | 1.58 | 0.0984 | 1.89 | 0.00 | 10.8 | 0.27 | 0.15 | 0.30 |
| 4. Tested setting, a tenth from step 200,001 | everybody | 0.535 | 1415 | 1.82 | 1.48 | 0.1185 | 1.84 | 0.05 | 10.7 | 0.25 | 0.14 | 0.29 |
| 5. Random fire, a tenth from step 200,001 | nobody | 0.008 | 1037 | 2.46 | 0.08 | 0.3676 | 1.69 | 0.95 | 7.7 | 0.20 | 0.19 | 0.03 |
| 5. Random fire, a tenth from step 200,001 | everybody | 0.008 | 1036 | 2.13 | 0.07 | 0.3883 | 1.76 | 0.96 | 7.7 | 0.17 | 0.16 | 0.03 |
| 6. No moves, random birth | nobody | 0.042 | 1121 | 0.00 | 0.00 | 0.0001 | 0.01 | 0.80 | 7.5 | 0.45 | 0.44 | 0.01 |
| 6. No moves, random birth | everybody | 0.041 | 1122 | 0.00 | 0.00 | 0.0001 | 0.00 | 0.80 | 7.5 | 0.45 | 0.44 | 0.01 |
| 7. No moves | nobody | 0.517 | 1321 | 0.00 | 0.00 | 0.4203 | 5.04 | 0.01 | 9.5 | 0.44 | 0.37 | 0.10 |
| 7. No moves | everybody | 0.517 | 1321 | 0.00 | 0.00 | 0.4207 | 5.04 | 0.01 | 9.5 | 0.44 | 0.37 | 0.10 |
| 8. Random birth, a tenth from the start | nobody | 0.450 | 1380 | 3.16 | 1.94 | -0.0002 | 0.29 | 0.03 | 10.1 | 0.39 | 0.24 | 0.22 |
| 8. Random birth, a tenth from the start | everybody | 0.427 | 1365 | 3.22 | 1.90 | -0.0002 | 0.51 | 0.05 | 10.1 | 0.39 | 0.25 | 0.21 |

Kinship of camp mates is by descent: the chance that two camp mates descend from the same predator alive 500 steps
earlier, set against that chance for any two predators. With random birth it is between -0.0002 and +0.0001 in
every setting, as the control intends. Sorting is how much more fuel the others of its camp bring together per
unit of a predator's own fuel: 0.39 and 0.40 with random birth at the usual rate, 0.62 and 0.54 with a tenth from
step 200,001, 0.29 and 0.51 with a tenth from the start, 0.00 to 0.01 without moves, against 1.65 to 1.66 in the
tested setting and 5.04 with no moves and newborns near their mother. So with random birth and moves, predators
that bring more fuel sat with others that bring more, with an average measured kinship among camp mates close to
zero; without moves that sorting was negligible. The kinship is one measure (descent over 500 steps, a mean per
setting and start); it does not rule out related pairs or every effect of kin. "Camps in range that would be
warmer": of the other camps within a predator's looking range, the share whose fire, with its own fuel added,
would be warmer than the fire of its camp, at the rows of the run.

**Slopes on own fuel, per state** (runs of both starts pooled; predators of the same step compared; sums over all
1,000,000 steps, so in settings 3, 4 and 5 the steps before and after the change are taken together; rare: mean
fuel of all predators at the start of the step at most 0.15; common: at least 0.25). Food, warmth and their sum
less the fuel's cost are in fuel's costs; births and deaths are per 1,000 steps, per unit of fuel; the spread is
the variance of fuel within a step:

| Setting | State | Share of the predator-steps | Fuel | Spread of fuel | Food | Warmth | Food and warmth less the fuel's cost | Births | Deaths | Births less deaths |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0. Tested setting | rare | 2.3% | 0.064 | 0.0372 | -0.45 | +1.30 | -0.146 | -0.501 | -0.080 | -0.421 |
| 0. Tested setting | between | 0.5% | 0.194 | 0.1023 | -0.33 | +1.30 | -0.030 | -0.295 | -0.211 | -0.084 |
| 0. Tested setting | common | 97.2% | 0.544 | 0.0274 | +0.11 | +0.90 | +0.016 | +0.007 | -0.039 | +0.047 |
| 1. Random fire | rare | 98.8% | 0.061 | 0.0201 | +0.06 | +0.53 | -0.408 | -0.277 | +0.709 | -0.986 |
| 1. Random fire | between | 0.7% | 0.175 | 0.0393 | +0.06 | +0.53 | -0.416 | -0.243 | +0.637 | -0.880 |
| 1. Random fire | common | 0.5% | 0.642 | 0.0818 | +0.10 | +0.35 | -0.544 | -0.199 | +1.012 | -1.211 |
| 2. Random birth | rare | 22.6% | 0.105 | 0.0324 | +0.19 | +0.66 | -0.147 | -0.007 | +0.407 | -0.414 |
| 2. Random birth | between | 24.1% | 0.197 | 0.0492 | +0.17 | +0.71 | -0.115 | +0.042 | +0.306 | -0.264 |
| 2. Random birth | common | 53.3% | 0.393 | 0.0509 | +0.21 | +0.73 | -0.058 | +0.126 | +0.248 | -0.121 |
| 3. Random birth, a tenth from step 200,001 | rare | 13.3% | 0.095 | 0.0178 | +0.22 | +0.67 | -0.104 | +0.064 | +0.355 | -0.292 |
| 3. Random birth, a tenth from step 200,001 | between | 11.4% | 0.198 | 0.0302 | +0.20 | +0.73 | -0.079 | +0.091 | +0.276 | -0.185 |
| 3. Random birth, a tenth from step 200,001 | common | 75.2% | 0.470 | 0.0209 | +0.26 | +0.71 | -0.028 | +0.176 | +0.235 | -0.059 |
| 4. Tested setting, a tenth from step 200,001 | rare | 3.1% | 0.044 | 0.0251 | -0.46 | +1.31 | -0.154 | -0.503 | -0.065 | -0.439 |
| 4. Tested setting, a tenth from step 200,001 | between | 0.4% | 0.201 | 0.1074 | -0.31 | +1.29 | -0.020 | -0.263 | -0.255 | -0.007 |
| 4. Tested setting, a tenth from step 200,001 | common | 96.5% | 0.553 | 0.0111 | +0.07 | +0.93 | +0.002 | -0.028 | -0.042 | +0.015 |
| 5. Random fire, a tenth from step 200,001 | rare | 99.2% | 0.020 | 0.0062 | +0.08 | +0.53 | -0.394 | -0.270 | +0.682 | -0.952 |
| 5. Random fire, a tenth from step 200,001 | between | 0.3% | 0.185 | 0.0394 | +0.06 | +0.53 | -0.415 | -0.235 | +0.716 | -0.951 |
| 5. Random fire, a tenth from step 200,001 | common | 0.4% | 0.677 | 0.0844 | +0.09 | +0.34 | -0.561 | -0.240 | +1.035 | -1.276 |
| 6. No moves, random birth | rare | 99.4% | 0.041 | 0.0138 | -0.16 | +0.53 | -0.626 | -0.581 | +0.914 | -1.495 |
| 6. No moves, random birth | between | 0.2% | 0.189 | 0.0308 | -0.20 | +0.55 | -0.647 | -0.431 | +0.866 | -1.297 |
| 6. No moves, random birth | common | 0.4% | 0.669 | 0.0720 | -0.11 | +0.37 | -0.739 | -0.470 | +1.259 | -1.729 |
| 7. No moves | rare | 0.3% | 0.069 | 0.0337 | -2.03 | +3.16 | +0.129 | -1.304 | -1.468 | +0.164 |
| 7. No moves | between | 0.2% | 0.203 | 0.0803 | -2.17 | +3.26 | +0.092 | -1.331 | -1.525 | +0.194 |
| 7. No moves | common | 99.6% | 0.518 | 0.0233 | -1.51 | +2.53 | +0.012 | -0.966 | -0.977 | +0.011 |
| 8. Random birth, a tenth from the start | rare | 13.9% | 0.085 | 0.0084 | +0.32 | +0.68 | -0.000 | +0.168 | +0.246 | -0.078 |
| 8. Random birth, a tenth from the start | between | 9.4% | 0.196 | 0.0177 | +0.25 | +0.74 | -0.013 | +0.167 | +0.209 | -0.043 |
| 8. Random birth, a tenth from the start | common | 76.7% | 0.488 | 0.0138 | +0.28 | +0.70 | -0.018 | +0.196 | +0.230 | -0.033 |

The same for each start apart, for two of the slopes (food and warmth less the fuel's cost, in fuel's costs;
births less deaths per 1,000 steps):

| Setting | From | Rare | Between | Common |
| --- | --- | ---: | ---: | ---: |
| 0. Tested setting | nobody | -0.146; -0.421 | -0.032; -0.086 | +0.021; +0.059 |
| 0. Tested setting | everybody | no slope | +0.084; +0.042 | +0.011; +0.036 |
| 1. Random fire | nobody | -0.408; -0.987 | -0.475; -0.956 | no slope |
| 1. Random fire | everybody | -0.408; -0.985 | -0.400; -0.861 | -0.544; -1.211 |
| 2. Random birth | nobody | -0.145; -0.421 | -0.113; -0.256 | -0.053; -0.111 |
| 2. Random birth | everybody | -0.149; -0.407 | -0.117; -0.271 | -0.062; -0.130 |
| 3. Random birth, a tenth from step 200,001 | nobody | -0.117; -0.307 | -0.078; -0.178 | -0.020; -0.038 |
| 3. Random birth, a tenth from step 200,001 | everybody | -0.084; -0.269 | -0.079; -0.192 | -0.034; -0.079 |
| 4. Tested setting, a tenth from step 200,001 | nobody | -0.155; -0.440 | -0.021; -0.006 | +0.010; +0.044 |
| 4. Tested setting, a tenth from step 200,001 | everybody | -0.146; -0.429 | -0.004; -0.032 | -0.004; -0.008 |
| 5. Random fire, a tenth from step 200,001 | nobody | -0.396; -0.948 | -0.589; -0.676 | no slope |
| 5. Random fire, a tenth from step 200,001 | everybody | -0.392; -0.956 | -0.402; -0.972 | -0.561; -1.276 |
| 6. No moves, random birth | nobody | -0.626; -1.492 | no slope | no slope |
| 6. No moves, random birth | everybody | -0.627; -1.499 | -0.648; -1.296 | -0.739; -1.729 |
| 7. No moves | nobody | +0.129; +0.164 | +0.092; +0.194 | +0.020; +0.023 |
| 7. No moves | everybody | no slope | no slope | +0.004; -0.001 |
| 8. Random birth, a tenth from the start | nobody | +0.011; -0.042 | +0.000; -0.020 | -0.003; +0.004 |
| 8. Random birth, a tenth from the start | everybody | -0.014; -0.124 | -0.029; -0.070 | -0.031; -0.066 |

With random birth and moves, more own fuel went with more food and more warmth, and the two together fell short of
the fuel's cost: by 0.06 to 0.15 of that cost at the usual rate, by 0.03 to 0.10 in setting 3, and by 0.00 to 0.02
in setting 8 (with a tenth from the start; from nobody helping alone +0.011, 0.000 and -0.003). The slope of
births less deaths was below zero in every state of the pooled runs in all three settings, and nearer to zero with
a tenth. The spread of fuel within a step was smaller with a tenth (0.008 to 0.018 in setting 8 against 0.032 to
0.051 at the usual rate). Without moves and with random birth, more own fuel went with less food and a balance
0.63 to 0.74 of the fuel's cost lower. These compare predators of the same step; they are not a measured cost of
helping and no test of a cause.

**Warmer against colder camps, per state** (runs of both starts pooled, all steps; a camp is "warmer" in a step if
its warmth is above the mean warmth that predators get in that step; energy per predator-step; the balance is the
food to expect less the upkeep, plus warmth, less the fuel's cost):

| Setting | State | Camps | Share of the state's predator-steps | Members per camp | Hunters on a predator's ground | Guests | Food to expect | Warmth | Fuel trait | Balance | Births per 1,000 | Deaths per 1,000 | Moved in, net, per camp per 1,000 steps |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0. Tested setting | rare | colder | 67% | 6.3 | 8.6 | 17% | 0.147 | 0.0010 | 0.016 | -0.0022 | 8.13 | 8.47 | -9.5 |
|  |  | warmer | 33% | 12.1 | 9.0 | 35% | 0.141 | 0.0130 | 0.161 | +0.0025 | 8.40 | 7.69 | +37.4 |
| 0. Tested setting | between | colder | 56% | 6.4 | 9.1 | 25% | 0.140 | 0.0057 | 0.096 | -0.0056 | 7.50 | 8.57 | -11.6 |
|  |  | warmer | 44% | 12.8 | 9.6 | 36% | 0.134 | 0.0263 | 0.318 | +0.0061 | 8.20 | 6.82 | +29.3 |
| 0. Tested setting | common | colder | 31% | 6.2 | 10.0 | 19% | 0.123 | 0.0258 | 0.499 | -0.0068 | 6.30 | 7.91 | -17.2 |
|  |  | warmer | 69% | 13.3 | 10.9 | 28% | 0.115 | 0.0442 | 0.564 | +0.0025 | 6.96 | 6.23 | +16.5 |
| 1. Random fire | rare | colder | 62% | 7.5 | 8.7 | 40% | 0.147 | 0.0016 | 0.060 | -0.0022 | 8.29 | 8.40 | -35.5 |
|  |  | warmer | 38% | 7.5 | 8.7 | 40% | 0.147 | 0.0062 | 0.063 | +0.0021 | 8.29 | 8.12 | +57.5 |
| 1. Random fire | between | colder | 55% | 8.0 | 9.0 | 42% | 0.142 | 0.0067 | 0.175 | -0.0039 | 7.99 | 8.20 | -44.3 |
|  |  | warmer | 45% | 8.0 | 9.0 | 42% | 0.141 | 0.0143 | 0.175 | +0.0037 | 8.01 | 7.73 | +54.5 |
| 1. Random fire | common | colder | 37% | 9.1 | 10.1 | 36% | 0.126 | 0.0235 | 0.531 | -0.0069 | 7.17 | 7.55 | -54.4 |
|  |  | warmer | 63% | 9.6 | 10.5 | 27% | 0.122 | 0.0401 | 0.708 | +0.0030 | 6.96 | 6.70 | +33.9 |
| 2. Random birth | rare | colder | 56% | 6.5 | 8.7 | 30% | 0.144 | 0.0035 | 0.068 | -0.0030 | 7.79 | 8.22 | -18.1 |
|  |  | warmer | 44% | 11.7 | 8.8 | 44% | 0.143 | 0.0118 | 0.153 | +0.0025 | 8.37 | 7.83 | +41.2 |
| 2. Random birth | between | colder | 52% | 6.6 | 9.1 | 29% | 0.139 | 0.0078 | 0.153 | -0.0048 | 7.40 | 8.15 | -17.8 |
|  |  | warmer | 48% | 12.4 | 9.2 | 44% | 0.137 | 0.0198 | 0.245 | +0.0040 | 8.20 | 7.39 | +36.0 |
| 2. Random birth | common | colder | 45% | 6.9 | 9.9 | 26% | 0.128 | 0.0182 | 0.346 | -0.0085 | 6.60 | 7.99 | -18.0 |
|  |  | warmer | 55% | 13.0 | 10.1 | 41% | 0.126 | 0.0358 | 0.432 | +0.0060 | 7.70 | 6.58 | +27.3 |
| 3. Random birth, a tenth from step 200,001 | rare | colder | 54% | 6.3 | 8.6 | 29% | 0.145 | 0.0034 | 0.069 | -0.0020 | 7.87 | 8.13 | -17.5 |
|  |  | warmer | 46% | 12.0 | 8.8 | 44% | 0.143 | 0.0098 | 0.125 | +0.0011 | 8.32 | 8.02 | +39.0 |
| 3. Random birth, a tenth from step 200,001 | between | colder | 49% | 6.4 | 9.0 | 28% | 0.140 | 0.0083 | 0.168 | -0.0040 | 7.43 | 8.06 | -17.7 |
|  |  | warmer | 51% | 12.5 | 9.2 | 44% | 0.137 | 0.0186 | 0.228 | +0.0028 | 8.13 | 7.52 | +33.9 |
| 3. Random birth, a tenth from step 200,001 | common | colder | 39% | 6.8 | 10.1 | 23% | 0.123 | 0.0226 | 0.441 | -0.0093 | 6.32 | 7.85 | -19.2 |
|  |  | warmer | 61% | 13.2 | 10.4 | 38% | 0.121 | 0.0404 | 0.488 | +0.0053 | 7.40 | 6.42 | +23.7 |
| 4. Tested setting, a tenth from step 200,001 | rare | colder | 75% | 6.5 | 8.5 | 11% | 0.148 | 0.0006 | 0.010 | -0.0015 | 8.23 | 8.44 | -7.0 |
|  |  | warmer | 25% | 12.1 | 9.0 | 35% | 0.142 | 0.0118 | 0.146 | +0.0020 | 8.40 | 7.78 | +38.7 |
| 4. Tested setting, a tenth from step 200,001 | between | colder | 56% | 6.4 | 9.1 | 26% | 0.139 | 0.0061 | 0.101 | -0.0060 | 7.47 | 8.59 | -11.6 |
|  |  | warmer | 44% | 12.8 | 9.6 | 36% | 0.133 | 0.0271 | 0.327 | +0.0062 | 8.20 | 6.77 | +29.0 |
| 4. Tested setting, a tenth from step 200,001 | common | colder | 29% | 6.0 | 9.9 | 18% | 0.124 | 0.0265 | 0.531 | -0.0057 | 6.32 | 7.85 | -17.8 |
|  |  | warmer | 71% | 13.3 | 11.0 | 27% | 0.114 | 0.0444 | 0.562 | +0.0017 | 6.86 | 6.25 | +15.7 |
| 5. Random fire, a tenth from step 200,001 | rare | colder | 77% | 7.2 | 8.5 | 21% | 0.149 | 0.0004 | 0.016 | -0.0011 | 8.39 | 8.42 | -17.8 |
|  |  | warmer | 23% | 7.4 | 8.6 | 32% | 0.148 | 0.0034 | 0.031 | +0.0010 | 8.37 | 8.27 | +60.2 |
| 5. Random fire, a tenth from step 200,001 | between | colder | 55% | 8.0 | 9.1 | 42% | 0.141 | 0.0072 | 0.184 | -0.0042 | 7.95 | 8.17 | -44.7 |
|  |  | warmer | 45% | 8.0 | 9.1 | 42% | 0.141 | 0.0150 | 0.185 | +0.0036 | 8.00 | 7.71 | +54.6 |
| 5. Random fire, a tenth from step 200,001 | common | colder | 35% | 9.2 | 10.1 | 35% | 0.125 | 0.0249 | 0.564 | -0.0070 | 7.11 | 7.48 | -55.3 |
|  |  | warmer | 65% | 9.7 | 10.6 | 26% | 0.121 | 0.0412 | 0.739 | +0.0028 | 6.89 | 6.66 | +31.9 |
| 6. No moves, random birth | rare | colder | 64% | 7.4 | 8.0 | 0% | 0.151 | 0.0009 | 0.018 | +0.0016 | 8.55 | 8.17 | +0.0 |
|  |  | warmer | 36% | 8.7 | 9.3 | 0% | 0.142 | 0.0048 | 0.084 | -0.0045 | 7.70 | 8.38 | +0.0 |
| 6. No moves, random birth | between | colder | 54% | 7.2 | 7.8 | 0% | 0.150 | 0.0076 | 0.157 | +0.0053 | 8.68 | 7.66 | +0.0 |
|  |  | warmer | 46% | 10.0 | 10.4 | 0% | 0.130 | 0.0148 | 0.227 | -0.0076 | 6.93 | 8.14 | +0.0 |
| 6. No moves, random birth | common | colder | 34% | 7.8 | 8.6 | 0% | 0.136 | 0.0244 | 0.504 | +0.0047 | 8.07 | 6.97 | +0.0 |
|  |  | warmer | 66% | 10.8 | 11.1 | 0% | 0.115 | 0.0405 | 0.753 | -0.0034 | 6.37 | 6.88 | +0.0 |
| 7. No moves | rare | colder | 80% | 7.0 | 8.4 | 0% | 0.149 | 0.0005 | 0.010 | -0.0005 | 8.42 | 8.38 | +0.0 |
|  |  | warmer | 20% | 9.1 | 10.0 | 0% | 0.132 | 0.0183 | 0.298 | -0.0028 | 7.47 | 7.61 | +0.0 |
| 7. No moves | between | colder | 65% | 6.9 | 8.4 | 0% | 0.148 | 0.0030 | 0.060 | +0.0007 | 8.34 | 8.35 | +0.0 |
|  |  | warmer | 35% | 9.9 | 10.7 | 0% | 0.124 | 0.0298 | 0.467 | -0.0021 | 7.07 | 7.02 | +0.0 |
| 7. No moves | common | colder | 44% | 7.0 | 8.2 | 0% | 0.139 | 0.0234 | 0.456 | +0.0068 | 7.96 | 7.60 | +0.0 |
|  |  | warmer | 56% | 12.0 | 12.2 | 0% | 0.109 | 0.0415 | 0.566 | -0.0060 | 6.17 | 6.44 | +0.0 |
| 8. Random birth, a tenth from the start | rare | colder | 53% | 6.2 | 8.5 | 26% | 0.146 | 0.0032 | 0.067 | -0.0011 | 7.95 | 8.07 | -16.8 |
|  |  | warmer | 47% | 12.1 | 8.8 | 43% | 0.143 | 0.0084 | 0.106 | +0.0001 | 8.29 | 8.14 | +37.6 |
| 8. Random birth, a tenth from the start | between | colder | 48% | 6.2 | 9.0 | 27% | 0.140 | 0.0085 | 0.175 | -0.0034 | 7.47 | 7.99 | -17.6 |
|  |  | warmer | 52% | 12.6 | 9.3 | 43% | 0.137 | 0.0177 | 0.216 | +0.0021 | 8.09 | 7.61 | +32.6 |
| 8. Random birth, a tenth from the start | common | colder | 37% | 6.8 | 10.2 | 22% | 0.123 | 0.0237 | 0.466 | -0.0095 | 6.25 | 7.80 | -19.6 |
|  |  | warmer | 63% | 13.2 | 10.5 | 37% | 0.120 | 0.0413 | 0.502 | +0.0050 | 7.32 | 6.39 | +22.9 |

With random birth and moves the warmer camps were about twice as full as the colder ones (11.7 to 13.2 members
against 6.2 to 6.9), their members brought more fuel and had the higher balance and more births, and on balance
predators moved into them; deaths were fewer in them but for one state (helping rare in setting 8: 8.14 against
8.07 per 1,000). Without moves and with random birth the colder camps had the higher balance.
This compares camps, not predators of equal fuel, and says nothing about why.

Every measure per setting and start is in `data/judge.json` under `table`.

## A look outside the registration (after the verdict)

Made after the verdict was known, on the files of the run, with a script of mine; none of it was registered, and
none of it changes the verdict or a registered outcome.

**Is fuel with a tenth of the fuel mutations higher than at the usual rate?** Between settings the registration
tested "lower" only, and only for setting 3 against setting 2; for setting 8 it compared two means. The same test
the other way, for both (one-sided Mann-Whitney on the runs' fuel over the second half, with random birth):

| Setting against setting 2 | From | Mean | Mean of setting 2 | Difference | p | Runs above the highest run of setting 2 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 3. A tenth from step 200,001 | nobody | 0.439 | 0.274 | +0.166 | 2.6e-6 | 16 of 20 |
| 3. A tenth from step 200,001 | everybody | 0.435 | 0.285 | +0.150 | 1.9e-5 | 12 of 20 |
| 8. A tenth from the start | nobody | 0.450 | 0.274 | +0.176 | 4.3e-6 | 16 of 20 |
| 8. A tenth from the start | everybody | 0.427 | 0.285 | +0.142 | 1.0e-4 | 12 of 20 |

Between settings 3 and 8 no difference was found over the second half (two-sided p = 0.37 and 0.97).

**What the rows of the second half look like.** In the test before, fuel with random birth swung within every
run. Here, per setting and start (rows 101 to 200 of the 20 runs; a fall is a passage from a row at 0.25 or more
to a row at 0.15 or less):

| Setting | From | Rows at 0.15 or less | Rows at 0.25 or more | Rows at 0.40 or more | Runs that went both to 0.15 or less and to 0.25 or more | Falls per run | Runs without a fall |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2. Random birth | nobody | 24% | 52% | 24% | 18 of 20 | 2.60 | 3 |
| 2. Random birth | everybody | 23% | 55% | 28% | 19 of 20 | 2.70 | 1 |
| 3. Random birth, a tenth from step 200,001 | nobody | 6% | 87% | 75% | 9 of 20 | 0.35 | 13 |
| 3. Random birth, a tenth from step 200,001 | everybody | 10% | 84% | 76% | 9 of 20 | 0.45 | 13 |
| 8. Random birth, a tenth from the start | nobody | 6% | 87% | 78% | 7 of 20 | 0.30 | 15 |
| 8. Random birth, a tenth from the start | everybody | 12% | 81% | 73% | 8 of 20 | 0.40 | 13 |

In the tested setting and with no moves and newborns near their mother no row of the second half was below 0.37
at the usual rate; with a random fire and with no moves and random birth no row was above 0.19.

With a tenth of the fuel mutations, 54% (setting 3) and 59% (setting 8) of the rows stood between 0.5 and 0.6 and
none at 0.6 or more (in the tested setting 96% stood between 0.5 and 0.6); at the usual rate the rows with random
birth were spread from below 0.1 to 0.6 (8%, 27%, 21%, 18%, 22% and 4% in steps of 0.1). So with random birth and
moves, fuel with a tenth of the fuel mutations sat for most of the second half near the level of the tested
setting and fell from it now and then; at the usual rate it fell about six to seven times as often (2.6 and 2.7
falls per run against 0.35 and 0.45) and stood at 0.40 or more in a quarter of the rows. What starts a fall was
not looked at. That falls are rarer where fuel mutates less often would fit falls that start from mutants; it
would also fit other things that a lower rate changes (less variety of fuel in a camp, for one), and no setting
here tells these apart.

**The runs in which helping was lost with a tenth of the fuel mutations.** Four of the 120 runs of settings 3, 4
and 8 had a mean fuel over the second half of 0.15 or less (0.009, 0.143, 0.132 and 0.147):

- *Setting 4 (tested setting), from everybody helping, run 4.* Fuel stood near 0.5 until step 250,000, fell to
  0.13 over steps 350,001 to 400,000 and stood at 0.00 to 0.02 from then to the end, 600,000 steps.
- *Setting 3, from nobody helping, run 0.* Fuel stood at 0.07 to 0.17 up to step 350,000, rose to 0.39 (steps
  400,001 to 450,000), fell back to 0.06 and rose again over the last 250,000 steps (0.37 over the last 50,000).
- *Setting 8, from everybody helping, runs 10 and 17.* Fuel stood at 0.46 to 0.54 (run 10) and at 0.25 to 0.52
  (run 17), fell below 0.1 at about step 500,000 and step 450,000, and then stood between 0.03 and 0.27 to the
  end.

So with a tenth of the fuel mutations these four runs stayed low for hundreds of thousands of steps; three of the
four stood above 0.15 again over the last 50,000 steps (0.37, 0.20 and 0.20). They are the runs picked for being
low, so they show that long low periods occur, not how long a low period lasts as a rule. A count of kept runs
over a window of 500,000 steps depends on how often a fall starts in it, and shares over longer runs could
differ.

**A rough account of the forecast's reasoning.** The forecast took the level with random birth as a balance: new
fuel from mutations against a loss per unit of fuel, with that loss unchanged when mutations are rarer. From the
registered slopes and spreads, per million predator-steps and pooled over all steps: at the usual rate the pull
down on mean fuel (per state the slope of births less deaths times the spread of fuel, weighted by the state's
share of the predator-steps and added up) was about -9.4 against an input from mutations that draw a new value of
about +8.3, so a balance is compatible with the level there. With a tenth from the start the pull down was about
-0.5 and the input about +0.3. The pull down shrank by a factor of about 18 where the mutations shrank by 10: the
spread of fuel was about a quarter to a third as large and the slope about a sixth to a quarter as steep. The
forecast had assumed the slope would stay the same. Why it did not was not tested. This is an approximate
account and no more: the slopes are pooled over steps, the input is reckoned at the mean fuel of all predators
and not of those that give birth, and the mutations by steps of 0.1 are left out. It does not show that either
setting is at a balance, and not what made the slope less steep.

## Prediction against outcome

| Forecast (PREREG.md) | Chance given | Outcome |
| --- | ---: | --- |
| Reference holds (all four parts) | 93% | held |
| Test A: lost in at least 18 of 20 runs from each start with a tenth | 72% | **no**: lost in 1 and 0 |
| Test A: the tested setting keeps helping with a tenth | 94% | yes: 20 and 19 |
| Test A: LOST | 66% | **no** |
| Test A: HOLDS | 7% | **yes** |
| Test A: UNDECIDED | 27% | no |
| Test B: lost in at least 18 of 20 runs from each start with no moves | 96% | yes: 20 and 20 |
| Test B: LOST | 93% | yes |
| Test B: HOLDS | below 1% | no |
| Test B: UNDECIDED | 6% | no |
| **BOTH** | 57% | **no** |
| **MOVES** | 6% | **yes** |
| SUPPLY | below 1% | no |
| NEITHER | below 1% | no |
| UNDECIDED | 30% | no |
| INVALID | 7% | no |
| Outside 1: the three checks hold with a tenth | 67% | **no** (random birth not lost) |
| Outside 2: with random birth and a tenth, a fall of fuel is shown | 80% | **no** (a rise) |
| Outside 3: in the tested setting with a tenth, a fall of fuel is shown | 5% | no |
| Outside 4: lost with a tenth from the start | 30% | no (kept in 20 and 18) |
| Outside 5: with random birth more own fuel goes with a lower balance of energy | 90% | yes |
| Outside 6: with random birth more own fuel goes with fewer births less deaths | 88% | yes |
| No run dies out | 95% | none died out |

**Against the proposal.** When the test was proposed it was given "a clear reading about 55%" (63% in the
registration) and, if clear, "a lead towards a design for PredPreyGrass about 5%" (3% overall). The reading is
clear by the registered rule: one of the four verdicts came out. It gives a lead inside the camp fire model (see
"Decision"), and no design for PredPreyGrass.

**What the miss says about the estimates.** The forecast was wrong where it was most sure of its reading: 80% for
the picture in which the supply of fuel mutations holds the level, 80% for a fall of fuel with a tenth of them,
and 7% for HOLDS. Test B and the two slope tests came out as forecast. What I had looked at before registering
(the slopes and the swings of the test before) fitted the supply reading and could not tell it from another; I
took a fit for support. Forecasts in these follow-ups held for settings that had been run before (test B here;
the longer runs of the test before) and have now twice missed with confidence for a setting that was new (the
first: following held fixed, in the test with newcomers that the fire does not warm). An estimate for a setting
that was never run should stay nearer to even than these were.

## What this does not show

- **That moving makes fuel pay those who bring it.** Among predators of the same step, more own fuel went with a
  lower balance of energy and fewer births less deaths in every state with random birth at the usual rate, and
  the pooled slopes with a tenth of the fuel mutations were still below zero. How fuel can stand high for most of
  a run where these slopes are below zero was not explained.
- **What about moving matters.** Test B takes all moves away, and with them everything moves do: who shares a
  camp, how full camps are, who is warmed by whom. Whether it is the choice of a warmer camp or moving as such was
  not tested.
- **How the two changes work together.** No moves with a tenth of the fuel mutations was not run.
- **What a tenth of the fuel mutations changes**: the supply of new fuel, the variety of fuel in a camp and in the
  world, and how often a fall starts come together. One factor was run; nothing is known about rates between or
  below, and neither rate is shown to be the realistic one. Both are set by hand.
- **That helping with random birth is kept, as a test result.** Kept in 19 and 18 of 20 runs (setting 3) and in 20
  and 18 (setting 8) are registered counts; the registered tests asked whether it was lost or held within a
  tolerance. That fuel is higher than at the usual rate is a look after the verdict.
- **Anything where following can evolve or is held at a rate between 0 and 1.** Following is held fixed by hand,
  at 1 or at 0. With following at 0.9 or evolving, the random-birth controls of the test with following held fixed
  stood lower (fuel 0.13 to 0.19 at the usual rate); they were not run here. In the earlier tests helping was lost
  on the own ground where predators could evolve to follow and a mover's hunt went along.
- **Anything about the level test.** Its world differs (hunting on the 49 grounds around a camp, following that
  evolves), and its control with newborns in a random camp lost helping at the usual rate. Whether that control
  would lose helping with a tenth of the fuel mutations was not tested.
- **Anything beyond 1,000,000 steps.** With a tenth of the fuel mutations a run that fell stayed low for a long
  time; over longer runs the share of the time spent low is not known.
- **Traits that travel together, timing, who is there to be counted**, as in the crowding check: the slopes
  compare predators of the same step and do not follow one predator; in settings 3, 4 and 5 they take the steps
  before and after the change together.
- **One fuel cost, one size of world, one set of rules** for prey, warmth and places, as in every follow-up.
- **No level**, and nothing about PredPreyGrass itself: the camps, the fire, the rule for moving, the ground a
  mover keeps and the rate of mutation are the model's.

## Decision

**MOVES; closed.** One attempt, as registered; the hard stop holds, and no further step follows without the user.

For the project's question this narrows the point the two tests before left open, and not in the way forecast.
The level of helping where newborns start in a random camp did not need the usual supply of fuel mutations: with
a tenth of them fuel stood higher over the window read, and helping was kept in 19 and 18 of 20 runs (registered
counts). It goes with moves: without them it was lost in every run. What holds it, and what part the remaining
mutations play, is not resolved. So in this model, with hunting on the own ground, newcomers that keep hunting at
home and every predator following warm camps, helping met the screen's bar in those windows without newborns
being placed near their mother and with near-zero measured kinship among camp mates, once fuel mutated a tenth as
often; with a tenth from the start, from nobody helping, it rose and was kept over the second half in 20 of 20
runs. That is a lead, with three limits that decide what it is worth: following is held fixed by hand, which
takes the trait that lost helping in the earlier tests away from evolution; the run does not show that fuel pays
those who bring it; and what about moving matters was not tested. No level is claimed and no design for
PredPreyGrass follows.

It also changes how the control with newborns in a random camp is to be read in this world: its outcome depended
on how often fuel mutates, and in the direction opposite to the random fire's. A control in which helping was kept
in 19 and 18 of 20 runs at one rate of mutation and in 12 and 14 at another (registered counts, not tests; lost in
1 and 0, and in none) does not by itself say that helping needs newborns near their mother, or that it does not.

## Review of the write-up

Second opinion by Codex (gpt-6.3-astra, medium effort): one full review of this file and the README summary
against the registration and two short files of the run's figures (the registered outputs, and the look after the
verdict), and one targeted re-review of the changed lines. It did not open the data.

- **Full review.** MOVES is the registered verdict; every part of the reference, of test A and of test B, the six
  tests outside the verdict, the two tables of the look and the table of prediction against outcome agree with
  the figures. One finding of the highest rank, taken: the write-up said that the level with random birth "was not
  held up by the supply of fuel mutations", which is more than the run shows. The run shows that the usual rate
  was not needed for the level over the window read and that the fall that was forecast did not come; what holds
  the level, and what part the remaining mutations play, is not resolved (reworded in the summary, the registered
  reading, the decision and the README). Five findings of the middle rank, all taken: "18 runs would have been
  LOST" named one of the three parts of LOST; the change within the runs was called a rise "by the registered
  rule", where the registration tested a fall only (now a report with its p value); near-zero measured kinship was
  written as no kinship, and negligible sorting without moves as none; the four low runs were said to have "ended"
  low, while they were picked by their mean over the second half and three stood above 0.15 again at the end; and
  the rough account left out that the states are weighted by their share of the predator-steps, that the input is
  reckoned at the mean fuel of all predators, and that it shows no balance and no cause. Five lower points, all
  taken: the README's summary of HOLDS lacked its third part; "stayed above the bar" for a count of runs; which
  comparison was registered for which setting; "held lower" for following where 0 was run; and "half-keeps",
  which has no registered meaning.
- **Targeted re-review.** Every finding resolved and no number out of step with the figures. Two further points
  of the middle rank and one lower, taken and not reviewed again: the sentence that the rough account "fits"
  moves weakening the selection against fuel (it compares two rates of mutation with moves in both, so it cannot
  say that); a closing sentence that again called helping "kept" at one rate as if it were a verdict (now the
  counts); and "without newborns starting near their mother", where a newborn can land in her camp by chance.
- **Where we diverge.** Nowhere: I agreed with every finding. The review could not check from its files the
  forecast figures of the last four rows of the prediction table and of the proposal, the slopes per start, or
  the table of warmer against colder camps; those come from the registration and from `data/judge.json` by
  script.
