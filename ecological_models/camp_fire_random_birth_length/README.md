# Camp fire, the random-birth control in runs five times as long

One test on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md) and the follow-ups up to
[`../camp_fire_fixed_following`](../camp_fire_fixed_following/README.md)). In the test before, with hunting on the
camp's own ground, newcomers that keep hunting at home and following held fixed at 1 for every predator, helping
arose and stayed in 20 of 20 runs from each start and was lost with a random fire. With newborns in a random camp
it was lost in 3 and 2 of 20 runs only, where 18 were needed, so that test was not passed; whether helping holds
there for another reason or falls too slowly for runs of 200,000 steps was not told apart. This test runs that
setting and its two control worlds for 1,000,000 steps, with two outcomes registered beforehand: with newborns in
a random camp helping **falls** (it is lost at the bar over the second half of the longer runs) or it **holds**
(it stays above the bar for lost, does not fall, and stays above the level with a random fire).

**Status (2027-01-01): registered, not yet run.** Registration, with the tests, the forecast (HOLDS about 70%,
FALLS about 3%) and the Codex review: [PREREG.md](PREREG.md). One attempt, hard stop after it. This test gives no
framework level.

Three settings, 120 runs of 1,000,000 steps: the tested setting of the test before and its controls with a random
fire and with random birth, from nobody helping and from everybody helping, 20 runs each, on new seeds.

- [`run_length.py`](run_length.py): the two stages (the runs; the checks on the runs on file, the tests and the
  verdict). No world of its own: it imports the world of
  [`../camp_fire_fixed_following`](../camp_fire_fixed_following/world.py) unchanged.
- [`run_all.sh`](run_all.sh): the registered run (the tests first, then both stages).
- [`tests/`](tests/): the windows, the tests and the verdict rule on made-up runs, the checks on the runs on file,
  a dry run, and that a run here is a run of the test before, only longer.

```bash
./.conda/bin/python -m pytest -q ecological_models/camp_fire_random_birth_length/tests
```
