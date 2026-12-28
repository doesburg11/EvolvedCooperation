import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import probe as P


def test_nb_stats_hand_grid():
    W = P.W
    # three individuals: 0 at (1,1), 1 at (2,1) (neighbour of 0), 2 at (10,10) (isolated)
    pos = np.array([1 * W + 1, 1 * W + 2, 10 * W + 10])
    G = np.array([0.1, 0.3, 0.7])
    nbm, nu, sx, sy, sxy, sxx = P.nb_stats(pos, G)
    assert nbm == (1 + 1 + 0) / 3
    assert nu == 2                                   # the isolated one is left out
    assert np.isclose(sx, 0.4) and np.isclose(sy, 0.4)
    assert np.isclose(sxy, 0.1 * 0.3 + 0.3 * 0.1) and np.isclose(sxx, 0.01 + 0.09)


def test_nb_stats_wraps_torus():
    W, H = P.W, P.H
    pos = np.array([0, W - 1, (H - 1) * W])          # corners on a torus are neighbours
    G = np.array([0.2, 0.2, 0.2])
    nbm, nu, *_ = P.nb_stats(pos, G)
    assert nu == 3 and nbm == 2


def test_slope_within_state_ignores_drift_of_mean():
    # two states with the same within-state slope 1 but very different means: pooled slope must be 1
    rows = []
    for shift in (0.0, 5.0):
        x = np.array([0.0, 1.0, 2.0]) + shift
        y = x.copy()
        rows.append([3, x.sum(), y.sum(), (x * y).sum(), (x * x).sum()])
    assert np.isclose(P.slope(rows), 1.0)
    rows2 = [[3, 0.0 + 3 * s, 3 * s, 3 * s * s, 3 * s * s] for s in (0.0, 5.0)]   # no variation within a state
    assert np.isnan(P.slope(rows2))


def test_seeds_distinct():
    seeds = {P.SEED0 + 10000 * wi + 1000 * P.ARMS[a] + i for wi, w in enumerate(P.WORLDS) for a in P.WORLDS[w][2]
             for i in range(P.SEEDS)}
    assert len(seeds) == sum(len(P.WORLDS[w][2]) for w in P.WORLDS) * P.SEEDS


def test_sets_cover_worlds():
    assert sorted(P.SETS["base"] + P.SETS["dispersal"] + P.SETS["bands"] + P.SETS["nokin"] + P.SETS["swap"] + P.SETS["swapdose"] + P.SETS["swapfine"] + P.SETS["swapmatch"] + P.SETS["copy"] + P.SETS["copyx"] + P.SETS["pre"][1:]) == sorted(P.WORLDS)
    # set "pre" reruns the copyx world (gate) and adds the three other copy signals
    assert P.SETS["pre"] == ["17c_copyxE1.0_band0-0.2", "17c_preP1.0_band0-0.2", "17c_preP0.25_band0-0.2",
                             "17c_preI0.25_band0-0.2"]
    for w, p, sig in (("17c_preP1.0_band0-0.2", 1.0, "pre"), ("17c_preP0.25_band0-0.2", 0.25, "pre"),
                      ("17c_preI0.25_band0-0.2", 0.25, "income")):
        k = P.WORLDS[w][1](10)
        assert k["imit_sig"] == sig and k["imit_p"] == p and k["imit_neutral"] is False and k["pswap"] == 1.0
    assert "imit_sig" not in P.WORLDS["17c_copyxE1.0_band0-0.2"][1](10)


def test_bands_same_world_as_17c():
    # the band worlds differ from "17c_located_food" only in the gene draw
    for w in P.SETS["bands"]:
        M, kwf, arms = P.WORLDS[w]
        M0, kw0, _ = P.WORLDS["17c_located_food"]
        assert M is M0 and kwf is kw0 and arms == ("T", "X")
        assert P.GLO[w] == float(w.split("band")[1].split("-")[0])
        assert np.isclose(P.GLO[w] + P.GMAX, float(w.split("-")[1]))


def test_draw_genes_uses_band():
    rng = np.random.default_rng(1)
    for w, lo in [("17c_located_food", 0.0), ("17c_band0.2-0.4", 0.2), ("17c_band0.4-0.6", 0.4), ("17c_band0.6-0.8", 0.6)]:
        g = P.draw_genes(w, rng, 5000)
        assert g.min() >= lo and g.max() <= lo + P.GMAX
        assert abs(g.mean() - (lo + P.GMAX / 2)) < 0.005


def test_job_draws_genes_through_draw_genes():
    import inspect
    src = inspect.getsource(P.job)
    assert "st[7] = draw_genes(world, rng, n0)" in src and "uniform" not in src


def test_nokin_set():
    assert P.SETS["nokin"] == ["17c_band0.4-0.6_pdisp0", "17c_band0.4-0.6_pdisp1.0"]
    for w, pd in zip(P.SETS["nokin"], (0.0, 1.0)):
        M, kwf, arms = P.WORLDS[w]
        assert M is P.T20.M and arms == ("T", "X") and P.GLO[w] == 0.4
        k, k0 = kwf(10), P.kw_17c_pdisp(10, pd)
        assert k == k0 and k["pdisp"] == pd


def test_swap_set():
    assert len(P.SETS["swap"]) == 4
    for w in P.SETS["swap"]:
        M, kwf, arms = P.WORLDS[w]
        ps = 1.0 if "swap1.0" in w else 0.0
        k = kwf(10)
        assert M is P.MS and arms == ("T", "X") and k["pswap"] == ps and k["pdisp"] == 0.0
        assert P.GLO.get(w, 0.0) == (0.4 if "band0.4" in w else 0.0)


def test_swapdose_set():
    assert len(P.SETS["swapdose"]) == 3
    for w, ps in zip(P.SETS["swapdose"], (0.25, 0.5, 0.75)):
        M, kwf, arms = P.WORLDS[w]
        assert M is P.MS and arms == ("T",) and kwf(10)["pswap"] == ps and P.GLO.get(w, 0.0) == 0.0


def test_swapfine_set():
    assert len(P.SETS["swapfine"]) == 2
    for w, ps in zip(P.SETS["swapfine"], (0.05, 0.1)):
        M, kwf, arms = P.WORLDS[w]
        assert M is P.MS and arms == ("T",) and kwf(10)["pswap"] == ps and P.GLO.get(w, 0.0) == 0.0


def test_swapmatch_set():
    assert P.SETS["swapmatch"] == ["17c_swapmatch1.0_band0-0.2"]
    M, kwf, arms = P.WORLDS["17c_swapmatch1.0_band0-0.2"]
    k = kwf(10)
    assert M is P.MS and arms == ("T",) and k["pswap"] == 1.0 and k["swapmatch"] is True and k["genes"]


def test_copyx_set():
    assert P.SETS["copyx"] == ["17c_copyxE1.0_band0-0.2"] and "17c_copyxE1.0_band0-0.2" not in P.SETS["copy"]
    assert P.WORLDS["17c_copyxE1.0_band0-0.2"][2] == ("T", "X")
