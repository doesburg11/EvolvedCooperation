"""Rung 17a gene tests (PREREGISTRATION.md): genes = False equals rung 16a (both arms, all outputs, positions,
stocks, random stream, extinct runs); an independent oracle of whole transitions with genes (decisions from
intermediate g and b, shuffled targets, inability, assessment, inheritance from dead parents, mutation and clipping,
gene states, next random number, extinct transitions); scripted cases; corruption tests of the gene checks."""

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food import model as M7
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung16_prey_catches import model as M16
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
                      forage=True, pdeath=0.1, catch=8, **kw2, **kw)


# ------------------------------------------------------------------ genes = False is rung 16a

@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F", [(8, 6, 48), (8, 6, 16), (10, 10, 64), (6, 5, 8), (12, 9, 104)])
def test_genes_off_equals_rung16a(arm, W, H, F):
    a = _sp(M16, arm, 41, 15, W, H, F)
    na = _next()
    b = _sp(M, arm, 41, 15, W, H, F, genes=False)
    nb = _next()
    assert na == nb and len(a) == 22 and len(b) == 27 and not b[-1].any()
    for x, y in zip(a, b):
        assert np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True)
    assert np.isnan(b[22]).all() and (b[23] == 0).all()


def test_genes_off_extinction_is_covered():
    assert any(_sp(M, arm, 41, 15, W, H, F, genes=False)[10] != -1
               for arm in (0, 1) for W, H, F in [(6, 5, 8), (8, 6, 16)])


# ------------------------------------------------------------------ independent oracle (genes)

@njit
def _cell(x, y, W, H):
    return (y % H) * W + (x % W)


@njit
def _oracle_genes(seed, gens, W, H, F, kappa, mu, sig, arm, na, nc, fcap, pd, cs, pre=False):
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
    # rung 17a, written independently: genes by founder block ALLD (0, 0), ALLC (1, 1), DISC (1, 0)
    G = np.zeros(n)
    Bg = np.zeros(n)
    for t in range(n):
        if t >= na:
            G[t] = 1.0
        if na <= t < na + nc:
            Bg[t] = 1.0
    gs = np.full((gens + 1, 6), np.nan)
    gh = np.zeros((gens, 8), np.int64)
    deadpar = 0
    gs[0, 0], gs[0, 1] = G.mean(), Bg.mean()
    gs[0, 2:] = 0.0
    for t in range(n):
        gg, bb = G[t], Bg[t]
        cl = 0 if gg - bb >= 0.5 else (1 if (gg >= 0.5 and bb >= 0.5) else (2 if gg < 0.5 else 3))
        gs[0, 2 + cl] += 1.0 / n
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
                cu = np.random.random()
                z = other7(n, i, j) if (arm == 1 and cu < q) else -1
                hu = np.random.random()
                fu = np.random.random()
                # rung 17a decision, written independently
                if cu < q:
                    gh[g, 2] += 1
                    tg = z if z >= 0 else j
                    wants = hu < (G[i] if VT[tg, i] == 1 else Bg[i])
                else:
                    wants = hu < G[i]
                if wants:
                    gh[g, 5] += 1
                else:
                    gh[g, 3] += 1
                if wants and store[i] < c / k:
                    fu = 0.0
                    if i < na:
                        gh[g, 4] += 1
                    else:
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
                # assessment through rung 7's encounter with a per-act stand-in label (intends -> ALLC, else ALLD)
                d0, c0 = is_disc[i], is_allc[i]
                is_disc[i] = False
                is_allc[i] = wants
                helped, _ = enc7(VT, i, j, is_disc, is_allc, 1.0, fu, -1, observed, flip, q, e, 0, stats, dbf, rbf,
                                 emp)
                is_disc[i], is_allc[i] = d0, c0
                if helped:
                    gh[g, 6] += 1
                elif wants:
                    gh[g, 7] += 1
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
        oc2, od2, oa2, m_c, m_d, m_a, c_to_d, d_to_c, a_to_c = mut7(oc, od, oa, 0.0)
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
        Gn = np.zeros(new_n)
        Bn = np.zeros(new_n)
        for u in range(S):
            Gn[sn[u]] = G[so[u]]
            Bn[sn[u]] = Bg[so[u]]
        alive_old = np.zeros(len(G), np.bool_)
        for u in range(S):
            alive_old[so[u]] = True
        for t in range(new_n):
            if par[t] >= 0:
                if not alive_old[par[t]]:
                    deadpar += 1
                Gn[t] = G[par[t]]
                Bn[t] = Bg[par[t]]
                gh[g, 1] += 1
                if np.random.random() < mu:
                    gh[g, 0] += 1
                    x1 = Gn[t] + np.random.normal(0.0, sig)
                    x2 = Bn[t] + np.random.normal(0.0, sig)
                    Gn[t] = 0.0 if x1 < 0.0 else (1.0 if x1 > 1.0 else x1)
                    Bn[t] = 0.0 if x2 < 0.0 else (1.0 if x2 > 1.0 else x2)
        G, Bg = Gn, Bn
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
        gs[g + 1, 0], gs[g + 1, 1] = G.mean(), Bg.mean()
        cls = np.zeros(4)
        for t in range(n):
            gg, bb = G[t], Bg[t]
            cl = 0 if gg - bb >= 0.5 else (1 if (gg >= 0.5 and bb >= 0.5) else (2 if gg < 0.5 else 3))
            cls[cl] += 1.0
        for u in range(4):
            gs[g + 1, 2 + u] = cls[u] / n
    return G, Bg, gs, gh, counts, sp, VT, Ecar, pos, grid, ext, np.random.random(), aud, fdh, stats, obh, foh, stock.copy(), unh, fgh, deadpar



GCASES = [(8, 6, 48, 4.0), (8, 6, 16, 4.0), (7, 7, 96, 1.0), (12, 9, 104, 4.0), (6, 5, 16, 4.0), (8, 6, 8, 4.0)]


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F,kappa", GCASES)
@pytest.mark.parametrize("mu,sig", [(0.3, 0.4), (0.001, 0.05), (0.99, 2.0)])
def test_genes_oracle(arm, W, H, F, kappa, mu, sig):
    na = nc = round(0.1 * W * H)
    for g in (1, 2, 5, 12):
        out = _sp(M, arm, 67, g, W, H, F, kappa=kappa, mu=mu, genes=True, sigma=sig)
        nxt = _next()
        r = _oracle_genes(67, g, W, H, F, kappa, mu, sig, arm, na, nc, 4, 0.1, 8)
        G, Bg, gs, gh = r[:4]
        r = r[4:]
        assert np.array_equal(out[0], r[0]) and out[10] == r[6] and nxt == r[7]
        assert np.array_equal(out[11], r[1]) and np.array_equal(out[1], r[8]) and np.array_equal(out[7], r[9])
        assert np.array_equal(out[13], r[11]) and np.array_equal(out[14], r[12]) and np.array_equal(out[21], r[13])
        assert np.array_equal(out[15], r[14]) and np.array_equal(out[16], r[15])
        assert np.array_equal(out[23], gh)
        assert np.allclose(out[22], gs, equal_nan=True, rtol=0, atol=1e-12)
        assert (out[1][:, 3:9] == 0).all()                           # labels never mutate
        if out[10] == -1:
            assert np.array_equal(out[24], G) and np.array_equal(out[25], Bg)
        else:
            assert out[24].size == 0 and out[25].size == 0
        if out[10] == -1:
            for u, v in zip(out[17:21], r[2:6]):
                assert np.array_equal(u, v)


def test_genes_oracle_covers_paths():
    """Intermediate genes, clipping at both bounds, mutants, extinct runs, inability by a former-ALLD donor and
    refusals all occur in the oracle cases (mu 0.99, sigma 2 and 0.4)."""
    ext = mut = inab = ref = dead = 0
    lo = hi = mid = False
    for arm in (0, 1):
        for W, H, F, kappa in GCASES:
            for mu, sig in ((0.99, 2.0), (0.3, 0.4)):
                out = _sp(M, arm, 67, 12, W, H, F, kappa=kappa, mu=mu, sigma=sig, genes=True)
                ext += out[10] != -1
                gh = out[23]
                mut += gh[:, 0].sum()
                inab += gh[:, 4].sum()
                ref += gh[:, 3].sum()
                na = nc = round(0.1 * W * H)
                orc = _oracle_genes(67, 12, W, H, F, kappa, mu, sig, arm, na, nc, 4, 0.1, 8)
                G, Bg = orc[:2]
                dead += orc[-1]
                if out[10] == -1:
                    allv = np.concatenate([G, Bg])
                    mid |= bool(((allv > 0) & (allv < 1)).any())
                    lo |= bool((G == 0).any() and (Bg == 0).any())
                    hi |= bool((G == 1).any() and (Bg == 1).any())
    assert ext > 0 and mut > 0 and inab > 0 and ref > 0 and lo and hi and mid and dead > 0


def test_extinct_transition_has_no_gene_draws():
    for arm in (0, 1):
        for W, H, F in [(6, 5, 8), (8, 6, 8)]:
            out = _sp(M, arm, 67, 12, W, H, F, mu=0.99, sigma=0.5, genes=True)
            if out[10] != -1:
                g = out[10] - 1
                assert out[23][g, 0] == 0 and out[23][g, 1] == 0
                assert np.isnan(out[22][out[10]:]).all()
                return
    pytest.fail("no extinct case")


# ------------------------------------------------------------------ scripted cases and checks

def test_gene_class_boundaries():
    assert M.gene_class(1.0, 0.5) == 0                               # discriminator wins the tie
    assert M.gene_class(1.0, 1.0) == 1 and M.gene_class(0.4, 0.0) == 2 and M.gene_class(0.6, 0.2) == 3
    row = np.zeros(6)
    M.gene_stats(np.array([1.0, 1.0, 0.4, 0.6]), np.array([0.5, 1.0, 0.0, 0.2]), row)
    assert np.allclose(row[2:], 0.25) and abs(row[2:].sum() - 1) < 1e-12


def test_gene_intends_rules():
    VT = np.ones((3, 3), np.uint8)
    VT[1, 0] = 0                                                     # donor 0 sees 1 as bad
    G, Bg = np.array([0.5, 1.0, 1.0]), np.array([0.2, 0.0, 0.0])
    assert M.gene_intends(0, 1, -1, G, Bg, 0.1, 0.19, 0.8, VT)       # consulted, bad view -> b = 0.2
    assert not M.gene_intends(0, 1, -1, G, Bg, 0.1, 0.21, 0.8, VT)
    assert M.gene_intends(0, 1, -1, G, Bg, 0.9, 0.49, 0.8, VT)       # not consulted -> g = 0.5
    assert not M.gene_intends(0, 1, -1, G, Bg, 0.9, 0.51, 0.8, VT)
    assert M.gene_intends(0, 1, 2, G, Bg, 0.1, 0.49, 0.8, VT)        # shuffled target 2 seen good -> g
    G2 = np.array([1.0, 1.0, 1.0])
    B2 = np.array([1.0, 0.0, 0.0])
    assert M.gene_intends(0, 1, -1, G2, B2, 0.1, 0.999, 0.8, VT)     # b = 1 helps a bad recipient


def test_half_g_gives_about_half_intentions():
    np.random.seed(5)
    G, Bg = np.full(3, 0.5), np.zeros(3)
    VT = np.ones((3, 3), np.uint8)
    hits = sum(M.gene_intends(0, 1, -1, G, Bg, np.random.random(), np.random.random(), 0.8, VT) for _ in range(20000))
    assert abs(hits / 20000 - 0.5) < 0.02


def _genes_case():
    Gold = np.array([0.2, 0.7, 0.99])
    Bold = np.array([0.1, 0.4, 0.0])
    s_old, s_new = np.array([1]), np.array([0])
    parent = np.array([-1, 2, 0])
    Gnew = np.array([0.7, 1.0, 0.2])                              # offspring 1 a mutant of parent 2, clipped at 1
    Bnew = np.array([0.4, 0.05, 0.1])
    mf = np.array([False, True, False])
    mu_u = np.array([1.0, 0.0005, 0.7])
    stg = np.array([0.0, 0.03, 0.0])
    stb = np.array([0.0, 0.05, 0.0])
    return Gold, Bold, Gnew, Bnew, s_old, s_new, parent, mf, mu_u, stg, stb


def test_check_genes_accepts_and_rejects():
    Gold, Bold, Gnew, Bnew, so, sn, par, mf, mu_u, stg, stb = _genes_case()
    ck = lambda G_=Gnew, B_=Bnew, mf_=mf, nm=1, u_=mu_u, sg=stg, sb=stb: M.check_genes(
        Gold, Bold, G_, B_, so, sn, par, mf_, nm, u_, sg, sb, 0.001)
    assert ck() == 0
    x = Gnew.copy(); x[1] = 1.01
    assert ck(G_=x) > 0                                           # gene above 1
    x = Gnew.copy(); x[0] = 0.71
    assert ck(G_=x) > 0                                           # changed survivor gene
    x = Bnew.copy(); x[2] = 0.3
    assert ck(B_=x) > 0                                           # non-mutant offspring differs from its parent
    assert ck(nm=2) > 0                                           # mutant count off by one
    x = Bnew.copy(); x[1] = 0.06
    assert ck(B_=x) > 0                                           # mutant value not parent + recorded step
    u2 = mu_u.copy(); u2[2] = 0.0001
    assert ck(u_=u2) > 0                                          # a draw below mu without a mutant flag
    mf3 = mf.copy(); mf3[0] = True
    assert ck(mf_=mf3, nm=2) > 0                                  # survivor marked as mutant


def test_mu0_corner_genes_stay_at_lineage_corners():
    """With mu = 0 and corner genes, behaviour per lineage is rung 16a's rule set: genes never move."""
    for arm in (0, 1):
        out = _sp(M, arm, 11, 20, 10, 10, 64, mu=0.0, genes=True)
        if out[10] != -1:
            continue
        na, nc, n = out[0][-1]
        G, Bg = out[24], out[25]
        assert (G[:na] == 0).all() and (Bg[:na] == 0).all()
        assert (G[na:na + nc] == 1).all() and (Bg[na:na + nc] == 1).all()
        assert (G[na + nc:] == 1).all() and (Bg[na + nc:] == 0).all()
        assert out[23][:, 0].sum() == 0 and out[23][:, 1].sum() > 0


def test_act_against_its_draws_is_caught():
    """A valid refusal passes; a stored view that breaks the generalized standing rule is caught."""
    n = 4
    VT = np.ones((n, n), np.uint8)
    for t in range(n):
        VT[t, t] = 0
    observed = np.array([False, False, True, True])
    flip = np.array([False, False, False, True])
    emp = np.zeros(n, np.bool_)
    st = np.zeros(M.NST)
    gh = np.zeros(M.NGH, np.int64)
    rec_before = np.ones(n, np.uint8)
    h, _ = M.encounter_genes(VT, 0, 1, False, True, 1.0, observed, flip, 0.1, st, np.empty(n, np.uint8),
                             np.empty(n, np.uint8), emp, gh)
    assert not h and VT[0, 2] == 0 and VT[0, 3] == 1             # refused a good recipient -> bad (3 flipped)
    assert gh[2] == 1 and gh[3] == 1 and gh[5] == 0
    assert M.check_standing_genes(VT, 0, False, observed, flip, emp, rec_before) == 0
    VT[0, 2] = 1                                                  # corrupted stored view
    assert M.check_standing_genes(VT, 0, False, observed, flip, emp, rec_before) == 1
    VT[0, 2] = 0
    assert M.check_standing_genes(VT, 0, True, observed, flip, emp, rec_before) == 2   # judged as if it had helped
    emp2 = np.array([False, False, True, False])
    rb = rec_before.copy(); rb[0] = 0                             # donor saw the recipient as bad (empathy)
    assert M.check_standing_genes(VT, 0, False, observed, flip, emp2, rb) == 1


def test_genes_guards():
    with pytest.raises(ValueError):
        _sp(M, 0, 1, 2, 8, 6, 48, genes=True, sigma=0.0)
    with pytest.raises(ValueError):
        _sp(M, 0, 1, 2, 8, 6, 48, genes=True, sigma=float("nan"))
