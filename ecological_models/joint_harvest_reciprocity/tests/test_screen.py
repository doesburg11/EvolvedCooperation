import numpy as np
import pytest

from ecological_models.joint_harvest_partner_choice.scope_conditional import meet
from ecological_models.joint_harvest_reciprocity import screen as s

PAY = s.pair_payoffs(2, 1.0, 0.3)


def test_settings_all_tempt_and_count():
    x = s.settings()
    assert len(x) == 69 and len(s.ecologies()) == 414
    for k, h, c in x:
        p = s.pair_payoffs(k, h, s.COST[c])
        e = s.best_effort(p)
        assert p[0, e] >= 1.05 * p[e, e] > 0 and p[e, 0] < p[e, e]


@pytest.mark.parametrize("stay,error", [(0.5, 0.0), (0.8, 0.1), (0.95, 0.02)])
def test_pair_agrees_with_the_scoping_code(stay, error):
    e = s.best_effort(PAY)
    me = np.array([e, e, 1, 1, 1])
    for i, rule in ((0, (0, 0, 0)), (e, (0, 1, 1)), (e, (1, 0, 0)), (e - 2, (1, 1, 1)), (e, (1, 1, 0))):
        t = np.array([i, 1, rule[0], rule[1], 3 * rule[2]])
        want, work = meet(PAY, i, rule, e, (1.0, 1.0, 1 / 3), stay, error)
        got, p = s.pair(t, me, PAY, stay, error, s.FORGIVE)
        assert got == pytest.approx(want, abs=1e-12) and p * s.LEVEL[i] == pytest.approx(work, abs=1e-12)


def test_pair_agrees_with_play():
    """Round by round at random, two types that differ in every trait."""
    a, b, stay, error = np.array([8, 5, 1, 0, 2]), np.array([6, 7, 0, 1, 1]), 0.8, 0.1
    r = np.random.default_rng(1)
    tot = rounds = 0.0
    for _ in range(60_000):
        pa, pb = a[2], b[2]
        while True:
            wa, wb = a[0] * (r.random() < pa * (1 - error)), b[0] * (r.random() < pb * (1 - error))
            tot, rounds = tot + PAY[wa, wb], rounds + 1
            if r.random() > stay:
                break
            pa, pb = s.response(a, wb, s.FORGIVE), s.response(b, wa, s.FORGIVE)
    assert s.pair(a, b, PAY, stay, error, s.FORGIVE)[0] == pytest.approx(tot / rounds, abs=0.003)


def test_memory_and_shuffle_agree_when_nobody_responds():
    types = np.array([[8, 0, 1, 1, 0], [0, 0, 1, 1, 0], [4, 0, 1, 1, 0]])
    counts = np.array([100, 60, 40])
    x = s.with_memory(types, counts, PAY, 0.8, 0.1, s.FORGIVE)
    y = s.shuffled(types, counts, PAY, 0.8, 0.1, s.FORGIVE)
    assert np.allclose(x[0], y[0], atol=1e-5) and np.allclose(x[1], y[1], atol=1e-4)


def test_shuffling_removes_only_the_targeting():
    """A lone idler among conditional workers: punished with memory, not when memory is shuffled."""
    e = s.best_effort(PAY)
    types, counts = np.array([[e, e, 1, 1, 0], [0, e, 0, 0, 0]]), np.array([199, 1])
    m, _ = s.with_memory(types, counts, PAY, 0.8, 0.0, s.FORGIVE)
    c, _ = s.shuffled(types, counts, PAY, 0.8, 0.0, s.FORGIVE)
    assert m[1] < m[0] and c[1] > c[0]


def test_evolve_without_mutation_or_selection_differences_keeps_types():
    e = s.best_effort(PAY)
    pop = np.tile(np.array([e, e, 1, 1, 1]), (50, 1))
    o = s.evolve(pop, PAY, 0.8, 0.0, 0.0, True, True, 100, 0.75 * e, 25, 0.75, 1.05, 1, s.TRAITS, s.FORGIVE, 0.0, s.FLOOR)
    assert np.array_equal(o[0], pop) and o[1] == pytest.approx(e) and o[2] == 1 and o[7] == 1 and o[8] == pytest.approx(e)


def test_dilemma_check_needs_the_least_income():
    """Workers who earn 0.005 to 0.02: idling tempts, but too little is at stake."""
    pay = s.pair_payoffs(2, 1.0, 0.39)
    assert 0.005 < pay[10, 10] < s.MIN_INCOME and pay[0, 10] > 1.05 * pay[10, 10]
    pop = np.tile(np.array([10, 10, 1, 1, 0]), (50, 1))
    o = s.evolve(pop, pay, 0.8, 0.0, 0.0, True, True, 100, 5.0, 25, 0.75, 1.05, 1, s.TRAITS, s.FORGIVE, 0.0, s.FLOOR)
    assert o[7] == 0


def test_mutation_stays_in_range_and_reaches_all_traits():
    pop = np.tile(np.array([0, 10, 0, 1, 3]), (200, 1))
    for any_level in (True, False):
        o = s.evolve(pop, np.zeros((11, 11)), 0.5, 0.0, 1.0, any_level, True, 200, 1.0, 5, 0.75, 1.05, 1, s.TRAITS, s.FORGIVE, 0.5,
                     s.FLOOR)[0]
        assert o.min() >= 0 and (o < s.TRAITS).all() and all(len(set(o[:, q])) > 1 for q in range(5))


def test_slackers_lose_against_conditional_but_not_against_unconditional_workers():
    pay = s.pair_payoffs(2, 1.0, 0.25)
    e = s.best_effort(pay)
    for demand, forgive, expect in ((e, 0, True), (0, 3, False)):
        types, counts = np.array([[e, demand, 1, 1, forgive]]), np.array([200])
        income, effort = s.with_memory(types, counts, pay, 0.8, 0.02, s.FORGIVE)
        tried, gain = s.slackers_lose(types, counts, income, effort, pay, 0.8, 0.02, s.FORGIVE, s.TRAITS, 0.75)
        assert tried > 100 and (gain == 0) == expect


def fake(bad=lambda eco, v, b: False, rare=True, start=0.2):
    good = {"effort": 0.9, "steady": 1.0, "lose": 1.0, "tempts": 1.0, "forgive": 0.3}
    low = {"effort": 0.2, "steady": 0.0, "lose": 0.0, "tempts": 1.0, "forgive": 0.3}
    return [{"eco": list(eco), "v": v, "b": b, "memory": low if bad(eco, v, b) else good, "shuffled": low,
             "rare": good if rare else low, "start": start} for eco in s.ecologies() for v in range(len(s.VARIANTS)) for b in range(s.SEEDS)]


def test_judge():
    v, _ = s.judge(fake())
    assert v["good"] == 414 and v["robust"] < 414 and v["outcome"] == "PASSED" and v["level1_on_paper"]
    assert not s.judge(fake(start=0.9))[0]["level1_on_paper"]
    v, _ = s.judge(fake(rare=False))
    assert v["outcome"] == "PASSED" and not v["level1_on_paper"]
    v, _ = s.judge(fake(lambda eco, v, b: v == 2 and b < 3))  # one variant, 7 of 10 seeds
    assert v["good"] == 0 and v["outcome"] == "NOT PASSED"
    for broken in (fake()[:-1], [*fake()[:-1], fake()[0]]):
        with pytest.raises(ValueError):
            s.judge(broken)
