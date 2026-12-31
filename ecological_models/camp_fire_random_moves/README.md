# Camp fire, random moves between camps

One test on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md),
[`../camp_fire_hunting_range`](../camp_fire_hunting_range/README.md),
[`../camp_fire_following_check`](../camp_fire_following_check/README.md),
[`../camp_fire_join_limit`](../camp_fire_join_limit/README.md)). With hunting on the camp's own ground only, helping
stayed when nobody could move between camps and was lost when predators could move to warmer camps, at every limit on
joining a camp. Moving to a warmer camp does two things at once: a newcomer arrives, and it arrives where it is warm.
Here predators move to a camp drawn at random, at six chances per predator-step, so that newcomers arrive without
choosing. The test asks whether helping then arises and stays at a rate of random moves at least as high as the rate
of moves to warmer camps at its most. One more arm lets predators leave as for warmth and land at random. Everything
is run at the fuel cost of 1.90 with hunting on the own ground, both controls included.

**Status (2026-12-31): REGISTERED (hash `34cdd47bec2ee7db`), not run yet.** Forecast: PASSED about 50%. Registration,
with the forecast and the Codex reviews: [PREREG.md](PREREG.md). This test gives no framework level.

- [`world.py`](world.py): the world of [`../camp_fire_join_limit`](../camp_fire_join_limit/world.py) with random
  moves and landing at random as two settings and three more counting columns; with both off its rows equal that
  world's.
- [`run_moves.py`](run_moves.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 101 tests.
- [`data/`](data): every run, the verdict (`judge.json`) and the log.
