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
    assert sorted(P.SETS["base"] + P.SETS["dispersal"]) == sorted(P.WORLDS)
