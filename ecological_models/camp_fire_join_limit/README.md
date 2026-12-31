# Camp fire, a limit on joining a camp

One test on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md),
[`../camp_fire_hunting_range`](../camp_fire_hunting_range/README.md),
[`../camp_fire_following_check`](../camp_fire_following_check/README.md)). With hunting close to home helping was lost
when predators could move to warmer camps and held when nobody could. One reading was left untested: a camp of 14
takes no newcomer, and with local hunting camps stay below 14, so that limit keeps nobody out. Here the limit on
joining a camp is a setting of its own, apart from the 14 places for newborns. Every arm with following is run with
four limits (none, 14, 10, 7), both controls included, at hunting ranges 3 (the reference), 1 and 0, at the fuel cost
of 1.90; one more arm, without following, measures how often a first follower would find a warmer camp closed.

**Status (2026-12-31): registered, not yet run.** Registration, with the tests, the forecast and the Codex reviews:
[PREREG.md](PREREG.md). This test gives no framework level.

- [`world.py`](world.py): the world of [`../camp_fire_hunting_range`](../camp_fire_hunting_range/world.py) with the
  limit on joining as its own setting and six counting columns; with the limit at 14 its rows equal that world's.
- [`run_limits.py`](run_limits.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 76 tests.
- [`data/`](data): every run, the verdict (`judge.json`) and the log.
