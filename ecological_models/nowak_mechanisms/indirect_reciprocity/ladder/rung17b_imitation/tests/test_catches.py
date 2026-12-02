"""Rung 16a catch tests (PREREGISTRATION.md): catch = 0 equals rung 15 (both arms, all outputs, positions, stocks,
random stream, an extinct run); an independent oracle of whole transitions with catches (own deposition rule, losses,
eating, persistence, foraging on catches, next random number); scripted cases; corruption tests of the catch check."""

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food import model as M7
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung15_energy_death import model as M15
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import model as M

ARGS = (0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1))
enc7, geom7, other7 = M7.encounter, M7._geom, M7._other
surv7, budget7, mut7 = M7.draw_survivors, M7.draw_parents_budget, M7.mutate_detail


@njit
def _next():
    return np.random.random()


def _sp(mod, arm, seed, gens, W, H, F, kappa=4.0, mu=0.01, **kw):
    kw2 = dict(gens=gens, n=W * H, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=kappa, food=F, starve=True, theta=1.0)
    return mod.run_sp(*ARGS[:4], mu, ARGS[5], arm, seed, (W, H), return_state=True, ro=1, fcap=4, share=True,
                      forage=True, pdeath=0.1, **kw2, **kw)


# ------------------------------------------------------------------ catch = 0 is rung 15

@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F", [(8, 6, 48), (8, 6, 16), (10, 10, 64), (6, 5, 8), (6, 5, 2), (6, 5, 3)])
def test_catch0_equals_rung15(arm, W, H, F):
    a = _sp(M15, arm, 37, 15, W, H, F)
    na = _next()
    b = _sp(M, arm, 37, 15, W, H, F, catch=0)
    nb = _next()
    assert na == nb and len(a) == 22 and len(b) == 27 and not b[-1].any()
    for x, y in zip(a, b):
        assert np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True)


def test_catch0_extinction_case_is_covered():
    """The equality test above includes runs that go extinct (food 2 and 3 on 6 x 5), in both arms."""
    for arm in (0, 1):
        assert any(_sp(M, arm, 37, 15, 6, 5, F, catch=0)[10] != -1 for F in (2, 3))


def test_catch_guards():
    with pytest.raises(ValueError):
        _sp(M, 0, 1, 2, 8, 6, 50, catch=8)                          # food not divisible
    with pytest.raises(ValueError):
        M.run_sp(*ARGS[:4], 0.01, ARGS[5], 0, 1, (8, 6), gens=2, n=48, pe=0.75, r=0.5, memory=True, lam=0.5,
                 kappa=4.0, food=48, starve=True, theta=1.0, ro=1, fcap=4, share=False, catch=8)


# ------------------------------------------------------------------ independent oracle (catches)

@njit
def _cell(x, y, W, H):
    return (y % H) * W + (x % W)


@njit
def _oracle_catch(seed, gens, W, H, F, kappa, mu, arm, na, nc, fcap, pd, cs, pre=False):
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
    fgh = np.zeros((gens, 1), np.int64)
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
        # rung 16a, written independently: F / cs catches; kept only on an empty-stock cell, else cs units lost
        for u in range(F // cs):
            c3 = np.random.randint(0, cap)
            if stock[c3] == 0:
                stock[c3] = cs
            else:
                foh[g, 0] += cs
        spre = stock.copy()                              # after deposition, before eating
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
        # rung 15, written independently: binomial survivors per block ALLD, ALLC, DISC (no call for an empty block)
        sa = np.random.binomial(U[0], 1.0 - pd) if U[0] > 0 else 0
        sc = np.random.binomial(U[1], 1.0 - pd) if U[1] > 0 else 0
        sd = np.random.binomial(U[2], 1.0 - pd) if U[2] > 0 else 0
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
            # foraging, written independently: empty neighbours (row-major), keep those with the most food
            empt = []
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx != 0 or dy != 0:
                        c2 = _cell(xi + dx, yi + dy, W, H)
                        if grid[c2] < 0:
                            empt.append(c2)
            ms = spre if pre else stock
            mx = -1
            for c3 in empt:
                if ms[c3] > mx:
                    mx = ms[c3]
            cand = [c3 for c3 in empt if ms[c3] == mx]
            if len(empt) > 0:
                c2 = cand[np.random.randint(0, len(cand))]
                fgh[g, 0] += ms[c2]
                grid[npos[i]] = -1
                grid[c2] = i
                npos[i] = c2
                sp[g, 6] += 1
        pos, VT, Ecar = npos, VTn, Ecn
        n, na, nc = new_n, new_na, new_nc
        counts[g + 1, 0], counts[g + 1, 1], counts[g + 1, 2] = na, nc, n
    return counts, sp, VT, Ecar, pos, grid, ext, np.random.random(), aud, fdh, stats, obh, foh, stock.copy(), unh, fgh


CASES = [(8, 6, 48, 4.0), (8, 6, 16, 4.0), (7, 7, 96, 1.0), (12, 9, 104, 4.0), (6, 5, 16, 4.0), (8, 6, 8, 4.0)]


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F,kappa", CASES)
@pytest.mark.parametrize("cs", [8, 4])
def test_catch_oracle(arm, W, H, F, kappa, cs):
    na = nc = round(0.1 * W * H)
    for g in (1, 2, 5, 12):
        out = _sp(M, arm, 67, g, W, H, F, kappa=kappa, catch=cs)
        nxt = _next()
        r = _oracle_catch(67, g, W, H, F, kappa, 0.01, arm, na, nc, 4, 0.1, cs)
        assert np.array_equal(out[0], r[0]) and out[10] == r[6] and nxt == r[7]
        assert np.array_equal(out[11], r[1]) and np.array_equal(out[1], r[8]) and np.array_equal(out[7], r[9])
        ENC = list(range(2, 22)) + [28]
        assert np.array_equal((out[2] + out[3])[ENC], r[10][ENC])
        assert np.array_equal(out[13], r[11]) and np.array_equal(out[14], r[12])
        assert np.array_equal(out[21], r[13]) and np.array_equal(out[15], r[14]) and np.array_equal(out[16], r[15])
        if out[10] == -1:
            for u, v in zip(out[17:21], r[2:6]):
                assert np.array_equal(u, v)


def test_oracle_cases_cover_paths():
    lost = stock = ext = fg = 0
    for arm in (M.TEST, M.SHUFFLED):
        for W, H, F, kappa in CASES:
            out = _sp(M, arm, 67, 12, W, H, F, kappa=kappa, catch=8)
            lost += out[14][:, 0].sum()
            stock += out[14][:, 2].sum()
            fg += out[16].sum()
            ext += out[10] != -1
            assert set(np.unique(out[21]).tolist()) <= {0, 8}
            assert (out[14][:, 0] % 8 == 0).all() and (out[14][:, 2] % 8 == 0).all() and (out[16] % 8 == 0).all()
            assert (out[7] % 8 == 0).all()                               # each strategy's food is whole catches
    assert lost > 0 and stock > 0 and fg > 0 and ext > 0


# ------------------------------------------------------------------ scripted cases

def _step(stock, pos, W, H, F, S=8, seed=3):
    cap = W * H
    grid = -np.ones(cap, np.int64)
    grid[pos] = np.arange(len(pos))
    B, Hh, D = np.empty(cap, np.int64), np.empty(cap, np.int64), np.empty(cap, np.int64)
    food = np.zeros(len(pos), np.int64)
    M._seed(seed)
    lost = M.located_catch(stock, S, F, pos, food, B, Hh, D)
    return lost, food, B, Hh, D, grid


def test_two_cells_first_kept_rest_lost():
    W, H = 2, 1
    stock = np.array([0, 8], np.int64)                               # cell 1 still holds an earlier catch
    pos = np.array([0], np.int64)                                     # one individual on cell 0
    lost, food, B, Hh, D, grid = _step(stock, pos, W, H, F=24)        # 3 catches
    kept0 = 1 if Hh[0] > 0 else 0
    assert lost == 8 * (Hh[0] - kept0) + 8 * Hh[1]                     # every catch on cell 1 lost
    assert food[0] == 8 * kept0 and stock[0] == 0 and stock[1] == 8
    assert M.check_catch(stock, 8, 24, pos, grid, food, B, Hh, D, lost) == 0


def test_occupant_eats_exactly_one_catch():
    W, H = 3, 3
    for seed in range(20):
        stock = np.zeros(9, np.int64)
        lost, food, B, Hh, D, grid = _step(stock, np.array([4], np.int64), W, H, F=40, seed=seed)
        assert food[0] in (0, 8) and food[0] == (8 if Hh[4] > 0 else 0)


def test_moved_onto_catch_is_eaten_next_step_only():
    """Stock lying under individuals after step 1's movement persists (not eaten while moving) and is eaten at step
    2's eating: food eaten in step 2 is at least that stock, and at least one such case occurs across seeds."""
    seen = 0
    for seed in range(4):
        for g in range(1, 7):
            out1 = _sp(M, 0, seed, g, 8, 6, 48, catch=8)
            if out1[10] != -1:
                continue
            out2 = _sp(M, 0, seed, g + 1, 8, 6, 48, catch=8)
            under = int(out1[21][out1[19]].sum())
            assert out2[14][g, 1] >= under
            seen += under > 0
    assert seen > 0


def test_forage_moves_even_when_all_zero():
    W, H = 7, 7
    c = 3 * W + 3
    stock = np.zeros(W * H, np.int64)
    sp = np.zeros(7, np.int64)
    fg = np.zeros(1, np.int64)
    M._seed(5)
    pos, grid, _, _ = M.spatial_step(np.array([c], np.int64), 0, 0, np.zeros(1, np.int64), np.zeros(6, np.int64), 0, 0,
                                     np.zeros(1, np.int64), np.zeros(1, np.int64), W, H, sp, True, stock, fg)
    assert pos[0] != c and sp[6] == 1 and fg[0] == 0


# ------------------------------------------------------------------ corruptions of the catch check

def test_catch_check_corruptions():
    W, H = 4, 3
    stock = np.array([0, 8, 0, 0, 8, 0, 0, 0, 0, 0, 0, 0], np.int64)
    pos = np.array([1, 6, 9], np.int64)
    lost, food, B, Hh, D, grid = _step(stock, pos, W, H, F=40, seed=8)
    chk = lambda st=stock, fd=food, B_=B, H_=Hh, D_=D, ls=lost, F_=40: M.check_catch(st, 8, F_, pos, grid, fd, B_, H_, D_, ls)
    assert chk() == 0
    empty = [c for c in range(12) if grid[c] < 0]
    st = stock.copy(); e = [c for c in empty if st[c] == 8][0]; st[e] = 5
    D2 = D.copy(); D2[e] = 5
    assert chk(st=st, D_=D2) > 0                                     # a stock not 0 or 8
    B2 = B.copy(); B2[pos[0]] = 3
    assert chk(B_=B2) > 0                                            # malformed starting stock on an occupied cell
    assert chk(ls=lost + 8) > 0                                      # wrong lost count
    H2 = Hh.copy(); H2[0] -= 1 if H2[0] > 0 else -1
    assert chk(H_=H2) > 0                                            # wrong number of catch draws
    assert chk(F_=48) > 0
    fd = food.copy(); fd[0] += 8
    assert chk(fd=fd) > 0                                            # food different from the cell stock
    st = stock.copy(); z = [c for c in empty if st[c] == 0][0]; st[z] = 8
    D3 = D.copy(); D3[z] = 8
    assert chk(st=st, D_=D3) > 0                                     # a catch kept that was never drawn
    st = stock.copy(); st[pos[1]] = 8
    assert chk(st=st) > 0                                            # occupied cell not emptied


def test_catch_check_isolated_witnesses():
    """Witnesses that break exactly one rule of check_catch, with every other quantity kept consistent."""
    W, H = 4, 3
    stock = np.array([0, 8, 0, 0, 8, 0, 0, 0, 0, 0, 0, 0], np.int64)
    pos = np.array([1, 6, 9], np.int64)
    lost, food, B, Hh, D, grid = _step(stock, pos, W, H, F=40, seed=8)
    chk = lambda st=stock, fd=food, B_=B, H_=Hh, D_=D, ls=lost: M.check_catch(st, 8, 40, pos, grid, fd, B_, H_, D_, ls)
    assert chk() == 0
    # malformed (negative) starting stock on an occupied cell with no hits and no catch: the expected D is 0, which
    # equals D and the food eaten there, so only the rule B in {0, S} fails
    occ = [c for c in pos if Hh[c] == 0 and B[c] == 0]
    assert occ
    B2 = B.copy(); B2[occ[0]] = -1
    assert chk(B_=B2) > 0
    # a negative hit count on a cell holding an earlier catch, compensated on another such cell: total hits and the
    # lost count unchanged (all hits on those cells are lost), D unchanged; only H >= 0 fails
    held = [c for c in range(12) if B[c] > 0]
    assert len(held) >= 2
    z, w = held[0], held[1]
    H3 = Hh.copy(); H3[w] += Hh[z] + 1; H3[z] = -1
    assert H3.sum() == Hh.sum()
    assert chk(H_=H3) > 0
    # an uneaten catch disappears from an unoccupied cell (stock 8 -> 0, D still 8): only "unoccupied stock = D" fails
    un = [c for c in range(12) if grid[c] < 0 and stock[c] == 8]
    assert un
    st = stock.copy(); st[un[0]] = 0
    assert chk(st=st) > 0
