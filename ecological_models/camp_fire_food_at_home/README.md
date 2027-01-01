# Camp fire, newcomers hunt at home

One test on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md) and the follow-ups up to
[`../camp_fire_crowding_check`](../camp_fire_crowding_check/README.md)). With hunting on the camp's own ground,
helping stayed when nobody moved between camps and was lost when predators could move to warmer camps. The crowding
check found that, where helping was lost, predators with more fuel sat in fuller camps and lost more in food than
they got in warmth. That was a measurement and could not show a cause. Here one rule is changed by hand: a predator
that moves to another camp keeps hunting on the ground it started on, so a move adds no hunter to the ground of the
camp joined. Does helping then arise and stay?

**Status (2027-01-01): done. NOT PASSED. Hard stop.** The reference held (without moves helping arose and stayed;
with moves to warmer camps and the hunt going along it was lost in 20 of 20 runs from each start, fuel 0.006). With
the rule changed, two of the three parts of the test held and one did not: fuel was higher (0.20 from nobody helping
and 0.44 from everybody helping) and predators moved more often, not less, but helping was kept in 5 and in 16 of 20
runs where 18 were needed from each start (lost in 13 and in 3). The registration calls this outcome "in between".

**What it shows, and what not.** The two arms differ in one rule, set by hand, so in this model that rule raised the
fuel. It did not bring helping back at the bars: with the rule changed helping was still lost in 16 of 40 runs, and
in some runs it came and went. Which of the things the rule changes raised the fuel is not shown (besides the food a
newcomer takes: the relief of the camp left, places held by predators that hunt elsewhere, how predators are spread
over the grounds, and who shares a fire against who shares prey).

**Where helping was rare** (predators of the same step compared; no test of a difference). With the rule one unit
more of own fuel went with 0.6 times the fuel's cost less food, against 2.7 where the hunt goes along and 2.0
without any moves. A food slope above the one without moves is what a rule that does more than undo what newcomers
take would give; the comparison cannot show that. The warmth that goes with own fuel stayed close to where the hunt
goes along (1.4 costs, against 3.1 without moves). Food and warmth together came to 0.79 costs, so more own fuel
still went with a lower balance of energy.

**A second arm, outside the verdict.** Where the offspring a newcomer has in the camp keep her ground as well,
helping arose and stayed in 20 of 20 runs from each start (fuel 0.58). That arm changes more (a guest's offspring
hold places in the camp without hunting there), so it is a lead, not a cause. With the fire's warmth going to a
random camp both arms met the bar for helping lost; with newborns starting in a random camp helping was kept in 1 of
80 runs, but the count of lost runs missed its bar, so the screen's four checks hold in neither arm.

No port and no further step is proposed; more needs the user. The rule is set by hand and is not proposed as
realistic. Results: [RESULTS.md](RESULTS.md); registration, with the tests, the forecast and the Codex reviews:
[PREREG.md](PREREG.md). This test gives no framework level.

- [`world.py`](world.py): the world of [`../camp_fire_crowding_check`](../camp_fire_crowding_check/world.py) with a
  hunting ground per predator; with the hunt going along with a move its runs equal that world's for the same
  settings and seed.
- [`run_home.py`](run_home.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 138 tests.
- [`data/`](data): every run (`evolve.jsonl`), the verdict and its tables (`judge.json`) and the log.

**Follow-up (2027-01-01):** [`../camp_fire_warmth_at_home`](../camp_fire_warmth_at_home/README.md) changed what this
test left as it was, the warmth a newcomer gets from the fire. Not passed: see its
[RESULTS.md](../camp_fire_warmth_at_home/RESULTS.md).
