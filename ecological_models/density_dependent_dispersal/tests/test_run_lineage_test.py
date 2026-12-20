"""Pipeline smoke test of run_lineage_test.py on a small world (outputs discarded; not a registered run)."""

import json

import pytest

from ecological_models.density_dependent_dispersal import run_lineage_test as R


@pytest.fixture
def small(tmp_path, monkeypatch):
    for name, val in dict(RAW=tmp_path / "raw", DATA=tmp_path / "data", G=12, T_PRIMARY=8, SNAPS=(4, 8, 12),
                          STAGE0_SEEDS=[1, 2, 3, 4], STAGE0_F=40, F_CANDIDATES=(10, 20, 40), SEEDS_1A=[5, 6],
                          SEEDS_1B=[7, 8], WORKERS=2, TOTAL_BREEDERS=2000, BOOT=200, HALF_WIDTH_BAR=10.0).items():
        monkeypatch.setattr(R, name, val)
    return tmp_path


def test_pipeline_runs_end_to_end(small):
    R.STAGE = "0"; R.main()
    s0 = json.loads((small / "data" / "stage0_summary.json").read_text())
    assert s0["F"] == 10 and set(s0["cells"]) == {"n2_c0.8", "n5_c0.8"}
    for st in ("1a", "interim", "1b", "analyse"):
        R.STAGE = st
        if st == "1b" and json.loads((small / "data" / "interim.json").read_text())["decision"] != "CONTINUE":
            pytest.skip("interim said STOP on the tiny world")
        R.main()
    s1 = json.loads((small / "data" / "stage1_summary.json").read_text())
    assert len(s1["cells"]) == 4 and s1["verdict"]


def test_stage1b_refuses_without_continue(small):
    (small / "data").mkdir(parents=True)
    (small / "data" / "stage0_summary.json").write_text(json.dumps(dict(verdict="OK", F=10)))
    (small / "data" / "interim.json").write_text(json.dumps(dict(decision="STOP (futility)")))
    R.STAGE = "1b"
    with pytest.raises(RuntimeError):
        R.main()
