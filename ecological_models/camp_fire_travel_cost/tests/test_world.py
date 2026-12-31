"""The world here is that of camp_fire_join_limit (and of camp_fire_random_moves with its settings off) when a move is
free and nobody is choosy; a price on moving and a bar for the warmth gained do what they should."""

import numpy as np
import pytest

from ecological_models.camp_fire_join_limit import world as limits
from ecological_models.camp_fire_random_moves import world as moves
from ecological_models.camp_fire_screen.world import CAMPS, FIELDS, G0, OWN, PLACES, RANDOM_CAMP, SAVE, SPACE, UPKEEP
from ecological_models.camp_fire_travel_cost import world as w
from ecological_models.camp_fire_travel_cost.world import COLUMNS

K = 1.9 * G0
SETTINGS = (                               # fire, birth, start fuel, mixed, evolve, follow
    (OWN, OWN, 0.0, False, True, True), (OWN, OWN, 1.0, False, True, True), (RANDOM_CAMP, OWN, 1.0, False, True, True),
    (OWN, RANDOM_CAMP, 1.0, False, True, True), (OWN, RANDOM_CAMP, 0.5, True, False, False),
    (OWN, OWN, 0.5, False, True, False))
OLD = len(moves.COLUMNS)                   # the columns this world shares with camp_fire_random_moves


def column(rows, name):
    return rows[:, COLUMNS.index(name)]


def run(seed, hunt=0, join=PLACES, cost=0.0, choosy=False, pick0=0.0, fire=OWN, birth=OWN, start=1.0, mixed=False,
        evolve=True, follow=True, steps=8000, every=1000):
    return w.simulate(seed, K, hunt, 3, PLACES, join, cost, choosy, pick0, fire, birth, start, mixed, evolve, follow,
                      steps, every)


def test_the_columns_are_those_of_the_random_moves_world_and_two_more():
    assert COLUMNS[:OLD] == moves.COLUMNS and COLUMNS[:len(FIELDS)] == FIELDS and len(COLUMNS) == OLD + 2 == 25
    assert COLUMNS[:len(limits.COLUMNS)] == limits.COLUMNS and COLUMNS[OLD:] == ("poor", "pick")


@pytest.mark.parametrize("hunt, join", ((3, PLACES), (1, PLACES), (0, PLACES), (0, 7), (3, SPACE)))
@pytest.mark.parametrize("setting", SETTINGS)
def test_rows_equal_those_of_the_earlier_worlds_when_a_move_is_free_and_nobody_is_choosy(hunt, join, setting):
    ours = w.simulate(11, K, hunt, 3, PLACES, join, 0.0, False, 0.0, *setting, 3000, 1000)
    theirs = moves.simulate(11, K, hunt, 3, PLACES, join, 0.0, False, *setting, 3000, 1000)
    older = limits.simulate(11, K, hunt, 3, PLACES, join, *setting, 3000, 1000)
    assert np.array_equal(ours[:, :OLD], theirs, equal_nan=True) and np.array_equal(ours[:, :older.shape[1]], older)
    assert (column(ours, "poor") == 0).all() and (column(ours, "pick") == 0).all()     # nobody too poor, nobody choosy


def test_a_price_changes_nothing_where_nobody_looks():
    a, b = run(12, follow=False, steps=3000), run(12, follow=False, cost=0.6, choosy=True, steps=3000)
    assert np.array_equal(a, b, equal_nan=True) and (column(a, "moves") == 0).all()
    assert (column(b, "poor") == 0).all() and (column(b, "pick") == 0).all()


def test_nobody_moves_at_a_price_that_nobody_can_pay():
    free, dear = run(13, hunt=3), run(13, hunt=3, cost=1e9)
    assert column(free, "moves").max() > 0 and (column(free, "poor") == 0).all()
    assert (column(dear, "moves") == 0).all() and column(dear, "poor").max() > 0 and column(dear, "move").max() > 0
    assert np.isnan(column(dear, "gain")).all() and (column(dear, "largest") <= PLACES).all()


def test_the_mover_pays_the_price():
    """A price below zero is a gift of energy to every mover: it must show as far more predators. So the price is
    taken from the mover's energy, with this sign; and nobody is too poor for a gift."""
    free, gift = run(14, hunt=3, steps=20000), run(14, hunt=3, cost=-50.0, steps=20000)
    assert (column(gift, "poor") == 0).all()
    assert column(gift, "predators")[-5:].mean() > 1.15 * column(free, "predators")[-5:].mean()
    assert column(gift, "move")[-1] > column(free, "move")[-1]              # and moving is then selected for


def test_at_a_high_price_few_can_move_and_moving_is_selected_against():
    free, dear = run(15, hunt=3, steps=30000), run(15, hunt=3, cost=6.0, steps=30000)
    assert column(dear, "poor").sum() > 0 and column(dear, "moves").sum() < column(free, "moves").sum()
    assert column(dear, "move")[-1] < 0.5 * column(free, "move")[-1]
    moved = column(dear, "moves") > 0
    assert (column(dear, "gain")[moved] > 0).all()                          # a move still goes to a warmer camp


def test_with_a_bar_for_the_gain_a_move_gains_more_than_the_bar():
    plain, half = run(16, hunt=3, steps=20000), run(16, hunt=3, pick0=0.5, steps=20000)
    moved = column(half, "moves") > 0
    assert moved.any() and (column(half, "gain")[moved] > 0.5).all() and np.allclose(column(half, "pick"), 0.5)
    assert column(half, "moves").sum() < column(plain, "moves").sum()
    assert np.nanmin(column(plain, "gain")) < 0.5
    never = run(16, hunt=3, pick0=1.0)                                      # no camp is warmer by the whole ceiling
    assert (column(never, "moves") == 0).all() and column(never, "move").max() > 0
    assert (column(never, "turned_away") == 0).all() and (column(never, "poor") == 0).all()


def test_the_bar_evolves_only_where_predators_are_choosy():
    plain, choosy = run(17, hunt=3, steps=20000), run(17, hunt=3, choosy=True, steps=20000)
    assert (column(plain, "pick") == 0).all()
    assert column(choosy, "pick")[0] > 0 and (column(choosy, "pick") <= 1).all()
    assert not np.array_equal(plain[:, :OLD], choosy[:, :OLD], equal_nan=True)
    fixed = run(17, hunt=3, choosy=True, pick0=0.3, evolve=False, start=0.5, steps=3000)   # nothing mutates
    assert np.allclose(column(fixed, "pick"), 0.3) and (column(fixed, "move") == 0).all()


def test_newborns_are_placed_free_of_charge_as_before():
    home = run(18, follow=False, cost=6.0, steps=6000)         # one newborn in ten starts in a camp near by
    share = column(home, "born_away") / column(home, "births")
    assert (share > 0.08).all() and (share < 0.35).all()       # and one whose camp is full starts near by as well
    assert np.array_equal(home, run(18, follow=False, steps=6000), equal_nan=True)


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
