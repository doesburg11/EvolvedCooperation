"""Rung 8 starvation tests (PREREGISTRATION.md): starve off equals rung 7, generation-level oracle with starvation
(incl. more than half starving), frozen sampling test of survivor identities among the non-starved, corruption
tests, guards."""

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food import model as M7
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model as M

ARGS = (0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1))
play7, surv7, budget7, mut7 = M7.play, M7.draw_survivors, M7.draw_parents_budget, M7.mutate_detail


@njit
def _next():
    return np.random.random()


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("every", [1, 4, 10])
def test_starve_off_equals_rung7(arm, every):
    kw = dict(gens=10, n=60, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=1.0, food=60, every=every)
    a = M7.run(*ARGS, arm, 13, **kw)
    na = _next()
    b = M.run(*ARGS, arm, 13, starve=False, **kw)
    nb = _next()
    for x, y in zip(a, b[:8]):
        assert np.array_equal(x, y)
    assert (b[8] == 0).all() and na == nb


@njit
def _oracle(seed, gens, n, F, theta, lam, kappa, mu, s, k, b, c, q, o, e, a, pe, arm, na, nc):
    """Independent re-implementation of rung 8 from rung 7's primitives; survivor identities by an own partial
    Fisher-Yates over each block's non-starved indices."""
    np.random.seed(seed)
    n_surv0 = n // 2
    VT = np.ones((n, n), np.uint8)
    Ecar = np.zeros(n)
    stats = np.zeros(36)
    stats1 = np.zeros(36)
    counts = np.zeros((gens + 1, 2), np.int64)
    counts[0, 0], counts[0, 1] = na, nc
    sv = np.zeros((gens, 4), np.int64)
    starved = np.zeros(n, np.bool_)
    Erep = np.zeros(n)
    food = np.zeros(n, np.int64)
    for g in range(gens):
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
        U = np.zeros(3, np.int64)                 # non-starved per block ALLD, ALLC, DISC
        for blk in range(3):
            for i in range(lo[blk], lo[blk + 1]):
                if not starved[i]:
                    U[blk] += 1
                else:
                    sv[g, (2, 0, 1)[blk]] += 1
        if U.sum() > n_surv0:
            sa, sc, sd = surv7(U[0], U[1], U.sum(), n_surv0)
        else:
            sa, sc, sd = U[0], U[1], U[2]
        n_rep = n - (sa + sc + sd)
        budget = np.zeros(n, np.int64)
        for i in range(n):
            budget[i] = max(0, int(np.floor(Erep[i] / kappa)))
        births = np.zeros(n, np.int64)
        funded = np.zeros(n, np.int64)
        budget7(f, n_rep, budget, births, funded)
        for i in range(n):
            if starved[i]:
                sv[g, 3] += births[i] - funded[i]
        Epost = Erep - kappa * funded
        oa = births[:na].sum()
        oc = births[na:na + nc].sum()
        od = n_rep - oa - oc
        oc, od, oa, _, _, _, _, _, _ = mut7(oc, od, oa, mu)
        new_na, new_nc = oa + sa, oc + sc
        new_lo = np.array([0, new_na, new_na + new_nc, n])
        cnt = np.array([sa, sc, sd])
        S = sa + sc + sd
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
        VTn = np.ones((n, n), np.uint8)
        for t in range(n):
            VTn[t, t] = 0
        for u in range(S):
            for v in range(S):
                if u != v:
                    VTn[sn[u], sn[v]] = VT[so[u], so[v]]
        VT = VTn
        Ecar = np.zeros(n)
        for u in range(S):
            Ecar[sn[u]] = Epost[so[u]]
        na, nc = new_na, new_nc
        counts[g + 1, 0], counts[g + 1, 1] = na, nc
    return counts, sv, VT, Ecar, Erep, starved, food, np.random.random()


def _model_state(seed, gens, n, F, theta, arm):
    M._seed(seed)
    counts = np.zeros((gens + 1, 2), np.int64); counts[0] = (5, 5)
    audit = np.zeros((gens, 13), np.int64)
    VT, VT_new = np.ones((n, n), np.uint8), np.ones((n, n), np.uint8)
    Ecar, Erep, esum = np.zeros(n), np.zeros(n), np.zeros(3)
    births, bhist = np.zeros(n, np.int64), np.zeros((gens, 3, 6), np.int64)
    food, fdhist = np.zeros(n, np.int64), np.zeros((gens, 3), np.int64)
    starved, svhist = np.zeros(n, np.bool_), np.zeros((gens, 4), np.int64)
    cost = (np.zeros(n), np.zeros(n, np.int64), np.zeros(n, np.int64), np.zeros((gens, 3, 3), np.int64), food, F,
            fdhist, starved, theta, True, svhist)
    M.chunk(5, 5, 0, gens, counts, audit, n, M.K, M.B, M.C, 0.8, 0.5, 0.1, 0.02, M.S, 0.01, arm, np.zeros(M.NST),
            np.zeros(M.NST), VT, 0.75, n // 2, True, VT_new, 0.5, Ecar, Erep, esum, births, bhist, 1.0, cost)
    return counts, svhist, VT.copy(), Ecar.copy(), Erep.copy(), starved.copy(), food.copy(), audit, _next()


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("theta,F", [(1.0, 50), (3.0, 20)])   # (3, 20): more than half starve in some generations
def test_generation_oracle(arm, theta, F):
    n = 50
    shortfall = 0
    for g in range(1, 9):
        cnt, sv, VT, Ecar, Erep, starved, food, audit, nxt = _model_state(23, g, n, F, theta, arm)
        r = _oracle(23, g, n, F, theta, 0.5, 1.0, 0.01, M.S, M.K, M.B, M.C, 0.8, 0.5, 0.1, 0.02, 0.75, arm, 5, 5)
        assert np.array_equal(cnt, r[0]) and np.array_equal(sv, r[1])
        assert np.array_equal(VT, r[2]) and np.array_equal(Ecar, r[3]) and np.array_equal(Erep, r[4])
        assert np.array_equal(starved, r[5]) and np.array_equal(food, r[6]) and nxt == r[7]
        offs = audit[:, :3].sum(1)
        survs = audit[:, 10:13].sum(1)
        assert (offs + survs == n).all()
        shortfall = max(shortfall, int((offs > n // 2).sum()))
    if theta == 3.0:
        assert shortfall > 0                          # the U <= N / 2 path was exercised


@njit
def _sample_ids(seed, reps):
    np.random.seed(seed)
    n = 8
    VT = np.ones((n, n), np.uint8)
    VT_new = np.ones((n, n), np.uint8)
    starved = np.zeros(n, np.bool_)
    starved[2] = True
    starved[5] = True
    Erep = np.arange(1.0, n + 1.0)
    Ecar = np.zeros(n)
    freq = np.zeros(n)
    for t in range(reps):
        VT[:, :] = 1
        M.remap(VT, VT_new, n, 0, n, 0, 3, 0, 0, np.zeros(36), Erep, Ecar, starved)
        for u in range(3):
            freq[int(Ecar[u]) - 1] += 1
    return freq / reps


def test_survivor_identity_sampling_frozen():
    fr = _sample_ids(41, 20000)
    assert fr[2] == 0 and fr[5] == 0
    for i in (0, 1, 3, 4, 6, 7):
        assert abs(fr[i] - 0.5) < 0.01


def test_check_starve_corruptions():
    Erep = np.array([0.5, 2.0, 1.5, 0.2, 3.0, 1.0])
    st = Erep < 1.0
    # blocks: ALLD 0-1, ALLC 2-3, DISC 4-5 -> non-starved 1, 1, 2
    assert M.check_starve(Erep, st, 1.0, 1, 1, 2, 2, 2, 1, 1, 1, 3) == 0
    bad = st.copy(); bad[0] = False
    assert M.check_starve(Erep, bad, 1.0, 1, 1, 2, 2, 2, 1, 1, 1, 3) > 0        # wrong flag
    assert M.check_starve(Erep, st, 1.0, 1, 1, 2, 2, 2, 2, 0, 1, 3) > 0        # survivor above non-starved
    assert M.check_starve(Erep, st, 1.0, 1, 1, 2, 2, 2, 1, 1, 0, 3) > 0        # wrong survivor total
    assert M.check_starve(Erep, st, 1.0, 1, 1, 2, 2, 2, 1, 1, 2, 5) == 0       # U <= n_surv: all non-starved


def test_remap_refuses_more_survivors_than_non_starved():
    n = 6
    VT, VT_new = np.ones((n, n), np.uint8), np.ones((n, n), np.uint8)
    starved = np.array([True, True, False, False, False, False])
    assert M.remap(VT, VT_new, 3, 0, 3, 0, 2, 0, 1, np.zeros(36), np.ones(n), np.zeros(n), starved) > 0


def test_run_reports_starvation_and_births():
    out = M.run(*ARGS, M.TEST, 7, gens=20, n=60, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=1.0, food=60,
                starve=True, theta=1.0)
    cnt, au, sv = out[0], out[1], out[8]
    assert (au[:, :3].sum(1) + au[:, 10:13].sum(1) == 60).all()
    starved_tot = sv[:, :3].sum(1)
    prev = np.c_[cnt[:-1, 1], 60 - cnt[:-1, 0] - cnt[:-1, 1], cnt[:-1, 0]]     # ALLC, DISC, ALLD
    assert (sv[:, :3] <= prev).all() and (starved_tot >= 0).all()


def test_guards():
    with pytest.raises(ValueError):
        M.run(*ARGS, M.TEST, 3, gens=1, n=20, lam=0.5, memory=False, starve=True)
    with pytest.raises(ValueError):
        M.run(*ARGS, M.TEST, 3, gens=1, n=20, lam=0.5, memory=True, kappa=1.0, food=20, starve=True, theta=np.inf)
