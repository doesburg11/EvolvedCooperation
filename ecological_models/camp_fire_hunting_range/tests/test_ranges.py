"""The checks, the verdict rule, the seeds, the one-run rule and a dry run of every stage on a tiny scale."""

import json
import math

import pytest

from ecological_models.camp_fire_hunting_range import run_ranges as rr

NAN = float("nan")


def evolved(arm, start, fuel, died=False, hunt=1):
    return {"hunt": hunt, "arm": arm, "start": start, "died out": died, "fuel": fuel, "sorting": 1.0,
            **{k: 1.0 for k in rr.OWN_FIELDS if k != "sorting"}}


def fixed(kind, hunt=1, died=False, end=0.2, r_c=0.02):
    return {"hunt": hunt, "kind": kind, "died out": died, "helpers at start": rr.HELPERS_AT_START[kind],
            "helpers at end": end, "rb": 0.02, "b": 0.06, "c": 0.006, "r": 0.38, "r_c": r_c, "camp_mates": 9.0,
            "predators": 1500.0 if kind == "all" else 1200.0}


def runs(own=0.5, fire=0.05, birth=0.05, own_low=0, fire_high=0, own_died=0, birth_died=0, **types):
    """Rows of one range. `own_low` own runs from 0 fall under the bar, `fire_high` random-fire runs from 1 stay over
    theirs, `own_died` own runs from 0 and `birth_died` random-birth runs from 1 die out (fuel as in the others)."""
    ev = []
    for st in rr.STARTS:
        for s in range(rr.SEEDS):
            ev.append(evolved("own", st, 0.1 if st == 0.0 and s < own_low else own, died=st == 0.0 and s < own_died))
            ev.append(evolved("random fire", st, 0.3 if st == 1.0 and s < fire_high else fire))
            ev.append(evolved("random birth", st, birth, died=st == 1.0 and s < birth_died))
        for arm in ("own, no following", "random birth, no following"):
            ev += [evolved(arm, st, 0.5) for _ in range(rr.REPORTED_SEEDS)]
    return ev, [fixed(kind, **types) for kind in rr.KINDS for _ in range(rr.FIXED_SEEDS)]


def test_checks_hold_at_the_bar_and_fail_one_run_below_it():
    assert rr.table_of(1, *runs(own_low=2, fire_high=2))["holds"]
    low = rr.table_of(1, *runs(own_low=3))
    assert not low["holds"] and not low["checks"]["1 arises"] and low["checks"]["2 kept"]
    assert not low["own arm keeps helping"]
    high = rr.table_of(1, *runs(fire_high=3))
    assert not high["holds"] and not high["checks"]["3 lost, random fire"] and high["checks"]["4 lost, random birth"]
    assert high["own arm keeps helping"]


def test_fuel_exactly_at_a_bar_counts_and_fuel_without_a_value_does_not():
    assert rr.table_of(1, *runs(own=rr.KEPT, fire=rr.LOST, birth=rr.LOST))["holds"]
    table = rr.table_of(1, *runs(own=NAN, fire=NAN))
    assert table["kept runs from 0 and 1"] == [0, 0] and table["lost runs from 0 and 1"]["random fire"] == [0, 0]
    assert math.isnan(table["mean fuel"]["own, from 0"])


def test_a_run_that_died_out_counts_for_no_check():
    table = rr.table_of(1, *runs(own_died=3))
    assert table["kept runs from 0 and 1"] == [rr.SEEDS - 3, rr.SEEDS] and not table["holds"]
    assert table["died out"]["own, from 0"] == 3
    table = rr.table_of(1, *runs(birth_died=3))                # a control run with low fuel that died out is not "lost"
    assert table["lost runs from 0 and 1"]["random birth"] == [rr.SEEDS, rr.SEEDS - 3]
    assert not table["checks"]["4 lost, random birth"] and table["own arm keeps helping"]


def test_helping_kept_in_a_control_fails_the_range():
    assert not rr.table_of(1, *runs(birth=0.3))["checks"]["4 lost, random birth"]
    assert not rr.table_of(1, *runs(own=0.2))["checks"]["2 kept"]


def test_missing_runs_are_refused():
    ev, fx = runs()
    with pytest.raises(RuntimeError, match="runs are missing"):
        rr.table_of(1, ev[1:], fx)


def test_reported_measures():
    reported = rr.table_of(1, *runs())["reported"]
    assert reported["room when rare"] == pytest.approx(9.0 * 0.36 / 0.98)
    assert reported["r x b over c when rare"] == pytest.approx((0.02 - 0.02 * 0.06) / (0.006 * 0.98))
    assert reported["predators, all help / none"] == pytest.approx(1.25) and reported["dilemma"]
    assert reported["r x b over c at least 1.5"]
    assert rr.room(9.15, 0.38, 0.015) == pytest.approx(3.39, abs=0.01) and rr.room(9.0, 0.38, 0.38) == 0


def test_a_reported_measure_without_a_value_does_not_stop_the_checks():
    table = rr.table_of(1, *runs(r_c=1.0))                     # 1 - r_c = 0: the room and the ratio have no value
    assert table["holds"] and math.isnan(table["reported"]["room when rare"])
    assert math.isnan(table["reported"]["r x b over c when rare"])
    assert not table["reported"]["r x b over c at least 1.5"]
    assert math.isnan(rr.over(1.0, 0.0)) and math.isnan(rr.over(NAN, 2.0)) and rr.over(1.0, 2.0) == 0.5


def test_the_reported_marks_need_every_run_with_one_fixed_type_to_last():
    ev, fx = runs()
    fx[0]["died out"] = True                                   # one run with nobody helping
    reported = rr.table_of(1, ev, fx)["reported"]
    assert not reported["dilemma"] and not reported["r x b over c at least 1.5"]
    assert reported["r x b over c when rare"] > rr.RATIO


def test_verdict_rule():
    def tables(holds):
        return [{"hunting range": h, "holds": ok} for h, ok in zip(rr.RANGES, holds)]
    assert rr.RANGES == (3, 2, 1, 0)
    assert rr.verdict_of(tables((True, True, True, False))) == "PASSED"
    assert rr.verdict_of(tables((True, True, True, True))) == "PASSED"
    assert rr.verdict_of(tables((True, True, False, True))) == "NOT PASSED"
    assert rr.verdict_of(tables((True, False, True, True))) == "NOT PASSED"
    assert rr.verdict_of(tables((False, True, True, True))).startswith("INVALID")


def test_every_registered_run_has_its_own_seed():
    ev = [rr.seed_of_evolved(*job) for job in rr.evolved_jobs()]
    fx = [rr.seed_of_fixed(*job) for job in rr.fixed_jobs()]
    assert (len(ev), len(fx)) == (640, 120) and len(set(ev + fx)) == 760
    assert 1_700_000 <= min(ev) and max(ev) < 1_800_000 <= min(fx) and max(fx) < 1_900_000


def test_cost_ranges_and_bars_are_the_registered_ones():
    assert rr.COST == pytest.approx(1.8976, abs=1e-4) and rr.LOOK_RANGE == 3
    assert (rr.REFERENCE, rr.TESTED) == (3, (2, 1))
    assert (rr.SEEDS, rr.REPORTED_SEEDS, rr.NEED, rr.KEPT, rr.LOST) == (20, 10, 18, 0.25, 0.15)
    assert (rr.STEPS, rr.EVERY) == (200_000, 5_000)
    assert (rr.FIXED_STEPS, rr.FIXED_EVERY, rr.FIXED_SEEDS, rr.FIXED_NEED) == (20_000, 1_000, 10, 9)


def test_the_code_is_the_registered_code():
    assert rr.REGISTERED.read_text().strip() == rr.experiment_hash()


def test_numbers_without_a_value_are_written_as_null_and_read_back(tmp_path, monkeypatch):
    messy = {"a": [NAN, 1.0, float("inf")], "b": {"c": NAN}, "d": "x"}
    assert rr.strict(messy) == {"a": [None, 1.0, None], "b": {"c": None}, "d": "x"}
    monkeypatch.setattr(rr, "DATA", tmp_path)
    (tmp_path / "evolve.jsonl").write_text(json.dumps(rr.strict({"fuel": NAN, "s": 1}), allow_nan=False) + "\n")
    (row,) = rr.rows_of("evolve")
    assert math.isnan(row["fuel"]) and row["s"] == 1


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Every stage on a tiny scale, in its own folder, with its own seeds and the present code as registered."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rr.experiment_hash())
    for name, value in (("DATA", tmp_path / "data"), ("REGISTERED", registered), ("SEEDS", 2), ("REPORTED_SEEDS", 1),
                        ("STEPS", 2000), ("EVERY", 1000), ("NEED", 2), ("FIXED_STEPS", 7000), ("FIXED_SEEDS", 2),
                        ("FIXED_NEED", 2), ("WORKERS", 2), ("EVOLVED_BASE", 9_700_000), ("FIXED_BASE", 9_800_000)):
        monkeypatch.setattr(rr, name, value)
    return tmp_path / "data"


def test_dry_run_of_every_stage(tiny):
    """The numbers mean nothing. Checks the order of the stages, the files, the one-run rule and the runs on file."""
    with pytest.raises(RuntimeError, match="fixed must run before evolve"):
        rr.evolve()
    assert not tiny.exists() or not list(tiny.glob("*.started"))        # a stage refused for its order is not marked
    rr.fixed()
    rr.evolve()
    with pytest.raises(RuntimeError, match="evolve was started before: one run only"):
        rr.evolve()
    ev, fx = rr.rows_of("evolve"), rr.rows_of("fixed")
    assert len(fx) == 4 * 3 * 2 and len(ev) == 4 * (3 * 2 * 2 + 2 * 2 * 1)
    assert min(r["seed"] for r in ev + fx) >= 9_700_000            # not the seeds of the registered runs
    rr.check_runs(ev, fx)
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rr.check_runs(ev[1:] + ev[-1:], fx)                        # the right number of runs, one of them twice
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rr.check_runs(ev, [{**fx[0], "seed": fx[0]["seed"] + 1}] + fx[1:])
    rr.judge()
    result = json.loads((tiny / "judge.json").read_text())
    assert result["verdict"] in ("PASSED", "NOT PASSED") or result["verdict"].startswith("INVALID")
    assert [t["hunting range"] for t in result["ranges"]] == [3, 2, 1, 0] and result["hash"] == rr.experiment_hash()
    assert sorted(p.name for p in tiny.glob("*.started")) == ["evolve.started", "fixed.started", "judge.started"]
    before = (tiny / "judge.json").read_text()
    with pytest.raises(RuntimeError, match="judge was started before: one run only"):
        rr.judge()                                                 # the verdict cannot be made or written twice
    assert (tiny / "judge.json").read_text() == before


def test_a_stage_that_was_interrupted_cannot_start_again(tiny):
    tiny.mkdir()
    (tiny / "fixed.started").write_text("an earlier start")
    with pytest.raises(RuntimeError, match="fixed was started before"):
        rr.fixed()
    assert not (tiny / "fixed.jsonl").exists()


def test_a_stage_refuses_code_that_changed_after_an_earlier_stage(tiny):
    tiny.mkdir()
    (tiny / "fixed.json").write_text(json.dumps({"hash": "something else"}))
    with pytest.raises(RuntimeError, match="the code changed after fixed"):
        rr.start("evolve")


def test_a_stage_refuses_code_that_is_not_the_registered_code(tiny, monkeypatch):
    rr.REGISTERED.write_text("0123456789abcdef")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rr.fixed()
    monkeypatch.setattr(rr, "REGISTERED", tiny / "no such file")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rr.fixed()
