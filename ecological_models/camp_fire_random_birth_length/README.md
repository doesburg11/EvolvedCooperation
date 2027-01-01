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

**Status (2027-01-01): HOLDS, closed.** Results: [RESULTS.md](RESULTS.md). Registration, with the tests, the
forecast (HOLDS about 70%, FALLS about 3%) and the Codex review: [PREREG.md](PREREG.md). One attempt, hard stop
after it. This test gives no framework level.

- The miss of the test before came back on new seeds: over the rows that test read, helping with newborns in a
  random camp was lost in 1 and 3 of 20 runs (there 3 and 2), with fuel 0.26 and 0.27.
- Over steps 500,001 to 1,000,000 the tested setting kept helping in 20 of 20 runs from each start (fuel 0.55) and
  the random fire lost it in 20 of 20 (fuel 0.06).
- With newborns in a random camp helping was lost in no run over that second half. Fuel was above the bar for lost
  (0.15) in 20 of 20 runs from each start (0.27 and 0.26); over the last fifth of the runs it differed by -0.010
  and +0.003 from its level at the length of the test before (a fall of 0.05 would have failed); and over the
  second half it was 0.21 and 0.19 above the random fire's. So, by the
  registered bars, the miss of the test before was not a matter of runs five times too short.
- Helping there is not kept at the screen's bar either (kept in 13 and 8 of 20 runs); its level is about half
  that of the tested setting. In a look after the verdict, every run of that control reached both 0.15 or less
  and 0.25 or more during the second half (on average over the runs down to 0.06 and up to 0.50); 0.26 is a mean
  over those swings.
- What holds helping there, and what drives the swings, was not tested here. A follow-up changed two things
  about that control, one at a time ([`../camp_fire_random_birth_cause`](../camp_fire_random_birth_cause/README.md),
  2027-01-01, verdict MOVES): without moves helping was lost there, and with a tenth of the fuel mutations it was
  not lost and fuel stood higher (0.44 against 0.28). What holds the level is not resolved.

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
