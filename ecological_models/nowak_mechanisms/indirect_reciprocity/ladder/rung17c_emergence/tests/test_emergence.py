"""Tests for rung 17c (emergence.py, run_emergence.py)."""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import run_emergence as RE

REPO = Path(__file__).resolve().parents[6]
SHORT, BLK = 3000, 1000


def _run(arm, seed, blocks, run=None, disturb=False):
    run = run if run is not None else E.new_run(SHORT)
    for _ in range(blocks):
        E.run_block(arm, seed, run, block=BLK, states=SHORT)
        if disturb:                                   # an unrelated model call between blocks moves the generator
            E.M.run_sp(E.R17.Q, E.R17.O, E.R17.E, E.R17.A, E.MU, E.START, 0, 999, E.GRID, **E.L._kw(5))
    return run


def _same(a, b):
    assert a["next_block"] == b["next_block"] and a["extinct_at"] == b["extinct_at"]
    np.testing.assert_array_equal(a["mean_g"], b["mean_g"])
    np.testing.assert_array_equal(a["rows"], b["rows"])
    np.testing.assert_array_equal(a["imm"], b["imm"])
    if a["state"] is None:
        assert b["state"] is None
    else:
        for x, y in zip(a["state"], b["state"]):
            np.testing.assert_array_equal(np.asarray(x), np.asarray(y))


def test_registered_constants():
    assert E.STATES == 600_000 and E.BLOCK == 20_000 and E.N_BLOCKS == 30 and E.IMM_EVERY == 200
    assert RE.SEG_END == {"seg1": 3, "seg2": 15, "seg3": 30}
    assert [RE.SEG_END[k] * E.BLOCK for k in ("seg1", "seg2", "seg3")] == [60_000, 300_000, 600_000]
    assert RE.SEEDS == tuple(range(2000, 2200)) and RE.E1_MIN == 160 and RE.E2_MIN == 180
    assert RE.EST_BY == 450_000 and RE.FUTILITY_MIN == 110 and RE.X_KILL_MAX == 20 and RE.BUDGET_CPU_H == 350
    assert E.START == (0.0, 0.0, 1.0)


def test_inherited_files_match_level1_commit():
    RE.check_inherited()


def test_start_is_all_defectors_and_immigrant_schedule():
    run = _run("T", 2000, 3)
    assert run["extinct_at"] < 0 and run["next_block"] == 3
    assert run["mean_g"][0] < 0.01                     # no helping at the start (only rare first mutants)
    imm = run["imm"]
    assert list(imm[:, 0]) == list(range(200, SHORT, 200))           # none at the last state
    assert list(imm[:, 1]) == [i % 2 for i in range(len(imm))]       # D0 first, alternating
    assert (imm[imm[:, 1] == 0, 2] == 0.0).all()                     # D0 immigrants carry g = 0
    rows = run["rows"]
    assert list(rows[:, 0]) == list(range(100, SHORT + 1, 100))
    assert (rows[rows[:, 0] < 200, 7:9] == 0).all()                  # no immigrant lineages before the first one


@pytest.mark.parametrize("arm", ["T", "X"])
def test_blocks_do_not_depend_on_what_ran_before(arm):
    _same(_run(arm, 2001, 3), _run(arm, 2001, 3, disturb=True))


def test_resume_in_fresh_process_equals_uninterrupted(tmp_path):
    whole = _run("T", 2002, 3)
    part = _run("T", 2002, 1)
    p0, p1 = tmp_path / "b1.npz", tmp_path / "b3.npz"
    np.savez_compressed(p0, **E.to_arrays(part))
    code = (
        "import numpy as np\n"
        "from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E\n"
        f"run = E.from_arrays(np.load('{p0}'))\n"
        f"for _ in range(2): E.run_block('T', 2002, run, block={BLK}, states={SHORT})\n"
        f"np.savez_compressed('{p1}', **E.to_arrays(run))\n")
    subprocess.run([sys.executable, "-c", code], cwd=REPO, check=True)
    _same(whole, E.from_arrays(np.load(p1)))


def test_finished_run_is_not_advanced():
    run = _run("T", 2003, 3)
    before = run["mean_g"].copy()
    E.run_block("T", 2003, run, block=BLK, states=SHORT)
    np.testing.assert_array_equal(before, run["mean_g"])
    assert run["next_block"] == 3 and len(run["cpu_blocks"]) == 3


# ------------------------------------------------------------------ measures (synthetic mean g)

S = E.STATES


def g_series(*segments):
    """mean g over states 1..S: list of (from_state, to_state, value); the rest 0."""
    g = np.zeros(S, np.float32)
    for a, b, v in segments:
        g[a - 1:b] = v
    return g


def test_hold_simple_rise():
    r = RE.summarise(g_series((100_001, S, 1.0)), -1, S)
    assert r["s_rise"] == 100_500 and r["s_E"] == 100_900 and RE.holds(r)


def test_fall_after_establishment_breaks_hold_even_if_it_recovers():
    r = RE.summarise(g_series((100_001, 200_000, 1.0), (205_001, S, 1.0)), -1, S)
    assert r["falls_after_E"] == 1 and not r["unbroken_since_E"] and not RE.holds(r)


def test_established_after_450000_does_not_hold():
    r = RE.summarise(g_series((449_501, S, 1.0)), -1, S)
    assert r["s_E"] == 450_400 and not RE.holds(r)
    r = RE.summarise(g_series((449_001, S, 1.0)), -1, S)
    assert r["s_E"] == 449_900 and RE.holds(r)


def test_false_start_before_establishment_is_allowed():
    r = RE.summarise(g_series((50_001, 53_000, 0.6), (100_001, S, 1.0)), -1, S)
    assert r["false_starts"] == 1 and RE.holds(r)


def test_extinct_run_does_not_hold_and_is_not_below_for_E2():
    g = g_series((100_001, S, 1.0))
    g[500_000:] = np.nan
    r = RE.summarise(g, 500_000, S)
    assert r["extinct"] and not RE.holds(r)
    gx = np.zeros(S, np.float32)
    gx[300_000:] = np.nan
    rx = RE.summarise(gx, 300_000, S)
    assert rx["extinct"] and not RE.x_below(rx)
    assert RE.x_below(RE.summarise(np.zeros(S, np.float32), -1, S))


def test_last_100_below_floor_breaks_hold():
    g = g_series((100_001, S, 1.0))
    g[-100:] = 0.0                       # w stays >= 0.5 at the end (window of 1,000), the last 100 do not
    r = RE.summarise(g, -1, S)
    assert r["unbroken_since_E"] and not RE.holds(r)


def _hold():
    return RE.summarise(g_series((100_001, S, 1.0)), -1, S)


def _none():
    return RE.summarise(np.zeros(S, np.float32), -1, S)


def test_criteria_and_bars():
    c = RE.criteria([_hold()] * 160 + [_none()] * 40, [_none()] * 180 + [_hold()] * 20)
    assert c["criteria"] == {"E1": True, "E2": True, "E3": True}
    c = RE.criteria([_hold()] * 159 + [_none()] * 41, [_none()] * 200)
    assert not c["criteria"]["E1"]
    c = RE.criteria([_hold()] * 200, [_none()] * 179 + [_hold()] * 21)
    assert not c["criteria"]["E2"]


def test_verdict_order():
    ok = {"E1": True, "E2": True, "E3": True}
    assert RE.verdict(True, True, 0.5, "futility (T)", None).startswith("incomplete")
    assert RE.verdict(False, True, 0.0, "futility (T)", None).startswith("inconclusive (budget")
    assert RE.verdict(False, False, 0.06, "futility (T)", ok).startswith("inconclusive (more")
    assert RE.verdict(False, False, 0.05, "futility (T)", None).startswith("failed (stopped")
    assert RE.verdict(False, False, 0.0, None, dict(ok, E1=False)) == "failed: E1"
    assert RE.verdict(False, False, 0.0, None, ok) == "passed"


def test_interim_rules():
    up = 300_000
    est = RE.summarise(g_series((100_001, S, 1.0)), -1, up)
    broken = RE.summarise(g_series((100_001, 200_000, 1.0), (205_001, S, 1.0)), -1, up)
    late = RE.summarise(g_series((299_701, S, 1.0)), -1, up)          # w(300,000) = 0.3: not above, not established
    none = RE.summarise(np.zeros(S, np.float32), -1, up)
    X = [none] * 200
    r = RE.interim_rules([est] * 110 + [broken] * 90, X, 0.0, 0.0)
    assert r["established_unbroken_T"] == 110 and r["kill"] is None
    r = RE.interim_rules([est] * 109 + [broken, late] + [none] * 89, X, 0.0, 0.0)
    assert r["kill"] == "futility (T)"
    r = RE.interim_rules([est] * 200, [est] * 21 + [none] * 179, 0.0, 0.0)
    assert r["x_above_floor"] == 21 and r["kill"].startswith("the control")
    r = RE.interim_rules([est] * 200, X, 0.0, 0.0)
    assert abs(r["projected_total_cpu_h"] - 200 * 300_000 * 6.8 / 1000 / 3600) < 1e-6 and not r["budget_stop"]
    r = RE.interim_rules([est] * 200, X, 250 * 3600.0, 0.0)
    assert r["budget_stop"]


def test_x_resume_through_production_checkpoints(tmp_path, monkeypatch):
    monkeypatch.setattr(RE, "RAW", tmp_path)
    whole = _run("X", 2004, 3)
    part = _run("X", 2004, 1)
    RE.save_run("X", 2004, part)
    loaded = RE.load_run("X", 2004, must_exist=True)
    _same(part, loaded)
    _same(whole, _run("X", 2004, 2, run=loaded))


def test_checkpoint_from_other_code_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(RE, "RAW", tmp_path)
    RE.save_run("T", 2005, E.new_run())
    monkeypatch.setattr(RE, "code_sha", lambda: "other")
    with pytest.raises(RuntimeError, match="other code"):
        RE.load_run("T", 2005)
    with pytest.raises(RuntimeError, match="missing"):
        RE.load_run("T", 2006, must_exist=True)


def test_user_stop_halts_jobs_and_stages(tmp_path, monkeypatch):
    monkeypatch.setattr(RE, "RAW", tmp_path / "raw")
    monkeypatch.setattr(RE, "DATA", tmp_path / "data")
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "user_stop.json").write_text("{}")
    assert RE._job("T", 2007, 3, False).endswith("block 0")          # no block simulated
    with pytest.raises(SystemExit, match="stopped by the user"):
        RE.main("seg2")
    with pytest.raises(RuntimeError, match="stopped by the user"):
        RE.run_segment("seg1")


@pytest.mark.parametrize("stage, msg", [("look", "seg1 not complete"), ("seg2", "seg1 not complete"),
                                        ("interim", "seg2 not complete"), ("seg3", "seg2 not complete")])
def test_stage_gates(tmp_path, monkeypatch, stage, msg):
    monkeypatch.setattr(RE, "RAW", tmp_path / "raw")
    monkeypatch.setattr(RE, "DATA", tmp_path / "data")
    with pytest.raises(RuntimeError, match=msg):
        RE.main(stage)


def test_establishment_exactly_at_450000_holds():
    r = RE.summarise(g_series((449_101, S, 1.0)), -1, S)
    assert r["s_E"] == 450_000 and RE.holds(r)


def test_budget_boundary_and_x_classification():
    up = 300_000
    est = RE.summarise(g_series((100_001, S, 1.0)), -1, up)
    none = RE.summarise(np.zeros(S, np.float32), -1, up)
    proj_T = 200 * 300_000 * 6.8 / 1000
    r = RE.interim_rules([est] * 200, [none] * 200, 350 * 3600.0 - proj_T, 0.0)
    assert abs(r["projected_total_cpu_h"] - 350) < 1e-9 and not r["budget_stop"]      # equal is not above
    r = RE.interim_rules([est] * 200, [est] * 10 + [none] * 190, 0.0, 0.0)            # established X at 6.8
    assert abs(r["projected_total_cpu_h"] - 210 * 300_000 * 6.8 / 1000 / 3600) < 1e-9


def test_relaxed_hold_and_recovery_are_reported():
    r = RE.summarise(g_series((500_001, S, 1.0)), -1, S)
    assert not RE.holds(r) and r["holds_relaxed"]
    r = RE.summarise(g_series((100_001, 200_000, 1.0), (205_001, S, 1.0)), -1, S)
    assert r["recovered_after_fall"]


def test_relaxed_hold_deadline():
    r = RE.summarise(g_series((599_001, S, 1.0)), -1, S)
    assert r["s_E"] == 599_900 and not r["holds_relaxed"]


def test_analysis_after_early_user_stop(tmp_path, monkeypatch):
    monkeypatch.setattr(RE, "RAW", tmp_path / "raw")
    monkeypatch.setattr(RE, "DATA", tmp_path / "data")
    monkeypatch.setattr(RE, "SEEDS", (2008, 2009))
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "user_stop.json").write_text("{}")
    RE.save_run("T", 2008, _run("T", 2008, 1))                       # one run started, the others not
    RE.main("analyse")
    import json
    d = json.loads((tmp_path / "data" / "analysis.json").read_text())
    assert d["verdict"].startswith("incomplete") and d["common_state"] == 0
    assert [r["observed_to"] for r in d["runs"]["T"]] == [E.BLOCK, 0]
