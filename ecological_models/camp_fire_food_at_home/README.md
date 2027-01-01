# Camp fire, newcomers hunt at home

One test on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md) and the follow-ups up to
[`../camp_fire_crowding_check`](../camp_fire_crowding_check/README.md)). With hunting on the camp's own ground,
helping stayed when nobody moved between camps and was lost when predators could move to warmer camps. The crowding
check found that, where helping was lost, predators with more fuel sat in fuller camps and lost more in food than
they got in warmth. That was a measurement and could not show a cause. Here one rule is changed by hand: a predator
that moves to another camp keeps hunting on the ground it started on, so a move adds no hunter to the ground of the
camp joined. Does helping then arise and stay?

**Status (2027-01-01): REGISTERED, run pending.** Registration, with the tests, the forecast and the Codex reviews:
[PREREG.md](PREREG.md). This test gives no framework level.

- [`world.py`](world.py): the world of [`../camp_fire_crowding_check`](../camp_fire_crowding_check/world.py) with a
  hunting ground per predator; with the hunt going along with a move its runs equal that world's for the same
  settings and seed.
- [`run_home.py`](run_home.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 138 tests.
