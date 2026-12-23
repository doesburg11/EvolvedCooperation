"""Tests for rung 17e's runner (run_moved.py)."""

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as RD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit import model as MM
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit import moved_run as MR
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit import run_moved as R


def test_registered_constants():
    assert R.P1_SEEDS == tuple(range(6000, 6100)) and R.P1_ARMS == ("T", "X")
    assert R.P2_ARMS == {"R": False, "M": True} and R.P2_N == 100 and R.P2_SEED0 == 4000
    assert (R.P1_STATES, R.P2_STATES) == (600_000, 200_000)
    assert R.MIX_SEEDS == tuple(range(8000, 8020)) and R.PURE_C_SEEDS == tuple(range(8020, 8030))
    assert R.PURE_D_SEEDS == tuple(range(8030, 8040))
    assert (R.GAIN_BOUND, R.UNPAID_MAX, R.C2_GAP, R.C2_CONTRA, R.C2_P) == (15.0, 0.01, 20, 5, 0.01)
    assert (R.X_WIN, R.T_WIN, R.M_WIN) == ((200_000, 300_000), (200_000, 300_000), (100_000, 200_000))
    assert R.BUDGET_CPU_H == 200.0 and R.BOOT == 10_000 and R.X_CENSUS_MIN == 90 and R.REF_MIN == 90
    assert R.P1_SEG_END == {"seg2": 15, "seg3": 30} and R.BLOCK == 20_000 and MR.B3 == 3.0


def test_inherited_files_match_rung17d_verdict_commit():
    R.check_inherited()


def test_arms_pass_the_moved_flag(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "RAW", tmp_path)
    monkeypatch.setattr(R, "DATA", tmp_path)
    seen = []

    def fake(arm, seed, run, moved, block=R.BLOCK, states=0):
        seen.append((arm, seed, moved, states))
        run["next_block"] += 1
        run["mv"] = run["mv"] + 1.0
        return run
    monkeypatch.setattr(R.MR, "run_block", fake)
    monkeypatch.setattr(R, "_p2_start", lambda i: MR.new_run(R.P2_STATES))
    R._job(1, "X", 6003, 1, False)
    R._job(2, "R", 7, 1, False)
    R._job(2, "M", 7, 1, False)
    assert seen == [("X", 6003, True, 600_000), ("T", 4007, False, 200_000), ("T", 4007, True, 200_000)]
    run = R.load_run(2, "M", 7, must_exist=True)          # mv persists in the checkpoint
    np.testing.assert_array_equal(run["mv"], np.ones(MM.NMV))


def test_mv_survives_a_real_block_restart(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "RAW", tmp_path)
    run = MR.new_run(3000)
    run["mv"] = np.zeros(MM.NMV)
    run = MR.run_block("T", 6000, run, True, block=1000, states=3000)
    R.save_run(1, "T", 6000, run)
    back = R.load_run(1, "T", 6000, must_exist=True)
    np.testing.assert_array_equal(back["mv"], run["mv"])
    np.testing.assert_array_equal(back["mean_g"], run["mean_g"])


def test_restart_keeps_cumulative_payments(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "RAW", tmp_path)
    a = MR.new_run(3000)
    a["mv"] = np.zeros(MM.NMV)
    dues = []
    for _ in range(2):
        a = MR.run_block("T", 6001, a, True, block=1000, states=3000)
        dues.append(a["mv"][0])
    assert 0 < dues[0] < dues[1]                         # sums accumulate over blocks (an overwrite would drop)
    b = MR.new_run(3000)
    b["mv"] = np.zeros(MM.NMV)
    b = MR.run_block("T", 6001, b, True, block=1000, states=3000)
    R.save_run(1, "T", 6001, b)
    b = MR.run_block("T", 6001, R.load_run(1, "T", 6001, must_exist=True), True, block=1000, states=3000)
    np.testing.assert_allclose(b["mv"], a["mv"], rtol=0, atol=1e-9)
    np.testing.assert_array_equal(b["mean_g"], a["mean_g"])


def test_census_cuts_at_extinction():
    rows = np.array([[s, 0, 0, 0, 0, 0, 0, 0, 0, 10.0 if s < 250_000 else 99.0] for s in range(100, 300_001, 100)])
    run = dict(extinct_at=250_000, rows=rows)
    assert R.census(run, (200_000, 300_000)) == 10.0


def test_finished_r_run_failing_last100_counts_toward_breach():
    S1, S2 = _S(95, 0)
    for r in S2["R"][:11]:
        r["lasts"], r["finished"] = False, True
    assert R.analyse(S1, S2, PB_OK, True, False, False, False)["C2"] == "invalid"


def test_checkpoint_from_other_code_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "RAW", tmp_path)
    run = MR.new_run(R.P1_STATES)
    np.savez_compressed(R.ckpt_path(1, "T", 6000), code_sha="0000", mv=np.zeros(MM.NMV), **MR.to_arrays(run))
    with pytest.raises(RuntimeError):
        R.load_run(1, "T", 6000)


def test_sign_test():
    assert R.sign_test(0, 0) == 1.0
    assert abs(R.sign_test(3, 0) - 0.125) < 1e-12
    assert abs(R.sign_test(20, 0) - 2 ** -20) < 1e-18
    assert abs(R.sign_test(1, 1) - 0.75) < 1e-12


def test_census_window():
    run = dict(extinct_at=-1, rows=np.array([[s, 0, 0, 0, 0, 0, 0, 0, 0, s / 1000] for s in range(100, 400_001, 100)]))
    assert abs(R.census(run, (200_000, 300_000)) - np.mean(np.arange(200_100, 300_001, 100) / 1000)) < 1e-9
    run["extinct_at"] = 150_000
    assert R.census(run, (200_000, 300_000)) is None


def _p2(i, lasts, extinct=False, fall=None, mv=(1.0, 0.0, 0, 0, 0, 0)):
    return dict(i=i, lasts=lasts, extinct=extinct, first_fall=fall, recovered_after_fall=False, n_mean=100.0,
                mv=list(mv), census=100.0)


def _p1(est, extinct=False, alive=True, census=95.0):
    return dict(established=est, extinct=extinct, mv=[1.0, 0, 0, 0, 0, 0], s_rise=None, s_E=None, max_w=0.1,
                census=census, alive_at_300k=alive, last_state=600_000, unbroken_since_E=False, last100=0.0)


PB_OK = dict(gate_passed=True)


def _S(r_l, m_l, t_est=5, x_est=0):
    R_ = [_p2(i, i < r_l, fall=None if i < r_l else 5000) for i in range(100)]
    M_ = [_p2(i, i < m_l, fall=None if i < m_l else 5000) for i in range(100)]
    T = [_p1(i < t_est) for i in range(100)]
    X = [_p1(i < x_est) for i in range(100)]
    return {"T": T, "X": X}, {"R": R_, "M": M_}


def test_verdicts_at_the_bars():
    a = R.analyse(*_S(95, 75), PB_OK, False, False, True, True)
    assert a["C2"] == "supported" and a["part2"]["gap"] == 20 and a["C1"] == "supported"
    assert R.analyse(*_S(95, 76), PB_OK, False, False, True, True)["C2"] == "undecided"
    assert R.analyse(*_S(95, 90), PB_OK, False, False, True, True)["C2"] == "contradicted"
    assert R.analyse(*_S(95, 99), PB_OK, False, False, True, True)["C2"] == "contradicted"
    assert R.analyse(*_S(95, 0, t_est=20), PB_OK, False, False, True, True)["C1"] == "supported"
    assert R.analyse(*_S(95, 0, t_est=21), PB_OK, False, False, True, True)["C1"] == "undecided"
    assert R.analyse(*_S(95, 0, t_est=80, x_est=10), PB_OK, False, False, True, True)["C1"] == "contradicted"
    assert R.analyse(*_S(95, 0, t_est=80, x_est=11), PB_OK, False, False, True, True)["C1"] == "undecided"


def test_validity_rules():
    assert R.analyse(*_S(89, 0), PB_OK, False, False, True, True)["C2"] == "invalid"       # R below 90
    S1, S2 = _S(95, 0)
    for r in S2["M"][:6]:
        r["extinct"] = True
    assert R.analyse(S1, S2, PB_OK, False, False, True, True)["C2"] == "invalid"
    S1, S2 = _S(95, 0)
    S2["M"][0]["mv"] = [1.0, 0.02, 0, 0, 0, 0]                                                # unpaid share 2/10,000
    assert R.analyse(S1, S2, PB_OK, False, False, True, True)["C2"] == "supported"
    S2["M"][0]["mv"] = [1.0, 1.01, 0, 0, 0, 0]                                                # 1.01 / 100 > 1%
    assert R.analyse(S1, S2, PB_OK, False, False, True, True)["C2"] == "invalid"
    S1, S2 = _S(95, 0)
    for r in S1["X"][:6]:
        r["extinct"] = True
    a = R.analyse(S1, S2, PB_OK, False, False, True, True)
    assert a["C1"] == "invalid" and a["C2"] == "supported"                                  # claims stand separately
    a = R.analyse(*_S(95, 0), dict(gate_passed=False), False, False, True, True)
    assert a["C1"] == a["C2"] == "invalid"


def test_stops():
    a = R.analyse(*_S(95, 0), PB_OK, False, True, False, True)                              # budget stop
    assert a["C1"] == "inconclusive" and a["C2"] == "supported"
    a = R.analyse(*_S(95, 0), PB_OK, True, False, False, True)                              # user stop, P2 done
    assert a["C1"] == "incomplete, no verdict" and a["C2"] == "supported"
    S1, S2 = _S(95, 0)
    S2["R"] = S2["R"][:50]                                                                   # user stop in Part 2
    a = R.analyse(S1, S2, PB_OK, True, False, False, False)
    assert a["C2"] == "incomplete, no verdict"
    S1, S2 = _S(95, 0)
    for r in S2["R"][:11]:                                                                   # 90 out of reach
        r["lasts"], r["first_fall"] = False, 5000
    assert R.analyse(S1, S2, PB_OK, True, False, False, False)["C2"] == "invalid"
    assert R.analyse({}, {}, None, True, False, False, False)["C1"] == "incomplete, no verdict"


def test_gain_rule():
    g = R.gain_rule([100.0] * 50, [95.0] * 95, 95, 1)
    assert g["reading"] == "no gain above about 15" and abs(g["interval"][1] - 5.0) < 1e-9
    assert R.gain_rule([120.0] * 50, [95.0] * 95, 95, 1)["reading"] == "gain not ruled out"
    assert R.gain_rule([100.0] * 50, [95.0] * 89, 89, 1)["reading"] == "no comparison"


def test_partB_gate():
    mix = [dict(share=0.3, due=1.0, unpaid=0.0)] * 20
    pure = [dict(kind="C", mean_n=96.0 + i % 3, extinct=False, due=1.0, unpaid=0.0) for i in range(10)] + \
           [dict(kind="D", mean_n=97.0 - i % 2, extinct=False, due=0.0, unpaid=0.0) for i in range(10)]
    for r in mix:
        r.setdefault("extinct", False)
    a = R.analyse_partB(dict(mix=mix, pure=pure))
    assert a["gate_passed"] and a["within_group_disadvantage"]
    pure2 = [dict(r, mean_n=r["mean_n"] + 20) if r["kind"] == "C" else r for r in pure]
    assert not R.analyse_partB(dict(mix=mix, pure=pure2))["gate_passed"]
    mix2 = [dict(r, unpaid=0.5) for r in mix]
    assert not R.analyse_partB(dict(mix=mix2, pure=pure))["gate_passed"]


def test_budget_rule():
    S1 = {"T": [dict(extinct=False, cpu_s=300.0, last_state=300_000)], "X": [dict(extinct=True, cpu_s=10.0, last_state=5)]}
    S2 = {"M": [dict(cpu_s=100.0)]}
    r = R.budget_rule(S1, S2, 50.0)
    assert abs(r["cpu_h_spent"] - 460 / 3600) < 1e-12
    assert abs(r["projected_total_cpu_h"] - (460 + 300.0) / 3600) < 1e-12 and not r["budget_stop"]


def test_user_stop_and_stage_gates(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "DATA", tmp_path)
    monkeypatch.setattr(R, "RAW", tmp_path / "raw")
    for st in ("seg2", "budget", "seg3"):
        with pytest.raises(RuntimeError):
            R.main(st)
    (tmp_path / "budget.json").write_text("{}")
    with pytest.raises(RuntimeError):
        R.stage_budget()
    (tmp_path / "user_stop.json").write_text("{}")
    out = R._job(1, "T", 6000, 3, False)
    assert "block 0" in out and not R.ckpt_path(1, "T", 6000).exists()
    with pytest.raises(SystemExit):
        R.main("seg2")
