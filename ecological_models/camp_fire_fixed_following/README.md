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

**Status (2027-01-01): REGISTERED, not run yet.** Registration, with the tests, the forecast (PASSED about 18%) and
the Codex reviews: [PREREG.md](PREREG.md). One attempt, hard stop after it. This test gives no framework level.

Thirteen settings, 520 runs: no moves, moves, and moves with the hunt at home (following evolving from 0, as
before); the hunt at home with following held fixed at 1 (the test), at 0.9, and evolving from a start at 1, each
with the two control worlds; and following held fixed at 1 with the hunt going along.

- [`world.py`](world.py): the world of [`../camp_fire_warmth_at_home`](../camp_fire_warmth_at_home/world.py) with
  one thing more counted, the trait for following of every predator that takes a turn; its runs equal that world's
  for the same settings and seed.
- [`run_fixed.py`](run_fixed.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 83 tests.
