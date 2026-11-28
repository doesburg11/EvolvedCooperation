import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag6b_n500 import run as D
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6b_memory import run as R6


def test_settings_applied_and_restored():
    before = (R6.N, R6.SEEDS, R6.DATA, R6.STEP)
    with D.configured() as mod:
        js = mod.jobs()
        assert mod.N == 500 and len(js) == 200 and sorted({j[2] for j in js}) == list(range(3900, 4000))
        assert mod.DATA == D.HERE / "data" and mod.STEP == "D6" and mod.MEMORY is True
        assert (mod.GENS, mod.G_END, mod.WIN, mod.P_EMP, mod.R_REP) == (4000, 1000, (3001, 4000), 0.75, 0.5)
    assert (R6.N, R6.SEEDS, R6.DATA, R6.STEP) == before


def test_seeds_disjoint():
    earlier = (set(range(0, 20)) | set(range(1000, 1100)) | set(range(2000, 2100)) | set(range(3000, 3900))
               | set(range(4000, 4100)) | {9999})
    assert not (set(D.SETTINGS["SEEDS"]) & earlier)


def test_fisher_threshold_frozen():
    assert D.fisher_p(71) < 0.05 <= D.fisher_p(72)
    assert D.fisher_p(71) == pytest.approx(0.04737, abs=1e-4)


def test_verdict_precedence():
    base = dict(verdict="NOT MET", test_joint=60, shuffled_g500=0, shuffled_window=0)
    assert D.diagnostic_verdict(dict(base, verdict="NO VERDICT (x)"))[0] == "NO VERDICT"
    assert D.diagnostic_verdict(dict(base, verdict="INVALID (x)"))[0] == "NO VERDICT"
    assert D.diagnostic_verdict(dict(base, shuffled_window=21))[0].startswith("UNINTERPRETABLE")
    assert D.diagnostic_verdict(base)[0].startswith("LOWER PASS RATE")
    assert D.diagnostic_verdict(dict(base, verdict="MET", test_joint=80))[0] == "NOT SHOWN"


def test_small_n500_runs_validate(tmp_path):
    extra = dict(DATA=tmp_path, GENS=6, G_END=2, WIN=(3, 6), SEEDS=(3900, 3901))
    (tmp_path / "heartbeats").mkdir()
    (tmp_path / "runs").mkdir()
    with D.configured(extra) as mod:
        out = [mod.run_one(j) for j in mod.jobs()]
        rows = [o[0] for o in out]
        keys = [(r["condition"], r["arm"], r["seed"]) for r in rows]
        mod.validate(rows, dict(zip(keys, [o[1] for o in out])), dict(zip(keys, [o[2] for o in out])))
    assert all(r["n"] == 500 and r["carried_pairs"] == 6 * 250 * 249 for r in rows)


def test_verdict_precedence_competing_cases():
    base = dict(verdict="NOT MET", test_joint=60, shuffled_g500=0, shuffled_window=0)
    assert D.diagnostic_verdict(dict(base, verdict="INVALID (x)", shuffled_g500=50))[0] == "NO VERDICT"
    assert D.diagnostic_verdict(dict(base, shuffled_g500=21))[0].startswith("UNINTERPRETABLE")   # beats Fisher
    assert D.diagnostic_verdict(dict(base, shuffled_g500=20, shuffled_window=20))[0].startswith("LOWER")
    assert D.diagnostic_verdict(dict(base, test_joint=71))[0].startswith("LOWER")
    assert D.diagnostic_verdict(dict(base, test_joint=72))[0] == "NOT SHOWN"


def _view():
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6b_memory import run as m
    return m.N, m.SEEDS[0], str(m.DATA), m.STEP, str(m._hb_path(("main", "test", 3900)))


def test_fork_workers_inherit():
    from concurrent.futures import ProcessPoolExecutor
    with D.configured():
        with ProcessPoolExecutor(2) as ex:
            n, s0, data, step, hb = ex.submit(_view).result()
    assert (n, s0, data, step) == (500, 3900, str(D.HERE / "data"), "D6") and hb.startswith(str(D.HERE / "data"))


def test_restored_after_exception():
    before = (R6.N, R6.DATA)
    with pytest.raises(RuntimeError):
        with D.configured():
            raise RuntimeError
    assert (R6.N, R6.DATA) == before


def test_validator_rejects_wrong_settings(tmp_path):
    extra = dict(DATA=tmp_path, GENS=6, G_END=2, WIN=(3, 6), SEEDS=(3900, 3901))
    (tmp_path / "heartbeats").mkdir()
    (tmp_path / "runs").mkdir()
    with D.configured(extra) as mod:
        out = [mod.run_one(j) for j in mod.jobs()]
        rows = [o[0] for o in out]
        keys = [(r["condition"], r["arm"], r["seed"]) for r in rows]
        counts, audits = dict(zip(keys, [o[1] for o in out])), dict(zip(keys, [o[2] for o in out]))
        for field, val in (("n", 1000), ("step", "6b"), ("seed", 3800), ("carried_pairs", 1.0)):
            bad = [dict(r) for r in rows]
            bad[0][field] = val
            with pytest.raises(ValueError):
                mod.validate(bad, counts, audits)
