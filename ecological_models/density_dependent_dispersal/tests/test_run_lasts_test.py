"""Tests of run_lasts_test.py: verdict rules, power, registered constants, and a pipeline smoke run on a small world
(outputs discarded; not a registered run)."""

import json

import numpy as np
import pytest

from ecological_models.density_dependent_dispersal import run_lasts_test as R
from ecological_models.density_dependent_dispersal import run_lineage_test as RL


def test_registered_constants():
    assert R.Z_STAGE_M == {2: RL.z_primary(2), 5: RL.z_primary(5)}
    assert R.TOTAL == 1000 and R.G_MAX == 200_000 and R.G_REF == 200_000 and R.T_GROWTH == 50
    assert R.PRIMARY == (2, 0.8) and R.INVADERS == ("D0", "Dhalf")
    assert R.BUDGET_H == 150.0 and R.STAGE0_FIX == 40 and R.E_FIX == 40 and R.MIN_FIX == 10
    assert R.K_STEP % R.CHUNK == 0


def test_power_half():
    assert 0.77 < R.power_half(40) < 0.83
    assert R.power_half(5) < 0.2


def M(fI, fM, u=0, lo=0.5, hi=0.8, trials=40000):
    return dict(fI=fI, fM=fM, u=u, R50_lo=lo, R50_hi=hi, trials=trials)


def test_verdict_pass():
    v, cr = R.verdict_for(M(10, 40), M(80, 40, lo=1.5, hi=2.0), None, None, True)
    assert v == "passed" and set(cr.values()) == {"passed"}


def test_verdict_growth_fail_and_control():
    v, cr = R.verdict_for(M(10, 40, hi=1.1), M(40, 40, lo=0.9, hi=1.2), None, None, True)
    assert cr["a"] == "failed" and cr["c1"].startswith("failed: the control") and cr["c2"].startswith("failed")
    assert v.startswith("failed: a")


def test_verdict_censoring_bound_and_fixation_count():
    v, cr = R.verdict_for(M(10, 40, u=30), M(80, 40, lo=1.5, hi=2.0), None, None, True)
    assert cr["b"] == "inconclusive (censoring bound)" and v == "inconclusive"
    v, cr = R.verdict_for(M(0, 9), M(80, 40, lo=1.5, hi=2.0), None, None, True)
    assert cr["b"].startswith("inconclusive (fewer than 10") and v == "inconclusive"
    v, cr = R.verdict_for(M(10, 40), M(80, 40, u=200, lo=1.5, hi=2.0), None, None, True)
    assert cr["c2"] == "inconclusive (censoring bound)"


def test_verdict_stationarity_futility_stage0_budget():
    v, cr = R.verdict_for(M(10, 40), M(80, 40, lo=1.5, hi=2.0), None, None, False)
    assert cr["a"] == cr["b"] == "inconclusive (resident not stationary)" and v == "inconclusive"
    v, cr = R.verdict_for(M(30, 20, lo=1.0, hi=1.4), M(80, 40, lo=1.5, hi=2.0), "stopped: futility", None, True)
    assert v == "failed (stopped for futility)"
    v, cr = R.verdict_for(None, M(80, 40, lo=1.5, hi=2.0), "not run: stage 0", None, True)
    assert cr["b"].startswith("inconclusive (neutral") and v == "inconclusive"
    v, cr = R.verdict_for(M(10, 40), M(80, 40, lo=1.5, hi=2.0), "stopped: budget", None, True)
    assert v == "inconclusive"
    # a budget-stopped partial sample is never a failure, even with non-significant numbers
    v, cr = R.verdict_for(M(10, 40), M(40, 40, lo=0.8, hi=1.2), None, "stopped: budget", True)
    assert v == "inconclusive" and cr["c1"].startswith("inconclusive") and cr["c2"].startswith("inconclusive")
    v, cr = R.verdict_for(None, None, "not run: budget", "not run: budget", True)
    assert v == "not tested"


def test_ratio_bootstrap():
    I = np.r_[np.zeros(900), np.ones(100)]
    Mm = np.r_[np.zeros(800), np.ones(200)]
    lo, hi, dropped = R.ratio_bootstrap(I, Mm)
    assert lo < 0.5 < hi and hi < 1 and dropped == 0
    lo, hi, _ = R.ratio_bootstrap(np.ones(10), np.zeros(10))          # markers never present: capped inf
    assert lo == hi == np.finfo(float).max
    # Codex's case: no invaders, one trial with markers: many resamples are 0 / 0 and count against a pass
    Mm = np.zeros(100)
    Mm[0] = 1
    lo, hi, dropped = R.ratio_bootstrap(np.zeros(100), Mm)
    assert dropped > 3000 and hi == np.finfo(float).max and lo == 0.0


def test_cp_interval_and_rho():
    lo, hi = R.cp_interval(40, 20000)
    assert lo < 40 / 20000 < hi and 0.0014 < lo < 0.0015


@pytest.fixture
def small(tmp_path, monkeypatch):
    for name, val in dict(RAW=tmp_path / "raw", DATA=tmp_path / "data", TOTAL=40, K_OFF=20, G_BURN=60,
                          GATE=10.0, GATE_LAST=20, G_REF=300, WINDOW=50, FLOOR_DROP=10.0, G_MAX=3000,
                          STAGE0_FIX=6, STAGE0_CPU_H=1.0, MIN_FIX=1, E_FIX=3, K_STEP=80, CHUNK=40, STAGE0_CHUNK=20, BOOT=200,
                          BOOT_BATCH=50, WORKERS=2, BUDGET_H=100.0).items():
        monkeypatch.setattr(R, name, val)
    return tmp_path


def test_pipeline_runs_end_to_end(small):
    R.main("burnin")
    b = json.loads((small / "data" / "burnin.json").read_text())
    assert b["size_gate"] and len(b["cells"]["n2_c0.8"]["references"]) == 5
    R.main("stage0")
    s0 = json.loads((small / "data" / "stage0.json").read_text())
    assert len(s0["cells"]) == 4
    for v in s0["cells"].values():
        assert v["fixations"] >= 6 or v["cpu_h"] >= 1.0
        if v["resolved"]:
            assert v["K"] % R.K_STEP == 0 and v["K"] * v["rho_M_lo"] >= 3
    with pytest.raises(RuntimeError):
        R.main("analyse")                                    # interim / part2 not run: refuses
    R.main("part2")
    assert (small / "data" / "first_look.json").exists()
    R.main("analyse")
    out = json.loads((small / "data" / "verdict.json").read_text())
    assert set(out["cells"]) == {"n2_c0.8_D0", "n2_c0.8_Dhalf", "n5_c0.8_D0", "n5_c0.8_Dhalf"}
    # restart: finished chunks are validated and kept, nothing reruns
    R.main("part2")
    # a launched chunk whose output is missing (interrupted run) is finished on restart, whatever the stop rule
    led = (small / "raw" / "stage0" / "launched.jsonl").read_text().splitlines()
    key, j = json.loads(led[0])
    p = R.chunk_path("stage0", *key, j)
    before = np.load(p)["outcome"].copy()
    p.unlink()
    R.main("stage0")
    assert p.exists() and np.array_equal(np.load(p)["outcome"], before)          # same seeds, same trials
    s0b = json.loads((small / "data" / "stage0.json").read_text())
    keys = ("trials", "fixations", "fix_first", "fix_second", "lost", "censored", "rho_M", "K")
    assert all(s0b["cells"][c][k] == s0["cells"][c][k] for c in s0["cells"] for k in keys)   # CPU times differ


def test_interim_sets_fixed_before_outcomes(small):
    combos = [(2, 0.8, "T", "D0", 400), (2, 0.8, "X", "D0", 400)]
    a = R.part2_order(combos)
    b = R.part2_order(combos)
    assert a == b and len(a) == 2 * 400 // R.CHUNK


def test_budget_exhausted_runs_no_part2(small, monkeypatch):
    monkeypatch.setattr(R, "BUDGET_H", 1e-9)              # a setting: changes code_sha, so set before the burn-in
    R.main("burnin")
    R.main("stage0")
    s0 = json.loads((small / "data" / "stage0.json").read_text())
    assert all(not v["resolved"] or v["K"] == 0 for v in s0["cells"].values())
    R.main("part2")
    R.main("analyse")
    out = json.loads((small / "data" / "verdict.json").read_text())
    assert all(v["verdict"] in ("not tested", "inconclusive") for v in out["cells"].values())
    assert "no level-2 label" in out["label"]


def test_size_gate_stops(small, monkeypatch):
    monkeypatch.setattr(R, "GATE", 0.0)
    monkeypatch.setattr(R, "Z_STAGE_M", {2: 5.0, 5: 5.0})
    R.main("burnin")
    b = json.loads((small / "data" / "burnin.json").read_text())
    assert not b["size_gate"] and "references" not in b["cells"]["n2_c0.8"]
    with pytest.raises(RuntimeError):
        R.main("stage0")


def test_attempt1_provenance_unchanged():
    """Attempt 1's summaries were made with code_sha 8b5deadeb330d956; the default settings must still give it."""
    s = json.loads((R.HERE / "data" / "lasts" / "verdict.json").read_text())
    assert R.code_sha() == s["code_sha"] == "8b5deadeb330d956"


def test_attempt2_settings(monkeypatch):
    for k in ("BURN_SEEDS", "STAGE0_SEED0", "PART2_SEED0", "ORDER_SEED", "BUDGET_H", "RAW", "DATA"):
        monkeypatch.setattr(R, k, getattr(R, k))             # restored after the test
    sha1 = R.code_sha()
    R.use_attempt(2)
    assert R.code_sha() != sha1 and R.BUDGET_H == 250.0 and R.DATA.name == "lasts_r2" and R.RAW.name == "kg_lasts_r2"
    seeds1 = {610, 611, 612, 613, 614, 620, 621, 622, 623, 624}
    assert not seeds1 & {s for v in R.BURN_SEEDS.values() for s in v}
    # new trial seeds do not overlap attempt 1's (stage 0 from 1,000,000; part 2 from 2,000,000; at most ~100,000 each)
    assert R.STAGE0_SEED0 >= 3_000_000 and R.PART2_SEED0 >= 4_000_000


def test_attempt_switch_restores_attempt1(monkeypatch):
    for k in R.ATTEMPTS[2]:
        monkeypatch.setattr(R, k, getattr(R, k))
    sha1 = R.code_sha()
    R.use_attempt(2)
    R.use_attempt(1)
    assert R.code_sha() == sha1 and R.BUDGET_H == 150.0 and R.DATA.name == "lasts"


def test_attempt2_settings_reach_workers(tmp_path, monkeypatch):
    """Workers (fork) see attempt 2's settings: a burn-in job writes to attempt 2's directory with attempt 2's hash."""
    for k in R.ATTEMPTS[2]:
        monkeypatch.setattr(R, k, getattr(R, k))
    R.use_attempt(2)
    for name, val in dict(RAW=tmp_path / "raw", TOTAL=40, G_BURN=5, WORKERS=2).items():
        monkeypatch.setattr(R, name, val)
    R._simple([(2, 0.8, 630)], R._burn_job)
    d, meta = R._load(R.burn_path(2, 630), seed=630)
    assert meta["code_sha"] == R.code_sha()
