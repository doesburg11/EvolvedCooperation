"""Rung 11 local-observation tests (PREREGISTRATION.md): ro = 0 equals rung 10's run_sp (both arms, all outputs,
positions, random stream); an independent oracle of whole transitions with local observation (rung 10's oracle with
its own local observer draws, flips and empathy); scripted cases (only neighbour is the recipient, full
neighbourhood, wrap-around, distant individuals never observe, index order differing from spatial order,
consecutive encounters with and without observers); corruption tests of the observer and candidate checks."""

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food import model as M7
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung10_movement import model as M10
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import model as M

ARGS = (0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1))
enc7, geom7, other7 = M7.encounter, M7._geom, M7._other
surv7, budget7, mut7 = M7.draw_survivors, M7.draw_parents_budget, M7.mutate_detail


@njit
def _next():
    return np.random.random()


def _sp(mod, arm, seed, gens, W, H, F, kappa=4.0, mu=0.01, **kw):
    kw2 = dict(gens=gens, n=W * H, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=kappa, food=F, starve=True, theta=1.0)
    return mod.run_sp(*ARGS[:4], mu, ARGS[5], arm, seed, (W, H), return_state=True, **kw2, **kw)


# ------------------------------------------------------------------ ro = 0 is rung 10

@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F", [(8, 6, 48), (8, 6, 14), (10, 10, 60)])
def test_ro0_equals_rung10(arm, W, H, F):
    a = _sp(M10, arm, 17, 15, W, H, F)
    na = _next()
    b = _sp(M, arm, 17, 15, W, H, F, ro=0)
    nb = _next()
    assert na == nb and len(a) == 17 and len(b) == 27 and not b[-1].any()
    for x, y in zip(a[:13] + a[13:], b[:13] + b[17:21]):
        assert np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True)
    obs, enc = b[13], b[1][:, 9]
    n_g = b[0][:-1, 2]
    assert np.array_equal(obs[:, 0], enc * (n_g - 2))                     # ro = 0: n - 2 candidates per encounter
    assert obs[:, 1].sum() == b[2][7] + b[3][7] and obs[0, 1] == b[3][7]


def test_default_is_rung10_and_run_passes_ro():
    a = M.run(*ARGS, 0, 5, gens=3, n=48, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=4.0, food=48, starve=True,
              theta=1.0, free_space=True, space=True, grid=(8, 6))
    b = M.run(*ARGS, 0, 5, gens=3, n=48, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=4.0, food=48, starve=True,
              theta=1.0, free_space=True, space=True, grid=(8, 6), ro=1)
    assert a[13][0, 0] == 10 * 48 * 46 and b[13][0, 0] == 10 * 48 * 7
    with pytest.raises(ValueError):
        M.run(*ARGS, 0, 5, gens=3, n=48, ro=1)
    with pytest.raises(ValueError):
        _sp(M, 0, 5, 2, 8, 6, 48, ro=2)


# ------------------------------------------------------------------ independent oracle (local observation)

@njit
def _cell(x, y, W, H):
    return (y % H) * W + (x % W)


@njit
def _oracle_local(seed, gens, W, H, F, kappa, mu, arm, na, nc):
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
    return counts, sp, VT, Ecar, pos, grid, ext, np.random.random(), aud, fdh, stats, obh


CASES = [(8, 6, 48, 4.0), (8, 6, 14, 4.0), (7, 7, 98, 1.0), (6, 6, 8, 4.0), (12, 9, 60, 4.0)]


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F,kappa", CASES)
def test_local_oracle(arm, W, H, F, kappa):
    na = nc = round(0.1 * W * H)
    for g in (1, 2, 5, 12):
        out = _sp(M, arm, 43, g, W, H, F, kappa=kappa, ro=1)
        nxt = _next()
        r = _oracle_local(43, g, W, H, F, kappa, 0.01, arm, na, nc)
        assert np.array_equal(out[0], r[0]) and out[10] == r[6] and nxt == r[7]
        assert np.array_equal(out[11], r[1]) and np.array_equal(out[1], r[8]) and np.array_equal(out[7], r[9])
        ENC = list(range(2, 22)) + [28]
        assert np.array_equal((out[2] + out[3])[ENC], r[10][ENC])
        assert np.array_equal(out[13], r[11])
        if out[10] == -1:
            for u, v in zip(out[17:21], r[2:6]):
                assert np.array_equal(u, v)


def test_local_oracle_differs_from_global():
    """The local run is a different process from rung 10 on the same seed (guards against ro being ignored)."""
    a = _sp(M, 0, 43, 5, 12, 9, 60, ro=0)
    b = _sp(M, 0, 43, 5, 12, 9, 60, ro=1)
    assert a[13][:, 0].sum() > b[13][:, 0].sum() and not np.array_equal(a[17], b[17])


def test_candidates_and_observations_bounds_in_runs():
    for arm in (M.TEST, M.SHUFFLED):
        for W, H, F, kappa in CASES:
            out = _sp(M, arm, 43, 12, W, H, F, kappa=kappa, ro=1)
            obs, enc = out[13], out[1][:, 9]
            assert (obs[:, 1] <= obs[:, 0]).all() and (obs[:, 0] <= 7 * enc).all()
            assert obs[:, 1].sum() == out[2][7] + out[3][7] and obs[0, 1] == out[3][7]
            assert obs[0, 0] == 7 * enc[0]                     # full starting grid


# ------------------------------------------------------------------ scripted cases

def _grid(W, H, cells):
    grid = -np.ones(W * H, np.int64)
    pos = np.array(cells, np.int64)
    grid[pos] = np.arange(len(cells))
    return pos, grid


def _masks(n, i, j, pos, grid, W, H, seed=5, o=0.5, a=0.02, pe=0.75, uf=3):
    observed = np.ones(n, np.bool_)          # stale values must be cleared
    flip = np.ones(n, np.bool_)
    emp = np.ones(n, np.bool_)
    nb = np.empty(8, np.int64)
    M._seed(seed)
    uf2, cand, nobs = M.draw_masks_local(n, i, j, o, a, uf, observed, flip, pe, emp, pos, grid, W, H, nb)
    return observed, flip, emp, uf2, cand, nobs, _next()


def test_only_neighbour_is_recipient_no_draws():
    W, H = 8, 8
    pos, grid = _grid(W, H, [0 * W + 0, 1, 5 * W + 5])      # 0 and 1 adjacent, 2 far away
    obs, fl, em, uf, cand, nobs, nxt = _masks(3, 0, 1, pos, grid, W, H)
    M._seed(5)
    assert cand == 0 and nobs == 0 and uf == 3 and nxt == _next()
    assert not obs.any() and not fl.any() and not em.any()


def test_full_neighbourhood_seven_candidates_and_distant_never_observe():
    W, H = 9, 9
    cells = [4 * W + 4] + [(4 + dy) * W + 4 + dx for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy] + [0, 80]
    pos, grid = _grid(W, H, cells)
    n = len(cells)
    for seed in range(40):
        obs, fl, em, uf, cand, nobs, _ = _masks(n, 0, 3, pos, grid, W, H, seed=seed, o=0.9)
        assert cand == 7 and nobs == obs.sum() and not obs[0] and not obs[3] and not obs[9] and not obs[10]
        assert M.check_observers(0, 3, obs, cand, nobs, pos, grid, W, H, np.empty(8, np.int64)) == 0
    obs, *_ = _masks(n, 0, 3, pos, grid, W, H, o=1.0)
    assert obs.sum() == 7


def test_wrap_around_observers():
    W, H = 6, 5
    pos, grid = _grid(W, H, [0, W - 1, (H - 1) * W, (H - 1) * W + W - 1, 2 * W + 3])
    obs, fl, em, uf, cand, nobs, _ = _masks(5, 0, 1, pos, grid, W, H, o=1.0)
    assert cand == 2 and obs[2] and obs[3] and not obs[4]


def test_draw_order_spatial_then_index():
    """Observer draws follow row-major cell order (not index order); flips and empathy follow index order."""
    W, H = 7, 7
    centre = 3 * W + 3
    # indices placed so that spatial row-major order is 3, 2, 1 (index order reversed)
    pos, grid = _grid(W, H, [centre, 4 * W + 4, 2 * W + 3, 2 * W + 2, 6 * W + 6])
    obs, fl, em, uf, cand, nobs, nxt = _masks(5, 0, 1, pos, grid, W, H, seed=11, o=0.5, a=0.0)
    M._seed(11)
    u = [_next(), _next()]                       # cells (2,2) then (3,2): individuals 3 then 2
    exp = {3: u[0] < 0.5, 2: u[1] < 0.5}
    assert cand == 2 and bool(obs[3]) == exp[3] and bool(obs[2]) == exp[2]
    e_u = [_next() for _ in range(int(obs[2]) + int(obs[3]))]
    k = 0
    for w in (2, 3):                              # empathy in ascending index
        if obs[w]:
            assert bool(em[w]) == (e_u[k] < 0.75)
            k += 1
    assert nxt == _next()


def test_consecutive_encounters_no_stale_masks():
    W, H = 8, 8
    pos, grid = _grid(W, H, [0, 1, 2, 5 * W + 5, 5 * W + 6])
    observed = np.zeros(5, np.bool_)
    flip = np.zeros(5, np.bool_)
    emp = np.zeros(5, np.bool_)
    nb = np.empty(8, np.int64)
    M._seed(2)
    uf, c1, n1 = M.draw_masks_local(5, 1, 0, 1.0, 0.0, -1, observed, flip, 0.75, emp, pos, grid, W, H, nb)
    assert c1 == 1 and n1 == 1 and observed[2]
    uf, c2, n2 = M.draw_masks_local(5, 3, 4, 1.0, 0.0, uf, observed, flip, 0.75, emp, pos, grid, W, H, nb)
    assert c2 == 0 and n2 == 0 and not observed.any() and not emp.any()


# ------------------------------------------------------------------ corruptions

def test_observer_check_corruptions():
    W, H = 9, 9
    cells = [4 * W + 4, 4 * W + 5, 4 * W + 3, 2 * W + 4]          # 3 at distance 2
    pos, grid = _grid(W, H, cells)
    nb = np.empty(8, np.int64)
    ok = np.array([False, False, True, False])
    assert M.check_observers(0, 1, ok, 1, 1, pos, grid, W, H, nb) == 0
    far = np.array([False, False, False, True])
    assert M.check_observers(0, 1, far, 1, 1, pos, grid, W, H, nb) > 0      # observer at distance 2
    rec = np.array([False, True, False, False])
    assert M.check_observers(0, 1, rec, 1, 1, pos, grid, W, H, nb) > 0      # recipient observes
    assert M.check_observers(0, 1, ok, 1, 2, pos, grid, W, H, nb) > 0       # count disagrees with mask
    assert M.check_observers(0, 1, ok, 2, 1, pos, grid, W, H, nb) > 0       # wrong candidate count
    assert M.check_observers(0, 1, ok, 0, 1, pos, grid, W, H, nb) > 0       # observations above candidates


def test_candidate_check_corruption():
    W, H = 8, 6
    out = _sp(M, 0, 43, 1, W, H, 48, ro=1)
    pos, grid = out[19], out[20]
    nb = np.empty(8, np.int64)
    tot = 0
    for i in range(pos.shape[0]):
        M.neighbours(pos[i], W, H, nb)
        d = sum(1 for u in range(8) if grid[nb[u]] >= 0)
        tot += max(d - 1, 0)
    assert M.check_candidates(pos, grid, W, H, 10, 10 * tot) == 0
    assert M.check_candidates(pos, grid, W, H, 10, 10 * tot - 1) == 1
