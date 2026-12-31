"""The checks, the comparisons, what is asked at each price, the registered tests, the verdict rule, the seeds, the
one-run rule and a dry run."""

import json
import math

import numpy as np
import pytest

from ecological_models.camp_fire_screen.world import OWN, RANDOM_CAMP
from ecological_models.camp_fire_travel_cost import run_cost as rc
from ecological_models.camp_fire_travel_cost.world import COLUMNS

NAN = float("nan")
ROWS = rc.STEPS // rc.EVERY
OWN_NONE, OWN_FREE = rc.arm_of("own", rc.NONE), rc.arm_of("own", rc.FREE)
CHOOSY_FREE = rc.arm_of("own", rc.CHOOSY + rc.FREE)
FREE_RATE = (0.0004, 0.0005)                  # made-up moves per predator-step with free moves, from 0 and from 1


def paid(label, world="own"):
    return rc.arm_of(world, rc.PAID + label)


def choosy(label):
    return rc.arm_of("own", rc.CHOOSY + rc.PAID + label)


FUEL = {OWN_NONE: 0.55, OWN_FREE: 0.01, CHOOSY_FREE: 0.01,
        paid("1"): 0.01, paid("2"): 0.02, paid("4"): 0.3, paid("8"): 0.5, paid("16"): 0.52,
        choosy("1"): 0.01, choosy("2"): 0.01, choosy("4"): 0.02, choosy("8"): 0.3, choosy("16"): 0.5}


def one(arm, start, fuel, died=False, rate=None, trait=None):
    """A made-up run, the same in every row. Moves per predator-step: none with no moves; FREE_RATE with free moves
    (also for choosy followers); 0.0001 at a price, unless `rate` says otherwise. `move`: 0.8 where predators can
    follow, unless `trait` says otherwise; the bar for the gain: 0.2 where followers are choosy."""
    _, _, price, picky, follow = rc.settings_of(arm)
    if rate is None:
        rate = 0.0 if not follow else FREE_RATE[int(start)] if price == 0 else 0.0001
    move = (0.8 if trait is None else trait) if follow else 0.0
    pick = 0.2 if picky else 0.0
    return {"arm": arm, "start": start, "died out": died, "fuel": fuel, "rows": ROWS, "values after the last row": 0,
            "highest move": move, "most moves": rate, "highest pick": pick, "moves over time": [rate] * ROWS,
            "fuel over time": [fuel] * ROWS, "move over time": [move] * ROWS, "pick over time": [pick] * ROWS,
            "most turned away": 0.0001 if follow else 0.0, "most too poor": 0.0001 if price else 0.0,
            "largest camp ever": 14.0, "turned away": 0.1, "could not pay": 0.2,
            **{k: 1.0 for k in rc.ARM_FIELDS if k not in ("fuel", "move", "moves", "pick")},
            "move": move, "moves": rate, "pick": pick}


def runs(fuel=None, low=None, high=None, died=None, values=None, rates=None, traits=None, step=0.001):
    """Rows of every arm. `fuel`: fuel per arm (default: FUEL for the own arms, 0.05 for the controls). `low`:
    {(arm, start): n} runs of that arm fall to 0.1; `high`: the same, n runs at 0.3; `died`: n runs die out;
    `values`: {(arm, start): the fuel of each run}; `rates`: {arm: moves per predator-step, or one per start};
    `traits`: {arm: `move`}. Within an own arm the runs differ by `step`, so that a comparison has no ties."""
    level = {**{arm: 0.05 for arm in rc.ARMS}, **FUEL, **(fuel or {})}
    low, high, died, values = low or {}, high or {}, died or {}, values or {}
    rates, traits = rates or {}, traits or {}
    ev = []
    for arm in rc.ARMS:
        for st in rc.STARTS:
            rate = rates.get(arm)
            rate = rate[int(st)] if isinstance(rate, tuple) else rate
            for s in range(rc.SEEDS):
                value = level[arm] + step * s if 0.2 < level[arm] < 0.6 else level[arm]
                if s < low.get((arm, st), 0):
                    value = 0.1
                if s < high.get((arm, st), 0):
                    value = 0.3
                if (arm, st) in values:
                    value = values[arm, st][s]
                ev.append(one(arm, st, value, died=s < died.get((arm, st), 0), rate=rate, trait=traits.get(arm)))
    return ev


def test_the_arms():
    assert len(rc.ARMS) == 27 == len(set(rc.ARMS)) and rc.LABELS == ("1", "2", "4", "8", "16")
    assert rc.ARMS[:6] == ("own, no moves", "random fire, no moves", "random birth, no moves", "own, free moves",
                           "random fire, free moves", "random birth, free moves")
    assert rc.ARMS[6:9] == ("own, moves cost 1", "random fire, moves cost 1", "random birth, moves cost 1")
    assert rc.ARMS[18:21] == ("own, moves cost 16", "random fire, moves cost 16", "random birth, moves cost 16")
    assert rc.ARMS[21:] == ("own, choosy, free moves", "own, choosy, moves cost 1", "own, choosy, moves cost 2",
                            "own, choosy, moves cost 4", "own, choosy, moves cost 8", "own, choosy, moves cost 16")


def test_the_settings_of_an_arm():
    assert rc.settings_of("own, no moves") == (OWN, OWN, 0.0, False, False)
    assert rc.settings_of("random fire, no moves") == (RANDOM_CAMP, OWN, 0.0, False, False)
    assert rc.settings_of("own, free moves") == (OWN, OWN, 0.0, False, True)
    assert rc.settings_of("random birth, free moves") == (OWN, RANDOM_CAMP, 0.0, False, True)
    assert rc.settings_of("own, choosy, free moves") == (OWN, OWN, 0.0, True, True)
    assert rc.settings_of("random fire, moves cost 4") == (RANDOM_CAMP, OWN, pytest.approx(0.6), False, True)
    assert rc.settings_of("own, choosy, moves cost 16") == (OWN, OWN, pytest.approx(2.4), True, True)
    assert [rc.settings_of(paid(label))[2] for label in rc.LABELS] == pytest.approx([0.15, 0.3, 0.6, 1.2, 2.4])
    assert all(isinstance(rc.settings_of(arm)[2], float) for arm in rc.ARMS)


def test_checks_hold_at_the_bar_and_fail_one_run_below_it():
    kind = rc.PAID + "8"
    table = rc.table_of(runs(low={(paid("8"), 0.0): 2}, high={(paid("8", "random fire"), 1.0): 2}))
    assert table["checks"][kind]["holds"] and table["kept runs from 0 and 1"][paid("8")] == [18, 20]
    low = rc.table_of(runs(low={(paid("8"), 0.0): 3}))["checks"][kind]
    assert not low["holds"] and not low["checks"]["1 arises"] and low["checks"]["2 kept"]
    assert not low["own arm keeps helping"]
    high = rc.table_of(runs(high={(paid("8", "random fire"), 1.0): 3}))["checks"][kind]
    assert not high["holds"] and not high["checks"]["3 lost, random fire"] and high["checks"]["4 lost, random birth"]
    assert high["own arm keeps helping"]


def test_each_kind_of_moving_has_its_own_checks_and_counts():
    table = rc.table_of(runs(low={(OWN_NONE, 1.0): 3}, high={(paid("2", "random birth"), 0.0): 3}))
    assert set(table["checks"]) == {rc.NONE, rc.FREE, *(rc.PAID + label for label in rc.LABELS)}
    assert not table["checks"][rc.NONE]["checks"]["2 kept"] and table["checks"][rc.NONE]["checks"]["1 arises"]
    assert not table["checks"][rc.PAID + "2"]["checks"]["4 lost, random birth"]
    assert table["checks"][rc.PAID + "8"]["holds"] and not table["checks"][rc.FREE]["holds"]
    kept, lost = table["kept runs from 0 and 1"], table["lost runs from 0 and 1"]
    assert kept[OWN_FREE] == [0, 0] and kept[paid("4")] == [20, 20]
    assert lost[OWN_FREE] == [20, 20] and lost[paid("4")] == [0, 0]
    assert lost[OWN_NONE] == [0, 3] and lost[choosy("4")] == [20, 20]
    assert set(table["kept runs from 0 and 1"]) == {arm for arm in rc.ARMS if arm.startswith("own, ")}
    assert len(table["kept runs from 0 and 1"]) == 13


def test_fuel_exactly_at_a_bar_counts_and_fuel_without_a_value_does_not():
    kind, own = rc.PAID + "4", paid("4")
    at_bar = {own: rc.KEPT, paid("4", "random fire"): rc.LOST, paid("4", "random birth"): rc.LOST}
    checks = rc.table_of(runs(fuel=at_bar, step=0))["checks"][kind]
    assert checks["holds"] and checks["kept runs from 0 and 1"] == [rc.SEEDS, rc.SEEDS]
    over_bar = {**at_bar, own: rc.KEPT - 1e-9, paid("4", "random fire"): rc.LOST + 1e-9}
    checks = rc.table_of(runs(fuel=over_bar, step=0))["checks"][kind]
    assert checks["kept runs from 0 and 1"] == [0, 0] and checks["lost runs from 0 and 1"]["random fire"] == [0, 0]
    table = rc.table_of(runs(fuel={own: NAN}))
    assert table["checks"][kind]["kept runs from 0 and 1"] == [0, 0]
    assert math.isnan(table["mean fuel"][own + ", from 0"]) and not table["at each price"]["4"]["helping is back"]


def test_a_run_that_died_out_counts_for_no_check_and_no_mean():
    kind, own = rc.PAID + "8", paid("8")
    values = {(own, 0.0): [0.9] * 3 + [0.5] * 17}
    table = rc.table_of(runs(values=values, died={(own, 0.0): 3}))
    assert table["checks"][kind]["kept runs from 0 and 1"] == [rc.SEEDS - 3, rc.SEEDS]
    assert not table["checks"][kind]["holds"] and not table["at each price"]["8"]["helping arises and stays"]
    assert table["died out"][own + ", from 0"] == 3 and table["mean fuel"][own + ", from 0"] == pytest.approx(0.5)
    table = rc.table_of(runs(died={(paid("8", "random birth"), 1.0): 3}))
    assert table["checks"][kind]["lost runs from 0 and 1"]["random birth"] == [rc.SEEDS, rc.SEEDS - 3]
    assert not table["checks"][kind]["checks"]["4 lost, random birth"]


def test_missing_runs_are_refused():
    with pytest.raises(RuntimeError, match="runs are missing"):
        rc.table_of(runs()[1:])


def test_a_comparison_needs_a_small_p_and_a_gap():
    table = rc.table_of(runs())                                    # no moves 0.55, at 8 steps 0.5, at 4 0.3, free 0.01
    free = table["fuel lower with free moves than with no moves"]
    assert free["shown"] and free["from 0"]["gap"] == pytest.approx(0.5495) and free["from 0"]["p"] < 1e-6
    assert free["from 0"]["runs"] == [rc.SEEDS, rc.SEEDS] and free["from 0"]["mean low"] == pytest.approx(0.01)
    near = table["fuel lower than with no moves"][paid("8")]       # every run lower, by 0.05 only
    assert near["from 1"]["p"] < 1e-6 and near["from 1"]["gap"] == pytest.approx(0.05) and not near["shown"]
    assert table["fuel lower than with no moves"][paid("4")]["shown"]
    assert OWN_NONE not in table["fuel lower than with no moves"] and len(table["fuel lower than with no moves"]) == 12
    same = rc.table_of(runs(fuel={paid("8"): 0.55}))["fuel lower than with no moves"][paid("8")]
    assert not same["shown"] and same["from 0"]["p"] == pytest.approx(0.5, abs=0.01)
    back = rc.table_of(runs(fuel={paid("8"): 0.58}))["fuel lower than with no moves"][paid("8")]
    assert not back["shown"] and back["from 0"]["p"] > 0.99


def test_a_comparison_is_judged_from_each_start():
    ev = runs(values={(paid("8"), 1.0): [0.05] * rc.SEEDS})
    compared = rc.from_each_start(rc.arms_of(ev), OWN_FREE, paid("8"))
    assert compared["from 0"]["shown"] and not compared["from 1"]["shown"] and not compared["shown"]
    assert compared["from 1"]["gap"] == pytest.approx(0.04)
    at = rc.table_of(ev)["at each price"]["8"]
    assert not at["fuel higher than with free moves"] and not at["helping is back"] and not at["holds"]


def test_a_large_gap_with_a_p_that_is_not_small_is_not_shown():
    split = [0.0] * 10 + [0.9] * 10                                # mean 0.45: half the runs below the other arm
    compared = rc.from_each_start(rc.arms_of(runs(values={(paid("8"), 0.0): split})), OWN_FREE, paid("8"))
    assert compared["from 0"]["gap"] == pytest.approx(0.44) and compared["from 0"]["p"] > 0.4
    assert not compared["from 0"]["shown"] and compared["from 1"]["shown"] and not compared["shown"]


def test_the_comparison_matches_a_hand_count(monkeypatch):
    """Five against five without overlap, by hand: U = 0, mean 12.5, sd sqrt(25 * 11 / 12); correction 0.5."""
    monkeypatch.setattr(rc, "NEED", 5)
    a, b = [0.10, 0.11, 0.12, 0.13, 0.14], [0.30, 0.31, 0.32, 0.33, 0.34]
    z = (0 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)
    out = rc.lower([one(OWN_FREE, 0.0, v) for v in a], [one(OWN_NONE, 0.0, v) for v in b])
    assert out["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9)
    assert out["p"] == pytest.approx(0.0061, abs=1e-4) and out["shown"] and out["gap"] == pytest.approx(0.2)
    back = rc.lower([one(OWN_FREE, 0.0, v) for v in b], [one(OWN_NONE, 0.0, v) for v in a])
    z = (25 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)                # the other way round: U = 25
    assert back["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9) and not back["shown"]


def test_a_comparison_with_too_few_runs_is_not_made():
    still = [one(OWN_NONE, 0.0, 0.55) for _ in range(20)]
    out = rc.lower([one(OWN_FREE, 0.0, 0.01, died=s < 3) for s in range(20)], still)
    assert out["runs"] == [17, 20] and not out["shown"] and math.isnan(out["p"]) and math.isnan(out["gap"])
    out = rc.lower([one(OWN_FREE, 0.0, 0.01, died=s < 2) for s in range(20)], still)
    assert out["runs"] == [18, 20] and out["shown"]


def test_how_often_predators_moved():
    ev = runs(rates={paid("4"): (0.0003, 0.0007)})
    moving = rc.table_of(ev)["moving"]
    assert moving[OWN_NONE] == {"second half, from 0 and 1": [0.0, 0.0], "mean": 0.0, "peak": 0.0,
                                "from 0 and 1": [0.0, 0.0]}
    assert moving[OWN_FREE]["second half, from 0 and 1"] == pytest.approx(list(FREE_RATE))
    assert moving[paid("4")]["second half, from 0 and 1"] == pytest.approx([0.0003, 0.0007])
    assert moving[OWN_FREE]["from 0 and 1"] == pytest.approx(list(FREE_RATE))
    assert moving[OWN_FREE]["mean"] == pytest.approx(0.00045) and moving[OWN_FREE]["peak"] == pytest.approx(0.0005)
    assert moving[paid("4")]["from 0 and 1"] == pytest.approx([0.0003, 0.0007])
    assert moving[paid("4")]["mean"] == pytest.approx(0.0005) and moving[paid("4")]["peak"] == pytest.approx(0.0007)
    for r in ev:                                                   # one run alone far higher in one row: the peak is
        if (r["arm"], r["start"]) == (OWN_FREE, 0.0):              # a mean over the runs of a start
            r["moves over time"] = [0.01] + [0.0004] * (ROWS - 1)
            break
    moving = rc.moving_of(rc.arms_of(ev), OWN_FREE)
    assert moving["peak"] == pytest.approx((0.01 + 19 * 0.0004) / 20)
    assert moving["from 0 and 1"][0] == pytest.approx(0.0004 + (0.01 - 0.0004) / (20 * ROWS))
    for r in ev:                                                   # a run that died out early has no later rows
        if (r["arm"], r["start"]) == (OWN_FREE, 1.0):
            r["moves over time"] = [0.0005, 0.0005] + [NAN] * (ROWS - 2)
            break
    assert rc.moving_of(rc.arms_of(ev), OWN_FREE)["from 0 and 1"][1] == pytest.approx(0.0005)
    assert moving["second half, from 0 and 1"] == pytest.approx(list(FREE_RATE))   # the whole run is reported only


def test_the_moves_of_the_second_half_are_those_of_the_runs_that_lasted():
    """What the tests use: per start, the mean over the runs that did not die out of the run's second-half moves."""
    ev = runs()
    for s, r in enumerate(r for r in ev if (r["arm"], r["start"]) == (paid("8"), 0.0)):
        r["moves"] = 0.0002 if s < 10 else 0.0006                  # the whole-run series stay at 0.0001
        r["died out"] = s >= 18                                    # two of the high runs died out
    moving = rc.moving_of(rc.arms_of(ev), paid("8"))
    assert moving["second half, from 0 and 1"] == pytest.approx([(10 * 0.0002 + 8 * 0.0006) / 18, 0.0001])
    assert moving["from 0 and 1"] == pytest.approx([0.0001, 0.0001])
    for r in ev:
        if (r["arm"], r["start"]) == (paid("8"), 1.0):
            r["died out"] = True                                   # no run of this start lasted: no rate
    assert math.isnan(rc.moving_of(rc.arms_of(ev), paid("8"))["second half, from 0 and 1"][1])


def test_what_is_asked_at_each_price():
    table = rc.table_of(runs())
    prices = table["at each price"]
    assert [prices[x]["helping arises and stays"] for x in rc.LABELS] == [False, False, True, True, True]
    assert [prices[x]["fuel higher than with free moves"] for x in rc.LABELS] == [False, False, True, True, True]
    assert [prices[x]["helping is back"] for x in rc.LABELS] == [False, False, True, True, True]
    assert not any(prices[x]["predators still move"] or prices[x]["holds"] for x in rc.LABELS)
    assert prices["4"]["kept runs from 0 and 1"] == [20, 20]
    assert prices["4"]["moves made from 0 and 1"] == pytest.approx([0.0001, 0.0001])
    assert prices["4"]["moves made as a share of the free rate"] == pytest.approx([0.25, 0.2])
    assert table["price that brings helping back"] == "4"
    picky = table["at each price, choosy followers"]
    assert [picky[x]["helping is back"] for x in rc.LABELS] == [False, False, False, True, True]


@pytest.mark.parametrize("rate, still", (((0.0004, 0.0005), True), ((0.0005, 0.0006), True), ((0.0004, 0.00049), False),
                                         ((0.00039, 0.0009), False), (0.0, False), ((NAN, 0.0009), False)))
def test_predators_still_move_if_they_move_as_often_as_with_free_moves_from_each_start(rate, still):
    at = rc.table_of(runs(rates={paid("8"): rate}))["at each price"]["8"]
    assert at["predators still move"] == still and at["holds"] == still and at["helping is back"]


def test_moves_count_over_the_second_half_only_and_there_must_be_some():
    ev = runs()
    for r in ev:                                                   # many moves in the first half, few after it
        if r["arm"] == paid("8"):
            r["moves over time"] = [0.01] * (ROWS // 2) + [0.0001] * (ROWS // 2)
    table = rc.table_of(ev)
    assert table["moving"][paid("8")]["from 0 and 1"] == pytest.approx([0.00505, 0.00505])      # far above free
    at = table["at each price"]["8"]
    assert at["helping is back"] and not at["predators still move"] and not at["holds"]
    still = runs(rates={OWN_FREE: 0.0, paid("8"): 0.0, paid("16"): 0.00001})   # nobody moved with free moves either
    prices = rc.table_of(still)["at each price"]
    assert not prices["8"]["predators still move"] and prices["16"]["predators still move"]
    assert math.isnan(prices["8"]["moves made as a share of the free rate"][0])


def test_the_registered_tests_and_the_verdict():
    tests = rc.tests_of(rc.table_of(runs(rates={paid("8"): 0.0006})))
    assert tests["reference"] == {"without moves helping arises and stays": True,
                                  "with free moves helping is lost": True,
                                  "fuel lower with free moves than with no moves": True, "holds": True}
    assert tests[rc.TEST_T] == {"holds": True, "prices at which it holds": ["8"]}
    assert rc.verdict_of(tests) == "PASSED"
    tests = rc.tests_of(rc.table_of(runs(rates={paid("4"): 0.0006, paid("16"): 0.0006, paid("1"): 0.0006})))
    assert tests[rc.TEST_T] == {"holds": True, "prices at which it holds": ["4", "16"]}     # at 1 helping is lost
    tests = rc.tests_of(rc.table_of(runs()))                                               # nowhere enough moves
    assert tests[rc.TEST_T] == {"holds": False, "prices at which it holds": []} and tests["reference"]["holds"]
    assert rc.verdict_of(tests) == "NOT PASSED"


UNEVEN = {(OWN_FREE, st): [0.9] * 2 + [0.15] * 18 for st in rc.STARTS}    # lost in 18 runs, yet a mean of 0.225
MOVING = {paid(label): 0.0006 for label in rc.LABELS}                     # enough moves at every price


@pytest.mark.parametrize("settings, verdict, failing", (
    ({"rates": MOVING}, "PASSED", None),
    ({"rates": MOVING, "low": {(paid("4"), 0.0): 3}}, "PASSED", None),                     # it still holds at 8 and 16
    ({"rates": {paid("1"): 0.0006, paid("2"): 0.0006}}, "NOT PASSED", None),               # moves where helping is lost
    ({"rates": {paid("8"): 0.0006}, "low": {(paid("8"), 1.0): 3}}, "NOT PASSED", None),
    ({"rates": {paid("8"): (0.0006, 0.0004)}}, "NOT PASSED", None),                        # too few moves from 1
    ({"rates": MOVING, "values": UNEVEN, "fuel": {paid(x): 0.25 for x in ("4", "8", "16")}}, "NOT PASSED", None),
    ({"rates": MOVING, "low": {(OWN_NONE, 0.0): 3}}, "INVALID", "without moves helping arises and stays"),
    ({"rates": MOVING, "high": {(OWN_FREE, 1.0): 3}}, "INVALID", "with free moves helping is lost"),
    ({"rates": MOVING, "fuel": {OWN_FREE: 0.30}}, "INVALID", "with free moves helping is lost"),
    ({"rates": MOVING, "values": {(OWN_FREE, st): [0.15] * 18 + [3.0] * 2 for st in rc.STARTS},
      "fuel": {OWN_NONE: 0.4}}, "INVALID", "fuel lower with free moves than with no moves")))
def test_what_decides_the_verdict(settings, verdict, failing):
    tests = rc.tests_of(rc.table_of(runs(**settings)))
    assert rc.verdict_of(tests).startswith(verdict)
    assert tests[rc.TEST_T]["holds"] == bool(tests[rc.TEST_T]["prices at which it holds"])
    if failing:
        assert not tests["reference"][failing] and not tests["reference"]["holds"]
        assert sum(not v for v in tests["reference"].values()) == 2    # that part and the whole, no other
    else:
        assert tests["reference"]["holds"] and tests[rc.TEST_T]["holds"] == (verdict == "PASSED")


def test_the_verdict_reads_only_its_own_parts():
    """Not the controls, not the choosy followers, not the trait for following."""
    changed = runs(rates={paid("8"): 0.0006}, traits={paid("8"): 0.01},
                   low={(choosy("8"), 0.0): 20, (choosy("16"), 1.0): 20},
                   high={(paid("8", "random fire"), 0.0): 20, (rc.arm_of("random fire", rc.NONE), 1.0): 20,
                         (rc.arm_of("random birth", rc.FREE), 0.0): 20, (CHOOSY_FREE, 0.0): 20})
    table = rc.table_of(changed)
    assert not table["checks"][rc.PAID + "8"]["holds"] and not table["checks"][rc.NONE]["holds"]
    assert table["following kept, runs from 0 and 1"][paid("8")] == [0, 0]
    assert rc.verdict_of(rc.tests_of(table)) == "PASSED"


def test_the_tests_outside_the_verdict():
    seconds = rc.seconds_of(rc.table_of(runs()))
    assert seconds["1 a price brings helping back, whatever moving is left"] == {"price": "4", "holds": True}
    assert seconds["2 choosy followers"] == {
        "with free moves helping is lost": True,
        "helping is back at the price that brings it back with the screen's followers": False,
        "lowest price that brings helping back": "8",
        "at some price helping arises and stays while predators still move": False}
    assert seconds["3 following is kept at the price that brings helping back"] == {"price": "4", "holds": True}
    seconds = rc.seconds_of(rc.table_of(runs(fuel={choosy("4"): 0.3}, rates={choosy("16"): 0.0006},
                                             traits={paid("4"): 0.2})))
    assert seconds["2 choosy followers"] == {
        "with free moves helping is lost": True,
        "helping is back at the price that brings it back with the screen's followers": True,
        "lowest price that brings helping back": "4",
        "at some price helping arises and stays while predators still move": True}
    assert seconds["3 following is kept at the price that brings helping back"] == {"price": "4", "holds": False}
    seconds = rc.seconds_of(rc.table_of(runs(traits={paid("4"): 0.25}, high={(CHOOSY_FREE, 1.0): 3})))
    assert seconds["3 following is kept at the price that brings helping back"]["holds"]       # at the bar
    assert seconds["2 choosy followers"] == {                      # helping is not lost with choosy followers and free
        "with free moves helping is lost": False,                  # moves: the price is then not what is tested
        "helping is back at the price that brings it back with the screen's followers": None,
        "lowest price that brings helping back": None,
        "at some price helping arises and stays while predators still move": None}
    nowhere = {paid(x): 0.02 for x in ("4", "8", "16")}            # no price brings helping back
    seconds = rc.seconds_of(rc.table_of(runs(fuel=nowhere)))
    assert seconds["1 a price brings helping back, whatever moving is left"] == {"price": None, "holds": False}
    assert seconds["3 following is kept at the price that brings helping back"] == {"price": None, "holds": None}
    picky = seconds["2 choosy followers"]
    assert picky["helping is back at the price that brings it back with the screen's followers"] is None
    assert picky["lowest price that brings helping back"] == "8"


def test_following_is_kept_by_the_bar_for_helping():
    table = rc.table_of(runs(traits={paid("4"): 0.24, paid("8"): 0.25}))
    kept = table["following kept, runs from 0 and 1"]
    assert kept[paid("4")] == [0, 0] and kept[paid("8")] == [20, 20] and kept[OWN_NONE] == [0, 0]
    assert kept[OWN_FREE] == [20, 20]


def test_reported_measures():
    table = rc.table_of(runs(values={(paid("4"), 0.0): [0.1] * 5 + [0.2] * 5 + [0.4] * 10}))
    assert set(table["measures, both starts"]) == set(rc.ARMS)
    own = table["measures, both starts"][paid("8")]
    assert own["fuel"] == pytest.approx(0.5 + 0.001 * 9.5) and own["turned away"] == pytest.approx(0.1)
    assert own["gain"] == 1.0 and own["poor"] == 1.0 and own["pick"] == 0.0 and own["move"] == pytest.approx(0.8)
    assert own["could not pay"] == pytest.approx(0.2) and own["moves"] == pytest.approx(0.0001)
    assert table["measures, both starts"][choosy("8")]["pick"] == pytest.approx(0.2)
    mixed = table["measures, both starts"][paid("4")]              # from 0: a quarter lost, half kept; from 1: all kept
    assert mixed["rows of the second half with fuel at most 0.15"] == pytest.approx(5 / 40)
    assert mixed["rows of the second half with fuel at least 0.25"] == pytest.approx(30 / 40)
    control = table["measures, both starts"][paid("4", "random fire")]
    assert "rows of the second half with fuel at most 0.15" not in control
    assert math.isnan(rc.over(1.0, 0.0)) and math.isnan(rc.over(NAN, 2.0)) and rc.over(1.0, 2.0) == 0.5


def test_every_registered_run_has_its_own_seed():
    seeds = [rc.seed_of(*job) for job in rc.jobs_of()]
    assert len(seeds) == 27 * 2 * 20 == 1080 and len(set(seeds)) == 1080
    assert 5_700_000 <= min(seeds) and max(seeds) < 5_800_000


def test_costs_prices_and_bars_are_the_registered_ones():
    assert rc.FUEL_COST == pytest.approx(1.8976, abs=1e-4) and rc.LOOK_RANGE == 3 and rc.HUNT == 0
    assert rc.STEPS_PAID == (1, 2, 4, 8, 16) and list(rc.PRICES.values()) == pytest.approx([0.15, 0.3, 0.6, 1.2, 2.4])
    assert (rc.SEEDS, rc.NEED, rc.KEPT, rc.LOST, rc.P_BAR, rc.GAP) == (20, 18, 0.25, 0.15, 0.01, 0.10)
    assert (rc.STEPS, rc.EVERY) == (200_000, 5_000)
    assert rc.ROUNDING == pytest.approx(0.0005, rel=0.01) and rc.ROUNDING > 0.0005


def test_the_code_is_the_registered_code():
    assert rc.REGISTERED.read_text().strip() == rc.experiment_hash()


def on_file(**settings):
    """Made-up rows for every registered run, with the registered seeds."""
    ev, count = runs(**settings), {}
    for r in ev:
        key = (r["arm"], r["start"])
        r["s"] = count[key] = count.get(key, -1) + 1
        r["seed"] = rc.seed_of(r["arm"], r["start"], r["s"])
    return ev


def changed(ev, arm, s, **new):
    return [{**r, **new} if (r["arm"], r["s"]) == (arm, s) else r for r in ev]


def cut(ev, arm, s, rows):
    """The same runs, but one run of an arm (from each start) died out after `rows` rows: nothing after them."""
    out = []
    for r in ev:
        if (r["arm"], r["s"]) == (arm, s):
            series = {k: r[k][:rows] + [NAN] * (ROWS - rows) for k in rc.SERIES}
            late = series["fuel over time"][ROWS // 2:rows]
            if not late:
                r = {**r, "moves": NAN, "move": NAN, "pick": NAN}
            r = {**r, **series, "rows": rows, "died out": True, "fuel": sum(late) / len(late) if late else NAN,
                 "most moves": max(series["moves over time"][:rows], default=NAN),
                 "highest move": max(series["move over time"][:rows], default=NAN),
                 "highest pick": max(series["pick over time"][:rows], default=NAN)}
            if not rows:
                r = {**r, "most turned away": NAN, "most too poor": NAN, "largest camp ever": NAN}
        out.append(r)
    return out


def test_the_runs_on_file_must_be_the_registered_ones():
    ev = on_file()
    rc.check_runs(ev)
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rc.check_runs(ev[1:] + ev[-1:])                            # the right number of runs, one of them twice
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rc.check_runs([{**ev[0], "seed": ev[0]["seed"] + 1}] + ev[1:])


def test_a_run_that_lasted_must_have_every_row():
    ev = on_file()
    refused = "rows and dying out do not agree in a run"
    with pytest.raises(RuntimeError, match=refused):
        rc.check_runs(changed(ev, paid("8"), 3, rows=ROWS - 1))
    with pytest.raises(RuntimeError, match=refused):
        rc.check_runs(changed(ev, paid("8"), 3, **{"died out": True}))             # every row, yet marked as died out
    with pytest.raises(RuntimeError, match=refused):
        rc.check_runs(changed(cut(ev, paid("8"), 3, 12), paid("8"), 3, **{"died out": False}))
    rc.check_runs(cut(ev, paid("8"), 3, 12))                       # died out before the second half: no fuel
    rc.check_runs(cut(ev, OWN_FREE, 5, 30))
    rc.check_runs(cut(ev, choosy("4"), 5, ROWS - 1))
    rc.check_runs(cut(ev, choosy("4"), 5, 0))
    with pytest.raises(RuntimeError, match="a run has values after a row without them"):
        rc.check_runs(changed(cut(ev, paid("8"), 3, 12), paid("8"), 3, **{"values after the last row": 2}))


def test_a_runs_summary_must_agree_with_its_rows_over_time():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"]) == (choosy("8"), 5))
    late = [r["fuel"]] * (ROWS - 1) + [r["fuel"] + 0.2]            # the last row differs: the mean moves by 0.01
    for wrong in ({"fuel": NAN}, {"fuel": r["fuel"] + 0.0006}, {"fuel": r["fuel"] - 0.0006}, {"fuel over time": late},
                  {"highest move": r["highest move"] + 0.0006}, {"highest pick": r["highest pick"] + 0.0006},
                  {"move": r["move"] + 0.0006}, {"pick": r["pick"] - 0.0006}, {"moves": r["moves"] * 1.001},
                  {"move": NAN}, {"moves": 0.0},
                  {"most moves": r["most moves"] * 1.001}, {"highest move": 0.5}, {"highest pick": 0.0},
                  {"moves over time": r["moves over time"] + [0.0004]},            # one row too many
                  {"moves over time": r["moves over time"] + [0.0004], "rows": ROWS + 1},
                  {"moves over time": r["moves over time"][:-1]}, {"pick over time": r["pick over time"][:-1]},
                  {"fuel over time": r["fuel over time"][:-1] + [NAN]},            # a row counted, without its fuel
                  {"move over time": [NAN] + r["move over time"][1:]}, {"rows": ROWS + 1}):
        with pytest.raises(RuntimeError, match="a run's summary does not agree with its rows over time"):
            rc.check_runs(changed(ev, choosy("8"), 5, **wrong))
    gone = cut(ev, choosy("8"), 5, 12)
    for wrong in ({"fuel": 0.01}, {"most moves": NAN}, {"moves over time": r["moves over time"]}):
        with pytest.raises(RuntimeError, match="a run's summary does not agree with its rows over time"):
            rc.check_runs(changed(gone, choosy("8"), 5, **wrong))
    rc.check_runs(changed(ev, choosy("8"), 5, fuel=r["fuel"] + 0.0005))            # written rounded: within 0.0005
    rc.check_runs(changed(ev, choosy("8"), 5, **{"highest move": r["highest move"] - 0.0005}))
    rc.check_runs(changed(ev, choosy("8"), 5, **{"highest pick": r["highest pick"] + 0.0005}))
    rc.check_runs(changed(ev, choosy("8"), 5, move=r["move"] + 0.0005, pick=r["pick"] - 0.0005))


def test_what_an_arm_does_not_allow_is_refused():
    ev = on_file()
    refused = "a run has following, moves, a bar or a price that its arm does not allow"
    rc.check_runs(cut(ev, OWN_NONE, 3, 0))                         # no row at all
    rc.check_runs(cut(ev, OWN_NONE, 3, 7))
    following = {"highest move": 0.01, "move over time": [0.01] * ROWS, "move": 0.01}
    moving = {"most moves": 1e-6, "moves over time": [1e-6] * ROWS, "moves": 1e-6}
    small = {"move over time": [0.0] * (ROWS - 1) + [0.0004]}      # agrees with a highest `move` of 0 once rounded,
    for wrong in (following, moving, {"most turned away": 1e-6}, {"most too poor": 1e-6}, small):   # but must be 0
        with pytest.raises(RuntimeError, match=refused):
            rc.check_runs(changed(ev, OWN_NONE, 3, **wrong))
    with pytest.raises(RuntimeError, match=refused):               # no row, yet a number where none can be
        rc.check_runs(changed(cut(ev, OWN_NONE, 3, 0), OWN_NONE, 3, **{"most turned away": 0.0}))
    picking = {"highest pick": 0.1, "pick over time": [0.1] * ROWS, "pick": 0.1}
    faint = {"pick over time": [0.0] * (ROWS - 1) + [0.0004]}
    for arm in (OWN_NONE, OWN_FREE, paid("8"), paid("2", "random birth")):         # not choosy: no bar for the gain
        for wrong in (picking, faint):
            with pytest.raises(RuntimeError, match=refused):
                rc.check_runs(changed(ev, arm, 3, **wrong))
    for arm in (OWN_FREE, CHOOSY_FREE, rc.arm_of("random fire", rc.FREE)):         # a free move: nobody too poor
        with pytest.raises(RuntimeError, match=refused):
            rc.check_runs(changed(ev, arm, 3, **{"most too poor": 1e-6}))
    rc.check_runs(changed(ev, paid("8"), 3, **{"most too poor": 0.002, "most turned away": 0.001}))
    rc.check_runs(changed(ev, CHOOSY_FREE, 3, **{"highest pick": 0.9, "pick over time": [0.9] * ROWS, "pick": 0.9}))
    rc.check_runs(changed(ev, choosy("16"), 3, **{"highest pick": 0.0, "pick over time": [0.0] * ROWS, "pick": 0.0}))
    rc.check_runs(changed(ev, paid("16"), 3, **{"most moves": 0.0, "moves over time": [0.0] * ROWS, "moves": 0.0,
                                                "highest move": 0.0, "move over time": [0.0] * ROWS, "move": 0.0}))


def test_a_camp_beyond_its_places_is_refused_in_every_arm():
    ev = on_file()
    for arm in (OWN_NONE, OWN_FREE, CHOOSY_FREE, paid("16"), paid("2", "random birth"), choosy("4")):
        with pytest.raises(RuntimeError, match="a camp grew beyond its places"):
            rc.check_runs(changed(ev, arm, 2, **{"largest camp ever": 15.0}))


def test_rows_are_counted_from_the_first_while_they_are_whole():
    rows = np.ones((8, len(COLUMNS)))
    assert rc.filled_rows(rows) == (8, 0)
    for name in ("sorting", "gain", "mover_fuel"):                 # measures that may lack a value: still whole
        holed = rows.copy()
        holed[3, COLUMNS.index(name)] = NAN
        assert rc.filled_rows(holed) == (8, 0)
    died = rows.copy()
    died[5:] = NAN                                                 # the world stopped filling rows
    assert rc.filled_rows(died) == (5, 0)
    assert rc.filled_rows(np.full((8, len(COLUMNS)), NAN)) == (0, 0)
    assert set(rc.NEEDED) >= {"poor", "pick", "born_away", "moves"}
    for name in rc.NEEDED:
        holed = rows.copy()
        holed[5, COLUMNS.index(name)] = NAN                        # one needed value missing in row 6 of 8
        assert rc.filled_rows(holed) == (5, 3)                     # that row and the two after it still hold values
    last = died.copy()
    last[5, COLUMNS.index("r")] = 0.2                              # a row that is neither whole nor empty
    assert rc.filled_rows(last) == (5, 1)


def test_numbers_without_a_value_are_written_as_null_and_read_back(tmp_path, monkeypatch):
    messy = {"a": [NAN, 1.0, float("inf")], "b": {"c": NAN}, "d": "x"}
    assert rc.strict(messy) == {"a": [None, 1.0, None], "b": {"c": None}, "d": "x"}
    monkeypatch.setattr(rc, "DATA", tmp_path)
    row = {"fuel": NAN, "s": 1, "moves over time": [0.001, NAN]}
    (tmp_path / "evolve.jsonl").write_text(json.dumps(rc.strict(row), allow_nan=False) + "\n")
    (back,) = rc.rows_of("evolve")
    assert math.isnan(back["fuel"]) and back["s"] == 1
    assert back["moves over time"][0] == 0.001 and math.isnan(back["moves over time"][1])


@pytest.mark.parametrize("settings, verdict, prices", (
    ({}, "NOT PASSED", []),
    ({"rates": MOVING}, "PASSED", ["4", "8", "16"]),
    ({"rates": {paid("8"): (0.0004, 0.0005)}}, "PASSED", ["8"]),
    ({"rates": {paid("8"): (0.0004, 0.00049)}}, "NOT PASSED", []),
    ({"rates": MOVING, "low": {(paid("4"), 1.0): 3, (paid("8"), 0.0): 20}}, "PASSED", ["16"]),
    ({"rates": MOVING, "high": {(paid("8", "random fire"), 0.0): 20}}, "PASSED", ["4", "8", "16"]),
    ({"rates": MOVING, "low": {(OWN_NONE, 1.0): 3}}, "INVALID", None),
    ({"rates": MOVING, "fuel": {OWN_FREE: 0.30}}, "INVALID", None)))
def test_the_verdict_stage_on_made_up_runs(tmp_path, monkeypatch, settings, verdict, prices):
    """The whole verdict stage, from a file of made-up runs to the verdict on file."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rc.experiment_hash())
    monkeypatch.setattr(rc, "DATA", tmp_path)
    monkeypatch.setattr(rc, "REGISTERED", registered)
    ev = on_file(**settings)
    (tmp_path / "evolve.jsonl").write_text("".join(json.dumps(rc.strict(r), allow_nan=False) + "\n" for r in ev))
    (tmp_path / "evolve.json").write_text(json.dumps({"hash": rc.experiment_hash(), "cpu hours": 0.0}))
    rc.judge()
    result = json.loads((tmp_path / "judge.json").read_text())
    assert result["verdict"].startswith(verdict) and result["hunting range"] == 0
    assert result["prices"] == pytest.approx({"1": 0.15, "2": 0.3, "4": 0.6, "8": 1.2, "16": 2.4})
    if prices is not None:
        assert result["tests"][rc.TEST_T]["prices at which it holds"] == prices
        assert result["tests outside the verdict"]["1 a price brings helping back, whatever moving is left"]["holds"]


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Every stage on a tiny scale, in its own folder, with its own seeds and the present code as registered."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rc.experiment_hash())
    for name, value in (("DATA", tmp_path / "data"), ("REGISTERED", registered), ("SEEDS", 2), ("STEPS", 2000),
                        ("EVERY", 1000), ("NEED", 2), ("WORKERS", 2), ("BASE", 9_500_000)):
        monkeypatch.setattr(rc, name, value)
    return tmp_path / "data"


def test_dry_run_of_every_stage(tiny):
    """The numbers mean nothing. Checks the order of the stages, the files, the one-run rule and the runs on file."""
    with pytest.raises(RuntimeError, match="evolve must run before judge"):
        rc.judge()
    assert not tiny.exists() or not list(tiny.glob("*.started"))        # a stage refused for its order is not marked
    rc.evolve()
    with pytest.raises(RuntimeError, match="evolve was started before: one run only"):
        rc.evolve()
    ev = rc.rows_of("evolve")
    assert len(ev) == 27 * 2 * 2 and min(r["seed"] for r in ev) >= 9_500_000       # not the registered seeds
    assert all(not r["died out"] and r["rows"] == 2 and r["values after the last row"] == 0 for r in ev)
    assert all(len(r[key]) == 2 for r in ev for key in rc.SERIES + ("fuel over time",))
    still = [r for r in ev if r["arm"].endswith(rc.NONE)]
    assert len(still) == 3 * 2 * 2
    assert all(r["highest move"] == r["most moves"] == r["most turned away"] == r["most too poor"] == 0 for r in still)
    following = [r for r in ev if rc.settings_of(r["arm"])[4]]
    assert len(following) == 24 * 2 * 2 and all(r["highest move"] > 0 for r in following)
    assert all(r["highest pick"] > 0 for r in following if rc.CHOOSY in r["arm"])
    assert all(r["highest pick"] == 0 for r in ev if rc.CHOOSY not in r["arm"])
    assert all(r["most too poor"] == 0 for r in following if rc.settings_of(r["arm"])[2] == 0)
    assert all(r["largest camp ever"] <= 14 and r["born_away"] > 0 for r in ev)
    rc.check_runs(ev)
    rc.judge()
    result = json.loads((tiny / "judge.json").read_text())
    assert result["verdict"] in ("PASSED", "NOT PASSED") or result["verdict"].startswith("INVALID")
    assert result["hash"] == rc.experiment_hash() and set(result["table"]["measures, both starts"]) == set(rc.ARMS)
    assert list(result["tests outside the verdict"]) == [
        "1 a price brings helping back, whatever moving is left", "2 choosy followers",
        "3 following is kept at the price that brings helping back"]
    assert set(result["table"]["at each price"]) == set(rc.LABELS)
    assert sorted(p.name for p in tiny.glob("*.started")) == ["evolve.started", "judge.started"]
    before = (tiny / "judge.json").read_text()
    with pytest.raises(RuntimeError, match="judge was started before: one run only"):
        rc.judge()                                                 # the verdict cannot be made or written twice
    assert (tiny / "judge.json").read_text() == before


def test_a_stage_that_was_interrupted_cannot_start_again(tiny):
    tiny.mkdir()
    (tiny / "evolve.started").write_text("an earlier start")
    with pytest.raises(RuntimeError, match="evolve was started before"):
        rc.evolve()
    assert not (tiny / "evolve.jsonl").exists()


def test_a_stage_refuses_code_that_changed_after_an_earlier_stage(tiny):
    tiny.mkdir()
    (tiny / "evolve.json").write_text(json.dumps({"hash": "something else"}))
    with pytest.raises(RuntimeError, match="the code changed after evolve"):
        rc.start("judge")


def test_a_stage_refuses_code_that_is_not_the_registered_code(tiny, monkeypatch):
    rc.REGISTERED.write_text("0123456789abcdef")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rc.evolve()
    monkeypatch.setattr(rc, "REGISTERED", tiny / "no such file")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rc.evolve()
