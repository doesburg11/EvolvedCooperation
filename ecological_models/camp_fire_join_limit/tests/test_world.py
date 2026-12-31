"""The world here is that of camp_fire_hunting_range when joining is limited by the places, and the limit on joining
does what it should."""

import numpy as np
import pytest

from ecological_models.camp_fire_hunting_range import world as ranges
from ecological_models.camp_fire_join_limit import world as w
from ecological_models.camp_fire_join_limit.world import COLUMNS
from ecological_models.camp_fire_screen.world import (CAMPS, FIELDS, G0, OWN, PLACES, RANDOM_CAMP, SAVE, SIDE, SPACE,
                                                      UPKEEP)

K = 1.9 * G0
SETTINGS = (                               # fire, birth, start fuel, mixed, evolve, follow
    (OWN, OWN, 0.0, False, True, True), (OWN, OWN, 1.0, False, True, True), (RANDOM_CAMP, OWN, 1.0, False, True, True),
    (OWN, RANDOM_CAMP, 1.0, False, True, True), (OWN, RANDOM_CAMP, 0.5, True, False, False),
    (OWN, OWN, 0.5, False, True, False))


def column(rows, name):
    return rows[:, COLUMNS.index(name)]


def test_the_columns_are_the_screens_fields_and_six_more():
    assert COLUMNS[:len(FIELDS)] == FIELDS and len(COLUMNS) == len(FIELDS) + 6 == 20
    assert COLUMNS[14:] == ("moves", "turned_away", "warmer", "open_warmer", "closed", "largest")


@pytest.mark.parametrize("hunt", (3, 1, 0))
@pytest.mark.parametrize("setting", SETTINGS)
def test_rows_equal_those_of_the_hunting_range_world_when_joining_goes_by_the_places(hunt, setting):
    ours = w.simulate(11, K, hunt, 3, PLACES, PLACES, *setting, 3000, 1000)
    theirs = ranges.simulate(11, K, hunt, 3, PLACES, *setting, 3000, 1000)
    assert not np.isnan(ours).any() and np.array_equal(ours[:, :len(FIELDS)], theirs)


def test_a_limit_on_joining_changes_the_run_only_where_predators_follow():
    a, b = (w.simulate(12, K, 1, 3, PLACES, join, OWN, OWN, 0.5, False, True, False, 3000, 1000) for join in (7, SPACE))
    assert np.array_equal(a[:, :len(FIELDS)], b[:, :len(FIELDS)]) and (column(a, "moves") == 0).all()
    assert (column(a, "turned_away") == 0).all() and (column(b, "turned_away") == 0).all()     # nobody looks
    assert column(a, "largest").max() <= PLACES and column(a, "largest").min() >= 7
    c, d = (w.simulate(12, K, 1, 3, PLACES, join, OWN, OWN, 1.0, False, True, True, 8000, 1000) for join in (7, SPACE))
    assert not np.array_equal(c[:, :len(FIELDS)], d[:, :len(FIELDS)])


def test_nobody_moves_into_a_camp_that_takes_no_newcomer():
    rows = w.simulate(13, K, 3, 3, PLACES, 0, OWN, OWN, 1.0, False, True, True, 8000, 1000)
    assert column(rows, "move").max() > 0                      # the trait for following is there
    assert (column(rows, "moves") == 0).all() and (column(rows, "closed") == 1).all()
    assert column(rows, "turned_away").max() > 0               # they look at warmer camps and are turned away
    assert (column(rows, "open_warmer") == 0).all() and column(rows, "warmer").max() > 0


def test_predators_move_where_camps_take_newcomers():
    rows = w.simulate(13, K, 3, 3, PLACES, PLACES, OWN, OWN, 1.0, False, True, True, 8000, 1000)
    assert column(rows, "moves").max() > 0
    assert (column(rows, "turned_away") >= 0).all() and column(rows, "largest").max() <= PLACES


def test_camps_stay_within_their_places_while_joining_is_limited_by_them_or_less():
    for join in (PLACES, 10, 7):
        rows = w.simulate(14, K, 3, 3, PLACES, join, OWN, OWN, 1.0, False, True, True, 20000, 1000)
        assert column(rows, "largest").max() <= PLACES
        assert (column(rows, "open_warmer") <= column(rows, "warmer") + 1e-15).all()


def test_camps_grow_beyond_their_places_without_a_limit_on_joining():
    rows = w.simulate(14, K, 3, 3, PLACES, SPACE, OWN, OWN, 1.0, False, True, True, 20000, 1000)
    assert column(rows, "largest").max() > PLACES and (column(rows, "closed") == 0).all()
    assert (column(rows, "turned_away") == 0).all() and column(rows, "moves").max() > 0
    assert np.array_equal(column(rows, "open_warmer"), column(rows, "warmer"))


def doors_by_hand(camp, fuel, heat, size, join, look, fire):
    """The same count, written out separately: every other camp within `look`, for every predator."""
    top, warmer, can_join, seen = SAVE * UPKEEP, 0, 0, 0
    for c, f in zip(camp, fuel):
        home = heat[c] if fire == OWN else heat[c] + G0 * f
        others = {((c // SIDE + dx) % SIDE) * SIDE + (c % SIDE + dy) % SIDE
                  for dx in range(-look, look + 1) for dy in range(-look, look + 1)} - {c}
        for to in others:
            seen += 1
            if min(top, heat[to] + G0 * f) > min(top, home):
                warmer += 1
                can_join += size[to] < join
    return warmer / seen, can_join / seen


@pytest.mark.parametrize("fire", (OWN, RANDOM_CAMP))
@pytest.mark.parametrize("join", (0, 5, 9, SPACE))
def test_what_a_predator_would_find_matches_a_count_by_hand(fire, join):
    rng = np.random.default_rng(5)
    n = 300
    camp = rng.integers(0, CAMPS, n)
    fuel = rng.random(n) * (rng.random(n) < 0.6)
    size = np.bincount(camp, minlength=CAMPS)
    heat = np.zeros(CAMPS)
    np.add.at(heat, camp, G0 * fuel)
    heat[::7] = 2 * SAVE * UPKEEP                              # some camps above the ceiling
    out = np.zeros(2)
    w._doors(n, camp, fuel, heat, size, join, 3, fire, out)
    by_hand = doors_by_hand(camp, fuel, heat, size, join, 3, fire)
    assert out[0] == pytest.approx(by_hand[0], rel=1e-12) and out[1] == pytest.approx(by_hand[1], rel=1e-12)
    assert 0 < out[0] < 1 and (out[1] == 0) == (join == 0)


def test_a_camp_at_the_ceiling_is_no_warmer_than_another_at_the_ceiling():
    camp, fuel = np.array([0, 1]), np.array([0.0, 0.0])
    heat, size, out = np.full(CAMPS, 5 * SAVE * UPKEEP), np.ones(CAMPS, np.int64), np.ones(2)
    w._doors(2, camp, fuel, heat, size, SPACE, 3, OWN, out)
    assert out[0] == 0 and out[1] == 0
