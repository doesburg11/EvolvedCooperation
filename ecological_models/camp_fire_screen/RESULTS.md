# Camp fire screen: results

## The registered screen (2026-12-22): NOT PASSED, line closed

**Verdict: neighbouring passing costs span a factor 1.36; 1.5 was needed** (four costs in a row, five needed). Hard stop: no retuning.

Registration: [PREREG.md](PREREG.md), code and text at `36e3976`. Run 2026-12-22, 02:52 to 03:46 UTC, 4 cores, one attempt, no interim look. 800 evolving runs and 300 with fixed types;
predators died out in none of the evolving runs. Command: `python -m ecological_models.camp_fire_screen.screen evolve`, then `fixed`, then `judge`
(Python 3.13, numpy 2.3.3, numba 0.68.1; start and end times from the run log). Raw output: `data/evolve.jsonl`, `data/fixed.jsonl`; verdict: `data/verdict.json`.

Fuel is the mean trait over the second half, both starts together (0 = no help, 1 = full; mutation alone would give about 0.5). Cost is in multiples of the warmth a helper gives itself.

| Cost | Own camp | Random fire | Random birth | r x b over c when rare | Result | Checks missed | *Own, no following* | *Random birth, no following* |
|---|---|---|---|---|---|---|---|---|
| 1.40 | 0.53 | 0.12 | 0.37 | 8.5 | fail | 3, 4 | 0.58 | 0.11 |
| 1.55 | 0.51 | 0.08 | 0.18 | 6.3 | fail | 4 | 0.57 | 0.09 |
| 1.71 | 0.50 | 0.07 | 0.10 | 4.8 | **pass** | – | 0.56 | 0.07 |
| 1.90 | 0.48 | 0.05 | 0.07 | 3.8 | **pass** | – | 0.55 | 0.05 |
| 2.10 | 0.44 | 0.04 | 0.06 | 3.1 | **pass** | – | 0.54 | 0.05 |
| 2.32 | 0.36 | 0.04 | 0.04 | 2.6 | **pass** | – | 0.52 | 0.04 |
| 2.57 | 0.15 | 0.03 | 0.03 | 2.2 | fail | 1, 2 | 0.51 | 0.03 |
| 2.85 | 0.07 | 0.03 | 0.03 | 1.8 | fail | 1, 2 | 0.49 | 0.03 |
| 3.15 | 0.04 | 0.02 | 0.02 | 1.6 | fail | 1, 2 | 0.48 | 0.02 |
| 3.49 | 0.03 | 0.02 | 0.02 | 1.4 | fail | 1, 2, 5 | 0.46 | 0.02 |

The last two columns were reported, not judged (5 seeds per start instead of 10).

**What the screen shows**

- **At costs of 1.7 to 2.3 all six checks held** (by the registered bar of 9 of 10 runs; at 2.32 one own run from full help ended at 0.21, and at 1.71 one random-birth run per start kept more than 0.15).
  Helping rose from nobody helping to 0.36 to 0.50 and stayed there from full help, with never-helpers, half-helpers and followers arising all the time. It was lost when the warmth went to a random camp and when newborns started in a
  random camp. The same prey fed 26 to 27% more predators when all helped at 0.5.
- **Below that, the random-birth control kept helping** (0.36 to 0.38 at cost 1.4, 0.17 to 0.19 at 1.55). At 1.4 random fire also kept a little too much from full help (8 of 10 runs, 9 needed).
- **Above that, helping collapsed** with fuel at 0.13 to 0.17 at cost 2.57 and at most 0.07 from 2.85 on.

**A reading of the two reported arms (not judged, not registered as a test)**

- **Without following, helping stayed at 0.46 to 0.58 at every cost, up to 3.5,** and random birth lost it everywhere (0.02 to 0.12). That range is about 2.5-fold (1.4 to 3.49, the whole range tested).
- So following warm camps, not the cost of fuel alone, goes with the collapse above 2.3. It also goes with the help that random birth keeps at low cost. This is consistent with followers mixing the camps: relatedness of camp-mates was about 0.09 where helping lasted with following,
  and helpers sorted together less (1.5 against 2.5 to 2.7 units of camp-mates' fuel per unit of own fuel).
- It does **not** rescue the verdict. Predators that cannot move to a warmer camp are an assumption that favours helpers, and the approved screen required camp-leaving to evolve.

**Weak checks.** As the registration said, check 5 missed only at the highest cost and check 6 nowhere. The verdict rests on checks 1 to 4. The measured ratio r x b over c in the evolving own arm (from nobody helping) was 0.6 to 0.9 over all costs, and 0.58 to 0.69 at the four costs that passed; relatedness by ancestry misses the sorting by following.

## Prediction against outcome

| Prediction | Chance | Outcome |
|---|---|---|
| PASSED | ~35% | no |
| At least one cost passes | ~90% | yes, four |
| Reason for a miss: random birth keeps helping at low costs, collapse before 3 | stated | as predicted |

## What it does not show

- No level of the framework: no named invaders were tested one by one against neutral markers.
- That kinship is the cause: random birth changes other things too, and following also sorts helpers.
- That it carries over to PredPreyGrass. Warmth per fuel, the 30% saving and the 14 places were set by hand, and the places were added after the first trial.
- The bars were set after a two-seed trial of the same world, with new seeds.

**Decision (registered): the line is closed. Closure confirmed by the owner on 2026-12-22.** Going on, for instance with a cost of moving or with camps that can refuse newcomers, would be a new line and needs the user.

**Review.** An independent Claude reviewer checked code and registration before the run; Codex was not available then. Codex (gpt-6.1-sol, medium) reviewed this write-up
after the run: it recomputed all six checks from the raw runs and confirmed the verdict and every table entry. Fixed after it: the range of the runs without following (about 2.5-fold, not "at least"),
one rounded range (0.17 to 0.19), the 9-of-10 counts behind "all six checks held", the scope of the 0.6 to 0.9 ratio, and the missing run command.
