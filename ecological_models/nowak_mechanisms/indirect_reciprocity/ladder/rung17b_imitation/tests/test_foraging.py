"""Rung 14 foraging tests (PREREGISTRATION.md): forage = False equals rung 13 (both arms, all outputs, positions,
stocks, random stream, an extinct run); an independent oracle of whole transitions with foraging (own maximum-stock
candidate rule, exact positions, destination-food column, next random number); scripted movement cases through the
real spatial_step (exact tie choice, wrap-around, post-eating stocks, occupied rich cells, earlier movers); corruption
tests of the movement check."""

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food import model as M7
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung13_food_sharing import model as M13
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import model as M

ARGS = (0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1))
enc7, geom7, other7 = M7.encounter, M7._geom, M7._other
surv7, budget7, mut7 = M7.draw_survivors, M7.draw_parents_budget, M7.mutate_detail


@njit
def _next():
    return np.random.random()


@njit
def _randint(m):
    return np.random.randint(0, m)


def _sp(mod, arm, seed, gens, W, H, F, kappa=4.0, mu=0.01, **kw):
    kw2 = dict(gens=gens, n=W * H, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=kappa, food=F, starve=True, theta=1.0)
    return mod.run_sp(*ARGS[:4], mu, ARGS[5], arm, seed, (W, H), return_state=True, ro=1, fcap=4, share=True, **kw2,
                      **kw)


# ------------------------------------------------------------------ forage = False is rung 13

@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F", [(8, 6, 48), (8, 6, 14), (10, 10, 60), (6, 5, 3)])
def test_forage_off_equals_rung13(arm, W, H, F):
    a = _sp(M13, arm, 29, 15, W, H, F)
    na = _next()
    b = _sp(M, arm, 29, 15, W, H, F, forage=False)
    nb = _next()
    assert na == nb and len(a) == 21 and len(b) == 27 and not b[-1].any()
    for x, y in zip(a, b[:16] + b[17:]):
        assert np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True)
    assert (b[16] == 0).all()


def test_forage_off_extinction_case_is_covered():
    assert _sp(M, 0, 29, 15, 6, 5, 3, forage=False)[10] != -1


def test_forage_needs_located_food():
    with pytest.raises(ValueError):
        M.run_sp(*ARGS[:4], 0.01, ARGS[5], 0, 1, (8, 6), gens=2, n=48, pe=0.75, r=0.5, memory=True, lam=0.5,
                 kappa=4.0, food=48, starve=True, theta=1.0, ro=1, fcap=0, forage=True)


# ------------------------------------------------------------------ independent oracle (foraging)

@njit
def _cell(x, y, W, H):
    return (y % H) * W + (x % W)


@njit
def _oracle_forage(seed, gens, W, H, F, kappa, mu, arm, na, nc, fcap, pre=False):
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
        for u in range(F):
            c3 = np.random.randint(0, cap)
            if stock[c3] < fcap:
                stock[c3] += 1
            else:
                foh[g, 0] += 1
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


CASES = [(8, 6, 48, 4.0), (8, 6, 14, 4.0), (7, 7, 98, 1.0), (12, 9, 108, 4.0), (6, 5, 10, 4.0)]


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F,kappa", CASES)
def test_forage_oracle(arm, W, H, F, kappa):
    na = nc = round(0.1 * W * H)
    for g in (1, 2, 5, 12):
        out = _sp(M, arm, 59, g, W, H, F, kappa=kappa, forage=True)
        nxt = _next()
        r = _oracle_forage(59, g, W, H, F, kappa, 0.01, arm, na, nc, 4)
        assert np.array_equal(out[0], r[0]) and out[10] == r[6] and nxt == r[7]
        assert np.array_equal(out[11], r[1]) and np.array_equal(out[1], r[8]) and np.array_equal(out[7], r[9])
        ENC = list(range(2, 22)) + [28]
        assert np.array_equal((out[2] + out[3])[ENC], r[10][ENC])
        assert np.array_equal(out[13], r[11]) and np.array_equal(out[14], r[12])
        assert np.array_equal(out[21], r[13]) and np.array_equal(out[15], r[14]) and np.array_equal(out[16], r[15])
        if out[10] == -1:
            for u, v in zip(out[17:21], r[2:6]):
                assert np.array_equal(u, v)


def test_oracle_cases_cover_food_moves_ties_and_extinction():
    fg = ext = 0
    for arm in (M.TEST, M.SHUFFLED):
        for W, H, F, kappa in CASES:
            out = _sp(M, arm, 59, 12, W, H, F, kappa=kappa, forage=True)
            fg += out[16].sum()
            ext += out[10] != -1
    assert fg > 0 and ext > 0


def test_foraging_differs_from_rung13():
    a = _sp(M, 0, 59, 6, 12, 9, 108, forage=False)
    b = _sp(M, 0, 59, 6, 12, 9, 108, forage=True)
    assert b[16].sum() > 0 and not np.array_equal(a[19], b[19])


# ------------------------------------------------------------------ scripted movement through the real spatial_step

def _move_one(W, H, cells, mover_cell, stock_cells, seed=4):
    """Real spatial_step with no births: everyone at `cells` survives and moves once in a Fisher-Yates order;
    index 0 is the mover of interest. Returns positions, destination-food total and spatial counters."""
    n = len(cells)
    pos_old = np.array(cells, np.int64)
    stock = np.zeros(W * H, np.int64)
    for c, v in stock_cells.items():
        stock[c] = v
    sp = np.zeros(7, np.int64)
    fg = np.zeros(1, np.int64)
    M._seed(seed)
    pos, grid, _, _ = M.spatial_step(pos_old, 0, 0, np.zeros(n, np.int64), np.zeros(6, np.int64), 0, 0,
                                     np.arange(n, dtype=np.int64), np.arange(n, dtype=np.int64), W, H, sp, True,
                                     stock, fg)
    return pos, fg, sp


def _expected_single(W, H, cell, stock_cells, seed=4):
    """Expected destination of a lone mover: row-major empty neighbours, filtered to the maximum stock, one randint."""
    x, y = cell % W, cell // W
    empt = [((y + dy) % H) * W + (x + dx) % W for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]
    mx = max(stock_cells.get(c, 0) for c in empt)
    cand = [c for c in empt if stock_cells.get(c, 0) == mx]
    M._seed(seed)
    k = _randint(len(cand))
    return cand[k], _next()


def test_single_richest_neighbour_without_draw():
    W, H = 7, 7
    centre = 3 * W + 3
    pos, fg, sp = _move_one(W, H, [centre], centre, {2 * W + 4: 3, 4 * W + 2: 1})
    nxt = _next()
    assert pos[0] == 2 * W + 4 and fg[0] == 3
    M._seed(4)
    assert nxt == _next()                                           # one candidate: randint(0, 1) used no number


def test_exact_tie_choice_and_stream():
    W, H = 7, 7
    centre = 3 * W + 3
    stocks = {2 * W + 2: 2, 2 * W + 4: 2, 4 * W + 3: 2, 3 * W + 4: 1}
    for seed in range(12):
        pos, fg, sp = _move_one(W, H, [centre], centre, stocks, seed=seed)
        nxt = _next()
        exp, exp_next = _expected_single(W, H, centre, stocks, seed=seed)
        assert pos[0] == exp and fg[0] == 2 and nxt == exp_next


def test_all_zero_is_random_step_and_wraparound_ties():
    W, H = 6, 5
    corner = 0
    stocks = {W - 1: 3, (H - 1) * W + W - 1: 3}                     # two wrapped neighbours tie at 3
    for seed in range(10):
        pos, fg, sp = _move_one(W, H, [corner], corner, stocks, seed=seed)
        exp, _ = _expected_single(W, H, corner, stocks, seed=seed)
        assert pos[0] == exp and pos[0] in (W - 1, (H - 1) * W + W - 1)
    for seed in range(10):                                          # no food anywhere: uniform over all 8
        pos, fg, sp = _move_one(W, H, [corner], corner, {}, seed=seed)
        exp, _ = _expected_single(W, H, corner, {}, seed=seed)
        assert pos[0] == exp and fg[0] == 0


def test_occupied_rich_cell_not_chosen_and_full_neighbourhood_stays():
    # a fully packed 3 x 3 torus: every individual's 8 neighbours are occupied, nobody moves, no destination food
    pos, fg, sp = _move_one(3, 3, list(range(9)), 0, {c: 4 for c in range(9)})
    assert np.array_equal(pos, np.arange(9)) and sp[6] == 0 and fg[0] == 0
    # a rich occupied neighbour is never the mover's destination
    W, H = 7, 7
    c = 3 * W + 3
    checked = 0
    for seed in range(16):
        pos, fg, sp = _move_one(W, H, [c, 2 * W + 3], c, {2 * W + 3: 4, 4 * W + 3: 1}, seed=seed)
        M._seed(seed)
        mover_first = _randint(2) != 0                # Fisher-Yates over 2: order kept iff y == 1
        if mover_first:
            assert pos[0] == 4 * W + 3                # occupied rich cell skipped; richest empty one taken
            checked += 1
    assert checked > 0


def test_earlier_movers_change_emptiness():
    """Two individuals: whoever moves first may take the shared richest cell; the second then picks among the rest.
    Checked against an independent replay of the Fisher-Yates order."""
    W, H = 7, 7
    a_, b_ = 3 * W + 2, 3 * W + 4                     # both neighbour the rich cell 3 * W + 3
    rich = 3 * W + 3
    for seed in range(12):
        pos, fg, sp = _move_one(W, H, [a_, b_], a_, {rich: 4}, seed=seed)
        M._seed(seed)
        y = _randint(2)                               # Fisher-Yates over 2: order swapped iff y == 0
        first = 1 if y == 0 else 0
        assert pos[first] == rich and pos[1 - first] != rich and fg[0] == 4


# ------------------------------------------------------------------ corruptions of the movement check

def test_forage_move_check():
    W, H = 7, 7
    c = 3 * W + 3
    grid = -np.ones(W * H, np.int64)
    grid[c] = 0
    stock = np.zeros(W * H, np.int64)
    stock[2 * W + 3] = 3
    stock[4 * W + 3] = 1
    assert M.check_forage_move(grid, stock, c, 2 * W + 3, W, H) == 0
    assert M.check_forage_move(grid, stock, c, 4 * W + 3, W, H) > 0         # poorer empty cell
    assert M.check_forage_move(grid, stock, c, -1, W, H) > 0                # stay with empty neighbours
    assert M.check_forage_move(grid, stock, c, 1 * W + 3, W, H) > 0         # not a neighbour
    grid[2 * W + 3] = 1
    assert M.check_forage_move(grid, stock, c, 2 * W + 3, W, H) > 0         # occupied destination
    assert M.check_forage_move(grid, stock, c, 4 * W + 3, W, H) == 0        # now the richest empty one
    full = -np.ones(W * H, np.int64)
    full[c] = 0
    for k_, r in enumerate([(3 + dy) * W + 3 + dx for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]):
        full[r] = k_ + 1
    assert M.check_forage_move(full, stock, c, -1, W, H) == 0               # a stay when all 8 are occupied


def test_post_eating_stocks_decide_the_winner():
    """The model matches the oracle moving on post-eating stocks, and differs from an oracle variant that moves on the
    pre-eating stocks (the cells of individuals who died hold food before eating but none after)."""
    differs = 0
    for W, H, F, kappa in CASES:
        na = nc = round(0.1 * W * H)
        out = _sp(M, 0, 59, 8, W, H, F, kappa=kappa, forage=True)
        post = _oracle_forage(59, 8, W, H, F, kappa, 0.01, 0, na, nc, 4)
        pre = _oracle_forage(59, 8, W, H, F, kappa, 0.01, 0, na, nc, 4, True)
        assert np.array_equal(out[0], post[0]) and np.array_equal(out[16], post[15])
        if not (np.array_equal(out[0], pre[0]) and np.array_equal(out[16], pre[15])):
            differs += 1
    assert differs > 0


def test_in_model_checks_are_wired_into_spatial_step():
    """The movement checks and the independent destination-total check are called inside spatial_step (guards against
    a check being disconnected; the helpers themselves are tested above)."""
    import inspect
    src = inspect.getsource(M.spatial_step.py_func)
    assert "check_forage_move(grid, stock, pos[i], -1, W, H)" in src
    assert "check_forage_move(grid, stock, pos[i], c2, W, H)" in src
    assert "indep != fg_row[0] or n_fg != sp_row[6]" in src
    assert src.index("check_forage_move(grid, stock, pos[i], c2, W, H)") < src.index("grid[c2] = i")
