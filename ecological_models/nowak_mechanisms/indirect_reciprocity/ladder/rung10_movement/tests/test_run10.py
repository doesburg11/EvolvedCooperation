"""Tests for the rung-10 runner (spatial validation added). Copied from the rung-9 runner tests: frozen design, validation on small real runs (variable population, extinction),
corruption tests, endpoint indexing, verdict with extinction, watcher and one attempt (as rung 8)."""

import inspect
import math
import time

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung10_movement import run as R


def test_frozen_design():
    assert len(R.jobs()) == 200 and R.SEEDS == tuple(range(4800, 4900)) and R.GENS == 4000
    assert R.MEMORY is True and R.LAUNCH_MAX_CPU_H == 200.0 and R.LAM == 0.5 and R.KAPPA == 4.0
    assert (R.G_END, R.WIN) == (1000, (3001, 4000)) and (R.P_EMP, R.R_REP, R.STEP) == (0.75, 0.5, "10")
    assert R.CONDITIONS == {"main": (0.001, (0.1, 0.8, 0.1), ("test", "shuffled"))}
    assert (R.N, R.K, R.B_, R.C_, R.S_) == (2000, 10, 3.0, 1.0, 0.1) and (R.FOOD, R.FOOD_F) == (2000, 1.0)
    assert (R.STARVE, R.THETA, R.FREE_SPACE) == (True, 1.0, True)
    assert (R.SPACE, R.GRID, R.RADIUS) == (True, (50, 40), 1)
    assert (R.Q, R.O, R.E, R.A) == (0.8, 0.5, 0.1, 0.02) and (R.T_MIN, R.SH_MAX) == (80, 20)
    assert R.BENCH_SEED not in R.SEEDS and R.BUDGET_CPU_H == 320.0 and R.DATA == R.HERE / "data"
    for f in (R.run_one, R.benchmark):
        src = inspect.getsource(f)
        for kw in ("free_space=FREE_SPACE", "kappa=KAPPA", "theta=THETA", "food=FOOD", "lam=LAM", "memory=MEMORY",
                   "r=R_REP", "space=SPACE"):
            assert kw in src, (f, kw)
    assert "rung10_movement import model" in inspect.getsource(R.run_one)


def _small(monkeypatch, tmp_path, seeds=(4400, 4401), N=60, FOOD=60, GENS=30, G_END=10, WIN=(11, 30), GRID=(10, 6)):
    for k, v in dict(N=N, FOOD=FOOD, GENS=GENS, G_END=G_END, WIN=WIN, SEEDS=seeds, DATA=tmp_path, GRID=GRID).items():
        monkeypatch.setattr(R, k, v)
    (tmp_path / "heartbeats").mkdir(exist_ok=True)
    (tmp_path / "runs").mkdir(exist_ok=True)
    out = [R.run_one(j) for j in R.jobs()]
    rows = [o[0] for o in out]
    keys = [(r["condition"], r["arm"], r["seed"]) for r in rows]
    return rows, dict(zip(keys, [o[1] for o in out])), dict(zip(keys, [o[2] for o in out]))


def _rejects(rows, counts, audits):
    with pytest.raises(ValueError):
        R.validate(rows, counts, audits)


def test_validate_accepts_shrink_grow_and_rejects_corruption(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path, FOOD=25)
    R.validate(rows, counts, audits)
    ns = np.concatenate([np.asarray(c)[:, 2] for c in counts.values()])
    assert (ns < 60).any() and len(set(ns.tolist())) > 3          # the population really varies
    au0 = np.concatenate([np.asarray(a) for a in audits.values()])
    assert (au0[:, 51] < au0[:, 50]).any()                          # budget-limited: slots stay empty
    assert au0[:, 57:60].sum() > 0 and au0[:, 63].sum() > 0         # skipped turns and moves occur
    assert all(r["check_mismatch"] == 0 for r in rows)
    for field, delta in (("coop_window", 0.01), ("observations", 1e12), ("encounters", -1), ("consult_alld", 1),
                         ("g1_allc_intends", -10), ("mutants_total", 1), ("disc_turns", 10), ("allc_intends", 10),
                         ("first_below_05", 3), ("win_mean_n", 1.0), ("min_n", 1), ("births_total", 1),
                         ("carried_pairs", 2), ("extinct_at", 5), ("skips_total", 1), ("moves_total", 1),
                         ("g1_disc_turns", 1), ("radius", 1)):
        bad = [dict(r) for r in rows]
        bad[0][field] += delta
        _rejects(bad, counts, audits)
    _rejects(rows[1:], counts, audits)
    k = next(iter(audits))
    T = len(np.asarray(audits[k]))

    def corrupt(col, row=3, delta=1, target="audit"):
        a2, c2 = dict(audits), dict(counts)
        if target == "audit":
            a2[k] = np.asarray(a2[k]).copy()
            a2[k][row, col] += delta
        else:
            c2[k] = np.asarray(c2[k]).copy()
            c2[k][row, col] += delta
        _rejects(rows, c2, a2)
    corrupt(9)                       # encounters + skips not k x n
    au_ = np.asarray(audits[k])
    gs = int(np.nonzero(au_[:, 57:60].sum(1) > 0)[0][0])
    corrupt(58, row=gs)              # skipped DISC turns changed: k x n broken
    a2 = dict(audits)
    a2[k] = au_.copy()
    a2[k][gs, 9] += 1
    c_ = int(np.argmax(a2[k][gs, 57:60])) + 57
    a2[k][gs, c_] -= 1               # an encounter in place of a skip (total kept): exposures no longer match
    _rejects(rows, counts, a2)
    rs = np.nonzero(au_[:, 58] >= R.K)[0]
    rs = rs[rs > 0]
    a2 = dict(audits)                # move one DISC skip between two transitions, encounters adjusted (totals kept)
    a2[k] = au_.copy()
    r1 = int(rs[0])
    r2 = r1 + 1 if r1 + 1 < len(au_) else r1 - 1
    a2[k][r1, 58] -= 1
    a2[k][r1, 9] += 1
    a2[k][r2, 58] += 1
    a2[k][r2, 9] -= 1
    _rejects(rows, counts, a2)
    for fld, val in (("helps", None), ("assort_coop_win", 42.0), ("isolates_win", -42.0)):
        bad = [dict(x) for x in rows]
        bad[0][fld] = bad[0]["encounters"] if val is None else val
        _rejects(bad, counts, audits)
    gb = int(np.nonzero(au_[:, 52] > 0)[0][0])
    corrupt(60, row=gb)              # placement tiers no longer sum to the births
    corrupt(63, row=gb, delta=10**6) # more moves than individuals
    corrupt(32)                      # an unfunded birth (fh row unfunded, ALLC)
    corrupt(52)                      # births column != births
    corrupt(51, delta=-1000)         # sum B below births: births beyond the budget
    corrupt(50, delta=-1)            # free slots wrong
    corrupt(47)                      # n before wrong
    corrupt(2, target="counts")      # a wrong stored n
    corrupt(56)                      # empty-slot column
    corrupt(40)                      # food not summing to F
    corrupt(46)                      # unfunded birth with a starved parent
    corrupt(10, delta=-1)            # survivor count wrong
    au = np.asarray(audits[k])
    cn = np.asarray(counts[k])
    pop = np.c_[cn[:-1, 1], cn[:-1, 2] - cn[:-1, 0] - cn[:-1, 1], cn[:-1, 0]]     # ALLC, DISC, ALLD
    g0 = int(np.nonzero((pop[:, 0] == 0) & (au[:, 41] > 0))[0][0])              # ALLC absent, DISC fed
    a2 = dict(audits)
    a2[k] = au.copy()
    a2[k][g0, 40] += 1
    a2[k][g0, 41] -= 1                                                       # food to an absent strategy, total kept
    _rejects(rows, counts, a2)
    g1 = int(np.nonzero(au[:, 44] > 0)[0][0])                                # a generation with starved DISC
    a2 = dict(audits)
    a2[k] = au.copy()
    a2[k][g1, 31 + 6 + 1] = 0                                                # DISC barred 0 despite starvation
    _rejects(rows, counts, a2)
    a2 = dict(audits)
    a2[k] = au.copy()
    a2[k][3, 31 + 6 + 1] = a2[k][3, 13 + 6 + 0] + 1                          # barred above zero-birth DISC
    _rejects(rows, counts, a2)
    r = rows[0]
    act = np.asarray(counts[(r["condition"], r["arm"], r["seed"])])[:-1, 2]
    bad = [dict(x) for x in rows]
    enc_ = np.asarray(audits[(r["condition"], r["arm"], r["seed"])])[:, 9]
    bad[0]["observations"] = int((enc_ * (act - 2)).sum()) + 1                # above the encounter-based bound
    bad[0]["flips"] = 0
    _rejects(bad, counts, audits)
    c2 = dict(counts)
    c2[k] = np.asarray(c2[k]).astype(float)
    _rejects(rows, c2, audits)
    assert T == R.GENS


def _find_late_extinction(monkeypatch, tmp_path):
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung10_movement import model
    for seed in range(200, 400):
        x = model.run(R.Q, R.O, R.E, R.A, 0.001, R.MAIN, 0, seed, gens=60, n=25, pe=R.P_EMP, r=R.R_REP,
                      memory=True, lam=R.LAM, kappa=R.KAPPA, food=2, starve=True, theta=R.THETA, free_space=True,
                      space=True, grid=(5, 5))[10]
        if x > 3:
            return seed, x
    raise AssertionError("no late extinction found")


def test_extinction_full_path_fails_both_endpoints(monkeypatch, tmp_path):
    seed, x = _find_late_extinction(monkeypatch, tmp_path)
    rows, counts, audits = _small(monkeypatch, tmp_path, seeds=(seed,), N=25, FOOD=2, GENS=60, G_END=x - 2,
                                  WIN=(x - 1, 60), GRID=(5, 5))
    R.validate(rows, counts, audits)
    t = next(r for r in rows if r["arm"] == "test")
    assert t["extinct_at"] == x and t["coop_g500"] is not None and t["coop_window"] is None
    monkeypatch.setattr(R, "T_MIN", 1)
    monkeypatch.setattr(R, "SH_MAX", 1)
    _, tj, _, _ = R.verdict(rows)
    assert tj == 0                                                # extinct after G_END: still fails
    k = (t["condition"], "test", seed)
    a2 = dict(audits)
    a2[k] = np.asarray(a2[k]).copy()
    a2[k][x, 9] = 1                                               # a non-zero inactive row
    _rejects(rows, counts, a2)
    c2 = dict(counts)
    c2[k] = np.asarray(c2[k]).copy()
    c2[k][x + 1] = (0, 1, 5)                                      # an active state after the marker
    _rejects(rows, c2, audits)
    bad = [dict(r) for r in rows]
    next(r for r in bad if r["arm"] == "test")["extinct_at"] = -1  # marker removed
    _rejects(bad, counts, audits)


def test_endpoint_indexing():
    c = np.zeros((4001, 3), np.int64)
    c[:, 2] = 100
    c[:, 0] = 50                                                  # share 0.5 everywhere
    c[1000, 0] = 10                                               # state 1,000: 0.9
    c[3001:4001, 0] = 0                                           # window 3,001-4,000: 1.0
    g, w, _ = R.endpoints(c)
    assert g == 0.9 and w == 1.0
    c[3000, 0] = 100
    assert R.endpoints(c)[1] == 1.0                               # state 3,000 outside the window
    c[4000, 2] = 0
    assert R.endpoints(c)[1] is None                              # an empty state in the window: undefined


def test_verdict_rules():
    def rows_for(test, sh, ext=()):
        rr = [dict(condition="main", arm="test", seed=s, coop_g500=a, coop_window=b, check_mismatch=0,
                   sanity_violations=0, extinct_at=(3500 if i in ext else -1))
              for i, (s, (a, b)) in enumerate(zip(R.SEEDS, test))]
        rr += [dict(condition="main", arm="shuffled", seed=s, coop_g500=a, coop_window=b, check_mismatch=0,
                    sanity_violations=0, extinct_at=-1) for s, (a, b) in zip(R.SEEDS, sh)]
        return rr
    good, bad = (0.9, 0.9), (0.01, 0.01)
    assert R.verdict(rows_for([good] * 80 + [bad] * 20, [bad] * 100))[0] == "MET"
    assert R.verdict(rows_for([good] * 79 + [bad] * 21, [bad] * 100))[0] == "NOT MET"
    assert R.verdict(rows_for([good] * 100, [good] * 21 + [bad] * 79))[0] == "NOT MET"
    assert R.verdict(rows_for([good] * 80 + [bad] * 20, [bad] * 100, ext=(0,)))[0] == "NOT MET"
    assert R.verdict(rows_for([good] * 80 + [(None, None)] * 20, [(None, None)] * 100))[0] == "MET"


def test_summaries_run(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path, FOOD=25, GENS=110, WIN=(11, 110))
    d = R.describe(rows)
    x = R.extra_summaries(rows, counts, audits)
    assert d["main_test"]["runs"] == 2 and x["test"]["unfunded_births_alld"] == 0
    assert 0 <= x["test"]["empty_share_of_capacity"] <= 1 and x["test"]["generations_budget_limited"] > 0
    assert 0 <= x["test"]["skipped_turn_share"] <= 1 and abs(sum(x["test"]["placement_tier_shares_r1_r2_any"]) - 1) < 1e-9
    assert x["test"]["assort_coop_focal_window"] is not None


def test_one_attempt(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "DATA", tmp_path)
    monkeypatch.setattr(R, "git_state", lambda: ("abc", True))
    (tmp_path / "rung10.attempt").write_text("x")
    with pytest.raises(SystemExit):
        R.main()


_REAL_RUN_ONE = R.run_one


def _flaky(job):
    if job[2] == 4401 and job[1] == "shuffled":
        raise RuntimeError("boom")
    return _REAL_RUN_ONE(job)


def _bad(job):
    raise ValueError("stored-view check failed")


def _sleep_after_heartbeat(job):
    hb = R._hb_path(job)
    hb.write_text("0 0.0\n")
    time.sleep(30)
    return _REAL_RUN_ONE(job)


def _sleep_without_heartbeat(job):
    time.sleep(30)
    return _REAL_RUN_ONE(job)


def _stage(monkeypatch, tmp_path, run_one=None, budget=None, stall=None):
    if stall is not None:
        monkeypatch.setattr(R, "STALL_S", stall)
    monkeypatch.setattr(R, "POLL_S", 0.5)
    for k, v in dict(N=40, FOOD=40, GENS=20, G_END=5, WIN=(11, 20), SEEDS=(4400, 4401), DATA=tmp_path, WORKERS=2, GRID=(8, 5)).items():
        monkeypatch.setattr(R, k, v)
    monkeypatch.setattr(R, "git_state", lambda: ("abc", True))
    monkeypatch.setattr(R, "benchmark", lambda: (1.0, 0.0))
    if run_one is not None:
        monkeypatch.setattr(R, "run_one", run_one)
    if budget is not None:
        monkeypatch.setattr(R, "BUDGET_CPU_H", budget)
    return R.main()


def test_stage_completes_and_keeps_per_run_files(monkeypatch, tmp_path):
    res = _stage(monkeypatch, tmp_path)
    assert res["verdict"] in ("MET", "NOT MET") and len(list((tmp_path / "runs").glob("*.npz"))) == 4


def test_failing_run_stops_with_no_verdict_and_keeps_outputs(monkeypatch, tmp_path):
    res = _stage(monkeypatch, tmp_path, run_one=_flaky)
    assert res["verdict"].startswith("NO VERDICT (stopped") and "boom" in res["verdict"]
    assert (tmp_path / "rung10_summary.json").exists() and len(list((tmp_path / "runs").glob("*.npz"))) >= 1


def test_check_failure_is_invalid(monkeypatch, tmp_path):
    res = _stage(monkeypatch, tmp_path, run_one=_bad)
    assert res["verdict"].startswith("INVALID") and "check failed" in res["verdict"]


def test_budget_stop(monkeypatch, tmp_path):
    res = _stage(monkeypatch, tmp_path, budget=1e-9)
    assert res["verdict"].startswith("NO VERDICT (stopped: stage passed")


def test_stale_heartbeat_stops(monkeypatch, tmp_path):
    t0 = time.time()
    res = _stage(monkeypatch, tmp_path, run_one=_sleep_after_heartbeat, stall=2.0)
    assert res["verdict"].startswith("NO VERDICT (stopped") and "heartbeat" in res["verdict"]
    assert time.time() - t0 < 25 and (tmp_path / "rung10_summary.json").exists()


def test_no_first_heartbeat_stops(monkeypatch, tmp_path):
    t0 = time.time()
    res = _stage(monkeypatch, tmp_path, run_one=_sleep_without_heartbeat, stall=2.0)
    assert res["verdict"].startswith("NO VERDICT (stopped") and "no progress" in res["verdict"]
    assert time.time() - t0 < 25


def test_watcher_exception_stops_and_writes_summary(monkeypatch, tmp_path):
    calls = {"n": 0}
    real_wait = R.wait

    def bad_wait(*a, **k):
        calls["n"] += 1
        if calls["n"] > 1:
            raise RuntimeError("watcher broke")
        return real_wait(*a, **k)

    monkeypatch.setattr(R, "wait", bad_wait)
    res = _stage(monkeypatch, tmp_path)
    assert res["verdict"].startswith("NO VERDICT (stopped: watcher interrupted")
    assert (tmp_path / "rung10_summary.json").exists()




def test_refuses_non_fork(monkeypatch):
    import multiprocessing
    monkeypatch.setattr(multiprocessing, "get_start_method", lambda: "spawn")
    with pytest.raises(SystemExit, match="forked"):
        R.main()




def test_launch_gate(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "DATA", tmp_path)
    monkeypatch.setattr(R, "git_state", lambda: ("abc", True))
    monkeypatch.setattr(R, "benchmark", lambda: (1.0, 200.5))
    with pytest.raises(SystemExit, match="not launched"):
        R.main()
    assert not (tmp_path / "rung10.attempt").exists()


