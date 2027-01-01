# Camp fire, crowded warm camps

One measurement on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md) and the follow-ups up to
[`../camp_fire_travel_cost`](../camp_fire_travel_cost/README.md)). With hunting on the camp's own ground, helping
stayed when nobody moved between camps and when predators moved to camps drawn at random, and it was lost in every
tested world in which a predator could leave on seeing a warmer camp. None of those tests showed why. One
explanation: predators pile up in the warmer camps, and on the own ground every extra member takes food from the
others, so that a helper loses in food what it saves in warmth. This check adds no rule. It runs seven settings that
were run before and counts, for every predator in every step, what goes together with its own fuel: the food its
hunt brings, the warmth it gets, the members of its camp and who moved in and out.

**Status (2027-01-01): registered, not run yet.** Registration, with the tests, the forecast and the Codex reviews:
[PREREG.md](PREREG.md). This check gives no framework level, and it can support an explanation, not prove one.

- [`world.py`](world.py): the world of [`../camp_fire_random_moves`](../camp_fire_random_moves/world.py) with more
  counting; its rows equal that world's for the same settings and seed.
- [`run_crowding.py`](run_crowding.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 126 tests.
