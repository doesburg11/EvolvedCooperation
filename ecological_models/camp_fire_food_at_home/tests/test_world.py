"""The world here is that of camp_fire_crowding_check unless a predator keeps its ground, the new rule does what it
says, and what the world counts besides adds up."""

import numpy as np
import pytest

from ecological_models.camp_fire_crowding_check import world as crowding
from ecological_models.camp_fire_food_at_home import world as w
from ecological_models.camp_fire_food_at_home.world import (CAMP_SUMS, CLASSES, COLUMNS, HERE, LINE, MEASURES, SELF,
                                                            STATES, SUMS)
from ecological_models.camp_fire_screen.world import CAMPS, G0, OWN, PLACES, PREY_ENERGY, RANDOM_CAMP, SAVE, UPKEEP

K = 1.9 * G0
TOP = SAVE * UPKEEP
SETTINGS = (                               # fire, birth, start fuel, mixed, evolve, follow
    (OWN, OWN, 0.0, False, True, True), (OWN, OWN, 1.0, False, True, True), (RANDOM_CAMP, OWN, 1.0, False, True, True),
    (OWN, RANDOM_CAMP, 1.0, False, True, True), (OWN, RANDOM_CAMP, 0.5, True, False, False),
    (OWN, OWN, 0.5, False, True, False))
SHARED = ("steps", "fuel", "food", "hunt", "saved", "members", "births", "deaths", "hunters", "guest", "heir")
MOVES = SUMS.index("moves")


def run(seed, home=HERE, hunt=0, join=PLACES, wander=0.0, shuffle=False, fire=OWN, birth=OWN, start=1.0, mixed=False,
        evolve=True, follow=False, steps=6000, every=None, places=PLACES):
    """Rows, the sums per state, the sums per state and class, and the faults; one row for the whole run unless
    `every` is given."""
    return w.simulate(seed, K, hunt, 3, places, join, wander, shuffle, fire, birth, start, mixed, evolve, follow, home,
                      steps, every or steps)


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


def test_the_names():
    assert (HERE, SELF, LINE) == (0, 1, 2)
    assert COLUMNS == crowding.COLUMNS and len(COLUMNS) == 23
    assert STATES == ("rare", "between", "common") and CLASSES == ("colder", "warmer")
    assert (w.RARE, w.COMMON) == (0.15, 0.25)
    assert MEASURES == (*crowding.MEASURES, "hunters", "guest", "heir")
    assert SUMS == (*crowding.SUMS[:-1], "hunters", "with_hunters", "guest", "with_guest", "heir", "with_heir", "moves")
    assert (w.FOOD, w.HUNT, w.SAVED, w.MEMBERS, w.BIRTHS, w.DEATHS, w.ARRIVALS) == (3, 5, 7, 9, 11, 13, 15)
    assert (w.HUNTERS, w.GUEST, w.HEIR) == (17, 19, 21)
    assert CAMP_SUMS == (*crowding.CAMP_SUMS, "hunters", "guest", "heir")
    assert [CAMP_SUMS.index(name) for name in ("hunters", "guest", "heir")] == [13, 14, 15]


def test_the_rule_for_the_ground():
    """A newborn takes the ground of the camp it starts in, or under LINE its mother's if it starts in her camp; a
    predator that moves takes its hunt along under HERE only."""
    for home in (HERE, SELF):
        assert w._ground_at_birth(home, 5, 9, 9) == 9          # the mother is a guest in camp 9, her ground is 5
        assert w._ground_at_birth(home, 5, 9, 10) == 10
    assert w._ground_at_birth(LINE, 5, 9, 9) == 5              # the child starts in her camp: her ground
    assert w._ground_at_birth(LINE, 5, 9, 10) == 10            # it starts elsewhere: the ground of that camp
    assert w._ground_at_birth(LINE, 9, 9, 9) == 9              # the mother hunts where she lives: so does the child
    assert w._ground_after_move(HERE, 5, 12) == 12
    assert w._ground_after_move(SELF, 5, 12) == 5 and w._ground_after_move(LINE, 5, 12) == 5


@pytest.mark.parametrize("hunt, join, wander, shuffle", ((0, PLACES, 0.0, False), (3, PLACES, 0.0, False),
                                                         (0, 7, 0.0012, False), (1, 9, 0.002, True)))
@pytest.mark.parametrize("setting", SETTINGS)
def test_without_the_rule_the_run_is_that_of_the_crowding_check(hunt, join, wander, shuffle, setting):
    rows, sums, camp_sums, faults = w.simulate(11, K, hunt, 3, PLACES, join, wander, shuffle, *setting, HERE, 3000,
                                               1000)
    theirs = crowding.simulate(11, K, hunt, 3, PLACES, join, wander, shuffle, *setting, 3000, 1000)
    assert np.array_equal(rows, theirs[0], equal_nan=True) and not np.isnan(column(rows, "fuel")).any()
    shared = len(crowding.SUMS) - 1                            # every sum of that world but the moves, which are last
    assert np.array_equal(sums[:, :shared], theirs[1][:, :shared]) and np.array_equal(sums[:, MOVES], theirs[1][:, -1])
    assert np.array_equal(camp_sums[:, :, :len(crowding.CAMP_SUMS)], theirs[2])
    assert sums.shape == (3, len(SUMS)) and camp_sums.shape == (3, 2, len(CAMP_SUMS)) and faults == 0
    s = named(sums)                                            # the hunters are the members, and nobody is a guest
    assert s["hunters"] == s["members"] and s["with_hunters"] == s["with_members"]
    assert s["guest"] == s["heir"] == s["with_guest"] == s["with_heir"] == 0


@pytest.mark.parametrize("setting", SETTINGS)
def test_where_nobody_moves_the_rule_changes_nothing(setting):
    still = (*setting[:5], False)                              # nobody follows, and no random moves
    runs = [w.simulate(12, K, 0, 3, PLACES, PLACES, 0.0, False, *still, home, 3000, 1000)
            for home in (HERE, SELF, LINE)]
    for other in runs[1:]:
        assert np.array_equal(runs[0][0], other[0], equal_nan=True)
        assert np.array_equal(runs[0][1], other[1]) and np.array_equal(runs[0][2], other[2]) and other[3] == 0
    assert named(runs[0][1])["moves"] == 0


@pytest.mark.parametrize("home", (SELF, LINE))
def test_a_predator_that_moves_keeps_its_ground(home):
    """With no places for newborns nobody is born, and in 20 steps nobody starves: every ground keeps its seven
    hunters, while nearly everybody moves in every step."""
    rows, sums, camp_sums, faults = run(13, home=home, wander=1.0, start=0.3, evolve=False, steps=20, places=0)
    s = named(sums)
    assert s["births"] == s["deaths"] == 0 and s["steps"] == 7 * CAMPS * 20 and s["moves"] > 0.8 * s["steps"]
    assert s["hunters"] == 7 * s["steps"] and s["members"] > 7.5 * s["steps"]      # as a predator finds its camp
    assert s["guest"] > 0.9 * (s["steps"] - 7 * CAMPS) and s["heir"] == 0


def test_without_the_rule_the_hunt_goes_along_with_a_move():
    rows, sums, camp_sums, faults = run(13, home=HERE, wander=1.0, start=0.3, evolve=False, steps=20, places=0)
    s = named(sums)
    assert s["moves"] > 0.8 * s["steps"] and s["hunters"] == s["members"] > 7.5 * s["steps"] and s["guest"] == 0


def test_the_prey_of_a_ground_follows_its_hunters_not_the_members_of_the_camp():
    """Everybody has the same little fuel, so the warmer camps are the larger ones, and predators move at random
    about six times in a life. Where the hunt goes along, a predator in a larger camp can expect less from its hunt
    and the ground of a larger camp holds less prey. Where it keeps its ground, the size of its camp says little
    about its hunt."""
    gap, prey_gap, hunters = {}, {}, {}
    for home in (HERE, SELF, LINE):
        rows, sums, camp_sums, faults = run(14, home=home, wander=0.05, start=0.2, evolve=False, steps=8000)
        c = classes(camp_sums)
        hunt = {kind: c[kind]["hunt"] / c[kind]["steps"] for kind in CLASSES}
        prey = {kind: c[kind]["camp_prey"] / c[kind]["camps"] for kind in CLASSES}
        size = {kind: c[kind]["members"] / c[kind]["steps"] for kind in CLASSES}
        assert faults == 0 and size["warmer"] > size["colder"] + 2
        gap[home], prey_gap[home] = hunt["colder"] - hunt["warmer"], prey["colder"] - prey["warmer"]
        hunters[home] = {kind: c[kind]["hunters"] / c[kind]["steps"] for kind in CLASSES}
        assert (hunters[home] == size) == (home == HERE)
    assert gap[HERE] > 0.01 and prey_gap[HERE] > 1.5
    for home in (SELF, LINE):
        assert abs(gap[home]) < 0.25 * gap[HERE] and abs(prey_gap[home]) < 0.5 * prey_gap[HERE]
        assert hunters[home]["warmer"] - hunters[home]["colder"] < 1


def test_guests_under_self_all_moved_themselves_and_under_line_some_were_born_guests():
    kept = named(run(15, home=SELF, wander=0.01, start=0.5, steps=8000)[1])
    assert kept["moves"] > 10_000 and kept["guest"] > 0.3 * kept["steps"] and kept["heir"] == 0
    line = named(run(15, home=LINE, wander=0.01, start=0.5, steps=8000)[1])
    assert line["guest"] > kept["guest"] and 0.2 * line["guest"] < line["heir"] < line["guest"]
    assert line["hunters"] != line["members"] and kept["hunters"] != kept["members"]


@pytest.mark.parametrize("home", (HERE, SELF, LINE))
@pytest.mark.parametrize("settings", (dict(follow=True, start=0.5), dict(wander=0.002), dict(shuffle=True, follow=True),
                                      dict(hunt=3, follow=True), dict(fire=RANDOM_CAMP, follow=True),
                                      dict(birth=RANDOM_CAMP, follow=True), dict(join=7, follow=True, start=0.3)))
def test_the_two_tallies_hold_the_same_and_agree_with_the_row(home, settings):
    rows, sums, camp_sums, faults = run(21, home=home, **settings)
    s, c = named(sums), classes(camp_sums)
    assert faults == 0
    for name in ("fuel", "hunt", "saved"):
        assert s[name] == pytest.approx(c["colder"][name] + c["warmer"][name], rel=1e-9)
    for name in ("steps", "food", "members", "births", "deaths", "hunters", "guest", "heir"):      # whole numbers
        assert s[name] == c["colder"][name] + c["warmer"][name]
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
    assert 0 <= s["heir"] <= s["guest"] <= s["steps"] and (s["guest"] > 0) == (home != HERE and s["moves"] > 0)
    assert (s["heir"] > 0) == (home == LINE and s["moves"] > 0) or settings.get("birth") == RANDOM_CAMP
    assert (s["hunters"] == s["members"]) == (home == HERE)


@pytest.mark.parametrize("home", (SELF, LINE))
@pytest.mark.parametrize("start, state", ((0.0, 0), (0.149, 0), (0.151, 1), (0.249, 1), (0.251, 2), (1.0, 2)))
def test_a_step_counts_for_the_state_of_the_mean_fuel(home, start, state):
    rows, sums, camp_sums, faults = run(22, home=home, start=start, evolve=False, steps=1000, wander=0.01)
    assert (sums[:, 0] > 0).tolist() == [i == state for i in range(3)]
    assert (camp_sums[:, :, 10].sum(axis=1) > 0).tolist() == [i == state for i in range(3)]


@pytest.mark.parametrize("home", (SELF, LINE))
@pytest.mark.parametrize("fuel", (0.0, 0.3, 1.0))
def test_with_the_same_fuel_for_everybody_nothing_goes_together_with_fuel(home, fuel):
    rows, sums, camp_sums, faults = run(24, home=home, start=fuel, evolve=False, follow=fuel > 0, wander=0.002)
    s = named(sums)
    assert s["moves"] > 0 and s["guest"] > 0 and s["fuel"] == pytest.approx(fuel * s["steps"])
    assert abs(s["spread"]) < 1e-6 and all(abs(s["with_" + y]) < 1e-6 for y in MEASURES)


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


@pytest.mark.parametrize("home", (HERE, SELF, LINE))
def test_moves_to_warmer_camps_bring_members_to_the_camps_with_more_fuel(home):
    rows, sums, camp_sums, faults = run(28, home=home, start=0.5, follow=True, steps=20000)
    s, c = named(sums), classes(camp_sums)
    assert faults == 0 and s["moves"] > 100
    assert c["warmer"]["came"] > c["warmer"]["left"] and c["colder"]["left"] > c["colder"]["came"]
    assert slope(s, "arrivals") > 0 and slope(s, "members") > 0        # so arrivals and members rise with own fuel


def test_the_tallies_cover_every_step_also_between_the_rows():
    whole = run(30, home=SELF, follow=True, steps=4000)
    parts = run(30, home=SELF, follow=True, steps=4000, every=500)
    assert np.array_equal(whole[1], parts[1]) and np.array_equal(whole[2], parts[2]) and whole[3] == parts[3] == 0
    half = run(30, home=SELF, follow=True, steps=2000)
    assert (half[1][:, 0].sum() < whole[1][:, 0].sum()) and half[2][:, :, 10].sum() == CAMPS * 2000
