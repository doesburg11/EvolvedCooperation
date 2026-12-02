"""Placement-order check (2026-12-02, after the registered 17a run): probe_genes.py with one change. BO=1 (env) places a step's offspring in the registered model's block order (offspring of ALLD-, ALLC-, DISC-founder lineages, each by parent index) instead of parent order (BO=0 = probe_genes.py). Run: BO=1 python -c "from ...probe_placement_order import run" (see probe_placement_output.txt for the 400-step trajectories of mean b, seeds 0-2, test arm, catch 8)."""
CS = 0: rung 15's food (2,000 units on random cells, stock capped at 4). CS = S > 0: 2,000 / S catches of S units
each land on random cells; a cell holds at most one catch (a catch landing on a stocked cell is lost); the occupant
eats the whole stock. First column = CS; last column = share of individuals starving per step.

Rung 15 screen (not registered, not a test): rung 14's probe (foraging, sharing option A) with DEATH ONLY BY
STARVATION. DM = -1: rung 14 (at most floor(n/2) random survivors among the non-starved); DM = 0: every non-starved
individual survives; DM = p > 0: every non-starved individual survives with probability 1 - p (background death).
First column = DM; last column = births per individual per step (turnover).

Rung 14 screen (not registered, not a test): rung 13's probe (option A) with FORAGING MOVEMENT. FORAGE 0: rung 13's
random step; FORAGE 1: each individual (same random order) steps to an empty neighbouring cell with the most food,
ties (including all-zero) broken uniformly. First column = FORAGE. Last column: mean food stock at the cells
individuals moved to.

Rung 13 screen (not registered, not a test): rung 12's probe (located food, cap 4) with HELP PAID FROM STORED FOOD.
MODE 0: rung 12 (play, then food; help is payoff bookkeeping). MODE 1 / 2: food first (located, cap 4), store = food +
LAM * carried energy; then play: a help moves C / K = 0.1 from the donor's store to the recipient as B / K = 0.3; a
donor that intends to help but has store < 0.1 cannot (the help fails). MODE 1 (A, cannot tell): observers judge
the failed help as a refusal. MODE 2 (B, excused): an unable intending donor's turn is not observed. Reported last
column: share of intended helps that were unable (MODE 1/2).

Rung 12 screen (not registered, not a test): rung 11's probe (R = 1 encounters, local observation R_obs = 1) with
FOOD LOCATED ON CELLS. Each generation, after play, the F = 2,000 units fall one at a time on uniform random cells;
a cell's stock is capped at CAPF (units above the cap are lost); then every living individual eats the whole stock of
its own cell. CAPF = 0 means rung 11's food (each unit to a random living individual). Reported last column: share of
fallen units lost to the cap.

Rung 11 probe description follows.

Rung 11 screen (not registered, not a test): rung 10's probe (R = 1 encounters) with LOCAL observation.

Only living individuals within Chebyshev radius RO of the donor (other than donor and recipient) can observe an
encounter, each with probability 0.5 (RO = 0 means global observation, i.e. rung 10). Everything else as rung 10's probe.

Rung 10 probe description follows.

Question before any pre-registration: with encounters by proximity, does the SHUFFLED arm (reputations carry no
information) keep cooperation through spatial clustering (kin / viscosity route), which would make the control fail?
And does the test arm still work, and at what population size?

Setting: rung 9 (k 10, b/c 3, q 0.8, o 0.5 global observation, e 0.1, a 0.02, mu 0.001, empathy 0.75, survivor memory,
lam 0.5, food 2,000 units to random living individuals, starvation theta 1, birth cost kappa 4, capacity 2,000).
Space: 50 x 40 torus (2,000 cells, one individual per cell). Each donor turn: recipient uniform among living others
within Chebyshev radius R of the donor (turn skipped if none; R = 0 means global, i.e. rung 9's encounters).
Shuffled consultation target z: uniform among all others (views are global). Offspring go to a random empty cell
within radius 1 of the parent's cell, else radius 2, else anywhere. Then every living individual (random order) steps
to a random empty Moore neighbour (stays if none). Survivor and mutation draws are simplified (identity level,
per-offspring mutation), so this is not draw-identical to rung 9.

Usage: python -m ...rung16_prey_catches.probe_catches  (writes probe_output.txt next to this file)
"""
import os
import sys
import time
import numpy as np
from multiprocessing import Pool
from numba import njit
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung9_free_space.model import _geom as _g2

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung9_free_space.model import apply_act
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung9_free_space.model import (
    encounter, draw_masks, _other, _geom, draw_food, budgets, draw_parents_budget, NST, SHUFFLED, TEST)

W, H = 50, 40
CAP = W * H
Q, O, E, A, MU, PE = 0.8, 0.5, 0.1, 0.02, 0.001, 0.75
K, B, C, S = 10, 3.0, 1.0, 0.1
BLOCKORDER = int(os.environ.get("BO", "1"))
SIG = float(os.environ.get('SIG', '0.05'))
LAM, FOOD, THETA, KAPPA = 0.5, 2000, 1.0, 4.0


@njit(cache=False)
def neigh(cell, R, grid, buf, self_i):
    x, y = cell % W, cell // W
    m = 0
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            if dx == 0 and dy == 0:
                continue
            c2 = ((y + dy) % H) * W + (x + dx) % W
            t = grid[c2]
            if t >= 0 and t != self_i:
                buf[m] = t
                m += 1
    return m



@njit(cache=False)
def local_masks(n, i, j, RO, pos, grid, buf, until_flip, observed, flip, emp):
    for w in range(n):
        observed[w] = False
        flip[w] = False
        emp[w] = False
    m = neigh(pos[i], RO, grid, buf, i)
    cnt = 0
    for u in range(m):
        w = buf[u]
        if w != j and np.random.random() < O:
            observed[w] = True
            cnt += 1
    for w in range(n):
        if observed[w]:
            if until_flip == 0:
                flip[w] = True
                until_flip = _geom(A)
            else:
                until_flip -= 1
    for w in range(n):
        if observed[w]:
            emp[w] = np.random.random() < PE
    return until_flip, cnt

@njit(cache=False)
def play_sp(is_disc, is_allc, R, arm, stats, VT, pos, grid, RO, MODE, store):
    n = is_disc.shape[0]
    net = np.zeros(n)
    order = np.arange(n)
    observed = np.zeros(n, dtype=np.bool_)
    flip = np.zeros(n, dtype=np.bool_)
    emp = np.zeros(n, dtype=np.bool_)
    don_before = np.empty(n, np.uint8)
    rec_before = np.empty(n, np.uint8)
    buf = np.empty((2 * 60 + 1) ** 2, np.int64)
    until_flip = _geom(A)
    skipped = 0
    nobs = 0
    nenc = 0
    unable = 0
    intended = 0
    buf2 = np.empty((2 * 60 + 1) ** 2, np.int64)
    for _ in range(K):
        for x in range(n - 1, 0, -1):
            y = np.random.randint(0, x + 1)
            tmp = order[x]
            order[x] = order[y]
            order[y] = tmp
        for idx in range(n):
            i = order[idx]
            if R == 0:
                j = np.random.randint(0, n - 1)
                if j >= i:
                    j += 1
            else:
                m = neigh(pos[i], R, grid, buf, i)
                if m == 0:
                    skipped += 1
                    continue
                j = buf[np.random.randint(0, m)]
            consult_u = np.random.random() if is_disc[i] else 1.0
            z = _other(n, i, j) if (arm == SHUFFLED and is_disc[i] and consult_u < Q) else -1
            fail_u = np.random.random()
            if RO == 0:
                until_flip = draw_masks(n, i, j, O, A, until_flip, observed, flip, PE, emp)
                nobs += (n - 2) // 2
            else:
                until_flip, cnt = local_masks(n, i, j, RO, pos, grid, buf2, until_flip, observed, flip, emp)
                nobs += cnt
            nenc += 1
            if MODE > 0:
                tgt = z if z >= 0 else j
                intends = is_allc[i] or (is_disc[i] and (consult_u >= Q or VT[tgt, i] == 1))
                if intends:
                    intended += 1
                    if store[i] < C / K:
                        unable += 1
                        fail_u = 0.0
                        if MODE == 2:
                            for w in range(n):
                                observed[w] = False
                                flip[w] = False
                                emp[w] = False
            helped, dg = encounter(VT, i, j, is_disc, is_allc, consult_u, fail_u, z, observed, flip, Q, E, arm,
                                   stats, don_before, rec_before, emp)
            if helped:
                net[i] -= C
                net[j] += B
                if MODE > 0:
                    store[i] -= C / K
                    store[j] += B / K
    return net, skipped, unable / max(intended, 1)


@njit(cache=False)
def place(cell, grid, rad):
    x, y = cell % W, cell // W
    cand = np.empty((2 * rad + 1) ** 2, np.int64)
    m = 0
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            c2 = ((y + dy) % H) * W + (x + dx) % W
            if grid[c2] < 0:
                cand[m] = c2
                m += 1
    if m == 0:
        return -1
    return cand[np.random.randint(0, m)]


@njit(cache=False)
def place_any(grid):
    m = 0
    for c2 in range(CAP):
        if grid[c2] < 0:
            m += 1
    u = np.random.randint(0, m)
    for c2 in range(CAP):
        if grid[c2] < 0:
            if u == 0:
                return c2
            u -= 1
    return -1


@njit(cache=False)
def move_all(pos, grid):
    n = pos.shape[0]
    order = np.random.permutation(n)
    cand = np.empty(8, np.int64)
    for t in range(n):
        i = order[t]
        x, y = pos[i] % W, pos[i] // W
        m = 0
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if dx == 0 and dy == 0:
                    continue
                c2 = ((y + dy) % H) * W + (x + dx) % W
                if grid[c2] < 0:
                    cand[m] = c2
                    m += 1
        if m > 0:
            c2 = cand[np.random.randint(0, m)]
            grid[pos[i]] = -1
            grid[c2] = i
            pos[i] = c2


@njit(cache=False)
def assort(typ, pos, grid, R):
    """Mean share of cooperators among neighbours (radius max(R,1)) of cooperators, and of defectors."""
    rr = R if R > 0 else 1
    buf = np.empty((2 * rr + 1) ** 2, np.int64)
    sc, nc, sd, nd = 0.0, 0, 0.0, 0
    for i in range(typ.shape[0]):
        m = neigh(pos[i], rr, grid, buf, i)
        if m == 0:
            continue
        cc = 0
        for u in range(m):
            if typ[buf[u]] != 2:
                cc += 1
        if typ[i] != 2:
            sc += cc / m
            nc += 1
        else:
            sd += cc / m
            nd += 1
    return (sc / nc if nc else np.nan), (sd / nd if nd else np.nan)


@njit(cache=False)
def located_food(stock, capf, F, pos, food):
    lost = 0
    for u in range(F):
        c2 = np.random.randint(0, CAP)
        if stock[c2] < capf:
            stock[c2] += 1
        else:
            lost += 1
    for i in range(pos.shape[0]):
        food[i] = stock[pos[i]]
        stock[pos[i]] = 0
    return lost


@njit(cache=False)
def move_forage(pos, grid, stock):
    n = pos.shape[0]
    order = np.random.permutation(n)
    cand = np.empty(8, np.int64)
    tot = 0.0
    nm = 0
    for t in range(n):
        i = order[t]
        x, y = pos[i] % W, pos[i] // W
        m = 0
        best = -1
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if dx == 0 and dy == 0:
                    continue
                c2 = ((y + dy) % H) * W + (x + dx) % W
                if grid[c2] < 0:
                    if stock[c2] > best:
                        best = stock[c2]
                        m = 0
                    if stock[c2] == best:
                        cand[m] = c2
                        m += 1
        if m > 0:
            c2 = cand[np.random.randint(0, m)]
            grid[pos[i]] = -1
            grid[c2] = i
            pos[i] = c2
            tot += stock[c2]
            nm += 1
    return tot / max(nm, 1)


@njit(cache=False)
def located_catch(stock, S, F, pos, food):
    lost = 0
    for u in range(F // S):
        c2 = np.random.randint(0, CAP)
        if stock[c2] == 0:
            stock[c2] = S
        else:
            lost += S
    for i in range(pos.shape[0]):
        food[i] = stock[pos[i]]
        stock[pos[i]] = 0
    return lost


@njit(cache=False)
def play_genes(G, Bv, arm, VT, pos, grid, store):
    n = G.shape[0]
    order = np.arange(n)
    observed = np.zeros(n, dtype=np.bool_)
    flip = np.zeros(n, dtype=np.bool_)
    emp = np.zeros(n, dtype=np.bool_)
    buf = np.empty(9, np.int64)
    buf2 = np.empty(9, np.int64)
    until_flip = _geom(A)
    skipped = 0
    unable = 0
    intended = 0
    for _ in range(K):
        for x in range(n - 1, 0, -1):
            y = np.random.randint(0, x + 1)
            tmp = order[x]
            order[x] = order[y]
            order[y] = tmp
        for idx in range(n):
            i = order[idx]
            m = neigh(pos[i], 1, grid, buf, i)
            if m == 0:
                skipped += 1
                continue
            j = buf[np.random.randint(0, m)]
            consult_u = np.random.random()
            p = G[i]
            if consult_u < Q:
                tgt = _other(n, i, j) if arm == SHUFFLED else j
                if VT[tgt, i] == 0:
                    p = Bv[i]
            intends = np.random.random() < p
            fail_u = np.random.random()
            until_flip, cnt = local_masks(n, i, j, 1, pos, grid, buf2, until_flip, observed, flip, emp)
            if intends:
                intended += 1
                if store[i] < C / K:
                    unable += 1
                    fail_u = 0.0
            helped = intends and fail_u >= E
            apply_act(VT, i, j, helped, observed, flip, False, emp)
            if helped:
                store[i] -= C / K
                store[j] += B / K
    return skipped, unable / max(intended, 1)


def run(R, arm, seed, gens, RO, CAPF=4, MODE=0, FORAGE=0, DM=-1.0, CS=0):
    np.random.seed(seed)
    # types: 0 ALLC, 1 DISC, 2 ALLD; start 10/80/10
    typ = np.array([0] * 200 + [1] * 1600 + [2] * 200, np.int64)
    np.random.shuffle(typ)
    G = (typ != 2).astype(np.float64)
    Bv = (typ == 0).astype(np.float64)
    n = CAP
    pos = np.random.permutation(CAP).astype(np.int64)
    grid = -np.ones(CAP, np.int64)
    grid[pos] = np.arange(n)
    VT = np.ones((n, n), np.uint8)
    np.fill_diagonal(VT, 0)
    Ecar = np.zeros(n)
    stats = np.zeros(NST)
    stock = np.zeros(CAP, np.int64)
    out = []
    for g in range(gens):
        n = typ.shape[0]
        is_disc = typ == 1
        is_allc = typ == 0
        food = np.zeros(n, np.int64)
        if MODE == 0:
            net, skipped, mobs = play_sp(is_disc, is_allc, R, arm, stats, VT, pos, grid, RO, MODE, np.zeros(n))
            (located_food(stock, CAPF, FOOD, pos, food) if CS == 0 else located_catch(stock, CS, FOOD, pos, food))
            Erep = net / K + food + LAM * Ecar
        else:
            (located_food(stock, CAPF, FOOD, pos, food) if CS == 0 else located_catch(stock, CS, FOOD, pos, food))
            store = food + LAM * Ecar
            skipped, mobs = play_genes(G, Bv, arm, VT, pos, grid, store)
            Erep = store
        starved = Erep < THETA
        ok = np.flatnonzero(~starved)
        if DM < 0:
            T = n // 2
            surv = np.sort(np.random.permutation(ok)[:T]) if ok.size > T else ok
        elif DM == 0:
            surv = ok
        else:
            surv = ok[np.random.random(ok.size) >= DM]
        Sn = surv.size
        budget = np.zeros(n, np.int64)
        sb = budgets(Erep, KAPPA, budget)
        n_rep = min(CAP - Sn, sb)
        births = np.zeros(n, np.int64)
        funded = np.zeros(n, np.int64)
        draw_parents_budget(1.0 + S * Erep, n_rep, budget, births, funded)
        Epost = Erep - KAPPA * funded
        parents = np.repeat(np.arange(n), births)
        if BLOCKORDER:
            rk = np.array([1, 2, 0])[typ[parents]]
            parents = parents[np.argsort(rk, kind="stable")]
        otyp = typ[parents].copy()
        oG = G[parents].copy()
        oB = Bv[parents].copy()
        mut = np.random.random(otyp.size) < MU
        for u in np.flatnonzero(mut):
            oG[u] = min(1.0, max(0.0, oG[u] + np.random.normal(0.0, SIG)))
            oB[u] = min(1.0, max(0.0, oB[u] + np.random.normal(0.0, SIG)))
        n2 = Sn + otyp.size
        if n2 < 3:
            out.append((g + 1, 0, 0, 0, np.nan, np.nan, 0, 0))
            return out, True
        VT2 = np.ones((n2, n2), np.uint8)
        VT2[:Sn, :Sn] = VT[np.ix_(surv, surv)]
        np.fill_diagonal(VT2, 0)
        E2 = np.zeros(n2)
        E2[:Sn] = Epost[surv]
        grid[:] = -1
        pos2 = np.empty(n2, np.int64)
        pos2[:Sn] = pos[surv]
        grid[pos2[:Sn]] = np.arange(Sn)
        for u in range(otyp.size):
            pc = pos[parents[u]]
            c2 = place(pc, grid, 1)
            if c2 < 0:
                c2 = place(pc, grid, 2)
            if c2 < 0:
                c2 = place_any(grid)
            pos2[Sn + u] = c2
            grid[c2] = Sn + u
        typ = np.concatenate([typ[surv], otyp])
        G = np.concatenate([G[surv], oG])
        Bv = np.concatenate([Bv[surv], oB])
        pos, VT, Ecar = pos2, VT2, E2
        if FORAGE:
            mobs = move_forage(pos, grid, stock)
        else:
            move_all(pos, grid)
        mobs = starved.mean()
        coop = G.mean()
        if (g + 1) % 50 == 0 or g + 1 in (1000,):
            ac, ad = assort(typ, pos, grid, R)
            out.append((g + 1, n2, coop, ((G - Bv) >= 0.5).mean(), Bv.mean(), ad, skipped / (K * n), mobs))
    return out, False


def job(args):
    CS, arm, seed, gens = args
    t0 = time.process_time()
    out, ext = run(1, arm, seed, gens, 1, 4, 1, 1, 0.1, CS)
    return CS, arm, seed, out, ext, time.process_time() - t0


if __name__ == "__main__":
    gens = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    run(1, TEST, 1, 2, 1, 4, 1, 1, 0.1, 8)
    jobs = [(R, arm, s, gens) for R in (8,) for arm in (TEST, SHUFFLED) for s in range(4)]
    with Pool(8) as p:
        res = p.map(job, jobs)
    lines = [f"probe rung 17a SIG {SIG}: rung 16a setting, gens {gens}, 4 seeds per cell; first column = catch size (0 = rung 15 food)",
             "R arm  seed ext | coop@1000 coopWin(1001-end) DISCwin n_win | meanB  assort-def (end) "
             "| skipped turns | starving share per step | cpu s"]
    for R, arm, seed, out, ext, cpu in res:
        a = np.array([r for r in out], float)
        g = a[:, 0]
        c1000 = a[g == 1000, 2][0] if (g == 1000).any() else np.nan
        win = a[g > 1000]
        lines.append(f"{R} {'test' if arm == TEST else 'shuf'} {seed} {int(ext)} | {c1000:.3f} "
                     f"{win[:, 2].mean() if len(win) else np.nan:.3f} {win[:, 3].mean() if len(win) else np.nan:.3f} "
                     f"{win[:, 1].mean() if len(win) else np.nan:.0f} | {a[-1, 4]:.3f} {a[-1, 5]:.3f} | "
                     f"{a[:, 6].mean():.3f} | {a[:, 7].mean():.3f} | {cpu:.0f}")
    txt = "\n".join(lines)
    print(txt)
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"probe_SIG{SIG}.txt"), "w").write(txt + "\n")
