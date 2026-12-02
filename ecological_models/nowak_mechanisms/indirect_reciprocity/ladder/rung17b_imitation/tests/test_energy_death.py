"""Rung 15 death tests (PREREGISTRATION.md): pdeath < 0 equals rung 14 (both arms, all outputs, positions, stocks,
random stream, an extinct run); an independent oracle of whole transitions with binomial survival (own counts; rung
14's identity draw rebuilt in the oracle); endpoint cases p = 0 and p = 1 (no random number used); fixed-input
statistical tests of the survivor counts and identities; corruption tests of the survivor check."""

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food import model as M7
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung14_foraging import model as M14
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
                      forage=True, **kw2, **kw)


# ------------------------------------------------------------------ pdeath < 0 is rung 14

@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F", [(8, 6, 48), (8, 6, 14), (10, 10, 60), (6, 5, 3)])
def test_pdeath_negative_equals_rung14(arm, W, H, F):
    a = _sp(M14, arm, 31, 15, W, H, F)
    na = _next()
    b = _sp(M, arm, 31, 15, W, H, F, pdeath=-1.0)
    nb = _next()
    assert na == nb and len(a) == 22 and len(b) == 27 and not b[-1].any()
    for x, y in zip(a, b):
        assert np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True)


def test_pdeath_negative_extinction_case_is_covered():
    assert _sp(M, 0, 31, 15, 6, 5, 3, pdeath=-1.0)[10] != -1


def test_pdeath_range():
    for bad in (np.nan, 1.5, np.inf):
        with pytest.raises(ValueError):
            _sp(M, 0, 1, 2, 8, 6, 48, pdeath=bad)


# ------------------------------------------------------------------ independent oracle (binomial survival)

@njit
def _cell(x, y, W, H):
    return (y % H) * W + (x % W)


@njit
def _oracle_death(seed, gens, W, H, F, kappa, mu, arm, na, nc, fcap, pd, pre=False):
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


CASES = [(8, 6, 48, 4.0), (8, 6, 14, 4.0), (7, 7, 98, 1.0), (12, 9, 108, 4.0), (6, 5, 10, 4.0)]


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F,kappa", CASES)
@pytest.mark.parametrize("pd", [0.1, 0.5])
def test_death_oracle(arm, W, H, F, kappa, pd):
    na = nc = round(0.1 * W * H)
    for g in (1, 2, 5, 12):
        out = _sp(M, arm, 61, g, W, H, F, kappa=kappa, pdeath=pd)
        nxt = _next()
        r = _oracle_death(61, g, W, H, F, kappa, 0.01, arm, na, nc, 4, pd)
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
    """Across cases: background deaths, survivors below n // 2 and above, extinction."""
    above = below = ext = bg = 0
    for arm in (M.TEST, M.SHUFFLED):
        for W, H, F, kappa in CASES:
            for pd in (0.1, 0.5):
                out = _sp(M, arm, 61, 12, W, H, F, kappa=kappa, pdeath=pd)
                fs = out[9]
                act = fs[:, 0] > 0
                surv = fs[act, 2]
                above += int((surv > fs[act, 0] // 2).sum())
                below += int((surv <= fs[act, 0] // 2).sum())
                bg += int((fs[act, 1] - fs[act, 2]).sum())
                ext += out[10] != -1
    assert above > 0 and below > 0 and bg > 0 and ext > 0


def test_target_column_holds_non_starved_count():
    out = _sp(M, 0, 61, 10, 12, 9, 108, pdeath=0.1)
    fs, sv = out[9], out[8]
    act = fs[:, 0] > 0
    assert np.array_equal(fs[act, 1], fs[act, 0] - sv[act, :3].sum(1))
    assert (fs[act, 2] <= fs[act, 1]).all()


# ------------------------------------------------------------------ endpoint cases and statistics of the draw

def test_p0_keeps_all_and_p1_kills_all_without_random_numbers():
    for ua, uc, ud in ((5, 0, 7), (0, 0, 0), (3, 4, 5)):
        M._seed(9)
        s0 = M.draw_survivors_bg(ua, uc, ud, 0.0)
        n0 = _next()
        M._seed(9)
        s1 = M.draw_survivors_bg(ua, uc, ud, 1.0)
        n1 = _next()
        M._seed(9)
        ref = _next()
        assert s0 == (ua, uc, ud) and s1 == (0, 0, 0) and n0 == ref and n1 == ref


@njit
def _one_binomial_then_next(u, r):
    x = np.random.binomial(u, r)
    return x, np.random.random()


def test_empty_block_makes_no_draw():
    """Only the non-empty ALLC block calls binomial: the stream equals one binomial(10, 0.9) followed by the next
    number."""
    M._seed(3)
    a = M.draw_survivors_bg(0, 10, 0, 0.1)
    x = _next()
    M._seed(3)
    sc, y = _one_binomial_then_next(10, 0.9)
    assert a == (0, sc, 0) and x == y


@njit
def _many_counts(ua, uc, ud, p, reps):
    out = np.empty((reps, 3), np.int64)
    for t in range(reps):
        sa, sc, sd = M.draw_survivors_bg(ua, uc, ud, p)
        out[t, 0], out[t, 1], out[t, 2] = sa, sc, sd
    return out


def test_count_distribution_and_block_independence():
    M._seed(123)
    c = _many_counts(40, 40, 40, 0.1, 20000)
    for b_ in range(3):
        assert abs(c[:, b_].mean() - 36.0) < 0.1                    # mean 40 x 0.9
        assert abs(c[:, b_].var() - 3.6) < 0.25                     # variance 40 x 0.9 x 0.1
    corr = np.corrcoef(c.T)
    assert np.abs(corr[np.triu_indices(3, 1)]).max() < 0.04          # blocks independent


@njit
def _joint(reps):
    both = 0
    one = 0
    for t in range(reps):
        sa, _, _ = M.draw_survivors_bg(10, 0, 0, 0.1)
        surv = M.select_survivors(np.arange(10), sa)            # the model's identity draw
        h0 = False
        h1 = False
        for u in range(surv.shape[0]):
            if surv[u] == 0:
                h0 = True
            if surv[u] == 1:
                h1 = True
        both += h0 and h1
        one += h0
    return one, both


def test_joint_survival_within_a_block():
    """Model counts and the model's identity draw together: two given individuals both survive with probability 0.81
    (independence), not 0.8 as a fixed quota of 9 from 10 would give."""
    M._seed(77)
    reps = 40000
    one, both = _joint(reps)
    assert abs(one / reps - 0.9) < 0.008 and abs(both / reps - 0.81) < 0.008


# ------------------------------------------------------------------ corruptions of the survivor check

def test_starve_bg_check():
    E = np.array([0.5, 2.0, 3.0, 0.2, 4.0])
    st = E < 1.0
    # blocks: ALLD index 0-1, ALLC 2, DISC 3-4; non-starved: ALLD 1, ALLC 1, DISC 1
    ok = (1, 1, 1, 2, 1, 1, 0, 1)
    assert M.check_starve_bg(E, st, 1.0, *ok) == 0
    for b_ in range(3):                                              # each block: above non-starved, negative
        hi = list(ok); hi[5 + b_] = 2
        lo = list(ok); lo[5 + b_] = -1
        assert M.check_starve_bg(E, st, 1.0, *hi) > 0 and M.check_starve_bg(E, st, 1.0, *lo) > 0
    for b_ in range(3):                                              # each block's non-starved count
        wu = list(ok); wu[b_] += 1
        assert M.check_starve_bg(E, st, 1.0, *wu) > 0
    st2 = st.copy()
    st2[0] = False                                                   # a starved individual marked as not starved
    assert M.check_starve_bg(E, st2, 1.0, 2, 1, 1, 2, 1, 1, 0, 1) > 0
