# Camp fire, what following does when hunting is local

One check on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md),
[`../camp_fire_hunting_range`](../camp_fire_hunting_range/README.md)). In the hunting range step helping was lost when
predators hunt on their own ground and was unreliable on 9 grounds, while two reported arms in which nobody could move
to a warmer camp kept it. This check runs that contrast as a registered comparison: every arm with following and
without, both controls included, at hunting ranges 3 (the reference), 1 and 0, at the fuel cost of 1.90.

**Status (2026-12-31): PASSED, closed.** With hunting on 9 grounds and on the own ground only, the screen's four
checks held when nobody could follow: helping arose from none and stayed from full helping in 20 of 20 runs each, and
both controls lost it (one of them, the random fire on the own ground, in 19 of 20 runs from one start). With following, fuel was lower: 0.35 against 0.55 on 9 grounds and 0.006 against 0.51 on the own
ground. No run died out, so by the registered reading that difference is an effect of the one switch in this model.
With wide hunting (49 grounds) the drop was smaller (0.48 against 0.55). Which part of following does it, and by what
route, was not tested. Predators that cannot move to a warmer camp are an assumption that favours helpers, so this
is not a route into PredPreyGrass: it shows that the failure with hunting close to home went away when following was
switched off, not why. No port and no further step is proposed; more needs the user. Results: [RESULTS.md](RESULTS.md); registration, with the forecast and the Codex
reviews: [PREREG.md](PREREG.md). This check gives no framework level.

**Follow-up (2026-12-31):** one reading of this result, that a full camp is what keeps followers out and that camps
do not fill when hunting is local, was tested with a limit on joining a camp as a setting of its own
([`../camp_fire_join_limit`](../camp_fire_join_limit/README.md)): not passed. A tighter limit gave the four checks on
9 grounds and not on the own ground, where helping was lost at every limit. A second follow-up asked whether the
arrival of newcomers is enough for the loss on the own ground
([`../camp_fire_random_moves`](../camp_fire_random_moves/README.md)): passed. Helping arose and stayed with moves to
camps drawn at random at least as frequent as moves to warmer camps at their most; it was also lost when a predator
that had seen a warmer camp left and landed at random.

- [`run_following.py`](run_following.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict. The world
  is [`../camp_fire_hunting_range/world.py`](../camp_fire_hunting_range/world.py), unchanged.
- [`pilot.py`](pilot.py): the one arm never run before (a random fire, nobody following), seen before registering.
- [`tests/`](tests): 39 tests.
- [`data/`](data): the pilot, every run, the verdict (`judge.json`) and the log.
