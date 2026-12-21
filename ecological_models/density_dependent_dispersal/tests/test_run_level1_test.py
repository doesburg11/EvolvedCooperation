"""Tests of run_level1_test.py: registered constants, verdict and label rules, adverse bootstrap rules, R2 rates, and a
pipeline smoke run on a small world (outputs discarded; not a registered run)."""

import json

import numpy as np
import pytest

from ecological_models.density_dependent_dispersal import run_level1_test as R
from ecological_models.density_dependent_dispersal import run_lineage_test as RL


def test_registered_constants():
    assert R.Z_H == {2: RL.z_primary(2), 5: RL.z_primary(5)}
    assert R.TOTAL == 1000 and R.G_MAX == 200_000 and R.T_GROWTH == 50 and R.PRIMARY == (2, 0.8)
    assert R.BURN_SEEDS == {2: [650, 651, 652, 653, 654], 5: [660, 661, 662, 663, 664]} and R.G_BURN == 5_000
    assert R.STAGE0_SEED0 == 5_000_000 and R.PARTA_SEED0 == 6_000_000 and R.ORDER_SEED == 2
    assert R.B_SEEDS == list(range(700, 710)) and R.C_SEEDS[2] == list(range(800, 820))
    assert R.C_SEEDS[5] == list(range(820, 840)) and R.C_G == 200_000 and R.C_G % R.SEG_LEN == 0
    assert R.Z_FLOOR == {2: 0.24, 5: 0.20} and R.C_BAR == 18 and R.HARD_FAILS == 3 and R.HARD_G == 100_000
    assert R.HARD_G % R.SEG_LEN == 0 and R.FIRST_LOOK_C_G % R.SEG_LEN == 0
    assert R.BUDGET_H == 200.0 and R.M_AUTHORS == 0.01 and R.K_STEP % R.CHUNK == 0


def test_r2_rates():
    r = R.r2_upper_rates(2)
    assert r["D0"]["fI"] == 0 and r["D0"]["trials"] == 59_000 and r["Dhalf"]["fI"] == 12
    assert 6.0e-5 < r["D0"]["upper"] < 6.5e-5 and 3.4e-4 < r["Dhalf"]["upper"] < 3.8e-4
    r5 = R.r2_upper_rates(5)
    assert r5["D0"]["trials"] == 52_000 and r5["Dhalf"]["fI"] == 16


def test_adverse_bootstrap_rules():
    r = np.array([np.nan, np.inf, 2.0, 2.0])
    assert R.lower_a(np.full(100, np.nan)) == 0.0                   # 0/0 counts as 0 for (a)
    assert R.lower_c1(np.full(100, np.nan)) == R.BIG                # 0/0 counts as +inf for (c1)
    assert R.lower_c1(np.full(100, np.inf)) == R.BIG                # x/0 counts as +inf for (c1)
    assert R.lower_a(np.full(100, np.inf)) == R.BIG                 # x/0 counts as +inf for (a)
    assert R.lower_c2(np.full(100, 3.0), np.full(100, np.nan)) == 0.0
    assert R.lower_c2(np.full(100, np.inf), np.full(100, np.inf)) == 0.0   # inf/inf undefined: 0
    assert R.lower_c2(np.full(100, 3.0), np.full(100, 1.5)) == pytest.approx(2.0)
    assert len(r) == 4


def test_stratified_resamples_keep_strata():
    H = np.r_[np.ones(10), np.zeros(10)]
    M = np.r_[np.zeros(10), np.ones(10)]
    strata = np.r_[np.zeros(10, int), np.ones(10, int)]
    hs, ms = R.strat_resamples(H, M, strata, 0)
    assert (hs == 10).all() and (ms == 10).all()                    # within-stratum resampling keeps the totals here


def A(fH=60, fM=20, u=0, K=50_000, lo_a=3.0, lo_c1=0.8, lo_c2=2.0):
    return dict(fH=fH, fM=fM, u=u, K=K, lo_a=lo_a, lo_c1=lo_c1, lo_c2=lo_c2)


R2 = {"D0": dict(upper=6.3e-5), "Dhalf": dict(upper=3.6e-4)}
OK = {"T": True, "X": True}


def test_partA_pass_and_fails():
    v, cr = R.partA_verdict(A(), A(), None, None, OK, R2)
    assert v == "passed" and set(cr.values()) == {"passed"}
    v, cr = R.partA_verdict(A(fH=10, K=50_000), A(), None, None, OK, R2)     # 10/50,000: lower CP < Dhalf's upper
    assert cr["b2"] == "failed" and v.startswith("failed")
    v, cr = R.partA_verdict(A(fH=60, fM=20, u=100), A(), None, None, OK, R2)  # censoring bound
    assert cr["b"] == "inconclusive (censoring bound)" and v == "inconclusive"
    v, cr = R.partA_verdict(A(lo_a=0.9), A(lo_c1=1.2), None, None, OK, R2)
    assert cr["a"] == "failed" and cr["c1"] == "failed" and v == "failed: a, c1"
    v, cr = R.partA_verdict(A(lo_c2=0.9), A(), None, None, OK, R2)
    assert v == "failed: c2"


def test_partA_stops_and_stage0():
    v, cr = R.partA_verdict(A(), A(), "stopped: futility", None, OK, R2)
    assert v.startswith("failed") and cr["a"].startswith("failed (stopped")
    v, cr = R.partA_verdict(A(), A(), "stopped: budget", "stopped: budget", OK, R2)
    assert v == "inconclusive" and not any(x.startswith("failed") for x in cr.values())
    v, cr = R.partA_verdict(A(), A(), None, None, {"T": False, "X": True}, R2)
    assert cr["b"].startswith("inconclusive (neutral") and cr["b2"].startswith("inconclusive") and v == "inconclusive"


def test_partC_verdict():
    t = [True] * 18 + [False] * 2
    assert R.partC_verdict(t, t, t, False)[0] == "passed"
    t17 = [True] * 17 + [False] * 3
    v, cr = R.partC_verdict(t17, t, t, False)
    assert v == "failed: L1" and cr["L2"] == "passed"
    v, cr = R.partC_verdict(t, t, t, True)
    assert v == "failed: L1" and cr["L1"].startswith("failed (hard")


def test_label():
    assert R.label_for("passed", "yes", "passed").startswith("level 1 at 1,000 breeders")
    assert "; dilemma" in R.label_for("passed", "yes", "passed")
    assert R.label_for("failed: a", "yes", "passed").startswith("level 2 at 1,000 breeders")
    assert R.label_for("passed", "yes", "failed: L1").startswith("level 2")
    assert R.label_for("passed", "not shown", "passed").endswith("dilemma not shown at 1,000 breeders")


def test_partB_verdict():
    b = R.partB_verdict([0.1] * 10, 0.384)
    assert b["dilemma"] == "yes" and b["upper95"] < 0.5
    assert R.partB_verdict([0.6] * 10, 0.384)["dilemma"] == "not shown"


@pytest.fixture
def small(tmp_path, monkeypatch):
    for name, val in dict(RAW=tmp_path / "raw", DATA=tmp_path / "data", TOTAL=40, K_OFF=20, G_BURN=60, G_MAX=3000,
                          STAGE0_FIX=6, STAGE0_CPU_H=1.0, MIN_FIX=1, E_FIX=3, K_STEP=80, CHUNK=40, STAGE0_CHUNK=20,
                          BOOT=200, BOOT_BATCH=50, WORKERS=4, BUDGET_H=100.0, B_SEEDS=[700, 701, 702], B_G=20,
                          C_SEEDS={2: [800, 801, 802], 5: [820, 821, 822]}, C_G=1_000, SEG_LEN=200, C_FROM=200,
                          C_WINDOW=100, C_LAST=200, C_BAR=2, HARD_G=400, FIRST_LOOK_C_G=400, BENCH_G=20).items():
        monkeypatch.setattr(R, name, val)
    return tmp_path


def test_pipeline_runs_end_to_end(small):
    R.main("prep")
    p = json.loads((small / "data" / "prep.json").read_text())
    assert set(p["cells"]) == {"n2_c0.8", "n5_c0.8"} and len(p["bench_cpu_s_per_gen"]) == 4
    assert p["cells"]["n2_c0.8"]["partB"]["dilemma"] in ("yes", "not shown")
    R.main("stage0")
    s0 = json.loads((small / "data" / "stage0.json").read_text())
    assert len(s0["cells"]) == 4
    with pytest.raises(RuntimeError):
        R.main("analyse")                                            # main not run: refuses
    R.main("main")
    assert (small / "data" / "first_look_c.json").exists()
    interim = json.loads((small / "data" / "interim.json").read_text())
    assert set(interim["partC"]) == {"n2_c0.8", "n5_c0.8"}
    R.main("analyse")
    out = json.loads((small / "data" / "verdict.json").read_text())
    assert set(out["cells"]) == {"n2_c0.8", "n5_c0.8"} and out["label"]
    for v in out["cells"].values():
        assert v["partC"]["verdict"].startswith(("passed", "failed"))
        for seed, per in v["partC"]["runs"].items():
            if per["T"] is not None:
                assert per["T"]["exposure"]["D0"]["immigrants"] == (R.C_G // 200 + 1) // 2
    # restart: everything finished is kept; nothing reruns
    R.main("main")
    # a launched Part C segment whose output is missing is rerun identically
    led = [json.loads(x) for x in (small / "raw" / "partA" / "launched.jsonl").read_text().splitlines()]
    seg_item = next(x for x in led if x[0] == "seg" and x[5] == R.C_G // R.SEG_LEN - 1)
    _, n, c, arm, r, seg = seg_item
    path = R.seg_path(n, c, arm, R.C_SEEDS[n][r], seg)
    before = np.load(path)["z"].copy()
    path.unlink()
    R.main("main")
    assert path.exists() and np.array_equal(np.load(path)["z"], before)


def test_hard_failure_stops_cell(small, monkeypatch):
    monkeypatch.setattr(R, "Z_FLOOR", {2: 2.0, 5: 2.0})              # unreachable floor: every T run breaches
    monkeypatch.setattr(R, "HARD_FAILS", 1)
    R.main("prep")
    R.main("stage0")
    R.main("main")
    interim = json.loads((small / "data" / "interim.json").read_text())
    assert all(v["decision"] == "STOP (hard failure)" for v in interim["partC"].values())
    R.main("analyse")
    out = json.loads((small / "data" / "verdict.json").read_text())
    assert all(v["partC"]["verdict"] == "failed: L1" for v in out["cells"].values())
    assert out["label"].startswith("level 2")


def test_partA_order_fixed():
    combos = [(2, 0.8, "T", 400), (2, 0.8, "X", 400)]
    assert R.partA_order(combos) == R.partA_order(combos)


def test_exposure_counts_arrival_generation():
    last = np.full(5, -1)
    last[1] = 200            # D0 immigrant 1 seen only at its arrival generation: 1 generation
    last[2] = 409            # Dhalf immigrant 2 arrived at 400, last seen 409: 10 generations
    e = R.exposure_from(last)
    assert e["D0"]["immigrants"] == 2 and e["Dhalf"]["immigrants"] == 2
    assert e["D0"]["max_generations"] == 1 and e["Dhalf"]["max_generations"] == 10
    assert e["Dhalf"]["share_10_or_more"] == 0.5


def test_crashed_run_counts_against(small, monkeypatch):
    from ecological_models.density_dependent_dispersal import kg_level1 as K1
    real = K1.run_segment

    def flaky(st, n, c, shuffle, seed, seg, *a, **kw):
        if seed == 800 and not shuffle and seg == 1:
            raise RuntimeError("injected crash")
        return real(st, n, c, shuffle, seed, seg, *a, **kw)

    monkeypatch.setattr(K1, "run_segment", flaky)
    R.main("prep")
    R.main("stage0")
    R.main("main")
    assert R.run_crashed(2, 0.8, "T", 0) and R.seg_done(2, 0.8, "T", 0) == 1
    R.main("analyse")
    out = json.loads((small / "data" / "verdict.json").read_text())
    run = out["cells"]["n2_c0.8"]["partC"]["runs"]["800"]
    assert run["T"] is None                                          # adverse: not holding, pair against


def test_second_instance_refused(small):
    import fcntl
    R.RAW.mkdir(parents=True, exist_ok=True)
    with open(R.RAW / "run.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(RuntimeError, match="lock"):
            R.main("prep")


def test_only_primary_cell_labelled(small):
    R.main("prep")
    R.main("stage0")
    R.main("main")
    R.main("analyse")
    out = json.loads((small / "data" / "verdict.json").read_text())
    assert out["cells"]["n5_c0.8"]["label"].startswith("secondary cell")
    assert out["label"] == out["cells"]["n2_c0.8"]["label"]


def test_crash_limit_enforced_on_restart(small, monkeypatch):
    R.main("prep")
    R.main("stage0")
    for r in range(3):                                               # three recorded crashes from an earlier session
        p = R.crash_path(R.seg_path(2, 0.8, "X", R.C_SEEDS[2][r], 0))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("{}")
    with pytest.raises(RuntimeError, match="repeated crashes"):
        R.main("main")
    assert not (R.RAW / "partA" / "launched.jsonl").exists()        # nothing launched


def test_partB_crash_limit(small, monkeypatch):
    from ecological_models.density_dependent_dispersal import kg_level1 as K1

    def boom(*a, **kw):
        raise RuntimeError("injected")

    monkeypatch.setattr(K1, "run_common_closed", boom)
    with pytest.raises(RuntimeError, match="repeated crashes"):
        R.main("prep")
