"""Unit tests of the Gavrilets (2012) model code. Short runs only; no registered result."""

import numpy as np
import pytest

from pair_bonding.gavrilets2012.model import _draw_pairs, _make_child, simulate


def run(seed=1, G=20, N=4, alpha=1.0, beta=3.0, gamma=0.5, sigma=1.0, omega=1.0, eps=0.05,
        mu=1e-2, generations=40, record_every=10, rank_dependent=True, f_evolves=True,
        p_init=0.3, f_init=0.3):
    return simulate(seed, G, N, alpha, beta, gamma, sigma, omega, eps, mu, 0.05, generations,
                    record_every, rank_dependent, f_evolves, p_init, f_init)


def test_same_seed_same_result_and_other_seed_differs():
    a, b, c = run(seed=3), run(seed=3), run(seed=4)
    for x, y in zip(a, b):
        assert np.array_equal(x, y)
    assert not np.array_equal(a[6], c[6])


def test_shapes_and_bounds():
    rec_t, p_rank, f, B, P, filled, male_p, fem_f = run()
    assert list(rec_t) == [0, 10, 20, 30, 40]
    assert p_rank.shape == (5, 4) and male_p.shape == (20, 4, 2, 4) and fem_f.shape == (20, 4, 2)
    for x in (p_rank, f, P, male_p, fem_f):
        assert x.min() >= 0.0 and x.max() <= 1.0


def test_without_mutation_traits_fertility_and_paternity_follow_the_formulas():
    p, f, gamma, alpha, eps = 0.4, 0.3, 0.5, 2.0, 0.05
    rec_t, p_rank, rf, B, P, filled, male_p, fem_f = run(mu=0.0, p_init=p, f_init=f, gamma=gamma,
                                                         alpha=alpha, eps=eps)
    expect_P = 1 - (1 - f) * (1 - gamma * p)
    expect_B = (1 + p) ** alpha * (1 - eps * expect_P ** 4)
    assert np.allclose(p_rank, p) and np.allclose(rf, f)
    assert np.allclose(P, expect_P) and np.allclose(B, expect_B)
    assert np.all(male_p == p) and np.all(fem_f == f)


def test_switched_off_loci_do_not_change():
    out = run(mu=1.0, f_evolves=False, rank_dependent=False, generations=5, record_every=5)
    male_p, fem_f = out[6], out[7]
    assert np.all(fem_f == 0.3)                        # faithfulness locus frozen
    assert np.all(male_p == male_p[:, :, :, :1])       # one value for all ranks
    assert not np.all(male_p == 0.3)                   # the provisioning locus did mutate


def _children(n, pat_value, weights, mu=0.0, rank_dependent=True, f_evolves=True):
    """Children of female 0 in one group of 2: male 0 (her mate) carries 1.0, male 1 carries 0.0."""
    N = 2
    fem_p = np.full((1, N, 2, N), 0.5)
    fem_f = np.full((1, N, 2), 0.5)
    male_p = np.zeros((1, N, 2, N))
    male_p[0, 0] = 1.0
    male_f = np.zeros((1, N, 2))
    male_f[0, 0] = 1.0
    mate = np.zeros((1, N), dtype=np.int64)
    pat = np.full((1, N), pat_value)
    cum_w = np.cumsum(np.array([weights], dtype=np.float64), axis=1)
    child_p, child_f = np.zeros((2, N)), np.zeros(2)
    out_p, out_f = np.zeros((n, 2, N)), np.zeros((n, 2))
    np.random.seed(0)
    simulate(0, 2, 2, 1.0, 3.0, 0.5, 1.0, 1.0, 0.05, 0.0, 0.05, 0, 1, True, True, 0.0, 0.0)  # seeds numba
    for k in range(n):
        _make_child(0, 0, child_p, child_f, fem_p, fem_f, male_p, male_f, mate, pat, cum_w, N,
                    mu, 0.05, rank_dependent, f_evolves)
        out_p[k], out_f[k] = child_p, child_f
    return out_p, out_f


def test_father_is_the_mate_with_probability_P_else_drawn_by_contest_weight():
    n = 40000
    # P = 0.6; contest weights 1 : 3, so the mate sires 0.6 + 0.4 * 0.25 = 0.70 of the children.
    out_p, out_f = _children(n, 0.6, [1.0, 3.0])
    assert abs(out_p[:, 1, 0].mean() - 0.70) < 0.01    # paternal allele of the provisioning locus
    assert abs(out_f[:, 1].mean() - 0.70) < 0.01       # paternal allele of the faithfulness locus
    assert np.all(out_p[:, 0] == 0.5) and np.all(out_f[:, 0] == 0.5)   # maternal alleles
    # P = 0: contest only.
    out_p, _ = _children(n, 0.0, [1.0, 3.0])
    assert abs(out_p[:, 1, 0].mean() - 0.25) < 0.01
    # P = 1: the mate sires all.
    out_p, _ = _children(2000, 1.0, [1.0, 3.0])
    assert np.all(out_p[:, 1] == 1.0)


def test_nobody_fights_means_equal_shares():
    out_p, _ = _children(40000, 0.0, [0.0, 0.0])
    assert abs(out_p[:, 1, 0].mean() - 0.5) < 0.01


def test_mutation_steps_stay_within_the_width_and_ranks_mutate_independently():
    out_p, out_f = _children(5000, 1.0, [1.0, 1.0], mu=1.0)
    d = out_p[:, 0] - 0.5                              # maternal copy started at 0.5
    assert np.abs(d).max() <= 0.05 + 1e-12 and np.abs(d).mean() > 0.02
    assert abs(np.corrcoef(d[:, 0], d[:, 1])[0, 1]) < 0.05
    assert np.abs(out_f[:, 0] - 0.5).max() <= 0.05 + 1e-12
    assert out_p[:, 1].max() <= 1.0                    # paternal copy started at 1.0: kept within [0, 1]
    assert out_p[:, 1].min() >= 0.95


def _assortative_share(omega, n=40000):
    """Two males (p = 0, 1) and two females (f = 0, 1): how often the two high ones pair."""
    N = 2
    p, f = np.array([0.0, 1.0]), np.array([0.0, 1.0])
    psi = np.zeros((N, N))
    free_m, free_f = np.zeros(N, dtype=np.int64), np.zeros(N, dtype=np.int64)
    mate = np.zeros(N, dtype=np.int64)
    hits = 0
    for _ in range(n):
        _draw_pairs(p, f, omega, N, psi, free_m, free_f, mate)
        assert sorted(mate) == [0, 1]                  # one to one
        hits += mate[1] == 1
    return hits / n


def test_pair_drawing_matches_the_stated_probabilities():
    simulate(5, 2, 2, 1.0, 3.0, 0.5, 1.0, 1.0, 0.05, 0.0, 0.05, 0, 1, True, True, 0.0, 0.0)  # seeds numba
    # First pair proportional to exp(omega f p): weights e^omega, 1, 1, 1. The high male and the
    # high female end up together if the first pair drawn is (high, high) or (low, low).
    e = np.exp(2.0)
    assert abs(_assortative_share(2.0) - (e + 1) / (e + 3)) < 0.01
    assert abs(_assortative_share(0.0) - 0.5) < 0.01


def test_the_two_loci_are_inherited_independently():
    N = 2
    fem_p = np.zeros((1, N, 2, N))
    fem_p[0, 0, 1] = 1.0                               # mother: provisioning alleles 0 and 1
    fem_f = np.zeros((1, N, 2))
    fem_f[0, 0, 1] = 1.0                               # mother: faithfulness alleles 0 and 1
    male_p = np.zeros((1, N, 2, N))
    male_p[0, 0, 1] = 1.0                              # father heterozygous at both loci too
    male_f = np.zeros((1, N, 2))
    male_f[0, 0, 1] = 1.0
    mate = np.zeros((1, N), dtype=np.int64)
    pat = np.ones((1, N))
    cum_w = np.ones((1, N))
    child_p, child_f = np.zeros((2, N)), np.zeros(2)
    simulate(6, 2, 2, 1.0, 3.0, 0.5, 1.0, 1.0, 0.05, 0.0, 0.05, 0, 1, True, True, 0.0, 0.0)  # seeds numba
    n = 40000
    got = np.zeros((n, 4))
    for k in range(n):
        _make_child(0, 0, child_p, child_f, fem_p, fem_f, male_p, male_f, mate, pat, cum_w, N,
                    0.0, 0.05, True, True)
        assert child_p[0, 0] == child_p[0, 1] and child_p[1, 0] == child_p[1, 1]   # whole vectors
        got[k] = child_p[0, 0], child_p[1, 0], child_f[0], child_f[1]
    assert np.abs(got.mean(axis=0) - 0.5).max() < 0.01          # each allele half the time
    c = np.corrcoef(got.T)
    assert np.abs(c[np.triu_indices(4, 1)]).max() < 0.02        # no linkage, no parent coupling


def test_analysis_refuses_incomplete_or_mismatched_run_files(tmp_path, monkeypatch):
    from pair_bonding.gavrilets2012 import analyze, config, run as run_module
    monkeypatch.setattr(analyze, "DATA", tmp_path)
    monkeypatch.setattr(run_module, "DATA", tmp_path)
    monkeypatch.setattr(config, "G", 4)
    params = dict(N=4, alpha=1.0, beta=3.0, gamma=0.5, sigma=1.0, omega=1.0, eps=0.05,
                  generations=1000, rank_dependent=True, f_evolves=True, p_init=0.0, f_init=0.0)
    run_module.run_one(("main", "X", 7, params))
    assert analyze.load("main", "X", 7, params)["t"][-1] == 1000
    for wrong in (dict(params, generations=2000), dict(params, omega=0.0)):
        with pytest.raises(ValueError):
            analyze.load("main", "X", 7, wrong)
    monkeypatch.setattr(config, "MU", 5e-3)
    with pytest.raises(ValueError):
        analyze.load("main", "X", 7, params)


def test_amended_engine_check_uses_longer_runs_and_the_same_settings_otherwise():
    from pair_bonding.gavrilets2012 import analyze, run as run_module
    first = {(j[1], j[2]): j[3] for j in run_module.jobs("engine")}
    amended = {(j[1], j[2]): j[3] for j in run_module.jobs("engine_amended")}
    assert first.keys() == amended.keys() and len(first) == 12
    for k in first:
        assert first[k]["generations"] == 4000 and amended[k]["generations"] == 20000
        assert {x: v for x, v in first[k].items() if x != "generations"} == \
               {x: v for x, v in amended[k].items() if x != "generations"}
    assert run_module.STEPS == ("engine_amended", "main")
