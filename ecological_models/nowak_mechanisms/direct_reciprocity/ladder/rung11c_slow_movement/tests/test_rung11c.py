"""Tests for rung 11c (rung 11b's 2 x 2 at movement 0.05). Unregistered seeds only."""

from __future__ import annotations

import copy
import json

import pytest

from ...rung11a_grid import run as r11a
from ...rung11b_local_births import run as r11b
from .. import run as r11c
from .. import screen

SHORT = 2000


def _counts(gt, gs, lt, ls, gs2=None, ls2=None):
    e1 = {"grid_test": gt, "grid_shuffled": gs, "local_test": lt, "local_shuffled": ls}
    e2 = {"grid_test": gt, "grid_shuffled": gs if gs2 is None else gs2, "local_test": lt,
          "local_shuffled": ls if ls2 is None else ls2}
    return e1, e2


# --- registration ---------------------------------------------------------------------------------------------------


def test_arms_differ_from_rung11b_only_in_movement():
    assert r11c.ARMS == ("grid_test", "grid_shuffled", "local_test", "local_shuffled")
    for arm in r11c.ARMS:
        assert r11c.ARM_CLASS[arm] is r11b.ARM_CLASS[arm]
        assert r11c.FROZEN[arm] == {**r11b.FROZEN[arm], "move_probability": 0.05}
        new, old = r11c.model_config(arm, 16000), r11b.model_config(arm, 16000)
        assert {k for k in new if new[k] != old[k]} == {"move_probability"} and new.keys() == old.keys()
        assert new["move_probability"] == 0.05 and old["move_probability"] == 0.2
        assert new["random_seed"] == 16000 and r11c.model_config(arm, 1600)["random_seed"] == 1600
        reg_new, reg_old = r11c.REGISTERED[arm], r11b.REGISTERED[arm]
        assert {k for k in reg_new if reg_new[k] != reg_old[k]} == {"move_probability", "config_fingerprint"}
    assert (r11c.STEPS, r11c.N_START, r11c.TEST_PASS_MIN, r11c.CONTROL_PASS_MAX) == (50_000, 2000, 80, 20)


def test_seeds_are_fresh():
    assert r11c.SEEDS == list(range(1600, 1700))
    assert not set(r11c.SEEDS) & (set(r11b.SEEDS) | set(r11a.SEEDS))
    assert not set(r11c.SEEDS) & {s for _, seeds, _ in screen.MODES.values() for s in seeds}


def test_rung11b_is_unchanged():
    assert r11b.SEEDS == list(range(1500, 1600)) and r11b.FROZEN["local_test"]["move_probability"] == 0.2
    assert {a: r11b.PINNED_FINGERPRINT[a] for a in r11c.ARMS} == r11c.RUNG11B_PINNED
    r11b.check_setup()


def test_frozen_fingerprints_are_pinned(monkeypatch):
    for arm in r11c.ARMS:
        assert r11c.REGISTERED[arm]["config_fingerprint"] == r11c.PINNED_FINGERPRINT[arm]
        assert r11c.fingerprint(r11c.FROZEN[arm]) == r11c.PINNED_FINGERPRINT[arm] != r11b.PINNED_FINGERPRINT[arm]
    monkeypatch.setitem(r11c.FROZEN, "local_test", {**r11c.FROZEN["local_test"], "upkeep": 3.5})
    with pytest.raises(RuntimeError, match="pinned"):
        r11c.check_setup()


def test_check_setup_stops_on_changes(monkeypatch):
    r11c.check_setup()
    with monkeypatch.context() as m:
        m.setattr(r11c, "MOVE_PROBABILITY", 0.2)
        with pytest.raises(RuntimeError):
            r11c.check_setup()
    with monkeypatch.context() as m:
        m.setitem(r11c.ARM_CLASS, "local_test", r11b.ARM_CLASS["grid_test"])
        with pytest.raises(RuntimeError):
            r11c.check_setup()
    with monkeypatch.context() as m:
        m.setitem(r11b.PINNED_FINGERPRINT, "grid_test", "0" * 16)
        with pytest.raises(RuntimeError):
            r11c.check_setup()
    with monkeypatch.context() as m:  # a second configuration difference from rung 11b
        real = r11c.model_config
        m.setattr(r11c, "model_config", lambda *a, **k: {**real(*a, **k), "grid_side": 31})
        with pytest.raises(RuntimeError):
            r11c.check_setup()
    for name, value in (("SEEDS", [14960]), ("SEEDS", list(range(1600, 1699))), ("TEST_PASS_MIN", 0),
                        ("CONTROL_PASS_MAX", 100), ("ARMS", ("grid_test", "local_test")), ("STEPS", 10_000)):
        with monkeypatch.context() as m:  # an unregistered seed set, pass rule, arm set or horizon
            m.setattr(r11c, name, value)
            with pytest.raises(RuntimeError):
                r11c.check_setup()
    with monkeypatch.context() as m:  # a configuration that carries another seed than the one asked for
        real = r11c.model_config
        m.setattr(r11c, "model_config", lambda arm, seed, *a, **k: {**real(arm, seed, *a, **k), "random_seed": 14960})
        with pytest.raises(RuntimeError, match="seed"):
            r11c.check_setup()
        with pytest.raises(RuntimeError, match="seed"):
            r11c.run_arm("grid_test", 16018, 10, 40)
    r11c.check_setup()


# --- verdict --------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("counts,met,phrase", [
    (_counts(100, 0, 100, 0), True, "met: consistent"),
    (_counts(80, 20, 80, 20), True, "met: consistent"),
    (_counts(100, 0, 100, 100), False, "with parent-cell births"),
    (_counts(100, 0, 100, 21), False, "with parent-cell births"),  # partial: one run above the limit
    (_counts(100, 0, 100, 50), False, "local_shuffled E1 50 E2 50"),
    (_counts(100, 50, 100, 0), False, "under random births"),
    (_counts(100, 50, 100, 50), False, "under both birth rules"),
    (_counts(79, 0, 100, 0), False, "failed under random births"),
    (_counts(100, 0, 10, 100), False, "failed under parent_cell births"),
    (_counts(0, 0, 0, 0), False, "failed under random and parent_cell"),
    (_counts(100, 0, 100, 0, ls2=60), False, "local_shuffled E1 0 E2 60"),  # ALLC-rich cooperative control
    (_counts(100, 0, 100, 0, gs2=21), False, "under random births"),
])
def test_decide_covers_the_outcome_table(counts, met, phrase):
    got, reading = r11c.decide(*counts)
    assert got is met and phrase in reading
    assert ("m = 0.05" in reading) or "test arm failed" in reading


def test_decide_agrees_with_rung11b_on_met():
    for gt in (79, 80):
        for gs in (20, 21):
            for lt in (79, 80):
                for ls in (20, 21):
                    c = _counts(gt, gs, lt, ls)
                    b = ({**c[0], "local_allc": 0}, {**c[1], "local_allc": 0})
                    assert r11c.decide(*c)[0] is r11b.decide(*b)[0]


# --- the stability count --------------------------------------------------------------------------------------------


def test_stable_entries_on_hand_built_history():
    # shares in the order ALLC, ALLD, TFT, GTFT, WSLS
    hist = [[9000, [0.0, 0.0, 1.0, 0.0, 0.0], 10],     # before step 10,000: not counted
            [10000, [0.5, 0.0, 0.2, 0.2, 0.1], 10],    # reciprocal exactly 0.50: counted, ok
            [11000, [0.51, 0.0, 0.49, 0.0, 0.0], 10],  # reciprocal below 0.50
            [12000, [0.0, 0.25, 0.25, 0.25, 0.25], 10],  # ALLD exactly 0.25: ok
            [13000, [0.0, 0.26, 0.74, 0.0, 0.0], 10]]  # ALLD above 0.25
    assert r11c.stable_entries(hist, False) == (2, 4)
    assert r11c.stable_entries(hist[:1], False) == (0, 0)


# --- runs -----------------------------------------------------------------------------------------------------------


def relax(monkeypatch, row):
    reg = {**r11c.REGISTERED[row["arm"]]}
    for key in reg:
        reg[key] = row[key]
    monkeypatch.setitem(r11c.REGISTERED, row["arm"], reg)


@pytest.fixture(scope="module")
def short_rows():
    return {arm: r11c.run_arm(arm, 16018, SHORT, 160) for arm in r11c.ARMS}


def test_short_rows_validate(monkeypatch, short_rows):
    for row in short_rows.values():
        assert row["move_probability"] == 0.05
        relax(monkeypatch, row)
        r11c.validate_row(row, SHORT)
        json.dumps({k: row[k] for k in r11c.LOG_KEYS})
        assert row["share_entries_counted"] == 0  # the short run ends before step 10,000
    assert short_rows["local_test"]["newborn_position_checks"] == short_rows["local_test"]["births_total"] > 0
    assert short_rows["grid_test"]["newborn_position_checks"] == 0


def test_registered_metadata_is_checked(short_rows):
    row = short_rows["local_test"]
    with pytest.raises(RuntimeError, match="registered"):  # 160 sites and a short horizon are not the registration
        r11c.validate_row(row)
    moved = {**row, "move_probability": 0.2}
    with pytest.raises(RuntimeError, match="move_probability"):
        r11c.validate_row({**moved, **{k: v for k, v in r11c.REGISTERED["local_test"].items()
                                       if k not in ("move_probability", "simulation_steps")}}, SHORT)


def test_movement_is_slower_than_rung11b():
    slow = r11c.run_arm("local_test", 16019, 400, 160)
    fast = r11b.run_arm("local_test", 16019, 400, 160)
    assert slow["moves_total"] < 0.5 * fast["moves_total"] and slow["retention"] > fast["retention"]


@pytest.mark.parametrize("arm", ["local_shuffled", "grid_test"])
def test_a_run_reproduces_the_screen_on_the_same_seed(arm):
    """The pilot screen and the runner give the same row for the same seed (default start size)."""
    mine = r11c.run_arm(arm, 14960, 150)
    theirs = screen.job((arm, 0.05, 14960, 150))
    for key in ("final_mean_cooperation_rate", "final_ALLD_frequency", "n_after_final", "fam_r_pair_steps",
                "fam_pair_steps", "retention", "unpaired_share", "births_total", "share_history", "moves_total"):
        assert mine[key] == theirs[key], key


def test_repeatability():
    a = r11c.run_arm("local_shuffled", 16020, 300, 160)
    b = r11c.run_arm("local_shuffled", 16020, 300, 160)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


@pytest.mark.parametrize("change", [
    lambda r: r.update(stable_share_entries=1),
    lambda r: r.update(share_entries_counted=41),
    lambda r: r.update(stable_share_entries=0.0),
    lambda r: r.update(fam_r_pair_steps=0.5),
    lambda r: r.update(final_e2_success=1 - r["final_e2_success"]),
    lambda r: r.update(birth_placement="random"),
    lambda r: r.update(source_reads=0),
    lambda r: r.update(retention=1.5),
    lambda r: r.update(arm="local_allc"),
])
def test_validator_rejects(monkeypatch, short_rows, change):
    row = copy.deepcopy(short_rows["local_shuffled"])
    relax(monkeypatch, row)
    change(row)
    with pytest.raises(RuntimeError):
        r11c.validate_row(row, SHORT)


def test_validate_needs_every_arm_and_seed_once(monkeypatch, short_rows):
    monkeypatch.setattr(r11c, "SEEDS", [16018])
    for row in short_rows.values():
        relax(monkeypatch, row)
    rows = list(short_rows.values())
    r11c.validate(rows, SHORT)
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        r11c.validate(rows[:-1], SHORT)
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        r11c.validate(rows + rows[:1], SHORT)


def test_production_path(monkeypatch, tmp_path, short_rows):
    monkeypatch.setattr(r11c, "SEEDS", [16018])
    for row in short_rows.values():
        relax(monkeypatch, row)
    monkeypatch.setattr(r11c, "STEPS", SHORT)
    monkeypatch.setattr(r11c, "_run", lambda task: {**short_rows[task[0]], "wall_seconds": 0.0})
    monkeypatch.setattr(r11c, "check_setup", lambda: None)
    met, reading, e1, e2, rows = r11c.run_all(lambda f, t: map(f, t), "abc", tmp_path)
    assert (tmp_path / "rung11c_replicates.csv").exists() and (tmp_path / "rung11c_row_log.jsonl").exists()
    assert set(e1) == set(r11c.ARMS) and len(rows) == 4 and isinstance(reading, str)
    header = (tmp_path / "rung11c_replicates.csv").read_text().splitlines()[0]
    assert "stable_share_entries" in header and "move_probability" in header


def test_an_invalid_or_incomplete_batch_writes_no_final_output(monkeypatch, tmp_path, short_rows):
    monkeypatch.setattr(r11c, "SEEDS", [16018])
    for row in short_rows.values():
        relax(monkeypatch, row)
    monkeypatch.setattr(r11c, "STEPS", SHORT)
    monkeypatch.setattr(r11c, "check_setup", lambda: None)
    bad = {**copy.deepcopy(short_rows["local_shuffled"]), "retention": 1.5}
    monkeypatch.setattr(r11c, "_run", lambda task: {**(bad if task[0] == "local_shuffled" else short_rows[task[0]]),
                                                    "wall_seconds": 0.0})
    with pytest.raises(RuntimeError):
        r11c.run_all(lambda f, t: map(f, t), "abc", tmp_path)
    monkeypatch.setattr(r11c, "_run", lambda task: {**short_rows[task[0]], "wall_seconds": 0.0})
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        r11c.run_all(lambda f, t: map(f, list(t)[:-1]), "abc", tmp_path)
    assert not (tmp_path / "rung11c_replicates.csv").exists() and not (tmp_path / "rung11c_row_log.jsonl").exists()
    assert (tmp_path / "rung11c_partial.jsonl").exists()


def test_registered_tasks_cover_every_run_once():
    tasks = r11c.registered_tasks()
    assert sorted(tasks) == sorted((a, s) for a in r11c.ARMS for s in r11c.SEEDS) and len(tasks) == 400
