"""Tests of rung 19a's registered runner (run_chase.py): constants, measures and bars, checkpoints, stages."""

import json

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import chase_run as CR
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import run_chase as R

SHORT, BLK = 3000, 1000
S = E.STATES


def _run(arm, seed, blocks, run=None):
    run = run if run is not None else CR.new_run(SHORT)
    run.setdefault("mv", np.zeros(CR.M.NMV))
    for _ in range(blocks):
        CR.run_block(arm[0], seed, run, R.ch_of(arm), block=BLK, states=SHORT)
    return run


def _same(a, b):
    assert a["next_block"] == b["next_block"] and a["extinct_at"] == b["extinct_at"]
    np.testing.assert_array_equal(a["mean_g"], b["mean_g"])
    np.testing.assert_array_equal(a["rows"], b["rows"])
    np.testing.assert_array_equal(a["mv"], b["mv"])


def test_registered_constants():
    assert E.STATES == 600_000 and E.BLOCK == 20_000 and E.START == (0.0, 0.0, 1.0)
    assert R.SEG_END == {"seg1": 3, "seg2": 15, "seg3": 30}
    assert R.SEEDS == tuple(range(10_000, 10_100)) and R.E1_MIN == 80 and R.E2_MIN == 90
    assert R.EST_BY == 450_000 and R.FUTILITY_MIN == 55 and R.X_KILL_MAX == 10
    assert set(R.ARMS) == {m + s for s in R.SETTINGS for m in "TX"}
    for st, (p1, p2, be) in R.SETTINGS.items():
        assert R.ch_of("T" + st) == (p1, p2, be / (10 * p1))


def test_inherited_files_match_commit():
    R.check_inherited()


def g_series(*segments):
    g = np.zeros(S, np.float32)
    for a, b, v in segments:
        g[a - 1:b] = v
    return g


def _hold():
    return R.summarise(g_series((100_001, S, 1.0)), -1, S)


def _none():
    return R.summarise(np.zeros(S, np.float32), -1, S)


def test_criteria_and_bars():
    c = R.criteria([_hold()] * 80 + [_none()] * 20, [_none()] * 90 + [_hold()] * 10)
    assert c["criteria"] == {"E1": True, "E2": True, "E3": True}
    assert not R.criteria([_hold()] * 79 + [_none()] * 21, [_none()] * 100)["criteria"]["E1"]
    assert not R.criteria([_hold()] * 100, [_none()] * 89 + [_hold()] * 11)["criteria"]["E2"]


def test_interim_rules():
    up = 300_000
    est = R.summarise(g_series((100_001, S, 1.0)), -1, up)
    none = R.summarise(np.zeros(S, np.float32), -1, up)
    assert R.interim_rules([est] * 55 + [none] * 45, [none] * 100, 0.0, 0.0)["kill"] is None
    assert R.interim_rules([est] * 54 + [none] * 46, [none] * 100, 0.0, 0.0)["kill"] == "futility (T)"
    r = R.interim_rules([est] * 100, [est] * 11 + [none] * 89, 0.0, 0.0)
    assert r["kill"].startswith("the control")


def test_checkpoint_round_trip_and_resume(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "RAW", tmp_path)
    arm = R.ARMS[0]
    whole = _run(arm, 10_000, 3)
    part = _run(arm, 10_000, 1)
    R.save_run(arm, 10_000, part)
    loaded = R.load_run(arm, 10_000, must_exist=True)
    _same(part, loaded)
    _same(whole, _run(arm, 10_000, 2, run=loaded))


def test_checkpoint_from_other_code_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "RAW", tmp_path)
    R.save_run(R.ARMS[0], 10_001, R.load_run(R.ARMS[0], 10_001))
    monkeypatch.setattr(R, "code_sha", lambda: "other")
    with pytest.raises(RuntimeError, match="other code"):
        R.load_run(R.ARMS[0], 10_001)


@pytest.mark.parametrize("stage, msg", [("look", "seg1 not complete"), ("seg2", "seg1 not complete"),
                                        ("interim", "seg2 not complete"), ("seg3", "seg2 not complete")])
def test_stage_gates(tmp_path, monkeypatch, stage, msg):
    monkeypatch.setattr(R, "RAW", tmp_path / "raw")
    monkeypatch.setattr(R, "DATA", tmp_path / "data")
    with pytest.raises(RuntimeError, match=msg):
        R.main(stage)


def test_user_stop(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "RAW", tmp_path / "raw")
    monkeypatch.setattr(R, "DATA", tmp_path / "data")
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "user_stop.json").write_text("{}")
    assert R._job(R.ARMS[0], 10_002, 3, False).endswith("block 0")
    with pytest.raises(SystemExit, match="stopped by the user"):
        R.main("seg2")


def test_interim_continue_per_setting(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "DATA", tmp_path)
    monkeypatch.setattr(R, "code_sha", lambda: "x")
    (tmp_path / "interim.json").write_text(json.dumps(dict(code_sha="x", budget_stop=False, kill={st: None for st in R.SETTINGS})))
    assert R.interim_continue()
    (tmp_path / "interim.json").write_text(json.dumps(dict(code_sha="x", budget_stop=False,
                                                           kill={st: "futility (T)" for st in R.SETTINGS})))
    assert not R.interim_continue()
    (tmp_path / "interim.json").write_text(json.dumps(dict(code_sha="x", budget_stop=True, kill={st: None for st in R.SETTINGS})))
    assert not R.interim_continue()


def test_analysis_after_early_user_stop(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "RAW", tmp_path / "raw")
    monkeypatch.setattr(R, "DATA", tmp_path / "data")
    monkeypatch.setattr(R, "SEEDS", (10_003, 10_004))
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "user_stop.json").write_text("{}")
    arm = R.ARMS[0]
    run = R.load_run(arm, 10_003)
    CR.run_block(arm[0], 10_003, run, R.ch_of(arm), states=E.STATES)
    R.save_run(arm, 10_003, run)
    R.main("analyse")
    d = json.loads((tmp_path / "data" / "analysis.json").read_text())
    for st in R.SETTINGS:
        assert d["settings"][st]["verdict"].startswith("incomplete")
    assert [r["observed_to"] for r in d["runs"][arm]] == [E.BLOCK, 0]
