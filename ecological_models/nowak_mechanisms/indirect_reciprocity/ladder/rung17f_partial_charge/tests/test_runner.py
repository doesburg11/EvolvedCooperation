"""Tests for rung 17f's runner (run_charge.py): job lists, verdict rules, census, identity."""

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17f_partial_charge import run_charge as RC

MV0 = [0.0] * 6


def _p1(n, est, ext=0, mv=None):
    return [dict(established=i < est, extinct=i < ext, mv=mv or [1.0, 0.0, 1.0, 0.0, 1.0, 1.0]) for i in range(n)]


def _p2(n, lasts, ext=0, mv=None):
    return [dict(lasts=i < lasts, extinct=i >= n - ext, mv=mv or [1.0, 0.0, 1.0, 0.0, 1.0, 1.0]) for i in range(n)]


PB = dict(unpaid_share=0.0)


def _res(est_T, est_X, lasts, **kw):
    a = dict(p1_finished=True, p2_finished=True, budget_stop=False, user_stop=False)
    a.update(kw)
    return RC.share_result(_p1(100, est_T), _p1(50, est_X), _p2(100, lasts), PB, **a)


def test_job_lists():
    p1, p2 = RC.p1_jobs(), RC.p2_jobs()
    assert len(p1) == len(RC.SHARES) * (100 + 50) and len(set(p1)) == len(p1)
    assert len(p2) == len(RC.SHARES) * 100 and len(set(p2)) == len(p2)
    assert {j[2] for j in p1} == {"T", "X"} and {j[2] for j in p2} == {"M"}
    assert sum(1 for j in p1 if j[2] == "X" and j[1] == 0.6) == 50


def test_go_needs_most_established_x_clean_and_lasting():
    assert _res(51, 0, 80)["go"]
    assert not _res(50, 0, 80)["go"]              # 50 is not most
    assert not _res(60, 6, 80)["go"]              # X never in 44 of 50 < 45
    assert _res(60, 5, 80)["go"]
    assert not _res(60, 0, 79)["go"]              # lasting below 80


def test_classifications():
    r = _res(20, 0, 20)
    assert r["part1"] == "fails to arise" and r["part2"] == "fails to last"
    r = _res(80, 5, 80)
    assert r["part1"] == "arises" and r["part2"] == "lasts"
    assert _res(80, 6, 50)["part1"] == "undecided" and _res(80, 6, 50)["part2"] == "undecided"


def test_invalid_and_stops():
    a = dict(p1_finished=True, p2_finished=True, budget_stop=False, user_stop=False)
    r = RC.share_result(_p1(100, 90, ext=6), _p1(50, 0), _p2(100, 90), PB, **a)
    assert r["part1"] == "invalid" and not r["go"] and not r["complete"]
    r = RC.share_result(_p1(100, 90), _p1(50, 0), _p2(100, 90, ext=6), PB, **a)
    assert r["part2"] == "invalid" and not r["go"]
    r = RC.share_result(_p1(100, 90), _p1(50, 0), _p2(100, 90), dict(unpaid_share=0.02), **a)
    assert r["part1"] == r["part2"] == "invalid"
    r = RC.share_result(_p1(100, 90, mv=[1.0, 0.02, 0.98, 0, 1, 1]), _p1(50, 0), _p2(100, 90), PB, **a)
    assert r["part1"] == "invalid"
    assert _res(90, 0, 90, budget_stop=True, p1_finished=False)["part1"] == "inconclusive"
    assert _res(90, 0, 90, user_stop=True, p1_finished=False)["part1"] == "incomplete"
    assert _res(90, 0, 90, user_stop=True, p2_finished=False)["part2"] == "incomplete"
    assert not _res(90, 0, 90, user_stop=True, p1_finished=False)["go"]


def test_go_verdict():
    ok, no = _res(60, 0, 90), _res(10, 0, 90)
    bad = _res(90, 0, 90, budget_stop=True, p1_finished=False)
    per = {RC._fs(f): no for f in RC.SHARES}
    assert RC.go_verdict(per) == "NO-GO"
    per[RC._fs(0.5)] = ok                          # the reported share does not count
    assert RC.go_verdict(per) == "NO-GO"
    per[RC._fs(0.7)] = ok
    assert RC.go_verdict(per) == "GO"
    per = {RC._fs(f): no for f in RC.SHARES}
    per[RC._fs(0.6)] = bad
    assert RC.go_verdict(per) == "inconclusive"
    per[RC._fs(0.8)] = ok
    assert RC.go_verdict(per) == "GO"


def test_census_window_and_extinction():
    rows = np.zeros((6, 10))
    rows[:, 0] = [100_100, 150_000, 200_000, 200_100, 250_000, 300_000]
    rows[:, 9] = [10, 20, 30, 40, 50, 60]
    run = dict(rows=rows, extinct_at=-1)
    assert RC.census(run, (200_000, 300_000)) == pytest.approx(50.0)
    run = dict(rows=rows, extinct_at=250_000)
    assert RC.census(run, (200_000, 300_000)) == pytest.approx(40.0)
    run = dict(rows=rows, extinct_at=150_000)
    assert RC.census(run, (200_000, 300_000)) is None


def test_unpaid_share():
    assert RC.unpaid_share([MV0, MV0]) == 0.0
    assert RC.unpaid_share([[2.0, 0.1, 0, 0, 0, 0], [2.0, 0.1, 0, 0, 0, 0]]) == pytest.approx(0.05)


def test_identity():
    RC.check_inherited()
    assert RC.code_sha() == RC.code_sha() and len(RC.code_sha()) == 16
    assert RC._fs(0.8) == "f080" and RC._fs(0.5) == "f050"


def test_job_saves_and_resumes(tmp_path, monkeypatch):
    """One Part 1 block, saved and reloaded, then a second block equals two blocks run in one go."""
    monkeypatch.setattr(RC, "RAW", tmp_path)
    monkeypatch.setattr(RC, "DATA", tmp_path)
    RC._job(1, 0.7, "T", 6000, 1, False)
    RC._job(1, 0.7, "T", 6000, 2, True)
    a = RC.load_run(1, 0.7, "T", 6000, must_exist=True)
    run = RC.CR.new_run(RC.P1_STATES)
    run["mv"] = np.zeros(RC.MM.NMV)
    for _ in range(2):
        run = RC.CR.run_block("T", 6000, run, True, 0.7)
    np.testing.assert_array_equal(a["mean_g"], run["mean_g"])
    np.testing.assert_array_equal(a["mv"], run["mv"])
    assert a["next_block"] == 2


def test_budget_rule():
    S1 = [[dict(cpu_s=3600.0, last_state=300_000, extinct=False)] * 10]
    r = RC.budget_rule(S1, [[dict(cpu_s=3600.0)]], 0.0)
    assert r["cpu_h_spent"] == pytest.approx(11.0)
    assert r["projected_total_cpu_h"] == pytest.approx(21.0) and not r["budget_stop"]
    S1 = [[dict(cpu_s=3600.0 * 30, last_state=300_000, extinct=False)] * 10]
    assert RC.budget_rule(S1, [], 0.0)["budget_stop"]
    S1 = [[dict(cpu_s=3600.0 * 30, last_state=100_000, extinct=True)] * 10]
    assert RC.budget_rule(S1, [], 0.0)["projected_total_cpu_h"] == pytest.approx(300.0)
