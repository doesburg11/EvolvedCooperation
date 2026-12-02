"""Rung 7 food tests (PREREGISTRATION.md): food = 0 equals rung 6d2, generation-level oracle, frozen sampling test,
corruption tests, guards."""

import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6d2_birth_cost import model as M6
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model as M

ARGS = (0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1))
play6, surv6, budget6, mut6, remap6 = M6.play, M6.draw_survivors, M6.draw_parents_budget, M6.mutate_detail, M6.remap


@njit
def _next():
    return np.random.random()


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("every", [1, 3, 10])
def test_food_zero_equals_rung6d2(arm, every):
    kw = dict(gens=10, n=60, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=1.0, every=every)
    a = M6.run(*ARGS, arm, 11, **kw)
    na = _next()
    b = M.run(*ARGS, arm, 11, food=0, **kw)
    nb = _next()
    for x, y in zip(a, b[:7]):
        assert np.array_equal(x, y)
    assert (b[7] == 0).all() and na == nb


@njit
def _oracle(seed, gens, n, F, lam, kappa, mu, s, k, b, c, q, o, e, a, pe, n_rep, arm, na, nc):
    np.random.seed(seed)
    VT = np.ones((n, n), np.uint8)
    VT_new = np.ones((n, n), np.uint8)
    Ecar = np.zeros(n)
    stats = np.zeros(36)
    stats1 = np.zeros(36)
    counts = np.zeros((gens + 1, 2), np.int64)
    counts[0, 0], counts[0, 1] = na, nc
    foods = np.zeros((gens, n), np.int64)
    for g in range(gens):
        is_disc = np.ones(n, np.bool_)
        is_disc[:na + nc] = False
        is_allc = np.zeros(n, np.bool_)
        is_allc[na:na + nc] = True
        st = stats1 if g == 0 else stats
        net = play6(is_disc, is_allc, k, b, c, q, o, e, a, arm, st, VT, g == 0, pe, g == 0)
        food = np.zeros(n, np.int64)
        for u in range(F):                                    # independent food draw: after play, before energy
            food[np.random.randint(0, n)] += 1
        foods[g] = food
        Erep = net / k + food + lam * Ecar
        f = 1.0 + s * Erep
        sa, sc, sd = surv6(na, nc, n, n - n_rep)
        budget = np.zeros(n, np.int64)
        for i in range(n):
            budget[i] = max(0, int(np.floor(Erep[i] / kappa)))
        births = np.zeros(n, np.int64)
        funded = np.zeros(n, np.int64)
        budget6(f, n_rep, budget, births, funded)
        Epost = Erep - kappa * funded
        oa = births[:na].sum()
        oc = births[na:na + nc].sum()
        od = n_rep - oa - oc
        oc, od, oa, _, _, _, _, _, _ = mut6(oc, od, oa, mu)
        old_na, old_nc = na, nc
        na, nc = oa + sa, oc + sc
        remap6(VT, VT_new, old_na, old_nc, na, nc, sa, sc, sd, stats, Epost, Ecar)
        counts[g + 1, 0], counts[g + 1, 1] = na, nc
    return counts, foods, VT, Ecar, Erep, np.random.random()


def _model_state(seed, gens, n, F, arm, lam=0.5):
    """Seed, run gens generations of the model's chunk on owned arrays; return the state and the next random."""
    M._seed(seed)
    counts = np.zeros((gens + 1, 2), np.int64); counts[0] = (5, 5)
    audit = np.zeros((gens, 13), np.int64)
    VT, VT_new = np.ones((n, n), np.uint8), np.ones((n, n), np.uint8)
    Ecar, Erep, esum = np.zeros(n), np.zeros(n), np.zeros(3)
    births, bhist = np.zeros(n, np.int64), np.zeros((gens, 3, 6), np.int64)
    food, fdhist = np.zeros(n, np.int64), np.zeros((gens, 3), np.int64)
    cost = (np.zeros(n), np.zeros(n, np.int64), np.zeros(n, np.int64), np.zeros((gens, 3, 3), np.int64), food, F, fdhist, np.zeros(n, np.bool_), 1.0, False, np.zeros((gens, 4), np.int64))
    M.chunk(5, 5, 0, gens, counts, audit, n, M.K, M.B, M.C, 0.8, 0.5, 0.1, 0.02, M.S, 0.01, arm, np.zeros(M.NST),
            np.zeros(M.NST), VT, 0.75, n // 2, True, VT_new, lam, Ecar, Erep, esum, births, bhist, 1.0, cost)
    return counts, food.copy(), VT.copy(), Ecar.copy(), Erep.copy(), _next()


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
def test_generation_oracle(arm):
    """After each generation g = 1..8: individual food, reproduction energies, carried energies, views, counts and the
    next random number equal the independent re-implementation's."""
    n, F = 50, 50
    for g in range(1, 9):
        cnt, food, VT, Ecar, Erep, nxt = _model_state(21, g, n, F, arm)
        rc, rfoods, rVT, rEcar, rErep, rnxt = _oracle(21, g, n, F, 0.5, 1.0, 0.01, M.S, M.K, M.B, M.C, 0.8, 0.5, 0.1,
                                                     0.02, 0.75, n // 2, arm, 5, 5)
        assert np.array_equal(cnt, rc) and np.array_equal(food, rfoods[-1])
        assert np.array_equal(Erep, rErep) and np.array_equal(Ecar, rEcar) and np.array_equal(VT, rVT)
        assert nxt == rnxt
    out = M.run(*ARGS, arm, 21, gens=8, n=n, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=1.0, food=F, every=3)
    assert np.array_equal(out[0], rc) and out[7].sum(axis=1).tolist() == [F] * 8


def test_food_enters_weights_without_store():
    """Regression (Codex review): with lam = 0 and food > 0 the weights must include food (1 + s * Erep)."""
    from unittest.mock import patch
    n = 20
    captured = []
    orig = M.draw_parents_budget.py_func

    def capture(f, n_rep, budget, births, funded):
        captured.append(f.copy())
        return orig(f, n_rep, budget, births, funded)
    Ecar, Erep = np.zeros(n), np.zeros(n)
    food, fd = np.zeros(n, np.int64), np.zeros(3, np.int64)
    M._seed(3)
    with patch.object(M, "draw_parents_budget", capture):
        M.generation.py_func(2, 2, n, 10, 3., 1., .8, .5, .1, .02, .1, .001, M.TEST, np.zeros(M.NST),
                             np.zeros(13, np.int64), np.ones((n, n), np.uint8), True, .75, 10, True, 0., Ecar, Erep,
                             np.zeros(3), np.zeros(n, np.int64), np.zeros((3, 6), np.int64), 1.0,
                             (np.zeros(n), np.zeros(n, np.int64), np.zeros(n, np.int64), np.zeros((3, 3), np.int64),
                              food, 20, fd, np.zeros(n, np.bool_), 1.0, False, np.zeros(4, np.int64)))
    assert food.sum() == 20 and np.allclose(captured[0], 1 + 0.1 * Erep)


def test_food_changes_dynamics_and_counts():
    a = M.run(*ARGS, M.TEST, 5, gens=6, n=60, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=1.0, food=60)
    b = M.run(*ARGS, M.TEST, 5, gens=6, n=60, pe=0.75, r=0.5, memory=True, lam=0.5, kappa=1.0, food=0)
    assert (a[7].sum(axis=1) == 60).all()
    assert a[4].sum() > b[4].sum() + 6 * 60 * 0.5          # pre-cost energy sums include the food


@njit
def _sample(seed, gens, n, F):
    np.random.seed(seed)
    tot = np.zeros(n)
    sq = np.zeros(n)
    food = np.zeros(n, np.int64)
    for g in range(gens):
        M.draw_food(n, F, food)
        for i in range(n):
            tot[i] += food[i]
            sq[i] += food[i] * food[i]
    return tot / gens, sq / gens - (tot / gens) ** 2


def _sampling_ok(mean, var, n):
    blocks = [mean[0:10].mean(), mean[10:40].mean(), mean[40:50].mean()]
    slope = np.polyfit(np.arange(n), mean, 1)[0]          # amendment A1: slope, not correlation
    return (np.abs(mean - 1).max() < 0.02 and np.abs(var / (1 - 1 / n) - 1).max() < 0.05
            and abs(slope) < 5e-4 and max(abs(x - 1) for x in blocks) < 0.01)


def test_sampling_frozen():
    mean, var = _sample(31, 20000, 50, 50)
    assert _sampling_ok(mean, var, 50)


def test_fixed_recipient_caught_by_sampling():
    food = np.zeros(50, np.int64)
    food[7] = 50
    assert M.check_food(food, 50) == 0                    # conserves units: passes the in-model check
    mean, var = food.astype(float), np.zeros(50)
    assert not _sampling_ok(mean, var, 50)


def test_corruptions_caught():
    food = np.array([1, 0, 2, 1, 1], np.int64)
    assert M.check_food(food, 5) == 0
    lost = food.copy(); lost[2] -= 1
    dup = food.copy(); dup[0] += 1
    neg = food.copy(); neg[0] = -1; neg[1] = 1
    assert M.check_food(lost, 5) > 0 and M.check_food(dup, 5) > 0 and M.check_food(neg, 5) > 0
    net = np.array([3.0, -1.0, 6.0, 0.0, 2.0]); Ecar = np.array([0.4, 0.0, 1.0, -0.2, 0.0])
    E = net / 10 + food + 0.5 * Ecar
    assert M.check_energy_food(net, 10, 0.5, Ecar, food, E, 1.0) == 0
    omitted = net / 10 + 0.5 * Ecar
    assert M.check_energy_food(net, 10, 0.5, Ecar, food, omitted, 1.0) > 0


def test_food_guard():
    for bad in (-1, 1.5):
        with pytest.raises(ValueError):
            M.run(*ARGS, M.TEST, 3, gens=1, n=20, lam=0.5, memory=True, kappa=1.0, food=bad)
