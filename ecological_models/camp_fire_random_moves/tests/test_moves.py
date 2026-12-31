"""The checks, the comparisons, the rate that is tested, the registered tests, the verdict rule, the seeds, the
one-run rule and a dry run."""

import json
import math

import numpy as np
import pytest

from ecological_models.camp_fire_random_moves import run_moves as rm
from ecological_models.camp_fire_random_moves.world import COLUMNS
from ecological_models.camp_fire_screen.world import OWN, RANDOM_CAMP

NAN = float("nan")
ROWS = rm.STEPS // rm.EVERY
OWN_NONE, OWN_WARM, OWN_MIXED = (rm.arm_of("own", kind) for kind in (rm.NONE, rm.WARM, rm.MIXED))
FIRE_NONE, BIRTH_NONE = rm.arm_of("random fire", rm.NONE), rm.arm_of("random birth", rm.NONE)
REALISED = {label: 0.88 * chance for label, chance in zip(rm.LABELS, rm.CHANCES)}    # moves made, in the made-up rows


def rnd(label, world="own"):
    return rm.arm_of(world, rm.RANDOM + label)


FUEL = {OWN_NONE: 0.55, OWN_WARM: 0.01, OWN_MIXED: 0.3, **{rnd(label): 0.5 for label in rm.LABELS}}


def moves_of(arm, start, peak=0.001):
    """Made-up moves per predator-step in each row: none with no moves; to warmer camps 0.0004 from nobody helping,
    0.0005 from everybody helping with `peak` in the third row; steady elsewhere."""
    kind = arm.split(", ", 1)[1]
    if kind == rm.WARM:
        return [0.0004] * ROWS if start == 0.0 else [0.0005, 0.0005, peak] + [0.0005] * (ROWS - 3)
    return [0.0 if kind == rm.NONE else 0.0006 if kind == rm.MIXED else REALISED[kind[len(rm.RANDOM):]]] * ROWS


def one(arm, start, fuel, died=False, peak=0.001):
    moves, move = moves_of(arm, start, peak), 0.8 if rm.settings_of(arm)[4] else 0.0
    return {"arm": arm, "start": start, "died out": died, "fuel": fuel, "rows": ROWS, "values after the last row": 0,
            "highest move": move, "most moves": max(moves), "moves over time": moves,
            "fuel over time": [fuel] * ROWS, "move over time": [move] * ROWS,
            "most turned away": 0.0 if arm.endswith(rm.NONE) else 0.0001, "largest camp ever": 14.0, "turned away": 0.1,
            **{k: 1.0 for k in rm.ARM_FIELDS if k != "fuel"}}


def runs(fuel=None, low=None, high=None, died=None, values=None, peak=0.001, step=0.001):
    """Rows of every arm. `fuel`: fuel per arm (default: FUEL for the own arms, 0.05 for the controls). `low`:
    {(arm, start): n} runs of that arm fall to 0.1; `high`: the same, n runs at 0.3; `died`: n runs die out;
    `values`: {(arm, start): the fuel of each run}; `peak`: the highest rate of moves to warmer camps. Within an own
    arm the runs differ by `step`, so that a comparison has no ties."""
    level = {**{arm: 0.05 for arm in rm.ARMS}, **FUEL, **(fuel or {})}
    low, high, died, values = low or {}, high or {}, died or {}, values or {}
    ev = []
    for arm in rm.ARMS:
        for st in rm.STARTS:
            for s in range(rm.SEEDS):
                value = level[arm] + step * s if 0.2 < level[arm] < 0.6 else level[arm]
                if s < low.get((arm, st), 0):
                    value = 0.1
                if s < high.get((arm, st), 0):
                    value = 0.3
                if (arm, st) in values:
                    value = values[arm, st][s]
                ev.append(one(arm, st, value, died=s < died.get((arm, st), 0), peak=peak))
    return ev


def test_the_arms():
    assert len(rm.ARMS) == 23 == len(set(rm.ARMS)) and rm.LABELS == ("0.15", "0.3", "0.6", "1.2", "2.4", "4.8")
    assert rm.ARMS[:5] == ("own, no moves", "random fire, no moves", "random birth, no moves", "own, to warmer camps",
                           "own, leaves for warmth, lands at random")
    assert rm.ARMS[5:8] == ("own, random moves 0.15", "random fire, random moves 0.15",
                            "random birth, random moves 0.15")
    assert rm.ARMS[-1] == "random birth, random moves 4.8"


def test_the_settings_of_an_arm():
    assert rm.settings_of("own, no moves") == (OWN, OWN, 0.0, False, False)
    assert rm.settings_of("random fire, no moves") == (RANDOM_CAMP, OWN, 0.0, False, False)
    assert rm.settings_of("own, to warmer camps") == (OWN, OWN, 0.0, False, True)
    assert rm.settings_of("own, leaves for warmth, lands at random") == (OWN, OWN, 0.0, True, True)
    assert rm.settings_of("own, random moves 0.15") == (OWN, OWN, 0.00015, False, False)
    assert rm.settings_of("random birth, random moves 4.8") == (OWN, RANDOM_CAMP, 0.0048, False, False)
    assert [rm.settings_of(rnd(label))[2] for label in rm.LABELS] == list(rm.CHANCES)
    assert all(isinstance(rm.settings_of(arm)[2], float) for arm in rm.ARMS)


def test_checks_hold_at_the_bar_and_fail_one_run_below_it():
    kind = rm.RANDOM + "1.2"
    table = rm.table_of(runs(low={(rnd("1.2"), 0.0): 2}, high={(rnd("1.2", "random fire"), 1.0): 2}))
    assert table["checks"][kind]["holds"] and table["kept runs from 0 and 1"][kind] == [18, 20]
    low = rm.table_of(runs(low={(rnd("1.2"), 0.0): 3}))["checks"][kind]
    assert not low["holds"] and not low["checks"]["1 arises"] and low["checks"]["2 kept"]
    assert not low["own arm keeps helping"]
    high = rm.table_of(runs(high={(rnd("1.2", "random fire"), 1.0): 3}))["checks"][kind]
    assert not high["holds"] and not high["checks"]["3 lost, random fire"] and high["checks"]["4 lost, random birth"]
    assert high["own arm keeps helping"]


def test_each_kind_of_moving_has_its_own_checks():
    table = rm.table_of(runs(low={(OWN_NONE, 1.0): 3}, high={(rnd("0.3", "random birth"), 0.0): 3}))
    assert set(table["checks"]) == {rm.NONE, *(rm.RANDOM + label for label in rm.LABELS)}
    assert not table["checks"][rm.NONE]["checks"]["2 kept"] and table["checks"][rm.NONE]["checks"]["1 arises"]
    assert not table["checks"][rm.RANDOM + "0.3"]["checks"]["4 lost, random birth"]
    assert table["checks"][rm.RANDOM + "1.2"]["holds"] and table["checks"][rm.RANDOM + "0.15"]["holds"]
    assert table["kept runs from 0 and 1"][rm.WARM] == [0, 0] and table["kept runs from 0 and 1"][rm.MIXED] == [20, 20]
    assert table["lost runs from 0 and 1"][rm.WARM] == [20, 20] and table["lost runs from 0 and 1"][rm.MIXED] == [0, 0]
    assert table["lost runs from 0 and 1"][rm.NONE] == [0, 3]


def test_fuel_exactly_at_a_bar_counts_and_fuel_without_a_value_does_not():
    kind, own = rm.RANDOM + "0.6", rnd("0.6")
    at_bar = {own: rm.KEPT, rnd("0.6", "random fire"): rm.LOST, rnd("0.6", "random birth"): rm.LOST}
    checks = rm.table_of(runs(fuel=at_bar, step=0))["checks"][kind]
    assert checks["holds"] and checks["kept runs from 0 and 1"] == [rm.SEEDS, rm.SEEDS]
    over_bar = {**at_bar, own: rm.KEPT - 1e-9, rnd("0.6", "random fire"): rm.LOST + 1e-9}
    checks = rm.table_of(runs(fuel=over_bar, step=0))["checks"][kind]
    assert checks["kept runs from 0 and 1"] == [0, 0] and checks["lost runs from 0 and 1"]["random fire"] == [0, 0]
    table = rm.table_of(runs(fuel={own: NAN}))
    assert table["checks"][kind]["kept runs from 0 and 1"] == [0, 0]
    assert math.isnan(table["mean fuel"][own + ", from 0"])
    assert not table["against moves to warmer camps"][kind]["holds"]


def test_a_run_that_died_out_counts_for_no_check_and_no_mean():
    kind, own = rm.RANDOM + "2.4", rnd("2.4")
    values = {(own, 0.0): [0.9] * 3 + [0.5] * 17}
    table = rm.table_of(runs(values=values, died={(own, 0.0): 3}))
    assert table["checks"][kind]["kept runs from 0 and 1"] == [rm.SEEDS - 3, rm.SEEDS]
    assert not table["checks"][kind]["holds"]
    assert table["died out"][own + ", from 0"] == 3 and table["mean fuel"][own + ", from 0"] == pytest.approx(0.5)
    table = rm.table_of(runs(died={(rnd("2.4", "random birth"), 1.0): 3}))
    assert table["checks"][kind]["lost runs from 0 and 1"]["random birth"] == [rm.SEEDS, rm.SEEDS - 3]
    assert not table["checks"][kind]["checks"]["4 lost, random birth"]


def test_missing_runs_are_refused():
    with pytest.raises(RuntimeError, match="runs are missing"):
        rm.table_of(runs()[1:])


def test_a_comparison_needs_a_small_p_and_a_gap():
    table = rm.table_of(runs())                                    # no moves 0.55, random 0.5, mixed 0.3, warm 0.01
    warm = table["fuel lower with moves to warmer camps than with no moves"]
    assert warm["shown"] and warm["from 0"]["gap"] == pytest.approx(0.5495) and warm["from 0"]["p"] < 1e-6
    assert warm["from 0"]["runs"] == [rm.SEEDS, rm.SEEDS] and warm["from 0"]["mean low"] == pytest.approx(0.01)
    near = table["fuel lower than with no moves"][rm.RANDOM + "1.2"]   # every run lower, by 0.05 only
    assert near["from 1"]["p"] < 1e-6 and near["from 1"]["gap"] == pytest.approx(0.05) and not near["shown"]
    assert table["fuel lower than with no moves"][rm.MIXED]["shown"]
    same = rm.table_of(runs(fuel={rnd("1.2"): 0.55}))["fuel lower than with no moves"][rm.RANDOM + "1.2"]
    assert not same["shown"] and same["from 0"]["p"] == pytest.approx(0.5, abs=0.01)
    back = rm.table_of(runs(fuel={rnd("1.2"): 0.58}))["fuel lower than with no moves"][rm.RANDOM + "1.2"]
    assert not back["shown"] and back["from 0"]["p"] > 0.99


def test_a_comparison_is_judged_from_each_start():
    table = rm.table_of(runs(values={(rnd("1.2"), 1.0): [0.05] * rm.SEEDS}))
    against = table["against moves to warmer camps"][rm.RANDOM + "1.2"]
    assert not against["fuel higher than with moves to warmer camps"] and not against["holds"]
    compared = rm.from_each_start(rm.arms_of(runs(values={(rnd("1.2"), 1.0): [0.05] * rm.SEEDS})), OWN_WARM, rnd("1.2"))
    assert compared["from 0"]["shown"] and not compared["from 1"]["shown"] and not compared["shown"]
    assert compared["from 1"]["gap"] == pytest.approx(0.04)


def test_a_large_gap_with_a_p_that_is_not_small_is_not_shown():
    split = [0.0] * 10 + [0.9] * 10                                # mean 0.45: half the runs below the other arm
    compared = rm.from_each_start(rm.arms_of(runs(values={(rnd("1.2"), 0.0): split})), OWN_WARM, rnd("1.2"))
    assert compared["from 0"]["gap"] == pytest.approx(0.44) and compared["from 0"]["p"] > 0.4
    assert not compared["from 0"]["shown"] and compared["from 1"]["shown"] and not compared["shown"]


def test_the_comparison_matches_a_hand_count(monkeypatch):
    """Five against five without overlap, by hand: U = 0, mean 12.5, sd sqrt(25 * 11 / 12); correction 0.5."""
    monkeypatch.setattr(rm, "NEED", 5)
    a, b = [0.10, 0.11, 0.12, 0.13, 0.14], [0.30, 0.31, 0.32, 0.33, 0.34]
    z = (0 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)
    out = rm.lower([one(OWN_WARM, 0.0, v) for v in a], [one(OWN_NONE, 0.0, v) for v in b])
    assert out["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9)
    assert out["p"] == pytest.approx(0.0061, abs=1e-4) and out["shown"] and out["gap"] == pytest.approx(0.2)
    back = rm.lower([one(OWN_WARM, 0.0, v) for v in b], [one(OWN_NONE, 0.0, v) for v in a])
    z = (25 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)                # the other way round: U = 25
    assert back["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9) and not back["shown"]


def test_a_comparison_with_too_few_runs_is_not_made():
    still = [one(OWN_NONE, 0.0, 0.55) for _ in range(20)]
    out = rm.lower([one(OWN_WARM, 0.0, 0.01, died=s < 3) for s in range(20)], still)
    assert out["runs"] == [17, 20] and not out["shown"] and math.isnan(out["p"]) and math.isnan(out["gap"])
    out = rm.lower([one(OWN_WARM, 0.0, 0.01, died=s < 2) for s in range(20)], still)
    assert out["runs"] == [18, 20] and out["shown"]


def test_how_often_predators_moved():
    ev = runs(peak=0.0013)
    moving = rm.table_of(ev)["moving"]
    assert moving[rm.NONE] == {"mean": 0.0, "peak": 0.0}
    assert moving[rm.WARM]["peak"] == pytest.approx(0.0013)       # the third row from everybody helping
    assert moving[rm.WARM]["mean"] == pytest.approx((0.0004 * ROWS + 0.0005 * (ROWS - 1) + 0.0013) / (2 * ROWS))
    assert moving[rm.RANDOM + "0.6"]["mean"] == pytest.approx(0.88 * 0.0006) == moving[rm.RANDOM + "0.6"]["peak"]
    for r in ev:                                                   # one run alone far higher: the peak is a mean over
        if (r["arm"], r["start"]) == (OWN_WARM, 0.0):              # the runs of a start, not the highest single run
            r["moves over time"] = [0.01] + [0.0004] * (ROWS - 1)
            break
    assert rm.moving_of(rm.arms_of(ev), OWN_WARM)["peak"] == pytest.approx(0.0013)
    for r in ev:                                                   # a run that died out early has no later rows
        if (r["arm"], r["start"]) == (OWN_WARM, 1.0):
            r["moves over time"] = [0.0005, 0.0005] + [NAN] * (ROWS - 2)
            break
    assert rm.moving_of(rm.arms_of(ev), OWN_WARM)["peak"] == pytest.approx(0.0013)


def test_the_lowest_rate_that_is_high_enough():
    rates = {"0.15": 0.00013, "0.3": 0.00026, "0.6": 0.00053, "1.2": 0.00106, "2.4": 0.0021, "4.8": 0.0042}
    assert rm.first_at_least(rates, 0.00095) == "1.2" and rm.first_at_least(rates, 0.00106) == "1.2"
    assert rm.first_at_least(rates, 0.00107) == "2.4" and rm.first_at_least(rates, 0.0) == "0.15"
    assert rm.first_at_least(rates, 0.0043) is None and rm.first_at_least(rates, NAN) is None


@pytest.mark.parametrize("peak, label", ((0.001, "1.2"), (0.00105, "1.2"), (0.0011, "2.4"), (0.004, "4.8"),
                                         (0.0005, "0.6")))
def test_the_rate_that_is_tested_follows_the_moves_to_warmer_camps(peak, label):
    table = rm.table_of(runs(peak=peak))
    assert table["rate that matches the peak"] == label
    assert table["rate that matches the mean"] == "0.6"            # the mean is about 0.00046 whatever the peak
    assert table["rates of random moves"]["1.2"] == pytest.approx(0.88 * 0.0012)
    assert table["random moves at that rate, as a multiple of the peak"] == pytest.approx(REALISED[label] / peak)
    assert rm.tests_of(table)["the rate of random moves that is tested"] == label


def test_the_registered_tests_and_the_verdict():
    tests = rm.tests_of(rm.table_of(runs()))
    assert tests["reference"] == {"without moves helping arises and stays": True,
                                  "with moves to warmer camps helping is lost": True,
                                  "fuel lower with moves to warmer camps than with no moves": True, "holds": True}
    assert tests["the rate of random moves that is tested"] == "1.2"
    assert tests[rm.TEST_R] == {"helping arises and stays": True, "fuel higher than with moves to warmer camps": True,
                                "holds": True, "kept runs from 0 and 1": [20, 20]}
    assert rm.verdict_of(tests) == "PASSED"


UNEVEN = {(OWN_WARM, st): [0.9] * 2 + [0.15] * 18 for st in rm.STARTS}   # lost in 18 runs, yet a mean of 0.225


@pytest.mark.parametrize("settings, verdict, failing", (
    ({"low": {(rnd("1.2"), 0.0): 3}}, "NOT PASSED", "helping arises and stays"),
    ({"low": {(rnd("1.2"), 1.0): 5}}, "NOT PASSED", "helping arises and stays"),
    ({"fuel": {rnd("1.2"): 0.25}, "values": UNEVEN}, "NOT PASSED", "fuel higher than with moves to warmer camps"),
    ({"low": {(OWN_NONE, 0.0): 3}}, "INVALID: the reference", "without moves helping arises and stays"),
    ({"high": {(OWN_WARM, 1.0): 3}}, "INVALID: the reference", "with moves to warmer camps helping is lost"),
    ({"fuel": {OWN_WARM: 0.30, rnd("1.2"): 0.45}}, "INVALID: the reference",       # helping stays in all three arms
     "with moves to warmer camps helping is lost"),
    ({"values": {(OWN_WARM, st): [0.15] * 18 + [3.0] * 2 for st in rm.STARTS}, "fuel": {OWN_NONE: 0.4}},
     "INVALID: the reference", "fuel lower with moves to warmer camps than with no moves"),
    ({"peak": 0.005}, "INVALID: no rate", None),
    ({"peak": 0.005, "low": {(OWN_NONE, 0.0): 3}}, "INVALID: the reference", "without moves helping arises and stays")))
def test_what_fails_the_verdict(settings, verdict, failing):
    tests = rm.tests_of(rm.table_of(runs(**settings)))
    assert rm.verdict_of(tests).startswith(verdict)
    if verdict == "NOT PASSED":
        assert not tests[rm.TEST_R][failing] and not tests[rm.TEST_R]["holds"] and tests["reference"]["holds"]
        assert sum(not v for v in tests[rm.TEST_R].values()) == 2  # that part and the whole, no other
    elif failing:
        assert not tests["reference"][failing] and not tests["reference"]["holds"]
        assert sum(not v for v in tests["reference"].values()) == 2    # that part and the whole, no other
    else:
        assert tests["the rate of random moves that is tested"] is None and tests[rm.TEST_R] is None


def test_the_verdict_reads_only_its_own_parts():
    """Not the other rates, not the controls, not the arm that lands at random."""
    changed = runs(low={(rnd("0.15"), 0.0): 20, (rnd("2.4"), 1.0): 20, (rnd("4.8"), 0.0): 20, (OWN_MIXED, 0.0): 20},
                   high={(rnd("1.2", "random fire"), 0.0): 20, (FIRE_NONE, 1.0): 20, (BIRTH_NONE, 0.0): 20})
    table = rm.table_of(changed)
    assert not table["checks"][rm.RANDOM + "1.2"]["holds"] and not table["checks"][rm.NONE]["holds"]
    assert table["checks"][rm.NONE]["own arm keeps helping"]
    assert rm.verdict_of(rm.tests_of(table)) == rm.verdict_of(rm.tests_of(rm.table_of(runs()))) == "PASSED"


def test_the_tests_outside_the_verdict():
    seconds = rm.seconds_of(rm.table_of(runs()))
    often = seconds["random moves as often as moves to warmer camps on average"]
    assert often["rate"] == "0.6" and often["holds"] and often["kept runs from 0 and 1"] == [20, 20]
    assert seconds["leaving as for warmth, landing at random"]["holds"]
    assert seconds["random moves at the tested rate lower fuel against no moves"] == {"rate": "1.2", "shown": False}
    seconds = rm.seconds_of(rm.table_of(runs(fuel={rnd("0.6"): 0.05, OWN_MIXED: 0.05, rnd("1.2"): 0.4})))
    assert not seconds["random moves as often as moves to warmer camps on average"]["holds"]
    landing = seconds["leaving as for warmth, landing at random"]
    assert not landing["holds"] and not landing["helping arises and stays"]
    assert not landing["fuel higher than with moves to warmer camps"]
    assert seconds["random moves at the tested rate lower fuel against no moves"] == {"rate": "1.2", "shown": True}
    table = rm.table_of(runs(peak=0.005))                          # no rate is high enough for the peak:
    seconds = rm.seconds_of(table)                                 # that test is not made
    assert seconds["random moves at the tested rate lower fuel against no moves"] == {"rate": None, "shown": None}
    assert seconds["random moves as often as moves to warmer camps on average"]["rate"] == "0.6"
    assert math.isnan(table["random moves at that rate, as a multiple of the peak"])
    seconds = rm.seconds_of({**table, "rate that matches the mean": None})
    assert seconds["random moves as often as moves to warmer camps on average"] == {"rate": None, "holds": None}
    high = rm.seconds_of(rm.table_of(runs(fuel={OWN_MIXED: 0.26, OWN_WARM: 0.2})))   # kept, but not 0.10 above
    assert high["leaving as for warmth, landing at random"]["helping arises and stays"]
    assert not high["leaving as for warmth, landing at random"]["holds"]


def test_reported_measures():
    table = rm.table_of(runs())
    assert set(table["measures, both starts"]) == set(rm.ARMS)
    own = table["measures, both starts"][rnd("1.2")]
    assert own["fuel"] == pytest.approx(0.5 + 0.001 * 9.5) and own["turned away"] == pytest.approx(0.1)
    assert own["gain"] == 1.0 and own["mover_fuel"] == 1.0 and own["born_away"] == 1.0 and own["births"] == 1.0
    assert math.isnan(own["room"])                                 # r = r_c = 1 in these made-up rows
    assert math.isnan(rm.over(1.0, 0.0)) and math.isnan(rm.over(NAN, 2.0)) and rm.over(1.0, 2.0) == 0.5


def test_every_registered_run_has_its_own_seed():
    seeds = [rm.seed_of(*job) for job in rm.jobs_of()]
    assert len(seeds) == 23 * 2 * 20 == 920 and len(set(seeds)) == 920
    assert 4_700_000 <= min(seeds) and max(seeds) < 4_800_000


def test_cost_chances_and_bars_are_the_registered_ones():
    assert rm.COST == pytest.approx(1.8976, abs=1e-4) and rm.LOOK_RANGE == 3 and rm.HUNT == 0
    assert rm.CHANCES == (0.00015, 0.0003, 0.0006, 0.0012, 0.0024, 0.0048)
    assert (rm.SEEDS, rm.NEED, rm.KEPT, rm.LOST, rm.P_BAR, rm.GAP) == (20, 18, 0.25, 0.15, 0.01, 0.10)
    assert (rm.STEPS, rm.EVERY) == (200_000, 5_000)


def test_the_code_is_the_registered_code():
    assert rm.REGISTERED.read_text().strip() == rm.experiment_hash()


def on_file(**settings):
    """Made-up rows for every registered run, with the registered seeds."""
    ev, count = runs(**settings), {}
    for r in ev:
        key = (r["arm"], r["start"])
        r["s"] = count[key] = count.get(key, -1) + 1
        r["seed"] = rm.seed_of(r["arm"], r["start"], r["s"])
    return ev


def changed(ev, arm, s, **new):
    return [{**r, **new} if (r["arm"], r["s"]) == (arm, s) else r for r in ev]


def cut(ev, arm, s, rows):
    """The same runs, but one run of an arm (from each start) died out after `rows` rows: nothing after them."""
    out = []
    for r in ev:
        if (r["arm"], r["s"]) == (arm, s):
            series = {k: r[k][:rows] + [NAN] * (ROWS - rows)
                      for k in ("moves over time", "fuel over time", "move over time")}
            late = series["fuel over time"][ROWS // 2:rows]
            r = {**r, **series, "rows": rows, "died out": True, "fuel": sum(late) / len(late) if late else NAN,
                 "most moves": max(series["moves over time"][:rows], default=NAN),
                 "highest move": max(series["move over time"][:rows], default=NAN)}
            if not rows:
                r = {**r, "most turned away": NAN, "largest camp ever": NAN}
        out.append(r)
    return out


def test_the_runs_on_file_must_be_the_registered_ones():
    ev = on_file()
    rm.check_runs(ev)
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rm.check_runs(ev[1:] + ev[-1:])                            # the right number of runs, one of them twice
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rm.check_runs([{**ev[0], "seed": ev[0]["seed"] + 1}] + ev[1:])


def test_a_run_that_lasted_must_have_every_row():
    ev = on_file()
    refused = "rows and dying out do not agree in a run"
    with pytest.raises(RuntimeError, match=refused):
        rm.check_runs(changed(ev, rnd("1.2"), 3, rows=ROWS - 1))
    with pytest.raises(RuntimeError, match=refused):
        rm.check_runs(changed(ev, rnd("1.2"), 3, **{"died out": True}))            # every row, yet marked as died out
    with pytest.raises(RuntimeError, match=refused):
        rm.check_runs(changed(cut(ev, rnd("1.2"), 3, 12), rnd("1.2"), 3, **{"died out": False}))
    rm.check_runs(cut(ev, rnd("1.2"), 3, 12))                      # died out before the second half: no fuel
    rm.check_runs(cut(ev, OWN_WARM, 5, 30))
    rm.check_runs(cut(ev, OWN_MIXED, 5, ROWS - 1))
    with pytest.raises(RuntimeError, match="a run has values after a row without them"):
        rm.check_runs(changed(cut(ev, rnd("1.2"), 3, 12), rnd("1.2"), 3, **{"values after the last row": 2}))


def test_a_runs_summary_must_agree_with_its_rows_over_time():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"]) == (OWN_WARM, 5))
    late = [r["fuel"]] * (ROWS - 1) + [r["fuel"] + 0.2]            # the last row differs: the mean moves by 0.01
    for wrong in ({"fuel": NAN}, {"fuel": r["fuel"] + 0.0006}, {"fuel": r["fuel"] - 0.0006}, {"fuel over time": late},
                  {"highest move": r["highest move"] + 0.0006},
                  {"most moves": r["most moves"] * 1.001}, {"highest move": 0.5},
                  {"moves over time": r["moves over time"] + [0.0004]},            # one row too many
                  {"moves over time": r["moves over time"] + [0.0004], "rows": ROWS + 1},
                  {"moves over time": r["moves over time"][:-1]},
                  {"fuel over time": r["fuel over time"][:-1] + [NAN]},            # a row counted, without its fuel
                  {"move over time": [NAN] + r["move over time"][1:]}, {"rows": ROWS + 1}):
        with pytest.raises(RuntimeError, match="a run's summary does not agree with its rows over time"):
            rm.check_runs(changed(ev, OWN_WARM, 5, **wrong))
    gone = cut(ev, OWN_WARM, 5, 12)
    for wrong in ({"fuel": 0.01}, {"most moves": NAN}, {"moves over time": r["moves over time"]}):
        with pytest.raises(RuntimeError, match="a run's summary does not agree with its rows over time"):
            rm.check_runs(changed(gone, OWN_WARM, 5, **wrong))
    rm.check_runs(changed(ev, OWN_WARM, 5, fuel=r["fuel"] + 0.0005))               # written rounded: within 0.0005
    rm.check_runs(changed(ev, OWN_WARM, 5, **{"highest move": r["highest move"] - 0.0005}))
    assert rm.ROUNDING == pytest.approx(0.0005, rel=0.01) and rm.ROUNDING > 0.0005


def test_following_or_moves_where_the_arm_has_none_are_refused():
    ev = on_file()
    refused = "a run has following or moves that its arm does not allow"
    rm.check_runs(cut(ev, OWN_NONE, 3, 0))                         # no row at all
    rm.check_runs(cut(ev, OWN_NONE, 3, 7))
    following = {"highest move": 0.01, "move over time": [0.01] * ROWS}
    moving = {"most moves": 1e-6, "moves over time": [1e-6] * ROWS}
    small = {"move over time": [0.0] * (ROWS - 1) + [0.0004]}      # agrees with a highest `move` of 0 once rounded,
    for wrong in (following, moving, {"most turned away": 1e-6}, small):   # but every row on file must be 0
        with pytest.raises(RuntimeError, match=refused):
            rm.check_runs(changed(ev, OWN_NONE, 3, **wrong))
    with pytest.raises(RuntimeError, match=refused):               # no row, yet a number where none can be
        rm.check_runs(changed(cut(ev, OWN_NONE, 3, 0), OWN_NONE, 3, **{"most turned away": 0.0}))
    for wrong in (following, small):                               # random moves: no trait for following either
        with pytest.raises(RuntimeError, match=refused):
            rm.check_runs(changed(ev, rnd("0.6", "random fire"), 3, **wrong))
    rm.check_runs(changed(ev, rnd("0.6"), 3, **{"most moves": 0.002, "moves over time": [0.002] * ROWS,
                                                "most turned away": 0.001}))
    for arm in (OWN_WARM, OWN_MIXED):
        rm.check_runs(changed(ev, arm, 3, **{"highest move": 0.9, "move over time": [0.9] * ROWS, "most moves": 0.01,
                                             "moves over time": [0.01] * ROWS}))


def test_a_run_with_random_moves_must_have_moves():
    ev = on_file()
    with pytest.raises(RuntimeError, match="a run with random moves has no moves"):
        rm.check_runs(changed(ev, rnd("0.15", "random birth"), 4,
                              **{"most moves": 0.0, "moves over time": [0.0] * ROWS}))
    rm.check_runs(cut(ev, rnd("0.15", "random birth"), 4, 0))      # died out before its first row: none to check


def test_a_camp_beyond_its_places_is_refused_in_every_arm():
    ev = on_file()
    for arm in (OWN_NONE, OWN_WARM, OWN_MIXED, rnd("4.8"), rnd("0.3", "random birth")):
        with pytest.raises(RuntimeError, match="a camp grew beyond its places"):
            rm.check_runs(changed(ev, arm, 2, **{"largest camp ever": 15.0}))


def test_rows_are_counted_from_the_first_while_they_are_whole():
    rows = np.ones((8, len(COLUMNS)))
    assert rm.filled_rows(rows) == (8, 0)
    for name in ("sorting", "gain", "mover_fuel"):                 # measures that may lack a value: still whole
        holed = rows.copy()
        holed[3, COLUMNS.index(name)] = NAN
        assert rm.filled_rows(holed) == (8, 0)
    died = rows.copy()
    died[5:] = NAN                                                 # the world stopped filling rows
    assert rm.filled_rows(died) == (5, 0)
    assert rm.filled_rows(np.full((8, len(COLUMNS)), NAN)) == (0, 0)
    for name in rm.NEEDED:
        holed = rows.copy()
        holed[5, COLUMNS.index(name)] = NAN                        # one needed value missing in row 6 of 8
        assert rm.filled_rows(holed) == (5, 3)                     # that row and the two after it still hold values
    last = died.copy()
    last[5, COLUMNS.index("r")] = 0.2                              # a row that is neither whole nor empty
    assert rm.filled_rows(last) == (5, 1)


def test_numbers_without_a_value_are_written_as_null_and_read_back(tmp_path, monkeypatch):
    messy = {"a": [NAN, 1.0, float("inf")], "b": {"c": NAN}, "d": "x"}
    assert rm.strict(messy) == {"a": [None, 1.0, None], "b": {"c": None}, "d": "x"}
    monkeypatch.setattr(rm, "DATA", tmp_path)
    row = {"fuel": NAN, "s": 1, "moves over time": [0.001, NAN]}
    (tmp_path / "evolve.jsonl").write_text(json.dumps(rm.strict(row), allow_nan=False) + "\n")
    (back,) = rm.rows_of("evolve")
    assert math.isnan(back["fuel"]) and back["s"] == 1
    assert back["moves over time"][0] == 0.001 and math.isnan(back["moves over time"][1])


@pytest.mark.parametrize("settings, verdict", (
    ({}, "PASSED"),
    ({"low": {(rnd("1.2"), 1.0): 3}}, "NOT PASSED"),
    ({"fuel": {rnd("1.2"): 0.25}, "values": UNEVEN}, "NOT PASSED"),
    ({"fuel": {OWN_WARM: 0.30, rnd("1.2"): 0.45}}, "INVALID"),             # helping stays with moves to warmer camps
    ({"peak": 0.0011, "low": {(rnd("1.2"), 1.0): 20}}, "PASSED"),          # the tested rate is then 2.4
    ({"peak": 0.0011, "low": {(rnd("2.4"), 1.0): 3}}, "NOT PASSED"),
    ({"low": {(rnd("1.2", "random birth"), 1.0): 0}, "high": {(rnd("1.2", "random fire"), 0.0): 20}}, "PASSED"),
    ({"low": {(OWN_NONE, 1.0): 3}}, "INVALID"),
    ({"peak": 0.005}, "INVALID")))
def test_the_verdict_stage_on_made_up_runs(tmp_path, monkeypatch, settings, verdict):
    """The whole verdict stage, from a file of made-up runs to the verdict on file."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rm.experiment_hash())
    monkeypatch.setattr(rm, "DATA", tmp_path)
    monkeypatch.setattr(rm, "REGISTERED", registered)
    ev = on_file(**settings)
    (tmp_path / "evolve.jsonl").write_text("".join(json.dumps(rm.strict(r), allow_nan=False) + "\n" for r in ev))
    (tmp_path / "evolve.json").write_text(json.dumps({"hash": rm.experiment_hash(), "cpu hours": 0.0}))
    rm.judge()
    result = json.loads((tmp_path / "judge.json").read_text())
    assert result["verdict"].startswith(verdict)
    assert result["table"]["rate that matches the mean"] == "0.6" and result["hunting range"] == 0
    if verdict == "PASSED":
        assert result["tests"][rm.TEST_R]["holds"] and result["tests"]["reference"]["holds"]
        assert result["tests"]["the rate of random moves that is tested"] == ("2.4" if "peak" in settings else "1.2")


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Every stage on a tiny scale, in its own folder, with its own seeds and the present code as registered."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rm.experiment_hash())
    for name, value in (("DATA", tmp_path / "data"), ("REGISTERED", registered), ("SEEDS", 2), ("STEPS", 2000),
                        ("EVERY", 1000), ("NEED", 2), ("WORKERS", 2), ("BASE", 9_400_000)):
        monkeypatch.setattr(rm, name, value)
    return tmp_path / "data"


def test_dry_run_of_every_stage(tiny):
    """The numbers mean nothing. Checks the order of the stages, the files, the one-run rule and the runs on file."""
    with pytest.raises(RuntimeError, match="evolve must run before judge"):
        rm.judge()
    assert not tiny.exists() or not list(tiny.glob("*.started"))        # a stage refused for its order is not marked
    rm.evolve()
    with pytest.raises(RuntimeError, match="evolve was started before: one run only"):
        rm.evolve()
    ev = rm.rows_of("evolve")
    assert len(ev) == 23 * 2 * 2 and min(r["seed"] for r in ev) >= 9_400_000       # not the registered seeds
    assert all(not r["died out"] and r["rows"] == 2 and r["values after the last row"] == 0 for r in ev)
    assert all(len(r["fuel over time"]) == len(r["moves over time"]) == 2 for r in ev)
    still = [r for r in ev if r["arm"].endswith(rm.NONE)]
    assert len(still) == 3 * 2 * 2
    assert all(r["highest move"] == r["most moves"] == r["most turned away"] == 0 for r in still)
    assert all(math.isnan(r["gain"]) and math.isnan(r["mover_fuel"]) for r in still)
    wandering = [r for r in ev if rm.RANDOM in r["arm"]]
    assert len(wandering) == 18 * 2 * 2 and all(r["highest move"] == 0 and r["most moves"] > 0 for r in wandering)
    for label, chance in zip(rm.LABELS, rm.CHANCES):               # more tries, more moves; never more than the tries
        rate = np.mean([r["moves"] for r in wandering if r["arm"].endswith(rm.RANDOM + label)])
        assert 0.6 * chance < rate < 1.1 * chance
    following = [r for r in ev if rm.settings_of(r["arm"])[4]]
    assert len(following) == 2 * 2 * 2 and all(r["highest move"] > 0 for r in following)
    assert all(r["largest camp ever"] <= 14 and r["born_away"] > 0 for r in ev)
    rm.check_runs(ev)
    rm.judge()
    result = json.loads((tiny / "judge.json").read_text())
    assert result["verdict"] in ("PASSED", "NOT PASSED") or result["verdict"].startswith("INVALID")
    assert result["hash"] == rm.experiment_hash() and set(result["table"]["measures, both starts"]) == set(rm.ARMS)
    assert list(result["tests outside the verdict"]) == [
        "random moves as often as moves to warmer camps on average", "leaving as for warmth, landing at random",
        "random moves at the tested rate lower fuel against no moves"]
    assert sorted(p.name for p in tiny.glob("*.started")) == ["evolve.started", "judge.started"]
    before = (tiny / "judge.json").read_text()
    with pytest.raises(RuntimeError, match="judge was started before: one run only"):
        rm.judge()                                                 # the verdict cannot be made or written twice
    assert (tiny / "judge.json").read_text() == before


def test_a_stage_that_was_interrupted_cannot_start_again(tiny):
    tiny.mkdir()
    (tiny / "evolve.started").write_text("an earlier start")
    with pytest.raises(RuntimeError, match="evolve was started before"):
        rm.evolve()
    assert not (tiny / "evolve.jsonl").exists()


def test_a_stage_refuses_code_that_changed_after_an_earlier_stage(tiny):
    tiny.mkdir()
    (tiny / "evolve.json").write_text(json.dumps({"hash": "something else"}))
    with pytest.raises(RuntimeError, match="the code changed after evolve"):
        rm.start("judge")


def test_a_stage_refuses_code_that_is_not_the_registered_code(tiny, monkeypatch):
    rm.REGISTERED.write_text("0123456789abcdef")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rm.evolve()
    monkeypatch.setattr(rm, "REGISTERED", tiny / "no such file")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rm.evolve()
