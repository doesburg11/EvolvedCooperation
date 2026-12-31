# Camp fire, hunting closer to home

One step on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md)): do the screen's four checks still hold when predators
hunt closer to their camp? In every earlier run a predator hunted on a ground drawn among the 49 around its camp. Here
the hunting range is 3 (the reference), 2, 1 and 0 camps, at the level test's fuel cost of 1.90, with everything else
unchanged.

**Status (2026-12-31): NOT PASSED, closed.** The four checks (helping arises from none, is kept from full helping, and
is lost in both controls) held at hunting ranges 3 and 2. At range 1 (9 grounds) helping did not reliably arise (11 of
20 runs, 18 needed) and was not reliably kept (17 of 20); mean fuel there was 0.29 to 0.36 against 0.47 at range 3. At
range 0 (own ground only) helping was lost. Without following (reported arms) helping stayed at every range, also at
range 0. Registered decision: no further step on the route through camps into PredPreyGrass is proposed; more needs the
user. Results: [RESULTS.md](RESULTS.md); registration, with the forecast and the Codex reviews: [PREREG.md](PREREG.md).

**Follow-up (2026-12-31):** the contrast with the arms without following was run as a registered comparison
([`../camp_fire_following_check`](../camp_fire_following_check/README.md)): passed. At ranges 1 and 0 the four checks
held when nobody could follow, and fuel was lower with following. With following, helping at range 1 arose in 18 of 20
runs in that batch (11 of 20 here) and stayed in 17 of 20 (as here). A test of a limit on joining a camp
([`../camp_fire_join_limit`](../camp_fire_join_limit/README.md)) was not passed: a tighter limit gave the four checks
at range 1 and not at range 0, where helping was lost at every limit.

Why it was asked: the paper note `PredPreyGrass/research_notes/camp_fire_in_predpreygrass` found that the camp fire
and PredPreyGrass differ most in how related a predator is to those it competes with for prey. This step gives no
framework level.

- [`world.py`](world.py): the screen's world with the hunting range and the looking range as two settings.
- [`run_ranges.py`](run_ranges.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`pilot.py`](pilot.py): the world without helpers at each range, seen before registering.
- [`tests/`](tests): 47 tests.
- [`data/`](data): the pilot, every run, the verdict (`judge.json`) and the log.
