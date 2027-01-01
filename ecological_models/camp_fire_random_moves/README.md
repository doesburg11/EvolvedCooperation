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

**Status (2026-12-31): PASSED, closed.** With hunting on the own ground, helping arose and stayed when predators
moved to camps drawn at random at least as often as they moved to warmer camps at the most (20 of 20 runs from each
start; fuel 0.44, against 0.52 with no moves and 0.006 with moves to warmer camps, where it was lost again in 20 of 20
runs). Random moves were not free: fuel fell with every step up in their rate (by 0.08 at the tested rate, short of
the registered bar of 0.10; by 0.20 at twice that rate), and at four times the tested rate helping missed the bars (2
and 3 of 20 runs). Outside the verdict, the arm in which a predator that has seen a warmer camp leaves and lands in a
camp drawn at random lost helping by the same bar as moves to warmer camps did (fuel at most 0.15 in 20 of 20 runs
from each start; mean 0.018), with more moves and a higher evolved trait for moving. So the verdict does not show that the choice of warm camps is the cause: the loss
went with predators leaving once a warmer camp is in sight, wherever they landed, a reading that no arm isolates.
The chance of a random move is set by hand and does not evolve. No port and no further step is proposed; more needs
the user. Results: [RESULTS.md](RESULTS.md); registration, with the forecast and the Codex reviews:
[PREREG.md](PREREG.md). This test gives no framework level.

**Follow-up (2027-01-01):** one more test, approved by the user, put a price in energy on a move to a warmer camp
([`../camp_fire_travel_cost`](../camp_fire_travel_cost/README.md)): not passed. No price up to the upkeep of 16 steps
brought helping back on the own ground, and up to 8 steps the price lowered the rate of moves little.

**Follow-up (2027-01-01):** one measurement, approved by the user, counted what goes together with a predator's own
fuel in seven of these settings ([`../camp_fire_crowding_check`](../camp_fire_crowding_check/README.md)). Its
registered verdict stage gave no verdict (a margin of rounding in a check); an amended stage gave PASSED. With moves
to warmer camps on the own ground those with more fuel sat in fuller camps and lost more in food than they got in
warmth; without moves and with random moves food and warmth together rose with own fuel. A pattern, not shown to be
the cause.

- [`world.py`](world.py): the world of [`../camp_fire_join_limit`](../camp_fire_join_limit/world.py) with random
  moves and landing at random as two settings and three more counting columns; with both off its rows equal that
  world's.
- [`run_moves.py`](run_moves.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 101 tests.
- [`data/`](data): every run, the verdict (`judge.json`) and the log.
