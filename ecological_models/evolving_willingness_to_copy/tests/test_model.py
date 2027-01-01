import numpy as np
import pytest

from ecological_models.copying_your_partner import model as base
from ecological_models.evolving_willingness_to_copy import model as m
from ecological_models.evolving_willingness_to_copy import run


def one(t, w, seed, c=.1, T=.4, who=m.NEIGHBOUR, local=False, b=1.3, mu_t=0., mu_w=0.):
    """One generation from a layout."""
    np.random.seed(seed)
    _seed(seed)
    N = len(t)
    t, w = t.copy(), w.copy()
    t2, w2, pay = np.empty(N, np.int8), np.empty(N, np.int8), np.zeros(N)
    m._generation(t, w, t2, w2, pay, np.zeros(N, np.int64), np.arange(N), int(N ** .5), b, c, T, who, local, mu_t, mu_w)
    return t, pay, t2, w2


from numba import njit  # noqa: E402


@njit
def _seed(s):
    np.random.seed(s)


@pytest.mark.parametrize('local', [False, True])
def test_same_as_the_papers_lattice_when_all_are_willing(local):
    """Two types, everybody fully willing, neighbour copying: the rebuilt lattice of Cohen et al."""
    n = 20
    start = (np.random.default_rng(0).random((n, n)) < np.where(np.arange(n) < n // 2, .8, .2)).ravel()
    a = np.array([base.one_generation(s, start.astype(np.int8), n, 1.3, .1, .4, .4, local) for s in range(3000)])
    b = []
    for s in range(3000):
        t, pay, t2, _ = one(np.where(start, m.C, m.D).astype(np.int8), np.full(n * n, 4, np.int8), 10_000 + s, local=local)
        b.append(((t == m.C).mean(), pay.mean(), (t2 == m.C).mean()))
    b = np.array(b)
    z = (a.mean(0) - b.mean(0)) / np.sqrt((a.var(0) + b.var(0)) / 3000)
    assert np.abs(z).max() < 4


def test_unwilling_never_change_type():
    rng = np.random.default_rng(1)
    t, w = rng.integers(0, 3, 400).astype(np.int8), rng.integers(0, 2, 400).astype(np.int8) * 4
    for who in (0, 1, 2):
        now = one(t, w, 3, T=1., who=who)[0]
        assert np.all(now[w == 0] == t[w == 0]) and np.any(now[w == 4] != t[w == 4])


def test_partner_is_the_one_played_with():
    """Two individuals, each initiating at most once: a defector that became a cooperator was helped first."""
    for who, always in ((m.PARTNER, True), (m.NEIGHBOUR, False)):
        seen = []
        for s in range(3000):
            t = np.full(25, m.D, np.int8)
            t[12] = m.C
            now, pay, *_ = one(t, np.full(25, 4, np.int8), s, T=1., who=who, c=0.)
            seen += [pay[i] > 1 for i in range(25) if i != 12 and now[i] == m.C]
        # with T = 1 a pair swaps types, so a later link in the chain can follow; the partner always gained at least once
        assert (np.mean(seen) == 1) == always


def test_half_helper_and_never_copier():
    t = np.array([m.H, m.D, m.D, m.D], np.int8)
    got = [one(t, np.zeros(4, np.int8), s, c=.2, b=2.)[1].max() for s in range(200)]
    assert max(got) == pytest.approx(2.)            # half the benefit, alone
    assert m.never_copier_growth(1.3, .03) > 1 and m.never_copier_growth(1.3, 0.) == 1


@pytest.mark.parametrize('local', [False, True])
def test_neutral_selection_and_inheritance(local):
    """No payoffs, nobody copies: types and levels keep their share on average and travel together."""
    rng = np.random.default_rng(2)
    t = rng.integers(0, 3, 225).astype(np.int8)
    w = (t + 1).astype(np.int8)
    d = []
    for s in range(3000):
        _, _, t2, w2 = one(t, w, s, b=0., c=0., T=0., local=local)
        assert np.array_equal(w2, t2 + 1)
        d.append((t2 == m.C).mean() - (t == m.C).mean())
    assert abs(np.mean(d)) < 4 * np.std(d) / np.sqrt(3000) + (.01 if local else 0)     # edges weigh a little when local


def test_mutation_rates():
    t = np.full(10_000, m.D, np.int8)
    _, _, t2, w2 = one(t, np.zeros(10_000, np.int8), 5, mu_t=.3, mu_w=.5)
    assert (t2 != 0).mean() == pytest.approx(.2, abs=.02) and (w2 != 0).mean() == pytest.approx(.4, abs=.02)
    assert set(np.unique(t2)) <= {0, 1, 2}


def test_invade_neutral_share():
    """A label without any effect, same willingness as all: takes over about once in N."""
    full, w = np.full(49, m.C, np.int8), np.full(49, 4, np.int8)
    o = m.invade(1, 7, 1.3, .1, .8, m.PARTNER, True, full, w, m.MARK_C, 4, 20_000, 20_000, np.array([1, 5]))
    share = (o[:, -1] == 1).mean()
    assert abs(share - 1 / 49) < 4 * np.sqrt(1 / 49 / 20_000) + .002 and (o[:, -1] != 2).all()


def _arms(**k):
    a = {n: dict(holds=60, runs=60, help=.9) for n in run.LONG}
    a['A']['holds'], a['Z']['help'] = 0, .5
    for n, v in k.items():
        a[n].update(v)
    return a


def _trials(**k):
    lo, hi = dict(takeovers=0, growth200=[.1, .05, .2], growth1000=[.1, .05, .2]), dict(takeovers=900, growth200=[5, 4, 6], growth1000=[5, 4, 6])
    mark = dict(takeovers=100, growth200=[1, .9, 1.1], growth1000=[1, .9, 1.1])
    t = {}
    for n in run.TRIALS:
        v = mark if 'mark' in n else hi if n == 'arise_M_C' or n.startswith('last_A') else lo
        t[n] = dict(trials=50_000, undecided=0, share=run.bounds(v['takeovers'], 50_000), **v)
    for n, v in k.items():
        t[n].update(v)
    return t


def test_verdict():
    share = lambda x, n=50_000: run.bounds(x, n)
    full = run.judge(_arms(), _trials())
    assert full['level'] == 'level 1' and full['criteria']['link'] and full['cheating_wins_in_control']
    assert run.judge(_arms(M=dict(holds=10)), _trials())['level'].startswith('levels 2 and 3')
    assert 'invalid' in run.judge(_arms(Z=dict(help=.6)), _trials())['level']
    bad = run.judge(_arms(), _trials(last_M_D0=dict(takeovers=300, share=share(300))))
    assert bad['level'] == 'level 3' and bad['criteria']['B2_D0'] is False
    half = run.judge(_arms(), _trials(last_M_H0=dict(takeovers=20, share=share(20))))
    assert half['criteria']['B2_H0'] is False and 'full cheaters only' in half['level']
    both_ = run.judge(_arms(), _trials(last_M_H0=dict(takeovers=950, share=share(950))))
    assert both_['criteria']['link'] is False and 'full cheaters only' in both_['level']
    open_ = run.judge(_arms(), _trials(last_M_H0=dict(undecided=2000)))
    assert open_['criteria']['B2_H0'] is None and open_['level'] == 'level 3'
    few = run.judge(_arms(), _trials(last_M_mark0=dict(takeovers=5)))
    assert few['criteria']['B2_D0'] is None and few['level'] == 'level 3'
    assert run.judge(_arms(), _trials(arise_M_mark=dict(takeovers=5)))['criteria']['A2'] is None
    assert run.judge(_arms(), _trials(last_A_mark0=dict(takeovers=5)))['criteria']['B3_D0'] is None
    slow = run.judge(_arms(), _trials(last_M_D0=dict(undecided=2000)))
    assert slow['criteria']['B2_D0'] is None and slow['criteria']['B2_H0'] is True and slow['criteria']['link'] is None
    weak = run.judge(_arms(), _trials(arise_M_C=dict(takeovers=300, share=[0., .01])))
    assert weak['criteria']['link'] is False and weak['level'].startswith('levels 2 and 3')


def test_settings_match_registration():
    assert [n for n, v in run.LONG.items() if v[0] != 100] == ['M_side50']
    assert run.TRIALS['last_M_H0'][-1] == 200_000 and run.TRIALS['last_M_D0'][-1] == 100_000
    assert run.TRIALS['arise_M_C'][-1] == 20_000 and run.TRIALS['last_A_D0'][-1] == 20_000


def test_bounds_and_more():
    lo, hi = run.bounds(5, 100)
    assert .016 < lo < .05 < hi < .113 and run.bounds(0, 100)[0] == 0
    assert run.more(50, 1000, 10, 1000) < .001 < run.more(10, 1000, 10, 1000)
