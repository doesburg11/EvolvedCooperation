"""Tests for rung 17d (threshold.py, run_threshold.py)."""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import run_emergence as RE
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as R
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import threshold as TH

REPO = Path(__file__).resolve().parents[6]
SHORT, BLK = 3000, 1000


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
    assert R.B_P1 == (2.5, 2.0) and R.B_P2 == (3.0, 2.5, 2.0, 1.5, 1.25) and R.B_B == R.B_P2
    assert R.P1_SEEDS == tuple(range(3000, 3100)) and R.P2_N == 100 and R.P2_SEED0 == 4000
    assert R.P1_STATES == 600_000 and R.P2_STATES == 200_000 and R.BLOCK == 20_000 and R.P2_BLOCKS == 10
    assert [R.P1_SEG_END[k] * R.BLOCK for k in ("seg1", "seg2", "seg3")] == [60_000, 300_000, 600_000]
    assert R.MIX_SEEDS == tuple(range(5000, 5020)) and R.PURE_SEEDS == tuple(range(5020, 5030))
    assert (R.FAIL_MAX, R.PASS_MIN, R.X_NEVER_MIN, R.REF_MIN, R.EXT_MAX) == (20, 80, 90, 90, 5)
    assert R.BUDGET_CPU_H == 250 and R.EST_CPU_PER_STATE == 6.8 / 1000 and R.P2_CPU_PER_STATE == 5.6 / 1000
    assert TH.START == (0.0, 0.0, 1.0)


def test_inherited_files_match_rung17c_verdict_commit():
    R.check_inherited()


def test_b3_reproduces_rung17c_block0_whole_checkpoint():
    """b = 3 passed explicitly gives rung 17c's block 0 of T seed 2000: every checkpoint array equal to rung 17c's own
    run_block, and mean g, rows and the immigrant log equal to the saved rung-17c checkpoint."""
    a = TH.run_block("T", 2000, TH.new_run(), 3.0)
    b = E.run_block("T", 2000, E.new_run())
    _same(a, b)
    saved = np.load(Path.home() / "simulation_results" / "ir_rung17c" / "T_2000.npz")
    np.testing.assert_array_equal(a["mean_g"][:E.BLOCK], saved["mean_g"][:E.BLOCK])
    np.testing.assert_array_equal(a["rows"], saved["rows"][:len(a["rows"])])
    np.testing.assert_array_equal(a["imm"], saved["imm"][:len(a["imm"])])


def test_b_reaches_every_model_call(monkeypatch):
    seen = []
    orig = TH.M.run_sp

    def spy(*args, **kw):
        seen.append(kw["b"])
        return orig(*args, **kw)

    monkeypatch.setattr(TH.M, "run_sp", spy)
    run = TH.run_block("T", 7, TH.new_run(SHORT), 2.0, block=BLK, states=SHORT)
    TH.run_block("T", 7, run, 2.0, block=BLK, states=SHORT)
    TH.run_mixed(5000, 1.5, states=50)
    TH.run_pure("C", 5020, 1.25, states=600)
    assert seen and seen[:-2] == [2.0] * (len(seen) - 2) and seen[-2:] == [1.5, 1.25]
    assert all(s == 2.0 for s in seen[:-2]) and len(seen) >= 2 * BLK // TH.IMM_EVERY


def test_b_changes_the_run():
    a = TH.run_block("T", 11, TH.new_run(SHORT), 3.0, block=BLK, states=SHORT)
    b = TH.run_block("T", 11, TH.new_run(SHORT), 1.5, block=BLK, states=SHORT)
    assert not np.array_equal(a["rows"][:, 9], b["rows"][:, 9]) or not np.array_equal(a["mean_g"], b["mean_g"])


_CHILD = """
import sys, numpy as np
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import threshold as TH
d = np.load(sys.argv[1]); run = TH.from_arrays(d)
while run["next_block"] < 3 and run["extinct_at"] < 0:
    TH.run_block(sys.argv[3], int(sys.argv[4]), run, float(sys.argv[5]), block=1000, states=3000)
np.savez(sys.argv[2], **TH.to_arrays(run))
"""


@pytest.mark.parametrize("arm,b,cont", [("T", 2.0, False), ("X", 2.5, False), ("T", 1.5, True)])
def test_fresh_process_restart(tmp_path, arm, b, cont):
    def start():
        if not cont:
            return TH.new_run(SHORT)
        src = TH.run_block("T", 2001, TH.new_run(SHORT), 3.0, block=BLK, states=SHORT)
        return TH.continuation(src["state"], SHORT)

    whole = start()
    for _ in range(3):
        TH.run_block(arm, 4321, whole, b, block=BLK, states=SHORT)
    part = TH.run_block(arm, 4321, start(), b, block=BLK, states=SHORT)
    p0, p1 = tmp_path / "a.npz", tmp_path / "b.npz"
    np.savez(p0, **TH.to_arrays(part))
    subprocess.run([sys.executable, "-c", _CHILD, str(p0), str(p1), arm, "4321", str(b)], cwd=REPO, check=True,
                   env={"PYTHONPATH": str(REPO), "PATH": "/usr/bin:/bin", "OMP_NUM_THREADS": "1"})
    _same(whole, TH.from_arrays(np.load(p1)))


def test_continuation_starts_from_the_state():
    src = TH.run_block("T", 2002, TH.new_run(SHORT), 3.0, block=BLK, states=SHORT)
    run = TH.continuation(src["state"], SHORT)
    assert run["next_block"] == 0 and run["state"] is src["state"]
    TH.run_block("T", 4000, run, 2.0, block=BLK, states=SHORT)
    assert run["imm"][0, 0] == 200 and run["imm"][0, 1] == 0      # first immigrant at the continuation's state 200
    with pytest.raises(ValueError):
        TH.continuation(None, SHORT)


def test_p2_sources_are_first_100_held_in_seed_order():
    s = R.p2_sources()
    assert len(s) == 100 and s == sorted(s) and s[:10] == list(range(2000, 2010))


def _run(mean_g, extinct_at=-1, n=320):
    states = len(mean_g)
    rows = np.zeros((states // 100, 10))
    rows[:, 0] = np.arange(100, states + 1, 100)
    rows[:, 9] = n
    return dict(mean_g=np.asarray(mean_g, np.float32), extinct_at=extinct_at, rows=rows, cpu_s=1.0)


def test_p2_lasts_measure():
    S = 5000
    assert R.p2_summary(_run(np.ones(S)), S)["lasts"]
    g = np.ones(S); g[2000:3200] = 0.0                              # w dips below 0.5 and comes back
    r = R.p2_summary(_run(g), S)
    assert not r["lasts"] and r["first_fall"] is not None and r["recovered_after_fall"]
    g = np.ones(S); g[1500:2700] = 0.0; g[3500:] = 0.0              # recovers once, then falls for good
    r = R.p2_summary(_run(g), S)
    assert r["recovered_after_fall"] and not r["above_floor_at_end"]
    g = np.ones(S); g[2000:] = 0.0                                  # never recovers
    assert not R.p2_summary(_run(g), S)["recovered_after_fall"]
    g = np.ones(S); g[-100:] = 0.4                                  # last 100 states below the floor, w still high
    assert not R.p2_summary(_run(g), S)["lasts"]
    g = np.ones(S); g[3000:] = np.nan
    r = R.p2_summary(_run(g, extinct_at=3000), S)
    assert r["extinct"] and not r["lasts"]


def test_classifications_at_the_bars():
    assert R.classify_p1(20, 0) == "fails to arise" and R.classify_p1(21, 100) == "undecided"
    assert R.classify_p1(80, 90) == "arises" and R.classify_p1(80, 89) == "undecided"
    assert R.classify_p1(79, 100) == "undecided"
    assert R.classify_p2(20) == "fails to last" and R.classify_p2(21) == "undecided"
    assert R.classify_p2(79) == "undecided" and R.classify_p2(80) == "lasts"


def test_verdicts():
    assert R.verdict_c1(True, False, "fails to arise", 0, 0) == "incomplete, no verdict"
    assert R.verdict_c1(False, True, "fails to arise", 0, 0) == "inconclusive"
    assert R.verdict_c1(False, False, "fails to arise", 6, 0) == "inconclusive"
    assert R.verdict_c1(False, False, "fails to arise", 5, 5) == "supported"
    assert R.verdict_c1(False, False, "arises", 0, 0) == "contradicted"
    assert R.verdict_c1(False, False, "undecided", 0, 0) == "undecided"
    ok = {"3": 0, "1.5": 0, "1.25": 0}
    f = {"1.5": "fails to last", "1.25": "fails to last"}
    assert R.verdict_c2(False, False, 90, f, ok) == "supported"
    assert R.verdict_c2(False, False, 89, f, ok) == "inconclusive"
    assert R.verdict_c2(False, False, 95, f, dict(ok, **{"3": 6})) == "inconclusive"
    assert R.verdict_c2(False, False, 95, {"1.5": "fails to last", "1.25": "lasts"}, ok) == "contradicted"
    assert R.verdict_c2(False, False, 95, {"1.5": "fails to last", "1.25": "undecided"}, ok) == "undecided"
    assert R.verdict_c2(True, False, 95, f, ok) == "incomplete, no verdict"
    assert R.verdict_c2(False, True, 95, f, ok) == "inconclusive"


def test_wilson():
    lo, hi = R.wilson(20, 100)
    assert abs(lo - 0.133) < 0.002 and abs(hi - 0.289) < 0.002
    assert abs(R.wilson(0, 100)[0]) < 1e-12


def test_budget_rule():
    S1 = {"2_T": [dict(extinct=False, established=False, cpu_s=3600.0, last_state=300_000)],
          "2_X": [dict(extinct=False, established=False, cpu_s=3600.0, last_state=300_000),
                  dict(extinct=False, established=True, cpu_s=0.0, last_state=300_000),
                  dict(extinct=True, established=False, cpu_s=0.0, last_state=1000)]}
    S2 = {"3": [dict(extinct=False, observed_to=200_000, cpu_s=7200.0)]}
    r = R.budget_rule(S1, S2, 300_000)
    rest = 300_000
    own = 3600.0 / 300_000                                         # each non-established living run at its own rate
    missing = len(R.p2_jobs()) - 1
    exp = (3600 * 2 + 7200 + rest * (own + own + R.EST_CPU_PER_STATE)
           + missing * R.P2_STATES * R.P2_CPU_PER_STATE) / 3600
    assert abs(r["projected_total_cpu_h"] - exp) < 1e-9 and r["budget_stop"] == (exp > 250)


def test_user_stop_halts_jobs(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "DATA", tmp_path)
    monkeypatch.setattr(R, "RAW", tmp_path / "raw")
    (tmp_path / "user_stop.json").write_text("{}")
    out = R._job(1, 2.0, "T", 3000, 3, False)
    assert "block 0" in out and not R.ckpt_path(1, 2.0, "T", 3000).exists()
    with pytest.raises(RuntimeError):
        R.run_jobs([])


def test_stage_gates(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "DATA", tmp_path)
    monkeypatch.setattr(R, "RAW", tmp_path / "raw")
    for st in ("look", "seg2", "budget", "seg3"):
        with pytest.raises(RuntimeError):
            R.main(st)


def test_checkpoint_from_other_code_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "RAW", tmp_path)
    run = TH.new_run(R.P1_STATES)
    p = R.ckpt_path(1, 2.0, "T", 3000)
    np.savez_compressed(p, code_sha="0000", **TH.to_arrays(run))
    with pytest.raises(RuntimeError):
        R.load_run(1, 2.0, "T", 3000)


def test_budget_check_is_not_repeated(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "DATA", tmp_path)
    (tmp_path / "budget.json").write_text("{}")
    with pytest.raises(RuntimeError):
        R.stage_budget()


def test_budget_rule_counts_part_b():
    S1 = {"2_T": [dict(extinct=True, established=False, cpu_s=0.0, last_state=10)]}
    a = R.budget_rule(S1, {}, 300_000)["cpu_h_spent"]
    b = R.budget_rule(S1, {}, 300_000, extra_s=3600.0)["cpu_h_spent"]
    assert abs(b - a - 1.0) < 1e-12
