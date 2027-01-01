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

**Status (2027-01-01): done. Registered verdict stage: no verdict. Amended stage: PASSED. Hard stop.** The
registered verdict stage stopped at one of its own checks of the data, over a margin of rounding (two sums of the
same numbers, added in another order, differ by 1.12 parts in a billion in one run; 1 was allowed). The verdict comes
from an amended stage ([`judge_amended.py`](judge_amended.py)) in which that margin is wider and the counts are
checked to the last digit, fixed by hash and reviewed before it ran, on the registered runs with the registered
tests and bars. The amendment was made after a limited look at the figures of that check, so this is not the verdict
of a fully blind, unamended registration.

**What it found.** With hunting on the own ground and moves to warmer camps, helping was lost in 20 of 20 runs from
each start, and in every run the registered pattern held where helping was rare: among predators of the same step,
those with more fuel sat in camps with a higher balance of predators moving in over predators moving out, with more
members and with a hunt that brought less, and they lost more in food than they got in warmth (per unit of fuel: 2.65
and 2.75 times the fuel's cost in food lost, against 1.45 and 1.36 in warmth). Without moves and with moves to camps
drawn at random helping arose and stayed (20 of 20 runs from each start), and food and warmth together rose with
own fuel (by 1.13 and 1.01 times the fuel's cost).

**What limits it** (comparisons made after the run, not registered tests). Without any moves the hunt of a predator
with more fuel also brings less (1.98 costs). Set against no moves, the warmth that goes with own fuel differs by
more (1.66 to 1.76 costs lower) than the food does (0.67 to 0.77 costs lower); what lies behind the lower warmth was
not measured. Where a predator leaves for warmth and lands at random, and with a limit of 7 on joining, helping was
lost as well, although there the food lost only about equals the warmth. With hunting on 9 grounds helping was kept
in 17 of 20 runs from each start although food and warmth together fall short of the fuel's cost where helping is
rare. So the pattern goes together with the loss of helping in the setting it was made for; it is not shown to be
the cause, and it is not a rule for when helping is lost.

No port and no further step is proposed; more needs the user. Results: [RESULTS.md](RESULTS.md); registration, with
the tests, the forecast, the amendment and the Codex reviews: [PREREG.md](PREREG.md). This check gives no framework
level.

**Follow-up (2027-01-01):** one test, approved by the user, changed the rule this check could only measure around
([`../camp_fire_food_at_home`](../camp_fire_food_at_home/README.md)): a predator that moves keeps hunting on the
ground it started on. Not passed: fuel was higher than with the hunt going along (0.20 and 0.44 against 0.006), so
in this model the rule raised the fuel, but helping was kept in 5 and in 16 of 20 runs (18 needed from each start).
Where helping was rare more own fuel still went with a lower balance of energy: the food slope was above the one
without any moves, the warmth slope close to the one with the hunt going along. Which of the things the rule
changes raised the fuel is not shown.

- [`world.py`](world.py): the world of [`../camp_fire_random_moves`](../camp_fire_random_moves/world.py) with more
  counting; its rows equal that world's for the same settings and seed.
- [`run_crowding.py`](run_crowding.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`judge_amended.py`](judge_amended.py), [`amended_hash.txt`](amended_hash.txt): the amended verdict stage, and the
  hash that fixes it and the runs on file.
- [`tests/`](tests): 145 tests.
- [`data/`](data): every run, the verdict of the amended stage (`judge_amended.json`) and the log. There is no
  `judge.json`: the registered verdict stage left only its marker.
