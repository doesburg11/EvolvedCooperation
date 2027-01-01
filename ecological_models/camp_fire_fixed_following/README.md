# Camp fire, following held fixed

One test on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md) and the follow-ups up to
[`../camp_fire_warmth_at_home`](../camp_fire_warmth_at_home/README.md)). With hunting on the camp's own ground,
helping stayed when nobody moved between camps and was lost when predators could move to warmer camps. When a
newcomer kept hunting on the ground it started on, helping was kept in 5 and 16 of 20 runs in one test and in 11 and
14 of 20 in the next, where 18 were needed from each start. In that last test one setting outside the verdict held
following fixed: every predator looked at another camp whenever it could, and the habit could not change. There
helping was kept in 19 and 20 of 20 runs while predators kept moving. That setting had no control worlds, and it
differs from evolving following in three ways at once (its level, the differences among predators, its history).
Does it repeat on new seeds, with its two control worlds?

**Status (2027-01-01): NOT PASSED, closed.** Results: [RESULTS.md](RESULTS.md). Registration, with the tests, the
forecast (PASSED about 18%) and the Codex reviews: [PREREG.md](PREREG.md). One attempt, hard stop after it. This
test gives no framework level.

- The reference held: with no moves helping arose and stayed, with moves to warmer camps it was lost, and fuel
  was lower there.
- With following held fixed at 1 and newcomers that hunt at home, helping arose and stayed in 20 of 20 runs from
  each start (fuel 0.51 and 0.55), in runs in which predators moved 2.27 and 2.15 times per 1,000 predator-steps
  (the bar, the rate of the arm with moves, was 0.48). It was lost in 20 of 20 runs from each start with a random
  fire.
- With newborns in a random camp it was lost in 3 and 2 of 20 runs only, where 18 were needed from each start
  (kept in 8 and 11, in between in 9 and 7; fuel 0.26 and 0.27). So the test is not passed: the run does not show
  that helping there needs newborns to start in or next to their mother's camp. Why it was not lost (another
  reason for helping, or a fall too slow for runs of this length) was not tested, and a look after the verdict
  does not settle it.
- Outside the verdict: with following held fixed at 1 and the hunt going along, helping was lost in 20 of 20 runs
  from each start. So with following held fixed at 1, helping met the bar with the hunt at home and not without
  it, in this model. Held fixed at 0.9, or evolving from a start at 1 or at 0, helping met the bar from everybody
  helping (20, 19 and 18 of 20 runs) and missed it from nobody helping (13, 14 and 15). None of the three
  registered readings of why (the level, the start, a trait that can change) is made.

**Follow-up (2027-01-01):** the tested setting and its two control worlds were run five times as long in
[`../camp_fire_random_birth_length`](../camp_fire_random_birth_length/README.md): with newborns in a random camp
helping was lost in no run over steps 500,001 to 1,000,000 and its level had not fallen by the bars registered there
(outcome HOLDS), so by those bars this test's miss was not a matter of runs five times too short. What holds helping
there was not tested.

Thirteen settings, 520 runs: no moves, moves, and moves with the hunt at home (following evolving from 0, as
before); the hunt at home with following held fixed at 1 (the test), at 0.9, and evolving from a start at 1, each
with the two control worlds; and following held fixed at 1 with the hunt going along.

- [`world.py`](world.py): the world of [`../camp_fire_warmth_at_home`](../camp_fire_warmth_at_home/world.py) with
  one thing more counted, the trait for following of every predator that takes a turn; its runs equal that world's
  for the same settings and seed.
- [`run_fixed.py`](run_fixed.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 83 tests.
- `data/`: the 520 runs (`evolve.jsonl`), the verdict and tables (`judge.json`) and the log (`run.log`).
