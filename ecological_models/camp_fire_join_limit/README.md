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

**Status (2026-12-31): NOT PASSED, closed.** A tighter limit on joining worked with hunting on 9 grounds and not with
hunting on the own ground only. With 9 grounds a limit of 7 (and, reported, of 10) gave the screen's four checks,
with helping arising and staying in 20 of 20 runs each, and more fuel than the limit of 14 (0.54 against 0.36); the
limit of 14 again missed the bar there (17 and 16 of 20 runs). With the own ground only helping was lost at every
limit (fuel at most 0.022 in every run), also where 85% of the looks at a warmer camp were turned away; without
following it stayed (0.52). With 49 grounds fuel was lower without a limit than with 14 (0.32 against 0.48), as
registered, but helping still met the checks without one. The tested reading, "a full camp is what keeps followers
out, and with local hunting camps do not fill", is not confirmed as a whole. Without following, the share of the
warmer camps that the limit of 14 would close was 0.33 with 9 grounds against 0.36 with 49, a difference that missed
the registered bar of 0.10. With the own ground it was lower, 0.17, as the reading has it, but tightening the limit
did not bring helping back there. Why helping is lost on the own ground at every limit was not tested. No port and no
further step is proposed; more needs the user. Results: [RESULTS.md](RESULTS.md); registration, with the forecast and
the Codex reviews: [PREREG.md](PREREG.md). This test gives no framework level.

**Follow-up (2026-12-31):** whether the arrival of newcomers is enough for the loss on the own ground was tested with
moves to camps drawn at random ([`../camp_fire_random_moves`](../camp_fire_random_moves/README.md)): passed. Helping
arose and stayed with random moves at least as frequent as moves to warmer camps at their most; it was also lost
when a predator that had seen a warmer camp left and landed at random. Which part of the rule for leaving does it
was not isolated.

- [`world.py`](world.py): the world of [`../camp_fire_hunting_range`](../camp_fire_hunting_range/world.py) with the
  limit on joining as its own setting and six counting columns; with the limit at 14 its rows equal that world's.
- [`run_limits.py`](run_limits.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 76 tests.
- [`data/`](data): every run, the verdict (`judge.json`) and the log.
