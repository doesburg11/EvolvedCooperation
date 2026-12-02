"""Rung 9 free-space tests (PREREGISTRATION.md): free_space off equals rung 8; an independent generation-level oracle
with a variable population (shrink, budget-limited births, V < sum B, regrowth, extinction); budget boundaries;
extinction in both arms; a shuffled consultation at n = 3; corruption tests of the remap checks; guards."""

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food import model as M7
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung8_starvation import model as M8
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model as M

ARGS = (0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1))
play7, surv7, budget7, mut7 = M7.play, M7.draw_survivors, M7.draw_parents_budget, M7.mutate_detail


@njit
def _next():
    return np.random.random()


def _fs(arm, seed, gens, cap, F, kappa=4.0, theta=1.0, state=False, mu=0.01):
    return M.run(0.8, 0.5, 0.1, 0.02, mu, (0.1, 0.8, 0.1), arm, seed, gens=gens, n=cap, pe=0.75, r=0.5, memory=True,
                 lam=0.5, kappa=kappa, food=F, starve=True, theta=theta, free_space=True) if not state else \
        M.run_fs(0.8, 0.5, 0.1, 0.02, mu, (0.1, 0.8, 0.1), arm, seed, gens=gens, n=cap, pe=0.75, r=0.5, memory=True,
                 lam=0.5, kappa=kappa, food=F, starve=True, theta=theta, return_state=True)


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("every", [1, 4, 10])
def test_free_space_off_equals_rung8(arm, every):
    kw = dict(gens=10, n=60, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=1.0, food=60, starve=True, theta=1.0,
              every=every)
    a = M8.run(*ARGS, arm, 13, **kw)
    na = _next()
    b = M.run(*ARGS, arm, 13, free_space=False, **kw)
    nb = _next()
    assert len(a) == len(b) == 9 and na == nb
    for x, y in zip(a, b):
        assert np.array_equal(x, y)


@njit
def _oracle(seed, gens, cap, F, theta, lam, kappa, mu, s, k, b, c, q, o, e, a, pe, arm, na, nc):
    """Independent re-implementation of rung 9 from rung 7's primitives (play, survivor counts, budgeted parents,
    mutation) with an own budget rule, own partial Fisher-Yates and own remap into the new size."""
    np.random.seed(seed)
    n = cap
    VT = np.ones((n, n), np.uint8)
    Ecar = np.zeros(n)
    stats = np.zeros(36)
    stats1 = np.zeros(36)
    counts = np.zeros((gens + 1, 3), np.int64)
    counts[0, 0], counts[0, 1], counts[0, 2] = na, nc, n
    fs = np.zeros((gens, 4), np.int64)            # S, sum B, births, n_next (pre-cleanup)
    ext = -1
    for g in range(gens):
        if ext >= 0:
            continue
        is_disc = np.ones(n, np.bool_)
        is_disc[:na + nc] = False
        is_allc = np.zeros(n, np.bool_)
        is_allc[na:na + nc] = True
        st = stats1 if g == 0 else stats
        net = play7(is_disc, is_allc, k, b, c, q, o, e, a, arm, st, VT, g == 0, pe, g == 0)
        food = np.zeros(n, np.int64)
        for u in range(F):
            food[np.random.randint(0, n)] += 1
        Erep = net / k + food + lam * Ecar
        f = 1.0 + s * Erep
        starved = Erep < theta
        lo = np.array([0, na, na + nc, n])
        U = np.zeros(3, np.int64)
        for blk in range(3):
            for i in range(lo[blk], lo[blk + 1]):
                if not starved[i]:
                    U[blk] += 1
        T = n // 2
        if U.sum() > T:
            sa, sc, sd = surv7(U[0], U[1], U.sum(), T)
        else:
            sa, sc, sd = U[0], U[1], U[2]
        S = sa + sc + sd
        budget = np.zeros(n, np.int64)
        sb = 0
        for i in range(n):
            x = Erep[i] // kappa
            budget[i] = int(x) if x > 0 else 0
            sb += budget[i]
        n_rep = min(cap - S, sb)
        births = np.zeros(n, np.int64)
        funded = np.zeros(n, np.int64)
        uf = budget7(f, n_rep, budget, births, funded)
        if uf != 0:
            counts[g + 1, 2] = -1                 # flags an impossible unfunded birth
            return counts, fs, VT, Ecar, ext, np.random.random()
        Epost = Erep - kappa * funded
        oa = births[:na].sum()
        oc = births[na:na + nc].sum()
        od = n_rep - oa - oc
        oc, od, oa, _, _, _, _, _, _ = mut7(oc, od, oa, mu)
        new_na, new_nc, new_n = oa + sa, oc + sc, S + n_rep
        fs[g, 0], fs[g, 1], fs[g, 2], fs[g, 3] = S, sb, n_rep, new_n
        if new_n < 3:
            ext = g + 1
            n, na, nc = 0, 0, 0
            continue
        new_lo = np.array([0, new_na, new_na + new_nc, new_n])
        cnt = np.array([sa, sc, sd])
        so = np.empty(S, np.int64)
        sn = np.empty(S, np.int64)
        pos = 0
        for blk in range(3):
            idx = np.array([i for i in range(lo[blk], lo[blk + 1]) if not starved[i]], dtype=np.int64)
            B = idx.shape[0]
            if 0 < cnt[blk] < B:
                for i in range(cnt[blk]):
                    j = i + np.random.randint(0, B - i)
                    idx[i], idx[j] = idx[j], idx[i]
            for u in range(cnt[blk]):
                so[pos] = idx[u]
                sn[pos] = new_lo[blk] + u
                pos += 1
        VTn = np.ones((new_n, new_n), np.uint8)
        for t in range(new_n):
            VTn[t, t] = 0
        for u in range(S):
            for v in range(S):
                if u != v:
                    VTn[sn[u], sn[v]] = VT[so[u], so[v]]
        VT = VTn
        Ecar = np.zeros(new_n)
        for u in range(S):
            Ecar[sn[u]] = Epost[so[u]]
        n, na, nc = new_n, new_na, new_nc
        counts[g + 1, 0], counts[g + 1, 1], counts[g + 1, 2] = na, nc, n
    return counts, fs, VT, Ecar, ext, np.random.random()


CASES = [  # (cap, F, kappa): full-ish, budget-limited shrink, V < sum B (cheap births), harsh (shrinks fast)
    (40, 40, 4.0), (40, 15, 4.0), (40, 80, 1.0), (40, 6, 4.0)]


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("cap,F,kappa", CASES)
def test_generation_oracle(arm, cap, F, kappa):
    for g in (1, 2, 3, 5, 8, 12):
        out = _fs(arm, 23, g, cap, F, kappa=kappa, state=True)
        nxt = _next()
        r = _oracle(23, g, cap, F, 1.0, 0.5, kappa, 0.01, M.S, M.K, M.B, M.C, 0.8, 0.5, 0.1, 0.02, 0.75, arm,
                    round(0.1 * cap), round(0.1 * cap))
        cnt, au, fsh, ext, VT, Ecar = out[0], out[1], out[9], out[10], out[11], out[12]
        assert np.array_equal(cnt, r[0]), (g, cnt, r[0])
        assert ext == r[4] and nxt == r[5]
        live = g if ext == -1 else ext
        assert np.array_equal(fsh[:live, [2, 4, 5, 8]], r[1][:live])
        if ext == -1:
            assert np.array_equal(VT, r[2]) and np.array_equal(Ecar, r[3])
            assert VT.shape == (cnt[-1, 2], cnt[-1, 2]) and Ecar.shape == (cnt[-1, 2],)


def test_oracle_cases_cover_the_paths():
    """The scripted cases reach: empty slots (budget-limited), V < sum B, a shrink followed by growth."""
    limited = cheap = regrow = False
    for arm in (M.TEST, M.SHUFFLED):
        for cap, F, kappa in CASES:
            out = _fs(arm, 23, 12, cap, F, kappa=kappa)
            fsh, n = out[9], out[0][:, 2]
            act = fsh[fsh[:, 0] > 0]
            limited |= bool((act[:, 4] < act[:, 3]).any())
            cheap |= bool((act[:, 3] < act[:, 4]).any())
            d = np.diff(n[n > 0])
            regrow |= bool(((d[:-1] < 0) & (d[1:] > 0)).any())
    assert limited and cheap and regrow


def _extinct_case(arm):
    for seed in range(100, 160):
        out = _fs(arm, seed, 30, 12, 1)
        if out[10] != -1:
            return seed, out
    raise AssertionError("no extinction found")


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
def test_extinction_contract(arm):
    seed, out = _extinct_case(arm)
    cnt, au, fsh, x = out[0], out[1], out[9], out[10]
    assert 1 <= x <= 30 and (cnt[x:] == 0).all() and (cnt[:x, 2] >= 3).all()
    assert fsh[x - 1, 8] < 3 and (au[x:] == 0).all() and (fsh[x:] == 0).all()
    assert fsh[x - 1, 9] == 12                    # empty slots after the terminal transition: all
    r = _oracle(seed, 30, 12, 1, 1.0, 0.5, 4.0, 0.01, M.S, M.K, M.B, M.C, 0.8, 0.5, 0.1, 0.02, 0.75, arm, 1, 1)
    assert np.array_equal(cnt, r[0]) and r[4] == x
    _fs(arm, seed, 30, 12, 1)
    assert _next() == r[5]                        # same stream state after the run: no draws after extinction
    _fs(arm, seed, x, 12, 1)
    assert _next() == r[5]                        # stopping at the extinction state leaves the same stream


@njit
def _play_n3(seed):
    np.random.seed(seed)
    n = 3
    VT = np.ones((n, n), np.uint8)
    for t in range(n):
        VT[t, t] = 0
    VT[0, 1] = 0                                   # one bad view, so refusals and observations occur
    is_disc = np.ones(n, np.bool_)
    is_allc = np.zeros(n, np.bool_)
    stats = np.zeros(36)
    tot = 0.0
    for _ in range(50):
        net = M.play(is_disc, is_allc, 10, 3.0, 1.0, 0.8, 0.5, 0.1, 0.02, M.SHUFFLED, stats, VT, False, 0.75, False)
        tot += net.sum()
    return stats, tot


def test_shuffled_consultation_at_n3():
    stats, _ = _play_n3(5)
    assert stats[4] > 0                            # DISC consultations happened in the shuffled arm at n = 3
    for ex1, ex2 in ((0, 1), (1, 0), (0, 2), (2, 1)):
        M._seed(3)
        assert {M._other(3, ex1, ex2) for _ in range(20)} == {3 - ex1 - ex2}


def test_budget_boundaries():
    E = np.array([-0.1, 0.0, 3.999, 4.0, 4.001, 7.999, 8.0, -5.0])
    bud = np.zeros(E.shape[0], np.int64)
    assert M.budgets(E, 4.0, bud) == 0 + 0 + 0 + 1 + 1 + 1 + 2 + 0
    assert list(bud) == [0, 0, 0, 1, 1, 1, 2, 0]


def _remap_case():
    n_old, n_new = 6, 4
    VT = np.ones((n_old, n_old), np.uint8)
    for t in range(n_old):
        VT[t, t] = 0
    VT[0, 3], VT[3, 0], VT[4, 5] = 0, 0, 0
    VT_new = np.ones((n_new, n_new), np.uint8)
    starved = np.zeros(n_old, np.bool_)
    starved[1] = True
    Epost = np.arange(1.0, 7.0)
    Ecar = np.zeros(n_new)
    return VT, VT_new, starved, Epost, Ecar


def test_remap_fs_and_corruptions():
    VT, VT_new, starved, Epost, Ecar = _remap_case()
    M._seed(4)
    # old blocks ALLD [0,2), ALLC [2,3), DISC [3,6); survivors 1, 0, 2 -> new blocks ALLD [0,2), ALLC [2,2), DISC [2,4)
    assert M.remap_fs(VT, VT_new, 2, 1, 2, 0, 1, 0, 2, np.zeros(36), Epost, Ecar, starved) == 0
    assert Ecar[0] == 1.0 and Ecar[1] == 0.0       # ALLD survivor must be index 0 (index 1 starved); newborn 0
    old = np.array([0] + [int(Epost.tolist().index(Ecar[p])) for p in (2, 3)])
    surv_new = np.array([0, 2, 3])
    surv_type = np.array([0, 2, 2])
    old_lo, new_lo, cnts = np.array([0, 2, 3, 6]), np.array([0, 2, 2, 4]), np.array([1, 0, 2])
    assert M.check_remap_fs(VT, VT_new, old, surv_new, surv_type, old_lo, new_lo, cnts) == 0
    for (t, w) in ((0, 2), (2, 3), (1, 0), (0, 1)):   # carried view altered / newborn view not good
        bad = VT_new.copy()
        bad[t, w] ^= 1
        assert M.check_remap_fs(VT, bad, old, surv_new, surv_type, old_lo, new_lo, cnts) > 0
    assert M.check_remap_fs(VT, VT_new, np.array([0, old[1], old[1]]), surv_new, surv_type, old_lo, new_lo,
                            cnts) > 0              # duplicated survivor
    assert M.check_remap_fs(VT, VT_new, old, np.array([1, 2, 3]), surv_type, old_lo, new_lo, cnts) > 0
    bad_e = Ecar.copy()
    bad_e[1] = 0.5                                 # newborn energy carried
    assert M.check_energy_transfer(Epost, bad_e, old, surv_new) > 0


def test_remap_fs_refuses_starved_majority():
    VT, VT_new, starved, Epost, Ecar = _remap_case()
    assert M.remap_fs(VT, VT_new, 2, 1, 2, 0, 2, 0, 2, np.zeros(36), Epost, Ecar, starved) > 0


def test_guards():
    base = dict(gens=1, n=20, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=4.0, food=20, starve=True, theta=1.0,
                free_space=True)
    for bad in (dict(memory=False), dict(starve=False), dict(kappa=0.0), dict(food=0), dict(theta=5.0),
                dict(r=1.0), dict(n=2), dict(kappa=np.inf)):
        with pytest.raises(ValueError):
            M.run(*ARGS, M.TEST, 3, **{**base, **bad})
    M.run(*ARGS, M.TEST, 3, **base)
