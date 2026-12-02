"""Rung 17a2 tests (PREREGISTRATION.md): rand_place = False equals rung 17a (genes on, both arms, live and extinct runs);
an independent oracle of whole spatial steps with rand_place = True (shuffle, placement with ring order and torus
wrap, gene inheritance and forced mutation in ascending t, foraging movement, next random number); contention; no
shuffle draw for m <= 1 and at an extinct transition; corruption tests; runner integration and validator rejection."""

import inspect

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a_evolving_help import model as M17
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import run as R

ARGS = (0.8, 0.5, 0.1, 0.02)
START = (0.1, 0.8, 0.1)


@njit
def _seed(s):
    np.random.seed(s)


@njit
def _next():
    return np.random.random()


def _sp(mod, arm, seed, gens, W, H, F, mu=0.01, sigma=0.05, **kw):
    return mod.run_sp(*ARGS, mu, START, arm, seed, (W, H), gens=gens, n=W * H, pe=0.75, r=0.5, memory=True, lam=0.5,
                      kappa=4.0, food=F, starve=True, theta=1.0, return_state=True, ro=1, fcap=4, share=True,
                      forage=True, pdeath=0.1, catch=8, genes=True, sigma=sigma, **kw)


def _eq(a, b):
    assert len(a) == len(b)
    for x, y in zip(a, b):
        assert np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True)


# ------------------------------------------------------------------ rand_place = False is rung 17a

CONFIGS = [(8, 6, 48), (8, 6, 16), (10, 10, 64), (6, 5, 8), (12, 9, 104)]


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F", CONFIGS)
def test_off_equals_rung17a(arm, W, H, F):
    a = _sp(M17, arm, 41, 15, W, H, F)
    na = _next()
    b = _sp(M, arm, 41, 15, W, H, F, rand_place=False)
    nb = _next()
    assert na == nb
    _eq(a, b)


def test_off_covers_live_and_extinct_runs():
    ext = [_sp(M, arm, 41, 15, W, H, F, rand_place=False)[10] for arm in (0, 1) for W, H, F in CONFIGS]
    assert any(e != -1 for e in ext) and any(e == -1 for e in ext)


def test_on_differs_from_off_and_runs_clean():
    diff = 0
    for arm in (0, 1):
        a = _sp(M, arm, 41, 15, 10, 10, 64, rand_place=False)
        b = _sp(M, arm, 41, 15, 10, 10, 64, rand_place=True)        # in-model checks raise on any failure
        diff += not np.array_equal(np.asarray(a[0]), np.asarray(b[0]))
    assert diff >= 1


def test_extinct_first_transition_makes_no_shuffle_draw():
    found = 0
    for seed in range(200):
        a = _sp(M, 0, seed, 3, 6, 5, 8, rand_place=False)
        na = _next()
        if a[10] != 1:
            continue
        b = _sp(M, 0, seed, 3, 6, 5, 8, rand_place=True)
        nb = _next()
        _eq(a, b)
        assert na == nb
        found += 1
        if found >= 3:
            break
    assert found >= 1


# ------------------------------------------------------------------ independent oracle of one spatial step

@njit
def _oracle(seed, W, H, pos_old, newpar, surv_of, Gold, Bold, mu, sig, stock):
    """newpar[t]: old parent of new individual t (-1 for a survivor); surv_of[t]: old index of survivor t (-1 for an
    offspring), from the independent _layout below. Shuffle of offspring indices (ascending t), placement, genes
    (ascending t), foraging movement. Returns pos, G, B, tiers, grid, next random."""
    np.random.seed(seed)
    cap = W * H
    n_new = newpar.shape[0]
    c = np.empty(cap, np.int64)
    grid = -np.ones(cap, np.int64)
    pos = -np.ones(n_new, np.int64)
    m = 0
    for t in range(n_new):
        if surv_of[t] >= 0:
            pos[t] = pos_old[surv_of[t]]
            grid[pos[t]] = t
        else:
            m += 1
    order = np.empty(m, np.int64)
    m = 0
    for t in range(n_new):
        if newpar[t] >= 0:
            order[m] = t
            m += 1
    for x in range(m - 1, 0, -1):
        y = np.random.randint(0, x + 1)
        order[x], order[y] = order[y], order[x]
    tiers = np.zeros(n_new, np.int64)
    for t in order:
        ax, ay = pos_old[newpar[t]] % W, pos_old[newpar[t]] // W
        chosen = -1
        for rad in (1, 2):
            nc = 0
            for dy in range(-rad, rad + 1):
                for dx in range(-rad, rad + 1):
                    cell = ((ay + dy) % H) * W + (ax + dx) % W
                    if grid[cell] < 0:
                        c[nc] = cell
                        nc += 1
            if nc > 0:
                chosen = c[np.random.randint(0, nc)]
                tiers[t] = rad
                break
        if chosen < 0:
            nc = 0
            for cell in range(cap):
                if grid[cell] < 0:
                    c[nc] = cell
                    nc += 1
            chosen = c[np.random.randint(0, nc)]
            tiers[t] = 3
        pos[t] = chosen
        grid[chosen] = t
    G = np.zeros(n_new)
    B = np.zeros(n_new)
    for t in range(n_new):
        if surv_of[t] >= 0:
            G[t] = Gold[surv_of[t]]
            B[t] = Bold[surv_of[t]]
            continue
        G[t] = Gold[newpar[t]]
        B[t] = Bold[newpar[t]]
        if np.random.random() < mu:
            G[t] = min(1.0, max(0.0, G[t] + np.random.normal(0.0, sig)))
            B[t] = min(1.0, max(0.0, B[t] + np.random.normal(0.0, sig)))
    mo = np.arange(n_new)
    for x in range(n_new - 1, 0, -1):
        y = np.random.randint(0, x + 1)
        mo[x], mo[y] = mo[y], mo[x]
    for i in mo:
        x0, y0 = pos[i] % W, pos[i] // W
        best = -1
        nc = 0
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if dx == 0 and dy == 0:
                    continue
                cell = ((y0 + dy) % H) * W + (x0 + dx) % W
                if grid[cell] >= 0:
                    continue
                if stock[cell] > best:
                    best = stock[cell]
                    c[0] = cell
                    nc = 1
                elif stock[cell] == best:
                    c[nc] = cell
                    nc += 1
        if nc == 0:
            continue
        dest = c[np.random.randint(0, nc)]
        grid[pos[i]] = -1
        grid[dest] = i
        pos[i] = dest
    return pos, G, B, tiers, grid, np.random.random()


def _fixture(rng, W, H, n_old, n_die, max_births):
    cells = rng.choice(W * H, n_old, replace=False).astype(np.int64)
    dead = set(rng.choice(n_old, n_die, replace=False).tolist())
    s_old = np.array([i for i in range(n_old) if i not in dead], np.int64)
    free = W * H - s_old.size
    births = np.zeros(n_old, np.int64)
    left = free
    for i in rng.permutation(n_old):
        b = int(min(rng.integers(0, max_births + 1), left))
        births[i] = b
        left -= b
    Gold = rng.random(n_old)
    Bold = rng.random(n_old)
    stock = rng.integers(0, 3, W * H).astype(np.int64)
    return cells, s_old, births, Gold, Bold, stock


def _layout(old_na, old_nc, n_old, s_old, births):
    """Independent rung-17a layout without label mutants: per block (ALLD, ALLC, DISC) its survivors in ascending old
    index, then its offspring by parent index. Returns newpar, surv_of, new_na, new_nc, s_new."""
    lo = [0, old_na, old_na + old_nc, n_old]
    newpar, surv_of, sizes, s_new = [], [], [], {}
    for b in range(3):
        k0 = len(newpar)
        for i in sorted(int(x) for x in s_old if lo[b] <= x < lo[b + 1]):
            s_new[i] = len(newpar)
            newpar.append(-1)
            surv_of.append(i)
        for i in range(lo[b], lo[b + 1]):
            for _ in range(int(births[i])):
                newpar.append(i)
                surv_of.append(-1)
        sizes.append(len(newpar) - k0)
    return (np.array(newpar, np.int64), np.array(surv_of, np.int64), sizes[0], sizes[1],
            np.array([s_new[int(i)] for i in s_old], np.int64))


def _model_step(seed, W, H, cells, s_old, births, Gold, Bold, mu, sig, stock, rand_place=True, old_na=0, old_nc=0):
    n_old = cells.size
    S = s_old.size
    n_new = S + int(births.sum())
    _, _, new_na, new_nc, s_new = _layout(old_na, old_nc, n_old, s_old, births)
    sp = np.zeros(7, np.int64)
    fg = np.zeros(1, np.int64)
    gh = np.zeros(M.NGH, np.int64)
    Gn, Bn = np.zeros(n_new), np.zeros(n_new)
    st = stock.copy()
    _seed(seed)
    pos, grid, par, tier = M.spatial_step(cells, old_na, old_nc, births, np.zeros(6, np.int64), new_na, new_nc,
                                          s_old, s_new, W, H, sp, True, st, fg, True, Gold, Bold,
                                          Gn, Bn, mu, sig, gh, rand_place)
    return pos, Gn, Bn, tier, _next(), par, sp, grid


def _check(seed, W, H, cells, s_old, births, Gold, Bold, mu, sig, stock, na=0, nc=0):
    pos, G, B, tier, nxt, par, sp, grid = _model_step(seed, W, H, cells, s_old, births, Gold, Bold, mu, sig, stock,
                                                      True, na, nc)
    newpar, surv_of, _, _, _ = _layout(na, nc, cells.size, s_old, births)
    assert np.array_equal(par, newpar)
    po, Go, Bo, to, go, no = _oracle(seed, W, H, cells, newpar, surv_of, Gold, Bold, mu, sig, stock)
    assert np.array_equal(pos, po) and np.array_equal(G, Go) and np.array_equal(B, Bo)
    assert np.array_equal(tier, to) and np.array_equal(grid, go) and nxt == no


@pytest.mark.parametrize("seed", range(12))
@pytest.mark.parametrize("W,H,n_old,n_die,mb,na,nc", [(7, 6, 36, 10, 3, 0, 0), (5, 5, 25, 12, 4, 0, 0),
                                                       (9, 7, 20, 5, 3, 0, 0), (7, 6, 36, 12, 3, 8, 10),
                                                       (8, 8, 50, 20, 3, 15, 15)])
def test_oracle_whole_step(seed, W, H, n_old, n_die, mb, na, nc):
    rng = np.random.default_rng(1000 * seed + W + na)
    cells, s_old, births, Gold, Bold, stock = _fixture(rng, W, H, n_old, n_die, mb)
    mu, sig = (0.99, 0.3) if seed % 2 else (0.3, 0.1)              # forced and partial mutation
    assert births.sum() >= 2
    _check(seed, W, H, cells, s_old, births, Gold, Bold, mu, sig, stock, na, nc)


def test_oracle_fixture_at_torus_edge():
    W, H = 6, 5
    # parents in the corner cells, survivors elsewhere; offspring must wrap around
    cells = np.array([0, 5, 24, 29, 14, 15], np.int64)
    s_old = np.array([4, 5], np.int64)
    births = np.array([2, 2, 1, 1, 0, 0], np.int64)
    Gold, Bold = np.linspace(0.1, 0.9, 6), np.linspace(0.9, 0.1, 6)
    stock = np.arange(30, dtype=np.int64) % 3
    for seed in range(20):
        _check(seed, W, H, cells, s_old, births, Gold, Bold, 0.5, 0.2, stock)
        _check(seed, W, H, cells, s_old, births, Gold, Bold, 0.5, 0.2, stock, 2, 2)     # three blocks


def test_contention_order_decides_who_gets_the_local_cell():
    # 7x7 full grid; two parents at cells 8 ((1,1)) and 10 ((3,1)) each with one birth; the only free cell within radius
    # 1 of both is 9 ((2,1)); a far cell 40 is also free. Survivors: everyone except the individuals at 9 and 40.
    W, H = 7, 7
    cells = np.arange(49, dtype=np.int64)
    s_old = np.array([i for i in range(49) if i not in (9, 40)], np.int64)
    births = np.zeros(49, np.int64)
    births[8] = 1
    births[10] = 1
    stock = np.zeros(49, np.int64)
    G0, B0 = np.zeros(49), np.zeros(49)
    S = s_old.size
    winners_on, winners_off = set(), set()
    for seed in range(40):
        _, _, _, tier, _, par, _, _ = _model_step(seed, W, H, cells, s_old, births, G0, B0, 0.0, 0.0, stock, True)
        winners_on.add(int(par[S + int(np.argmin(tier[S:]))]))
        _, _, _, tier2, _, par2, _, _ = _model_step(seed, W, H, cells, s_old, births, G0, B0, 0.0, 0.0, stock, False)
        winners_off.add(int(par2[S + int(np.argmin(tier2[S:]))]))
    assert winners_on == {8, 10} and winners_off == {8}             # off: layout order, the lower parent first


@pytest.mark.parametrize("m", [0, 1])
def test_no_shuffle_draw_for_m_at_most_one(m):
    W, H = 6, 5
    cells = np.arange(30, dtype=np.int64)
    s_old = np.arange(1, 30, dtype=np.int64)                       # individual 0 dies, its cell is free
    births = np.zeros(30, np.int64)
    births[3] = m
    stock = np.ones(30, np.int64)
    G0, B0 = np.full(30, 0.5), np.full(30, 0.5)
    a = _model_step(5, W, H, cells, s_old, births, G0, B0, 0.5, 0.1, stock, True)
    b = _model_step(5, W, H, cells, s_old, births, G0, B0, 0.5, 0.1, stock, False)
    for x, y in zip(a, b):
        assert np.array_equal(np.asarray(x), np.asarray(y))


def test_place_order_check_corruptions():
    parent = np.array([-1, -1, 0, 0, 1], np.int64)
    assert M.check_place_order(np.array([4, 2, 3], np.int64), parent) == 0
    assert M.check_place_order(np.array([2, 2, 3], np.int64), parent) > 0      # duplicate, 4 missing
    assert M.check_place_order(np.array([0, 2, 3], np.int64), parent) > 0      # a survivor in the order
    assert M.check_place_order(np.array([2, 3], np.int64), parent) > 0         # an offspring missing
    assert M.check_place_order(np.array([2, 3, 7], np.int64), parent) > 0      # out of range


# ------------------------------------------------------------------ runner integration and validator

def test_runner_forwards_rand_place():
    assert R.RAND_PLACE is True and "rand_place=RAND_PLACE" in inspect.getsource(R.run_one)
    assert "rand_place=RAND_PLACE" in inspect.getsource(R.benchmark)


def test_runner_path_uses_random_placement(monkeypatch, tmp_path):
    kw = dict(N=60, FOOD=64, GENS=12, G_END=5, WIN=(6, 12), SEEDS=(4405,), DATA=tmp_path, GRID=(10, 6))
    for k, v in kw.items():
        monkeypatch.setattr(R, k, v)
    (tmp_path / "heartbeats").mkdir()
    (tmp_path / "runs").mkdir()
    job = ("main", "test", 4405)
    on = R.run_one(job)
    monkeypatch.setattr(R, "RAND_PLACE", False)
    off = R.run_one(job)
    assert on[0]["rand_place"] is True and off[0]["rand_place"] is False
    assert not np.array_equal(np.asarray(on[1]), np.asarray(off[1])) or \
        not np.array_equal(np.asarray(on[2]), np.asarray(off[2]))
    mu, start, _ = R.CONDITIONS["main"]
    direct = M.run(R.Q, R.O, R.E, R.A, mu, start, R.ARMS["test"], 4405, gens=12, n=60, k=R.K, b=R.B_, c=R.C_,
                   s=R.S_, pe=R.P_EMP, r=R.R_REP, memory=R.MEMORY, lam=R.LAM, kappa=R.KAPPA, food=64,
                   starve=R.STARVE, theta=R.THETA, free_space=R.FREE_SPACE, space=R.SPACE, grid=(10, 6), ro=R.RO,
                   fcap=R.FCAP, share=R.SHARE, forage=R.FORAGE, pdeath=R.PDEATH, catch=R.CATCH, genes=R.GENES,
                   sigma=R.SIGMA, rand_place=True)
    assert np.array_equal(np.asarray(direct[0]), np.asarray(on[1]))
    assert np.array_equal(np.asarray(direct[1])[:, :np.asarray(direct[1]).shape[1]],
                          np.asarray(on[2])[:, :np.asarray(direct[1]).shape[1]])
    assert np.array_equal(direct[-4], on[3], equal_nan=True)
    assert np.array_equal(direct[-2], on[4]) and np.array_equal(direct[-1], on[5])


def test_uncond_estimand_counts_extinct_runs_as_zero(monkeypatch, tmp_path):
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement.tests import \
        test_run17a2 as T
    rows, counts, audits = T._small(monkeypatch, tmp_path, seeds=(4401, 4402), FOOD=24, GENS=30, WIN=(11, 30))
    t = [dict(r) for r in rows if r["arm"] == "test"]
    assert len(t) == 2 and all(r["extinct_at"] == -1 and r["win_share_uncond"] is not None for r in t)
    live = t[0]["win_share_uncond"]
    t[1]["extinct_at"], t[1]["win_share_uncond"], t[1]["final_mean_b"] = 5, None, None
    d = R.describe(t + [r for r in rows if r["arm"] == "shuffled"])["main_test"]
    assert d["uncond_share_ext0"] == pytest.approx(live / 2)
    assert d["runs_final_mean_b_below_01"] == int(t[0]["final_mean_b"] < 0.1)
