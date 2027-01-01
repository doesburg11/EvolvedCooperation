# Camp fire, what holds helping where newborns start in a random camp

One test on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md) and the follow-ups up to
[`../camp_fire_random_birth_length`](../camp_fire_random_birth_length/README.md)). With hunting on the camp's own
ground, newcomers that keep hunting at home and following held fixed at 1 for every predator, helping arose and
stayed where newborns start near their mother and was lost with a random fire. Where newborns start in a camp drawn
at random it was neither: fuel stood at about 0.26, half the level of the tested setting, also in runs of 1,000,000
steps, swinging within every run. What holds it there was not tested. This test makes two changes to that setting,
one each, with the outcomes registered beforehand:

- **a tenth of the fuel mutations** (from step 200,001, the length at which the two tests before found the same
  level from both starts): is helping then lost, or is it still there, less than 0.05 below its level at the usual
  rate?
- **nobody able to move** (following held fixed at 0): is helping then lost, or is it still there, less than 0.05
  below its level with moves?

Each is read against the setting itself at the usual rate, run again in the same batch, and against the same change
made to the setting in which newborns start near their mother. The two changes are made one at a time; the setting
with both is not run.

**Status (2027-01-01): MOVES, closed.** Followed by a measurement of what a fall of helping is made of in the two
random-birth settings: [`../camp_fire_fall_trace`](../camp_fire_fall_trace/README.md). Results:
[RESULTS.md](RESULTS.md). Registration, with the tests, the
forecast (lost with either change about 57%; MOVES about 6%) and the Codex review: [PREREG.md](PREREG.md). One
attempt, hard stop after it. This test gives no framework level.

- The reference came back on new seeds: over steps 500,001 to 1,000,000 the tested setting kept helping in 20 of
  20 runs from each start (fuel 0.55), the random fire lost it in 20 of 20 (0.06), and with newborns in a random
  camp fuel stood at 0.27 and 0.29, above the bar for lost in 20 of 20 runs.
- **A tenth of the fuel mutations: helping was not lost, and fuel was higher, not lower.** Lost in 1 and 0 of 20
  runs (18 needed for "lost"); fuel 0.44 and 0.44, which is 0.17 and 0.15 above the level at the usual rate. The
  registered outcome is "holds" (above the bar for lost in 19 and 20 of 20 runs; less than 0.05 below that level,
  which a rise meets; and no fall of 0.05 or more from the third to the last fifth of the runs: +0.050 and
  +0.004). Helping was kept at the screen's bar in 19 and 18 of 20 runs (a registered count, not a registered
  test). With a tenth from the start (outside the verdict) it was kept in 20 and 18 of 20 runs.
- **Nobody able to move: helping was lost** in 20 of 20 runs from each start (fuel 0.04), while with no moves and
  newborns near their mother it was kept in 20 of 20 (0.52).
- So the level with newborns in a random camp did not need the usual supply of fuel mutations, and the fall the
  forecast expected did not come; the level goes with moves to warmer camps. What holds it, and what part the
  remaining mutations play, is not resolved. With a random fire fuel did fall with the supply (0.008 against
  0.06).
- Not shown: that moving makes fuel pay those who bring it (among predators of the same step, more own fuel still
  went with fewer births less deaths); what about moving matters; how the two changes work together (the setting
  with both was not run); anything where following can evolve (it is held fixed by hand here).

Nine settings, 360 runs of 1,000,000 steps, from nobody helping and from everybody helping, 20 runs each, on new
seeds.

- [`world.py`](world.py): the world of [`../camp_fire_fixed_following`](../camp_fire_fixed_following/world.py) with
  one setting more: how often fuel mutates, and from which step. At the usual rate a run is the run of that world
  (a test checks it).
- [`run_cause.py`](run_cause.py): the two stages (the runs; the checks on the runs on file, the tests and the
  verdict).
- [`run_all.sh`](run_all.sh): the registered run (the tests first, then both stages).
- [`tests/`](tests/): the new setting of the world, the tests and the verdict rule on made-up runs, the checks on
  the runs on file, a dry run, and that a run here at the usual rate is a run of the test before.

```bash
./.conda/bin/python -m pytest -q ecological_models/camp_fire_random_birth_cause/tests
```
