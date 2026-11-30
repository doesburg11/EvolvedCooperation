"""Tests for the rung-6d2 runner: frozen design, validation on small real runs, verdict, one attempt."""

import math
import time

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung8_starvation import run as R


def test_frozen_design():
    assert len(R.jobs()) == 200 and R.SEEDS == tuple(range(4600, 4700)) and R.GENS == 4000
    assert R.MEMORY is True and R.LAUNCH_MAX_CPU_H == 200.0 and R.LAM == 0.5 and R.KAPPA == 1.0
    assert (R.G_END, R.WIN) == (1000, (3001, 4000)) and (R.P_EMP, R.R_REP, R.STEP) == (0.75, 0.5, "8")
    assert R.CONDITIONS == {"main": (0.001, (0.1, 0.8, 0.1), ("test", "shuffled"))}
    assert (R.N, R.K, R.B_, R.C_, R.S_) == (2000, 10, 3.0, 1.0, 0.1) and (R.FOOD, R.FOOD_F) == (2000, 1.0) and (R.STARVE, R.THETA) == (True, 1.0)
    assert "theta=THETA" in __import__("inspect").getsource(R.run_one) and "theta=THETA" in __import__("inspect").getsource(R.benchmark)
    assert "food=FOOD" in __import__("inspect").getsource(R.run_one) and "food=FOOD" in __import__("inspect").getsource(R.benchmark)
    assert (R.Q, R.O, R.E, R.A) == (0.8, 0.5, 0.1, 0.02) and (R.T_MIN, R.SH_MAX) == (80, 20)
    assert R.BENCH_SEED not in R.SEEDS and R.BUDGET_CPU_H == 320.0 and R.DATA == R.HERE / "data"
    import inspect
    assert "rung8_starvation import model" in inspect.getsource(R.run_one)
    assert "kappa=KAPPA" in inspect.getsource(R.run_one) and "kappa=KAPPA" in inspect.getsource(R.benchmark)
    assert "lam=LAM" in inspect.getsource(R.run_one) and "lam=LAM" in inspect.getsource(R.benchmark)
    assert "memory=MEMORY" in inspect.getsource(R.run_one) and "memory=MEMORY" in inspect.getsource(R.benchmark)
    assert "r=R_REP" in inspect.getsource(R.run_one) and "r=R_REP" in inspect.getsource(R.benchmark)


def _small(monkeypatch, tmp_path):
    for k, v in dict(N=60, GENS=30, G_END=10, WIN=(11, 30), SEEDS=(4400, 4401), DATA=tmp_path).items():
        monkeypatch.setattr(R, k, v)
    (tmp_path / "heartbeats").mkdir()
    (tmp_path / "runs").mkdir()
    out = [R.run_one(j) for j in R.jobs()]
    rows = [o[0] for o in out]
    keys = [(r["condition"], r["arm"], r["seed"]) for r in rows]
    return rows, dict(zip(keys, [o[1] for o in out])), dict(zip(keys, [o[2] for o in out]))


def test_validate_and_corruption(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path)
    R.validate(rows, counts, audits)
    assert all(r["check_mismatch"] == 0 for r in rows)
    assert all(r["sanity_violations"] == 0 for r in rows if r["arm"] == "test")

    def rejects(rows_=rows, counts_=counts, audits_=audits):
        with pytest.raises(ValueError):
            R.validate(rows_, counts_, audits_)

    for field, delta in (("coop_window", 0.01), ("observations", 1e12), ("flips", 1e12), ("encounters", -1),
                         ("consult_alld", 1), ("g1_allc_intends", -10), ("mutants_total", 1), ("final_allc", 7.0),
                         ("g1_goodview_disc", 1e15), ("goodview_disc", 1e15), ("intent_refusal_obs", 1e9),
                         ("disc_turns", 10), ("allc_intends", 10), ("first_below_05", 3)):
        bad = [dict(r) for r in rows]
        i = next(i for i, r in enumerate(bad) if r["condition"] == "main" and r["arm"] == "test")
        bad[i][field] += delta
        rejects(rows_=bad)
    rejects(rows_=rows[1:])
    k = next(iter(counts))
    c2 = dict(counts)
    c2[k] = c2[k].astype(float)
    rejects(counts_=c2)
    a2 = dict(audits)
    a2[k] = a2[k].copy()
    a2[k][3, 6] += 1
    rejects(audits_=a2)


def test_verdict_rules():
    def rows_for(test, sh, mismatch=0, sanity=0):
        rr = [dict(condition="main", arm="test", seed=s, coop_g500=a, coop_window=b, check_mismatch=mismatch,
                   sanity_violations=sanity) for s, (a, b) in zip(R.SEEDS, test)]
        rr += [dict(condition="main", arm="shuffled", seed=s, coop_g500=a, coop_window=b, check_mismatch=0,
                    sanity_violations=0) for s, (a, b) in zip(R.SEEDS, sh)]
        return rr
    good, bad = (0.9, 0.9), (0.01, 0.01)
    assert R.verdict(rows_for([good] * 80 + [bad] * 20, [bad] * 100))[0] == "MET"
    assert R.verdict(rows_for([good] * 79 + [bad] * 21, [bad] * 100))[0] == "NOT MET"
    assert R.verdict(rows_for([good] * 100, [good] * 21 + [bad] * 79))[0] == "NOT MET"
    assert R.verdict(rows_for([good] * 100, [bad] * 100, mismatch=1))[0].startswith("INVALID")
    assert R.verdict(rows_for([good] * 100, [bad] * 100, sanity=1))[0].startswith("INVALID")


def test_one_attempt(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "DATA", tmp_path)
    monkeypatch.setattr(R, "git_state", lambda: ("abc", True))
    (tmp_path / "rung8.attempt").write_text("x")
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
    for k, v in dict(N=40, GENS=20, G_END=5, WIN=(11, 20), SEEDS=(4400, 4401), DATA=tmp_path, WORKERS=2).items():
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
    assert (tmp_path / "rung8_summary.json").exists() and len(list((tmp_path / "runs").glob("*.npz"))) >= 1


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
    assert time.time() - t0 < 25 and (tmp_path / "rung8_summary.json").exists()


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
    assert (tmp_path / "rung8_summary.json").exists()


def test_extra_summaries_boundaries(monkeypatch):
    monkeypatch.setattr(R, "N", 100)
    monkeypatch.setattr(R, "G_END", 5)
    monkeypatch.setattr(R, "WIN", (8, 10))
    rows = [{"condition": "main", "arm": a, "seed": s, "observations": 10.0, "empathetic_obs": 4.0,
             "carried_good_allc": 3.0, "carried_pairs_allc": 4.0, "carried_good_disc": 0.0, "carried_pairs_disc": 0.0,
             "carried_good_alld": 1.0, "carried_pairs_alld": 4.0,
             "energy_sum_allc": 2.0, "energy_sum_disc": 0.0, "energy_sum_alld": -1.0}
            for a in ("test", "shuffled") for s in (1, 2)]
    counts = {}
    for a in ("test", "shuffled"):
        c1 = np.zeros((11, 2), dtype=np.int16); c1[:, 1] = 50               # DISC 0.5 throughout, coop 1.0
        c2 = np.zeros((11, 2), dtype=np.int16); c2[:, 1] = 60; c2[7:, 0] = 21  # coop 0.79 from generation 7
        c2[6, 0] = 20                                                          # coop exactly 0.80 at 6: not a drop
        counts[("main", a, 1)], counts[("main", a, 2)] = c1, c2
    out = R.extra_summaries(rows, counts)
    t = out["test"]
    assert t["carried_good_share_allc"] == pytest.approx(0.75) and t["carried_good_share_disc"] is None
    assert t["realised_empathetic_share"] == pytest.approx(0.4)
    assert t["runs_disc_g500_ge_05"] == 1 and t["runs_disc_window_ge_05"] == 1      # exactly 0.5 counts
    assert t["runs_drop_below_08_after_500"] == 1 and t["median_first_drop_after_500"] == 7.0
    per = {(p["arm"], p["seed"]): p for p in out["per_run"]}
    assert per[("test", 1)]["first_drop_below_08_after_500"] is None
    assert per[("test", 2)]["first_drop_below_08_after_500"] == 7
    assert per[("test", 1)]["DISC_g500"] == pytest.approx(0.5)
    assert per[("test", 2)]["DISC_window"] == pytest.approx((100 - 21 - 60) / 100)


def test_rows_record_step_and_p_and_validation_rejects_wrong_p(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path)
    assert all(r["kappa"] == 1.0 and r["step"] == "8" and r["p"] == 0.75 and r["r"] == 0.5 and r["memory"] and r["lam"] == 0.5 for r in rows)
    for field, val in (("p", 0.5), ("step", "C2"), ("seed", 3600), ("r", 1.0), ("n_rep", 1000), ("memory", False), ("lam", 0.0)):
        bad = [dict(r) for r in rows]
        bad[0][field] = val
        with pytest.raises(ValueError):
            R.validate(bad, counts, audits)
    bad = [dict(r) for r in rows]
    bad[0]["empathetic_obs"] = bad[0]["observations"] + 1
    with pytest.raises(ValueError):
        R.validate(bad, counts, audits)


def test_refuses_non_fork(monkeypatch):
    import multiprocessing
    monkeypatch.setattr(multiprocessing, "get_start_method", lambda: "spawn")
    with pytest.raises(SystemExit, match="forked"):
        R.main()


def test_validator_rejects_survivor_corruption(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path)
    k = next(iter(audits))
    for col, delta in ((10, 1), (12, 1)):              # survivor total off by one
        a2 = dict(audits)
        a2[k] = a2[k].copy()
        a2[k][2, col] += delta
        with pytest.raises(ValueError, match="survivor accounting|offspring accounting"):
            R.validate(rows, counts, a2)
    a2 = dict(audits)
    a2[k] = a2[k].copy()
    a2[k][2, 0] += 1                                    # offspring total off by one
    with pytest.raises(ValueError, match="offspring accounting|births histogram"):
        R.validate(rows, counts, a2)
    # survivors of a strategy above its previous count, totals and signs intact: isolated bound
    cnt = np.asarray(counts[k]).astype(np.int64)
    au = np.asarray(audits[k]).astype(np.int64)
    g = next(g for g in range(au.shape[0]) if au[g, 11] > cnt[g, 0] - au[g, 12] + 1)
    over = int(cnt[g, 0]) + 1 - int(au[g, 12])
    a2 = dict(audits)
    a2[k] = au.copy()
    a2[k][g, 12] += over
    a2[k][g, 11] -= over
    assert (a2[k] >= 0).all() and a2[k][g, 10:13].sum() == au[g, 10:13].sum()
    with pytest.raises(ValueError, match="survivor accounting"):
        R.validate(rows, counts, a2)


def test_validator_rejects_carried_counter_corruption(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path)
    for field, delta in (("carried_pairs", 1), ("carried_good_disc", 1e12), ("carried_pairs_alld", 1),
                         ("g1_carried_pairs", 1)):
        bad = [dict(r) for r in rows]
        bad[0][field] += delta
        with pytest.raises(ValueError):
            R.validate(bad, counts, audits)
    # strategy attribution swapped, totals intact
    bad = [dict(r) for r in rows]
    for f in ("carried_pairs", "carried_good"):
        bad[0][f + "_allc"], bad[0][f + "_disc"] = bad[0][f + "_disc"], bad[0][f + "_allc"]
    if bad[0]["carried_pairs_allc"] != rows[0]["carried_pairs_allc"]:
        with pytest.raises(ValueError, match="per target strategy"):
            R.validate(bad, counts, audits)
    for field, delta in ():
        bad = [dict(r) for r in rows]
        bad[0][field] += delta
        with pytest.raises(ValueError):
            R.validate(bad, counts, audits)


def test_launch_gate(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "DATA", tmp_path)
    monkeypatch.setattr(R, "git_state", lambda: ("abc", True))
    monkeypatch.setattr(R, "benchmark", lambda: (1.0, 200.5))
    with pytest.raises(SystemExit, match="not launched"):
        R.main()
    assert not (tmp_path / "rung8.attempt").exists()


def test_validator_rejects_nonfinite_energy(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path)
    bad = [dict(r) for r in rows]
    bad[0]["energy_sum_disc"] = float("nan")
    with pytest.raises(ValueError, match="energy"):
        R.validate(bad, counts, audits)
    assert all(math.isfinite(r["energy_sum_disc"]) for r in rows)


def test_mean_energy_reported(monkeypatch):
    monkeypatch.setattr(R, "N", 10)
    monkeypatch.setattr(R, "G_END", 1)
    monkeypatch.setattr(R, "WIN", (1, 2))
    rows = [{"condition": "main", "arm": "test", "seed": 1, "observations": 1.0, "empathetic_obs": 1.0,
             "carried_good_allc": 0.0, "carried_pairs_allc": 0.0, "carried_good_disc": 0.0, "carried_pairs_disc": 0.0,
             "carried_good_alld": 0.0, "carried_pairs_alld": 0.0, "energy_sum_allc": 6.0, "energy_sum_disc": 14.0,
             "energy_sum_alld": -3.0}]
    c = np.zeros((3, 2), dtype=np.int16)
    c[0] = (1, 3)                                             # generation 1: 1 ALLD, 3 ALLC, 6 DISC
    c[1] = (2, 0)                                             # generation 2: 2 ALLD, no ALLC, 8 DISC
    c[2] = (9, 9)                                             # after the last reproduction: never a denominator
    rows[0]["energy_sum_allc"] = 6.0
    out = R.extra_summaries(rows, {("main", "test", 1): c})
    t = out["test"]
    assert t["mean_energy_allc"] == pytest.approx(6.0 / 3) and t["mean_energy_disc"] == pytest.approx(14 / 14)
    assert t["mean_energy_alld"] == pytest.approx(-3.0 / 3)
    rows[0]["energy_sum_allc"] = 0.0
    c2 = c.copy(); c2[:, 1] = 0
    assert R.extra_summaries(rows, {("main", "test", 1): c2})["test"]["mean_energy_allc"] is None


def test_validator_rejects_births_corruption(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path)
    k = next(iter(audits))
    assert np.asarray(audits[k]).shape[1] == 47
    for col, delta in ((13, 1), (13 + 6 + 1, 5), (13 + 5, 99)):   # ALLC bin 0, DISC bin 1, ALLC max
        a2 = dict(audits)
        a2[k] = np.asarray(audits[k]).copy()
        a2[k][3, col] += delta
        with pytest.raises(ValueError, match="births"):
            R.validate(rows, counts, a2)


def test_validator_rejects_impossible_maximum(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path)
    k = next(iter(audits))
    au = np.asarray(audits[k]).copy()
    g = next(g for g in range(au.shape[0]) if au[g, 13 + 6 + 2] > 0 and au[g, 13 + 6 + 4] == 0)   # DISC bin 2 used
    a2 = dict(audits)
    a2[k] = au.copy()
    a2[k][g, 13 + 6 + 5] = 1                                    # DISC max 1 while some had two births
    with pytest.raises(ValueError, match="births"):
        R.validate(rows, counts, a2)


def test_births_summaries(monkeypatch):
    monkeypatch.setattr(R, "N", 10)
    monkeypatch.setattr(R, "G_END", 1)
    monkeypatch.setattr(R, "WIN", (1, 2))
    rows = [{"condition": "main", "arm": "test", "seed": 1, "observations": 1.0, "empathetic_obs": 1.0,
             "carried_good_allc": 0.0, "carried_pairs_allc": 0.0, "carried_good_disc": 0.0, "carried_pairs_disc": 0.0,
             "carried_good_alld": 0.0, "carried_pairs_alld": 0.0, "energy_sum_allc": 0.0, "energy_sum_disc": 0.0,
             "energy_sum_alld": 0.0}]
    c = np.zeros((3, 2), dtype=np.int16)
    c[:2, 0], c[:2, 1] = 0, 4                                    # no ALLD, 4 ALLC, 6 DISC
    au = np.zeros((2, 47), np.int64)
    au[:, 0], au[:, 1] = 2, 3                                    # offspring ALLC 2, DISC 3, ALLD 0
    for g in range(2):
        bh = np.zeros((3, 6), np.int64)
        bh[0, :5] = (2, 2, 0, 0, 0); bh[0, 5] = 1                # ALLC: 2 with 0, 2 with 1
        bh[1, :5] = (4, 1, 1, 0, 0); bh[1, 5] = 2                # DISC: 4 with 0, 1 with 1, 1 with 2
        au[g, 13:31] = bh.reshape(18)
        au[g, 31:40] = np.array([[2, 3, 0], [0, 0, 0], [1, 2, 0]]).reshape(9)
        au[g, 40:43] = (R.FOOD - 2 * (R.FOOD // 3), R.FOOD // 3, R.FOOD // 3)
    out = R.extra_summaries(rows, {("main", "test", 1): c}, {("main", "test", 1): au})["test"]
    assert out["births_share_0_1_2_3_4plus_allc"] == pytest.approx([0.5, 0.5, 0, 0, 0])
    assert out["mean_births_allc"] == pytest.approx(0.5) and out["mean_births_disc"] == pytest.approx(0.5)
    assert out["births_max_disc"] == 2
    assert out["births_share_0_1_2_3_4plus_alld"] is None and out["births_max_alld"] is None and out["mean_births_alld"] is None


def test_validator_rejects_total_above_maximum(monkeypatch, tmp_path):
    # one individual with 4+ births and max 4 cannot account for more than 4 + the lower bins' births
    rows, counts, audits = _small(monkeypatch, tmp_path)
    k = next(iter(audits))
    au = np.asarray(audits[k]).copy()
    cnt = np.asarray(counts[k]).astype(np.int64)
    g = 2
    pop_c = int(cnt[g, 1])
    if pop_c >= 1:
        bh = np.zeros(6, np.int64)
        bh[0], bh[4], bh[5] = pop_c - 1, 1, 4
        au[g, 13:19] = bh
        au[g, 0] = 4 + 5                                    # ALLC offspring 9 > 4: impossible
        a2 = dict(audits)
        a2[k] = au
        with pytest.raises(ValueError):
            R.validate(rows, counts, a2)


def test_validator_rejects_funded_corruption(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path)
    k = next(iter(audits))
    for col, delta in ((31, 1), (31 + 3 + 1, 1), (31 + 6 + 2, 10 ** 6)):     # funded ALLC, unfunded DISC, barred ALLD
        a2 = dict(audits)
        a2[k] = np.asarray(audits[k]).copy()
        a2[k][3, col] += delta
        with pytest.raises(ValueError, match="funded"):
            R.validate(rows, counts, a2)


def test_funded_summaries(monkeypatch):
    monkeypatch.setattr(R, "N", 10)
    monkeypatch.setattr(R, "G_END", 1)
    monkeypatch.setattr(R, "WIN", (1, 2))
    rows = [{"condition": "main", "arm": "test", "seed": 1, "observations": 1.0, "empathetic_obs": 1.0,
             "carried_good_allc": 0.0, "carried_pairs_allc": 0.0, "carried_good_disc": 0.0, "carried_pairs_disc": 0.0,
             "carried_good_alld": 0.0, "carried_pairs_alld": 0.0, "energy_sum_allc": 0.0, "energy_sum_disc": 0.0,
             "energy_sum_alld": 0.0}]
    c = np.zeros((3, 2), dtype=np.int16)
    c[:2, 0], c[:2, 1] = 0, 4
    au = np.zeros((2, 47), np.int64)
    au[:, 0], au[:, 1] = 2, 3
    for g in range(2):
        bh = np.zeros((3, 6), np.int64)
        bh[0, :5] = (2, 2, 0, 0, 0); bh[0, 5] = 1
        bh[1, :5] = (4, 1, 1, 0, 0); bh[1, 5] = 2
        au[g, 13:31] = bh.reshape(18)
        au[g, 31:40] = np.array([[2, 2, 0], [0, 1, 0], [1, 3, 0]]).reshape(9)
        au[g, 40:43] = (R.FOOD - 2 * (R.FOOD // 3), R.FOOD // 3, R.FOOD // 3)
    out = R.extra_summaries(rows, {("main", "test", 1): c}, {("main", "test", 1): au})["test"]
    assert out["funded_births_disc"] == 4 and out["unfunded_births_disc"] == 2
    assert out["barred_share_allc"] == pytest.approx(2 / 8) and out["barred_share_disc"] == pytest.approx(6 / 12)


def test_validator_rejects_all_barred_but_funded(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path)
    k = next(iter(audits))
    au = np.asarray(audits[k]).copy()
    cnt = np.asarray(counts[k]).astype(np.int64)
    g = next(g for g in range(au.shape[0]) if au[g, 31 + 1] > 0)    # some funded DISC births
    pop_d = int(R.N - cnt[g, 0] - cnt[g, 1])
    au[g, 31 + 6 + 1] = pop_d                                       # every DISC barred
    a2 = dict(audits)
    a2[k] = au
    with pytest.raises(ValueError, match="funded"):
        R.validate(rows, counts, a2)


def test_validator_rejects_food_corruption(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path)
    k = next(iter(audits))
    assert (np.asarray(audits[k])[:, 40:43].sum(1) == R.FOOD).all()
    for col, delta in ((40, 1), (41, -1), (42, -10 ** 6)):          # a unit duplicated, a unit lost, negative
        a2 = dict(audits)
        a2[k] = np.asarray(audits[k]).copy()
        a2[k][2, col] += delta
        with pytest.raises(ValueError, match="food"):
            R.validate(rows, counts, a2)
    bad = [dict(r) for r in rows]
    bad[0]["food"] = 0
    with pytest.raises(ValueError, match="frozen"):
        R.validate(bad, counts, audits)



def test_validator_rejects_starvation_corruption(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path)
    k = next(iter(audits))
    au = np.asarray(audits[k])
    assert (au[:, :3].sum(1) + au[:, 10:13].sum(1) == R.N).all()
    cases = [("starv", lambda a: a.__setitem__((3, 43), 10 ** 6)),            # starved above the strategy count
             ("starv", lambda a: a.__setitem__((3, 46), 10 ** 6)),            # starved-parent unfunded above unfunded
             ("survivor", lambda a: a.__setitem__((3, 44), a[3, 44] + R.N)),  # more starved DISC than possible -> caught
             ("offspring", lambda a: a.__setitem__((3, 0), a[3, 0] + 1))]     # offspring + survivors != N
    for match, f in cases:
        a2 = dict(audits)
        a2[k] = au.copy()
        f(a2[k])
        with pytest.raises(ValueError):
            R.validate(rows, counts, a2)
    # survivors not reduced although individuals starved: survivor total must be min(N / 2, non-starved)
    a2 = dict(audits)
    a2[k] = au.copy()
    prev_d = R.N - counts[k][3, 0] - counts[k][3, 1]
    a2[k][3, 44] = max(0, prev_d - 1)                 # almost all DISC starved, survivors unchanged
    with pytest.raises(ValueError, match="survivor|starv"):
        R.validate(rows, counts, a2)
    bad = [dict(r) for r in rows]
    bad[0]["theta"] = 0.0
    with pytest.raises(ValueError, match="frozen"):
        R.validate(bad, counts, audits)


def test_validator_accepts_variable_survivors(monkeypatch, tmp_path):
    """Regression (Codex review): runs where more than half starve (S < N / 2) must validate, with carried pairs
    sum S_g (S_g - 1), and births_total / mutation exposure from the audited births."""
    for k, v in dict(N=50, GENS=30, G_END=10, WIN=(11, 30), SEEDS=(4400, 4401), DATA=tmp_path, FOOD=20,
                     THETA=3.0).items():
        monkeypatch.setattr(R, k, v)
    (tmp_path / "heartbeats").mkdir()
    (tmp_path / "runs").mkdir()
    out = [R.run_one(j) for j in R.jobs()]
    rows = [o[0] for o in out]
    keys = [(r["condition"], r["arm"], r["seed"]) for r in rows]
    counts, audits = dict(zip(keys, [o[1] for o in out])), dict(zip(keys, [o[2] for o in out]))
    surv = np.concatenate([np.asarray(a)[:, 10:13].sum(1) for a in audits.values()])
    assert (surv < 25).any()                                  # the variable path is exercised
    R.validate(rows, counts, audits)
    assert any(r["births_total"] > 25 * 30 for r in rows)
    bad = [dict(r) for r in rows]                             # consistent per-type and total corruption
    bad[0]["carried_pairs"] += 2
    bad[0]["carried_pairs_disc"] += 2
    with pytest.raises(ValueError, match="carried pairs"):
        R.validate(bad, counts, audits)
    bad = [dict(r) for r in rows]
    bad[0]["carried_pairs"] += 1
    with pytest.raises(ValueError, match="carried|counter bounds"):
        R.validate(bad, counts, audits)
    bad = [dict(r) for r in rows]
    bad[0]["births_total"] += 1
    with pytest.raises(ValueError, match="births total"):
        R.validate(bad, counts, audits)
    d = R.describe(rows)
    for arm in ("test", "shuffled"):
        rr = [r for r in rows if r["arm"] == arm]
        lo, hi = d[f"main_{arm}"]["mutant_range_999"]
        from scipy.stats import binom
        assert lo == min(binom.ppf(0.0005, r["births_total"], 0.001) for r in rr)
        assert hi == max(binom.ppf(0.9995, r["births_total"], 0.001) for r in rr)
