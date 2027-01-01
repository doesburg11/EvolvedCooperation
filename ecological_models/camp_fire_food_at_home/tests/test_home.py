"""The slopes, the registered tests, the verdict rule, the checks on the runs on file, the seeds, the one-run rule
and a dry run."""

import json
import math

import numpy as np
import pytest

from ecological_models.camp_fire_food_at_home import run_home as rh
from ecological_models.camp_fire_food_at_home import world as w
from ecological_models.camp_fire_food_at_home.world import (CAMP_SUMS, CLASSES, COLUMNS, HERE, LINE, MEASURES, SELF,
                                                            STATES, SUMS)
from ecological_models.camp_fire_screen.world import CAMPS, G0, OWN, PLACES, RANDOM_CAMP, UPKEEP

NAN = float("nan")
ROWS = rh.STEPS // rh.EVERY
HOME_FIRE, HOME_BIRTH = rh.arm_of(rh.HOME, "random fire"), rh.arm_of(rh.HOME, "random birth")
KIN_FIRE, KIN_BIRTH = rh.arm_of(rh.KIN, "random fire"), rh.arm_of(rh.KIN, "random birth")
FUEL = {rh.STILL: 0.55, rh.WARM: 0.01, rh.HOME: 0.5, HOME_FIRE: 0.01, HOME_BIRTH: 0.02, rh.KIN: 0.45, KIN_FIRE: 0.01,
        KIN_BIRTH: 0.02}
RATE = {rh.STILL: 0.0, rh.WARM: 0.0005, rh.HOME: 0.002, HOME_FIRE: 0.001, HOME_BIRTH: 0.001, rh.KIN: 0.002,
        KIN_FIRE: 0.001, KIN_BIRTH: 0.001}
CROWDED = dict(food=-0.03, warmth=0.013, arrivals=0.002)       # the food lost is above the warmth
SPARED = dict(food=-0.002, warmth=0.03, arrivals=0.002, hunters=0.5, guests=0.3)
SLOPES = {rh.STILL: dict(food=-0.02, warmth=0.03, arrivals=0.0, moves=0.0), rh.WARM: CROWDED, rh.HOME: SPARED,
          HOME_FIRE: SPARED, HOME_BIRTH: SPARED, rh.KIN: dict(SPARED, heirs=0.1), KIN_FIRE: dict(SPARED, heirs=0.1),
          KIN_BIRTH: dict(SPARED, heirs=0.1)}
MEANS = {"food": 0.14, "hunt": 0.14, "saved": 0.001, "members": 8.0, "births": 0.007, "deaths": 0.007,
         "arrivals": 0.0}
ARISES = "helping arises and stays"
MOVING = "predators still move"
LOWER = "fuel lower with moves to warmer camps than with no moves"
H_BACK = "newcomers hunt at home: helping is back, whatever moving is left"
H_CHECKS = "newcomers hunt at home: the screen's four checks"
H_LOST = "newcomers hunt at home: helping is lost"
H_SLOPES = "newcomers hunt at home: the slopes where helping is rare"
K_TEST = "newcomers and their offspring hunt at home: test H"
K_BACK = "newcomers and their offspring hunt at home: helping is back, whatever moving is left"
K_CHECKS = "newcomers and their offspring hunt at home: the screen's four checks"
K_LOST = "newcomers and their offspring hunt at home: helping is lost"
K_SLOPES = "newcomers and their offspring hunt at home: the slopes where helping is rare"


def sums_for(food=-0.03, warmth=0.013, arrivals=0.002, members=2.0, hunters=None, steps=5e6, mean=0.01, spread=0.004,
             moves=100.0, caught=None, births=-0.001, deaths=0.001, guests=0.0, heirs=0.0, guest=0.0):
    """Sums of one state, in the order of SUMS, that give these slopes on own fuel (`caught`: the slope of the food
    as caught, by default that of the hunt; `hunters`: the slope of the hunters on the ground, by default that of the
    members, with the same mean; `guest`: the slope of being a guest). `guests` and `heirs`: their shares of the
    predator-steps."""
    slopes = {"food": food if caught is None else caught, "hunt": food, "saved": warmth, "members": members,
              "births": births, "deaths": deaths, "arrivals": arrivals,
              "hunters": members if hunters is None else hunters, "guest": guest, "heir": 0.0}
    means = {**MEANS, "hunters": MEANS["members"] if hunters is None else 7.5, "guest": guests, "heir": heirs}
    s = {"steps": steps, "fuel": steps * mean, "fuel2": steps * (spread + mean ** 2), "spread": steps * spread,
         "moves": moves}
    for name, level in means.items():
        s[name] = steps * level
        s["with_" + name] = steps * spread * slopes[name]
    return [s[name] for name in SUMS]


def tallies(rare):
    """The two tallies of a made-up run: everything in the state where helping is rare, in the colder camps."""
    s = dict(zip(SUMS, rare))
    colder = {**{name: s[name] for name in (*rh.FLOATS, *rh.COUNTS)}, "left": s["moves"], "came": s["moves"],
              "camps": float(CAMPS * rh.STEPS), "camp_members": s["steps"], "camp_prey": 20.0 * CAMPS * rh.STEPS}
    none, no_camp = [0.0] * len(SUMS), [0.0] * len(CAMP_SUMS)
    return {"sums": {"rare": rare, "between": none, "common": none},
            "camp sums": {"rare": {"colder": [colder[name] for name in CAMP_SUMS], "warmer": no_camp},
                          "between": {kind: no_camp for kind in CLASSES},
                          "common": {kind: no_camp for kind in CLASSES}}}


def one(arm, start, fuel, died=False, rate=None, **slopes):
    follow = rh.settings_of(arm)[3]
    rate = RATE[arm] if rate is None else rate
    moves, move = [rate] * ROWS, 0.8 if follow else 0.0
    return {"arm": arm, "start": start, "died out": died, "fuel": fuel, "rows": ROWS, "values after the last row": 0,
            "faults": 0, "highest move": move, "most moves": rate, "moves over time": moves,
            "fuel over time": [fuel] * ROWS, "move over time": [move] * ROWS,
            "most turned away": 0.0001 if follow else 0.0, "largest camp ever": 14.0,
            **{k: 1.0 for k in rh.ARM_FIELDS if k not in ("fuel", "moves", "move")}, "moves": rate, "move": move,
            **tallies(sums_for(**{**SLOPES[arm], **slopes}))}


def runs(fuel=None, low=None, high=None, died=None, values=None, slopes=None, rates=None, step=0.001):
    """Rows of every arm. `fuel`: fuel per arm (default FUEL). `low`: {(arm, start): n} runs of that arm fall to 0.1;
    `high`: the same, n runs at 0.3; `died`: n runs die out; `values`: {(arm, start): the fuel of each run};
    `slopes`: {(arm, start): (n, slopes)} the first n runs of that arm and start get these slopes; `rates`:
    {(arm, start): the moves per predator-step of every run}. Within an arm the runs differ by `step`, so that a
    comparison has no ties."""
    level = {**FUEL, **(fuel or {})}
    low, high, died, values, slopes, rates = (x or {} for x in (low, high, died, values, slopes, rates))
    ev = []
    for arm in rh.ARMS:
        for st in rh.STARTS:
            for s in range(rh.SEEDS):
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
    tests = rh.tests_of(rh.table_of(runs(**settings)))
    return rh.verdict_of(tests), tests


def test_the_arms_and_their_settings():
    assert list(rh.ARMS) == ["no moves", "moves, newcomers hunt where they live", "moves, newcomers hunt at home",
                             "moves, newcomers hunt at home, random fire",
                             "moves, newcomers hunt at home, random birth",
                             "moves, newcomers and their offspring hunt at home",
                             "moves, newcomers and their offspring hunt at home, random fire",
                             "moves, newcomers and their offspring hunt at home, random birth"]
    assert rh.settings_of(rh.STILL) == (HERE, OWN, OWN, False)             # home, fire, birth, can follow
    assert rh.settings_of(rh.WARM) == (HERE, OWN, OWN, True)
    assert rh.settings_of(rh.HOME) == (SELF, OWN, OWN, True)
    assert rh.settings_of(HOME_FIRE) == (SELF, RANDOM_CAMP, OWN, True)
    assert rh.settings_of(HOME_BIRTH) == (SELF, OWN, RANDOM_CAMP, True)
    assert rh.settings_of(rh.KIN) == (LINE, OWN, OWN, True)
    assert rh.settings_of(KIN_FIRE) == (LINE, RANDOM_CAMP, OWN, True)
    assert rh.settings_of(KIN_BIRTH) == (LINE, OWN, RANDOM_CAMP, True)
    assert rh.KINDS == {rh.HOME: SELF, rh.KIN: LINE}


def test_every_registered_run_has_its_own_seed():
    seeds = [rh.seed_of(*job) for job in rh.jobs_of()]
    assert len(seeds) == 8 * 2 * 20 == 320 and len(set(seeds)) == 320
    assert 6_800_000 <= min(seeds) and max(seeds) < 6_900_000


def test_cost_bars_and_sizes_are_the_registered_ones():
    assert rh.COST == pytest.approx(1.8976, abs=1e-4) and rh.PRICE == pytest.approx(1.8976 * G0, rel=1e-4)
    assert rh.LOOK_RANGE == 3 and PLACES == 14
    assert (rh.SEEDS, rh.NEED, rh.KEPT, rh.LOST, rh.P_BAR, rh.GAP) == (20, 18, 0.25, 0.15, 0.01, 0.10)
    assert (rh.STEPS, rh.EVERY, rh.MIN_STEPS, rh.MIN_SPREAD) == (200_000, 5_000, 1_000_000, 1e-6)
    assert list(rh.SLOPES) == ["food", "food as caught", "warmth", "members", "hunters", "guest", "births", "deaths",
                               "arrivals"]
    assert set(rh.SLOPES.values()) == set(MEASURES) - {"heir"}
    assert set(rh.FLOATS) | set(rh.COUNTS) == (set(SUMS) & set(CAMP_SUMS)) and not set(rh.FLOATS) & set(rh.COUNTS)
    assert len(rh.READINGS) == 5


def test_the_code_is_the_registered_code():
    assert rh.REGISTERED.read_text().strip() == rh.experiment_hash()


def test_the_margin_for_two_sums_of_the_same_numbers_is_above_what_rounding_can_do():
    n, u = CAMPS * PLACES * rh.STEPS, 2.0 ** -53               # the most predator-steps a run can have
    one_tally = n * u / (1 - n * u)
    assert n == 403_200_000 and 2 * one_tally / (1 - one_tally) < 9e-8 < rh.MARGIN == 1e-7
    assert rh.close(1.34e8, 1.34e8 * (1 + 1.12e-9))            # what stopped the verdict stage of the crowding check
    assert rh.close(1.34e8, 1.34e8 * (1 + 9e-8)) and not rh.close(1.34e8, 1.34e8 * (1 + 2e-7))
    assert rh.close(0.0, 9e-8) and not rh.close(0.0, 2e-7)     # a sum below 1: against 1
    assert not rh.close(NAN, NAN) and not rh.close(1.0, float("inf"))


def test_slopes_match_a_hand_count(monkeypatch):
    """Two steps of three predators each by hand, against a least-squares line with a level per step."""
    monkeypatch.setattr(rh, "MIN_STEPS", 6)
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
         "heir": [np.array([0.0, 0, 1]), np.array([0.0, 0, 0])]}
    tally = np.zeros(len(SUMS))
    for step in range(2):
        now = [3.0, fuel[step].sum(), (fuel[step] ** 2).sum()]
        for name in MEASURES:
            now += [y[name][step].sum(), (fuel[step] * y[name][step]).sum()]
        w._add_step(tally, np.array(now))
    out = rh.slopes_of(tally.tolist())
    centred = np.concatenate([f - f.mean() for f in fuel])
    line = {name: np.polyfit(centred, np.concatenate([v - v.mean() for v in values]), 1)[0]
            for name, values in y.items()}
    assert out["food"] == pytest.approx(line["hunt"]) and out["food as caught"] == pytest.approx(line["food"])
    assert out["warmth"] == pytest.approx(line["saved"]) and out["members"] == pytest.approx(line["members"])
    assert out["births"] == pytest.approx(line["births"]) and out["deaths"] == pytest.approx(line["deaths"])
    assert out["arrivals"] == pytest.approx(line["arrivals"]) and out["arrivals"] > 0
    assert out["hunters"] == pytest.approx(line["hunters"]) and out["hunters"] < out["members"]
    assert out["guest"] == pytest.approx(line["guest"])
    assert out["food and warmth"] == pytest.approx(line["hunt"] + line["saved"])
    assert out["net"] == pytest.approx(line["hunt"] + line["saved"] - rh.PRICE)
    assert out["net / cost"] == pytest.approx(out["net"] / rh.PRICE) and out["food / cost"] == out["food"] / rh.PRICE
    assert out["steps"] == 6 and out["fuel"] == pytest.approx(np.concatenate(fuel).mean())
    assert out["spread"] == pytest.approx((centred ** 2).mean())
    assert out["members around a predator"] == pytest.approx(55 / 6)
    assert out["hunters on its ground"] == pytest.approx(43 / 6)
    assert out["share of guests"] == pytest.approx(3 / 6) and out["share born as guests"] == pytest.approx(1 / 6)


def test_made_up_sums_give_the_slopes_asked_for():
    out = rh.slopes_of(sums_for(food=-0.03, warmth=0.013, arrivals=0.002, caught=-0.02, hunters=0.5, guests=0.3,
                                heirs=0.1, guest=0.2))
    assert out["food"] == pytest.approx(-0.03) and out["warmth"] == pytest.approx(0.013)
    assert out["arrivals"] == pytest.approx(0.002) and out["food as caught"] == pytest.approx(-0.02)
    assert out["members"] == pytest.approx(2.0) and out["food and warmth"] == pytest.approx(-0.017)
    assert out["hunters"] == pytest.approx(0.5) and out["guest"] == pytest.approx(0.2)
    assert out["share of guests"] == pytest.approx(0.3) and out["share born as guests"] == pytest.approx(0.1)
    assert out["hunters on its ground"] == pytest.approx(7.5) and out["members around a predator"] == pytest.approx(8)


def test_no_slope_with_too_few_steps_or_with_hardly_any_spread_of_fuel():
    few = rh.slopes_of(sums_for(steps=rh.MIN_STEPS - 1))
    assert few["steps"] == rh.MIN_STEPS - 1 and few["fuel"] == pytest.approx(0.01)
    assert few["spread"] == pytest.approx(0.004) and few["share of guests"] == 0
    assert all(math.isnan(few[k]) for k in (*rh.SLOPES, "food and warmth", "net", "net / cost", "food / cost"))
    assert math.isfinite(rh.slopes_of(sums_for(steps=rh.MIN_STEPS))["net"])
    flat = rh.slopes_of(sums_for(spread=rh.MIN_SPREAD / 2))
    assert flat["spread"] == pytest.approx(rh.MIN_SPREAD / 2) and all(math.isnan(flat[k]) for k in rh.SLOPES)
    assert math.isfinite(rh.slopes_of(sums_for(spread=rh.MIN_SPREAD * 1.01))["food"])
    nothing = rh.slopes_of([0.0] * len(SUMS))
    assert nothing["steps"] == 0 and math.isnan(nothing["fuel"]) and math.isnan(nothing["net"])
    assert math.isnan(nothing["spread"]) and math.isnan(nothing["share of guests"])


def test_pooled_slopes_add_the_sums_of_the_runs_that_did_not_die_out():
    other = dict(food=-0.1, warmth=0.0, steps=1.5e7)
    ev = runs(slopes={(rh.STILL, 0.0): (5, other)})
    pooled = rh.table_of(ev)["slopes, runs pooled"][rh.STILL]
    weight = 5 * 1.5e7 / (5 * 1.5e7 + 15 * 5e6)                # same mean and spread of fuel: weighted by the steps
    assert pooled["from 0"]["rare"]["food"] == pytest.approx(weight * -0.1 + (1 - weight) * -0.02)
    assert pooled["from 0"]["rare"]["steps"] == 5 * 1.5e7 + 15 * 5e6
    assert pooled["from 1"]["rare"]["food"] == pytest.approx(-0.02)
    assert math.isnan(pooled["from 0"]["common"]["food"]) and pooled["from 0"]["common"]["steps"] == 0
    assert pooled["both starts"]["rare"]["steps"] == 5 * 1.5e7 + 35 * 5e6
    gone = rh.table_of(runs(slopes={(rh.STILL, 0.0): (5, other)}, died={(rh.STILL, 0.0): 5}))
    assert gone["slopes, runs pooled"][rh.STILL]["from 0"]["rare"]["food"] == pytest.approx(-0.02)
    assert rh.pooled([one(rh.STILL, 0.0, 0.5, died=True)], "rare") == [0.0] * len(SUMS)
    per_run = rh.table_of(ev)["slopes per run, helping rare"][rh.STILL + ", from 0"]
    assert len(per_run) == 20 and per_run[0]["food"] == pytest.approx(-0.1)
    assert per_run[5]["food"] == pytest.approx(-0.02)


def test_the_registered_tests_and_the_verdict():
    result, tests = verdict()
    assert result == "PASSED"
    assert tests["reference"] == {"without moves helping arises and stays": True,
                                  "with moves to warmer camps helping is lost": True, LOWER: True, "holds": True}
    assert tests[rh.TEST_H] == {
        ARISES: True, rh.HIGHER: True, MOVING: True, "holds": True, "kept runs from 0 and 1": [20, 20],
        "rate of moves from 0 and 1": [pytest.approx(0.002)] * 2,
        "rate of moves where newcomers hunt where they live, from 0 and 1": [pytest.approx(0.0005)] * 2}


SPLIT = [0.26] * 18 + [0.0] * 2                                # kept in 18 runs, yet a mean of 0.234: less than 0.10
#                                                                above an arm in which helping is lost at 0.15


@pytest.mark.parametrize("settings, failing", (
    ({"low": {(rh.HOME, 0.0): 3}}, ARISES),
    ({"low": {(rh.HOME, 1.0): 3}}, ARISES),
    ({"values": {(rh.HOME, 0.0): SPLIT, (rh.WARM, 0.0): [0.15] * 20}}, rh.HIGHER),
    ({"rates": {(rh.HOME, 0.0): 0.0004}}, MOVING),             # fewer moves than where newcomers hunt where they live
    ({"rates": {(rh.HOME, 1.0): 0.0004}}, MOVING),
    ({"rates": {(rh.HOME, 1.0): 0.0, (rh.WARM, 1.0): 0.0}}, MOVING),       # as many as there, but none at all
    ({"rates": {(rh.HOME, 0.0): NAN}}, MOVING)))
def test_what_fails_test_h(settings, failing):
    result, tests = verdict(**settings)
    assert result == "NOT PASSED" and tests["reference"]["holds"]
    assert not tests[rh.TEST_H][failing] and not tests[rh.TEST_H]["holds"]
    assert sum(v is False for v in tests[rh.TEST_H].values()) == 2             # that part and the whole, no other


def test_the_bars_of_test_h():
    assert verdict(low={(rh.HOME, 0.0): 2, (rh.HOME, 1.0): 2})[0] == "PASSED"      # 18 of 20 from each start
    assert verdict(rates={(rh.HOME, 0.0): 0.0005, (rh.HOME, 1.0): 0.0005})[0] == "PASSED"      # as many moves: counts
    assert verdict(rates={(rh.HOME, 0.0): 0.0005 - 1e-9})[0] == "NOT PASSED"
    lost = verdict(fuel={rh.HOME: 0.01})                       # helping is lost as where newcomers hunt where they live
    assert lost[0] == "NOT PASSED" and not lost[1][rh.TEST_H][ARISES] and not lost[1][rh.TEST_H][rh.HIGHER]
    assert lost[1][rh.TEST_H][MOVING] and lost[1][rh.TEST_H]["kept runs from 0 and 1"] == [0, 0]
    gone = verdict(died={(rh.HOME, 1.0): 3})                   # 17 runs left: not kept in 18, and too few to compare
    assert gone[0] == "NOT PASSED" and not gone[1][rh.TEST_H][ARISES] and not gone[1][rh.TEST_H][rh.HIGHER]
    assert gone[1][rh.TEST_H][MOVING] and gone[1][rh.TEST_H]["kept runs from 0 and 1"] == [20, 17]
    assert verdict(died={(rh.HOME, 1.0): 2})[0] == "PASSED"


UNEVEN = {(rh.WARM, st): [0.15] * 18 + [3.0] * 2 for st in rh.STARTS}          # lost in 18 runs, yet a mean of 0.435


@pytest.mark.parametrize("settings, failing", (
    ({"low": {(rh.STILL, 0.0): 3}}, "without moves helping arises and stays"),
    ({"low": {(rh.STILL, 1.0): 3}}, "without moves helping arises and stays"),
    ({"high": {(rh.WARM, 1.0): 3}}, "with moves to warmer camps helping is lost"),
    ({"values": UNEVEN, "fuel": {rh.STILL: 0.4}}, LOWER)))
def test_what_fails_the_reference(settings, failing):
    result, tests = verdict(**settings)
    assert result == "INVALID: the reference does not hold"
    assert not tests["reference"][failing] and not tests["reference"]["holds"]
    assert sum(not v for v in tests["reference"].values()) == 2                # that part and the whole, no other


def test_runs_that_died_out_fail_the_reference_twice():
    result, tests = verdict(died={(rh.STILL, 1.0): 3})             # 17 runs left: not kept in 18, too few to compare
    assert result.startswith("INVALID") and not tests["reference"]["without moves helping arises and stays"]
    assert not tests["reference"][LOWER] and tests["reference"]["with moves to warmer camps helping is lost"]
    assert verdict(died={(rh.STILL, 1.0): 2, (rh.WARM, 0.0): 2})[0] == "PASSED"


def test_the_reference_comes_before_test_h():
    result, tests = verdict(low={(rh.STILL, 0.0): 3}, fuel={rh.HOME: 0.01})
    assert result.startswith("INVALID") and not tests[rh.TEST_H]["holds"]
    result, tests = verdict(low={(rh.STILL, 0.0): 3})
    assert result.startswith("INVALID") and tests[rh.TEST_H]["holds"]


def test_the_verdict_reads_only_its_own_arms():
    other = {arm: 0.4 for arm in (HOME_FIRE, HOME_BIRTH, KIN_FIRE, KIN_BIRTH)}
    changed = runs(fuel={**other, rh.KIN: 0.01},
                   slopes={(arm, st): (20, dict(food=-0.05, arrivals=-0.01, warmth=0.001))
                           for arm in rh.ARMS for st in rh.STARTS},
                   rates={(rh.KIN, st): 0.0 for st in rh.STARTS})
    table = rh.table_of(changed)
    assert rh.verdict_of(rh.tests_of(table)) == "PASSED"
    seconds = rh.seconds_of(table)
    assert not seconds[H_CHECKS]["holds"] and not seconds[K_TEST]["holds"] and seconds[K_LOST]["holds"]


def test_fuel_exactly_at_a_bar_counts_and_a_run_that_died_out_does_not():
    table = rh.table_of(runs(fuel={rh.STILL: rh.KEPT, rh.WARM: rh.LOST}, step=0))
    kept, lost = table["kept runs from 0 and 1"], table["lost runs from 0 and 1"]
    assert kept[rh.STILL] == [20, 20] and lost[rh.WARM] == [20, 20]
    table = rh.table_of(runs(fuel={rh.STILL: rh.KEPT - 1e-9, rh.WARM: rh.LOST + 1e-9}, step=0))
    assert table["kept runs from 0 and 1"][rh.STILL] == [0, 0] and table["lost runs from 0 and 1"][rh.WARM] == [0, 0]
    table = rh.table_of(runs(died={(rh.STILL, 0.0): 3, (rh.WARM, 1.0): 4}))
    assert table["kept runs from 0 and 1"][rh.STILL] == [17, 20]
    assert table["lost runs from 0 and 1"][rh.WARM] == [20, 16]
    assert table["died out"][rh.STILL + ", from 0"] == 3 and table["died out"][rh.WARM + ", from 1"] == 4
    assert math.isnan(rh.table_of(runs(fuel={rh.KIN: NAN}))["mean fuel"][rh.KIN + ", from 0"])


def test_missing_runs_are_refused():
    with pytest.raises(RuntimeError, match="runs are missing"):
        rh.table_of(runs()[1:])


def test_a_comparison_needs_a_small_p_and_a_gap(monkeypatch):
    table = rh.table_of(runs())                                    # no moves 0.55, to warmer camps 0.01
    warm = table[LOWER]
    assert warm["shown"] and warm["from 0"]["gap"] == pytest.approx(0.5495) and warm["from 0"]["p"] < 1e-6
    assert warm["from 0"]["runs"] == [rh.SEEDS, rh.SEEDS] and warm["from 0"]["mean low"] == pytest.approx(0.01)
    higher = table[rh.HIGHER]
    assert set(higher) == {rh.HOME, rh.KIN} and higher[rh.HOME]["shown"] and higher[rh.KIN]["shown"]
    assert higher[rh.HOME]["from 1"]["gap"] == pytest.approx(0.4995)
    assert higher[rh.HOME]["from 1"]["mean low"] == pytest.approx(0.01)
    near = rh.table_of(runs(fuel={rh.WARM: 0.47, rh.STILL: 0.5, rh.HOME: 0.5}, step=0))
    assert not near[LOWER]["shown"] and not near[rh.HIGHER][rh.HOME]["shown"]              # lower by 0.03 only
    split = {(rh.WARM, 0.0): [0.0] * 10 + [0.9] * 10}              # a large gap, with half the runs above the other arm
    compared = rh.table_of(runs(values=split))[LOWER]
    assert compared["from 0"]["p"] > 0.4 and not compared["from 0"]["shown"] and compared["from 1"]["shown"]
    assert not compared["shown"]
    monkeypatch.setattr(rh, "NEED", 5)                             # five against five without overlap, by hand:
    a, b = [0.10, 0.11, 0.12, 0.13, 0.14], [0.30, 0.31, 0.32, 0.33, 0.34]      # U = 0, mean 12.5, correction 0.5
    z = (0 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)
    out = rh.lower([one(rh.WARM, 0.0, v) for v in a], [one(rh.STILL, 0.0, v) for v in b])
    assert out["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9) and out["shown"]
    few = rh.lower([one(rh.WARM, 0.0, v, died=v < 0.11) for v in a], [one(rh.STILL, 0.0, v) for v in b])
    assert few["runs"] == [4, 5] and not few["shown"] and math.isnan(few["p"])


def test_the_rate_of_moves_is_the_mean_over_the_runs_that_did_not_die_out():
    ev = runs(died={(rh.HOME, 0.0): 5})
    for r in ev:
        if (r["arm"], r["start"]) == (rh.HOME, 0.0):
            r["moves"] = 0.5 if r["died out"] else 0.003
    table = rh.table_of(ev)
    assert table["rate of moves from 0 and 1"][rh.HOME] == [pytest.approx(0.003), pytest.approx(0.002)]
    assert table["rate of moves from 0 and 1"][rh.STILL] == [0.0, 0.0]
    assert table["trait for following from 0 and 1"][rh.HOME] == [pytest.approx(0.8)] * 2
    assert table["trait for following from 0 and 1"][rh.STILL] == [0.0, 0.0]


def test_the_screens_four_checks():
    table = rh.table_of(runs())
    assert table["checks"][rh.HOME] == {
        "1 arises": True, "2 kept": True, "3 lost with a random fire": True, "4 lost with random birth": True,
        "holds": True, "lost runs with a random fire, from 0 and 1": [20, 20],
        "lost runs with random birth, from 0 and 1": [20, 20]}
    assert table["checks"][rh.KIN]["holds"]
    for settings, failing in (({"low": {(rh.HOME, 0.0): 3}}, "1 arises"), ({"low": {(rh.HOME, 1.0): 3}}, "2 kept"),
                              ({"high": {(HOME_FIRE, 1.0): 3}}, "3 lost with a random fire"),
                              ({"high": {(HOME_BIRTH, 0.0): 3}}, "4 lost with random birth")):
        checks = rh.table_of(runs(**settings))["checks"]
        assert not checks[rh.HOME][failing] and not checks[rh.HOME]["holds"] and checks[rh.KIN]["holds"]
        assert sum(v is False for v in checks[rh.HOME].values()) == 2
    assert not rh.table_of(runs(high={(KIN_FIRE, 0.0): 3}))["checks"][rh.KIN]["holds"]


def test_the_tests_outside_the_verdict():
    seconds = rh.seconds_of(rh.table_of(runs()))
    assert list(seconds) == [H_BACK, H_CHECKS, H_LOST, K_TEST, K_BACK, K_CHECKS, K_LOST, H_SLOPES, K_SLOPES]
    assert seconds[H_BACK] == {"holds": True, "kept runs from 0 and 1": [20, 20]} == seconds[K_BACK]
    assert seconds[H_CHECKS]["holds"] and seconds[K_CHECKS]["holds"] and seconds[K_TEST]["holds"]
    assert seconds[H_LOST] == {"holds": False, "lost runs from 0 and 1": [0, 0]} == seconds[K_LOST]
    assert seconds[H_SLOPES] == dict(zip(rh.READINGS, (True, True, True, True, True))) == seconds[K_SLOPES]
    other = rh.seconds_of(rh.table_of(runs(
        fuel={rh.HOME: 0.01, rh.KIN: 0.3}, rates={(rh.KIN, 0.0): 0.0001},
        slopes={(rh.HOME, 0.0): (20, dict(food=-0.04, warmth=0.013, arrivals=-0.001, hunters=2.5)),
                (rh.KIN, 0.0): (20, dict(food=-0.02, warmth=0.03))})))
    assert other[H_BACK] == {"holds": False, "kept runs from 0 and 1": [0, 0]}
    assert other[H_LOST] == {"holds": True, "lost runs from 0 and 1": [20, 20]} and not other[H_CHECKS]["holds"]
    assert other[K_BACK]["holds"] and not other[K_TEST]["holds"] and not other[K_TEST][MOVING]     # back, fewer moves
    assert not other[K_LOST]["holds"] and other[K_CHECKS]["holds"]
    assert other[H_SLOPES] == dict(zip(rh.READINGS, (False, False, False, False, False)))
    # the offspring arm: more food than where newcomers hunt where they live, and together with warmth a rise of
    # 0.01, which is below the fuel's cost of 0.0122
    assert other[K_SLOPES] == dict(zip(rh.READINGS, (True, True, False, True, True)))
    none = rh.seconds_of(rh.table_of(runs(slopes={(rh.HOME, 0.0): (20, dict(steps=1000.0))})))    # no slopes
    assert not any(none[H_SLOPES].values()) and all(none[K_SLOPES].values())
    missing = rh.seconds_of(rh.table_of(runs(slopes={(rh.WARM, 0.0): (20, dict(steps=1000.0))})))
    assert not missing[H_SLOPES][rh.READINGS[0]] and missing[H_SLOPES][rh.READINGS[1]]     # nothing to set it against


def test_slopes_from_everybody_helping_are_not_read():
    seconds = rh.seconds_of(rh.table_of(runs(slopes={(rh.HOME, 1.0): (20, dict(food=-0.5, arrivals=-1.0))})))
    assert all(seconds[H_SLOPES].values())


def test_warmer_against_colder_camps_by_hand():
    run = one(rh.HOME, 0.0, 0.01)
    warmer = dict(zip(CAMP_SUMS, [0.0] * len(CAMP_SUMS)))
    warmer.update(steps=2000.0, fuel=400.0, food=250.0, hunt=240.0, saved=30.0, members=24000.0, births=10.0,
                  deaths=16.0, left=2.0, came=12.0, camps=200.0, camp_members=2000.0, camp_prey=3000.0,
                  hunters=15000.0, guest=800.0, heir=0.0)
    run["camp sums"]["rare"]["warmer"] = [warmer[name] for name in CAMP_SUMS]
    out = rh.camps_of([run, one(rh.HOME, 0.0, 0.01, died=True)], "rare")
    found = out["warmer"]
    assert found["share of the predator-steps"] == pytest.approx(2000 / (2000 + 5e6))
    assert found["members per camp"] == 10 and found["members around a predator"] == 12
    assert found["hunters on its ground"] == 7.5 and found["share of guests"] == 0.4
    assert found["prey on the ground"] == 15
    assert found["food caught"] == 0.125 and found["food from the hunt"] == 0.12 and found["warmth"] == 0.015
    assert found["fuel trait"] == 0.2 and found["fuel's cost"] == pytest.approx(0.2 * rh.PRICE)
    assert found["balance"] == pytest.approx(0.12 - UPKEEP + 0.015 - 0.2 * rh.PRICE)
    assert found["births per 1000"] == 5 and found["deaths per 1000"] == 8
    assert found["net arrivals per camp per 1000 steps"] == 50
    assert out["colder"]["members per camp"] == pytest.approx(5e6 / (CAMPS * rh.STEPS))
    assert out["colder"]["net arrivals per camp per 1000 steps"] == 0 and out["colder"]["prey on the ground"] == 20
    assert out["colder"]["share of guests"] == pytest.approx(0.3)
    empty = rh.camps_of([run], "common")
    assert all(math.isnan(v) for v in empty["warmer"].values())
    table = rh.table_of(runs())
    assert set(table["camps, runs pooled"]) == set(rh.ARMS) and set(table["camps, runs pooled"][rh.KIN]) == set(STATES)
    assert math.isnan(rh.over(1.0, 0.0)) and math.isnan(rh.over(NAN, 2.0)) and rh.over(1.0, 2.0) == 0.5


def test_reported_measures():
    table = rh.table_of(runs())
    assert set(table["measures, both starts"]) == set(rh.ARMS)
    assert table["measures, both starts"][rh.HOME]["fuel"] == pytest.approx(0.5 + 0.001 * 9.5)
    assert table["measures, both starts"][rh.HOME]["moves"] == pytest.approx(0.002)
    assert "r_c" not in rh.ARM_FIELDS                              # it takes a predator to hunt around its camp


def on_file(**settings):
    """Made-up rows for every registered run, with the registered seeds."""
    ev, count = runs(**settings), {}
    for r in ev:
        key = (r["arm"], r["start"])
        r["s"] = count[key] = count.get(key, -1) + 1
        r["seed"] = rh.seed_of(r["arm"], r["start"], r["s"])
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
                 "camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * rh.EVERY * (rows + 1)))}
            if not rows:
                r = {**r, "most turned away": NAN, "largest camp ever": NAN}
        out.append(r)
    return out


def test_the_runs_on_file_must_be_the_registered_ones():
    ev = on_file()
    rh.check_runs(ev)
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rh.check_runs(ev[1:] + ev[-1:])                            # the right number of runs, one of them twice
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rh.check_runs([{**ev[0], "seed": ev[0]["seed"] + 1}] + ev[1:])


def test_a_run_that_lasted_must_have_every_row():
    ev = on_file()
    refused = "rows and dying out do not agree in a run"
    with pytest.raises(RuntimeError, match=refused):
        rh.check_runs(changed(ev, rh.HOME, 3, rows=ROWS - 1))
    with pytest.raises(RuntimeError, match=refused):
        rh.check_runs(changed(ev, rh.HOME, 3, **{"died out": True}))               # every row, yet marked as died out
    with pytest.raises(RuntimeError, match=refused):
        rh.check_runs(changed(cut(ev, rh.HOME, 3, 12), rh.HOME, 3, **{"died out": False}))
    rh.check_runs(cut(ev, rh.HOME, 3, 12))                         # died out before the second half: no fuel
    rh.check_runs(cut(ev, rh.WARM, 5, 30))
    rh.check_runs(cut(ev, KIN_FIRE, 5, ROWS - 1))
    rh.check_runs(cut(ev, rh.STILL, 3, 0))                         # no row at all
    with pytest.raises(RuntimeError, match="a run has values after a row without them"):
        rh.check_runs(changed(cut(ev, rh.HOME, 3, 12), rh.HOME, 3, **{"values after the last row": 2}))


def test_a_runs_summary_must_agree_with_its_rows_over_time():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"]) == (rh.HOME, 5))
    late = [r["fuel"]] * (ROWS - 1) + [r["fuel"] + 0.2]            # the last row differs: the mean moves by 0.01
    for wrong in ({"fuel": NAN}, {"fuel": r["fuel"] + 0.0006}, {"fuel": r["fuel"] - 0.0006}, {"fuel over time": late},
                  {"highest move": r["highest move"] + 0.0006},
                  {"most moves": r["most moves"] * 1.001}, {"highest move": 0.5},
                  {"moves": r["moves"] * 1.001}, {"moves": NAN},   # the rate that part 3 of the test reads
                  {"moves over time": r["moves over time"] + [0.0004]},            # one row too many
                  {"moves over time": r["moves over time"][:-1]},
                  {"moves over time": r["moves over time"][:-1] + [0.1], "most moves": 0.1},
                  {"fuel over time": r["fuel over time"][:-1] + [NAN]},            # a row counted, without its fuel
                  {"move over time": [NAN] + r["move over time"][1:]}, {"rows": ROWS + 1}):
        with pytest.raises(RuntimeError, match="a run's summary does not agree with its rows over time"):
            rh.check_runs(changed(ev, rh.HOME, 5, **wrong))
    rh.check_runs(changed(ev, rh.HOME, 5, fuel=r["fuel"] + 0.0005))                # written rounded: within 0.0005
    assert rh.ROUNDING == pytest.approx(0.0005, rel=0.01) and rh.ROUNDING > 0.0005


def test_a_runs_tallies_must_agree():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rh.KIN, 5, 0.0))
    value = {name: r["sums"]["rare"][SUMS.index(name)] for name in SUMS}
    steps, moves = value["steps"], value["moves"]
    wrong = [{"sums": with_state_sum(r, "rare", name, value[name] * (1 + 3e-7))} for name in rh.FLOATS]
    wrong += [{"sums": with_state_sum(r, "rare", name, value[name] + 1)} for name in rh.COUNTS if name != "food"]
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
              {"camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * rh.STEPS - 1)},      # a camp-step missing
              {"camp sums": with_sum(r, "common", "warmer", "camps", 1.0)},                     # one too many
              {"camp sums": with_sum(r, "rare", "colder", "camp_members", steps - 1)},
              {"camp sums": with_sum(r, "rare", "warmer", "camp_prey", NAN)},
              {"camp sums": {**r["camp sums"], "rare": {"colder": r["camp sums"]["rare"]["colder"]}}}]
    for new in wrong:
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rh.check_runs([{**x, **new} if x is r else x for x in ev])
    for name in rh.FLOATS:                                         # added in another order: within the margin
        fine = {"sums": with_state_sum(r, "rare", name, value[name] * (1 + 5e-8))}
        rh.check_runs([{**x, **fine} if x is r else x for x in ev])
    moved = with_sum(r, "rare", "colder", "camps", CAMPS * (rh.STEPS - 1))         # a step counted for another state:
    moved["common"]["warmer"][CAMP_SUMS.index("camps")] = float(CAMPS)             # the total is right, no state is
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rh.check_runs([{**x, "camp sums": moved} if x is r else x for x in ev])
    for camps in (steps / PLACES - CAMPS, CAMPS * 2 * rh.STEPS):   # more than 14 a camp; a run twice as long
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rh.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", camps)} if x is r else x
                           for x in ev])
    fine = {"camp sums": with_sum(r, "rare", "colder", "camp_prey", 1.0)}          # prey is in one tally only
    rh.check_runs([{**x, **fine} if x is r else x for x in ev])
    nothing = tallies([0.0] * len(SUMS))                           # a run without a single predator-step
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rh.check_runs([{**x, **nothing} if x is r else x for x in ev])
    for guests, heirs in ((1.2, 0.1), (0.3, 0.4)):      # more guests than predator-steps; more heirs than guests
        many = tallies(sums_for(**{**SLOPES[rh.KIN], "guests": guests, "heirs": heirs}))
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rh.check_runs([{**x, **many} if x is r else x for x in ev])


def test_a_run_that_died_out_has_the_steps_that_go_with_its_rows():
    """The world counts the camps of the step in which it stops and writes no row in that step: a run with 12 rows
    stopped at a step from 60,001 to 65,000."""
    ev = cut(on_file(), rh.HOME, 3, 12)
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rh.HOME, 3, 0.0))

    def check(steps):
        new = {"camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * steps))}
        rh.check_runs([{**x, **new} if x is r else x for x in ev])

    for steps in (12 * rh.EVERY + 1, 13 * rh.EVERY):
        check(steps)
    for steps in (12 * rh.EVERY, 13 * rh.EVERY + 1, 0, rh.STEPS):
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            check(steps)
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):       # not a whole number of steps
        rh.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * 60_001 + 1.0)} if x is r
                       else x for x in ev])
    last = cut(on_file(), rh.HOME, 3, ROWS - 1)                    # died out in the last 5,000 steps
    r = next(r for r in last if (r["arm"], r["s"], r["start"]) == (rh.HOME, 3, 0.0))
    ended = {"camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * rh.STEPS))}
    rh.check_runs([{**x, **ended} if x is r else x for x in last])                 # also in the very last step


def test_the_tallies_of_a_real_run_that_died_out_agree():
    """Fuel that costs far more than a hunt brings: everybody starves within a few dozen steps."""
    rows, sums, camp_sums, faults = w.simulate(5, 1.0, 0, 3, PLACES, PLACES, 0.0, False, OWN, OWN, 1.0, False, False,
                                               True, SELF, 10_000, 5_000)
    assert np.isnan(rows).all() and faults == 0
    run = {"died out": True, "rows": 0, "sums": {state: sums[i].tolist() for i, state in enumerate(STATES)},
           "camp sums": {state: {kind: camp_sums[i, j].tolist() for j, kind in enumerate(CLASSES)}
                         for i, state in enumerate(STATES)}}
    ran = camp_sums[:, :, CAMP_SUMS.index("camps")].sum() / CAMPS
    assert ran == int(ran) and 5 < ran < 200 and rh.tallies_agree(run)
    assert not rh.tallies_agree({**run, "died out": False}) and not rh.tallies_agree({**run, "rows": 1})


def test_a_recount_that_found_a_fault_is_refused():
    ev = on_file()
    for arm in (rh.STILL, rh.HOME, KIN_BIRTH):
        with pytest.raises(RuntimeError, match="a run's members or hunters do not add up"):
            rh.check_runs(changed(ev, arm, 7, faults=1))


def test_guests_where_the_arm_has_none_are_refused():
    ev = on_file()
    refused = "a run has guests or moves that its arm does not allow"

    def check(arm, **other):
        r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (arm, 3, 1.0))
        new = tallies(sums_for(**{**SLOPES[arm], **other}))
        rh.check_runs([{**x, **new} if x is r else x for x in ev])

    for arm in (rh.STILL, rh.WARM):                                # the hunt goes along: no guests, hunters = members
        for other in (dict(guests=0.001), dict(guest=0.01), dict(hunters=1.9), dict(heirs=0.0, guests=1e-9)):
            with pytest.raises(RuntimeError, match=refused):
                check(arm, **other)
    for arm in (rh.HOME, HOME_FIRE, HOME_BIRTH):                   # only the mover keeps its ground: no guest by birth
        with pytest.raises(RuntimeError, match=refused):
            check(arm, heirs=0.001)
        check(arm, guests=0.9, hunters=-0.5)
    for arm in (rh.KIN, KIN_FIRE, KIN_BIRTH):
        check(arm, guests=0.9, heirs=0.9)
        check(arm, guests=0.0, heirs=0.0)                          # no guests at all is not refused
    with pytest.raises(RuntimeError, match=refused):               # no moves: none in the tallies either
        check(rh.STILL, moves=2.0)
    with pytest.raises(RuntimeError, match=refused):
        check(rh.STILL, arrivals=0.001)


def test_following_or_moves_where_the_arm_has_none_are_refused():
    ev = on_file()
    refused = "a run has following or moves that its arm does not allow"
    following = {"highest move": 0.01, "move over time": [0.01] * ROWS}
    moving = {"most moves": 1e-6, "moves": 1e-6, "moves over time": [1e-6] * ROWS}
    small = {"move over time": [0.0] * (ROWS - 1) + [0.0004]}      # agrees with a highest `move` of 0 once rounded,
    for wrong in (following, moving, {"most turned away": 1e-6}, small):   # but every row on file must be 0
        with pytest.raises(RuntimeError, match=refused):
            rh.check_runs(changed(ev, rh.STILL, 3, **wrong))
    with pytest.raises(RuntimeError, match=refused):               # no row, yet a number where none can be
        rh.check_runs(changed(cut(ev, rh.STILL, 3, 0), rh.STILL, 3, **{"most turned away": 0.0}))
    for arm in rh.ARMS:
        if arm != rh.STILL:
            rh.check_runs(changed(ev, arm, 3, **{"highest move": 0.9, "move over time": [0.9] * ROWS}))


def test_a_camp_beyond_its_places_is_refused_in_every_arm():
    ev = on_file()
    for arm in rh.ARMS:
        with pytest.raises(RuntimeError, match="a camp grew beyond its places"):
            rh.check_runs(changed(ev, arm, 2, **{"largest camp ever": 15.0}))


def test_rows_are_counted_from_the_first_while_they_are_whole():
    rows = np.ones((8, len(COLUMNS)))
    assert rh.filled_rows(rows) == (8, 0)
    for name in ("sorting", "gain", "mover_fuel"):                 # measures that may lack a value: still whole
        holed = rows.copy()
        holed[3, COLUMNS.index(name)] = NAN
        assert rh.filled_rows(holed) == (8, 0)
    died = rows.copy()
    died[5:] = NAN                                                 # the world stopped filling rows
    assert rh.filled_rows(died) == (5, 0)
    assert rh.filled_rows(np.full((8, len(COLUMNS)), NAN)) == (0, 0)
    for name in rh.NEEDED:
        holed = rows.copy()
        holed[5, COLUMNS.index(name)] = NAN                        # one needed value missing in row 6 of 8
        assert rh.filled_rows(holed) == (5, 3)                     # that row and the two after it still hold values


def test_numbers_without_a_value_are_written_as_null_and_read_back(tmp_path, monkeypatch):
    messy = {"a": [NAN, 1.0, float("inf")], "b": {"c": NAN}, "d": "x"}
    assert rh.strict(messy) == {"a": [None, 1.0, None], "b": {"c": None}, "d": "x"}
    monkeypatch.setattr(rh, "DATA", tmp_path)
    row = {"fuel": NAN, "s": 1, "moves over time": [0.001, NAN], "sums": {"rare": [1.0, NAN]},
           "camp sums": {"rare": {"colder": [NAN, 2.0]}}}
    (tmp_path / "evolve.jsonl").write_text(json.dumps(rh.strict(row), allow_nan=False) + "\n")
    (back,) = rh.rows_of("evolve")
    assert math.isnan(back["fuel"]) and back["s"] == 1
    assert back["moves over time"][0] == 0.001 and math.isnan(back["moves over time"][1])
    assert back["sums"]["rare"][0] == 1.0 and math.isnan(back["sums"]["rare"][1])
    assert math.isnan(back["camp sums"]["rare"]["colder"][0]) and back["camp sums"]["rare"]["colder"][1] == 2.0


@pytest.mark.parametrize("settings, verdict", (
    ({}, "PASSED"),
    ({"low": {(rh.HOME, 1.0): 3}}, "NOT PASSED"),
    ({"fuel": {rh.HOME: 0.01}}, "NOT PASSED"),
    ({"rates": {(rh.HOME, 0.0): 0.0001}}, "NOT PASSED"),
    ({"fuel": {rh.KIN: 0.01, HOME_FIRE: 0.5}}, "PASSED"),
    ({"fuel": {rh.WARM: 0.30}}, "INVALID"),                        # helping stays with moves to warmer camps
    ({"low": {(rh.STILL, 1.0): 3}}, "INVALID")))
def test_the_verdict_stage_on_made_up_runs(tmp_path, monkeypatch, settings, verdict):
    """The whole verdict stage, from a file of made-up runs to the verdict on file."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rh.experiment_hash())
    monkeypatch.setattr(rh, "DATA", tmp_path)
    monkeypatch.setattr(rh, "REGISTERED", registered)
    ev = on_file(**settings)
    (tmp_path / "evolve.jsonl").write_text("".join(json.dumps(rh.strict(r), allow_nan=False) + "\n" for r in ev))
    (tmp_path / "evolve.json").write_text(json.dumps({"hash": rh.experiment_hash(), "cpu hours": 0.0}))
    rh.judge()
    result = json.loads((tmp_path / "judge.json").read_text())
    assert result["verdict"].startswith(verdict)
    assert result["fuel's cost in energy per step"] == pytest.approx(rh.PRICE)
    assert result["tests"][rh.TEST_H]["holds"] == (verdict != "NOT PASSED")
    assert len(result["table"]["slopes per run, helping rare"]) == 16 and len(result["tests outside the verdict"]) == 9


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Every stage on a tiny scale, in its own folder, with its own seeds and the present code as registered."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rh.experiment_hash())
    for name, value in (("DATA", tmp_path / "data"), ("REGISTERED", registered), ("SEEDS", 2), ("STEPS", 2000),
                        ("EVERY", 1000), ("NEED", 2), ("WORKERS", 2), ("BASE", 9_700_000), ("MIN_STEPS", 100_000)):
        monkeypatch.setattr(rh, name, value)
    return tmp_path / "data"


def test_dry_run_of_every_stage(tiny):
    """The numbers mean nothing. Checks the order of the stages, the files, the one-run rule and the runs on file."""
    with pytest.raises(RuntimeError, match="evolve must run before judge"):
        rh.judge()
    assert not tiny.exists() or not list(tiny.glob("*.started"))        # a stage refused for its order is not marked
    rh.evolve()
    with pytest.raises(RuntimeError, match="evolve was started before: one run only"):
        rh.evolve()
    ev = rh.rows_of("evolve")
    assert len(ev) == 8 * 2 * 2 and min(r["seed"] for r in ev) >= 9_700_000        # not the registered seeds
    assert all(not r["died out"] and r["rows"] == 2 and r["values after the last row"] == 0 for r in ev)
    assert all(len(r["fuel over time"]) == len(r["moves over time"]) == 2 and r["faults"] == 0 for r in ev)
    still = [r for r in ev if r["arm"] == rh.STILL]
    assert len(still) == 4 and all(r["highest move"] == r["most moves"] == r["most turned away"] == 0 for r in still)
    following = [r for r in ev if rh.settings_of(r["arm"])[3]]
    assert len(following) == 7 * 2 * 2 and all(r["highest move"] > 0 for r in following)
    assert all(r["largest camp ever"] <= 14 and r["born_away"] > 0 for r in ev)
    for r in ev:                                                   # a run from nobody helping starts rare, one from
        first = "rare" if r["start"] == 0.0 else "common"          # everybody helping starts common
        assert r["sums"][first][0] > 0 and sum(r["sums"][state][0] for state in STATES) > 1_500_000
        assert sum(r["camp sums"][state][kind][CAMP_SUMS.index("camps")] for state in STATES
                   for kind in CLASSES) == CAMPS * 2000
        guests = sum(r["sums"][state][SUMS.index("guest")] for state in STATES)
        moves = sum(r["sums"][state][SUMS.index("moves")] for state in STATES)
        assert guests == 0 if rh.settings_of(r["arm"])[0] == HERE else (guests > 0) == (moves > 0)
    rh.check_runs(ev)
    rh.judge()
    result = json.loads((tiny / "judge.json").read_text())
    assert result["verdict"] in ("PASSED", "NOT PASSED") or result["verdict"].startswith("INVALID")
    assert result["hash"] == rh.experiment_hash() and set(result["table"]["measures, both starts"]) == set(rh.ARMS)
    assert len(result["tests outside the verdict"]) == 9
    pooled = result["table"]["slopes, runs pooled"][rh.WARM]["from 1"]["common"]
    assert pooled["steps"] > 1_500_000 and pooled["warmth"] is not None and pooled["warmth"] > 0
    assert sorted(p.name for p in tiny.glob("*.started")) == ["evolve.started", "judge.started"]
    before = (tiny / "judge.json").read_text()
    with pytest.raises(RuntimeError, match="judge was started before: one run only"):
        rh.judge()                                                 # the verdict cannot be made or written twice
    assert (tiny / "judge.json").read_text() == before


def test_a_stage_that_was_interrupted_cannot_start_again(tiny):
    tiny.mkdir()
    (tiny / "evolve.started").write_text("an earlier start")
    with pytest.raises(RuntimeError, match="evolve was started before"):
        rh.evolve()
    assert not (tiny / "evolve.jsonl").exists()


def test_a_stage_refuses_code_that_changed_after_an_earlier_stage(tiny):
    tiny.mkdir()
    (tiny / "evolve.json").write_text(json.dumps({"hash": "something else"}))
    with pytest.raises(RuntimeError, match="the code changed after evolve"):
        rh.start("judge")


def test_a_stage_refuses_code_that_is_not_the_registered_code(tiny, monkeypatch):
    rh.REGISTERED.write_text("0123456789abcdef")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rh.evolve()
    monkeypatch.setattr(rh, "REGISTERED", tiny / "no such file")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rh.evolve()
