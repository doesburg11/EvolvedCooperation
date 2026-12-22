"""Tests for the trial machinery of the lasts test (lasts.py)."""

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level2_lasts import lasts as L
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level2_lasts import run_lasts as RL


@pytest.fixture(scope="module")
def resident():
    st, gs, c, gh = L.burnin(42, gens=60)
    return st


def test_burnin_state_is_valid(resident):
    na, nc, VT, Ecar, pos, grid, stock, G, Bg = resident
    L.M.check_init(0, 0, VT, Ecar, pos, grid, stock, G, Bg, L.N)


@pytest.mark.parametrize("kind", ["D0", "Dhalf", "ALLC", "M"])
def test_trial_state_moves_two_founders_and_keeps_everything_else(resident, kind):
    _, _, VT, Ecar, pos, grid, stock, G, Bg = resident
    init, (i, m) = L.trial_state(resident, kind, np.random.default_rng(5))
    na, nc, VT2, E2, pos2, grid2, st2, G2, B2 = init
    assert (na, nc) == (1, 1) and i != m
    order = np.concatenate(([i, m], np.delete(np.arange(len(G)), [i, m])))
    assert np.array_equal(VT2, VT[np.ix_(order, order)])
    assert np.array_equal(pos2, pos[order]) and np.array_equal(E2, Ecar[order]) and np.array_equal(st2, stock)
    assert np.array_equal(G2[1:], G[order][1:]) and np.array_equal(B2[1:], Bg[order][1:])
    assert (G2[0], B2[0]) == L.invader_genes(kind, G[i], Bg[i])
    L.M.check_init(na, nc, VT2, E2, pos2, grid2, st2, G2, B2, L.N)
    assert grid2[pos2[0]] == 0 and grid2[pos2[1]] == 1


def test_invader_genes():
    assert L.invader_genes("D0", 0.9, 0.1) == (0.0, 0.0)
    assert L.invader_genes("Dhalf", 0.9, 0.1) == (0.45, 0.05)
    assert L.invader_genes("ALLC", 0.9, 0.1) == (1.0, 1.0)
    assert L.invader_genes("M", 0.9, 0.1) == (0.9, 0.1)
    with pytest.raises(ValueError):
        L.invader_genes("X", 0.5, 0.5)


def test_trial_is_deterministic_and_chunk_independent(resident):
    init, _ = L.trial_state(resident, "M", np.random.default_rng(3))
    a = L.run_trial(init, "T", 99, g_max=600, chunk=250)
    b = L.run_trial(init, "T", 99, g_max=600, chunk=37)
    for k in ("outcome", "t_end", "sizes"):
        assert a[k] == b[k]


def test_trial_outcome_logic(resident):
    # a D0 founder in a population of discriminators, run to resolution; outcome consistent with sizes
    init, _ = L.trial_state(resident, "D0", np.random.default_rng(1))
    r = L.run_trial(init, "T", 7, g_max=3000)
    RL.validate_trial(r)
    if r["outcome"] == "both_lost":
        for t, (a, m, n) in r["sizes"].items():
            if int(t) >= r["t_end"]:
                assert a == 0 and m == 0


def test_censored_at_horizon(resident):
    init, _ = L.trial_state(resident, "M", np.random.default_rng(4))
    # find a seed whose trial is not resolved after 3 states (both lineages still alive)
    for seed in range(50):
        r = L.run_trial(init, "T", seed, g_max=3)
        if r["outcome"] == "censored":
            assert r["t_end"] == 3
            return
    pytest.skip("no unresolved trial found in 50 seeds")


def test_validate_trial_rejects():
    with pytest.raises(ValueError):
        RL.validate_trial(dict(outcome="x", t_end=5, sizes={}))
    with pytest.raises(ValueError):
        RL.validate_trial(dict(outcome="both_lost", t_end=5, sizes={"50": (3, 1, 3)}))


def test_first_half_and_plan_helpers():
    K = {c: 300 for c in RL.COMBOS}
    jobs = [(ci, k) for ci in range(len(RL.COMBOS)) for k in range(3)]
    order = np.random.default_rng(1).permutation(len(jobs))
    jobs = [jobs[i] for i in order]
    half = RL.first_half(K, jobs)
    for ci in range(len(RL.COMBOS)):
        assert sum(1 for cj, _ in half if cj == ci) == 2


def test_boot_ratio_counts_empty_against_pass():
    rows = [dict(sizes={str(RL.T_PRIMARY): (0, 0, 10)}) for _ in range(20)]
    lo, hi = RL.boot_ratio(rows, np.random.default_rng(0))
    assert hi == np.inf and lo == 0.0


_ELAPSED = [0]


def _fake_run_sp(*args, **kw):
    """Synthetic run: the invader lineage fixes at state 3, then the population size keeps changing."""
    g = kw["gens"]
    if kw["reseed"]:
        _ELAPSED[0] = 0
    t0 = _ELAPSED[0]
    _ELAPSED[0] += g
    c = np.zeros((g + 1, 3), np.int64)
    for j in range(g + 1):
        t = t0 + j
        n = 10 - (t // 10) % 3
        c[j] = (n, 0, n) if t >= 3 else (1, 1, 10)
    out = [None] * 26
    out[0] = c
    out[22] = np.ones((g + 1, 6))
    out[17:22] = [None] * 5
    out[24], out[25] = None, None
    return out


def test_growth_sizes_after_fixation_do_not_depend_on_chunking(monkeypatch):
    monkeypatch.setattr(L.M, "run_sp", _fake_run_sp)
    init = (0, 0, None, None, None, None, None, np.ones(10), None)
    a = L.run_trial(init, "T", 1, g_max=600, chunk=250)
    b = L.run_trial(init, "T", 1, g_max=600, chunk=2)
    assert a["outcome"] == b["outcome"] == "inv_fix" and a["t_end"] == b["t_end"] == 3
    assert a["sizes"] == b["sizes"]
    assert all(v == (10, 0, 10) for v in a["sizes"].values())      # counts at resolution (state 3) are kept


@pytest.mark.parametrize("side,fI,fM,u,expect", [
    ("T", 0, 40, 0, "pass"), ("T", 20, 20, 0, "fail"), ("T", 0, 0, 500, "inconclusive"),
    ("T", 0, 5, 0, "inconclusive"),          # too few marker fixations: no decision
    ("T", 0, 40, 100, "inconclusive"),       # censored trials could all be invader fixations
    ("X", 40, 5, 0, "pass"), ("X", 5, 40, 0, "fail"), ("X", 0, 0, 500, "inconclusive"),
    ("X", 40, 5, 100, "inconclusive")])
def test_fixation_status(side, fI, fM, u, expect):
    assert RL.fixation_status(side, fI, fM, u)[0] == expect


def _res(T_g="pass", T_f="pass", X_g="pass", X_f="pass", stopped=None, ext=0.0, invs=("D0", "Dhalf", "ALLC"),
         x=True):
    res = {}
    for inv in invs:
        res[f"T_{inv}"] = dict(growth=T_g, fixation=T_f, stopped=stopped, extinct_share=ext)
        if x:
            res[f"X_{inv}"] = dict(growth=X_g, fixation=X_f, stopped=None, extinct_share=ext)
    return res


S0_OK = dict(arms={"T": dict(resolves=True), "X": dict(resolves=True)})
S0_X_BAD = dict(arms={"T": dict(resolves=True), "X": dict(resolves=False)})


def test_verdict_paths():
    assert RL.invader_verdict("D0", _res(), S0_OK, True, False) == "passed"
    assert RL.invader_verdict("D0", _res(X_f="fail"), S0_OK, True, False).startswith("failed: (c2) (the control")
    assert RL.invader_verdict("D0", _res(T_f="inconclusive"), S0_OK, True, False).startswith("inconclusive")
    # stationarity and extinction take precedence over futility
    assert RL.invader_verdict("D0", _res(stopped="futility"), S0_OK, False, False).startswith("inconclusive")
    assert RL.invader_verdict("D0", _res(stopped="futility", ext=0.05), S0_OK, True, False).startswith("inconclusive")
    assert RL.invader_verdict("D0", _res(stopped="futility"), S0_OK, True, False) == "failed (stopped for futility)"
    assert RL.invader_verdict("D0", _res(), S0_OK, True, True).startswith("inconclusive: budget")
    # ALLC needs only T; X missing or failing does not matter
    assert RL.invader_verdict("ALLC", _res(x=False), S0_X_BAD, True, False) == "passed"
    assert RL.invader_verdict("ALLC", _res(X_g="fail", X_f="fail"), S0_OK, True, False) == "passed"
    # D0 with X unresolved at Stage 0: inconclusive, not "not tested"
    assert "neutral trials do not finish" in RL.invader_verdict("D0", _res(x=False), S0_X_BAD, True, False)


@pytest.mark.parametrize("name,value", [("ALPHA", 0.01), ("FLOOR_DROP", 0.1), ("CAL_P", 0.01), ("BOOT", 99),
                                        ("BOOT_SEED", 5), ("CONTROL_NOT_APPLICABLE", ())])
def test_code_sha_covers_verdict_settings(monkeypatch, name, value):
    before = RL.code_sha()
    monkeypatch.setattr(RL, name, value)
    assert RL.code_sha() != before


def test_code_sha_covers_imported_settings(monkeypatch):
    before = RL.code_sha()
    monkeypatch.setattr(L.R17, "PDEATH", 0.2)
    assert RL.code_sha() != before


def test_stage0_does_not_launch_after_budget(monkeypatch, tmp_path):
    import json as _json
    launched = []
    rows = [dict(outcome="both_lost", sizes={str(RL.T_PRIMARY): (0, 0, 320)}) for _ in range(3000)]
    monkeypatch.setattr(RL, "DATA", tmp_path)
    (tmp_path / "burnin_summary.json").write_text(_json.dumps(dict(burnins=[dict(stat_cpu_s=3600.0)])))
    monkeypatch.setattr(RL, "_pool", lambda batch: launched.append((batch[0][1], len(batch))))
    monkeypatch.setattr(RL, "read_jobs", lambda tag, arm, inv, k: (rows, 41 * 3600.0))
    monkeypatch.setattr("builtins.print", lambda *a, **k: None)
    RL.stage0()
    assert [a for a, _ in launched] == ["T"]                     # X is not started once the budget is used
    s0 = _json.loads((tmp_path / "stage0_summary.json").read_text())
    assert not s0["arms"]["T"]["resolves"] and not s0["arms"]["X"]["resolves"] and s0["arms"]["X"]["K"] == 0


def test_first_look_lies_inside_stage_2a():
    import math
    K = {c: (1500 if c[0] == "T" else 200) for c in RL.COMBOS}
    jobs = [(ci, k) for ci, c in enumerate(RL.COMBOS) for k in range(K[c] // RL.JOB)]
    jobs = [jobs[i] for i in np.random.default_rng(1).permutation(len(jobs))]
    half = RL.first_half(K, jobs)
    look = half[:math.ceil(0.1 * len(jobs))]
    assert set(look) <= set(half)
