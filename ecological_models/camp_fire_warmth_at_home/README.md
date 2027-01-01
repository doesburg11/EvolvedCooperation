# Camp fire, warmth at home

One test on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md) and the follow-ups up to
[`../camp_fire_food_at_home`](../camp_fire_food_at_home/README.md)). With hunting on the camp's own ground, helping
stayed when nobody moved between camps and was lost when predators could move to warmer camps. When a newcomer kept
hunting on the ground it started on, fuel was higher but helping was kept in 5 and in 16 of 20 runs where 18 were
needed, and the warmth that goes with a predator's own fuel stayed low. Here a second rule is changed by hand: the
fire of a camp does not warm a predator that moved in; it is warmed by its own fuel only. Does helping then arise
and stay, in runs in which predators still move?

**Status (2027-01-01): NOT PASSED, closed.** Results: [RESULTS.md](RESULTS.md). Registration, with the tests, the
forecast and the Codex reviews: [PREREG.md](PREREG.md). One attempt, hard stop after it. This test gives no
framework level.

- The reference held: with no moves helping arose and stayed, with moves to warmer camps it was lost, and with the
  hunt at home alone it was kept in 11 and 14 of 20 runs (18 needed from each start).
- With the rule for warmth added, helping met the bar in 0 of 20 runs from nobody helping and in 15 of 20 from
  everybody helping. From nobody helping fuel was lower than with the hunt at home alone (0.06 against 0.31), not
  higher. In no run was helping kept together with moves at the bar.
- Outside the verdict: where a newcomer's offspring in the camp are not warmed either, helping arose and stayed in
  20 of 20 runs from each start, with very little following (0.09 moves per 1,000 predator-steps, a fifth of the
  bar). With following held fixed and the hunt at home alone, helping arose and stayed in 19 and 20 of 20 runs while
  predators kept moving; the forecast had been that it would miss the bar. Neither is explained.
- So taking the fire's warmth from newcomers, in this one way, did not bring helping back at the registered bars.
  Which of the things the rule changes lowered the fuel from nobody helping is not shown.

**Follow-up (2027-01-01):** the setting with following held fixed and the hunt at home alone was run again on new
seeds with its two control worlds ([`../camp_fire_fixed_following`](../camp_fire_fixed_following/README.md)): not
passed. Helping arose and stayed again (20 of 20 runs from each start) and was lost with a random fire, but with
newborns in a random camp it was lost in 3 and 2 of 20 runs only (18 needed).

- [`world.py`](world.py): the world of [`../camp_fire_food_at_home`](../camp_fire_food_at_home/world.py) with a
  hearth per predator (the one camp whose fire warms it); with the fire warming whoever is there its runs equal that
  world's for the same settings and seed.
- [`run_warmth.py`](run_warmth.py), [`run_all.sh`](run_all.sh): the registered runs and the verdict.
- [`tests/`](tests): 224 tests.
- [`data/`](data): every run (`evolve.jsonl`), the verdict and its tables (`judge.json`) and the log.
