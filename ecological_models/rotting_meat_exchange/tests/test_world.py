import numpy as np
import pytest

from ecological_models.rotting_meat_exchange import world as w

STRANGERS = 1.0                                              # a new partner every day, as in the calculation


def steady(kind, P, half, supply, mu, seed=1, days=60_000):
    pop = w.population(1000, kind, seed)
    n, d, o, _ = w.live(pop, 1000, days, days // 10, P, 2, half, supply, mu, STRANGERS, 0.0, 0.0, 0.0, False, False, w.NOBODY, seed)
    assert d == days
    o = o[2:].sum(0)
    return dict(N=o[0] / (0.8 * days), life=o[0] / o[4], eaten=o[6] / o[5] / P, gifts=o[2] / o[0])


@pytest.mark.parametrize("P,half,mu,keep,q,life,eaten,q_all,life_all,eaten_all", [
    # exact values from PredPreyGrass/research_notes/forager_nonlinear_food_value/partial_decay.py, keep 2
    (20, 2.0, 0.0, 1, 0.1290, 22.1, 0.388, 0.0943, 34.1, 0.530),
    (20, 1.0, 0.0, 1, 0.1794, 28.5, 0.279, 0.1253, 39.8, 0.399),
    (10, 2.0, 0.0, 2, 0.1804, 27.7, 0.554, 0.1467, 39.0, 0.681),
    (10, 1.0, 0.01, 2, 0.2524, 30.0, 0.421, 0.2001, 37.9, 0.531),
])
def test_population_agrees_with_the_exact_calculation(P, half, mu, keep, q, life, eaten, q_all, life_all, eaten_all):
    for kind, a, b, c in (((keep, 0, 0), q, life, eaten), ((keep, 9, 0), q_all, life_all, eaten_all)):
        r = steady(kind, P, half, 1000 * q, mu)
        assert r["N"] == pytest.approx(1000 * q / a, rel=0.01)
        assert r["life"] == pytest.approx(b, rel=0.01) and r["eaten"] == pytest.approx(c, rel=0.01)


def test_pairs_and_stores_stay_consistent():
    eco = (20, 2, 0.01, 0.05)
    for shuffled in (False, True):
        pop, n = w.population(200, w.START, 3), 200
        for step in range(200):
            n, *_ = w.run(pop, n, eco, 7, step, mutation=0.3, shuffled=shuffled)
            i = np.arange(n)
            m = pop[:n, w.MATE]
            has = m >= 0
            assert (pop[m[has], w.MATE] == i[has]).all() and (m[has] != i[has]).all() and m.max() < n
            assert pop[:n, w.X].min() > 0 and pop[:n, w.X].max() < w.BIRTH and pop[:n, w.Y].min() >= 0 and pop[:n, w.Y].max() <= 2 * 20 + w.GIFT
            assert (pop[:n, w.K:w.F + 1] >= 0).all() and (pop[:n, w.K:w.F + 1] < w.LEVELS).all()


def frozen_pair(limit_a, limit_b, days=1, **kw):
    """Two pairs who cannot starve or catch anything; a carries food, b has none."""
    pop = w.population(4, w.START, 0)
    pop[:4, w.X] = 9
    pop[:4, w.MATE] = [1, 0, 3, 2]
    pop[0, w.Y], pop[0, w.L], pop[1, w.L] = 40, limit_a, limit_b
    arg = dict(fail=0.0, unseen=0.0, shuffled=False) | kw
    n, _, o, _ = w.live(pop, 4, days, days, 20, 2, 1000.0, 0.0, 0.0, 0.0, arg["fail"], arg["unseen"], 0.0, arg["shuffled"], False, w.NOBODY, 1)
    return pop, o[0]


def test_gift_moves_food_and_is_counted():
    pop, o = frozen_pair(2, 2)
    assert o[1] == o[2] == 1 and pop[0, w.DEBT] == 1 and pop[1, w.DEBT] == -1
    assert pop[1, w.X] == 10 and pop[0, w.Y] in (35, 36)     # b ate the gift of 2 and paid 1; a ate 2 and gave 2
    pop, o = frozen_pair(0, 2)
    assert o[1] == 1 and o[2] == 0 and pop[1, w.X] == 8
    pop, o = frozen_pair(2, 2, fail=1.0)
    assert o[2] == 0 and pop[0, w.DEBT] == 0 and pop[1, w.X] == 8
    pop, o = frozen_pair(2, 2, unseen=1.0)
    assert o[2] == 1 and pop[0, w.DEBT] == 1 and pop[1, w.DEBT] == 0 and pop[1, w.X] == 10


def test_limit_stops_giving_until_the_partner_returns_a_gift():
    for limit in (1, 2, 3):
        pop = w.population(4, (0, limit, 0), 0)              # forgets nothing
        pop[:4, w.X], pop[:4, w.MATE] = 9, [1, 0, 3, 2]
        gifts = 0
        for day in range(8):
            pop[0, w.Y], pop[1, w.Y], pop[:4, w.X] = 40, 0, 9
            _, _, o, _ = w.live(pop, 4, 1, 1, 20, 2, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, w.NOBODY, day)
            gifts += o[0, 2]
        assert gifts == limit
        pop[0, w.Y], pop[1, w.Y], pop[:4, w.X] = 0, 40, 9
        _, _, o, _ = w.live(pop, 4, 1, 1, 20, 2, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, w.NOBODY, 99)
        assert o[0, 2] == 1 and pop[0, w.DEBT] == limit - 1


def test_a_never_giver_does_not_pay_back():
    """The fault of the first screen: with limit 0 a forager that had received more than it gave did give."""
    for shuffled in (False, True):
        for limit, gives in ((0, 0), (1, 1)):
            pop = w.population(4, (0, limit, 0), 0)
            pop[:4, w.X], pop[:4, w.MATE] = 9, [1, 0, 3, 2]
            pop[0, w.Y], pop[:4, w.DEBT] = 40, -3
            _, _, o, _ = w.live(pop, 4, 1, 1, 20, 2, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, shuffled, False, w.NOBODY, 1)
            assert o[0, 1] == 1 and o[0, 2] == gives


def test_never_givers_among_givers_give_nothing():
    """Givers who all become never-givers, with the debts they had, make no gift from then on."""
    for shuffled in (False, True):
        pop = w.population(200, w.START, 7)
        n, _, o, _ = w.run(pop, 200, (20, 1, 0.0, 0.01), 2_000, 7, shuffled=shuffled)
        assert o[0, 2] > 0 and (pop[:n, w.DEBT] < 0).any()
        pop[:n, w.L] = 0                                     # all become never-givers, with the debts they had
        n, _, o, _ = w.run(pop, n, (20, 1, 0.0, 0.01), 2_000, 8, shuffled=shuffled)
        assert o[0, 1] > 100 and o[0, 2] == 0


def test_shuffled_memory_looks_at_the_other_pair():
    for other, gives in ((5, 0), (-5, 1)):
        pop = w.population(4, (0, 1, 0), 0)
        pop[:4, w.X], pop[:4, w.MATE] = 9, [1, 0, 3, 2]
        pop[0, w.Y], pop[:4, w.DEBT] = 40, [0, 0, other, other]
        _, _, o, _ = w.live(pop, 4, 1, 1, 20, 2, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, True, False, w.NOBODY, 1)
        assert o[0, 1] == 1 and o[0, 2] == gives


def test_a_death_frees_the_partner_and_keeps_other_pairs():
    pop = w.population(6, w.START, 0)
    pop[:6, w.X], pop[:6, w.MATE], pop[:6, w.TAG] = [1, 9, 9, 9, 1, 9], [1, 0, 3, 2, 5, 4], range(6)
    pop[:6, w.DEBT] = [1, -1, 2, -2, 3, -3]
    n, *_ = w.live(pop, 6, 1, 1, 20, 2, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, w.NOBODY, 1)
    row = {t: i for i, t in enumerate(pop[:n, w.TAG])}
    assert n == 4 and set(row) == {1, 2, 3, 5}               # 0 and 4 starved
    assert pop[row[1], w.MATE] == pop[row[5], w.MATE] == -1
    assert pop[row[2], w.MATE] == row[3] and pop[row[3], w.MATE] == row[2] and pop[row[2], w.DEBT] == 2


def test_newborn_inherits_and_one_trait_mutates():
    changed = np.zeros(3)
    for seed in range(400):
        pop = w.population(4, (5, 5, 4), 0)
        pop[:4, w.X], pop[0, w.X], pop[0, w.Y], pop[0, w.TAG] = 9, 11, 2, 7
        n, _, o, _ = w.live(pop, 4, 1, 1, 20, 2, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, False, False, w.NOBODY, seed)
        assert n == 5 and o[0, 3] == 1 and pop[0, w.X] == 7 and pop[4, w.X] == 5 and pop[4, w.Y] == 0 and pop[4, w.MATE] == -1
        assert pop[4, w.TAG] == 7 and pop[4, w.PARENT] == pop[0, w.ID] and pop[4, w.ID] == 5
        d = pop[4, w.K:w.F + 1] != (5, 5, 4)
        assert d.sum() == 1                                  # away from the edges a mutation always changes one trait
        changed += d
    assert changed.min() > 90                                # 133 expected each


def test_the_number_of_a_dead_parent_is_not_used_again():
    pop = w.population(4, w.NEVER, 0)
    pop[:4, w.X], pop[0, w.X], pop[0, w.Y], pop[2, w.PARENT] = 9, 11, 2, 5
    n, *_ = w.live(pop, 4, 1, 1, 20, 2, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, w.NOBODY, 1)
    assert n == 5 and pop[4, w.ID] == 6


def test_mutation_reaches_every_level():
    pop = w.population(200, w.START, 5)
    n, *_ = w.run(pop, 200, (20, 2, 0.0, 0.05), 20_000, 5, mutation=1.0)
    for t in range(3):
        assert len(np.unique(pop[:n, w.K + t])) >= w.LEVELS[t] - 1
    pop = w.population(200, w.START, 5)
    n, *_ = w.run(pop, 200, (20, 2, 0.0, 0.05), 5_000, 5)
    assert (pop[:n, w.K:w.F + 1] == w.START).all()


def test_neutral_marker_takes_over_at_its_share():
    start = w.population(40, w.START, 1)
    pop0, n0 = start, 40
    won = 0
    for s in range(3_000):
        pop = pop0.copy()
        pop[:10, w.TAG] = 1
        n, d, _, _ = w.live(pop, n0, 10**6, 10**6, 20, 2, 2.0, 5.2, 0.0, 0.05, 0.05, 0.05, 0.0, False, True, w.NOBODY, s)
        assert pop[:n, w.TAG].sum() in (0, n)
        won += n > 0 and pop[0, w.TAG] == 1
    assert 0.21 < won / 3_000 < 0.29                         # 10 of 40 marked; binomial se 0.008
