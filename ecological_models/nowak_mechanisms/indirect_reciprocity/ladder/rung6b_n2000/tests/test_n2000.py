import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6b_memory import run as R6
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6b_n2000 import run as D


def test_settings_applied_and_restored():
    before = (R6.N, R6.SEEDS, R6.DATA, R6.STEP, R6.LAUNCH_MAX_CPU_H, R6.BUDGET_CPU_H)
    with D.configured() as mod:
        assert (mod.N, mod.LAUNCH_MAX_CPU_H, mod.BUDGET_CPU_H, mod.STEP) == (2000, 200.0, 320.0, "6b-N2000")
        js = mod.jobs()
        assert len(js) == 200 and sorted({j[2] for j in js}) == list(range(4100, 4200))
        assert mod.DATA == D.HERE / "data" and mod.MEMORY is True
        assert (mod.GENS, mod.G_END, mod.WIN, mod.P_EMP, mod.R_REP) == (4000, 1000, (3001, 4000), 0.75, 0.5)
    assert (R6.N, R6.SEEDS, R6.DATA, R6.STEP, R6.LAUNCH_MAX_CPU_H, R6.BUDGET_CPU_H) == before


def test_seeds_disjoint():
    earlier = (set(range(0, 20)) | set(range(1000, 1100)) | set(range(2000, 2100)) | set(range(3000, 4100))
               | {9999})
    assert not (set(D.SETTINGS["SEEDS"]) & earlier)


def test_fisher_threshold_frozen():
    assert D.fisher_p(91) < 0.05 <= D.fisher_p(90)
    assert D.fisher_p(91) == pytest.approx(0.04825, abs=1e-4)


def test_verdicts():
    base = dict(verdict="MET", test_joint=91, shuffled_g500=0, shuffled_window=0)
    assert D.verdicts(dict(base, verdict="NO VERDICT (x)"))[:2] == ("NO VERDICT", "NO VERDICT")
    assert D.verdicts(dict(base, verdict="NOT MET", shuffled_g500=21))[1].startswith("UNINTERPRETABLE")
    assert D.verdicts(base)[:2] == ("MET", "HIGHER PASS RATE AT N = 2,000")
    assert D.verdicts(dict(base, test_joint=90))[1] == "NOT SHOWN"


def _view():
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6b_memory import run as m
    return m.N, m.SEEDS[0], m.BUDGET_CPU_H, m.LAUNCH_MAX_CPU_H


def test_fork_workers_inherit():
    from concurrent.futures import ProcessPoolExecutor
    with D.configured():
        with ProcessPoolExecutor(2) as ex:
            assert ex.submit(_view).result() == (2000, 4100, 320.0, 200.0)


def test_small_n2000_run_validates(tmp_path):
    extra = dict(DATA=tmp_path, GENS=2, G_END=1, WIN=(1, 2), SEEDS=(4100,))
    (tmp_path / "heartbeats").mkdir()
    (tmp_path / "runs").mkdir()
    with D.configured(extra) as mod:
        out = [mod.run_one(j) for j in mod.jobs()]
        rows = [o[0] for o in out]
        keys = [(r["condition"], r["arm"], r["seed"]) for r in rows]
        mod.validate(rows, dict(zip(keys, [o[1] for o in out])), dict(zip(keys, [o[2] for o in out])))
    assert all(r["n"] == 2000 and r["carried_pairs"] == 2 * 1000 * 999 for r in rows)


def test_verdict_boundaries():
    base = dict(verdict="MET", test_joint=91, shuffled_g500=0, shuffled_window=0)
    assert D.verdicts(dict(base, verdict="INVALID (x)", shuffled_g500=50))[:2] == ("NO VERDICT", "NO VERDICT")
    assert D.verdicts(dict(base, verdict="NOT MET", shuffled_window=21))[1].startswith("UNINTERPRETABLE")
    assert D.verdicts(dict(base, shuffled_g500=20, shuffled_window=20))[1] == "HIGHER PASS RATE AT N = 2,000"


def test_launch_gate_uses_200(monkeypatch, tmp_path):
    with D.configured(dict(DATA=tmp_path)) as mod:
        monkeypatch.setattr(mod, "git_state", lambda: ("abc", True))
        monkeypatch.setattr(mod, "benchmark", lambda: (1.0, 200.5))
        with pytest.raises(SystemExit, match="200.0 \\(launch gate\\)"):
            mod.main()
        assert not (tmp_path / "rung6b.attempt").exists()
