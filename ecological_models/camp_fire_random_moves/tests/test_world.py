"""The world here is that of camp_fire_join_limit when both new settings are off, and the two new ways of moving do
what they should."""

import numpy as np
import pytest

from ecological_models.camp_fire_join_limit import world as limits
from ecological_models.camp_fire_random_moves import world as w
from ecological_models.camp_fire_random_moves.world import COLUMNS
from ecological_models.camp_fire_screen.world import CAMPS, FIELDS, G0, OWN, PLACES, RANDOM_CAMP, SAVE, SPACE, UPKEEP

K = 1.9 * G0
SETTINGS = (                               # fire, birth, start fuel, mixed, evolve, follow
    (OWN, OWN, 0.0, False, True, True), (OWN, OWN, 1.0, False, True, True), (RANDOM_CAMP, OWN, 1.0, False, True, True),
    (OWN, RANDOM_CAMP, 1.0, False, True, True), (OWN, RANDOM_CAMP, 0.5, True, False, False),
    (OWN, OWN, 0.5, False, True, False))
OLD = len(limits.COLUMNS)                  # the columns this world shares with camp_fire_join_limit


def column(rows, name):
    return rows[:, COLUMNS.index(name)]


def run(seed, hunt=0, join=PLACES, wander=0.0, shuffle=False, fire=OWN, birth=OWN, start=1.0, mixed=False, evolve=True,
        follow=False, steps=8000, every=1000):
    return w.simulate(seed, K, hunt, 3, PLACES, join, wander, shuffle, fire, birth, start, mixed, evolve, follow, steps,
                      every)


def test_the_columns_are_those_of_the_join_limit_world_and_three_more():
    assert COLUMNS[:OLD] == limits.COLUMNS and COLUMNS[:len(FIELDS)] == FIELDS and len(COLUMNS) == OLD + 3 == 23
    assert COLUMNS[14:] == ("moves", "turned_away", "warmer", "open_warmer", "closed", "largest", "mover_fuel", "gain",
                            "born_away")


@pytest.mark.parametrize("hunt, join", ((3, PLACES), (1, PLACES), (0, PLACES), (0, 7), (3, SPACE)))
@pytest.mark.parametrize("setting", SETTINGS)
def test_rows_equal_those_of_the_join_limit_world_when_both_settings_are_off(hunt, join, setting):
    ours = w.simulate(11, K, hunt, 3, PLACES, join, 0.0, False, *setting, 3000, 1000)
    theirs = limits.simulate(11, K, hunt, 3, PLACES, join, *setting, 3000, 1000)
    assert not np.isnan(ours[:, :OLD]).any() and np.array_equal(ours[:, :OLD], theirs)
    nobody = column(ours, "moves") == 0                        # a mover's fuel and gain have a value where one moved
    assert np.array_equal(np.isnan(column(ours, "mover_fuel")), nobody)
    assert np.array_equal(np.isnan(column(ours, "gain")), nobody)


def test_a_move_to_a_warmer_camp_always_gains_warmth():
    rows = run(13, hunt=3, follow=True)
    moved = column(rows, "moves") > 0
    assert moved.any() and (column(rows, "gain")[moved] > 0).all()


def test_shuffle_changes_nothing_where_nobody_looks():
    a, b = run(12, shuffle=False, steps=3000), run(12, shuffle=True, steps=3000)
    assert np.array_equal(a, b, equal_nan=True) and (column(a, "moves") == 0).all()
    assert np.isnan(column(a, "gain")).all() and (column(a, "largest") <= PLACES).all()


def test_with_shuffle_a_predator_that_found_a_warmer_camp_lands_at_random():
    warm = run(13, hunt=3, follow=True, steps=20000)
    mixed = run(13, hunt=3, follow=True, shuffle=True, steps=20000)
    assert column(mixed, "moves").max() > 0 and column(mixed, "move").max() > 0
    assert not np.array_equal(warm[:, :OLD], mixed[:, :OLD])
    # who leaves has seen a warmer camp, so its own camp is colder than most: landing at random still gains on average,
    # but less than landing in the warmer camp that was seen
    assert 0 < np.nanmean(column(mixed, "gain")) < 0.7 * np.nanmean(column(warm, "gain"))
    assert np.nanmin(column(mixed, "gain")) < np.nanmin(column(warm, "gain"))
    assert (column(mixed, "largest") <= PLACES).all()


def test_random_moves_happen_at_the_chance_given_and_whatever_the_warmth():
    chance = 0.002
    rows = run(14, wander=chance, steps=20000)
    assert (column(rows, "move") == 0).all()                   # nobody has the trait for following
    tries = column(rows, "moves") + column(rows, "turned_away")    # every draw of another camp is one or the other
    assert tries.mean() == pytest.approx(chance * (CAMPS_IN_SIGHT - 1) / CAMPS_IN_SIGHT, rel=0.03)
    assert column(rows, "moves").min() > 0 and (column(rows, "largest") <= PLACES).all()
    assert abs(np.nanmean(column(rows, "gain"))) < 0.05        # as often to a colder camp as to a warmer one
    assert np.nanmin(column(rows, "gain")) < 0.05


CAMPS_IN_SIGHT = 49                                            # a camp and the 48 within three camps of it


def test_no_random_move_into_a_camp_that_takes_no_newcomer():
    rows = run(15, join=0, wander=0.002)
    assert (column(rows, "moves") == 0).all() and np.isnan(column(rows, "gain")).all()
    assert column(rows, "turned_away").mean() == pytest.approx(0.002 * 48 / 49, rel=0.05)


def test_more_random_moves_with_a_higher_chance_and_none_without():
    rates = [column(run(16, wander=chance, steps=6000), "moves").mean() for chance in (0.0, 0.0005, 0.002)]
    assert rates[0] == 0 and rates[1] == pytest.approx(0.0005 * 48 / 49, rel=0.15)
    assert rates[2] == pytest.approx(4 * rates[1], rel=0.2)


def test_the_fuel_of_the_movers_is_counted():
    same = run(17, wander=0.002, start=0.5, evolve=False)       # everybody brings 0.5 and nothing mutates
    assert np.allclose(column(same, "mover_fuel"), 0.5) and np.allclose(column(same, "fuel"), 0.5)
    two = run(17, wander=0.002, start=0.5, mixed=True, evolve=False, birth=RANDOM_CAMP)   # two fixed types
    assert ((column(two, "mover_fuel") >= 0) & (column(two, "mover_fuel") <= 0.5)).all()
    assert np.abs(column(two, "mover_fuel") - column(two, "fuel")).max() < 0.1     # random movers are like the rest


def test_newborns_that_start_elsewhere_are_counted():
    home = run(18, steps=6000)                                 # one newborn in ten starts in a camp near by
    share = column(home, "born_away") / column(home, "births")
    assert (share > 0.08).all() and (share < 0.35).all()       # and one whose camp is full starts near by as well
    anywhere = run(18, birth=RANDOM_CAMP, steps=6000)          # newborns start in a random camp
    share = column(anywhere, "born_away") / column(anywhere, "births")
    assert (share > 0.97).all() and (share <= 1).all()


@pytest.mark.parametrize("fire", (OWN, RANDOM_CAMP))
@pytest.mark.parametrize("join", (0, 9, SPACE))
def test_what_a_predator_would_find_is_counted_as_in_the_join_limit_world(fire, join):
    rng = np.random.default_rng(5)
    n = 300
    camp = rng.integers(0, CAMPS, n)
    fuel = rng.random(n) * (rng.random(n) < 0.6)
    size = np.bincount(camp, minlength=CAMPS)
    heat = np.zeros(CAMPS)
    np.add.at(heat, camp, G0 * fuel)
    heat[::7] = 2 * SAVE * UPKEEP                              # some camps above the ceiling
    ours, theirs = np.zeros(2), np.zeros(2)
    w._doors(n, camp, fuel, heat, size, join, 3, fire, ours)
    limits._doors(n, camp, fuel, heat, size, join, 3, fire, theirs)
    assert np.array_equal(ours, theirs) and 0 < ours[0] < 1
