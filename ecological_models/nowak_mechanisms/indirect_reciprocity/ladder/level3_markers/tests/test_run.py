"""Pipeline smoke test of level3_markers/run.py on a small grid (outputs discarded; not a registered run)."""

import json

import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level3_markers import run as R


@pytest.fixture
def small(tmp_path, monkeypatch):
    for name, val in dict(RAW=tmp_path / "raw", DATA=tmp_path / "data", N=300, GRID=(20, 15), FOOD=296, GENS=12,
                          T_PRIMARY=12, T_REPORT=(6, 12), SEEDS_0=[1, 2, 3, 4], SEEDS_1A=[5, 6], SEEDS_1B=[7, 8],
                          WORKERS=2, INTERIM_MIN=0, P_CAL=0.0).items():
        monkeypatch.setattr(R, name, val)
    return tmp_path


def test_pipeline_end_to_end(small):
    for st in ("0", "1a", "interim", "1b", "analyse"):
        R.STAGE = st
        R.main()
    s1 = json.loads((small / "data" / "stage1_summary.json").read_text())
    assert set(s1["arms"]) == {"test", "shuffled"} and s1["verdict"].startswith("arises")
    for arm in s1["arms"].values():
        assert arm["D_gt_M"] + arm["D_lt_M"] + arm["ties"] == 4


def test_1b_refuses_after_stop(small):
    (small / "data").mkdir(parents=True)
    (small / "data" / "stage0_summary.json").write_text(json.dumps(dict(verdict="OK")))
    (small / "data" / "interim.json").write_text(json.dumps(dict(decision="STOP (futility)")))
    R.STAGE = "1b"
    with pytest.raises(RuntimeError):
        R.main()


def test_validate_run_rejects_bad_start(small):
    import numpy as np
    R.STAGE = "0"
    R.main()
    d = np.load(small / "raw" / "stage0" / "test_1.npz")
    R.validate_run(d["counts"], d["genestate"], d["ghist"], True)
    with pytest.raises(ValueError):
        R.validate_run(d["counts"], d["genestate"], d["ghist"], False)     # calibration start is not the test start
    bad = d["counts"].copy(); bad[3, 0] = bad[3, 2] + 1
    with pytest.raises(ValueError):
        R.validate_run(bad, d["genestate"], d["ghist"], True)
