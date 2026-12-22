"""Tests for the level-2 model copy: init/reseed leave every old path unchanged and continue a run exactly."""

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level2_lasts import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level3_markers import model as M3
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import run as R17

GRID = (10, 8)
N = 80
FOOD = 80


def _kw(**extra):
    kw = dict(gens=extra.pop("gens", 20), n=N, k=R17.K, b=R17.B_, c=R17.C_, s=R17.S_, pe=R17.P_EMP, r=R17.R_REP,
              memory=True, lam=R17.LAM, kappa=R17.KAPPA, food=FOOD, starve=True, theta=R17.THETA, ro=R17.RO,
              fcap=R17.FCAP, share=True, forage=True, pdeath=R17.PDEATH, catch=R17.CATCH, genes=True,
              sigma=R17.SIGMA, rand_place=True, imit_p=0.0)
    kw.update(extra)
    return kw


def _sp(mod, start, arm, seed, mu=0.001, **extra):
    return mod.run_sp(R17.Q, R17.O, R17.E, R17.A, mu, start, arm, seed, GRID, **_kw(**extra))


def _same(a, b):
    assert len(a) == len(b)
    for x, y in zip(a, b):
        x, y = np.asarray(x), np.asarray(y)
        assert x.shape == y.shape and np.array_equal(x, y, equal_nan=True)


@pytest.mark.parametrize("arm", [0, 1])
@pytest.mark.parametrize("markers", [False, True])
def test_default_path_equals_level3(arm, markers):
    st = (0.1, 0.8, 0.1)
    _same(_sp(M, st, arm, 3, markers=markers, return_state=True),
          _sp(M3, st, arm, 3, markers=markers, return_state=True))


def _state(out):
    c = np.asarray(out[0])
    VT, Ecar, pos, grid, stock = out[17:22]
    G, Bg = out[24], out[25]
    return (int(c[-1, 0]), int(c[-1, 1]), VT, Ecar, pos, grid, stock, G, Bg)


@pytest.mark.parametrize("arm", [0, 1])
def test_continuation_equals_uninterrupted(arm):
    st = (0.1, 0.8, 0.1)
    whole = _sp(M, st, arm, 11, gens=30, return_state=True)
    first = _sp(M, st, arm, 11, gens=12, return_state=True)
    rest = _sp(M, st, arm, 0, gens=18, return_state=True, init=_state(first), reseed=False)
    cw, cr = np.asarray(whole[0]), np.asarray(rest[0])
    assert np.array_equal(cw[12:], cr)
    gw, gr = np.asarray(whole[22]), np.asarray(rest[22])        # genestate
    assert np.array_equal(gw[12:], gr, equal_nan=True)
    for i in range(17, 22):                                      # final VT, Ecar, pos, grid, stock
        assert np.array_equal(np.asarray(whole[i]), np.asarray(rest[i]))
    assert np.array_equal(whole[24], rest[24]) and np.array_equal(whole[25], rest[25])
    # transition audits and per-transition histories after the split are identical too
    for i in (1, 5, 6, 7, 8, 9, 11, 13, 14, 15, 16, 23):
        assert np.array_equal(np.asarray(whole[i])[12:], np.asarray(rest[i])), i


def test_init_reseed_is_deterministic():
    st = (0.1, 0.8, 0.1)
    s0 = _state(_sp(M, st, 0, 2, gens=10, return_state=True))
    a = _sp(M, None, 0, 77, mu=0.0, gens=15, init=s0)
    b = _sp(M, None, 0, 77, mu=0.0, gens=15, init=s0)
    _same(a, b)


def test_init_rejects_bad_states():
    st = (0.1, 0.8, 0.1)
    na, nc, VT, Ecar, pos, grid, stock, G, Bg = _state(_sp(M, st, 0, 2, gens=10, return_state=True))
    bad_grid = grid.copy()
    bad_grid[bad_grid >= 0][:1] = -1
    j = int(np.nonzero(grid >= 0)[0][0])
    bad_grid[j] = -1
    for init in [(na, nc, VT, Ecar, pos, bad_grid, stock, G, Bg),
                 (na, nc, VT, Ecar, pos, grid, stock, np.where(G > 0.5, 1.5, G), Bg),
                 (len(G), 1, VT, Ecar, pos, grid, stock, G, Bg),
                 (na, nc, VT[:-1, :-1], Ecar, pos, grid, stock, G, Bg)]:
        with pytest.raises(ValueError):
            _sp(M, None, 0, 1, mu=0.0, gens=2, init=init)
    with pytest.raises(ValueError):
        _sp(M, None, 0, 1, mu=0.0, gens=2, init=(na, nc, VT, Ecar, pos, grid, stock, G, Bg), markers=True)
