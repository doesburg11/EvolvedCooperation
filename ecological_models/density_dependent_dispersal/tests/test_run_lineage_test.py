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
