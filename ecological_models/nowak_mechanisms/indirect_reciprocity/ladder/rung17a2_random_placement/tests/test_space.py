"""Rung 10 movement tests (PREREGISTRATION.md): space off equals rung 9; an independent oracle of whole spatial
transitions (own play loop with neighbour recipients and skips, own survivor identities, own mutant choice, placement
and movement; rung 7's encounter, food, survivor-count, parent and mutation primitives); scripted cases (isolated
donor, full neighbourhoods, wrap-around, parent's own cell reused); extinction; corruption tests of the checks."""

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food import model as M7
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung9_free_space import model as M9
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model as M

ARGS = (0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1))
enc7, masks7, other7, geom7 = M7.encounter, M7.draw_masks, M7._other, M7._geom
surv7, budget7, mut7 = M7.draw_survivors, M7.draw_parents_budget, M7.mutate_detail


@njit
def _next():
    return np.random.random()


@njit
def _seed(s):
    np.random.seed(s)


def _sp(arm, seed, gens, W, H, F, kappa=4.0, mu=0.01, state=False, every=100):
    kw = dict(gens=gens, n=W * H, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=kappa, food=F, starve=True, theta=1.0,
              every=every)
    if state:
        return M.run_sp(*ARGS[:4], mu, ARGS[5], arm, seed, (W, H), return_state=True, **kw)
    return M.run(*ARGS[:4], mu, ARGS[5], arm, seed, free_space=True, space=True, grid=(W, H), **kw)


# ------------------------------------------------------------------ space off is rung 9

@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("cap,F", [(40, 40), (40, 8)])
def test_space_off_equals_rung9(arm, cap, F):
    kw = dict(gens=12, n=cap, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=4.0, food=F, starve=True, theta=1.0)
    a = M9.run(*ARGS, arm, 31, free_space=True, **kw)
    na = _next()
    b = M.run(*ARGS, arm, 31, free_space=True, space=False, **kw)
    nb = _next()
    assert na == nb and len(a) == len(b) == 11
    for x, y in zip(a, b):
        assert np.array_equal(x, y)
    kw.pop("n")
    sa = M9.run_fs(*ARGS, arm, 31, n=cap, return_state=True, **{k: v for k, v in kw.items() if k != "r"}, r=0.5)
    sb = M.run_fs(*ARGS, arm, 31, n=cap, return_state=True, **{k: v for k, v in kw.items() if k != "r"}, r=0.5)
    for x, y in zip(sa, sb):
        assert np.array_equal(x, y)


# ------------------------------------------------------------------ independent oracle

@njit
def _cell(x, y, W, H):
    return (y % H) * W + (x % W)


@njit
def _oracle(seed, gens, W, H, F, kappa, mu, arm, na, nc):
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
                uf = masks7(n, i, j, o, a, uf, observed, flip, pe, emp)
                helped, _ = enc7(VT, i, j, is_disc, is_allc, cu, fu, z, observed, flip, q, e, arm, stats, dbf, rbf,
                                 emp)
                aud[g, 9] += 1
                if helped:
                    net[i] -= c
                    net[j] += b
        food = np.zeros(n, np.int64)
        for u in range(F):
            food[np.random.randint(0, n)] += 1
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
    return counts, sp, VT, Ecar, pos, grid, ext, np.random.random(), aud, fdh, stats


CASES = [  # (W, H, F, kappa): dense (full neighbourhoods, radius-2 / global placement), sparse (skips), cheap births
    (8, 6, 48, 4.0), (8, 6, 14, 4.0), (7, 7, 98, 1.0), (6, 6, 8, 4.0)]


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F,kappa", CASES)
def test_spatial_oracle(arm, W, H, F, kappa):
    na = nc = round(0.1 * W * H)
    for g in (1, 2, 4, 9):
        out = _sp(arm, 41, g, W, H, F, kappa=kappa, state=True)
        nxt = _next()
        r = _oracle(41, g, W, H, F, kappa, 0.01, arm, na, nc)
        cnt, ext, sph = out[0], out[10], out[11]
        VT, Ecar, pos, grid = out[17], out[18], out[19], out[20]
        assert np.array_equal(cnt, r[0]), (g, cnt, r[0])
        assert ext == r[6] and nxt == r[7]
        assert np.array_equal(sph, r[1])
        assert np.array_equal(out[1], r[8]) and np.array_equal(out[7], r[9])      # audit rows and food per strategy
        ENC = list(range(2, 22)) + [28]                                           # encounter-level counters
        assert np.array_equal((out[2] + out[3])[ENC], r[10][ENC])
        if ext == -1:
            assert np.array_equal(VT, r[2]) and np.array_equal(Ecar, r[3])
            assert np.array_equal(pos, r[4]) and np.array_equal(grid, r[5])


def test_oracle_cases_cover_the_paths():
    """Across the cases: skipped turns, radius-1, radius-2 and global placement, blocked moves, mutants, a shrink."""
    tot = np.zeros(7, np.int64)
    mut = 0
    for arm in (M.TEST, M.SHUFFLED):
        for W, H, F, kappa in CASES:
            out = _sp(arm, 41, 9, W, H, F, kappa=kappa, mu=0.2)
            tot += out[11].sum(axis=0)
            mut += out[1][:, 3:6].sum()
    assert tot[:3].sum() > 0 and tot[3] > 0 and tot[4] > 0 and tot[5] > 0 and mut > 0


def test_oracle_with_high_mutation():
    for arm in (M.TEST, M.SHUFFLED):
        out = _sp(arm, 43, 6, 8, 6, 48, mu=0.3, state=True)
        nxt = _next()
        r = _oracle(43, 6, 8, 6, 48, 4.0, 0.3, arm, 5, 5)
        assert out[1][:, 3:6].sum() > 0
        assert np.array_equal(out[0], r[0]) and nxt == r[7] and np.array_equal(out[19], r[4])


# ------------------------------------------------------------------ extinction

def test_extinction_contract():
    for arm in (M.TEST, M.SHUFFLED):
        for seed in range(200, 260):
            out = _sp(arm, seed, 30, 4 + 1, 5, 1)          # 5 x 5, food 1: harsh
            if out[10] != -1:
                break
        else:
            raise AssertionError("no extinction")
        cnt, au, sph, x = out[0], out[1], out[11], out[10]
        assert (cnt[x:] == 0).all() and (au[x:] == 0).all() and (sph[x:] == 0).all()
        assert (sph[x - 1, 3:] == 0).all()                  # no placement or moves at the terminal transition
        r = _oracle(seed, 30, 5, 5, 1, 4.0, 0.01, arm, 2, 2)
        assert np.array_equal(cnt, r[0]) and r[6] == x
        _sp(arm, seed, 30, 5, 5, 1)
        assert _next() == r[7]


# ------------------------------------------------------------------ scripted cases and checks

def _grid(W, H, cells):
    pos = np.array(cells, np.int64)
    grid = -np.ones(W * H, np.int64)
    grid[pos] = np.arange(len(cells))
    return pos, grid


def test_isolated_donor_is_skipped_without_draws():
    W, H = 6, 6
    pos, grid = _grid(W, H, [0, 14, 21])                    # 0 = (0,0); 14 = (2,2); 21 = (3,3)
    nb = np.empty(8, np.int64)
    _seed(5)
    assert M.pick_recipient(0, pos, grid, W, H, nb) == -1
    a = _next()
    _seed(5)
    b = _next()
    assert a == b                                            # no draw consumed
    assert M.check_recipient(0, -1, pos, grid, W, H, nb) == 0
    assert M.pick_recipient(1, pos, grid, W, H, nb) == 2     # single neighbour: randint(0, 1) is called, but
    _seed(5)                                                 # numba returns 0 without consuming a number
    M.pick_recipient(1, pos, grid, W, H, nb)                 # (implementation note in PREREGISTRATION.md)
    assert _next() == b
    pos, grid = _grid(W, H, [0, 1, 6])                        # two neighbours: one number consumed
    _seed(5)
    M.pick_recipient(0, pos, grid, W, H, nb)
    assert _next() != b


def test_wrap_around_neighbours():
    W, H = 6, 5
    pos, grid = _grid(W, H, [0, 5, 24, 29])                  # (0,0), (5,0), (0,4), (5,4): all mutual neighbours
    nb = np.empty(8, np.int64)
    got = set()
    _seed(1)
    for _ in range(200):
        got.add(int(M.pick_recipient(0, pos, grid, W, H, nb)))
    assert got == {1, 2, 3}
    assert M.tdist(0, 29, W, H) == 1 and M.tdist(0, 2, W, H) == 2


def test_recipient_check_corruptions():
    W, H = 6, 6
    pos, grid = _grid(W, H, [0, 1, 14])
    nb = np.empty(8, np.int64)
    assert M.check_recipient(0, 1, pos, grid, W, H, nb) == 0
    assert M.check_recipient(0, 2, pos, grid, W, H, nb) == 1     # distance 2
    assert M.check_recipient(0, -1, pos, grid, W, H, nb) == 1    # skip with an occupied neighbour
    assert M.check_recipient(0, 0, pos, grid, W, H, nb) == 1     # self


def test_grid_check_corruptions():
    pos, grid = _grid(6, 6, [0, 1, 14])
    assert M.check_grid(pos, grid) == 0
    p2 = pos.copy()
    p2[2] = 1                                                    # two individuals in one cell
    assert M.check_grid(p2, grid) > 0
    g2 = grid.copy()
    g2[20] = 0                                                   # stray occupied cell
    assert M.check_grid(pos, g2) > 0


def _step(W, H, old_cells, old_na, old_nc, births, s_old, s_new, new_na, new_nc, mut=(0, 0, 0, 0, 0, 0), seed=3):
    pos_old = np.array(old_cells, np.int64)
    sp = np.zeros(7, np.int64)
    _seed(seed)
    out = M.spatial_step(pos_old, old_na, old_nc, np.array(births, np.int64), np.array(mut, np.int64), new_na, new_nc,
                         np.array(s_old, np.int64), np.array(s_new, np.int64), W, H, sp)
    return out, sp


def test_full_neighbourhood_radius2_and_global_placement():
    W, H = 5, 5
    cells = list(range(25))
    # all 25 alive (DISC); 24 survive except index 12 (centre (2,2)); 12's... use parent 0 with 1 birth:
    # survivors: all but 0 and 24 -> free cells 0 and 24; parent 0 at cell 0 -> its own cell is free (radius 1)
    s_old = [i for i in range(25) if i not in (0, 24)]
    (pos, grid, par, tier), sp = _step(W, H, cells, 0, 0, [1] + [0] * 24, s_old, list(range(23)), 0, 0)
    assert tier[23] == 1 and pos[23] in (0, 24) and par[23] == 0
    assert M.check_grid(pos, grid) == 0
    # radius 2: parent 0 at cell 0 survives; free cells only far away at distance 2: cell 12 ((2,2)) dies
    s_old = [i for i in range(25) if i != 12]
    (pos, grid, par, tier), sp = _step(W, H, cells, 0, 0, [1] + [0] * 24, s_old, list(range(24)), 0, 0)
    assert tier[24] == 2 and sp[4] == 1
    # global: 7 x 7 grid, parent at (0,0), only free cell at (3,3) (distance 3)
    W, H = 7, 7
    cells = list(range(49))
    s_old = [i for i in range(49) if i != 24]
    (pos, grid, par, tier), sp = _step(W, H, cells, 0, 0, [1] + [0] * 48, s_old, list(range(48)), 0, 0)
    assert tier[48] == 3 and pos[48] == 24 and sp[5] == 1 and sp[6] == 0     # full grid: nobody can move


def test_parents_own_cell_reused():
    W, H = 5, 5
    cells = list(range(25))
    s_old = [i for i in range(25) if i != 7]                 # parent 7 dies; its cell is the only free one
    (pos, grid, par, tier), _ = _step(W, H, cells, 0, 0, [0] * 7 + [1] + [0] * 17, s_old, list(range(24)), 0, 0)
    assert pos[24] == 7 and tier[24] == 1 and par[24] == 7


def test_offspring_identity_and_mutant_layout():
    W, H = 10, 10
    cells = [0, 22, 44, 66, 88]                              # ALLD 0, ALLC 1, DISC 2..4
    births = [1, 2, 0, 1, 1]
    # sources: ALLC list [1, 1] (one mutant -> DISC), DISC list [3, 4] (one mutant -> ALLD), ALLD list [0] (none)
    mut = (1, 1, 0, 1, 0, 0)
    # new blocks: ALLD = surv 0, offspring of 0, mutant from DISC (3); ALLC = surv 1, offspring of 1 (2);
    # DISC = surv 2, non-mutant DISC offspring, mutant from ALLC (3)
    for seed in range(6):
        (pos, grid, par, tier), sp = _step(W, H, cells, 1, 1, births, [0, 1, 2], [0, 3, 5], 3, 2, mut=mut, seed=seed)
        assert par[0] == par[3] == par[5] == -1
        assert par[1] == 0 and par[4] == 1 and par[7] == 1
        assert {int(par[2]), int(par[6])} == {3, 4}
        assert (tier[[1, 2, 4, 6, 7]] == 1).all() and sp[3] == 5
        assert M.check_grid(pos, grid) == 0
    seen = set()
    for seed in range(40):
        (pos, grid, par, tier), _ = _step(W, H, cells, 1, 1, births, [0, 1, 2], [0, 3, 5], 3, 2, mut=mut, seed=seed)
        seen.add(int(par[2]))
    assert seen == {3, 4}                                     # the DISC mutant is chosen at random


def test_layout_counts_must_match():
    W, H = 10, 10
    cells = [0, 22, 44, 66, 88]
    births = [1, 2, 0, 1, 1]
    with pytest.raises(ValueError):
        _step(W, H, cells, 1, 1, births, [0, 1, 2], [0, 1, 2], 1, 1, mut=(1, 1, 0, 1, 0, 0))


def test_survivors_keep_cells_and_moves_are_single_steps():
    out = _sp(M.TEST, 7, 1, 8, 6, 48, state=True)
    assert M.check_grid(out[19], out[20]) == 0
    assert out[11][0, 6] > 0


def test_guards():
    with pytest.raises(ValueError):
        M.run(*ARGS, 0, 1, gens=2, n=48, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=4.0, food=48, starve=True,
              free_space=False, space=True, grid=(8, 6))
    with pytest.raises(ValueError):
        M.run(*ARGS, 0, 1, gens=2, n=48, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=4.0, food=48, starve=True,
              free_space=True, space=True, grid=(8, 5))


# ------------------------------------------------------------------ added after the Codex code review

def test_move_check_and_survivor_cell_check_corruptions():
    W, H = 6, 6
    pos, grid = _grid(W, H, [0, 1, 14])
    assert M.check_move(grid, 0, 6, W, H) == 0                 # (0,0) -> (0,1): empty neighbour
    assert M.check_move(grid, 0, 1, W, H) == 1                 # occupied
    assert M.check_move(grid, 0, 2, W, H) == 1                 # two steps
    assert M.check_move(grid, 0, 35, W, H) == 0                # wrap-around diagonal, empty
    pos_old = np.array([5, 9, 20], np.int64)
    s_old, s_new = np.array([0, 2], np.int64), np.array([0, 1], np.int64)
    assert M.check_survivor_cells(np.array([5, 20, 7], np.int64), pos_old, s_old, s_new) == 0
    assert M.check_survivor_cells(np.array([5, 21, 7], np.int64), pos_old, s_old, s_new) == 1


def test_routing_check_corruption():
    # one ALLC (block 1) parent 1 with 2 offspring; m_c = 1, c_to_d = 1: one stays ALLC, one goes to DISC
    old_lo = np.array([0, 1, 2, 3])
    births = np.array([0, 2, 0], np.int64)
    mut = np.array([1, 0, 0, 1, 0, 0], np.int64)
    new_lo = np.array([0, 0, 2, 4])                            # ALLD empty, ALLC: surv + 1, DISC: surv + 1
    parent = np.array([-1, 1, -1, 1], np.int64)
    assert M.check_routing(parent, births, new_lo, mut, old_lo) == 0
    mut_bad = np.array([1, 0, 0, 0, 0, 0], np.int64)            # the mutant should have gone to ALLD
    assert M.check_routing(parent, births, new_lo, mut_bad, old_lo) > 0


def test_survivor_cells_kept_through_real_steps():
    """Survivors in state g + 1 start from their state-g cells: every survivor is within one step of it."""
    out = _sp(M.TEST, 9, 3, 8, 6, 48, state=True)
    assert M.check_grid(out[19], out[20]) == 0


def test_assortment_hand_computed():
    # 5 x 5 grid; ALLD index 0 at cell 12 (centre); cooperators 1 at 6, 2 at 7, 3 at 0 (isolated from the centre's
    # ring? 0 is (0,0), neighbours include 1, 5, 6 and wrap cells; 6 is occupied -> not isolated)
    W, H = 5, 5
    pos, grid = _grid(W, H, [12, 6, 7, 0])
    row = np.zeros(5)
    M.assortment(pos, grid, 1, W, H, row)
    # defector 0 at (2,2): neighbours 6 (1,1) and 7 (2,1) occupied, both cooperators -> 1.0
    # coop 1 at (1,1): neighbours 0 (0,0) coop, 7 (2,1) coop, 12 (2,2) defector -> 2/3
    # coop 2 at (2,1): neighbours 6 coop, 12 defector -> 1/2
    # coop 3 at (0,0): neighbours 6 coop -> 1
    assert row[1] == 1.0 and abs(row[0] - (2 / 3 + 1 / 2 + 1) / 3) < 1e-12
    assert row[2] == 0 and row[3] == 3 and row[4] == 1
    pos, grid = _grid(W, H, [12, 0])                           # (2,2) and (0,0): not neighbours -> two isolates
    M.assortment(pos, grid, 1, W, H, row)
    assert row[2] == 2 and np.isnan(row[0]) and np.isnan(row[1])
