"""The checks, the two comparisons, the verdict rule, the seeds, the one-run rule and a dry run of every stage."""

import json
import math

import numpy as np
import pytest

from ecological_models.camp_fire_following_check import run_following as rf
from ecological_models.camp_fire_hunting_range.world import simulate
from ecological_models.camp_fire_screen.world import FIELDS, G0, OWN, PLACES

NAN = float("nan")
OWN_NO, FIRE_NO, BIRTH_NO = "own" + rf.NO, "random fire" + rf.NO, "random birth" + rf.NO


def evolved(arm, start, fuel, died=False, hunt=1):
    return {"hunt": hunt, "arm": arm, "start": start, "died out": died, "fuel": fuel, "rows": rf.STEPS // rf.EVERY,
            "highest move": 0.0 if arm.endswith(rf.NO) else 0.8, **{k: 1.0 for k in rf.ARM_FIELDS if k != "fuel"}}


def fixed(kind, hunt=1, died=False, end=0.2, r_c=0.02):
    return {"hunt": hunt, "kind": kind, "died out": died, "helpers at start": rf.HELPERS_AT_START[kind],
            "helpers at end": end, "rb": 0.02, "b": 0.06, "c": 0.006, "r": 0.38, "r_c": r_c, "camp_mates": 9.0,
            "predators": 1500.0 if kind == "all" else 1200.0, "highest move": 0.0,
            "rows": rf.FIXED_STEPS // rf.FIXED_EVERY}


def runs(fuel=None, low=None, high=None, died=None, values=None, step=0.001, hunt=1, **types):
    """Rows of one range. `fuel`: fuel per arm (default: own arms 0.5 without and 0.3 with following, controls 0.05).
    `low`: {(arm, start): n} runs of that arm fall to 0.1; `high`: the same, n runs at 0.3; `died`: n runs die out;
    `values`: {(arm, start): the fuel of each run}. Within an own arm the runs differ by `step`, so that the
    comparison has no ties."""
    level = {"own": 0.3, OWN_NO: 0.5, **{arm: 0.05 for arm in rf.ARMS if "own" not in arm}, **(fuel or {})}
    low, high, died, values = low or {}, high or {}, died or {}, values or {}
    ev = []
    for arm in rf.ARMS:
        for st in rf.STARTS:
            for s in range(rf.SEEDS):
                value = level[arm] + step * s if 0.2 < level[arm] < 0.6 else level[arm]
                if s < low.get((arm, st), 0):
                    value = 0.1
                if s < high.get((arm, st), 0):
                    value = 0.3
                if (arm, st) in values:
                    value = values[arm, st][s]
                ev.append(evolved(arm, st, value, died=s < died.get((arm, st), 0), hunt=hunt))
    return ev, [fixed(kind, hunt=hunt, **types) for kind in rf.KINDS for _ in range(rf.FIXED_SEEDS)]


def test_the_arms_are_three_worlds_each_with_and_without_following():
    assert rf.ARMS == ("own", "random fire", "random birth", OWN_NO, FIRE_NO, BIRTH_NO)
    assert [arm.removesuffix(rf.NO) for arm in rf.ARMS] == 2 * list(rf.WORLDS)


def test_checks_without_following_hold_at_the_bar_and_fail_one_run_below_it():
    table = rf.table_of(1, *runs(low={(OWN_NO, 0.0): 2}, high={(FIRE_NO, 1.0): 2}))
    assert table["without following"]["holds"]
    low = rf.table_of(1, *runs(low={(OWN_NO, 0.0): 3}))["without following"]
    assert not low["holds"] and not low["checks"]["1 arises"] and low["checks"]["2 kept"]
    assert not low["own arm keeps helping"]
    high = rf.table_of(1, *runs(high={(FIRE_NO, 1.0): 3}))["without following"]
    assert not high["holds"] and not high["checks"]["3 lost, random fire"] and high["checks"]["4 lost, random birth"]
    assert high["own arm keeps helping"]


def test_the_two_sets_of_checks_use_their_own_arms():
    table = rf.table_of(1, *runs(low={("own", 0.0): 3}, high={("random birth", 0.0): 3}))
    assert table["without following"]["holds"] and not table["with following"]["holds"]
    assert not table["with following"]["checks"]["1 arises"]
    assert not table["with following"]["checks"]["4 lost, random birth"]
    assert table["with following"]["checks"]["3 lost, random fire"]
    table = rf.table_of(1, *runs(high={(BIRTH_NO, 1.0): 3}))
    assert table["with following"]["holds"] and not table["without following"]["holds"]


def test_fuel_exactly_at_a_bar_counts_and_fuel_without_a_value_does_not():
    at_bar = {OWN_NO: rf.KEPT, FIRE_NO: rf.LOST, BIRTH_NO: rf.LOST, "own": rf.KEPT, "random fire": rf.LOST,
              "random birth": rf.LOST}
    table = rf.table_of(1, *runs(fuel=at_bar, step=0))             # every run exactly at its bar
    assert table["without following"]["holds"] and table["with following"]["holds"]
    assert table["without following"]["kept runs from 0 and 1"] == [rf.SEEDS, rf.SEEDS]
    over_bar = {**at_bar, OWN_NO: rf.KEPT - 1e-9, FIRE_NO: rf.LOST + 1e-9}
    table = rf.table_of(1, *runs(fuel=over_bar, step=0))["without following"]
    assert table["kept runs from 0 and 1"] == [0, 0] and table["lost runs from 0 and 1"]["random fire"] == [0, 0]
    table = rf.table_of(1, *runs(fuel={OWN_NO: NAN, FIRE_NO: NAN}))
    assert table["without following"]["kept runs from 0 and 1"] == [0, 0]
    assert table["without following"]["lost runs from 0 and 1"]["random fire"] == [0, 0]
    assert math.isnan(table["mean fuel"][OWN_NO + ", from 0"])
    assert not table["following lowers fuel"]                      # no run without following has a value


def test_a_run_that_died_out_counts_for_no_check():
    table = rf.table_of(1, *runs(died={(OWN_NO, 0.0): 3}))
    assert table["without following"]["kept runs from 0 and 1"] == [rf.SEEDS - 3, rf.SEEDS]
    assert not table["without following"]["holds"] and table["died out"][OWN_NO + ", from 0"] == 3
    table = rf.table_of(1, *runs(died={(BIRTH_NO, 1.0): 3}))       # a control run with low fuel that died out
    assert table["without following"]["lost runs from 0 and 1"]["random birth"] == [rf.SEEDS, rf.SEEDS - 3]
    assert not table["without following"]["checks"]["4 lost, random birth"]


def test_missing_runs_are_refused():
    ev, fx = runs()
    with pytest.raises(RuntimeError, match="runs are missing"):
        rf.table_of(1, ev[1:], fx)


def test_fuel_lower_with_following_needs_a_small_p_and_a_gap():
    table = rf.table_of(1, *runs())                                # 0.3 against 0.5 from each start
    assert table["following lowers fuel"]
    shown = table["fuel lower with following"]["from 0"]
    assert shown["drop"] == pytest.approx(0.2) and shown["p"] < 1e-6 and shown["runs"] == [rf.SEEDS, rf.SEEDS]
    near = rf.table_of(1, *runs(fuel={"own": 0.45}))               # every run lower, but by 0.05 only
    assert near["fuel lower with following"]["from 1"]["p"] < 1e-6 and not near["following lowers fuel"]
    assert not rf.table_of(1, *runs(fuel={"own": 0.5}))["following lowers fuel"]      # the same values: p is 0.5
    assert not rf.table_of(1, *runs(fuel={"own": 0.55, OWN_NO: 0.3}))["following lowers fuel"]    # the other way


def test_fuel_lower_with_following_is_judged_from_each_start():
    table = rf.table_of(1, *runs(high={(OWN_NO, 1.0): rf.SEEDS}, fuel={"own": 0.3}))  # from 1: both arms near 0.3
    assert table["fuel lower with following"]["from 0"]["shown"]
    assert not table["fuel lower with following"]["from 1"]["shown"] and not table["following lowers fuel"]


def test_a_large_drop_with_a_p_that_is_not_small_is_not_shown():
    split = [0.05] * 10 + [0.75] * 10                              # mean 0.40: half the runs above the other arm
    table = rf.table_of(1, *runs(values={("own", 0.0): split}))
    out = table["fuel lower with following"]["from 0"]
    assert out["drop"] == pytest.approx(0.5095 - 0.40) and out["drop"] >= rf.GAP and out["p"] > 0.4
    assert not out["shown"] and table["fuel lower with following"]["from 1"]["shown"]
    assert not table["following lowers fuel"]


def test_the_comparison_matches_a_hand_count(monkeypatch):
    """Five against five without overlap, by hand: U = 0, mean 12.5, sd sqrt(25 * 11 / 12); correction 0.5."""
    monkeypatch.setattr(rf, "NEED", 5)
    a, b = [0.10, 0.11, 0.12, 0.13, 0.14], [0.30, 0.31, 0.32, 0.33, 0.34]
    z = (0 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)
    by_hand = 0.5 * math.erfc(-z / math.sqrt(2))
    out = rf.lower([evolved("own", 0.0, v) for v in a], [evolved(OWN_NO, 0.0, v) for v in b])
    assert out["p"] == pytest.approx(by_hand, rel=1e-9) and out["p"] == pytest.approx(0.0061, abs=1e-4)
    assert out["shown"] and out["drop"] == pytest.approx(0.2)
    back = rf.lower([evolved("own", 0.0, v) for v in b], [evolved(OWN_NO, 0.0, v) for v in a])
    z = (25 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)                # the other way round: U = 25
    assert back["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9) and back["p"] > 0.99
    assert not back["shown"] and back["drop"] == pytest.approx(-0.2)


def test_a_comparison_with_too_few_runs_is_not_made():
    table = rf.table_of(1, *runs(died={("own", 0.0): 3}))
    out = table["fuel lower with following"]["from 0"]
    assert out["runs"] == [rf.SEEDS - 3, rf.SEEDS] and not out["shown"] and math.isnan(out["p"])
    assert math.isnan(out["drop"]) and not table["following lowers fuel"]
    table = rf.table_of(1, *runs(died={("own", 0.0): 2}))          # 18 runs left: the comparison is made
    assert table["fuel lower with following"]["from 0"]["shown"]


def own_arms(following, without, spread=0.02):
    def cell(level):
        return [evolved("own", 0.0, level + spread * (s % 5 - 2)) for s in range(2 * rf.SEEDS)]
    return cell(following), cell(without)


def test_following_lowers_fuel_more_than_at_the_reference_range():
    out = rf.more_than(own_arms(0.30, 0.55), own_arms(0.47, 0.55))
    assert out["extra drop"] == pytest.approx(0.17) and out["shown"] and out["runs"] == [40, 40, 40, 40]
    sd = float(np.std([0.02 * (s % 5 - 2) for s in range(40)], ddof=1))
    assert out["standard error"] == pytest.approx(math.sqrt(4 * sd ** 2 / 40))
    assert out["p"] == pytest.approx(0.5 * math.erfc(0.17 / out["standard error"] / math.sqrt(2)), rel=1e-6, abs=0)
    assert not rf.more_than(own_arms(0.42, 0.55), own_arms(0.47, 0.55))["shown"]      # 0.05 more: under the gap
    assert not rf.more_than(own_arms(0.47, 0.55), own_arms(0.30, 0.55))["shown"]      # the other way
    wide = rf.more_than(own_arms(0.30, 0.55, spread=0.3), own_arms(0.47, 0.55, spread=0.3))
    assert wide["extra drop"] == pytest.approx(0.17) and wide["p"] > rf.P_BAR and not wide["shown"]


def test_the_extra_drop_with_four_different_arms_matches_a_hand_count():
    """Unequal means, spreads and numbers of runs: a wrong order of the arms or a wrong weight would show."""
    def cell(level, spread, n):
        return [evolved("own", 0.0, level + spread * (s % 4 - 1.5)) for s in range(n)]
    arms = {"local, following": cell(0.20, 0.08, 40), "local, without": cell(0.52, 0.01, 38),
            "reference, following": cell(0.47, 0.02, 37), "reference, without": cell(0.56, 0.005, 36)}
    out = rf.more_than((arms["local, following"], arms["local, without"]),
                       (arms["reference, following"], arms["reference, without"]))
    mean = {k: np.mean([r["fuel"] for r in v]) for k, v in arms.items()}
    error = math.sqrt(sum(np.var([r["fuel"] for r in v], ddof=1) / len(v) for v in arms.values()))
    extra = (mean["local, without"] - mean["local, following"]) - (
        mean["reference, without"] - mean["reference, following"])
    assert out["runs"] == [40, 38, 37, 36] and extra == pytest.approx(0.23, abs=0.01)
    assert out["extra drop"] == pytest.approx(extra) and out["standard error"] == pytest.approx(error)
    assert out["p"] == pytest.approx(0.5 * math.erfc(extra / error / math.sqrt(2)), rel=1e-6, abs=0) and out["shown"]


def test_the_extra_drop_is_not_judged_with_too_few_runs_or_without_spread():
    few = own_arms(0.30, 0.55)
    out = rf.more_than((few[0][:2 * rf.NEED - 1], few[1]), own_arms(0.47, 0.55))
    assert not out["shown"] and math.isnan(out["extra drop"])
    flat = rf.more_than(own_arms(0.30, 0.55, spread=0), own_arms(0.47, 0.55, spread=0))
    assert not flat["shown"] and math.isnan(flat["p"]) and flat["extra drop"] == pytest.approx(0.17)


def test_reported_measures():
    table = rf.table_of(1, *runs())
    reported = table["reported"]
    assert reported["room when rare"] == pytest.approx(9.0 * 0.36 / 0.98)
    assert reported["r x b over c when rare"] == pytest.approx((0.02 - 0.02 * 0.06) / (0.006 * 0.98))
    assert reported["predators, all help / none"] == pytest.approx(1.25) and reported["dilemma"]
    assert reported["r x b over c at least 1.5"]
    assert rf.room(9.15, 0.38, 0.015) == pytest.approx(3.39, abs=0.01) and rf.room(9.0, 0.38, 0.38) == 0
    assert set(table["evolved, both starts"]) == set(rf.ARMS)
    assert table["evolved, both starts"]["own"]["fuel"] == pytest.approx(0.3 + 0.001 * 9.5)
    assert math.isnan(table["evolved, both starts"]["own"]["room"])        # r = r_c = 1 in these made-up rows


def test_a_reported_measure_without_a_value_does_not_stop_the_checks():
    table = rf.table_of(1, *runs(r_c=1.0))                         # 1 - r_c = 0: the room and the ratio have no value
    assert table["without following"]["holds"] and math.isnan(table["reported"]["room when rare"])
    assert math.isnan(table["reported"]["r x b over c when rare"])
    assert not table["reported"]["r x b over c at least 1.5"]
    assert math.isnan(rf.over(1.0, 0.0)) and math.isnan(rf.over(NAN, 2.0)) and rf.over(1.0, 2.0) == 0.5


def test_the_reported_marks_need_every_run_with_one_fixed_type_to_last():
    ev, fx = runs()
    fx[0]["died out"] = True                                       # one run with nobody helping
    reported = rf.table_of(1, ev, fx)["reported"]
    assert not reported["dilemma"] and not reported["r x b over c at least 1.5"]
    assert reported["r x b over c when rare"] > rf.RATIO


def test_verdict_rule():
    def tables(reference, *local):
        rows = [{"hunting range": 3, "with following": {"holds": reference}}]
        return rows + [{"hunting range": h, "with following": {"holds": False}, "without following": {"holds": a},
                        "following lowers fuel": b} for h, (a, b) in zip(rf.LOCAL, local)]
    assert (rf.RANGES, rf.REFERENCE, rf.LOCAL) == ((3, 1, 0), 3, (1, 0))
    assert rf.verdict_of(tables(True, (True, True), (True, True))) == "PASSED"
    assert rf.verdict_of(tables(True, (False, True), (True, True))) == "NOT PASSED"
    assert rf.verdict_of(tables(True, (True, True), (True, False))) == "NOT PASSED"
    assert rf.verdict_of(tables(True, (True, False), (False, True))) == "NOT PASSED"
    assert rf.verdict_of(tables(False, (True, True), (True, True))).startswith("INVALID")
    assert rf.verdict_of(tables(False, (False, True), (True, False))).startswith("INVALID")    # the reference first


def test_the_verdict_does_not_read_the_checks_with_following_at_the_local_ranges():
    def verdict(local_with_following):
        return rf.verdict_of([{"hunting range": 3, "with following": {"holds": True}}] + [
            {"hunting range": h, "with following": {"holds": local_with_following},
             "without following": {"holds": True}, "following lowers fuel": True} for h in rf.LOCAL])
    assert verdict(True) == verdict(False) == "PASSED"


def test_every_registered_run_has_its_own_seed():
    ev = [rf.seed_of_evolved(*job) for job in rf.evolved_jobs()]
    fx = [rf.seed_of_fixed(*job) for job in rf.fixed_jobs()]
    assert (len(ev), len(fx)) == (720, 90) and len(set(ev + fx)) == 810
    assert 2_700_000 <= min(ev) and max(ev) < 2_800_000 <= min(fx) and max(fx) < 2_900_000


def test_cost_ranges_and_bars_are_the_registered_ones():
    assert rf.COST == pytest.approx(1.8976, abs=1e-4) and rf.LOOK_RANGE == 3
    assert (rf.SEEDS, rf.NEED, rf.KEPT, rf.LOST, rf.P_BAR, rf.GAP) == (20, 18, 0.25, 0.15, 0.01, 0.10)
    assert (rf.STEPS, rf.EVERY) == (200_000, 5_000)
    assert (rf.FIXED_STEPS, rf.FIXED_EVERY, rf.FIXED_SEEDS, rf.FIXED_NEED) == (20_000, 1_000, 10, 9)


def test_the_code_is_the_registered_code():
    assert rf.REGISTERED.read_text().strip() == rf.experiment_hash()


def test_nobody_follows_in_a_run_without_following_and_some_do_with():
    def moves(follow):
        rows = simulate(21, rf.COST * G0, 1, rf.LOOK_RANGE, PLACES, OWN, OWN, 1.0, False, True, follow, 6000, 1000)
        return rows[:, FIELDS.index("move")]
    assert (moves(False) == 0).all() and moves(True).max() > 0


def numbered(rows, key):
    """The rows with a run number `s` that counts from 0 within the rows that share a key."""
    count = {}
    for r in rows:
        r["s"] = count[key(r)] = count.get(key(r), -1) + 1
    return rows


def on_file(local=None, reference=None):
    """Made-up rows for every registered run, with the registered seeds. `local` and `reference` go to runs()."""
    ev, fx = [], []
    for h in rf.RANGES:
        e, f = runs(hunt=h, **(reference if h == rf.REFERENCE else local) or {})
        ev += e
        fx += f
    ev = numbered(ev, lambda r: (r["hunt"], r["arm"], r["start"]))
    fx = numbered(fx, lambda r: (r["hunt"], r["kind"]))
    return ([{**r, "seed": rf.seed_of_evolved(r["hunt"], r["arm"], r["start"], r["s"])} for r in ev],
            [{**r, "seed": rf.seed_of_fixed(r["hunt"], r["kind"], r["s"])} for r in fx])


def test_a_run_without_following_in_which_predators_follow_is_refused():
    ev, fx = on_file()
    rf.check_runs(ev, fx)

    def change(arm, s, **new):
        return [{**r, **new} if (r["hunt"], r["arm"], r["s"]) == (1, arm, s) else r for r in ev]
    rf.check_runs(change(OWN_NO, 3, **{"highest move": NAN, "rows": 0, "died out": True}), fx)   # no row at all
    rf.check_runs(change(OWN_NO, 3, rows=7, **{"died out": True}), fx)     # died out later: its rows show no following
    rf.check_runs(change("own", 3, **{"highest move": 0.9}), fx)           # with following: fine
    for wrong in (change(BIRTH_NO, 7, **{"highest move": 0.01}),           # following
                  change(OWN_NO, 3, **{"highest move": NAN}),              # rows, but no value
                  change(OWN_NO, 3, rows=7, **{"highest move": 0.3, "died out": True}),   # followed, then died out
                  change(FIRE_NO, 0, rows=0, **{"died out": True})):       # no row, yet a value
        with pytest.raises(RuntimeError, match="predators follow in a run without following"):
            rf.check_runs(wrong, fx)
    with pytest.raises(RuntimeError, match="predators follow in a run without following"):
        rf.check_runs(ev, [{**fx[0], "highest move": 0.2}] + fx[1:])       # a run with fixed types


def test_a_run_that_lasted_must_have_every_row():
    ev, fx = on_file()
    with pytest.raises(RuntimeError, match="a run that did not die out lacks rows"):
        rf.check_runs([{**ev[0], "rows": rf.STEPS // rf.EVERY - 1}] + ev[1:], fx)
    with pytest.raises(RuntimeError, match="a run that did not die out lacks rows"):
        rf.check_runs(ev, [{**fx[0], "rows": 3}] + fx[1:])
    rf.check_runs([{**ev[0], "rows": 12, "died out": True}] + ev[1:], [{**fx[0], "rows": 3, "died out": True}] + fx[1:])


def test_rows_with_a_value_are_counted_and_a_row_without_one_is_not_read_as_zero():
    rows = np.full((4, 14), NAN)
    assert rf.moves_of(rows) == {"rows": 0, "highest move": pytest.approx(NAN, nan_ok=True)}
    rows[:2, 2] = (0.0, 0.2)
    assert rf.moves_of(rows) == {"rows": 2, "highest move": 0.2}
    rows[:, 2] = 0.0
    assert rf.moves_of(rows) == {"rows": 4, "highest move": 0.0}


def test_a_run_that_lasted_must_have_its_fuel():
    ev, fx = on_file()
    with pytest.raises(RuntimeError, match="a run that did not die out has no fuel"):
        rf.check_runs([{**ev[0], "fuel": NAN}] + ev[1:], fx)
    rf.check_runs([{**ev[0], "fuel": NAN, "died out": True}] + ev[1:], fx)


def test_numbers_without_a_value_are_written_as_null_and_read_back(tmp_path, monkeypatch):
    messy = {"a": [NAN, 1.0, float("inf")], "b": {"c": NAN}, "d": "x"}
    assert rf.strict(messy) == {"a": [None, 1.0, None], "b": {"c": None}, "d": "x"}
    monkeypatch.setattr(rf, "DATA", tmp_path)
    (tmp_path / "evolve.jsonl").write_text(json.dumps(rf.strict({"fuel": NAN, "s": 1}), allow_nan=False) + "\n")
    (row,) = rf.rows_of("evolve")
    assert math.isnan(row["fuel"]) and row["s"] == 1


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Every stage on a tiny scale, in its own folder, with its own seeds and the present code as registered."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rf.experiment_hash())
    for name, value in (("DATA", tmp_path / "data"), ("REGISTERED", registered), ("SEEDS", 2), ("STEPS", 2000),
                        ("EVERY", 1000), ("NEED", 2), ("FIXED_STEPS", 7000), ("FIXED_SEEDS", 2), ("FIXED_NEED", 2),
                        ("WORKERS", 2), ("EVOLVED_BASE", 9_500_000), ("FIXED_BASE", 9_600_000)):
        monkeypatch.setattr(rf, name, value)
    return tmp_path / "data"


def test_dry_run_of_every_stage(tiny):
    """The numbers mean nothing. Checks the order of the stages, the files, the one-run rule and the runs on file."""
    with pytest.raises(RuntimeError, match="fixed must run before evolve"):
        rf.evolve()
    assert not tiny.exists() or not list(tiny.glob("*.started"))        # a stage refused for its order is not marked
    rf.fixed()
    rf.evolve()
    with pytest.raises(RuntimeError, match="evolve was started before: one run only"):
        rf.evolve()
    ev, fx = rf.rows_of("evolve"), rf.rows_of("fixed")
    assert len(fx) == 3 * 3 * 2 and len(ev) == 3 * 6 * 2 * 2
    assert min(r["seed"] for r in ev + fx) >= 9_500_000            # not the seeds of the registered runs
    assert all(r["highest move"] == 0 for r in ev if r["arm"].endswith(rf.NO)) and len(ev) == 2 * sum(
        r["arm"].endswith(rf.NO) for r in ev)
    assert all(r["highest move"] > 0 for r in ev if not r["arm"].endswith(rf.NO))     # following evolves there
    assert all(r["highest move"] == 0 and r["rows"] == 7 for r in fx) and all(r["rows"] == 2 for r in ev)
    assert all(len(r["fuel over time"]) == len(r["move over time"]) == 2 for r in ev)
    rf.check_runs(ev, fx)
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rf.check_runs(ev[1:] + ev[-1:], fx)                        # the right number of runs, one of them twice
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rf.check_runs(ev, [{**fx[0], "seed": fx[0]["seed"] + 1}] + fx[1:])
    rf.judge()
    result = json.loads((tiny / "judge.json").read_text())
    assert result["verdict"] in ("PASSED", "NOT PASSED") or result["verdict"].startswith("INVALID")
    assert [t["hunting range"] for t in result["ranges"]] == [3, 1, 0] and result["hash"] == rf.experiment_hash()
    assert list(result["following lowers fuel more than at the reference range"]) == [
        "range 1 against range 3", "range 0 against range 3"]
    assert sorted(p.name for p in tiny.glob("*.started")) == ["evolve.started", "fixed.started", "judge.started"]
    before = (tiny / "judge.json").read_text()
    with pytest.raises(RuntimeError, match="judge was started before: one run only"):
        rf.judge()                                                 # the verdict cannot be made or written twice
    assert (tiny / "judge.json").read_text() == before


@pytest.mark.parametrize("local, reference, verdict", (
    ({}, {"fuel": {"own": 0.45}}, "PASSED"),
    ({"low": {(OWN_NO, 0.0): 3}}, {"fuel": {"own": 0.45}}, "NOT PASSED"),
    ({"fuel": {"own": 0.45}}, {"fuel": {"own": 0.45}}, "NOT PASSED"),                  # a drop of 0.05 only
    ({"high": {(FIRE_NO, 1.0): 3}}, {"fuel": {"own": 0.45}}, "NOT PASSED"),
    ({}, {"fuel": {"own": 0.45}, "low": {(OWN_NO, 1.0): 20}}, "PASSED"),               # the reference is with following
    ({}, {"fuel": {"own": 0.45}, "low": {("own", 1.0): 3}}, "INVALID"),
    ({"low": {(OWN_NO, 0.0): 3}}, {"fuel": {"own": 0.45}, "high": {("random birth", 0.0): 3}}, "INVALID")))
def test_the_verdict_stage_on_made_up_runs(tmp_path, monkeypatch, local, reference, verdict):
    """The whole verdict stage, from files of made-up runs to the verdict on file."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rf.experiment_hash())
    monkeypatch.setattr(rf, "DATA", tmp_path)
    monkeypatch.setattr(rf, "REGISTERED", registered)
    ev, fx = on_file(local, reference)
    for stage, rows in (("fixed", fx), ("evolve", ev)):
        (tmp_path / f"{stage}.jsonl").write_text("".join(json.dumps(rf.strict(r), allow_nan=False) + "\n"
                                                         for r in rows))
        (tmp_path / f"{stage}.json").write_text(json.dumps({"hash": rf.experiment_hash(), "cpu hours": 0.0}))
    rf.judge()
    result = json.loads((tmp_path / "judge.json").read_text())
    assert result["verdict"].startswith(verdict)
    by_range = {t["hunting range"]: t for t in result["ranges"]}
    if verdict == "PASSED":
        assert all(by_range[h]["without following"]["holds"] and by_range[h]["following lowers fuel"]
                   for h in rf.LOCAL)
    if verdict == "PASSED" and "low" not in reference:             # drops of 0.2 at the local ranges, 0.05 at 3
        more = result["following lowers fuel more than at the reference range"]
        assert more["range 1 against range 3"]["extra drop"] == pytest.approx(0.2 - 0.05)
        assert more["range 1 against range 3"]["shown"] and more["range 0 against range 3"]["shown"]


def test_a_stage_that_was_interrupted_cannot_start_again(tiny):
    tiny.mkdir()
    (tiny / "fixed.started").write_text("an earlier start")
    with pytest.raises(RuntimeError, match="fixed was started before"):
        rf.fixed()
    assert not (tiny / "fixed.jsonl").exists()


def test_a_stage_refuses_code_that_changed_after_an_earlier_stage(tiny):
    tiny.mkdir()
    (tiny / "fixed.json").write_text(json.dumps({"hash": "something else"}))
    with pytest.raises(RuntimeError, match="the code changed after fixed"):
        rf.start("evolve")


def test_a_stage_refuses_code_that_is_not_the_registered_code(tiny, monkeypatch):
    rf.REGISTERED.write_text("0123456789abcdef")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rf.fixed()
    monkeypatch.setattr(rf, "REGISTERED", tiny / "no such file")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rf.fixed()
