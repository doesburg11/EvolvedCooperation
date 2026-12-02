"""Rung 13 sharing tests (PREREGISTRATION.md): share = False equals rung 12 (both arms, all outputs, positions,
stocks, random stream, an extinct run); an independent oracle of whole transitions with sharing (eat first, stores,
own intent rule, inability, transfers, observation as non-help, energies, next random number); scripted act checks at
the thresholds; corruption tests of the sharing and energy checks."""

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food import model as M7
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung12_located_food import model as M12
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import model as M

ARGS = (0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1))
enc7, geom7, other7 = M7.encounter, M7._geom, M7._other
surv7, budget7, mut7 = M7.draw_survivors, M7.draw_parents_budget, M7.mutate_detail


@njit
def _next():
    return np.random.random()


def _sp(mod, arm, seed, gens, W, H, F, kappa=4.0, mu=0.01, **kw):
    kw2 = dict(gens=gens, n=W * H, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=kappa, food=F, starve=True, theta=1.0)
    return mod.run_sp(*ARGS[:4], mu, ARGS[5], arm, seed, (W, H), return_state=True, ro=1, fcap=4, **kw2, **kw)


# ------------------------------------------------------------------ share = False is rung 12

@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F", [(8, 6, 48), (8, 6, 14), (10, 10, 60), (6, 5, 3)])
def test_share_off_equals_rung12(arm, W, H, F):
    a = _sp(M12, arm, 23, 15, W, H, F)
    na = _next()
    b = _sp(M, arm, 23, 15, W, H, F, share=False)
    nb = _next()
    assert na == nb and len(a) == 20 and len(b) == 27 and not b[-1].any()
    for x, y in zip(a, b[:15] + b[17:]):
        assert np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True)
    assert (b[15] == 0).all()


def test_share_off_extinction_case_is_covered():
    assert _sp(M, 0, 23, 15, 6, 5, 3, share=False)[10] != -1


def test_share_needs_located_food():
    with pytest.raises(ValueError):
        M.run_sp(*ARGS[:4], 0.01, ARGS[5], 0, 1, (8, 6), gens=2, n=48, pe=0.75, r=0.5, memory=True, lam=0.5,
                 kappa=4.0, food=48, starve=True, theta=1.0, ro=1, fcap=0, share=True)


# ------------------------------------------------------------------ independent oracle (sharing)

@njit
def _cell(x, y, W, H):
    return (y % H) * W + (x % W)


@njit
def _oracle_share(seed, gens, W, H, F, kappa, mu, arm, na, nc, fcap):
    q, o, e, a, pe, lam, theta, s, k, b, c = 0.8, 0.5, 0.1, 0.02, 0.75, 0.5, 1.0, 0.1, 10, 3.0, 1.0
    np.random.seed(seed)
    cap = W * H
    n = cap
    # start cells: Fisher-Yates
    pos = np.arange(cap)
    for x in range(cap - 1, 0, -1):
        y = np.random.randint(0, x + 1)
        pos[x], pos[y] = pos[y], pos[x]
    grid = -np.ones(cap, np.int64)
    for i in range(n):
        grid[pos[i]] = i
    VT = np.ones((n, n), np.uint8)
    for t in range(n):
        VT[t, t] = 0
    Ecar = np.zeros(n)
    stats = np.zeros(36)
    counts = np.zeros((gens + 1, 3), np.int64)
    counts[0, 0], counts[0, 1], counts[0, 2] = na, nc, n
    sp = np.zeros((gens, 7), np.int64)
    aud = np.zeros((gens, 13), np.int64)
    fdh = np.zeros((gens, 3), np.int64)
    obh = np.zeros((gens, 2), np.int64)
    foh = np.zeros((gens, 3), np.int64)
    unh = np.zeros((gens, 2), np.int64)
    stock = np.zeros(cap, np.int64)
    ext = -1
    for g in range(gens):
        if ext >= 0:
            continue
        is_disc = np.ones(n, np.bool_)
        is_disc[:na + nc] = False
        is_allc = np.zeros(n, np.bool_)
        is_allc[na:na + nc] = True
        # located food, written independently: F units on random cells, capped; occupants eat in index order
        food = np.zeros(n, np.int64)
        for u in range(F):
            c3 = np.random.randint(0, cap)
            if stock[c3] < fcap:
                stock[c3] += 1
            else:
                foh[g, 0] += 1
        for i in range(n):
            food[i] = stock[pos[i]]
            stock[pos[i]] = 0
            foh[g, 1] += food[i]
        foh[g, 2] = stock.sum()
        # store before play (rung 13: eat first), written independently
        store = np.empty(n)
        for i in range(n):
            store[i] = food[i] + lam * Ecar[i]
        # play with neighbour recipients
        net = np.zeros(n)
        order = np.arange(n)
        observed = np.zeros(n, np.bool_)
        flip = np.zeros(n, np.bool_)
        emp = np.zeros(n, np.bool_)
        dbf = np.empty(n, np.uint8)
        rbf = np.empty(n, np.uint8)
        uf = geom7(a)
        for _ in range(k):
            for x in range(n - 1, 0, -1):
                y = np.random.randint(0, x + 1)
                order[x], order[y] = order[y], order[x]
            for t in range(n):
                i = order[t]
                xi, yi = pos[i] % W, pos[i] // W
                occ = []
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx != 0 or dy != 0:
                            g2 = grid[_cell(xi + dx, yi + dy, W, H)]
                            if g2 >= 0:
                                occ.append(g2)
                if len(occ) == 0:
                    sp[g, 0 if is_allc[i] else (1 if is_disc[i] else 2)] += 1
                    continue
                j = occ[np.random.randint(0, len(occ))]
                cu = np.random.random() if is_disc[i] else 1.0
                z = other7(n, i, j) if (arm == 1 and is_disc[i] and cu < q) else -1
                fu = np.random.random()
                # sharing: own intent rule; an intending donor below c / k cannot help (fail draw replaced by 0)
                if is_allc[i]:
                    wants = True
                elif is_disc[i]:
                    if cu < q:
                        tg = z if z >= 0 else j
                        wants = VT[tg, i] == 1
                    else:
                        wants = True
                else:
                    wants = False
                if wants and store[i] < c / k:
                    fu = 0.0
                    unh[g, 0 if is_allc[i] else 1] += 1
                # local observation, written independently of the model: occupants of the donor's 8 cells
                # (row-major), recipient excluded, each observes iff random() < o; then flips and empathy
                observed[:] = False
                flip[:] = False
                emp[:] = False
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx != 0 or dy != 0:
                            w = grid[_cell(xi + dx, yi + dy, W, H)]
                            if w >= 0 and w != j:
                                obh[g, 0] += 1
                                if np.random.random() < o:
                                    observed[w] = True
                                    obh[g, 1] += 1
                for w in range(n):
                    if observed[w]:
                        if uf == 0:
                            flip[w] = True
                            uf = geom7(a)
                        else:
                            uf -= 1
                for w in range(n):
                    if observed[w]:
                        emp[w] = np.random.random() < pe
                helped, _ = enc7(VT, i, j, is_disc, is_allc, cu, fu, z, observed, flip, q, e, arm, stats, dbf, rbf,
                                 emp)
                aud[g, 9] += 1
                if helped:
                    net[i] -= c
                    net[j] += b
                    store[i] -= c / k
                    store[j] += b / k
        for i in range(n):
            fdh[g, 1 if is_disc[i] else (0 if is_allc[i] else 2)] += food[i]
        Erep = store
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
            xx = Erep[i] // kappa
            budget[i] = int(xx) if xx > 0 else 0
            sb += budget[i]
        n_rep = min(cap - S, sb)
        births = np.zeros(n, np.int64)
        funded = np.zeros(n, np.int64)
        budget7(f, n_rep, budget, births, funded)
        Epost = Erep - kappa * funded
        oa = births[:na].sum()
        oc = births[na:na + nc].sum()
        od = n_rep - oa - oc
        oc2, od2, oa2, m_c, m_d, m_a, c_to_d, d_to_c, a_to_c = mut7(oc, od, oa, mu)
        new_na, new_nc, new_n = oa2 + sa, oc2 + sc, S + n_rep
        aud[g, 0], aud[g, 1], aud[g, 2] = oc, od, oa
        aud[g, 3], aud[g, 4], aud[g, 5], aud[g, 6], aud[g, 7], aud[g, 8] = m_c, m_d, m_a, c_to_d, d_to_c, a_to_c
        aud[g, 10], aud[g, 11], aud[g, 12] = sc, sd, sa
        if new_n < 3:
            ext = g + 1
            n, na, nc = 0, 0, 0
            continue
        new_lo = np.array([0, new_na, new_na + new_nc, new_n])
        cnt = np.array([sa, sc, sd])
        so = np.empty(S, np.int64)
        sn = np.empty(S, np.int64)
        p = 0
        for blk in range(3):
            idx = np.array([i for i in range(lo[blk], lo[blk + 1]) if not starved[i]], dtype=np.int64)
            B = idx.shape[0]
            if 0 < cnt[blk] < B:
                for i in range(cnt[blk]):
                    j = i + np.random.randint(0, B - i)
                    idx[i], idx[j] = idx[j], idx[i]
            for u in range(cnt[blk]):
                so[p] = idx[u]
                sn[p] = new_lo[blk] + u
                p += 1
        VTn = np.ones((new_n, new_n), np.uint8)
        for t in range(new_n):
            VTn[t, t] = 0
        for u in range(S):
            for v in range(S):
                if u != v:
                    VTn[sn[u], sn[v]] = VT[so[u], so[v]]
        Ecn = np.zeros(new_n)
        for u in range(S):
            Ecn[sn[u]] = Epost[so[u]]
        # mutants: sources ALLC (block 1), DISC (block 2), ALLD (block 0)
        src_blk = (1, 2, 0)
        msrc = (m_c, m_d, m_a)
        nfirst = (c_to_d, d_to_c, a_to_c)
        dst_first = (2, 1, 1)                  # destination BLOCKS: ALLC->DISC(2), DISC->ALLC(1), ALLD->ALLC(1)
        dst_second = (0, 0, 2)                 # ALLC->ALLD(0), DISC->ALLD(0), ALLD->DISC(2)
        par = -np.ones(new_n, np.int64)
        nxt = np.zeros(3, np.int64)
        for blk in range(3):
            nxt[blk] = new_lo[blk] + cnt[blk]
        incoming = [[np.int64(0) for _ in range(0)] for _ in range(3)]
        for si in range(3):
            blk = src_blk[si]
            lst = []
            for i in range(lo[blk], lo[blk + 1]):
                for _ in range(births[i]):
                    lst.append(i)
            L = len(lst)
            ids = np.arange(L)
            mm = msrc[si]
            if 0 < mm < L:
                for i in range(mm):
                    j = i + np.random.randint(0, L - i)
                    ids[i], ids[j] = ids[j], ids[i]
            chosen = ids[:mm]
            mark = np.zeros(L, np.bool_)
            for u in range(mm):
                mark[chosen[u]] = True
            for u in range(L):
                if not mark[u]:
                    par[nxt[blk]] = lst[u]
                    nxt[blk] += 1
            for u in range(mm):
                d = dst_first[si] if u < nfirst[si] else dst_second[si]
                incoming[d].append(lst[chosen[u]])
        for blk in range(3):
            for pp in incoming[blk]:
                par[nxt[blk]] = pp
                nxt[blk] += 1
        # incoming order: the model appends per destination by source order ALLC, DISC, ALLD; incoming[] above was
        # filled in that same source order, so the orders agree
        npos = -np.ones(new_n, np.int64)
        grid = -np.ones(cap, np.int64)
        for u in range(S):
            npos[sn[u]] = pos[so[u]]
            grid[pos[so[u]]] = sn[u]
        for t in range(new_n):
            if par[t] < 0:
                continue
            ax, ay = pos[par[t]] % W, pos[par[t]] // W
            done = False
            for rad in (1, 2):
                cand = []
                for dy in range(-rad, rad + 1):
                    for dx in range(-rad, rad + 1):
                        c2 = _cell(ax + dx, ay + dy, W, H)
                        if grid[c2] < 0:
                            cand.append(c2)
                if len(cand) > 0:
                    c2 = cand[np.random.randint(0, len(cand))]
                    npos[t] = c2
                    grid[c2] = t
                    sp[g, 2 + rad] += 1
                    done = True
                    break
            if not done:
                cand = [c2 for c2 in range(cap) if grid[c2] < 0]
                c2 = cand[np.random.randint(0, len(cand))]
                npos[t] = c2
                grid[c2] = t
                sp[g, 5] += 1
        mo = np.arange(new_n)
        for x in range(new_n - 1, 0, -1):
            y = np.random.randint(0, x + 1)
            mo[x], mo[y] = mo[y], mo[x]
        for t in range(new_n):
            i = mo[t]
            xi, yi = npos[i] % W, npos[i] // W
            cand = []
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx != 0 or dy != 0:
                        c2 = _cell(xi + dx, yi + dy, W, H)
                        if grid[c2] < 0:
                            cand.append(c2)
            if len(cand) > 0:
                c2 = cand[np.random.randint(0, len(cand))]
                grid[npos[i]] = -1
                grid[c2] = i
                npos[i] = c2
                sp[g, 6] += 1
        pos, VT, Ecar = npos, VTn, Ecn
        n, na, nc = new_n, new_na, new_nc
        counts[g + 1, 0], counts[g + 1, 1], counts[g + 1, 2] = na, nc, n
    return counts, sp, VT, Ecar, pos, grid, ext, np.random.random(), aud, fdh, stats, obh, foh, stock.copy(), unh


CASES = [(8, 6, 48, 4.0), (8, 6, 14, 4.0), (7, 7, 98, 1.0), (12, 9, 108, 4.0), (6, 5, 10, 4.0)]


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F,kappa", CASES)
def test_share_oracle(arm, W, H, F, kappa):
    na = nc = round(0.1 * W * H)
    for g in (1, 2, 5, 12):
        out = _sp(M, arm, 53, g, W, H, F, kappa=kappa, share=True)
        nxt = _next()
        r = _oracle_share(53, g, W, H, F, kappa, 0.01, arm, na, nc, 4)
        assert np.array_equal(out[0], r[0]) and out[10] == r[6] and nxt == r[7]
        assert np.array_equal(out[11], r[1]) and np.array_equal(out[1], r[8]) and np.array_equal(out[7], r[9])
        ENC = list(range(2, 22)) + [28]
        assert np.array_equal((out[2] + out[3])[ENC], r[10][ENC])
        assert np.array_equal(out[13], r[11]) and np.array_equal(out[14], r[12])
        assert np.array_equal(out[21], r[13]) and np.array_equal(out[15], r[14])
        if out[10] == -1:
            for u, v in zip(out[17:21], r[2:6]):
                assert np.array_equal(u, v)                 # views, carried energy (exact floats), positions, grid


def test_oracle_cases_cover_inability_and_extinction():
    un = ext = 0
    for arm in (M.TEST, M.SHUFFLED):
        for W, H, F, kappa in CASES:
            out = _sp(M, arm, 53, 12, W, H, F, kappa=kappa, share=True)
            un += out[15][1:].sum()                         # inability after generation 1 too
            ext += out[10] != -1
    assert un > 0 and ext > 0


def test_sharing_differs_from_rung12():
    a = _sp(M, 0, 53, 6, 12, 9, 108, share=False)
    b = _sp(M, 0, 53, 6, 12, 9, 108, share=True)
    assert b[15].sum() > 0 and not np.array_equal(a[0], b[0])


def test_unable_counts_within_bounds():
    for arm in (M.TEST, M.SHUFFLED):
        for W, H, F, kappa in CASES:
            out = _sp(M, arm, 53, 12, W, H, F, kappa=kappa, share=True)
            st = out[2] + out[3]
            assert out[15][:, 0].sum() <= st[6] and out[15][:, 1].sum() <= st[14] - st[21]
            assert out[15].sum() <= st[13]


# ------------------------------------------------------------------ scripted act checks

c, b, k, e = 1.0, 3.0, 10, 0.1


def _chk(intends, s0, fail_orig, helped=None, exec_delta=None, s1=None, sj0=1.0, sj1=None):
    unable = intends and s0 < c / k
    failed = intends and (unable or fail_orig < e)
    h = (intends and not failed) if helped is None else helped
    ed = (1.0 if failed else 0.0) if exec_delta is None else exec_delta
    if s1 is None:
        s1 = s0 - c / k if h else s0
    if sj1 is None:
        sj1 = sj0 + b / k if h else sj0
    return M.check_share_act(intends, unable, fail_orig, e, h, ed, s0, sj0, s1, sj1, c, b, k)


def test_threshold_exact_and_below():
    assert _chk(True, 0.1, 0.5) == 0                                  # store exactly c/k: helps
    below = np.nextafter(0.1, 0.0)
    assert _chk(True, below, 0.5) == 0                                # just below: unable, no help
    assert _chk(True, below, 0.5, helped=True, exec_delta=0.0) > 0    # a help from below c/k is caught


def test_sequential_float_store_at_birth_threshold():
    s = 4.0
    for _ in range(3):
        s -= 0.1
    s += 0.3
    assert s == 3.9999999999999996 and np.floor(s / 4.0) == 0          # sequential updates are authoritative
    budget = np.zeros(1, np.int64)
    assert M.budgets(np.array([s]), 4.0, budget) == 0                  # the model's budget uses the store as is


def test_affordable_intended_help_not_suppressed():
    assert _chk(True, 2.0, 0.5, helped=False, exec_delta=0.0) > 0
    assert _chk(True, 2.0, 0.5, helped=False, exec_delta=1.0) > 0


def test_non_intending_never_unable():
    assert _chk(False, 0.0, 0.5) == 0
    assert M.check_share_act(False, True, 0.5, e, False, 0.0, 0.0, 1.0, 0.0, 1.0, c, b, k) > 0
    assert M.check_share_act(True, False, 0.5, e, False, 1.0, 0.05, 1.0, 0.05, 1.0, c, b, k) > 0   # missed inability


def test_transfer_corruptions():
    assert _chk(True, 2.0, 0.5, s1=2.0 - 0.2) > 0                     # wrong donor change
    assert _chk(True, 2.0, 0.5, sj1=1.0 + 0.1) > 0                    # wrong recipient change
    assert _chk(True, 0.05, 0.5, s1=0.04) > 0                         # store changed on a non-help
    assert _chk(True, 2.0, 0.5, exec_delta=1.0) > 0                   # failure counted for a help


def test_intent_recomputation():
    VT = np.ones((3, 3), np.uint8)
    VT[1, 0] = 0                                                     # donor 0 sees recipient 1 as bad
    d = np.array([True, False, False])
    a_ = np.array([False, True, False])
    assert not M.intends_help(0, 1, -1, d, a_, 0.5, 0.8, VT)           # consults, bad view
    assert M.intends_help(0, 1, -1, d, a_, 0.9, 0.8, VT)               # does not consult
    assert M.intends_help(0, 1, 2, d, a_, 0.5, 0.8, VT)                # shuffled target 2 seen as good
    assert M.intends_help(1, 0, -1, d, a_, 1.0, 0.8, VT)               # ALLC
    assert not M.intends_help(2, 0, -1, d, a_, 1.0, 0.8, VT)           # ALLD


def test_energy_share_check():
    net = np.array([-1.0, 3.0])
    food = np.array([1, 0])
    Ec = np.array([0.0, 2.0])
    E = np.array([0.9, 1.3])
    assert M.check_energy_share(net, 10, 0.5, Ec, food, E) == 0
    assert M.check_energy_share(net, 10, 0.5, Ec, food, E + np.array([1e-6, 0])) > 0
    # an arithmetically consistent negative store: -1/10 + 0 + 0 = -0.1
    assert M.check_energy_share(np.array([-1.0]), 10, 0.5, np.array([0.0]), np.array([0]), np.array([-0.1])) > 0
    # a non-finite store (consistency would also fail; finiteness is checked first)
    assert M.check_energy_share(np.array([np.inf]), 10, 0.5, np.array([0.0]), np.array([0]), np.array([np.inf])) > 0


def _play(stores, kinds, k_, seed, e_=0.1):
    """Real play_sp on a 3 x 3 grid with individuals in a row (all mutual neighbours), all observation off."""
    n = len(stores)
    W = H = 5
    pos = np.array([0, 1, 2][:n], np.int64)
    grid = -np.ones(W * H, np.int64)
    grid[pos] = np.arange(n)
    is_allc = np.array([t == "C" for t in kinds])
    is_disc = np.array([t == "D" for t in kinds])
    VT = np.ones((n, n), np.uint8)
    for t in range(n):
        VT[t, t] = 0
    st = np.zeros(M.NST)
    store = np.array(stores, float)
    un = np.zeros(2, np.int64)
    M._seed(seed)
    net = M.play_sp(is_disc, is_allc, k_, 3.0, 1.0, 0.8, 0.5, e_, 0.02, 0, st, VT, True, 0.75, False, pos, grid, W,
                    H, np.zeros(3, np.int64), 1, np.zeros(2, np.int64), True, store, un)
    return store, un, st, net


def test_play_threshold_exact_and_below():
    """Real play (k = 10 rounds, so c/k = 0.1): a donor with exactly 0.1 helps at most once and then has exactly 0;
    a donor just below 0.1 never helps and is counted unable on each completed turn."""
    helped_exact = 0
    for seed in range(40):
        s, un, st, net = _play([0.1, 0.0], "CA", 10, seed)
        assert st[3] <= 1
        if st[3] == 1:
            assert s[0] == 0.0 and s[1] == 0.3 and un[0] >= 1         # later turns unable
            helped_exact += 1
        below = np.nextafter(0.1, 0.0)
        s, un, st, net = _play([below, 0.0], "CA", 10, seed)
        assert st[3] == 0 and un[0] == 10 and s[0] == below
    assert helped_exact > 0


def test_received_help_enables_a_later_help():
    enabled = 0
    for seed in range(60):
        s, un, st, net = _play([1.0, 0.0], "CC", 10, seed)             # individual 1 starts with nothing
        assert abs(s[0] - (1.0 + net[0] / 10)) < 1e-12 and abs(s[1] - net[1] / 10) < 1e-12
        h0 = round((net[0] + 3 * net[1]) / 8)                         # helps given by 0 and by 1
        h1 = round((3 * net[0] + net[1]) / 8)
        assert h0 + h1 == st[3]
        if h1 > 0:                                                    # 1 could only give after receiving
            assert h0 > 0
            enabled += 1
    assert enabled > 0


def test_sequential_play_arithmetic_is_authoritative():
    """Through real play: a lone ALLC donor next to an ALLD pays c/k sequentially; its store equals the sequential float
    result, which here differs from the aggregate net / k expression; the documented 4.0 sequence gives budget 0."""
    seen = set()
    for seed in range(30):
        s, un, st, net = _play([4.0, 0.0], "CA", 10, seed)
        h = int(st[3])
        x = 4.0
        for _ in range(h):
            x = x - 0.1
        r1 = 0.0
        for _ in range(h):
            r1 = r1 + 0.3
        assert s[0] == x and s[1] == r1
        seen.add((h, x != 4.0 + net[0] / 10))
    assert any(diff for _, diff in seen)                             # sequential differs from aggregate in some run
    for seed in range(30):                                           # gains: an ALLD receiving from an ALLC
        s, un, st, net = _play([4.0, 4.0], "AC", 10, seed)
        y = 4.0
        for _ in range(int(st[3])):
            y = y + 0.3
        assert s[0] == y
    x = 4.0
    for _ in range(3):
        x -= 0.1
    x += 0.3
    budget = np.zeros(1, np.int64)
    assert x == 3.9999999999999996 and M.budgets(np.array([x]), 4.0, budget) == 0


def test_unable_help_is_judged_as_non_help():
    """Through the real encounter: an unable intending donor (fail draw 0.0) is assessed exactly as a failed help,
    for both views of the recipient and for empathetic and non-empathetic observers."""
    n = 4
    is_disc = np.array([False, False, True, True])
    is_allc = np.array([True, False, False, False])
    for rec_view in (0, 1):
        for empf in (False, True):
            VT = np.ones((n, n), np.uint8)
            for t in range(n):
                VT[t, t] = 0
            VT[1, 2] = rec_view                                  # observer 2's view of recipient 1
            VT[1, 0] = rec_view                                  # donor 0's view of recipient 1 (used if empathetic)
            observed = np.array([False, False, True, False])
            flip = np.zeros(n, np.bool_)
            emp = np.array([False, False, empf, False])
            st = np.zeros(M.NST)
            helped, _ = M.encounter(VT, 0, 1, is_disc, is_allc, 1.0, 0.0, -1, observed, flip, 0.8, 0.1, 0, st,
                                    np.empty(n, np.uint8), np.empty(n, np.uint8), emp)
            assert not helped and st[13] == 1
            assert VT[0, 2] == (0 if rec_view == 1 else 1)        # standing: refusing a good recipient is bad
