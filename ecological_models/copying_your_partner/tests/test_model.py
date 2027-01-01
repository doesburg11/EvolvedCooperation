import numpy as np
import pytest

from ecological_models.copying_your_partner import model as m
from ecological_models.copying_your_partner import run


def test_printed_form_of_parents_equation():
    """Our sum over own type x partner type equals equation 2.4 as written in the paper."""
    rng = np.random.default_rng(0)
    for _ in range(500):
        b, c, TA, TB, a, _ = run.draw(rng)
        p = rng.uniform()
        q, r = 1 - p, 1 - a
        s = (p**2 * (1 + b - c) * (a + r * (p + q * (1 - TB))) + p * q * (1 - c) * (a * (1 - TB) + r * (p + q * (1 - TB)))
             + q * p * (1 + b) * (a * TA + r * p * TA) + q**2 * r * p * TA) / (1 + p * (b - c))
        assert m.parents(p, b, c, TA, TB, a) == pytest.approx(s, abs=1e-12)


def test_recursion_by_simulation():
    """Draw individuals one by one: adults and parents match 2.3 and 2.4."""
    rng, n = np.random.default_rng(1), 4_000_000
    b, c, TA, TB, a, p = 2., .5, .3, .7, .6, .35
    me, partner, other = (rng.random(n) < p for _ in range(3))
    w = 1 + b * partner - c * me
    model = np.where(rng.random(n) < a, partner, other)
    now = np.where(rng.random(n) < np.where(model, TA, TB), model, me)
    assert now.mean() == pytest.approx(m.adults(p, TA, TB), abs=2e-3)
    assert (w * now).sum() / w.sum() == pytest.approx(m.parents(p, b, c, TA, TB, a), abs=2e-3)


def test_fixed_points_and_no_copying():
    for p in (0., 1.):
        assert m.step(p, 2., .5, .3, .7, .6, .8) == pytest.approx(p)
    assert m.step(.5, 2., .5, 0., 0., .6, 1.) < .5      # no copying: defection wins


def test_symmetric_rule():
    """Equal copying rates: cooperation grows exactly when c < b alpha T / (1 - T) (3.4)."""
    rng = np.random.default_rng(2)
    for _ in range(500):
        b, c, T, _, a, v = run.draw(rng)
        limit = b * a * T / (1 - T)
        if abs(c - limit) > .01:
            assert (m.step(.3, b, c, T, T, a, v) > .3) == (c < limit)


def test_regimes_small():
    r = run.check_regimes(n=2000, seed=99)
    assert r['regime_wrong'] == r['equilibrium_wrong'] == 0 and min(r['regimes'].values()) > 0


def test_mixture_is_reached():
    k = (12, .35, .4, .9, .45, 1.)
    for p in (.01, .99):
        for _ in range(5000):
            p = m.step(p, *k)
        assert p == pytest.approx(m.p_star(*k), abs=1e-6)


def test_modifier_reduces_to_base_model():
    x = np.array([.2, .3, .1, .4])
    y = m.modifier_step(x, 2., .5, .3, .7, .6, .6)
    assert y.sum() == pytest.approx(1)
    assert y[0] + y[2] == pytest.approx(m.parents(.3, 2., .5, .3, .7, .6))
    assert m.modifier_growth(12, .35, .4, .9, .45, .45) == pytest.approx(1, abs=1e-9)


def test_neighbours():
    got = {m._neighbour(0, 5) for _ in range(300)}
    assert got == {1, 5, 6}
    assert {m._neighbour(12, 5) for _ in range(1000)} == {6, 7, 8, 11, 13, 16, 17, 18}


def test_lattice_limits():
    f = m.lattice_run(1, 30, 1.3, .5, .0, .0, 3000, False, .5)
    assert f[-1] == 0                                    # costly help, no copying
    f = m.lattice_run(1, 30, 1.3, .01, .9, .0, 3000, False, .5)
    assert f[-1] == 1                                    # only cooperation is copied
    f = m.lattice_run(1, 30, 1.3, .5, .4, .4, 50, False, 1.)
    assert len(f) == 2 and f[-1] == 1


def test_lattice_neutral_mean():
    """No cost, no benefit, no copying: cooperators neither gain nor lose on average, locally and globally."""
    for local in (False, True):
        e = [m.lattice_run(s, 15, 0., 0., 0., 0., 5, local, .5) for s in range(3000)]
        d = np.array([f[-1] - f[0] for f in e])
        assert abs(d.mean()) < 4 * d.std() / np.sqrt(len(d))


def test_lattice_seed_reproducible():
    a, b = (m.lattice_run(7, 20, 1.3, .1, .4, .4, 100, False, .5) for _ in range(2))
    assert np.array_equal(a, b)


def test_switch_cost():
    c = np.array([0., .1, .2])
    assert run.switch(np.array([1., 1., 0.]), c) == pytest.approx(.15)
    assert run.switch(np.array([1., 1., 1.]), c) is None and run.switch(np.array([0., 0., 0.]), c) is None


def test_grids_match_authors_maps():
    import json
    t = json.loads((run.DATA / 'authors_maps.json').read_text())
    for n, s in run.MAPS.items():
        assert np.array(t[n]).shape == (len(s['c']), len(s['x']))
