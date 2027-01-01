"""The world here is that of camp_fire_food_at_home unless the fire does not warm everybody, the new rule does what
it says, and what the world counts besides adds up."""

import numpy as np
import pytest

from ecological_models.camp_fire_food_at_home import world as before
from ecological_models.camp_fire_screen.world import CAMPS, G0, OWN, PLACES, PREY_ENERGY, RANDOM_CAMP, SAVE, UPKEEP
from ecological_models.camp_fire_warmth_at_home import world as w
from ecological_models.camp_fire_warmth_at_home.world import (CAMP_SUMS, CLASSES, COLUMNS, HERE, LINE, MEASURES, SELF,
                                                              STATES, SUMS)

K = 1.9 * G0
TOP = SAVE * UPKEEP
RULES = (HERE, SELF, LINE)
SETTINGS = (                               # fire, birth, start fuel, mixed, evolve, follow
    (OWN, OWN, 0.0, False, True, True), (OWN, OWN, 1.0, False, True, True), (RANDOM_CAMP, OWN, 1.0, False, True, True),
    (OWN, RANDOM_CAMP, 1.0, False, True, True), (OWN, RANDOM_CAMP, 0.5, True, False, False),
    (OWN, OWN, 0.5, False, True, False))
MOVES = SUMS.index("moves")
WHOLE = ("steps", "food", "members", "births", "deaths", "hunters", "guest", "heir", "outsider", "born_outsider")


def run(seed, home=HERE, hearth=HERE, start_move=0.0, hunt=0, join=PLACES, wander=0.0, shuffle=False, fire=OWN,
        birth=OWN, start=1.0, mixed=False, evolve=True, follow=False, steps=6000, every=None, places=PLACES):
    """Rows, the sums per state, the sums per state and class, and the faults; one row for the whole run unless
    `every` is given."""
    return w.simulate(seed, K, hunt, 3, places, join, wander, shuffle, fire, birth, start, mixed, evolve, follow, home,
                      hearth, start_move, steps, every or steps)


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
    assert (HERE, SELF, LINE) == (0, 1, 2) == (before.HERE, before.SELF, before.LINE)
    assert COLUMNS == before.COLUMNS and len(COLUMNS) == 23
    assert STATES == ("rare", "between", "common") and CLASSES == ("colder", "warmer")
    assert (w.RARE, w.COMMON) == (0.15, 0.25)
    assert MEASURES == (*before.MEASURES, "fire", "outsider", "born_outsider") and len(MEASURES) == 13
    assert SUMS == (*before.SUMS[:-1], "fire", "with_fire", "outsider", "with_outsider", "born_outsider",
                    "with_born_outsider", "moves")
    assert (w.FOOD, w.HUNT, w.SAVED, w.MEMBERS, w.BIRTHS, w.DEATHS, w.ARRIVALS) == (3, 5, 7, 9, 11, 13, 15)
    assert (w.HUNTERS, w.GUEST, w.HEIR, w.FIRE, w.OUTSIDER, w.BORN_OUTSIDER) == (17, 19, 21, 23, 25, 27)
    assert [SUMS.index(name) for name in ("fire", "outsider", "born_outsider")] == [24, 26, 28]
    assert CAMP_SUMS == (*before.CAMP_SUMS, "fire", "outsider", "born_outsider")
    assert [CAMP_SUMS.index(name) for name in ("fire", "outsider", "born_outsider")] == [16, 17, 18]


def test_what_warms_a_predator():
    """The fire of its camp, or, for an outsider, its own fuel only; never more than the ceiling."""
    assert w._warmth(TOP, 0.03, 0.004, False) == 0.03 and w._warmth(TOP, 0.03, 0.004, True) == 0.004
    assert w._warmth(TOP, 0.09, 0.004, False) == TOP and w._warmth(TOP, 0.09, 0.05, True) == TOP
    assert w._warmth(TOP, 0.03, 0.0, True) == 0.0 and w._warmth(TOP, 0.0, 0.0, False) == 0.0
    assert w._warmth(TOP, G0 * 0.3, G0 * 0.3, True) == w._warmth(TOP, G0 * 0.3, G0 * 0.3, False)   # alone by its fire


def test_the_rule_for_the_hearth_is_that_for_the_ground():
    """A newborn takes the camp it starts in as its hearth, or under LINE its mother's if it starts in her camp; a
    predator that moves takes its hearth along under HERE only."""
    for rule in (HERE, SELF):
        assert before._ground_at_birth(rule, 5, 9, 9) == 9         # the mother is an outsider in camp 9, her hearth is 5
        assert before._ground_at_birth(rule, 5, 9, 10) == 10
    assert before._ground_at_birth(LINE, 5, 9, 9) == 5 and before._ground_at_birth(LINE, 5, 9, 10) == 10
    assert before._ground_after_move(HERE, 5, 12) == 12
    assert before._ground_after_move(SELF, 5, 12) == 5 and before._ground_after_move(LINE, 5, 12) == 5
    assert w._ground_at_birth is before._ground_at_birth and w._ground_after_move is before._ground_after_move


@pytest.mark.parametrize("home", RULES)
@pytest.mark.parametrize("hunt, join, wander, shuffle", ((0, PLACES, 0.0, False), (3, PLACES, 0.0, False),
                                                         (0, 7, 0.0012, False), (1, 9, 0.002, True)))
@pytest.mark.parametrize("setting", SETTINGS)
def test_without_the_rule_the_run_is_that_of_food_at_home(home, hunt, join, wander, shuffle, setting):
    rows, sums, camp_sums, faults = w.simulate(11, K, hunt, 3, PLACES, join, wander, shuffle, *setting, home, HERE,
                                               0.0, 3000, 1000)
    theirs = before.simulate(11, K, hunt, 3, PLACES, join, wander, shuffle, *setting, home, 3000, 1000)
    assert np.array_equal(rows, theirs[0], equal_nan=True) and not np.isnan(column(rows, "fuel")).any()
    shared = len(before.SUMS) - 1                              # every sum of that world but the moves, which are last
    assert np.array_equal(sums[:, :shared], theirs[1][:, :shared]) and np.array_equal(sums[:, MOVES], theirs[1][:, -1])
    assert np.array_equal(camp_sums[:, :, :len(before.CAMP_SUMS)], theirs[2])
    assert sums.shape == (3, len(SUMS)) and camp_sums.shape == (3, 2, len(CAMP_SUMS)) and faults == theirs[3] == 0
    s, c = named(sums), classes(camp_sums)                     # the fire warms everybody: nobody is an outsider
    assert s["fire"] == s["saved"] and s["with_fire"] == s["with_saved"]
    assert s["outsider"] == s["born_outsider"] == s["with_outsider"] == s["with_born_outsider"] == 0
    assert all(c[kind]["fire"] == c[kind]["saved"] and c[kind]["outsider"] == 0 for kind in CLASSES)


@pytest.mark.parametrize("setting", SETTINGS)
def test_where_nobody_moves_the_rules_change_nothing(setting):
    still = (*setting[:5], False)                              # nobody follows, and no random moves
    runs = [w.simulate(12, K, 0, 3, PLACES, PLACES, 0.0, False, *still, home, hearth, 0.0, 3000, 1000)
            for home in RULES for hearth in RULES]
    assert len(runs) == 9
    for other in runs[1:]:
        assert np.array_equal(runs[0][0], other[0], equal_nan=True)
        assert np.array_equal(runs[0][1], other[1]) and np.array_equal(runs[0][2], other[2]) and other[3] == 0
    s = named(runs[0][1])
    assert s["moves"] == 0 and s["outsider"] == 0 and s["fire"] == s["saved"] > 0 or setting[2] == 0.0


@pytest.mark.parametrize("hearth", (SELF, LINE))
def test_the_fire_does_not_warm_a_predator_that_moved_in(hearth):
    """Everybody has the same fuel of 0.3 and nearly everybody moves in every step; with no places for newborns
    nobody is born, and in 20 steps nobody starves. So after the first step nearly every predator is an outsider,
    and is saved what its own fuel gives (0.3 of G0) whatever the fire of its camp is; a fire of seven or more
    would give over 2 of G0."""
    rows, sums, camp_sums, faults = run(13, hearth=hearth, wander=1.0, start=0.3, evolve=False, steps=20, places=0)
    s = named(sums)
    assert faults == 0 and s["births"] == s["deaths"] == 0 and s["steps"] == 7 * CAMPS * 20
    assert s["moves"] > 0.8 * s["steps"] and s["outsider"] > 0.9 * (s["steps"] - 7 * CAMPS) and s["born_outsider"] == 0
    inside = s["steps"] - s["outsider"]
    assert s["fire"] > 2.2 * G0 * s["steps"]                   # the fires burn as before
    assert 0.3 * G0 * s["steps"] <= s["saved"] <= 0.3 * G0 * s["outsider"] + TOP * inside
    assert s["saved"] < 0.25 * s["fire"] and s["guest"] == 0   # home is HERE: the hunt goes along


def test_the_same_moves_with_and_without_the_rule_while_nobody_is_born_or_dies():
    """Warmth changes energy only, and energy changes births and deaths only. With no places for newborns, and for
    as long as nobody starves, the draws are the same under every rule for the hearth: the same moves, the same
    fires, the same food. Only the warmth differs, by what the outsiders miss."""
    kept = dict(start_move=1.0, wander=0.2, start=0.5, mixed=True, evolve=False, steps=20, places=0)
    here, self_, line = (named(run(16, hearth=rule, **kept)[1]) for rule in RULES)
    assert here["deaths"] == 0 and here["moves"] > 3_000
    for other in (self_, line):
        assert all(other[name] == here[name] for name in SUMS
                   if name not in ("saved", "with_saved", "outsider", "with_outsider"))
        assert other["fire"] == here["fire"] == here["saved"] and 0 < other["saved"] < here["saved"]
        assert other["outsider"] > 0.5 * here["steps"] and here["outsider"] == 0
    assert self_["saved"] == line["saved"] and self_["outsider"] == line["outsider"]       # nobody is born


def test_a_predator_moves_by_the_fires_whether_or_not_they_warm_it():
    """Following alone (no random moves), fixed at 1 for everybody: the moves are the same with and without the
    rule, though under the rule a move to a warmer fire costs the mover the warmth it had."""
    kept = dict(start_move=1.0, start=0.5, mixed=True, evolve=False, steps=30, places=0)
    here, self_ = (named(run(17, hearth=rule, **kept)[1]) for rule in (HERE, SELF))
    assert here["deaths"] == 0 and here["moves"] == self_["moves"] > 100 and here["fire"] == self_["fire"]
    assert self_["outsider"] > 0 and self_["saved"] < here["saved"]
    none = named(run(17, hearth=SELF, start_move=0.0, start=0.5, mixed=True, evolve=False, steps=30, places=0)[1])
    assert none["moves"] == 0 and none["outsider"] == 0


def test_following_held_fixed_stays_where_it_starts():
    rows = run(18, start_move=1.0, start=0.5, steps=3000, every=1000)[0]       # fuel evolves, following cannot
    assert (column(rows, "move") == 1.0).all() and (column(rows, "moves") > 0).all()
    rows = run(18, start_move=0.25, start=0.5, steps=3000, every=1000)[0]
    assert (column(rows, "move") == 0.25).all()
    evolving = run(18, start_move=1.0, follow=True, start=0.5, steps=3000, every=1000)[0]
    assert (column(evolving, "move") < 1.0).all() and (column(evolving, "move") > 0.5).all()   # mutation lowers it


def test_outsiders_under_self_all_moved_themselves_and_under_line_some_were_born_outsiders():
    kept = named(run(15, hearth=SELF, wander=0.01, start=0.5, steps=8000)[1])
    assert kept["moves"] > 10_000 and kept["outsider"] > 0.3 * kept["steps"] and kept["born_outsider"] == 0
    line = named(run(15, hearth=LINE, wander=0.01, start=0.5, steps=8000)[1])
    assert line["outsider"] > kept["outsider"] and 0.2 * line["outsider"] < line["born_outsider"] < line["outsider"]
    assert kept["saved"] < kept["fire"] and line["saved"] < line["fire"]
    assert kept["guest"] == line["guest"] == 0                 # home is HERE in both


def test_with_the_same_rule_for_both_the_outsiders_are_the_guests():
    for rule in (SELF, LINE):
        s = named(run(19, home=rule, hearth=rule, wander=0.01, start=0.5, steps=6000)[1])
        assert s["outsider"] == s["guest"] > 0 and s["with_outsider"] == s["with_guest"]
        assert s["born_outsider"] == s["heir"] and (s["heir"] > 0) == (rule == LINE)
    mixed = named(run(19, home=SELF, hearth=LINE, wander=0.01, start=0.5, steps=6000)[1])
    assert mixed["outsider"] > mixed["guest"] > 0 and mixed["heir"] == 0 < mixed["born_outsider"]
    alone = named(run(19, home=HERE, hearth=SELF, wander=0.01, start=0.5, steps=6000)[1])
    assert alone["guest"] == 0 < alone["outsider"] and alone["hunters"] == alone["members"]


def test_the_fire_warms_those_that_moved_in_less_and_the_others_as_before():
    """Everybody has the same fuel of 0.5 and predators move at random about once in a life. The warmth per
    predator-step falls by what the outsiders miss: a fire of about eight gives 4 of G0, their own fuel 0.5."""
    here = named(run(20, hearth=HERE, wander=0.01, start=0.5, evolve=False, steps=8000)[1])
    rule = named(run(20, hearth=SELF, wander=0.01, start=0.5, evolve=False, steps=8000)[1])
    share = rule["outsider"] / rule["steps"]
    assert 0.3 < share < 0.8 and here["outsider"] == 0
    missed = (rule["fire"] - rule["saved"]) / rule["outsider"]         # per outsider-step
    assert 3.0 * G0 < missed < 5.0 * G0 and rule["saved"] / rule["steps"] < 0.8 * here["saved"] / here["steps"]


def test_with_a_random_fire_an_outsider_keeps_the_warmth_of_its_own_fuel_only():
    """The warmth a helper would give its camp goes to a random camp. A member gets what lands in its camp and its
    own; an outsider its own only."""
    kept = dict(fire=RANDOM_CAMP, start_move=1.0, wander=0.2, start=0.5, evolve=False, steps=20, places=0)
    here, rule = (named(run(23, hearth=h, **kept)[1]) for h in (HERE, SELF))
    assert here["moves"] == rule["moves"] > 3_000 and here["fire"] == rule["fire"] == here["saved"]
    inside = rule["steps"] - rule["outsider"]
    assert 0.5 * G0 * rule["steps"] <= rule["saved"] <= 0.5 * G0 * rule["outsider"] + TOP * inside
    assert rule["outsider"] > 0.5 * rule["steps"] and rule["saved"] < 0.5 * here["saved"]


@pytest.mark.parametrize("home, hearth", ((HERE, HERE), (SELF, HERE), (HERE, SELF), (SELF, SELF), (SELF, LINE),
                                          (LINE, LINE)))
@pytest.mark.parametrize("settings", (dict(follow=True, start=0.5), dict(wander=0.002), dict(shuffle=True, follow=True),
                                      dict(hunt=3, follow=True), dict(fire=RANDOM_CAMP, follow=True),
                                      dict(birth=RANDOM_CAMP, follow=True), dict(join=7, follow=True, start=0.3),
                                      dict(start_move=1.0, start=0.5)))
def test_the_two_tallies_hold_the_same_and_agree_with_the_row(home, hearth, settings):
    rows, sums, camp_sums, faults = run(21, home=home, hearth=hearth, **settings)
    s, c = named(sums), classes(camp_sums)
    assert faults == 0
    for name in ("fuel", "hunt", "saved", "fire"):
        assert s[name] == pytest.approx(c["colder"][name] + c["warmer"][name], rel=1e-9)
    for name in WHOLE:                                         # whole numbers
        assert s[name] == c["colder"][name] + c["warmer"][name]
    for i in range(3):                                         # and in every state apart
        assert sums[i, 0] == camp_sums[i, :, 0].sum() and sums[i, MOVES] == camp_sums[i, :, 8].sum()
        assert sums[i, MOVES] == camp_sums[i, :, 9].sum()
        assert -1e-9 <= sums[i, 3] <= sums[i, 2] + 1e-9        # the spread is a sum of squares about a mean
        assert sums[i, SUMS.index("fire")] >= sums[i, SUMS.index("saved")]     # no outsider is warmed above its fire
        assert (camp_sums[i, :, 16] >= camp_sums[i, :, 4]).all()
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
    assert 0 <= s["born_outsider"] <= s["outsider"] <= s["steps"]
    assert (s["outsider"] > 0) == (hearth != HERE and s["moves"] > 0) and (s["fire"] == s["saved"]) == (hearth == HERE)
    assert (s["born_outsider"] > 0) == (hearth == LINE and s["moves"] > 0) or settings.get("birth") == RANDOM_CAMP
    assert (s["hunters"] == s["members"]) == (home == HERE)


@pytest.mark.parametrize("hearth", (SELF, LINE))
@pytest.mark.parametrize("start, state", ((0.0, 0), (0.149, 0), (0.151, 1), (0.249, 1), (0.251, 2), (1.0, 2)))
def test_a_step_counts_for_the_state_of_the_mean_fuel(hearth, start, state):
    rows, sums, camp_sums, faults = run(22, home=SELF, hearth=hearth, start=start, evolve=False, steps=1000,
                                        wander=0.01)
    assert (sums[:, 0] > 0).tolist() == [i == state for i in range(3)]
    assert (camp_sums[:, :, 10].sum(axis=1) > 0).tolist() == [i == state for i in range(3)]


@pytest.mark.parametrize("hearth", (SELF, LINE))
@pytest.mark.parametrize("fuel", (0.0, 0.3, 1.0))
def test_with_the_same_fuel_for_everybody_nothing_goes_together_with_fuel(hearth, fuel):
    rows, sums, camp_sums, faults = run(24, home=SELF, hearth=hearth, start=fuel, evolve=False, follow=fuel > 0,
                                        wander=0.002)
    s = named(sums)
    assert s["moves"] > 0 and s["outsider"] > 0 and s["fuel"] == pytest.approx(fuel * s["steps"])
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


@pytest.mark.parametrize("home, hearth", ((HERE, HERE), (SELF, SELF), (SELF, LINE)))
def test_moves_to_warmer_camps_bring_members_to_the_camps_with_more_fuel(home, hearth):
    """Following held at 1, so that predators move whatever the rule does to those that move."""
    rows, sums, camp_sums, faults = run(28, home=home, hearth=hearth, start=0.5, start_move=1.0, steps=20000)
    s, c = named(sums), classes(camp_sums)
    assert faults == 0 and s["moves"] > 100
    assert c["warmer"]["came"] > c["warmer"]["left"] and c["colder"]["left"] > c["colder"]["came"]
    assert slope(s, "arrivals") > 0 and slope(s, "members") > 0        # so arrivals and members rise with own fuel


def test_the_tallies_cover_every_step_also_between_the_rows():
    whole = run(30, home=SELF, hearth=SELF, follow=True, steps=4000)
    parts = run(30, home=SELF, hearth=SELF, follow=True, steps=4000, every=500)
    assert np.array_equal(whole[1], parts[1]) and np.array_equal(whole[2], parts[2]) and whole[3] == parts[3] == 0
    half = run(30, home=SELF, hearth=SELF, follow=True, steps=2000)
    assert (half[1][:, 0].sum() < whole[1][:, 0].sum()) and half[2][:, :, 10].sum() == CAMPS * 2000
