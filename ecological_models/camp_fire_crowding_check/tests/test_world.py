"""The world here is that of camp_fire_random_moves, run for run, and what it counts besides adds up."""

import numpy as np
import pytest

from ecological_models.camp_fire_crowding_check import world as w
from ecological_models.camp_fire_crowding_check.world import CAMP_SUMS, CLASSES, COLUMNS, MEASURES, STATES, SUMS
from ecological_models.camp_fire_random_moves import world as moves
from ecological_models.camp_fire_screen.world import CAMPS, G0, OWN, PLACES, PREY_ENERGY, RANDOM_CAMP, SAVE, UPKEEP

K = 1.9 * G0
TOP = SAVE * UPKEEP
SETTINGS = (                               # fire, birth, start fuel, mixed, evolve, follow
    (OWN, OWN, 0.0, False, True, True), (OWN, OWN, 1.0, False, True, True), (RANDOM_CAMP, OWN, 1.0, False, True, True),
    (OWN, RANDOM_CAMP, 1.0, False, True, True), (OWN, RANDOM_CAMP, 0.5, True, False, False),
    (OWN, OWN, 0.5, False, True, False))


def run(seed, hunt=0, join=PLACES, wander=0.0, shuffle=False, fire=OWN, birth=OWN, start=1.0, mixed=False, evolve=True,
        follow=False, steps=6000, every=None):
    """Rows, the sums per state and the sums per state and class; one row for the whole run unless `every` is given."""
    return w.simulate(seed, K, hunt, 3, PLACES, join, wander, shuffle, fire, birth, start, mixed, evolve, follow, steps,
                      every or steps)


def named(sums):
    """The sums of all states together, by name."""
    return dict(zip(SUMS, sums.sum(axis=0)))


def classes(camp_sums):
    """The sums of all states together, by class and name."""
    return {kind: dict(zip(CAMP_SUMS, camp_sums.sum(axis=0)[j])) for j, kind in enumerate(CLASSES)}


def column(rows, name):
    return rows[:, COLUMNS.index(name)]


def slope(s, name):
    return s["with_" + name] / s["spread"]


MOVES = SUMS.index("moves")


def test_the_names():
    assert COLUMNS == moves.COLUMNS and len(COLUMNS) == 23
    assert STATES == ("rare", "between", "common") and CLASSES == ("colder", "warmer")
    assert (w.RARE, w.COMMON) == (0.15, 0.25)
    assert MEASURES == ("food", "hunt", "saved", "members", "births", "deaths", "arrivals")
    assert SUMS == ("steps", "fuel", "fuel2", "spread", "food", "with_food", "hunt", "with_hunt", "saved",
                    "with_saved", "members", "with_members", "births", "with_births", "deaths", "with_deaths",
                    "arrivals", "with_arrivals", "moves")
    assert (w.FOOD, w.HUNT, w.SAVED, w.MEMBERS, w.BIRTHS, w.DEATHS, w.ARRIVALS) == (3, 5, 7, 9, 11, 13, 15)
    assert CAMP_SUMS == ("steps", "fuel", "food", "hunt", "saved", "members", "births", "deaths", "left", "came",
                         "camps", "camp_members", "camp_prey")


@pytest.mark.parametrize("hunt, join, wander, shuffle", ((0, PLACES, 0.0, False), (3, PLACES, 0.0, False),
                                                         (1, PLACES, 0.0, False), (0, 7, 0.0, False),
                                                         (0, PLACES, 0.0012, False), (0, PLACES, 0.0, True),
                                                         (3, 9, 0.002, True)))
@pytest.mark.parametrize("setting", SETTINGS)
def test_rows_equal_those_of_the_random_moves_world(hunt, join, wander, shuffle, setting):
    ours, sums, camp_sums = w.simulate(11, K, hunt, 3, PLACES, join, wander, shuffle, *setting, 3000, 1000)
    theirs = moves.simulate(11, K, hunt, 3, PLACES, join, wander, shuffle, *setting, 3000, 1000)
    assert np.array_equal(ours, theirs, equal_nan=True) and not np.isnan(column(ours, "fuel")).any()
    assert sums.shape == (3, len(SUMS)) and camp_sums.shape == (3, 2, len(CAMP_SUMS))
    assert np.isfinite(sums).all() and np.isfinite(camp_sums).all()


@pytest.mark.parametrize("settings", (dict(follow=True, start=0.5), dict(wander=0.002), dict(shuffle=True, follow=True),
                                      dict(hunt=3, follow=True), dict(fire=RANDOM_CAMP, follow=True),
                                      dict(birth=RANDOM_CAMP), dict(join=7, follow=True, start=0.3)))
def test_the_two_tallies_hold_the_same_and_agree_with_the_row(settings):
    rows, sums, camp_sums = run(21, **settings)
    s, c = named(sums), classes(camp_sums)
    for name in ("steps", "fuel", "food", "hunt", "saved", "members", "births", "deaths"):
        assert s[name] == pytest.approx(c["colder"][name] + c["warmer"][name], rel=1e-9)
    for i in range(3):                                         # and in every state apart
        assert sums[i, 0] == camp_sums[i, :, 0].sum() and sums[i, MOVES] == camp_sums[i, :, 8].sum()
        assert sums[i, MOVES] == camp_sums[i, :, 9].sum()
        assert -1e-9 <= sums[i, 3] <= sums[i, 2] + 1e-9        # the spread is a sum of squares about a mean
    assert s["moves"] == c["colder"]["left"] + c["warmer"]["left"] == c["colder"]["came"] + c["warmer"]["came"]
    assert c["colder"]["camps"] + c["warmer"]["camps"] == CAMPS * 6000
    assert c["colder"]["camp_members"] + c["warmer"]["camp_members"] == s["steps"]     # who starts a step takes a turn
    assert column(rows, "moves")[0] == s["moves"] / s["steps"]                         # the row counts the same moves,
    assert column(rows, "births")[0] == s["births"] / s["steps"]                       # births
    assert column(rows, "warmth")[0] == pytest.approx(s["saved"] / s["steps"] / TOP, rel=1e-9)      # and warmth
    assert column(rows, "predators")[0] == 7 * CAMPS + s["births"] - s["deaths"]       # nobody comes or goes unseen
    assert s["food"] % PREY_ENERGY == 0 and s["food"] == pytest.approx(s["hunt"], rel=0.02)
    assert s["hunt"] / s["steps"] == pytest.approx(UPKEEP, rel=0.25)                   # a hunt about pays the upkeep


@pytest.mark.parametrize("start, state", ((0.0, 0), (0.149, 0), (0.151, 1), (0.249, 1), (0.251, 2), (1.0, 2)))
def test_a_step_counts_for_the_state_of_the_mean_fuel(start, state):
    rows, sums, camp_sums = run(22, start=start, evolve=False, steps=1000)
    assert (sums[:, 0] > 0).tolist() == [i == state for i in range(3)]
    assert (camp_sums[:, :, 10].sum(axis=1) > 0).tolist() == [i == state for i in range(3)]


def test_fuel_that_evolves_moves_the_steps_from_one_state_to_the_next():
    rows, sums, camp_sums = run(23, start=1.0, follow=True, steps=30000, every=5000)
    fuel = column(rows, "fuel")
    assert fuel[0] > 0.25 and fuel[-1] < 0.15                  # helping is lost with moves to warmer camps
    assert (sums[:, 0] > 0).all() and sums[:, 0].sum() == camp_sums[:, :, 0].sum()
    assert sums[0, 1] / sums[0, 0] <= 0.15 < sums[1, 1] / sums[1, 0] < 0.25 <= sums[2, 1] / sums[2, 0]


@pytest.mark.parametrize("fuel", (0.0, 0.3, 1.0))
def test_with_the_same_fuel_for_everybody_nothing_goes_together_with_fuel(fuel):
    rows, sums, camp_sums = run(24, start=fuel, evolve=False, follow=fuel > 0, wander=0.002)
    s = named(sums)
    assert s["moves"] > 0 and s["fuel"] == pytest.approx(fuel * s["steps"]) and s["fuel2"] == pytest.approx(
        fuel ** 2 * s["steps"])
    assert abs(s["spread"]) < 1e-6 and all(abs(s["with_" + y]) < 1e-6 for y in MEASURES)
    c = classes(camp_sums)
    assert c["colder"]["fuel"] + c["warmer"]["fuel"] == pytest.approx(fuel * s["steps"])


def test_a_step_is_added_as_its_sum_of_squares_and_products_about_the_step_mean():
    """Three steps with numbers drawn at random, against numpy."""
    rng = np.random.default_rng(3)
    tally, expected = np.zeros(len(SUMS)), dict.fromkeys(SUMS, 0.0)
    fuels, measures = [], {y: [] for y in MEASURES}
    for n in (5, 40, 1):
        fuel = rng.random(n) * (rng.random(n) < 0.5)
        now = [n, fuel.sum(), (fuel ** 2).sum()]
        expected["steps"] += n
        expected["fuel"] += fuel.sum()
        expected["fuel2"] += (fuel ** 2).sum()
        expected["spread"] += ((fuel - fuel.mean()) ** 2).sum()
        fuels.append(fuel - fuel.mean())
        for y in MEASURES:
            values = rng.normal(size=n) + 2 * fuel
            now += [values.sum(), (fuel * values).sum()]
            expected[y] += values.sum()
            expected["with_" + y] += ((fuel - fuel.mean()) * (values - values.mean())).sum()
            measures[y].append(values - values.mean())
        w._add_step(tally, np.array(now, dtype=float))
    w._add_step(tally, np.zeros(3 + 2 * len(MEASURES)))        # a step without a predator adds nothing
    got = dict(zip(SUMS, tally))
    assert all(got[name] == pytest.approx(expected[name], abs=1e-9) for name in SUMS)
    centred = np.concatenate(fuels)                            # the slope is that of a line with a level per step
    for y in MEASURES:
        assert slope(got, y) == pytest.approx(np.polyfit(centred, np.concatenate(measures[y]), 1)[0])


def test_warmth_is_none_without_fuel_and_the_ceiling_with_seven_full_helpers():
    cold = named(run(25, start=0.0, evolve=False)[1])
    assert cold["saved"] == 0 and cold["with_saved"] == 0 and cold["spread"] == 0
    rows, sums, camp_sums = run(25, start=1.0, evolve=False, steps=3000)
    warm = named(sums)
    assert 0.97 * TOP < warm["saved"] / warm["steps"] < TOP    # a camp that fell below seven members is below it,
    c = classes(camp_sums)                                     # and so colder than the mean; the others are warmer
    assert c["warmer"]["saved"] == pytest.approx(TOP * c["warmer"]["steps"], rel=1e-9)
    assert c["colder"]["saved"] < 0.9 * TOP * c["colder"]["steps"] and c["warmer"]["camps"] > c["colder"]["camps"] > 0
    assert c["colder"]["camp_members"] / c["colder"]["camps"] < 7 < c["warmer"]["camp_members"] / c["warmer"]["camps"]


def test_with_little_fuel_each_the_larger_camps_are_the_warmer_ones():
    c = classes(run(26, start=0.2, evolve=False)[2])           # warmth = fuel x members, below the ceiling
    size = {kind: c[kind]["camp_members"] / c[kind]["camps"] for kind in CLASSES}
    assert size["warmer"] > size["colder"] + 2 and min(c[kind]["camps"] for kind in CLASSES) > 0.2 * CAMPS * 6000
    around = {kind: c[kind]["members"] / c[kind]["steps"] for kind in CLASSES}         # as a predator finds them
    assert around["warmer"] > size["warmer"] and around["colder"] > size["colder"]
    assert c["warmer"]["saved"] / c["warmer"]["steps"] > c["colder"]["saved"] / c["colder"]["steps"]
    prey = {kind: c[kind]["camp_prey"] / c[kind]["camps"] for kind in CLASSES}
    assert 0 < prey["warmer"] < prey["colder"] < 40            # more hunters on a ground, less prey on it


def test_a_helper_warms_itself_so_warmth_rises_with_own_fuel():
    s = named(run(27, start=1.0, mixed=True, evolve=False, steps=3000)[1])     # four helpers and three others a camp
    assert G0 * 0.5 < slope(s, "saved") < 14 * G0              # at the start; the others then out-breed the helpers
    assert 0.2 < s["fuel"] / s["steps"] < 4 / 7 and s["fuel2"] == pytest.approx(s["fuel"])
    assert slope(s, "food") == pytest.approx(slope(s, "hunt"), abs=0.01)


def test_moves_to_warmer_camps_bring_members_to_the_camps_with_more_fuel():
    rows, sums, camp_sums = run(28, start=0.5, follow=True, steps=20000)
    s, c = named(sums), classes(camp_sums)
    assert s["moves"] > 100 and c["warmer"]["came"] > c["warmer"]["left"] and c["colder"]["left"] > c["colder"]["came"]
    assert slope(s, "arrivals") > 0                            # so arrivals rise with own fuel


def test_random_moves_bring_no_members_to_the_camps_with_more_fuel():
    warm = named(run(28, start=0.5, follow=True, steps=20000)[1])
    s = named(run(28, start=0.5, wander=0.002, steps=20000)[1])
    assert s["moves"] > 5 * warm["moves"]
    # a random move leaves a larger camp than it joins, and the camps with more fuel are the larger ones: with random
    # moves the arrivals, net of those who leave, fall with own fuel
    assert s["arrivals"] < 0 and slope(s, "arrivals") < 0 < slope(warm, "arrivals")


def test_arrivals_are_those_of_the_step_before_and_not_ones_own():
    """With a limit of 0 nobody can join a camp, so nobody arrives. With a high chance of a random move, over two
    steps: the moves of the first step are seen in the second, and the moves of the last step by nobody."""
    assert named(run(31, join=0, wander=0.5, steps=500)[1])["arrivals"] == 0
    one = named(run(31, wander=0.5, start=0.0, evolve=False, steps=500, every=500)[1])
    assert one["moves"] > 100_000 and one["arrivals"] != 0
    # every move adds to the arrivals the other members of the camp joined and takes off the members left behind, as
    # they are at their next turn: per move about the size of the new camp less one, less the size of the old one
    per_move = one["arrivals"] / one["moves"]
    assert -3 < per_move < 0.5
    first = w.simulate(31, K, 0, 3, PLACES, PLACES, 0.5, False, OWN, OWN, 0.0, False, False, False, 500, 500)
    assert np.array_equal(first[1], run(31, wander=0.5, start=0.0, evolve=False, steps=500, every=500)[1])


def test_no_moves_no_arrivals():
    rows, sums, camp_sums = run(29, start=0.5)
    s = named(sums)
    assert s["moves"] == 0 and s["arrivals"] == 0 and s["with_arrivals"] == 0
    assert (camp_sums[:, :, 8:10] == 0).all() and (column(rows, "moves") == 0).all()


def test_the_tallies_cover_every_step_also_between_the_rows():
    whole = run(30, follow=True, steps=4000)
    parts = run(30, follow=True, steps=4000, every=500)
    assert np.array_equal(whole[1], parts[1]) and np.array_equal(whole[2], parts[2])
    half = run(30, follow=True, steps=2000)
    assert (half[1][:, 0].sum() < whole[1][:, 0].sum()) and half[2][:, :, 10].sum() == CAMPS * 2000
