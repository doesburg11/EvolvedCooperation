"""Pipeline smoke test of run_lineage_test.py on a small world (outputs discarded; not a registered run)."""

import json

import pytest

from ecological_models.density_dependent_dispersal import run_lineage_test as R


@pytest.fixture
def small(tmp_path, monkeypatch):
    for name, val in dict(RAW=tmp_path / "raw", DATA=tmp_path / "data", G=12, T_PRIMARY=8, SNAPS=(4, 8, 12),
                          G_BURN=6, STAGE0_SEEDS=[1, 2, 3, 4], STAGE0_F=40, F_CANDIDATES=(10, 20, 40),
                          SEEDS_1A=[5, 6], SEEDS_1B=[7, 8], DILEMMA_SEEDS=[9, 10], G_DILEMMA=4, WORKERS=2,
                          TOTAL_BREEDERS=2000, BOOT=200, HALF_WIDTH_BAR=10.0).items():
        monkeypatch.setattr(R, name, val)
    return tmp_path


def test_pipeline_runs_end_to_end(small):
    for st in ("burnin", "0"):
        R.STAGE = st
        R.main()
    s0 = json.loads((small / "data" / "stage0_summary.json").read_text())
    assert s0["F"] == 10 and len(s0["cells"]) == 4          # 2 cells x 2 arms
    for st in ("1a", "interim"):
        R.STAGE = st
        R.main()
    if json.loads((small / "data" / "interim.json").read_text())["continue_cells"]:
        R.STAGE = "1b"
        R.main()
    for st in ("dilemma", "analyse"):
        R.STAGE = st
        R.main()
    s1 = json.loads((small / "data" / "stage1_summary.json").read_text())
    assert len(s1["cells"]) == 4 and s1["verdict"] and set(s1["dilemma_yes"]) == {"n2_c0.8", "n5_c0.8"}


def test_stage1b_refuses_when_every_cell_stopped(small):
    R.STAGE = "burnin"
    R.main()
    (small / "data" / "stage0_summary.json").write_text(json.dumps(dict(verdict="OK", F=10)))
    (small / "data" / "interim.json").write_text(json.dumps(dict(continue_cells=[])))
    R.STAGE = "1b"
    with pytest.raises(RuntimeError):
        R.main()


def test_all_markers_lost_is_inconclusive_not_a_crash():
    import numpy as np
    rng = np.random.default_rng(0)
    lo, hi, r, dropped = R.ratio_interval(np.full(30, 5.0), np.zeros(30), rng)
    assert lo is None and hi is None and len(r) == 0 and dropped == R.BOOT


def _mark(i, d):
    import pathlib
    import time
    pathlib.Path(d, f"{i}").touch()
    if i == 0:
        raise RuntimeError("fast failure")
    time.sleep(0.2)
    return i


def test_pool_stops_launching_after_failure(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "WORKERS", 2)
    with pytest.raises(RuntimeError):
        R._pool([(i, str(tmp_path)) for i in range(20)], _mark)
    # job 0 fails at once; only the job already in flight (1) may have started, nothing after it
    assert {p.name for p in tmp_path.iterdir()} <= {"0", "1"}


def test_x_helpers_lost_is_not_inconclusive(small, monkeypatch):
    """R_X = 0 (X helpers gone, markers alive) must give (c) passed, not inconclusive (registered rule: marker loss)."""
    import numpy as np
    rng = np.random.default_rng(0)
    lo, hi, bx, _ = R.ratio_interval(np.zeros(30), np.full(30, 5.0), rng)
    assert lo == 0.0 and len(bx) == R.BOOT
    lo_t, _, bt, _ = R.ratio_interval(np.full(30, 9.0), np.full(30, 5.0), rng)
    with np.errstate(divide="ignore", invalid="ignore"):
        q = bt / bx
    q = np.minimum(q[~np.isnan(q)], np.finfo(float).max)     # as in analyse()
    assert np.percentile(q, 2.5) > 1.0
