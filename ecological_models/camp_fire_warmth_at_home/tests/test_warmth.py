"""The slopes, the registered tests, the verdict rule, the checks on the runs on file, the seeds, the one-run rule
and a dry run."""

import json
import math

import numpy as np
import pytest

from ecological_models.camp_fire_screen.world import CAMPS, G0, OWN, PLACES, RANDOM_CAMP, UPKEEP
from ecological_models.camp_fire_warmth_at_home import run_warmth as rw
from ecological_models.camp_fire_warmth_at_home import world as w
from ecological_models.camp_fire_warmth_at_home.world import (CAMP_SUMS, CLASSES, COLUMNS, HERE, LINE, MEASURES, SELF,
                                                              STATES, SUMS)

NAN = float("nan")
ROWS = rw.STEPS // rw.EVERY
RULED = (rw.BOTH, rw.BOTH_FIRE, rw.BOTH_BIRTH, rw.FIXED_BOTH)              # a mover keeps its ground and its hearth
FUEL = {rw.STILL: 0.55, rw.WARM: 0.01, rw.HOME: 0.3, rw.BOTH: 0.5, rw.BOTH_FIRE: 0.01, rw.BOTH_BIRTH: 0.02,
        rw.COLD: 0.45, rw.LINEAGE: 0.45, rw.FIXED_HOME: 0.3, rw.FIXED_BOTH: 0.5}
FALLEN = {(rw.HOME, 0.0): 12, (rw.FIXED_HOME, 0.0): 12}        # where newcomers only hunt at home: lost in 12 runs
RATE = {rw.STILL: 0.0, rw.WARM: 0.0005, rw.HOME: 0.002, rw.BOTH: 0.002, rw.BOTH_FIRE: 0.001, rw.BOTH_BIRTH: 0.001,
        rw.COLD: 0.002, rw.LINEAGE: 0.002, rw.FIXED_HOME: 0.004, rw.FIXED_BOTH: 0.004}
CROWDED = dict(food=-0.03, warmth=0.013, arrivals=0.002)       # the food lost is above the warmth
SPARED = dict(food=-0.002, warmth=0.013, arrivals=0.002, hunters=0.5, guests=0.3)      # the warmth is as low
WARMED = dict(food=-0.002, warmth=0.03, fire=0.02, arrivals=0.002, hunters=0.5, guests=0.3, outsiders=0.3, guest=-0.2,
              outsider=-0.2, missed=0.002)                     # the outsiders are the guests, and have less fuel
SLOPES = {rw.STILL: dict(food=-0.02, warmth=0.03, arrivals=0.0, moves=0.0), rw.WARM: CROWDED, rw.HOME: SPARED,
          rw.FIXED_HOME: SPARED, **{arm: WARMED for arm in RULED},
          rw.COLD: dict(food=-0.03, warmth=0.05, fire=0.02, arrivals=0.002, outsiders=0.3, outsider=-0.2, missed=0.002),
          rw.LINEAGE: dict(WARMED, guests=0.2, guest=-0.1, born=0.1)}
MEANS = {"food": 0.14, "hunt": 0.14, "saved": 0.001, "members": 8.0, "births": 0.007, "deaths": 0.007,
         "arrivals": 0.0}
LOST = "with moves to warmer camps helping is lost"
STAYS = "without moves helping arises and stays"
S_CHECKS, S_LOST = "test arm: the screen's four checks", "test arm: helping is lost"
S_ABOVE = "test arm: fuel from everybody helping higher than where newcomers only hunt at home"
S_OFTEN = "test arm: predators move at least as often as where newcomers only hunt at home"
C_TEST, C_LOST = "the rule for warmth alone: test W", "the rule for warmth alone: helping is lost"
L_TEST, L_LOST = "offspring not warmed either: test W", "offspring not warmed either: helping is lost"
F_MISSES = "following held fixed: where newcomers only hunt at home helping does not arise and stay"
F_TEST, F_LOST = "following held fixed: test W", "following held fixed: helping is lost"
S_SLOPES, C_SLOPES = "test arm: the slopes where helping is rare", "the rule for warmth alone: the slopes where helping is rare"
L_SLOPES = "offspring not warmed either: the slopes where helping is rare"
F_SLOPES = "following held fixed: the slopes where helping is rare"


def sums_for(food=-0.03, warmth=0.013, arrivals=0.002, members=2.0, hunters=None, steps=5e6, mean=0.01, spread=0.004,
             moves=100.0, caught=None, births=-0.001, deaths=0.001, guests=0.0, heirs=0.0, guest=0.0, fire=None,
             outsiders=0.0, born=0.0, outsider=0.0, missed=0.0):
    """Sums of one state, in the order of SUMS, that give these slopes on own fuel (`caught`: the slope of the food
    as caught, by default that of the hunt; `hunters`: the slope of the hunters on the ground, by default that of the
    members, with the same mean; `guest`, `outsider`: the slopes of being one; `fire`: the slope of what the fire
    would give, by default that of the warmth). `guests`, `heirs`, `outsiders`, `born`: their shares of the
    predator-steps (`born`: outsiders born as such). `missed`: what the fires would give above the warmth, per
    predator-step."""
    slopes = {"food": food if caught is None else caught, "hunt": food, "saved": warmth, "members": members,
              "births": births, "deaths": deaths, "arrivals": arrivals,
              "hunters": members if hunters is None else hunters, "guest": guest, "heir": 0.0,
              "fire": warmth if fire is None else fire, "outsider": outsider, "born_outsider": 0.0}
    means = {**MEANS, "hunters": MEANS["members"] if hunters is None else 7.5, "guest": guests, "heir": heirs,
             "fire": MEANS["saved"] + missed, "outsider": outsiders, "born_outsider": born}
    s = {"steps": steps, "fuel": steps * mean, "fuel2": steps * (spread + mean ** 2), "spread": steps * spread,
         "moves": moves}
    for name, level in means.items():                          # the whole numbers are whole, as in a run
        s[name] = float(round(steps * level)) if name in rw.COUNTS else steps * level
        s["with_" + name] = steps * spread * slopes[name]
    return [s[name] for name in SUMS]


def tallies(rare):
    """The two tallies of a made-up run: everything in the state where helping is rare, in the colder camps."""
    s = dict(zip(SUMS, rare))
    colder = {**{name: s[name] for name in (*rw.FLOATS, *rw.COUNTS)}, "left": s["moves"], "came": s["moves"],
              "camps": float(CAMPS * rw.STEPS), "camp_members": s["steps"], "camp_prey": 20.0 * CAMPS * rw.STEPS}
    none, no_camp = [0.0] * len(SUMS), [0.0] * len(CAMP_SUMS)
    return {"sums": {"rare": rare, "between": none, "common": none},
            "camp sums": {"rare": {"colder": [colder[name] for name in CAMP_SUMS], "warmer": no_camp},
                          "between": {kind: no_camp for kind in CLASSES},
                          "common": {kind: no_camp for kind in CLASSES}}}


def one(arm, start, fuel, died=False, rate=None, **slopes):
    follow, start_move = rw.settings_of(arm)[4:]
    rate = RATE[arm] if rate is None else rate
    moves, move = [rate] * ROWS, 0.8 if follow else start_move
    return {"arm": arm, "start": start, "died out": died, "fuel": fuel, "rows": ROWS, "values after the last row": 0,
            "faults": 0, "highest move": move, "lowest move": move, "most moves": rate, "moves over time": moves,
            "fuel over time": [fuel] * ROWS, "move over time": [move] * ROWS,
            "most turned away": 0.0001 if rw.moving(arm) else 0.0, "largest camp ever": 14.0,
            **{k: 1.0 for k in rw.ARM_FIELDS if k not in ("fuel", "moves", "move")}, "moves": rate, "move": move,
            **tallies(sums_for(**{**SLOPES[arm], **slopes}))}


def runs(fuel=None, low=None, high=None, died=None, values=None, slopes=None, rates=None, step=0.001):
    """Rows of every arm. `fuel`: fuel per arm (default FUEL). `low`: {(arm, start): n} runs of that arm fall to 0.1
    (by default the 12 of FALLEN, where newcomers only hunt at home); `high`: the same, n runs at 0.3; `died`: n runs
    die out; `values`: {(arm, start): the fuel of each run}; `slopes`: {(arm, start): (n, slopes)} the first n runs
    of that arm and start get these slopes; `rates`: {(arm, start): the moves per predator-step of every run}.
    Within an arm the runs differ by `step`, so that a comparison has no ties."""
    level = {**FUEL, **(fuel or {})}
    low = {**FALLEN, **(low or {})}
    high, died, values, slopes, rates = (x or {} for x in (high, died, values, slopes, rates))
    ev = []
    for arm in rw.ARMS:
        for st in rw.STARTS:
            for s in range(rw.SEEDS):
                value = level[arm] + step * s if 0.2 < level[arm] < 0.6 else level[arm]
                if s < low.get((arm, st), 0):
                    value = 0.1
                if s < high.get((arm, st), 0):
                    value = 0.3
                if (arm, st) in values:
                    value = values[arm, st][s]
                n, other = slopes.get((arm, st), (0, {}))
                ev.append(one(arm, st, value, died=s < died.get((arm, st), 0), rate=rates.get((arm, st)),
                              **(other if s < n else {})))
    return ev


def verdict(**settings):
    tests = rw.tests_of(rw.table_of(runs(**settings)))
    return rw.verdict_of(tests), tests


def test_the_arms_and_their_settings():
    assert list(rw.ARMS) == [
        "no moves", "moves", "moves, newcomers hunt at home",
        "moves, newcomers hunt at home and are warmed by their own fuel only",
        "moves, newcomers hunt at home and are warmed by their own fuel only, random fire",
        "moves, newcomers hunt at home and are warmed by their own fuel only, random birth",
        "moves, newcomers are warmed by their own fuel only",
        "moves, newcomers hunt at home, they and their offspring are warmed by their own fuel only",
        "following held fixed, newcomers hunt at home",
        "following held fixed, newcomers hunt at home and are warmed by their own fuel only"]
    # home, hearth, fire, birth, following can evolve, the trait for following at the start
    assert rw.settings_of(rw.STILL) == (HERE, HERE, OWN, OWN, False, 0.0)
    assert rw.settings_of(rw.WARM) == (HERE, HERE, OWN, OWN, True, 0.0)
    assert rw.settings_of(rw.HOME) == (SELF, HERE, OWN, OWN, True, 0.0)
    assert rw.settings_of(rw.BOTH) == (SELF, SELF, OWN, OWN, True, 0.0)
    assert rw.settings_of(rw.BOTH_FIRE) == (SELF, SELF, RANDOM_CAMP, OWN, True, 0.0)
    assert rw.settings_of(rw.BOTH_BIRTH) == (SELF, SELF, OWN, RANDOM_CAMP, True, 0.0)
    assert rw.settings_of(rw.COLD) == (HERE, SELF, OWN, OWN, True, 0.0)
    assert rw.settings_of(rw.LINEAGE) == (SELF, LINE, OWN, OWN, True, 0.0)
    assert rw.settings_of(rw.FIXED_HOME) == (SELF, HERE, OWN, OWN, False, 1.0)
    assert rw.settings_of(rw.FIXED_BOTH) == (SELF, SELF, OWN, OWN, False, 1.0)
    assert [arm for arm in rw.ARMS if not rw.moving(arm)] == [rw.STILL]
    assert rw.AGAINST == {rw.BOTH: rw.HOME, rw.COLD: rw.WARM, rw.LINEAGE: rw.HOME, rw.FIXED_BOTH: rw.FIXED_HOME}
    for arm, other in rw.AGAINST.items():                      # the two differ in the rule for the hearth only
        assert rw.settings_of(arm)[1] != HERE == rw.settings_of(other)[1]
        assert rw.settings_of(arm)[:1] + rw.settings_of(arm)[2:] == rw.settings_of(other)[:1] + rw.settings_of(other)[2:]


def test_every_registered_run_has_its_own_seed():
    seeds = [rw.seed_of(*job) for job in rw.jobs_of()]
    assert len(seeds) == 10 * 2 * 20 == 400 and len(set(seeds)) == 400
    assert 6_900_000 <= min(seeds) and max(seeds) < 7_000_000


def test_cost_bars_and_sizes_are_the_registered_ones():
    assert rw.COST == pytest.approx(1.8976, abs=1e-4) and rw.PRICE == pytest.approx(1.8976 * G0, rel=1e-4)
    assert rw.LOOK_RANGE == 3 and PLACES == 14
    assert (rw.SEEDS, rw.NEED, rw.KEPT, rw.LOST, rw.P_BAR, rw.GAP) == (20, 18, 0.25, 0.15, 0.01, 0.10)
    assert (rw.STEPS, rw.EVERY, rw.MIN_STEPS, rw.MIN_SPREAD) == (200_000, 5_000, 1_000_000, 1e-6)
    assert list(rw.SLOPES) == ["food", "food as caught", "warmth", "fire", "members", "hunters", "guest", "outsider",
                               "births", "deaths", "arrivals"]
    assert set(rw.SLOPES.values()) == set(MEASURES) - {"heir", "born_outsider"}
    assert set(rw.FLOATS) | set(rw.COUNTS) == (set(SUMS) & set(CAMP_SUMS)) and not set(rw.FLOATS) & set(rw.COUNTS)
    assert len(rw.READINGS) == 5


def test_the_code_is_the_registered_code():
    assert rw.REGISTERED.read_text().strip() == rw.experiment_hash()


def test_the_margin_for_two_sums_of_the_same_numbers_is_above_what_rounding_can_do():
    n, u = CAMPS * PLACES * rw.STEPS, 2.0 ** -53               # the most predator-steps a run can have
    one_tally = n * u / (1 - n * u)
    assert n == 403_200_000 and 2 * one_tally / (1 - one_tally) < 9e-8 < rw.MARGIN == 1e-7
    assert rw.close(1.34e8, 1.34e8 * (1 + 1.12e-9))            # what stopped the verdict stage of the crowding check
    assert rw.close(1.34e8, 1.34e8 * (1 + 9e-8)) and not rw.close(1.34e8, 1.34e8 * (1 + 2e-7))
    assert rw.close(0.0, 9e-8) and not rw.close(0.0, 2e-7)     # a sum below 1: against 1
    assert not rw.close(NAN, NAN) and not rw.close(1.0, float("inf"))
    # the spread of a step is a difference of two sums over at most 14 x 144 predators, added up over the steps: off
    # by less than (3 x 2016 + 200,000) u of the sum of squares, far below the margin taken of that sum
    assert (3 * PLACES * CAMPS + rw.STEPS) * u < 1e-10 < rw.MARGIN


def test_slopes_match_a_hand_count(monkeypatch):
    """Two steps of three predators each by hand, against a least-squares line with a level per step."""
    monkeypatch.setattr(rw, "MIN_STEPS", 6)
    fuel = [np.array([0.0, 0.5, 1.0]), np.array([0.2, 0.0, 0.0])]
    y = {"food": [np.array([5.0, 0.0, 0.0]), np.array([5.0, 0.0, 5.0])],
         "hunt": [np.array([0.16, 0.12, 0.08]), np.array([0.20, 0.25, 0.24])],
         "saved": [np.array([0.0, 0.006, 0.013]), np.array([0.003, 0.0, 0.001])],
         "members": [np.array([7.0, 11, 14]), np.array([9.0, 6, 8])],
         "births": [np.array([1.0, 0, 0]), np.array([0.0, 1, 0])],
         "deaths": [np.array([0.0, 0, 1]), np.array([0.0, 0, 0])],
         "arrivals": [np.array([-1.0, 1, 2]), np.array([1.0, 0, -1])],
         "hunters": [np.array([7.0, 8, 6]), np.array([9.0, 6, 7])],
         "guest": [np.array([0.0, 1, 1]), np.array([0.0, 0, 1])],
         "heir": [np.array([0.0, 0, 1]), np.array([0.0, 0, 0])],
         "fire": [np.array([0.02, 0.006, 0.013]), np.array([0.003, 0.01, 0.001])],
         "outsider": [np.array([1.0, 0, 0]), np.array([0.0, 1, 0])],
         "born_outsider": [np.array([1.0, 0, 0]), np.array([0.0, 0, 0])]}
    tally = np.zeros(len(SUMS))
    for step in range(2):
        now = [3.0, fuel[step].sum(), (fuel[step] ** 2).sum()]
        for name in MEASURES:
            now += [y[name][step].sum(), (fuel[step] * y[name][step]).sum()]
        w._add_step(tally, np.array(now))
    out = rw.slopes_of(tally.tolist())
    centred = np.concatenate([f - f.mean() for f in fuel])
    line = {name: np.polyfit(centred, np.concatenate([v - v.mean() for v in values]), 1)[0]
            for name, values in y.items()}
    assert out["food"] == pytest.approx(line["hunt"]) and out["food as caught"] == pytest.approx(line["food"])
    assert out["warmth"] == pytest.approx(line["saved"]) and out["members"] == pytest.approx(line["members"])
    assert out["births"] == pytest.approx(line["births"]) and out["deaths"] == pytest.approx(line["deaths"])
    assert out["arrivals"] == pytest.approx(line["arrivals"]) and out["arrivals"] > 0
    assert out["hunters"] == pytest.approx(line["hunters"]) and out["hunters"] < out["members"]
    assert out["guest"] == pytest.approx(line["guest"])
    assert out["fire"] == pytest.approx(line["fire"]) and out["fire"] < out["warmth"]
    assert out["outsider"] == pytest.approx(line["outsider"]) and out["outsider"] < 0
    assert out["food and warmth"] == pytest.approx(line["hunt"] + line["saved"])
    assert out["net"] == pytest.approx(line["hunt"] + line["saved"] - rw.PRICE)
    assert out["net / cost"] == pytest.approx(out["net"] / rw.PRICE) and out["food / cost"] == out["food"] / rw.PRICE
    assert out["fire / cost"] == out["fire"] / rw.PRICE
    assert out["steps"] == 6 and out["fuel"] == pytest.approx(np.concatenate(fuel).mean())
    assert out["spread"] == pytest.approx((centred ** 2).mean())
    assert out["members around a predator"] == pytest.approx(55 / 6)
    assert out["hunters on its ground"] == pytest.approx(43 / 6)
    assert out["share of guests"] == pytest.approx(3 / 6) and out["share of outsiders"] == pytest.approx(2 / 6)
    assert out["share born as outsiders"] == pytest.approx(1 / 6)
    assert out["warmth per step"] == pytest.approx(0.023 / 6) and out["warmth the fire would give"] == pytest.approx(0.053 / 6)
    assert out["warmth an outsider misses"] == pytest.approx(0.03 / 2)         # 0.02 and 0.01, over two outsider-steps


def test_made_up_sums_give_the_slopes_asked_for():
    out = rw.slopes_of(sums_for(food=-0.03, warmth=0.013, arrivals=0.002, caught=-0.02, hunters=0.5, guests=0.3,
                                heirs=0.1, guest=0.2, fire=0.01, outsiders=0.4, born=0.05, outsider=-0.3,
                                missed=0.002))
    assert out["food"] == pytest.approx(-0.03) and out["warmth"] == pytest.approx(0.013)
    assert out["arrivals"] == pytest.approx(0.002) and out["food as caught"] == pytest.approx(-0.02)
    assert out["members"] == pytest.approx(2.0) and out["food and warmth"] == pytest.approx(-0.017)
    assert out["hunters"] == pytest.approx(0.5) and out["guest"] == pytest.approx(0.2)
    assert out["fire"] == pytest.approx(0.01) and out["outsider"] == pytest.approx(-0.3)
    assert out["share of guests"] == pytest.approx(0.3) and out["share of outsiders"] == pytest.approx(0.4)
    assert out["share born as outsiders"] == pytest.approx(0.05)
    assert out["hunters on its ground"] == pytest.approx(7.5) and out["members around a predator"] == pytest.approx(8)
    assert out["warmth per step"] == pytest.approx(0.001) and out["warmth the fire would give"] == pytest.approx(0.003)
    assert out["warmth an outsider misses"] == pytest.approx(0.002 / 0.4)
    assert math.isnan(rw.slopes_of(sums_for())["warmth an outsider misses"])               # no outsiders


def test_no_slope_with_too_few_steps_or_with_hardly_any_spread_of_fuel():
    few = rw.slopes_of(sums_for(steps=rw.MIN_STEPS - 1))
    assert few["steps"] == rw.MIN_STEPS - 1 and few["fuel"] == pytest.approx(0.01)
    assert few["spread"] == pytest.approx(0.004) and few["share of guests"] == 0 == few["share of outsiders"]
    assert all(math.isnan(few[k]) for k in (*rw.SLOPES, "food and warmth", "net", "net / cost", "food / cost"))
    assert math.isfinite(rw.slopes_of(sums_for(steps=rw.MIN_STEPS))["net"])
    flat = rw.slopes_of(sums_for(spread=rw.MIN_SPREAD / 2))
    assert flat["spread"] == pytest.approx(rw.MIN_SPREAD / 2) and all(math.isnan(flat[k]) for k in rw.SLOPES)
    assert math.isfinite(rw.slopes_of(sums_for(spread=rw.MIN_SPREAD * 1.01))["food"])
    nothing = rw.slopes_of([0.0] * len(SUMS))
    assert nothing["steps"] == 0 and math.isnan(nothing["fuel"]) and math.isnan(nothing["net"])
    assert math.isnan(nothing["spread"]) and math.isnan(nothing["share of outsiders"])


def test_pooled_slopes_add_the_sums_of_the_runs_that_did_not_die_out():
    other = dict(food=-0.1, warmth=0.0, steps=1.5e7)
    ev = runs(slopes={(rw.STILL, 0.0): (5, other)})
    pooled = rw.table_of(ev)["slopes, runs pooled"][rw.STILL]
    weight = 5 * 1.5e7 / (5 * 1.5e7 + 15 * 5e6)                # same mean and spread of fuel: weighted by the steps
    assert pooled["from 0"]["rare"]["food"] == pytest.approx(weight * -0.1 + (1 - weight) * -0.02)
    assert pooled["from 0"]["rare"]["steps"] == 5 * 1.5e7 + 15 * 5e6
    assert pooled["from 1"]["rare"]["food"] == pytest.approx(-0.02)
    assert math.isnan(pooled["from 0"]["common"]["food"]) and pooled["from 0"]["common"]["steps"] == 0
    assert pooled["both starts"]["rare"]["steps"] == 5 * 1.5e7 + 35 * 5e6
    gone = rw.table_of(runs(slopes={(rw.STILL, 0.0): (5, other)}, died={(rw.STILL, 0.0): 5}))
    assert gone["slopes, runs pooled"][rw.STILL]["from 0"]["rare"]["food"] == pytest.approx(-0.02)
    assert rw.pooled([one(rw.STILL, 0.0, 0.5, died=True)], "rare") == [0.0] * len(SUMS)
    per_run = rw.table_of(ev)["slopes per run, helping rare"][rw.STILL + ", from 0"]
    assert len(per_run) == 20 and per_run[0]["food"] == pytest.approx(-0.1)
    assert per_run[5]["food"] == pytest.approx(-0.02)


def test_the_registered_tests_and_the_verdict():
    result, tests = verdict()
    assert result == "PASSED"
    assert tests["reference"] == {STAYS: True, LOST: True, rw.LOWER: True, rw.MISSES: True, "holds": True}
    assert tests[rw.TEST_W] == {
        rw.ARISES: True, rw.HIGHER: True, rw.MOVING: True, "holds": True, "kept runs from 0 and 1": [20, 20],
        "set against": rw.HOME, rw.MOVING_RUNS: [20, 20], rw.KEPT_RATES: [pytest.approx(0.002)] * 2,
        "rate of moves over all runs, from 0 and 1": [pytest.approx(0.002)] * 2,
        "rate of moves in the arm with moves, from 0 and 1": [pytest.approx(0.0005)] * 2}
    assert rw.table_of(runs())["kept runs from 0 and 1"][rw.HOME] == [8, 20]       # what the reference asks of it


SPLIT = [0.26] * 18 + [0.0] * 2                                # kept in 18 runs, with a mean of 0.234
NEAR = [0.26] * 17 + [0.0] * 3                                 # kept in 17 runs, with a mean of 0.221


@pytest.mark.parametrize("settings, failing", (
    ({"low": {(rw.BOTH, 0.0): 3}}, rw.ARISES),
    ({"low": {(rw.BOTH, 1.0): 3}}, rw.ARISES),
    ({"values": {(rw.BOTH, 0.0): SPLIT, (rw.HOME, 0.0): NEAR}}, rw.HIGHER),    # kept in one run more: no difference
    ({"rates": {(rw.BOTH, 0.0): 0.0004}}, rw.MOVING),          # fewer moves than in the arm with moves and no new rule
    ({"rates": {(rw.BOTH, 1.0): 0.0004}}, rw.MOVING),
    ({"rates": {(rw.BOTH, 1.0): 0.0, (rw.WARM, 1.0): 0.0}}, rw.MOVING),        # as many as there, but none at all
    ({"rates": {(rw.BOTH, 0.0): NAN}}, rw.MOVING)))
def test_what_fails_test_w(settings, failing):
    result, tests = verdict(**settings)
    assert result == "NOT PASSED" and tests["reference"]["holds"]
    assert not tests[rw.TEST_W][failing] and not tests[rw.TEST_W]["holds"]
    # that part and the whole, no other; but where helping is kept in 17 runs, it is kept with moves in at most 17
    assert sum(v is False for v in tests[rw.TEST_W].values()) == (3 if failing == rw.ARISES else 2)
    assert tests[rw.TEST_W][rw.MOVING] == (failing == rw.HIGHER)


def test_the_bars_of_test_w():
    assert verdict(low={(rw.BOTH, 0.0): 2, (rw.BOTH, 1.0): 2})[0] == "PASSED"      # 18 of 20 from each start
    bar = rw.table_of(runs())[rw.RATES][rw.WARM]               # the mean of the 20 runs of the arm with moves
    assert bar == [pytest.approx(0.0005)] * 2
    assert verdict(rates={(rw.BOTH, 0.0): bar[0], (rw.BOTH, 1.0): bar[1]})[0] == "PASSED"      # as many moves: counts
    assert verdict(rates={(rw.BOTH, 0.0): bar[0] - 1e-9})[0] == "NOT PASSED"
    assert verdict(rates={(rw.BOTH, 0.0): 0.001, (rw.BOTH, 1.0): 0.001})[0] == "PASSED"    # fewer than with the hunt
    #                                                            at home only: part 3 reads the arm with moves
    lost = verdict(fuel={rw.BOTH: 0.01})                       # helping is lost: no run in which it is kept, so no
    assert lost[0] == "NOT PASSED" and not lost[1][rw.TEST_W][rw.ARISES] and not lost[1][rw.TEST_W][rw.HIGHER]     # rate
    assert not lost[1][rw.TEST_W][rw.MOVING] and lost[1][rw.TEST_W]["kept runs from 0 and 1"] == [0, 0]
    assert all(math.isnan(v) for v in lost[1][rw.TEST_W][rw.KEPT_RATES]) and lost[1][rw.TEST_W][rw.MOVING_RUNS] == [0, 0]
    assert lost[1][rw.TEST_W]["rate of moves over all runs, from 0 and 1"] == [pytest.approx(0.002)] * 2
    gone = verdict(died={(rw.BOTH, 0.0): 3})                   # 17 runs left: not kept in 18, and too few to compare
    assert gone[0] == "NOT PASSED" and not gone[1][rw.TEST_W][rw.ARISES] and not gone[1][rw.TEST_W][rw.HIGHER]
    assert not gone[1][rw.TEST_W][rw.MOVING] and gone[1][rw.TEST_W]["kept runs from 0 and 1"] == [17, 20]
    assert gone[1][rw.TEST_W][rw.MOVING_RUNS] == [17, 20]
    late = verdict(died={(rw.BOTH, 1.0): 3})                   # from everybody helping: part 2 does not read that start
    assert late[0] == "NOT PASSED" and not late[1][rw.TEST_W][rw.ARISES] and late[1][rw.TEST_W][rw.HIGHER]
    assert verdict(died={(rw.BOTH, 0.0): 2})[0] == "PASSED"
    same = verdict(fuel={rw.BOTH: 0.3}, low={(rw.BOTH, 0.0): 0, (rw.HOME, 0.0): 3})    # helping arises and stays, but
    assert same[0] == "NOT PASSED" and same[1][rw.TEST_W][rw.ARISES]                   # no more than without the rule
    assert not same[1][rw.TEST_W][rw.HIGHER] and same[1]["reference"]["holds"]


def moves_set(ev, arm, start, rate_of):
    """The runs with the moves of one arm and start set by `rate_of(run, its number among the runs kept)`."""
    number = 0
    for r in ev:
        if (r["arm"], r["start"]) == (arm, start):
            r["moves"] = rate_of(r, number)
            number += r["fuel"] >= rw.KEPT
    return ev


def test_part_3_counts_the_runs_in_which_helping_is_kept_and_predators_move():
    """Part 3 is a count of runs, like part 1: helping kept and moves at the bar in the same run."""
    bar = rw.table_of(runs())[rw.RATES][rw.WARM][0]            # the rate of the arm with moves in the made-up runs
    # helping is kept in 18 runs in which nobody moves any more, and lost in two in which predators move a lot
    ev = moves_set(runs(low={(rw.BOTH, 0.0): 2}), rw.BOTH, 0.0, lambda r, n: 0.0 if r["fuel"] >= rw.KEPT else 0.006)
    table = rw.table_of(ev)
    tests = rw.tests_of(table)
    assert table[rw.RATES][rw.BOTH][0] == pytest.approx(0.0006) and table[rw.RATES][rw.WARM][0] == pytest.approx(bar)
    assert table[rw.KEPT_RATES][rw.BOTH] == [0.0, pytest.approx(0.002)] and table[rw.MOVING_RUNS][rw.BOTH] == [0, 20]
    assert tests[rw.TEST_W][rw.ARISES] and tests[rw.TEST_W][rw.HIGHER] and not tests[rw.TEST_W][rw.MOVING]
    assert rw.verdict_of(tests) == "NOT PASSED"
    # helping is kept in all 20 runs; two of them carry the moves: the mean over the kept runs is above the bar
    ev = moves_set(runs(), rw.BOTH, 1.0, lambda r, n: 0.0045 if n < 2 else 0.0)
    table = rw.table_of(ev)
    assert table[rw.KEPT_RATES][rw.BOTH][1] == pytest.approx(0.00045 * 1.0) and table[rw.MOVING_RUNS][rw.BOTH] == [20, 2]
    ev = moves_set(runs(), rw.BOTH, 1.0, lambda r, n: 0.006 if n < 2 else 0.0)
    table = rw.table_of(ev)
    assert table[rw.KEPT_RATES][rw.BOTH][1] == pytest.approx(0.0006) and table[rw.KEPT_RATES][rw.BOTH][1] > bar
    assert not rw.tests_of(table)[rw.TEST_W][rw.MOVING] and rw.verdict_of(rw.tests_of(table)) == "NOT PASSED"
    # the bar of the count: 18 of 20 runs with helping kept and moves at the bar; the two lost runs do not count
    ev = moves_set(runs(low={(rw.BOTH, 0.0): 2}), rw.BOTH, 0.0, lambda r, n: bar if r["fuel"] >= rw.KEPT else 0.0)
    table = rw.table_of(ev)
    assert table[rw.MOVING_RUNS][rw.BOTH] == [18, 20] and rw.verdict_of(rw.tests_of(table)) == "PASSED"
    ev = moves_set(runs(), rw.BOTH, 0.0, lambda r, n: 0.99 * bar if n < 3 else bar)           # three just below it
    table = rw.table_of(ev)
    assert table[rw.MOVING_RUNS][rw.BOTH] == [17, 20] and rw.verdict_of(rw.tests_of(table)) == "NOT PASSED"
    assert rw.tests_of(table)[rw.TEST_W][rw.ARISES] and table[rw.KEPT_RATES][rw.BOTH][0] < bar
    ev = moves_set(runs(), rw.BOTH, 0.0, lambda r, n: 0.99 * bar if n < 2 else bar)
    assert rw.table_of(ev)[rw.MOVING_RUNS][rw.BOTH] == [18, 20] and rw.verdict_of(rw.tests_of(rw.table_of(ev))) == "PASSED"
    # a bar of 0 is met only by a run in which predators move at all; a run that died out is not a run with helping
    still = runs(rates={(rw.WARM, 0.0): 0.0, (rw.WARM, 1.0): 0.0, (rw.BOTH, 0.0): 0.0})
    assert rw.table_of(still)[rw.MOVING_RUNS][rw.BOTH] == [0, 20]
    died = runs(died={(rw.BOTH, 1.0): 2}, rates={(rw.BOTH, 1.0): 0.003})
    assert rw.table_of(died)[rw.KEPT_RATES][rw.BOTH] == [pytest.approx(0.002), pytest.approx(0.003)]
    assert rw.table_of(died)[rw.MOVING_RUNS][rw.BOTH] == [20, 18]
    none = runs(died={(rw.WARM, 0.0): 20})                     # no bar from that start: no run counts
    assert rw.table_of(none)[rw.MOVING_RUNS][rw.BOTH] == [0, 20]


def test_part_2_reads_the_runs_from_nobody_helping_only():
    """From everybody helping the two arms can be level without failing the test."""
    level = {(rw.BOTH, 1.0): [0.31] * 20, (rw.HOME, 1.0): [0.31] * 20}
    result, tests = verdict(values=level)
    assert result == "PASSED" and tests[rw.TEST_W][rw.HIGHER]
    seconds = rw.seconds_of(rw.table_of(runs(values=level)))
    assert not seconds[S_ABOVE]["holds"] and seconds[S_ABOVE]["gap"] == pytest.approx(0.0)


UNEVEN = {(rw.WARM, st): [0.15] * 18 + [3.0] * 2 for st in rw.STARTS}          # lost in 18 runs, yet a mean of 0.435


@pytest.mark.parametrize("settings, failing", (
    ({"low": {(rw.STILL, 0.0): 3}}, STAYS),
    ({"low": {(rw.STILL, 1.0): 3}}, STAYS),
    ({"high": {(rw.WARM, 1.0): 3}}, LOST),
    ({"values": UNEVEN, "fuel": {rw.STILL: 0.4}}, rw.LOWER),
    ({"low": {(rw.HOME, 0.0): 2}}, rw.MISSES)))                # with the hunt at home alone helping arises and stays
def test_what_fails_the_reference(settings, failing):
    result, tests = verdict(**settings)
    assert result == "INVALID: the reference does not hold"
    assert not tests["reference"][failing] and not tests["reference"]["holds"]
    assert sum(not v for v in tests["reference"].values()) == 2                # that part and the whole, no other


def test_the_hunt_at_home_alone_misses_the_bar_from_either_start():
    assert verdict(low={(rw.HOME, 0.0): 3})[0] == "PASSED"                     # kept in 17 and 20 runs
    assert verdict(low={(rw.HOME, 0.0): 0, (rw.HOME, 1.0): 3})[1]["reference"][rw.MISSES]     # kept in 20 and 17
    assert not verdict(low={(rw.HOME, 0.0): 0})[1]["reference"][rw.MISSES]     # kept in 20 and 20
    assert verdict(low={(rw.HOME, 0.0): 0}, died={(rw.HOME, 1.0): 3})[1]["reference"][rw.MISSES]      # 17 runs left


def test_runs_that_died_out_fail_the_reference_twice():
    result, tests = verdict(died={(rw.STILL, 1.0): 3})             # 17 runs left: not kept in 18, too few to compare
    assert result.startswith("INVALID") and not tests["reference"][STAYS]
    assert not tests["reference"][rw.LOWER] and tests["reference"][LOST]
    assert verdict(died={(rw.STILL, 1.0): 2, (rw.WARM, 0.0): 2})[0] == "PASSED"


def test_the_reference_comes_before_test_w():
    result, tests = verdict(low={(rw.STILL, 0.0): 3}, fuel={rw.BOTH: 0.01})
    assert result.startswith("INVALID") and not tests[rw.TEST_W]["holds"]
    result, tests = verdict(low={(rw.STILL, 0.0): 3})
    assert result.startswith("INVALID") and tests[rw.TEST_W]["holds"]


def test_the_verdict_reads_only_its_own_arms():
    other = {rw.BOTH_FIRE: 0.4, rw.BOTH_BIRTH: 0.4, rw.COLD: 0.01, rw.LINEAGE: 0.01, rw.FIXED_HOME: 0.5,
             rw.FIXED_BOTH: 0.01}
    changed = runs(fuel=other, low={(rw.FIXED_HOME, 0.0): 0},
                   slopes={(arm, st): (20, dict(food=-0.05, arrivals=-0.01, warmth=0.001))
                           for arm in rw.ARMS for st in rw.STARTS},
                   rates={(arm, st): 0.0 for arm in (rw.COLD, rw.LINEAGE, rw.FIXED_BOTH) for st in rw.STARTS})
    table = rw.table_of(changed)
    assert rw.verdict_of(rw.tests_of(table)) == "PASSED"
    seconds = rw.seconds_of(table)
    assert not seconds[S_CHECKS]["holds"] and not seconds[C_TEST]["holds"] and seconds[C_LOST]["holds"]
    assert seconds[L_LOST]["holds"] and seconds[F_LOST]["holds"] and not seconds[F_MISSES]["holds"]


def test_fuel_exactly_at_a_bar_counts_and_a_run_that_died_out_does_not():
    table = rw.table_of(runs(fuel={rw.STILL: rw.KEPT, rw.WARM: rw.LOST}, step=0))
    kept, lost = table["kept runs from 0 and 1"], table["lost runs from 0 and 1"]
    assert kept[rw.STILL] == [20, 20] and lost[rw.WARM] == [20, 20]
    table = rw.table_of(runs(fuel={rw.STILL: rw.KEPT - 1e-9, rw.WARM: rw.LOST + 1e-9}, step=0))
    assert table["kept runs from 0 and 1"][rw.STILL] == [0, 0] and table["lost runs from 0 and 1"][rw.WARM] == [0, 0]
    table = rw.table_of(runs(died={(rw.STILL, 0.0): 3, (rw.WARM, 1.0): 4}))
    assert table["kept runs from 0 and 1"][rw.STILL] == [17, 20]
    assert table["lost runs from 0 and 1"][rw.WARM] == [20, 16]
    assert table["died out"][rw.STILL + ", from 0"] == 3 and table["died out"][rw.WARM + ", from 1"] == 4
    assert math.isnan(rw.table_of(runs(fuel={rw.LINEAGE: NAN}))["mean fuel"][rw.LINEAGE + ", from 0"])


def test_missing_runs_are_refused():
    with pytest.raises(RuntimeError, match="runs are missing"):
        rw.table_of(runs()[1:])


def test_a_comparison_needs_a_small_p_and_a_gap(monkeypatch):
    table = rw.table_of(runs())                                    # no moves 0.55, to warmer camps 0.01
    warm = table[rw.LOWER]
    assert warm["shown"] and warm["from 0"]["gap"] == pytest.approx(0.5495) and warm["from 0"]["p"] < 1e-6
    assert warm["from 0"]["runs"] == [rw.SEEDS, rw.SEEDS] and warm["from 0"]["mean low"] == pytest.approx(0.01)
    above = table[rw.ABOVE]
    assert set(above) == set(rw.AGAINST) and all(above[arm]["shown"] for arm in rw.AGAINST)
    assert above[rw.BOTH]["from 1"]["gap"] == pytest.approx(0.2)           # 0.5 against 0.3, run by run
    assert above[rw.BOTH]["from 1"]["mean low"] == pytest.approx(0.3095)
    assert above[rw.BOTH]["from 0"]["mean low"] == pytest.approx((12 * 0.1 + 8 * 0.3155) / 20)
    assert above[rw.COLD]["from 0"]["mean low"] == pytest.approx(0.01)     # set against the arm with moves
    assert above[rw.FIXED_BOTH]["from 0"]["gap"] == pytest.approx(above[rw.BOTH]["from 0"]["gap"])
    near = rw.table_of(runs(fuel={rw.WARM: 0.47, rw.STILL: 0.5, rw.BOTH: 0.33}, step=0))
    assert not near[rw.LOWER]["shown"] and not near[rw.ABOVE][rw.BOTH]["from 1"]["shown"]  # apart by 0.03 only
    split = {(rw.WARM, 0.0): [0.0] * 10 + [0.9] * 10}              # a large gap, with half the runs above the other arm
    compared = rw.table_of(runs(values=split))[rw.LOWER]
    assert compared["from 0"]["p"] > 0.4 and not compared["from 0"]["shown"] and compared["from 1"]["shown"]
    assert not compared["shown"]
    monkeypatch.setattr(rw, "NEED", 5)                             # five against five without overlap, by hand:
    a, b = [0.10, 0.11, 0.12, 0.13, 0.14], [0.30, 0.31, 0.32, 0.33, 0.34]      # U = 0, mean 12.5, correction 0.5
    z = (0 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)
    out = rw.lower([one(rw.WARM, 0.0, v) for v in a], [one(rw.STILL, 0.0, v) for v in b])
    assert out["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9) and out["shown"]
    few = rw.lower([one(rw.WARM, 0.0, v, died=v < 0.11) for v in a], [one(rw.STILL, 0.0, v) for v in b])
    assert few["runs"] == [4, 5] and not few["shown"] and math.isnan(few["p"])


def test_the_rate_of_moves_is_the_mean_over_the_runs_that_did_not_die_out():
    ev = runs(died={(rw.BOTH, 0.0): 5})
    for r in ev:
        if (r["arm"], r["start"]) == (rw.BOTH, 0.0):
            r["moves"] = 0.5 if r["died out"] else 0.003
    table = rw.table_of(ev)
    assert table["rate of moves from 0 and 1"][rw.BOTH] == [pytest.approx(0.003), pytest.approx(0.002)]
    assert table[rw.KEPT_RATES][rw.BOTH] == [pytest.approx(0.003), pytest.approx(0.002)]
    assert table["rate of moves from 0 and 1"][rw.STILL] == [0.0, 0.0] == table[rw.KEPT_RATES][rw.STILL]
    assert all(math.isnan(v) for v in table[rw.KEPT_RATES][rw.WARM])           # no run with helping kept there
    assert table[rw.KEPT_RATES][rw.HOME] == [pytest.approx(0.002)] * 2         # 8 and 20 runs
    assert table["trait for following from 0 and 1"][rw.BOTH] == [pytest.approx(0.8)] * 2
    assert table["trait for following from 0 and 1"][rw.STILL] == [0.0, 0.0]
    assert table["trait for following from 0 and 1"][rw.FIXED_BOTH] == [1.0, 1.0]


def test_the_screens_four_checks():
    table = rw.table_of(runs())
    assert table["checks"] == {
        "1 arises": True, "2 kept": True, "3 lost with a random fire": True, "4 lost with random birth": True,
        "holds": True, "lost runs with a random fire, from 0 and 1": [20, 20],
        "lost runs with random birth, from 0 and 1": [20, 20]}
    for settings, failing in (({"low": {(rw.BOTH, 0.0): 3}}, "1 arises"), ({"low": {(rw.BOTH, 1.0): 3}}, "2 kept"),
                              ({"high": {(rw.BOTH_FIRE, 1.0): 3}}, "3 lost with a random fire"),
                              ({"high": {(rw.BOTH_BIRTH, 0.0): 3}}, "4 lost with random birth")):
        checks = rw.table_of(runs(**settings))["checks"]
        assert not checks[failing] and not checks["holds"] and sum(v is False for v in checks.values()) == 2


def test_the_tests_outside_the_verdict():
    seconds = rw.seconds_of(rw.table_of(runs()))
    assert list(seconds) == [S_CHECKS, S_LOST, S_ABOVE, S_OFTEN, C_TEST, C_LOST, L_TEST, L_LOST, F_MISSES, F_TEST,
                             F_LOST, S_SLOPES, C_SLOPES, L_SLOPES, F_SLOPES]
    assert seconds[S_CHECKS]["holds"] and seconds[S_ABOVE]["holds"] and seconds[S_ABOVE]["gap"] == pytest.approx(0.2)
    assert seconds[S_LOST] == {"holds": False, "lost runs from 0 and 1": [0, 0]} == seconds[C_LOST]
    assert seconds[S_OFTEN] == {"holds": True, "rate of moves from 0 and 1": [pytest.approx(0.002)] * 2,
                                "rate of moves where newcomers only hunt at home, from 0 and 1": [pytest.approx(0.002)] * 2}
    for name, against in ((C_TEST, rw.WARM), (L_TEST, rw.HOME), (F_TEST, rw.FIXED_HOME)):
        assert seconds[name]["holds"] and seconds[name]["set against"] == against
        assert seconds[name][rw.ARISES] and seconds[name][rw.HIGHER] and seconds[name][rw.MOVING]
    assert seconds[F_MISSES] == {"holds": True, "kept runs from 0 and 1": [8, 20]}
    assert not seconds[L_LOST]["holds"] and not seconds[F_LOST]["holds"]
    for name in (S_SLOPES, C_SLOPES, L_SLOPES, F_SLOPES):
        assert seconds[name] == dict(zip(rw.READINGS, (True, True, True, True, True)))
    other = rw.seconds_of(rw.table_of(runs(
        fuel={rw.BOTH: 0.01, rw.LINEAGE: 0.3, rw.FIXED_BOTH: 0.01}, low={(rw.FIXED_HOME, 0.0): 0},
        rates={(rw.LINEAGE, 0.0): 0.0001, (rw.BOTH, 1.0): 0.0019},
        slopes={(rw.BOTH, 0.0): (20, dict(food=-0.04, warmth=0.012, fire=0.02, outsider=0.1)),
                (rw.LINEAGE, 0.0): (20, dict(food=-0.02, warmth=0.03, fire=0.03))})))
    assert other[S_LOST] == {"holds": True, "lost runs from 0 and 1": [20, 20]} and not other[S_CHECKS]["holds"]
    assert not other[S_ABOVE]["holds"] and not other[S_OFTEN]["holds"]                     # 0.0019 against 0.002
    assert other[L_TEST][rw.ARISES] and not other[L_TEST][rw.MOVING] and not other[L_TEST]["holds"]    # fewer moves
    assert not other[L_TEST][rw.HIGHER]            # 0.31 against 0.19 from nobody helping, but 8 runs there are higher
    assert other[F_LOST]["holds"] and not other[F_MISSES]["holds"] and not other[F_TEST]["holds"]
    assert other[S_SLOPES] == dict(zip(rw.READINGS, (False, False, False, False, False)))
    # offspring not warmed either: more warmth than with the hunt at home only, and with the food a rise of 0.01,
    # which is below the fuel's cost of 0.0122; the warmth is not above what the fires would give
    assert other[L_SLOPES] == dict(zip(rw.READINGS, (True, True, False, True, False)))
    none = rw.seconds_of(rw.table_of(runs(slopes={(rw.BOTH, 0.0): (20, dict(steps=1000.0))})))     # no slopes
    assert not any(none[S_SLOPES].values()) and all(none[L_SLOPES].values())
    missing = rw.seconds_of(rw.table_of(runs(slopes={(rw.HOME, 0.0): (20, dict(steps=1000.0))})))
    assert not missing[S_SLOPES][rw.READINGS[0]] and missing[S_SLOPES][rw.READINGS[1]]     # nothing to set it against
    assert not missing[L_SLOPES][rw.READINGS[0]] and missing[C_SLOPES][rw.READINGS[0]]     # that one reads another arm


def test_slopes_from_everybody_helping_are_not_read():
    seconds = rw.seconds_of(rw.table_of(runs(slopes={(rw.BOTH, 1.0): (20, dict(food=-0.5, warmth=-1.0))})))
    assert all(seconds[S_SLOPES].values())


def test_warmer_against_colder_camps_by_hand():
    run = one(rw.BOTH, 0.0, 0.01)
    warmer = dict(zip(CAMP_SUMS, [0.0] * len(CAMP_SUMS)))
    warmer.update(steps=2000.0, fuel=400.0, food=250.0, hunt=240.0, saved=30.0, members=24000.0, births=10.0,
                  deaths=16.0, left=2.0, came=12.0, camps=200.0, camp_members=2000.0, camp_prey=3000.0,
                  hunters=15000.0, guest=800.0, heir=0.0, fire=50.0, outsider=800.0, born_outsider=0.0)
    run["camp sums"]["rare"]["warmer"] = [warmer[name] for name in CAMP_SUMS]
    out = rw.camps_of([run, one(rw.BOTH, 0.0, 0.01, died=True)], "rare")
    found = out["warmer"]
    assert found["share of the predator-steps"] == pytest.approx(2000 / (2000 + 5e6))
    assert found["members per camp"] == 10 and found["members around a predator"] == 12
    assert found["hunters on its ground"] == 7.5 and found["share of guests"] == 0.4 == found["share of outsiders"]
    assert found["prey on the ground"] == 15
    assert found["food caught"] == 0.125 and found["food from the hunt"] == 0.12 and found["warmth"] == 0.015
    assert found["warmth the fire would give"] == 0.025
    assert found["fuel trait"] == 0.2 and found["fuel's cost"] == pytest.approx(0.2 * rw.PRICE)
    assert found["balance"] == pytest.approx(0.12 - UPKEEP + 0.015 - 0.2 * rw.PRICE)
    assert found["births per 1000"] == 5 and found["deaths per 1000"] == 8
    assert found["net arrivals per camp per 1000 steps"] == 50
    assert out["colder"]["members per camp"] == pytest.approx(5e6 / (CAMPS * rw.STEPS))
    assert out["colder"]["net arrivals per camp per 1000 steps"] == 0 and out["colder"]["prey on the ground"] == 20
    assert out["colder"]["share of outsiders"] == pytest.approx(0.3)
    empty = rw.camps_of([run], "common")
    assert all(math.isnan(v) for v in empty["warmer"].values())
    table = rw.table_of(runs())
    assert set(table["camps, runs pooled"]) == set(rw.ARMS)
    assert set(table["camps, runs pooled"][rw.LINEAGE]) == set(STATES)
    assert math.isnan(rw.over(1.0, 0.0)) and math.isnan(rw.over(NAN, 2.0)) and rw.over(1.0, 2.0) == 0.5


def test_reported_measures():
    table = rw.table_of(runs())
    assert set(table["measures, both starts"]) == set(rw.ARMS)
    assert table["measures, both starts"][rw.BOTH]["fuel"] == pytest.approx(0.5 + 0.001 * 9.5)
    assert table["measures, both starts"][rw.BOTH]["moves"] == pytest.approx(0.002)
    assert "r_c" not in rw.ARM_FIELDS                              # it takes a predator to hunt around its camp


def on_file(**settings):
    """Made-up rows for every registered run, with the registered seeds."""
    ev, count = runs(**settings), {}
    for r in ev:
        key = (r["arm"], r["start"])
        r["s"] = count[key] = count.get(key, -1) + 1
        r["seed"] = rw.seed_of(r["arm"], r["start"], r["s"])
    return ev


def changed(ev, arm, s, **new):
    return [{**r, **new} if (r["arm"], r["s"]) == (arm, s) else r for r in ev]


def with_sum(r, state, kind, name, value):
    """The camp sums of a run with one sum changed."""
    camps = {st: {k: list(v) for k, v in by_class.items()} for st, by_class in r["camp sums"].items()}
    camps[state][kind][CAMP_SUMS.index(name)] = value
    return camps


def with_state_sum(r, state, name, value):
    sums = {st: list(v) for st, v in r["sums"].items()}
    sums[state][SUMS.index(name)] = value
    return sums


def cut(ev, arm, s, rows):
    """The same runs, but one run of an arm (from each start) died out after `rows` rows: nothing after them, and
    fewer camps counted (it stopped in the last step before the next row would have been written)."""
    out = []
    for r in ev:
        if (r["arm"], r["s"]) == (arm, s):
            series = {k: r[k][:rows] + [NAN] * (ROWS - rows)
                      for k in ("moves over time", "fuel over time", "move over time")}
            late = series["fuel over time"][ROWS // 2:rows]
            late_moves = series["moves over time"][ROWS // 2:rows]
            r = {**r, **series, "rows": rows, "died out": True, "fuel": sum(late) / len(late) if late else NAN,
                 "moves": sum(late_moves) / len(late_moves) if late_moves else NAN,
                 "most moves": max(series["moves over time"][:rows], default=NAN),
                 "highest move": max(series["move over time"][:rows], default=NAN),
                 "lowest move": min(series["move over time"][:rows], default=NAN),
                 "camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * rw.EVERY * (rows + 1)))}
            if not rows:
                r = {**r, "most turned away": NAN, "largest camp ever": NAN}
        out.append(r)
    return out


def test_the_runs_on_file_must_be_the_registered_ones():
    ev = on_file()
    rw.check_runs(ev)
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rw.check_runs(ev[1:] + ev[-1:])                            # the right number of runs, one of them twice
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rw.check_runs([{**ev[0], "seed": ev[0]["seed"] + 1}] + ev[1:])


def test_a_run_that_lasted_must_have_every_row():
    ev = on_file()
    refused = "rows and dying out do not agree in a run"
    with pytest.raises(RuntimeError, match=refused):
        rw.check_runs(changed(ev, rw.BOTH, 3, rows=ROWS - 1))
    with pytest.raises(RuntimeError, match=refused):
        rw.check_runs(changed(ev, rw.BOTH, 3, **{"died out": True}))               # every row, yet marked as died out
    with pytest.raises(RuntimeError, match=refused):
        rw.check_runs(changed(cut(ev, rw.BOTH, 3, 12), rw.BOTH, 3, **{"died out": False}))
    rw.check_runs(cut(ev, rw.BOTH, 3, 12))                         # died out before the second half: no fuel
    rw.check_runs(cut(ev, rw.WARM, 5, 30))
    rw.check_runs(cut(ev, rw.LINEAGE, 5, ROWS - 1))
    for arm in (rw.STILL, rw.FIXED_BOTH):
        rw.check_runs(cut(ev, arm, 3, 0))                          # no row at all
    with pytest.raises(RuntimeError, match="a run has values after a row without them"):
        rw.check_runs(changed(cut(ev, rw.BOTH, 3, 12), rw.BOTH, 3, **{"values after the last row": 2}))


def test_a_runs_summary_must_agree_with_its_rows_over_time():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"]) == (rw.BOTH, 5))
    late = [r["fuel"]] * (ROWS - 1) + [r["fuel"] + 0.2]            # the last row differs: the mean moves by 0.01
    for wrong in ({"fuel": NAN}, {"fuel": r["fuel"] + 0.0006}, {"fuel": r["fuel"] - 0.0006}, {"fuel over time": late},
                  {"highest move": r["highest move"] + 0.0006}, {"lowest move": r["lowest move"] - 0.0006},
                  {"most moves": r["most moves"] * 1.001}, {"highest move": 0.5},
                  {"moves": r["moves"] * 1.001}, {"moves": NAN},   # the rate that part 3 of the test reads
                  {"moves over time": r["moves over time"] + [0.0004]},            # one row too many
                  {"moves over time": r["moves over time"][:-1]},
                  {"moves over time": r["moves over time"][:-1] + [0.1], "most moves": 0.1},
                  {"fuel over time": r["fuel over time"][:-1] + [NAN]},            # a row counted, without its fuel
                  {"move over time": [NAN] + r["move over time"][1:]}, {"rows": ROWS + 1}):
        with pytest.raises(RuntimeError, match="a run's summary does not agree with its rows over time"):
            rw.check_runs(changed(ev, rw.BOTH, 5, **wrong))
    rw.check_runs(changed(ev, rw.BOTH, 5, fuel=r["fuel"] + 0.0005))                # written rounded: within 0.0005
    assert rw.ROUNDING == pytest.approx(0.0005, rel=0.01) and rw.ROUNDING > 0.0005


def test_a_runs_tallies_must_agree():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rw.LINEAGE, 5, 0.0))
    value = {name: r["sums"]["rare"][SUMS.index(name)] for name in SUMS}
    steps, moves = value["steps"], value["moves"]
    wrong = [{"sums": with_state_sum(r, "rare", name, value[name] * (1 + 3e-7))} for name in rw.FLOATS]
    wrong += [{"sums": with_state_sum(r, "rare", name, value[name] + 1)} for name in rw.COUNTS if name != "food"]
    wrong += [{"sums": with_state_sum(r, "rare", "food", value["food"] + 5)},     # one prey more in one tally
              {"sums": with_state_sum(r, "rare", "members", value["members"] * (1 + 1e-9))},   # a count: no margin
              {"sums": with_state_sum(r, "rare", "moves", moves + 1)},
              {"sums": with_state_sum(r, "rare", "spread", -1.0)},                 # a sum of squares below 0
              {"sums": with_state_sum(r, "rare", "spread", 2 * value["fuel2"])},
              {"sums": with_state_sum(r, "rare", "food", NAN)},
              {"sums": with_state_sum(r, "between", "steps", 1.0)},                # steps in one tally only
              {"sums": {**r["sums"], "rare": r["sums"]["rare"][:-1]}},             # a sum short
              {"sums": {k: v for k, v in r["sums"].items() if k != "common"}},     # a state missing
              {"camp sums": with_sum(r, "rare", "colder", "left", moves - 1)},
              {"camp sums": with_sum(r, "rare", "warmer", "came", 1.0)},
              {"camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * rw.STEPS - 1)},      # a camp-step missing
              {"camp sums": with_sum(r, "common", "warmer", "camps", 1.0)},                     # one too many
              {"camp sums": with_sum(r, "rare", "colder", "camp_members", steps - 1)},
              {"camp sums": with_sum(r, "rare", "warmer", "camp_prey", NAN)},
              {"camp sums": {**r["camp sums"], "rare": {"colder": r["camp sums"]["rare"]["colder"]}}}]
    for new in wrong:
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rw.check_runs([{**x, **new} if x is r else x for x in ev])
    for name in ("fuel", "hunt", "fire"):                          # added in another order: within the margin
        fine = {"sums": with_state_sum(r, "rare", name, value[name] * (1 + 5e-8))}
        rw.check_runs([{**x, **fine} if x is r else x for x in ev])
    fine = {"sums": with_state_sum(r, "rare", "saved", value["saved"] * (1 - 5e-8))}
    rw.check_runs([{**x, **fine} if x is r else x for x in ev])
    moved = with_sum(r, "rare", "colder", "camps", CAMPS * (rw.STEPS - 1))         # a step counted for another state:
    moved["common"]["warmer"][CAMP_SUMS.index("camps")] = float(CAMPS)             # the total is right, no state is
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rw.check_runs([{**x, "camp sums": moved} if x is r else x for x in ev])
    for camps in (steps / PLACES - CAMPS, CAMPS * 2 * rw.STEPS):   # more than 14 a camp; a run twice as long
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rw.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", camps)} if x is r else x
                           for x in ev])
    slack = rw.MARGIN * value["fuel2"]                             # the spread: a little below 0 by rounding is fine
    rw.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", -0.5 * slack)} if x is r else x for x in ev])
    rw.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", value["fuel2"])} if x is r else x for x in ev])
    for spread in (-2 * slack, value["fuel2"] + 2 * slack):
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rw.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", spread)} if x is r else x for x in ev])
    half = {"sums": with_state_sum(r, "rare", "births", value["births"] + 0.5),     # the same in both tallies, but
            "camp sums": with_sum(r, "rare", "colder", "births", value["births"] + 0.5)}       # not a whole number
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rw.check_runs([{**x, **half} if x is r else x for x in ev])
    fine = {"camp sums": with_sum(r, "rare", "colder", "camp_prey", 1.0)}          # prey is in one tally only
    rw.check_runs([{**x, **fine} if x is r else x for x in ev])
    nothing = tallies([0.0] * len(SUMS))                           # a run without a single predator-step
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rw.check_runs([{**x, **nothing} if x is r else x for x in ev])
    for outsiders, born in ((1.2, 0.1), (0.3, 0.4)):    # more outsiders than predator-steps; more born than there are
        many = tallies(sums_for(**{**SLOPES[rw.LINEAGE], "outsiders": outsiders, "born": born}))
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rw.check_runs([{**x, **many} if x is r else x for x in ev])
    many = tallies(sums_for(**{**SLOPES[rw.LINEAGE], "guests": 1.2}))              # more guests than predator-steps
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rw.check_runs([{**x, **many} if x is r else x for x in ev])


def test_a_run_that_died_out_has_the_steps_that_go_with_its_rows():
    """The world counts the camps of the step in which it stops and writes no row in that step: a run with 12 rows
    stopped at a step from 60,001 to 65,000."""
    ev = cut(on_file(), rw.BOTH, 3, 12)
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rw.BOTH, 3, 0.0))

    def check(steps):
        new = {"camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * steps))}
        rw.check_runs([{**x, **new} if x is r else x for x in ev])

    for steps in (12 * rw.EVERY + 1, 13 * rw.EVERY):
        check(steps)
    for steps in (12 * rw.EVERY, 13 * rw.EVERY + 1, 0, rw.STEPS):
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            check(steps)
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):       # not a whole number of steps
        rw.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * 60_001 + 1.0)} if x is r
                       else x for x in ev])
    last = cut(on_file(), rw.BOTH, 3, ROWS - 1)                    # died out in the last 5,000 steps
    r = next(r for r in last if (r["arm"], r["s"], r["start"]) == (rw.BOTH, 3, 0.0))
    ended = {"camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * rw.STEPS))}
    rw.check_runs([{**x, **ended} if x is r else x for x in last])                 # also in the very last step


def test_the_tallies_of_a_real_run_that_died_out_agree():
    """Fuel that costs far more than a hunt brings: everybody starves within a few dozen steps."""
    rows, sums, camp_sums, faults = w.simulate(5, 1.0, 0, 3, PLACES, PLACES, 0.0, False, OWN, OWN, 1.0, False, False,
                                               True, SELF, SELF, 0.0, 10_000, 5_000)
    assert np.isnan(rows).all() and faults == 0
    run = {"arm": rw.BOTH, "died out": True, "rows": 0,
           "sums": {state: sums[i].tolist() for i, state in enumerate(STATES)},
           "camp sums": {state: {kind: camp_sums[i, j].tolist() for j, kind in enumerate(CLASSES)}
                         for i, state in enumerate(STATES)}}
    ran = camp_sums[:, :, CAMP_SUMS.index("camps")].sum() / CAMPS
    assert ran == int(ran) and 5 < ran < 200 and rw.tallies_agree(run) and rw.statuses_agree(run)
    assert not rw.tallies_agree({**run, "died out": False}) and not rw.tallies_agree({**run, "rows": 1})


def test_a_recount_that_found_a_fault_is_refused():
    ev = on_file()
    for arm in (rw.STILL, rw.BOTH, rw.BOTH_BIRTH, rw.FIXED_HOME):
        with pytest.raises(RuntimeError, match="a run's members, hunters or hearths do not add up"):
            rw.check_runs(changed(ev, arm, 7, faults=1))


def test_guests_and_outsiders_where_the_arm_has_none_are_refused():
    ev = on_file()
    refused = "a run has guests, outsiders or moves that its arm does not allow"

    def check(arm, **other):
        r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (arm, 3, 1.0))
        new = tallies(sums_for(**{**SLOPES[arm], **other}))
        rw.check_runs([{**x, **new} if x is r else x for x in ev])

    for arm in (rw.STILL, rw.WARM, rw.COLD):                       # the hunt goes along: no guests, hunters = members
        for other in (dict(guests=0.001), dict(guest=0.01), dict(hunters=1.9)):
            with pytest.raises(RuntimeError, match=refused):
                check(arm, **other)
    for arm in rw.ARMS:                                            # no arm lets offspring keep the ground
        with pytest.raises(RuntimeError, match=refused):
            check(arm, heirs=1e-6, guests=max(SLOPES[arm].get("guests", 0.0), 0.5),
                  outsiders=max(SLOPES[arm].get("outsiders", 0.0), 0.5) if rw.settings_of(arm)[1] != HERE else 0.0)
    for arm in (rw.STILL, rw.WARM, rw.HOME, rw.FIXED_HOME):        # the fire warms whoever is there: no outsiders,
        for other in (dict(outsiders=0.001), dict(outsider=0.01), dict(missed=1e-6), dict(fire=0.02)):     # fire =
            with pytest.raises(RuntimeError, match=refused):       # warmth
                check(arm, **other)
    for arm in (*RULED, rw.COLD):                                  # only the mover keeps its hearth: none born outside
        with pytest.raises(RuntimeError, match=refused):
            check(arm, born=0.001)
    for arm in RULED:                                              # one rule for both: the outsiders are the guests
        for other in (dict(guests=0.31), dict(outsiders=0.29), dict(guest=-0.19), dict(outsider=-0.21)):
            with pytest.raises(RuntimeError, match=refused):
                check(arm, **other)
        check(arm, guests=0.9, outsiders=0.9, hunters=-0.5)
        check(arm, guests=0.0, outsiders=0.0, missed=0.0)          # no outsiders at all is not refused
    check(rw.LINEAGE, guests=0.1, outsiders=0.9, born=0.8)         # offspring: outsiders that are no guests
    check(rw.LINEAGE, guests=0.4, outsiders=0.3, born=0.0)         # and guests at their own hearth
    check(rw.COLD, outsiders=0.9)
    for arm in (*RULED, rw.COLD, rw.LINEAGE):                      # nobody is saved more than its fire would give
        with pytest.raises(RuntimeError, match=refused):
            check(arm, missed=-1e-6)
    with pytest.raises(RuntimeError, match=refused):               # no moves: none in the tallies either
        check(rw.STILL, moves=2.0)
    with pytest.raises(RuntimeError, match=refused):
        check(rw.STILL, arrivals=0.001)


def test_following_or_moves_where_the_arm_has_none_are_refused():
    ev = on_file()
    refused = "a run has following or moves that its arm does not allow"
    following = {"highest move": 0.01, "lowest move": 0.01, "move over time": [0.01] * ROWS}
    moving = {"most moves": 1e-6, "moves": 1e-6, "moves over time": [1e-6] * ROWS}
    small = {"move over time": [0.0] * (ROWS - 1) + [0.0004]}      # agrees with a highest `move` of 0 once rounded,
    for wrong in (following, moving, {"most turned away": 1e-6}, small):   # but every row on file must be 0
        with pytest.raises(RuntimeError, match=refused):
            rw.check_runs(changed(ev, rw.STILL, 3, **wrong))
    with pytest.raises(RuntimeError, match=refused):               # no row, yet a number where none can be
        rw.check_runs(changed(cut(ev, rw.STILL, 3, 0), rw.STILL, 3, **{"most turned away": 0.0}))
    for arm in rw.ARMS:
        if rw.settings_of(arm)[4]:                                 # following evolves: any value
            rw.check_runs(changed(ev, arm, 3, **{"highest move": 0.9, "lowest move": 0.9,
                                                 "move over time": [0.9] * ROWS}))


def test_following_that_is_held_fixed_must_stay_where_it_started():
    ev = on_file()
    refused = "a run has following or moves that its arm does not allow"
    for arm in (rw.FIXED_HOME, rw.FIXED_BOTH):
        for wrong in ({"highest move": 0.9996, "lowest move": 0.9996, "move over time": [0.9996] * ROWS},
                      {"move over time": [1.0] * (ROWS - 1) + [0.9996]},           # one row off, within the rounding
                      {"lowest move": 0.9998},          # every row on file is 1.000, but one was below 1 as computed
                      {"highest move": 0.0, "lowest move": 0.0, "move over time": [0.0] * ROWS}):
            with pytest.raises(RuntimeError, match=refused):
                rw.check_runs(changed(ev, arm, 3, **wrong))
        rw.check_runs(changed(ev, arm, 3, **{"most turned away": 0.5}))            # moving and turned away: allowed
        with pytest.raises(RuntimeError, match="does not agree with its rows over time"):      # no row, yet a value
            rw.check_runs(changed(cut(ev, arm, 3, 0), arm, 3, **{"highest move": 1.0}))


def test_a_camp_beyond_its_places_is_refused_in_every_arm():
    ev = on_file()
    for arm in rw.ARMS:
        with pytest.raises(RuntimeError, match="a camp grew beyond its places"):
            rw.check_runs(changed(ev, arm, 2, **{"largest camp ever": 15.0}))


def test_rows_are_counted_from_the_first_while_they_are_whole():
    rows = np.ones((8, len(COLUMNS)))
    assert rw.filled_rows(rows) == (8, 0)
    for name in ("sorting", "gain", "mover_fuel"):                 # measures that may lack a value: still whole
        holed = rows.copy()
        holed[3, COLUMNS.index(name)] = NAN
        assert rw.filled_rows(holed) == (8, 0)
    died = rows.copy()
    died[5:] = NAN                                                 # the world stopped filling rows
    assert rw.filled_rows(died) == (5, 0)
    assert rw.filled_rows(np.full((8, len(COLUMNS)), NAN)) == (0, 0)
    for name in rw.NEEDED:
        holed = rows.copy()
        holed[5, COLUMNS.index(name)] = NAN                        # one needed value missing in row 6 of 8
        assert rw.filled_rows(holed) == (5, 3)                     # that row and the two after it still hold values


def test_numbers_without_a_value_are_written_as_null_and_read_back(tmp_path, monkeypatch):
    messy = {"a": [NAN, 1.0, float("inf")], "b": {"c": NAN}, "d": "x"}
    assert rw.strict(messy) == {"a": [None, 1.0, None], "b": {"c": None}, "d": "x"}
    monkeypatch.setattr(rw, "DATA", tmp_path)
    row = {"fuel": NAN, "s": 1, "moves over time": [0.001, NAN], "sums": {"rare": [1.0, NAN]},
           "camp sums": {"rare": {"colder": [NAN, 2.0]}}}
    (tmp_path / "evolve.jsonl").write_text(json.dumps(rw.strict(row), allow_nan=False) + "\n")
    (back,) = rw.rows_of("evolve")
    assert math.isnan(back["fuel"]) and back["s"] == 1
    assert back["moves over time"][0] == 0.001 and math.isnan(back["moves over time"][1])
    assert back["sums"]["rare"][0] == 1.0 and math.isnan(back["sums"]["rare"][1])
    assert math.isnan(back["camp sums"]["rare"]["colder"][0]) and back["camp sums"]["rare"]["colder"][1] == 2.0


@pytest.mark.parametrize("settings, verdict", (
    ({}, "PASSED"),
    ({"low": {(rw.BOTH, 1.0): 3}}, "NOT PASSED"),
    ({"fuel": {rw.BOTH: 0.01}}, "NOT PASSED"),
    ({"rates": {(rw.BOTH, 0.0): 0.0001}}, "NOT PASSED"),
    ({"fuel": {rw.LINEAGE: 0.01, rw.BOTH_FIRE: 0.5, rw.FIXED_BOTH: 0.01}}, "PASSED"),
    ({"fuel": {rw.WARM: 0.30}}, "INVALID"),                        # helping stays with moves to warmer camps
    ({"low": {(rw.HOME, 0.0): 0}}, "INVALID"),                     # and with the hunt at home alone
    ({"low": {(rw.STILL, 1.0): 3}}, "INVALID")))
def test_the_verdict_stage_on_made_up_runs(tmp_path, monkeypatch, settings, verdict):
    """The whole verdict stage, from a file of made-up runs to the verdict on file."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rw.experiment_hash())
    monkeypatch.setattr(rw, "DATA", tmp_path)
    monkeypatch.setattr(rw, "REGISTERED", registered)
    ev = on_file(**settings)
    (tmp_path / "evolve.jsonl").write_text("".join(json.dumps(rw.strict(r), allow_nan=False) + "\n" for r in ev))
    (tmp_path / "evolve.json").write_text(json.dumps({"hash": rw.experiment_hash(), "cpu hours": 0.0}))
    rw.judge()
    result = json.loads((tmp_path / "judge.json").read_text())
    assert result["verdict"].startswith(verdict)
    assert result["fuel's cost in energy per step"] == pytest.approx(rw.PRICE)
    assert result["tests"][rw.TEST_W]["holds"] == (verdict != "NOT PASSED")
    assert len(result["table"]["slopes per run, helping rare"]) == 20 and len(result["tests outside the verdict"]) == 15


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Every stage on a tiny scale, in its own folder, with its own seeds and the present code as registered."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rw.experiment_hash())
    for name, value in (("DATA", tmp_path / "data"), ("REGISTERED", registered), ("SEEDS", 2), ("STEPS", 2000),
                        ("EVERY", 1000), ("NEED", 2), ("WORKERS", 2), ("BASE", 9_800_000), ("MIN_STEPS", 100_000)):
        monkeypatch.setattr(rw, name, value)
    return tmp_path / "data"


def test_dry_run_of_every_stage(tiny):
    """The numbers mean nothing. Checks the order of the stages, the files, the one-run rule and the runs on file."""
    with pytest.raises(RuntimeError, match="evolve must run before judge"):
        rw.judge()
    assert not tiny.exists() or not list(tiny.glob("*.started"))        # a stage refused for its order is not marked
    rw.evolve()
    with pytest.raises(RuntimeError, match="evolve was started before: one run only"):
        rw.evolve()
    ev = rw.rows_of("evolve")
    assert len(ev) == 10 * 2 * 2 and min(r["seed"] for r in ev) >= 9_800_000       # not the registered seeds
    assert all(not r["died out"] and r["rows"] == 2 and r["values after the last row"] == 0 for r in ev)
    assert all(len(r["fuel over time"]) == len(r["moves over time"]) == 2 and r["faults"] == 0 for r in ev)
    assert all(0 <= r["lowest move"] <= r["highest move"] <= 1 for r in ev)
    still = [r for r in ev if r["arm"] == rw.STILL]
    assert len(still) == 4 and all(r["highest move"] == r["most moves"] == r["most turned away"] == 0 for r in still)
    following = [r for r in ev if rw.settings_of(r["arm"])[4]]
    assert len(following) == 7 * 2 * 2 and all(0 < r["highest move"] < 1 for r in following)
    fixed = [r for r in ev if r["arm"] in (rw.FIXED_HOME, rw.FIXED_BOTH)]
    assert len(fixed) == 2 * 2 * 2 and all(r["highest move"] == 1 and r["move over time"] == [1, 1] for r in fixed)
    assert all(r["largest camp ever"] <= 14 and r["born_away"] > 0 for r in ev)
    for r in ev:                                                   # a run from nobody helping starts rare, one from
        first = "rare" if r["start"] == 0.0 else "common"          # everybody helping starts common
        assert r["sums"][first][0] > 0 and sum(r["sums"][state][0] for state in STATES) > 1_500_000
        assert sum(r["camp sums"][state][kind][CAMP_SUMS.index("camps")] for state in STATES
                   for kind in CLASSES) == CAMPS * 2000
        total = {name: sum(r["sums"][state][SUMS.index(name)] for state in STATES)
                 for name in ("guest", "outsider", "moves", "fire", "saved")}
        home, hearth = rw.settings_of(r["arm"])[:2]
        assert total["guest"] == 0 if home == HERE else (total["guest"] > 0) == (total["moves"] > 0)
        assert total["outsider"] == 0 if hearth == HERE else (total["outsider"] > 0) == (total["moves"] > 0)
        assert total["fire"] >= total["saved"] and (hearth != HERE or total["fire"] == total["saved"])
    rw.check_runs(ev)
    rw.judge()
    result = json.loads((tiny / "judge.json").read_text())
    assert result["verdict"] in ("PASSED", "NOT PASSED") or result["verdict"].startswith("INVALID")
    assert result["hash"] == rw.experiment_hash() and set(result["table"]["measures, both starts"]) == set(rw.ARMS)
    assert len(result["tests outside the verdict"]) == 15
    pooled = result["table"]["slopes, runs pooled"][rw.WARM]["from 1"]["common"]
    assert pooled["steps"] > 1_500_000 and pooled["warmth"] is not None and pooled["warmth"] > 0
    assert sorted(p.name for p in tiny.glob("*.started")) == ["evolve.started", "judge.started"]
    before = (tiny / "judge.json").read_text()
    with pytest.raises(RuntimeError, match="judge was started before: one run only"):
        rw.judge()                                                 # the verdict cannot be made or written twice
    assert (tiny / "judge.json").read_text() == before


def test_a_stage_that_was_interrupted_cannot_start_again(tiny):
    tiny.mkdir()
    (tiny / "evolve.started").write_text("an earlier start")
    with pytest.raises(RuntimeError, match="evolve was started before"):
        rw.evolve()
    assert not (tiny / "evolve.jsonl").exists()


def test_a_stage_refuses_code_that_changed_after_an_earlier_stage(tiny):
    tiny.mkdir()
    (tiny / "evolve.json").write_text(json.dumps({"hash": "something else"}))
    with pytest.raises(RuntimeError, match="the code changed after evolve"):
        rw.start("judge")


def test_a_stage_refuses_code_that_is_not_the_registered_code(tiny, monkeypatch):
    rw.REGISTERED.write_text("0123456789abcdef")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rw.evolve()
    monkeypatch.setattr(rw, "REGISTERED", tiny / "no such file")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rw.evolve()
