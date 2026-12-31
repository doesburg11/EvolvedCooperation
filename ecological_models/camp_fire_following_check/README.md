# Camp fire, what following does when hunting is local

One check on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md),
[`../camp_fire_hunting_range`](../camp_fire_hunting_range/README.md)). In the hunting range step helping was lost when
predators hunt on their own ground and was unreliable on 9 grounds, while two reported arms in which nobody could move
to a warmer camp kept it. This check runs that contrast as a registered comparison: every arm with following and
without, both controls included, at hunting ranges 3 (the reference), 1 and 0, at the fuel cost of 1.90.

**Status (2026-12-31): REGISTERED, run pending.** Registration, with the forecast and the Codex reviews:
[PREREG.md](PREREG.md). This check gives no framework level.

- [`run_following.py`](run_following.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict. The world
  is [`../camp_fire_hunting_range/world.py`](../camp_fire_hunting_range/world.py), unchanged.
- [`pilot.py`](pilot.py): the one arm never run before (a random fire, nobody following), seen before registering.
- [`tests/`](tests): 39 tests.
- [`data/`](data): the pilot, every run, the verdict (`judge.json`) and the log.
