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


def test_code_sha_ignores_execution_controls(monkeypatch):
    sha = R.code_sha()
    monkeypatch.setattr(R, "STAGE", "analyse")
    monkeypatch.setattr(R, "WORKERS", 3)
    assert R.code_sha() == sha
    monkeypatch.setattr(R, "GENS", 999)                  # a registered setting does change it
    assert R.code_sha() != sha
    monkeypatch.setattr(R, "GENS", 1000)
    assert R.code_sha() == sha
    monkeypatch.setattr(R.R17, "PDEATH", 0.2)            # so does a rung-17b parameter used by the job
    assert R.code_sha() != sha


def test_fisher_excludes_ties(monkeypatch):
    # Codex's case: A 65 wins / 35 losses, S 13 wins / 7 losses / 80 ties -> tie-excluded Fisher p ~ 0.595, (c) fails
    import numpy as np
    seeds = list(range(100))
    monkeypatch.setattr(R, "SEEDS_1A", seeds[:50]); monkeypatch.setattr(R, "SEEDS_1B", seeds[50:])
    table = {"test": [(5, 1)] * 65 + [(1, 5)] * 35, "shuffled": [(5, 1)] * 13 + [(1, 5)] * 7 + [(0, 0)] * 80}

    def fake_tally(stage_dir, arm, sd, t):
        rows = table[arm]
        gt = sum(d > m for d, m in rows); lt = sum(d < m for d, m in rows)
        return rows, gt, lt, len(rows) - gt - lt

    class D(dict):
        pass

    def fake_load(path):
        d = D(counts=np.full((R.GENS + 1, 3), 10), genestate=np.zeros((R.GENS + 1, 6)))
        return d, {}

    monkeypatch.setattr(R, "tally", fake_tally)
    monkeypatch.setattr(R, "load", fake_load)
    written = {}
    monkeypatch.setattr(R, "DATA", type("P", (), {"__truediv__": lambda self, n: type("F", (), {
        "write_text": lambda self2, t: written.setdefault("s", t)})()})())
    R.analyse()
    import json
    s = json.loads(written["s"])
    assert s["a"] and s["b"] and not s["c"] and abs(s["p_fisher"] - 0.595) < 0.01 and s["verdict"] == "arises: failed"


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
