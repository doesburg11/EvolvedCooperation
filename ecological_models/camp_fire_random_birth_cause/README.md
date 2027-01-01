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

**Status (2027-01-01): REGISTERED, not run yet.** Registration, with the tests, the forecast and the Codex review:
[PREREG.md](PREREG.md). One attempt, hard stop after it. This test gives no framework level.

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
