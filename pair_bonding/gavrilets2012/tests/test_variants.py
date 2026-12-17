"""Tests of step 2 (PREREG2.md). Short runs only; no registered result."""

import json

import numpy as np
import pytest

from pair_bonding.gavrilets2012 import analyze, config as C, variants as V
from pair_bonding.gavrilets2012.model import _source_groups, simulate


def test_the_switch_is_off_by_default_and_a_saved_run_is_repeated_exactly():
    q = dict(C.ENGINE_BASE, **C.ENGINE_ARMS["S3_gamma06"], p_init=0.2)
    old = analyze.load("engine", "S3_gamma06_pinit0.2", 100,
                       analyze.engine_params("engine", "S3_gamma06", 0.2))
    args = (100, C.G, q["N"], q["alpha"], q["beta"], q["gamma"], q["sigma"], q["omega"], q["eps"],
            C.MU, C.MUT_W, q["generations"], C.RECORD_EVERY, False, False, 0.2, 0.0)
    for new in (simulate(*args), simulate(*args, False)):
        assert np.array_equal(new[1], old["p_rank"]) and np.array_equal(new[3], old["B"])
    assert not np.array_equal(simulate(*args, True)[1], old["p_rank"])


def test_places_follow_the_groups_numbers_of_sons():
    n = np.array([10, 0, 20, 5, 5], dtype=np.int64)     # average 8
    source = np.zeros(5, dtype=np.int64)
    counts = np.zeros(5)
    draws = 4000
    for u in (np.arange(draws) + 0.5) / draws:
        _source_groups(n, u, source)
        c = np.bincount(source, minlength=5)
        assert np.all(c >= np.floor(n / 8)) and np.all(c <= np.ceil(n / 8)) and c.sum() == 5
        counts += c
    assert np.allclose(counts / draws, n / 8, atol=0.002)


def test_equal_groups_keep_one_place_each():
    source = np.zeros(6, dtype=np.int64)
    for u in (0.0, 0.5, 0.999999):
        _source_groups(np.full(6, 9, dtype=np.int64), u, source)
        assert list(source) == list(range(6))


def test_group_competition_keeps_bounds_and_changes_only_the_males_source():
    out = simulate(3, 30, 4, 1.0, 3.0, 0.5, 1.0, 1.0, 0.05, 1e-2, 0.05, 60, 10, True, True, 0.3,
                   0.3, True)
    for x in (out[1], out[2], out[6], out[7]):
        assert x.min() >= 0.0 and x.max() <= 1.0
    # Without mutation and variation nothing can change, with or without the switch.
    a = simulate(3, 30, 4, 1.0, 3.0, 0.5, 1.0, 1.0, 0.05, 0.0, 0.05, 20, 10, True, True, 0.3, 0.3, True)
    assert np.allclose(a[1], 0.3) and np.allclose(a[2], 0.3)


def test_averaging_with_twice_the_width_is_adding():
    """Alleles a in [0, 0.5], added, mutated by U[-w, w] = alleles 2a in [0, 1], averaged, by U[-2w, 2w]."""
    rng = np.random.default_rng(1)
    a, step = rng.random((2, 5000)) / 2, (2 * rng.random((2, 5000)) - 1) * 0.05
    added = np.clip(a + step, 0, 0.5).sum(axis=0)
    averaged = np.clip(2 * a + 2 * step, 0, 1).mean(axis=0)
    assert np.allclose(added, averaged)
    assert V.VARIANTS["sum"] == dict(mut_w=0.10, group_competition=False)


def test_jobs_are_the_registered_ones_and_change_one_thing():
    jobs = V.jobs()
    assert len(jobs) == len({j[:3] for j in jobs}) == 2 * 4 * 10 + 3 * 2 * 2 * 10
    base = {j[1:3]: j[3] for j in jobs if j[0] == "base"}
    for variant, arm, seed, q in jobs:
        ref = base.get((arm, seed)) or dict(C.MAIN_BASE, **C.MAIN_ARMS[arm], **V.VARIANTS["base"],
                                            record_every=C.RECORD_EVERY)
        assert len({k for k in q if q[k] != ref[k]}) == (variant != "base") and q.keys() == ref.keys()


def test_inside_counts_runs_that_never_arrive_as_later():
    assert V.inside(5, [3, 8]) and V.inside(5, [3, None]) and V.inside(3, [3, 8])
    assert not V.inside(5, [6, None]) and not V.inside(5, [1, 4]) and not V.inside(5, [None, None])


def test_run_files_are_checked(tmp_path, monkeypatch):
    monkeypatch.setattr(V, "OUT", tmp_path)
    monkeypatch.setattr(C, "G", 4)
    job = next(j for j in V.jobs() if j[0] == "group" and j[1].startswith("S3_gamma08"))
    job = job[:3] + (dict(job[3], generations=20),)
    V.run_one(job)
    assert V.load(job)["t"][-1] == 20
    for wrong in (dict(job[3], mut_w=0.1), dict(job[3], generations=30), dict(job[3], group_competition=False)):
        with pytest.raises(ValueError):
            V.load(job[:3] + (wrong,))


def test_the_judge_uses_the_registered_bars():
    def run(T, p, f, N, rise):
        t = np.arange(0, T + 1, 500)
        return dict(t=t, p_rank=np.repeat(np.where(t >= rise, p, 0.0)[:, None], N, 1),
                    f=np.where(t >= rise, f, 0.0), B=np.ones(len(t)), P=np.ones(len(t)), filled=[0, 0])
    main = {C_arm: [run(C.MAIN_ARMS[C_arm]["generations"], *v, k * 10000) for k in range(10)]
            for C_arm, v in zip(V.paper.PANELS.values(),
                                ((0.01, 0.1, 8), (0.8, 0.85, 8), (0.01, 0.1, 16), (0.65, 0.7, 16)))}
    te = np.arange(0, 4001, 10)
    eng = lambda p: [dict(t=te, p_rank=np.full((401, 8), p), B=(1 + np.clip(te / 2000 + k / 100, 0, p)) ** 3)
                     for k in range(10)]
    engine = {"S3_gamma08": {0.1: eng(0.84), 0.9: eng(0.84)}, "S3_gamma06": {0.1: eng(0.57), 0.9: eng(0.57)}}
    times = dict(S3a={"p_above_0.5": 900, "p_above_0.8": 1500}, B={"f_above_0.25": 20500, "f_above_0.65": 31500},
                 D={"f_above_0.25": 26500, "f_above_0.65": 54000})
    v = V.judge(main, engine, times)
    assert v["meets_the_repair_criteria"] and v["n_speed_inside"] == 6
    far = dict(times, B={"f_above_0.25": 1e6, "f_above_0.65": 1e6}, S3a={"p_above_0.5": 5000, "p_above_0.8": 1500})
    v = V.judge(main, engine, far)
    assert v["n_speed_inside"] == 3 and not v["speed_met"] and not v["meets_the_repair_criteria"]
    no_b = dict(times, B={"f_above_0.25": 1e6, "f_above_0.65": 1e6})     # 4 of 6, but none in B
    v = V.judge(main, engine, no_b)
    assert v["n_speed_inside"] == 4 and not v["speed_met"]
    engine["S3_gamma08"][0.9] = eng(0.7796)                               # rounds to 0.780
    assert V.judge(main, engine, times)["engine"]["S3_gamma08"]["n_in_band"] == 10
    engine["S3_gamma08"][0.9] = eng(0.84)
    engine["S3_gamma06"][0.1] = eng(0.3)
    v = V.judge(main, engine, times)
    assert v["engine"]["S3_gamma06"]["n_in_band"] == 10 and not v["engine_met"] and not v["meets_the_repair_criteria"]
    json.dumps(v)
