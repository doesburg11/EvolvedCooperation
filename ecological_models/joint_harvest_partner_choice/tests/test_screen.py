"""Incomes against direct enumeration and a small agent simulation, the mutation kernels, and the pass rule."""
import numpy as np
import pytest

from ecological_models.joint_harvest_partner_choice import screen as s

PAY = s.pair_payoffs(4, 1.5, 0.2)


def random_x(seed):
    x = np.random.default_rng(seed).random((s.M, s.M)) ** 4
    return x / x.sum()


def test_pair_payoffs_by_hand():
    food = 1.5**4 / (1.5**4 + 1.5**4)
    assert np.isclose(PAY[10, 5], food / 2 - 0.2) and np.isclose(PAY[5, 10], food / 2 - 0.1)
    assert PAY[0, 0] == 0


@pytest.mark.parametrize("choice", [True, False])
@pytest.mark.parametrize("find", [1.0, 0.2])
def test_incomes_equal_enumeration(choice, find):
    x, stay, solo = random_x(1), 0.9, 0.07
    u = x.copy()
    w = s.incomes(x, PAY, solo, find, stay, choice, u)
    types = [(i, a) for i in range(s.M) for a in range(s.M)]
    total, rounds_all = u.sum(), 0.0
    for i, a in types:
        got, rounds = (1 - find) * solo, 1 - find
        for j, b in types:
            last = 1 / (1 - stay) if (not choice) or (j >= a and i >= b) else 1.0
            p = find * u[j, b] / total * last
            got, rounds = got + p * PAY[i, j], rounds + p
        assert np.isclose(w[i, a], got / rounds)
        assert np.isclose(u[i, a] * rounds, x[i, a], atol=1e-10)  # everybody is single or paired
        rounds_all += u[i, a] * rounds
    assert np.isclose(rounds_all, 1)


def test_incomes_match_an_agent_simulation():
    """Four types, fixed frequencies: the dead are replaced by a newborn of the same type."""
    rng = np.random.default_rng(3)
    kinds = [(8, 8), (8, 0), (3, 0), (3, 8)]
    share, find, life, split, solo = [0.4, 0.2, 0.3, 0.1], 0.4, 20, 0.05, 0.1
    x = np.zeros((s.M, s.M))
    for q, p in zip(kinds, share):
        x[q] = p
    n = 4000
    kind = np.repeat(np.arange(4), [int(p * n) for p in share])
    e, a = np.array(kinds)[kind].T
    mate, gain, rounds = np.full(n, -1), np.zeros(4), np.zeros(4)
    for t in range(3000):
        single = np.flatnonzero(mate < 0)
        rng.shuffle(single)
        seek = single[rng.random(len(single)) < find]
        seek = seek[: len(seek) // 2 * 2]
        mate[seek[::2]], mate[seek[1::2]] = seek[1::2], seek[::2]
        paired = mate >= 0
        inc = np.where(paired, PAY[e, e[mate]], solo)
        if t >= 300:
            gain += np.bincount(kind, inc, 4)
            rounds += np.bincount(kind, minlength=4)
        dead = rng.random(n) < 1 / life
        i = np.flatnonzero(paired & (np.arange(n) < mate))
        j = mate[i]
        end = dead[i] | dead[j] | (rng.random(len(i)) < split) | (e[j] < a[i]) | (e[i] < a[j])
        mate[i[end]], mate[j[end]] = -1, -1
    w = s.incomes(x, PAY, solo, find, (1 - 1 / life) ** 2 * (1 - split), True, x.copy())
    assert np.allclose(gain / rounds, [w[q] for q in kinds], atol=0.003)


def test_kernels_keep_mass_and_levels():
    for kind in s.KERNEL:
        assert np.allclose(s.kernel(kind).sum(0), 1)
    t = s.kernel("step")
    assert t[4, 5] == t[6, 5] == 0.5 and t[0, 0] == t[1, 0] == 0.5


def test_demand_is_neutral_without_choice():
    w = s.incomes(random_x(2), PAY, 0.1, 0.3, 0.9, False, random_x(2))
    assert np.allclose(w, w[:, :1])


def test_choosy_and_tolerant_workers_tie_when_all_work():
    """The known weak spot: without slackers, demanding work earns nothing extra."""
    x = np.zeros((s.M, s.M))
    x[8, 8] = x[8, 0] = 0.5
    w = s.incomes(x, PAY, 0.1, 0.3, 0.9, True, x.copy())
    assert np.isclose(w[8, 8], w[8, 0])


def test_dilemma():
    pay = np.zeros((s.M, s.M))
    pay[5, 5], pay[2, 5], pay[5, 2], pay[2, 2] = 1.0, 1.2, 0.3, 0.5
    assert s.tempted(pay, 5) == [2]
    for cell, value in (((2, 5), 0.9), ((5, 2), 1.1), ((2, 2), 1.1)):
        q = pay.copy()
        q[cell] = value
        assert s.tempted(q, 5) == []


def test_slackers_lose_checks_every_demand_and_small_slackers():
    pay = s.pair_payoffs(4, 1.5, 0.3)
    assert 9 in s.tempted(pay, 10)
    x = s.start(10, 10)
    w = np.zeros((s.M, s.M))
    w[10] = 1.0
    assert s.slackers_lose(x, w, pay, 10)
    w[9, 4] = 1.1  # one demand level of the smallest slacker
    assert not s.slackers_lose(x, w, pay, 10)


def test_kept_rule():
    on = {"low": 0.7, "slackers": 0.05, "slackers_lose": True, "dilemma": True}
    off = {"high": 0.2}
    assert s.kept(0.8, on, off)["good"]
    for change in ({"low": 0.49}, {"slackers": 0.11}, {"slackers_lose": False}, {"dilemma": False}):
        assert not s.kept(0.8, {**on, **change}, off)["good"]
    assert not s.kept(0.8, on, {"high": 0.6})["good"]


def test_negative_income_floor():
    """A type that loses more than it earns hardly breeds, but the frequencies stay valid."""
    x = np.zeros((s.M, s.M))
    x[10, 0], x[0, 0] = 0.01, 0.99
    pay = s.pair_payoffs(8, 1.5, 0.35)
    y = s.evolve(x, x.copy(), pay, 0.1, 0.3, 0.9, False, 0.0, s.kernel("any"), 0.0, 1)[0]
    assert np.isclose(y.sum(), 1) and 0 < y[10, 0] < 1e-6


def _rows(hit, spreads=True):
    names = ["_".join(map(str, v)) for v in s.VARIANTS]
    base = dict.fromkeys(s.CONDITIONS, True)
    return [{"eco": list(q), "variants": {n: {**base, "good": hit(q, n), "spreads": spreads and hit(q, n)}
                                          for n in names}} for q in s.ECOLOGIES]


def test_judge():
    n = len(s.ECOLOGIES)
    assert n == 1296
    v = s.judge(_rows(lambda q, name: True))
    assert v["robust"] == v["robust_spreads_too"] == n * 4 // 6 and v["passed"]
    assert s.judge(_rows(lambda q, name: True, False))["robust_spreads_too"] == 0
    assert s.judge(_rows(lambda q, name: name != "0.003_step_0.5"))["robust"] == 0  # one variant missing
    assert s.judge(_rows(lambda q, name: q[2] <= 0.15))["robust"] == 0  # the lowest cost has one neighbour
    for count, passed in ((64, False), (65, True)):
        keep = {(*q[:2], *q[3:]) for q in [q for q in s.ECOLOGIES if q[2] == 0.2][:count]}
        v = s.judge(_rows(lambda q, name: (*q[:2], *q[3:]) in keep and 0.15 <= q[2] <= 0.25))
        assert v["robust"] == count and v["passed"] is passed


def test_simulate_runs_its_whole_length():
    r = s.simulate((4, 1.5, 0.2, 0.1, 10, 0.3, 0.05), (0.01, "step", 0.5), True, s.start(8, 8), 3000, 2000)
    assert np.isclose(r["x"].sum(), 1) and (r["x"] >= 0).all() and r["low"] <= r["high"]
    x, u = s.start(8, 8), s.start(8, 8)
    y = s.evolve(x, u, s.pair_payoffs(4, 1.5, 0.2), 0.1, 0.3, 0.9**2 * 0.95, True, 0.01, s.kernel("step"), 0.5, 3000)[0]
    assert np.allclose(r["x"], y)
