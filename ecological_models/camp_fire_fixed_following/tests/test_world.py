"""The world here is that of camp_fire_warmth_at_home, run for run, and the one measure it counts besides (the trait
for following) adds up."""

import numpy as np
import pytest

from ecological_models.camp_fire_fixed_following import world as w
from ecological_models.camp_fire_fixed_following.world import (CAMP_SUMS, COLUMNS, HERE, LINE, MEASURES, SELF,
                                                                STATES, SUMS)
from ecological_models.camp_fire_screen.world import G0, OWN, PLACES, RANDOM_CAMP
from ecological_models.camp_fire_warmth_at_home import world as before

K = 1.9 * G0
SETTINGS = (                               # home, hearth, fire, birth, start fuel, mixed, evolve, follow, start move
    (HERE, HERE, OWN, OWN, 0.0, False, True, False, 0.0), (HERE, HERE, OWN, OWN, 1.0, False, True, True, 0.0),
    (SELF, HERE, OWN, OWN, 0.0, False, True, True, 0.0), (SELF, HERE, OWN, OWN, 1.0, False, True, False, 1.0),
    (SELF, HERE, RANDOM_CAMP, OWN, 1.0, False, True, False, 1.0),
    (SELF, HERE, OWN, RANDOM_CAMP, 0.0, False, True, False, 1.0), (SELF, HERE, OWN, OWN, 0.5, False, True, False, 0.9),
    (SELF, HERE, OWN, OWN, 0.5, False, True, True, 1.0), (HERE, HERE, OWN, OWN, 1.0, False, True, False, 1.0),
    (SELF, SELF, OWN, OWN, 0.5, False, True, True, 0.5), (SELF, LINE, OWN, RANDOM_CAMP, 0.5, True, False, False, 0.3))
MOVE, WITH_MOVE = SUMS.index("move"), SUMS.index("with_move")


def run(world, setting, seed=3, steps=6000, every=2000):
    home, hearth, fire, birth, start, mixed, evolve, follow, start_move = setting
    return world.simulate(seed, K, 0, 3, PLACES, PLACES, 0.0, False, fire, birth, start, mixed, evolve, follow, home,
                          hearth, start_move, steps, every)


def named(sums):
    """The sums of all states together, by name."""
    return dict(zip(SUMS, sums.sum(axis=0)))


def test_the_names():
    assert MEASURES == (*before.MEASURES, "move") and len(MEASURES) == 14
    assert SUMS == (*before.SUMS[:-1], "move", "with_move", "moves") and len(SUMS) == 33
    assert w.MOVE == 29 and (MOVE, WITH_MOVE, SUMS.index("moves")) == (30, 31, 32)
    assert (w.FOOD, w.HUNT, w.SAVED, w.BORN_OUTSIDER) == (before.FOOD, before.HUNT, before.SAVED, before.BORN_OUTSIDER)
    assert CAMP_SUMS == before.CAMP_SUMS and COLUMNS == before.COLUMNS
    assert (HERE, SELF, LINE) == (before.HERE, before.SELF, before.LINE) and STATES == before.STATES
    assert w._warmth is before._warmth


@pytest.mark.parametrize("setting", SETTINGS)
def test_a_run_is_that_of_the_world_before(setting):
    """The rows, every sum of the world before, the sums per class of camp and the faults are the same to the last
    digit: counting the trait for following changes no run."""
    rows, sums, camp_sums, faults = run(w, setting)
    rows0, sums0, camp_sums0, faults0 = run(before, setting)
    assert np.array_equal(rows, rows0, equal_nan=True) and np.isfinite(rows[:, 1]).all()
    assert np.array_equal(sums[:, :MOVE], sums0[:, :-1]) and np.array_equal(sums[:, -1], sums0[:, -1])
    assert np.array_equal(camp_sums, camp_sums0)
    assert faults == faults0 == 0


def test_a_step_is_added_with_the_trait_for_following():
    """Two predators in one step, with fuel 0.2 and 0.8 and `move` 1 and 0: the slope of `move` on fuel is that of
    the line through the two, and it sits in the columns named for it."""
    now = np.zeros(3 + 2 * len(MEASURES))
    now[0], now[1], now[2] = 2, 0.2 + 0.8, 0.2 ** 2 + 0.8 ** 2
    now[w.MOVE], now[w.MOVE + 1] = 1.0 + 0.0, 0.2 * 1.0 + 0.8 * 0.0
    tally = np.zeros(len(SUMS))
    w._add_step(tally, now)
    s = dict(zip(SUMS, tally))
    assert s["steps"] == 2 and s["move"] == 1.0 and s["moves"] == 0
    assert s["spread"] == pytest.approx(0.18) and s["with_move"] == pytest.approx(-0.3)
    assert s["with_move"] / s["spread"] == pytest.approx((0.0 - 1.0) / (0.8 - 0.2))
    assert all(v == 0 for name, v in s.items() if name not in ("steps", "fuel", "fuel2", "spread", "move", "with_move"))


@pytest.mark.parametrize("start_move", (0.0, 1.0, 0.9, 0.3))
def test_following_held_fixed_is_counted_as_fixed(start_move):
    """Fuel evolves, following cannot: everybody has the starting value, so the sum is that value times the
    predator-steps (exactly for 0 and 1) and the trait does not go with fuel (but for rounding)."""
    rows, sums, _, _ = run(w, (SELF, HERE, OWN, OWN, 0.5, False, True, False, start_move), steps=8000)
    s = named(sums)
    assert s["steps"] > 5_000_000 and s["spread"] / s["steps"] > 1e-5          # fuel does vary
    assert s["move"] == pytest.approx(start_move * s["steps"], rel=1e-12)
    assert abs(s["with_move"]) <= 1e-9 * s["fuel"]
    assert np.allclose(rows[:, 2], start_move, rtol=0, atol=1e-12)
    if start_move in (0.0, 1.0):
        assert s["move"] == start_move * s["steps"] and (rows[:, 2] == start_move).all()
    assert (s["moves"] > 0) == (start_move > 0)


def test_following_that_evolves_is_counted_between_its_bounds():
    """Following evolves from 1: the trait falls below 1 (mutation alone sees to that), the mean of the trait over
    the predator-steps lies below the start at 1 and not far below the lowest mean of a row (a row every 1,000
    steps), and the trait can go with fuel."""
    rows, sums, _, _ = run(w, (SELF, HERE, OWN, OWN, 0.5, False, True, True, 1.0), steps=8000, every=1000)
    s = named(sums)
    mean = s["move"] / s["steps"]
    assert 0 < s["move"] < s["steps"] and rows[:, 2].min() - 0.05 <= mean <= 1.0
    assert rows[-1, 2] < 0.999 and np.isfinite(s["with_move"]) and s["with_move"] != 0
    assert abs(s["with_move"]) <= s["spread"] ** 0.5 * s["steps"] ** 0.5      # a covariance with a trait in [0, 1]


def test_the_sums_of_the_states_hold_the_trait_apart():
    """From everybody helping with a random fire helping falls through all three states; the trait, held at 0.9, is
    0.9 times the predator-steps of each state."""
    _, sums, _, _ = run(w, (HERE, HERE, RANDOM_CAMP, OWN, 1.0, False, True, False, 0.9), steps=30000, every=30000)
    assert (sums[:, 0] > 0).all()
    assert np.allclose(sums[:, MOVE], 0.9 * sums[:, 0], rtol=1e-12, atol=0)
