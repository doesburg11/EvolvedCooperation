# Camp fire, hunting closer to home

One step on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md)): do the screen's four checks still hold when predators
hunt closer to their camp? In every earlier run a predator hunted on a ground drawn among the 49 around its camp. Here
the hunting range is 3 (the reference), 2, 1 and 0 camps, at the level test's fuel cost of 1.90, with everything else
unchanged.

**Status (2026-12-31): registered, not yet run.** Registration, with the forecast and the Codex reviews:
[PREREG.md](PREREG.md).

Why it was asked: the paper note `PredPreyGrass/research_notes/camp_fire_in_predpreygrass` found that the camp fire
and PredPreyGrass differ most in how related a predator is to those it competes with for prey. This step gives no
framework level.

- [`world.py`](world.py): the screen's world with the hunting range and the looking range as two settings.
- [`run_ranges.py`](run_ranges.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`pilot.py`](pilot.py): the world without helpers at each range, seen before registering.
- [`tests/`](tests): 47 tests.
