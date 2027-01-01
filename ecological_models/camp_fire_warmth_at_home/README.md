# Camp fire, warmth at home

One test on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md) and the follow-ups up to
[`../camp_fire_food_at_home`](../camp_fire_food_at_home/README.md)). With hunting on the camp's own ground, helping
stayed when nobody moved between camps and was lost when predators could move to warmer camps. When a newcomer kept
hunting on the ground it started on, fuel was higher but helping was kept in 5 and in 16 of 20 runs where 18 were
needed, and the warmth that goes with a predator's own fuel stayed low. Here a second rule is changed by hand: the
fire of a camp does not warm a predator that moved in; it is warmed by its own fuel only. Does helping then arise
and stay, in runs in which predators still move?

**Status (2027-01-01): registered, run pending.** Registration, with the tests, the forecast and the Codex reviews:
[PREREG.md](PREREG.md). One attempt, hard stop after it. This test gives no framework level.

- [`world.py`](world.py): the world of [`../camp_fire_food_at_home`](../camp_fire_food_at_home/world.py) with a
  hearth per predator (the one camp whose fire warms it); with the fire warming whoever is there its runs equal that
  world's for the same settings and seed.
- [`run_warmth.py`](run_warmth.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 224 tests.
