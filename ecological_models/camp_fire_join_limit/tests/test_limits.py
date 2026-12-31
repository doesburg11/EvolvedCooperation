"""The checks, the comparisons, the registered tests, the verdict rule, the seeds, the one-run rule and a dry run."""

import json
import math

import numpy as np
import pytest

from ecological_models.camp_fire_join_limit import run_limits as rl
from ecological_models.camp_fire_join_limit.world import COLUMNS
from ecological_models.camp_fire_screen.world import OWN, PLACES, RANDOM_CAMP, SPACE

NAN = float("nan")
OWN_14, OWN_7, OWN_NONE, OWN_10 = (rl.arm_of("own", limit) for limit in (14, 7, "none", 10))
FIRE_7, BIRTH_7 = rl.arm_of("random fire", 7), rl.arm_of("random birth", 7)
LOCAL = {OWN_14: 0.3, OWN_7: 0.5, OWN_10: 0.42, OWN_NONE: 0.05, rl.STILL: 0.55}       # fuel in the made-up local rows
WIDE = {OWN_14: 0.48, OWN_7: 0.54, OWN_10: 0.52, OWN_NONE: 0.05, rl.STILL: 0.55}     # and at the reference range


def one(arm, start, fuel, died=False, hunt=1, kept_out=0.5):
    follows = arm != rl.STILL
    return {"hunt": hunt, "arm": arm, "start": start, "died out": died, "fuel": fuel, "rows": rl.STEPS // rl.EVERY,
            "highest move": 0.8 if follows else 0.0, "most moves": 0.001 if follows else 0.0,
            "most turned away": 0.002 if follows else 0.0, "values after the last row": 0, "turned away": 0.4,
            "largest camp ever": 30.0 if arm.endswith("limit none") else 14.0, "kept out": kept_out,
            **{k: 1.0 for k in rl.ARM_FIELDS if k != "fuel"}}


def runs(fuel=None, low=None, high=None, died=None, values=None, doors=None, step=0.001, hunt=1):
    """Rows of one range. `fuel`: fuel per arm (default: LOCAL for the own arms, 0.05 for the controls). `low`:
    {(arm, start): n} runs of that arm fall to 0.1; `high`: the same, n runs at 0.3; `died`: n runs die out;
    `values`: {(arm, start): the fuel of each run}; `doors`: the share kept out in the runs without following.
    Within an own arm the runs differ by `step`, so that a comparison has no ties."""
    level = {**{arm: 0.05 for arm in rl.ARMS}, **LOCAL, **(fuel or {})}
    low, high, died, values = low or {}, high or {}, died or {}, values or {}
    ev = []
    for arm in rl.ARMS:
        for st in rl.STARTS:
            for s in range(rl.SEEDS):
                value = level[arm] + step * s if 0.2 < level[arm] < 0.6 else level[arm]
                if s < low.get((arm, st), 0):
                    value = 0.1
                if s < high.get((arm, st), 0):
                    value = 0.3
                if (arm, st) in values:
                    value = values[arm, st][s]
                kept_out = (0.5 if doors is None else doors) + 0.001 * s
                ev.append(one(arm, st, value, died=s < died.get((arm, st), 0), hunt=hunt, kept_out=kept_out))
    return ev


def test_the_arms_are_three_worlds_at_four_limits_and_one_without_following():
    assert len(rl.ARMS) == 13 and rl.ARMS[-1] == rl.STILL and len(set(rl.ARMS)) == 13
    assert rl.ARMS[:3] == ("own, limit none", "random fire, limit none", "random birth, limit none")
    assert rl.ARMS[3:6] == ("own, limit 14", "random fire, limit 14", "random birth, limit 14")
    assert (rl.LIMITS, rl.USUAL, rl.TIGHT, rl.NONE) == (("none", 14, 10, 7), 14, 7, "none")


def test_the_settings_of_an_arm():
    assert rl.settings_of("own, limit none") == (OWN, OWN, SPACE, True)
    assert rl.settings_of("own, limit 14") == (OWN, OWN, PLACES, True)
    assert rl.settings_of("random fire, limit 10") == (RANDOM_CAMP, OWN, 10, True)
    assert rl.settings_of("random birth, limit 7") == (OWN, RANDOM_CAMP, 7, True)
    assert rl.settings_of(rl.STILL) == (OWN, OWN, PLACES, False)
    assert all(rl.settings_of(arm)[3] for arm in rl.ARMS[:-1])


def test_checks_hold_at_the_bar_and_fail_one_run_below_it():
    table = rl.table_of(1, runs(low={(OWN_7, 0.0): 2}, high={(FIRE_7, 1.0): 2}))
    assert table["checks"]["7"]["holds"]
    low = rl.table_of(1, runs(low={(OWN_7, 0.0): 3}))["checks"]["7"]
    assert not low["holds"] and not low["checks"]["1 arises"] and low["checks"]["2 kept"]
    assert not low["own arm keeps helping"]
    high = rl.table_of(1, runs(high={(FIRE_7, 1.0): 3}))["checks"]["7"]
    assert not high["holds"] and not high["checks"]["3 lost, random fire"] and high["checks"]["4 lost, random birth"]
    assert high["own arm keeps helping"]


def test_each_limit_has_its_own_checks():
    table = rl.table_of(1, runs(low={(OWN_14, 0.0): 3}, high={(rl.arm_of("random birth", 10), 0.0): 3}))
    assert table["checks"]["7"]["holds"] and not table["checks"]["14"]["holds"]
    assert not table["checks"]["14"]["checks"]["1 arises"] and table["checks"]["14"]["checks"]["2 kept"]
    assert not table["checks"]["10"]["checks"]["4 lost, random birth"] and table["checks"]["10"]["checks"]["1 arises"]
    assert not table["checks"]["none"]["own arm keeps helping"]        # fuel 0.05 without a limit
    assert set(table["checks"]) == {"none", "14", "10", "7"}


def test_fuel_exactly_at_a_bar_counts_and_fuel_without_a_value_does_not():
    at_bar = {OWN_7: rl.KEPT, FIRE_7: rl.LOST, BIRTH_7: rl.LOST}
    table = rl.table_of(1, runs(fuel=at_bar, step=0))              # every run exactly at its bar
    assert table["checks"]["7"]["holds"] and table["checks"]["7"]["kept runs from 0 and 1"] == [rl.SEEDS, rl.SEEDS]
    over_bar = {**at_bar, OWN_7: rl.KEPT - 1e-9, FIRE_7: rl.LOST + 1e-9}
    checks = rl.table_of(1, runs(fuel=over_bar, step=0))["checks"]["7"]
    assert checks["kept runs from 0 and 1"] == [0, 0] and checks["lost runs from 0 and 1"]["random fire"] == [0, 0]
    table = rl.table_of(1, runs(fuel={OWN_7: NAN}))
    assert table["checks"]["7"]["kept runs from 0 and 1"] == [0, 0]
    assert math.isnan(table["mean fuel"][OWN_7 + ", from 0"])
    assert not table["own world, fuel compared"]["14 below 7"]["shown"]


def test_a_run_that_died_out_counts_for_no_check():
    table = rl.table_of(1, runs(died={(OWN_7, 0.0): 3}))
    assert table["checks"]["7"]["kept runs from 0 and 1"] == [rl.SEEDS - 3, rl.SEEDS]
    assert not table["checks"]["7"]["holds"] and table["died out"][OWN_7 + ", from 0"] == 3
    table = rl.table_of(1, runs(died={(BIRTH_7, 1.0): 3}))         # a control run with low fuel that died out
    assert table["checks"]["7"]["lost runs from 0 and 1"]["random birth"] == [rl.SEEDS, rl.SEEDS - 3]
    assert not table["checks"]["7"]["checks"]["4 lost, random birth"]


def test_reported_means_leave_out_the_runs_that_died_out():
    values = {(OWN_7, 0.0): [0.9] * 2 + [0.5] * 18, (OWN_7, 1.0): [0.5] * 20}
    table = rl.table_of(1, runs(values=values, died={(OWN_7, 0.0): 2}))
    assert table["mean fuel"][OWN_7 + ", from 0"] == pytest.approx(0.5)
    assert table["measures, both starts"][OWN_7]["fuel"] == pytest.approx(0.5)
    assert table["measures, both starts"][OWN_7]["turned away"] == pytest.approx(0.4)


def test_missing_runs_are_refused():
    with pytest.raises(RuntimeError, match="runs are missing"):
        rl.table_of(1, runs()[1:])


def test_a_comparison_needs_a_small_p_and_a_gap():
    compared = rl.table_of(1, runs())["own world, fuel compared"]  # none 0.05, 14 0.3, 10 0.42, 7 0.5
    assert compared["14 below 7"]["shown"] and compared["none below 14"]["shown"] and compared["14 below 10"]["shown"]
    shown = compared["14 below 7"]["from 0"]
    assert shown["gap"] == pytest.approx(0.2) and shown["p"] < 1e-6 and shown["runs"] == [rl.SEEDS, rl.SEEDS]
    assert shown["mean low"] == pytest.approx(0.3095) and shown["mean high"] == pytest.approx(0.5095)
    near = rl.table_of(1, runs(fuel={OWN_7: 0.35}))["own world, fuel compared"]["14 below 7"]
    assert near["from 1"]["p"] < 1e-6 and not near["from 1"]["shown"] and not near["shown"]    # 0.05 higher only
    same = rl.table_of(1, runs(fuel={OWN_7: 0.3}))["own world, fuel compared"]["14 below 7"]
    assert not same["shown"] and same["from 0"]["p"] == pytest.approx(0.5, abs=0.01)
    back = rl.table_of(1, runs(fuel={OWN_7: 0.25, OWN_14: 0.5}))["own world, fuel compared"]["14 below 7"]
    assert not back["shown"] and back["from 0"]["p"] > 0.99                             # the other way round


def test_a_comparison_is_judged_from_each_start():
    table = rl.table_of(1, runs(high={(OWN_7, 1.0): rl.SEEDS}))    # from 1: limit 7 at 0.3, as limit 14
    compared = table["own world, fuel compared"]["14 below 7"]
    assert compared["from 0"]["shown"] and not compared["from 1"]["shown"] and not compared["shown"]


def test_a_large_gap_with_a_p_that_is_not_small_is_not_shown():
    split = [0.15] * 10 + [0.95] * 10                              # mean 0.55: half the runs below the other arm
    compared = rl.table_of(1, runs(values={(OWN_7, 0.0): split}))["own world, fuel compared"]["14 below 7"]
    assert compared["from 0"]["gap"] == pytest.approx(0.55 - 0.3095) and compared["from 0"]["p"] > 0.4
    assert not compared["from 0"]["shown"] and compared["from 1"]["shown"] and not compared["shown"]


def test_the_comparison_matches_a_hand_count(monkeypatch):
    """Five against five without overlap, by hand: U = 0, mean 12.5, sd sqrt(25 * 11 / 12); correction 0.5."""
    monkeypatch.setattr(rl, "NEED", 5)
    a, b = [0.10, 0.11, 0.12, 0.13, 0.14], [0.30, 0.31, 0.32, 0.33, 0.34]
    z = (0 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)
    out = rl.lower([one(OWN_14, 0.0, v) for v in a], [one(OWN_7, 0.0, v) for v in b])
    assert out["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9)
    assert out["p"] == pytest.approx(0.0061, abs=1e-4) and out["shown"] and out["gap"] == pytest.approx(0.2)
    back = rl.lower([one(OWN_14, 0.0, v) for v in b], [one(OWN_7, 0.0, v) for v in a])
    z = (25 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)                # the other way round: U = 25
    assert back["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9) and not back["shown"]
    other = rl.lower([one(OWN_14, 0.0, 0.4, kept_out=v) for v in a], [one(OWN_7, 0.0, 0.4, kept_out=v) for v in b],
                     "kept out")
    assert other["p"] == pytest.approx(out["p"]) and other["gap"] == pytest.approx(0.2)


def test_a_comparison_with_too_few_runs_is_not_made():
    out = rl.table_of(1, runs(died={(OWN_14, 0.0): 3}))["own world, fuel compared"]["14 below 7"]["from 0"]
    assert out["runs"] == [rl.SEEDS - 3, rl.SEEDS] and not out["shown"] and math.isnan(out["p"])
    assert math.isnan(out["gap"])
    out = rl.table_of(1, runs(died={(OWN_14, 0.0): 2}))["own world, fuel compared"]["14 below 7"]["from 0"]
    assert out["shown"]                                            # 18 runs left: the comparison is made


def tables(local=None, reference=None, zero=None):
    """The tables of the three ranges from made-up rows; `zero` (default: as `local`) is for range 0."""
    reference = {"fuel": WIDE, **(reference or {})}
    settings = {3: reference, 1: local or {}, 0: local or {} if zero is None else zero}
    return [rl.table_of(h, runs(hunt=h, **settings[h])) for h in rl.RANGES]


def test_the_registered_tests_and_the_verdict():
    tests = rl.tests_of(tables())
    assert tests["reference: the four checks hold at range 3, limit 14"]
    assert tests["W: at range 3 fuel is lower without a limit than with 14"]
    assert tests["L"]["range 1"] == {"the four checks hold at limit 7": True,
                                     "fuel higher at limit 7 than at 14": True, "holds": True}
    assert tests["L"]["range 0"]["holds"] and rl.verdict_of(tests) == "PASSED"


@pytest.mark.parametrize("local, reference, zero, verdict, failing", (
    ({"low": {(OWN_7, 0.0): 3}}, None, {}, "NOT PASSED", ("L", "range 1", "the four checks hold at limit 7")),
    ({}, None, {"high": {(FIRE_7, 0.0): 3}}, "NOT PASSED", ("L", "range 0", "the four checks hold at limit 7")),
    ({"fuel": {OWN_7: 0.35}}, None, {}, "NOT PASSED", ("L", "range 1", "fuel higher at limit 7 than at 14")),
    ({}, {"fuel": {**WIDE, OWN_NONE: 0.44}}, None, "NOT PASSED", ("W",)),
    ({}, {"low": {(OWN_14, 1.0): 3}}, None, "INVALID", ("reference",)),
    ({"low": {(OWN_7, 0.0): 3}}, {"high": {(rl.arm_of("random birth", 14), 0.0): 3}}, None, "INVALID",
     ("reference",))))
def test_what_fails_the_verdict(local, reference, zero, verdict, failing):
    tests = rl.tests_of(tables(local, reference, zero))
    assert rl.verdict_of(tests).startswith(verdict)
    if failing[0] == "L":
        assert not tests["L"][failing[1]][failing[2]] and not tests["L"][failing[1]]["holds"]
        other = "range 0" if failing[1] == "range 1" else "range 1"
        assert tests["L"][other]["holds"] and tests["W: at range 3 fuel is lower without a limit than with 14"]
    elif failing[0] == "W":
        assert not tests["W: at range 3 fuel is lower without a limit than with 14"]
        assert all(part["holds"] for part in tests["L"].values())
    else:
        assert not tests["reference: the four checks hold at range 3, limit 14"]


def test_the_verdict_reads_only_its_own_parts():
    """Not the checks at other limits or ranges, not the other comparisons, not the runs without following."""
    base = tables()
    changed = tables(local={"low": {(OWN_14, 0.0): 20, (OWN_10, 0.0): 20, (rl.STILL, 0.0): 20},
                            "high": {(rl.arm_of("random fire", "none"), 0.0): 20}},
                     reference={"low": {(OWN_7, 0.0): 20, (OWN_10, 1.0): 20}})
    assert not changed[1]["checks"]["14"]["holds"] and not changed[0]["checks"]["7"]["holds"]
    assert rl.verdict_of(rl.tests_of(base)) == rl.verdict_of(rl.tests_of(changed)) == "PASSED"


def test_kept_out_less_often_than_at_the_reference_range():
    per_range = {3: runs(hunt=3, doors=0.6), 1: runs(hunt=1, doors=0.55), 0: runs(hunt=0, doors=0.2)}
    doors = rl.doors_of(per_range)
    assert list(doors) == ["range 1 against range 3", "range 0 against range 3"]
    assert doors["range 0 against range 3"]["shown"] and not doors["range 1 against range 3"]["shown"]
    assert doors["range 0 against range 3"]["from 1"]["gap"] == pytest.approx(0.4)
    assert doors["range 1 against range 3"]["from 0"]["gap"] == pytest.approx(0.05)
    assert doors["range 1 against range 3"]["from 0"]["p"] < 1e-6      # every run lower, but by 0.05 only
    back = rl.doors_of({3: runs(hunt=3, doors=0.2), 1: runs(hunt=1, doors=0.6), 0: runs(hunt=0, doors=0.2)})
    assert not back["range 1 against range 3"]["shown"] and not back["range 0 against range 3"]["shown"]


def test_the_share_kept_out_is_read_from_the_runs_without_following_only():
    per_range = {h: runs(hunt=h, doors=0.6 if h == 3 else 0.2) for h in rl.RANGES}
    for h in rl.RANGES:
        for r in per_range[h]:
            if r["arm"] != rl.STILL:
                r["kept out"] = 0.9 if h != 3 else 0.0             # the other way round in every other arm
    assert all(d["shown"] for d in rl.doors_of(per_range).values())


def test_reported_measures():
    table = rl.table_of(1, runs())
    assert set(table["measures, both starts"]) == set(rl.ARMS)
    own = table["measures, both starts"][OWN_7]
    assert own["fuel"] == pytest.approx(0.5 + 0.001 * 9.5) and own["kept out"] == pytest.approx(0.5 + 0.001 * 9.5)
    assert math.isnan(own["room"])                                 # r = r_c = 1 in these made-up rows
    assert rl.over(9.0 * (0.38 - 0.02), 1 - 0.02) == pytest.approx(3.306, abs=1e-3)
    assert math.isnan(rl.over(1.0, 0.0)) and math.isnan(rl.over(NAN, 2.0)) and rl.over(1.0, 2.0) == 0.5


def test_every_registered_run_has_its_own_seed():
    seeds = [rl.seed_of(*job) for job in rl.jobs_of()]
    assert len(seeds) == 3 * 13 * 2 * 20 == 1560 and len(set(seeds)) == 1560
    assert 3_700_000 <= min(seeds) and max(seeds) < 3_800_000


def test_cost_ranges_and_bars_are_the_registered_ones():
    assert rl.COST == pytest.approx(1.8976, abs=1e-4) and rl.LOOK_RANGE == 3
    assert (rl.RANGES, rl.REFERENCE, rl.LOCAL) == ((3, 1, 0), 3, (1, 0))
    assert (rl.SEEDS, rl.NEED, rl.KEPT, rl.LOST, rl.P_BAR, rl.GAP) == (20, 18, 0.25, 0.15, 0.01, 0.10)
    assert (rl.STEPS, rl.EVERY) == (200_000, 5_000)
    assert rl.COMPARED == {"none below 14": ("none", 14), "14 below 10": (14, 10), "14 below 7": (14, 7)}


def test_the_code_is_the_registered_code():
    assert rl.REGISTERED.read_text().strip() == rl.experiment_hash()


def on_file(local=None, reference=None):
    """Made-up rows for every registered run, with the registered seeds."""
    ev = []
    for h in rl.RANGES:
        rows = runs(hunt=h, **({"fuel": WIDE, **(reference or {})} if h == rl.REFERENCE else local or {}))
        count = {}
        for r in rows:
            key = (r["arm"], r["start"])
            r["s"] = count[key] = count.get(key, -1) + 1
            r["seed"] = rl.seed_of(h, r["arm"], r["start"], r["s"])
        ev += rows
    return ev


def changed(ev, hunt, arm, s, **new):
    return [{**r, **new} if (r["hunt"], r["arm"], r["s"]) == (hunt, arm, s) else r for r in ev]


def test_the_runs_on_file_must_be_the_registered_ones():
    ev = on_file()
    rl.check_runs(ev)
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rl.check_runs(ev[1:] + ev[-1:])                            # the right number of runs, one of them twice
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rl.check_runs([{**ev[0], "seed": ev[0]["seed"] + 1}] + ev[1:])


def test_a_run_that_lasted_must_have_every_row_and_its_fuel():
    ev = on_file()
    with pytest.raises(RuntimeError, match="rows and dying out do not agree in a run"):
        rl.check_runs(changed(ev, 1, OWN_7, 3, rows=rl.STEPS // rl.EVERY - 1))
    rl.check_runs(changed(ev, 1, OWN_7, 3, rows=12, **{"died out": True}))
    with pytest.raises(RuntimeError, match="rows and dying out do not agree in a run"):
        rl.check_runs(changed(ev, 1, OWN_7, 3, **{"died out": True}))              # every row, yet marked as died out
    with pytest.raises(RuntimeError, match="a run has values after a row without them"):
        rl.check_runs(changed(ev, 1, OWN_7, 3, rows=12, **{"died out": True, "values after the last row": 2}))
    with pytest.raises(RuntimeError, match="a run that did not die out has no fuel"):
        rl.check_runs(changed(ev, 0, OWN_NONE, 5, fuel=NAN))
    rl.check_runs(changed(ev, 0, OWN_NONE, 5, fuel=NAN, rows=10, **{"died out": True}))


def test_rows_are_counted_from_the_first_while_they_are_whole():
    rows = np.ones((8, len(COLUMNS)))
    assert rl.filled_rows(rows) == (8, 0)
    rows[3, COLUMNS.index("sorting")] = NAN                        # a measure that may lack a value: still whole
    assert rl.filled_rows(rows) == (8, 0)
    died = rows.copy()
    died[5:] = NAN                                                 # the world stopped filling rows
    assert rl.filled_rows(died) == (5, 0)
    none = np.full((8, len(COLUMNS)), NAN)
    assert rl.filled_rows(none) == (0, 0)
    for name in rl.NEEDED:
        holed = rows.copy()
        holed[5, COLUMNS.index(name)] = NAN                        # one needed value missing in row 6 of 8
        assert rl.filled_rows(holed) == (5, 3)                     # that row and the two after it still hold values
    last = died.copy()
    last[5, COLUMNS.index("r")] = 0.2                              # a row that is neither whole nor empty
    assert rl.filled_rows(last) == (5, 1)


def test_a_run_without_following_in_which_predators_follow_or_move_is_refused():
    ev = on_file()
    gone = {"highest move": NAN, "most moves": NAN, "most turned away": NAN, "largest camp ever": NAN, "rows": 0,
            "died out": True}
    rl.check_runs(changed(ev, 1, rl.STILL, 3, **gone))             # no row at all
    rl.check_runs(changed(ev, 1, rl.STILL, 3, rows=7, **{"died out": True}))   # died out later: rows without moves
    for wrong in ({"highest move": 0.01}, {"most moves": 1e-6}, {"highest move": NAN}, {"most turned away": 1e-6},
                  {"rows": 7, "most moves": 0.3, "died out": True}, {**gone, "most moves": 0.0}):
        with pytest.raises(RuntimeError, match="predators follow in a run without following"):
            rl.check_runs(changed(ev, 1, rl.STILL, 3, **wrong))
    moving = {"highest move": 0.9, "most moves": 0.01, "most turned away": 0.02}
    rl.check_runs(changed(ev, 1, OWN_7, 3, **moving))                  # with following: fine


def test_a_camp_beyond_its_places_is_refused_where_joining_is_limited():
    ev = on_file()
    for arm in (OWN_14, OWN_7, rl.arm_of("random birth", 10), rl.STILL):
        with pytest.raises(RuntimeError, match="a camp grew beyond its places"):
            rl.check_runs(changed(ev, 0, arm, 2, **{"largest camp ever": 15.0}))
    rl.check_runs(changed(ev, 0, OWN_NONE, 2, **{"largest camp ever": 200.0}))     # no limit: camps may grow
    rl.check_runs(changed(ev, 0, OWN_7, 2, **{"largest camp ever": 14.0}))


def test_numbers_without_a_value_are_written_as_null_and_read_back(tmp_path, monkeypatch):
    messy = {"a": [NAN, 1.0, float("inf")], "b": {"c": NAN}, "d": "x"}
    assert rl.strict(messy) == {"a": [None, 1.0, None], "b": {"c": None}, "d": "x"}
    monkeypatch.setattr(rl, "DATA", tmp_path)
    (tmp_path / "evolve.jsonl").write_text(json.dumps(rl.strict({"fuel": NAN, "s": 1}), allow_nan=False) + "\n")
    (row,) = rl.rows_of("evolve")
    assert math.isnan(row["fuel"]) and row["s"] == 1


@pytest.mark.parametrize("local, reference, verdict", (
    ({}, {}, "PASSED"),
    ({"low": {(OWN_7, 1.0): 3}}, {}, "NOT PASSED"),
    ({"fuel": {OWN_7: 0.35}}, {}, "NOT PASSED"),
    ({}, {"fuel": {**WIDE, OWN_NONE: 0.44}}, "NOT PASSED"),
    ({}, {"low": {(OWN_7, 1.0): 20}}, "PASSED"),                   # limit 7 at range 3 is not part of the verdict
    ({}, {"high": {(rl.arm_of("random fire", 14), 1.0): 3}}, "INVALID")))
def test_the_verdict_stage_on_made_up_runs(tmp_path, monkeypatch, local, reference, verdict):
    """The whole verdict stage, from a file of made-up runs to the verdict on file."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rl.experiment_hash())
    monkeypatch.setattr(rl, "DATA", tmp_path)
    monkeypatch.setattr(rl, "REGISTERED", registered)
    ev = on_file(local, reference)
    (tmp_path / "evolve.jsonl").write_text("".join(json.dumps(rl.strict(r), allow_nan=False) + "\n" for r in ev))
    (tmp_path / "evolve.json").write_text(json.dumps({"hash": rl.experiment_hash(), "cpu hours": 0.0}))
    rl.judge()
    result = json.loads((tmp_path / "judge.json").read_text())
    assert result["verdict"].startswith(verdict)
    assert [t["hunting range"] for t in result["ranges"]] == [3, 1, 0]
    if verdict == "PASSED":
        assert result["tests"]["W: at range 3 fuel is lower without a limit than with 14"]
        assert all(part["holds"] for part in result["tests"]["L"].values())
        gap = result["ranges"][1]["own world, fuel compared"]["14 below 7"]["from 0"]["gap"]
        assert gap == pytest.approx(0.2)


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Every stage on a tiny scale, in its own folder, with its own seeds and the present code as registered."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rl.experiment_hash())
    for name, value in (("DATA", tmp_path / "data"), ("REGISTERED", registered), ("SEEDS", 2), ("STEPS", 2000),
                        ("EVERY", 1000), ("NEED", 2), ("WORKERS", 2), ("BASE", 9_300_000)):
        monkeypatch.setattr(rl, name, value)
    return tmp_path / "data"


def test_dry_run_of_every_stage(tiny):
    """The numbers mean nothing. Checks the order of the stages, the files, the one-run rule and the runs on file."""
    with pytest.raises(RuntimeError, match="evolve must run before judge"):
        rl.judge()
    assert not tiny.exists() or not list(tiny.glob("*.started"))        # a stage refused for its order is not marked
    rl.evolve()
    with pytest.raises(RuntimeError, match="evolve was started before: one run only"):
        rl.evolve()
    ev = rl.rows_of("evolve")
    assert len(ev) == 3 * 13 * 2 * 2 and min(r["seed"] for r in ev) >= 9_300_000   # not the registered seeds
    still = [r for r in ev if r["arm"] == rl.STILL]
    assert len(still) == 3 * 2 * 2 and all(r["highest move"] == 0 and r["most moves"] == 0 for r in still)
    assert all(r["most turned away"] == 0 and math.isnan(r["turned away"]) for r in still)
    assert all(not r["died out"] and r["values after the last row"] == 0 for r in ev)
    assert all(r["highest move"] > 0 for r in ev if r["arm"] != rl.STILL)         # following evolves there
    assert all(r["rows"] == 2 and len(r["fuel over time"]) == len(r["moves over time"]) == 2 for r in ev)
    assert all(r["largest camp ever"] <= 14 for r in ev if not r["arm"].endswith("limit none"))
    assert all(0 <= r["open_warmer"] <= r["warmer"] <= 1 for r in ev)
    assert all(r["closed"] == 0 and r["open_warmer"] == r["warmer"] for r in ev if r["arm"].endswith("limit none"))
    assert all(r["most turned away"] == 0 for r in ev if r["arm"].endswith("limit none"))
    rl.check_runs(ev)
    rl.judge()
    result = json.loads((tiny / "judge.json").read_text())
    assert result["verdict"] in ("PASSED", "NOT PASSED") or result["verdict"].startswith("INVALID")
    assert [t["hunting range"] for t in result["ranges"]] == [3, 1, 0] and result["hash"] == rl.experiment_hash()
    assert list(result["kept out less often than at the reference range, without following"]) == [
        "range 1 against range 3", "range 0 against range 3"]
    assert sorted(p.name for p in tiny.glob("*.started")) == ["evolve.started", "judge.started"]
    before = (tiny / "judge.json").read_text()
    with pytest.raises(RuntimeError, match="judge was started before: one run only"):
        rl.judge()                                                 # the verdict cannot be made or written twice
    assert (tiny / "judge.json").read_text() == before


def test_a_stage_that_was_interrupted_cannot_start_again(tiny):
    tiny.mkdir()
    (tiny / "evolve.started").write_text("an earlier start")
    with pytest.raises(RuntimeError, match="evolve was started before"):
        rl.evolve()
    assert not (tiny / "evolve.jsonl").exists()


def test_a_stage_refuses_code_that_changed_after_an_earlier_stage(tiny):
    tiny.mkdir()
    (tiny / "evolve.json").write_text(json.dumps({"hash": "something else"}))
    with pytest.raises(RuntimeError, match="the code changed after evolve"):
        rl.start("judge")


def test_a_stage_refuses_code_that_is_not_the_registered_code(tiny, monkeypatch):
    rl.REGISTERED.write_text("0123456789abcdef")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rl.evolve()
    monkeypatch.setattr(rl, "REGISTERED", tiny / "no such file")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rl.evolve()
