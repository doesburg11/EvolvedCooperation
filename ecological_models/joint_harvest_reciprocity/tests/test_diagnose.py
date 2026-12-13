import numpy as np
import pytest

from ecological_models.joint_harvest_reciprocity import diagnose as d
from ecological_models.joint_harvest_reciprocity import screen as s


def test_settings():
    assert sum(map(d.holds_at_start, s.ecologies())) == 241


@pytest.mark.parametrize("any_level", [True, False])
def test_free_arm_is_the_screens_memory_run(any_level):
    pay = s.pair_payoffs(2, 1.0, 0.25)
    e = s.best_effort(pay)
    pop = np.tile(d.resident(e), (s.N, 1))
    a = s.evolve(pop, pay, 0.8, 0.02, 0.0, any_level, True, 400, 0.75 * e, 25, 0.75, 1.05, 7, s.TRAITS, s.FORGIVE, 0.05, s.FLOOR)
    b = d.evolve(pop, pay, 0.8, 0.02, any_level, np.zeros(5, np.bool_), 400, 0.75 * e, 50, 7, s.TRAITS, s.FORGIVE, 0.05, s.FLOOR)
    assert np.array_equal(a[0], b[0]) and a[1] == pytest.approx(b[6]) and a[2] == pytest.approx(b[1])


def test_frozen_traits_stay_and_others_move():
    pay = s.pair_payoffs(2, 1.0, 0.25)
    pop = np.tile(d.resident(8), (s.N, 1))
    for frozen in d.ARMS.values():
        mask = np.zeros(5, np.bool_)
        mask[list(frozen)] = True
        o = d.evolve(pop, pay, 0.8, 0.02, True, mask, 200, 6.0, 50, 3, s.TRAITS, s.FORGIVE, 0.5, s.FLOOR)[0]
        for q in range(5):
            assert (len(set(o[:, q])) == 1) == bool(mask[q])


def fake(held):
    return [{"eco": list(e), "kernel": k, "arm": a, "b": b, "steady": float(held[a]), "fall": 10, "loose": 5, "demand": 1, "forgive": 0.5}
            for e in s.ecologies()[:30] for k in d.KERNELS for a in d.ARMS for b in range(2)]


@pytest.mark.parametrize("held,reading", [((0, 1, 0, 1), "demand"), ((0, 0, 1, 1), "forgiveness"), ((0, 1, 1, 1), "either"),
                                          ((0, 0, 0, 1), "only both"), ((0, 0, 0, 0), "bar not met")])
def test_reading(held, reading):
    x = d.summary(fake(dict(zip(d.ARMS, held, strict=True))), 200)
    assert x["reading"] == reading and x["free_arm"]["loosened_first"] == x["free_arm"]["collapsed"] == 120


def test_help_needs_50_points():
    x = fake({"free": 0, "demand": 1, "forgiveness": 0, "both": 1})
    for r in x:
        if r["arm"] == "demand" and r["b"] == 0:
            r["steady"] = 0.0
    assert d.summary(x, 200)["reading"] == "demand"  # exactly 50 points
    for r in x:
        if r["arm"] == "demand" and r["eco"] == x[0]["eco"]:
            r["steady"] = 0.0
    assert d.summary(x, 200)["reading"] == "only both"


def test_event_timing():
    """Idlers from the start: collapse at generation 0, so nothing can be read 50 generations before it."""
    pay = s.pair_payoffs(2, 1.0, 0.25)
    pop = np.tile(np.array([0, 0, 1, 1, 1]), (s.N, 1))
    o = d.evolve(pop, pay, 0.8, 0.02, True, np.zeros(5, np.bool_), 100, 6.0, 50, 1, s.TRAITS, s.FORGIVE, 0.0, s.FLOOR)
    assert o[2] == 0 and o[3] == -1 and np.isnan(o[4]) and o[1] == 0
    pop = np.tile(d.resident(8), (s.N, 1))
    pop[80:, 1] = 0  # a loosened majority that still works
    o = d.evolve(pop, pay, 0.8, 0.02, True, np.zeros(5, np.bool_), 2, 6.0, 50, 1, s.TRAITS, s.FORGIVE, 0.0, s.FLOOR)
    assert o[2] == -1 and o[3] == 0
