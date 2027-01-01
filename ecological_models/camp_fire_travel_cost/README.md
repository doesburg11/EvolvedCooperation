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

**Status (2027-01-01): NOT PASSED, closed.** With hunting on the own ground, no price on a move among the five
tested brought helping back. Up to the upkeep of 8 steps helping was lost as with free moves (fuel at most 0.15 in at
least 19 of 20 runs from each start; with no moves it stayed in 20 of 20 from each start, fuel 0.51). At the upkeep
of 16 steps it never arose from nobody helping (0 of 20 runs); from everybody helping 9 of 20 runs met the bar over
the second half and only 6 were above it at the last row, so lasting is not shown there. Up to 8 steps the price
lowered the rate of moves little (to 91 to 99% of the free rate) and the evolved trait for following stayed at 0.56
or above (0.65 with free moves); at 16 steps moves fell to 82% and 63% and the trait to 0.39. Followers that can
evolve a bar for the warmth a move must gain also missed the bars (at 16 steps: 2 and 16 of 20 runs, 18 needed).
One reading after the run, not tested: with free moves a predator moved about once in 17 lives, so the price was a
small cost averaged over a life. Higher prices were not run; the price is flat and set by hand. No port and no
further step is proposed; more needs the user. Results: [RESULTS.md](RESULTS.md); registration, with the forecast
and the Codex reviews: [PREREG.md](PREREG.md). This test gives no framework level.

**Follow-up (2027-01-01):** one measurement, approved by the user, counted what goes together with a predator's own
fuel in seven of these settings ([`../camp_fire_crowding_check`](../camp_fire_crowding_check/README.md)). Its
registered verdict stage gave no verdict (a margin of rounding in a check); an amended stage gave PASSED. With moves
to warmer camps on the own ground those with more fuel sat in fuller camps and lost more in food than they got in
warmth; without moves and with random moves food and warmth together rose with own fuel. A pattern, not shown to be
the cause.

- [`world.py`](world.py): the world of [`../camp_fire_join_limit`](../camp_fire_join_limit/world.py) with a price on
  a move and choosy followers as two settings and two more counting columns; with both off its rows equal that
  world's.
- [`run_cost.py`](run_cost.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 103 tests.
- [`data/`](data): every run, the verdict (`judge.json`) and the log.
