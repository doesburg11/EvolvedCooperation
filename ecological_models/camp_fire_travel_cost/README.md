# Camp fire, a price on moving between camps

One test on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md),
[`../camp_fire_hunting_range`](../camp_fire_hunting_range/README.md),
[`../camp_fire_following_check`](../camp_fire_following_check/README.md),
[`../camp_fire_join_limit`](../camp_fire_join_limit/README.md),
[`../camp_fire_random_moves`](../camp_fire_random_moves/README.md)). With hunting on the camp's own ground only,
helping stayed when nobody could move between camps and when predators moved to camps drawn at random, and was lost
when predators could move to warmer camps. In all of those a move was free. Here a move to a warmer camp costs the
mover energy: the upkeep of 1, 2, 4, 8 or 16 steps. The test asks whether at one of these prices helping arises and
stays while predators still move as often as they did when moving was free. A second kind of follower, which can
evolve a bar for the warmth a move must gain, is run next to the screen's follower. Everything is run at the fuel
cost of 1.90 with hunting on the own ground, both controls included.

**Status (2027-01-01): REGISTERED, not yet run.** Forecast: PASSED about 17% (the bar for "predators still move" is
strict); some price brings helping back, whatever moving is left, about 78%. Registration, with the forecast and
the Codex reviews: [PREREG.md](PREREG.md). This test gives no framework level.

- [`world.py`](world.py): the world of [`../camp_fire_join_limit`](../camp_fire_join_limit/world.py) with a price on
  a move and choosy followers as two settings and two more counting columns; with both off its rows equal that
  world's.
- [`run_cost.py`](run_cost.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 103 tests.
- [`data/`](data): every run, the verdict (`judge.json`) and the log, once the run is made.
