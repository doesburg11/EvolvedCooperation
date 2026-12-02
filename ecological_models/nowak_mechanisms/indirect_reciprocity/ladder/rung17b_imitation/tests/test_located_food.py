"""Rung 12 located-food tests (PREREGISTRATION.md): fcap = 0 equals rung 11 (both arms, all outputs, positions, random
stream, and an extinct run); an independent oracle of whole transitions with located food (rung 11's oracle with its
own capped cell stocks, losses, eating and persistence), comparing the complete stock array; scripted cases; corruption
tests of the located-food check."""

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food import model as M7
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung11_local_observation import model as M11
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import model as M

ARGS = (0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1))
enc7, geom7, other7 = M7.encounter, M7._geom, M7._other
surv7, budget7, mut7 = M7.draw_survivors, M7.draw_parents_budget, M7.mutate_detail


@njit
def _next():
    return np.random.random()


def _sp(mod, arm, seed, gens, W, H, F, kappa=4.0, mu=0.01, **kw):
    kw2 = dict(gens=gens, n=W * H, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=kappa, food=F, starve=True, theta=1.0)
    return mod.run_sp(*ARGS[:4], mu, ARGS[5], arm, seed, (W, H), return_state=True, ro=1, **kw2, **kw)


# ------------------------------------------------------------------ fcap = 0 is rung 11

@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F", [(8, 6, 48), (8, 6, 14), (10, 10, 60), (6, 5, 3)])
def test_fcap0_equals_rung11(arm, W, H, F):
    a = _sp(M11, arm, 19, 15, W, H, F)
    na = _next()
    b = _sp(M, arm, 19, 15, W, H, F, fcap=0)
    nb = _next()
    assert na == nb and len(a) == 18 and len(b) == 27 and not b[-1].any()
    for x, y in zip(a, b[:14] + b[17:21]):
        assert np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True)
    fo, ext = b[14], b[10]
    act = 15 if ext == -1 else ext
    assert (fo[:act, 0] == 0).all() and (fo[:act, 1] == F).all() and (fo[:act, 2] == 0).all() and (fo[act:] == 0).all()


def test_fcap0_extinction_case_is_covered():
    assert _sp(M, 0, 19, 15, 6, 5, 3, fcap=0)[10] != -1


# ------------------------------------------------------------------ independent oracle (located food)

@njit
def _cell(x, y, W, H):
    return (y % H) * W + (x % W)


@njit
def _oracle_food(seed, gens, W, H, F, kappa, mu, arm, na, nc, fcap):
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
    stock = np.zeros(cap, np.int64)
    ext = -1
    for g in range(gens):
        if ext >= 0:
            continue
        is_disc = np.ones(n, np.bool_)
        is_disc[:na + nc] = False
        is_allc = np.zeros(n, np.bool_)
        is_allc[na:na + nc] = True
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
        for i in range(n):
            fdh[g, 1 if is_disc[i] else (0 if is_allc[i] else 2)] += food[i]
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
    return counts, sp, VT, Ecar, pos, grid, ext, np.random.random(), aud, fdh, stats, obh, foh, stock.copy()


CASES = [(8, 6, 48, 4.0), (8, 6, 14, 4.0), (7, 7, 98, 1.0), (12, 9, 108, 4.0), (6, 5, 10, 4.0)]


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F,kappa", CASES)
def test_food_oracle(arm, W, H, F, kappa):
    na = nc = round(0.1 * W * H)
    for g in (1, 2, 5, 12):
        out = _sp(M, arm, 47, g, W, H, F, kappa=kappa, fcap=4)
        nxt = _next()
        r = _oracle_food(47, g, W, H, F, kappa, 0.01, arm, na, nc, 4)
        assert np.array_equal(out[0], r[0]) and out[10] == r[6] and nxt == r[7]
        assert np.array_equal(out[11], r[1]) and np.array_equal(out[1], r[8]) and np.array_equal(out[7], r[9])
        ENC = list(range(2, 22)) + [28]
        assert np.array_equal((out[2] + out[3])[ENC], r[10][ENC])
        assert np.array_equal(out[13], r[11]) and np.array_equal(out[14], r[12])
        assert np.array_equal(out[21], r[13])                     # complete stock array
        if out[10] == -1:
            for u, v in zip(out[17:21], r[2:6]):
                assert np.array_equal(u, v)


def test_oracle_cases_cover_losses_stock_and_extinction():
    lost = stock = ext = 0
    for arm in (M.TEST, M.SHUFFLED):
        for W, H, F, kappa in CASES:
            out = _sp(M, arm, 47, 12, W, H, F, kappa=kappa, fcap=4)
            lost += out[14][:, 0].sum()
            stock += out[14][:, 2].sum()
            ext += out[10] != -1
    assert lost > 0 and stock > 0 and ext > 0


def test_conservation_in_runs():
    for arm in (M.TEST, M.SHUFFLED):
        for W, H, F, kappa in CASES:
            out = _sp(M, arm, 47, 12, W, H, F, kappa=kappa, fcap=4)
            fo, cnt, x = out[14], out[0], out[10]
            act = 12 if x == -1 else x
            P = 0
            for g in range(act):
                assert fo[g, 2] == P + F - fo[g, 0] - fo[g, 1]
                assert fo[g, 1] <= min(4 * cnt[g, 2], F + P) and fo[g, 2] <= 4 * (W * H - cnt[g, 2])
                assert out[7][g].sum() == fo[g, 1]
                P = fo[g, 2]
            assert (fo[act:] == 0).all()


# ------------------------------------------------------------------ scripted cases

def _step(stock, pos, W, H, F, seed=3, fcap=4):
    cap = W * H
    grid = -np.ones(cap, np.int64)
    grid[pos] = np.arange(len(pos))
    B, Hh, D = np.empty(cap, np.int64), np.empty(cap, np.int64), np.empty(cap, np.int64)
    food = np.zeros(len(pos), np.int64)
    M._seed(seed)
    lost = M.located_food(stock, fcap, F, pos, food, B, Hh, D)
    return lost, food, B, Hh, D, grid


def test_full_cell_loses_units_and_occupant_eats_everything():
    W, H = 2, 1                                     # two cells: units land on 0 or 1
    stock = np.array([4, 3], np.int64)
    pos = np.array([1], np.int64)                    # individual on cell 1
    lost, food, B, Hh, D, grid = _step(stock, pos, W, H, F=6)
    assert lost == Hh[0] + max(0, 3 + Hh[1] - 4) and food[0] == D[1] == min(4, 3 + Hh[1])
    assert stock[1] == 0 and stock[0] == 4 and Hh.sum() == 6
    assert M.check_located(stock, 4, pos, grid, food, B, Hh, D, lost) == 0


def test_empty_cell_accumulates_to_cap_and_persists():
    W, H = 3, 3
    stock = np.zeros(9, np.int64)
    pos = np.array([0], np.int64)
    tot = 0
    for t in range(6):
        lost, food, *_ = _step(stock, pos, W, H, F=5, seed=10 + t)
        tot += 5 - lost - food[0]
        assert stock.sum() == tot and stock.max() <= 4 and stock[0] == 0
    assert (stock[1:] == 4).sum() >= 1


def test_arriving_individual_eats_stock():
    W, H = 3, 3
    stock = np.array([0, 0, 0, 0, 0, 0, 0, 0, 4], np.int64)
    lost, food, *_ = _step(stock, np.array([8], np.int64), W, H, F=0)
    assert lost == 0 and food[0] == 4 and stock.sum() == 0


def test_stock_unchanged_through_transitions():
    """Through the remap and spatial step the stock array is untouched: re-run generation by generation."""
    W, H = 8, 6
    prev = None
    for g in (3, 4):
        out = _sp(M, 0, 47, g, W, H, 14, fcap=4)
        if prev is not None:
            fo = out[14][g - 1]
            assert fo[2] == prev.sum() + 14 - fo[0] - fo[1]
        prev = out[21]


# ------------------------------------------------------------------ corruptions

def test_located_check_corruptions():
    """Each corruption breaks exactly one in-model rule (others kept consistent)."""
    W, H = 4, 3
    stock = np.array([0, 2, 4, 1, 0, 0, 3, 0, 0, 0, 1, 0], np.int64)
    pos = np.array([1, 6, 9], np.int64)
    lost, food, B, Hh, D, grid = _step(stock, pos, W, H, F=20, seed=8)
    nb = lambda st=stock, fd=food, B_=B, H_=Hh, D_=D, ls=lost: M.check_located(st, 4, pos, grid, fd, B_, H_, D_, ls)
    assert nb() == 0
    empty = [c for c in range(12) if grid[c] < 0]
    # deposition: B lowered on a cell with B + H < cap (no loss involved), stock and D unchanged
    c = [c for c in range(12) if B[c] >= 1 and B[c] + Hh[c] < 4]
    if c:
        B2 = B.copy(); B2[c[0]] -= 1
        assert nb(B_=B2) > 0
    # B above the cap with the lost count adjusted, so only the stock-bounds rule fires
    c = [c for c in range(12) if B[c] + Hh[c] >= 4 and B[c] == 4]
    assert c
    B2 = B.copy(); B2[c[0]] = 5
    assert nb(B_=B2, ls=lost + 1) > 0
    # occupied cell not emptied (individual's food still equals D)
    st = stock.copy(); st[pos[0]] = 1
    assert nb(st=st) > 0
    # an individual's food different from its cell's stock
    fd = food.copy(); fd[0] += 1
    assert nb(fd=fd) > 0
    # stock moved between two empty cells, totals kept
    e = [c for c in empty if stock[c] > 0][0]
    f = [c for c in empty if stock[c] < 4 and c != e][0]
    st = stock.copy(); st[e] -= 1; st[f] += 1
    assert nb(st=st) > 0
    # stock reset to zero
    st = np.zeros_like(stock)
    assert stock.sum() > 0 and nb(st=st) > 0
    # wrong lost count
    assert nb(ls=lost + 1) > 0


def test_stock_kept_check():
    a = np.array([0, 3, 4, 1], np.int64)
    assert M.check_stock_kept(a, a.copy()) == 0
    assert M.check_stock_kept(a, a[[1, 0, 2, 3]]) > 0           # permutation
    assert M.check_stock_kept(a, np.zeros(4, np.int64)) > 0     # reset


def test_oracle_stock_every_generation():
    """Complete stock arrays after every one of the first 8 generations (stock after food = after the transition)."""
    W, H, F = 8, 6, 30
    na = nc = round(0.1 * W * H)
    for g in range(1, 9):
        out = _sp(M, 0, 51, g, W, H, F, fcap=4)
        r = _oracle_food(51, g, W, H, F, 4.0, 0.01, 0, na, nc, 4)
        assert np.array_equal(out[21], r[13]) and out[21].sum() == out[14][g - 1, 2]
