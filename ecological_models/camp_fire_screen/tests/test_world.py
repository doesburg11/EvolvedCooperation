"""Checks of the camp fire world: energy books, the controls, mutation and the relatedness measure."""

import numpy as np
import pytest

from ecological_models.camp_fire_screen import world as w


def run(k=0.0, fire=w.OWN, birth=w.OWN, start=0.0, evolve=False, steps=6000, seed=1, places=w.PLACES, follow=True):
    return dict(zip(w.FIELDS, np.nanmean(w.simulate(seed, k, 3, places, fire, birth, start, False, evolve, follow, steps, 1000)[2:], axis=0)))


def test_same_seed_same_run():
    a, b = (w.simulate(5, w.G0, 3, w.PLACES, 0, 0, 0.5, False, True, True, 3000, 1000) for _ in range(2))
    assert np.array_equal(a, b)


def test_without_mutation_traits_stay():
    m = run(start=0.4)
    assert m["fuel"] == pytest.approx(0.4) and m["move"] == 0


def test_net_cost_is_k_minus_own_saving_below_the_ceiling():
    m = run(k=2 * w.G0)
    assert m["below_ceiling"] == 1 and m["c"] == pytest.approx(w.G0)
    assert m["b"] == pytest.approx(w.G0 * m["camp_mates"])


def test_warmth_feeds_more_predators_and_never_passes_the_ceiling():
    cold, warm = run(), run(start=1.0)
    assert warm["predators"] > 1.15 * cold["predators"]
    assert cold["warmth"] == 0 and 0.9 < warm["warmth"] <= 1


def test_random_birth_removes_relatedness_of_camp_mates():
    near, far = run(steps=12000), run(steps=12000, birth=w.RANDOM_CAMP)
    assert near["r"] > 0.2 and abs(far["r"]) < 0.03


def test_random_fire_still_warms_and_keeps_relatedness():
    m = run(start=1.0, fire=w.RANDOM_CAMP, steps=12000)
    assert m["warmth"] > 0.8 and m["r"] > 0.1


def test_relatedness_by_hand():
    out = np.zeros(len(w.FIELDS))
    camp, anc = np.array([0, 0, 1, 1]), np.array([7, 7, 8, 9])
    w._measure(4, camp, np.array([1.0, 1.0, 0.0, 0.0]), np.zeros(4), anc, np.zeros(w.CAMPS), 0.01, 3, out)
    p = 2 / 12                                    # 1 of 6 pairs shares an ancestor
    assert out[4] == 1 and out[5] == pytest.approx((0.5 - p) / (1 - p))
    assert out[13] == pytest.approx(1)            # a helper's one camp-mate helps, a non-helper's does not
    assert out[10] == pytest.approx(w.G0 * (0.5 - p) / (1 - p))


def test_overlap_of_hunting_grounds():
    assert w._overlap(0, 0, 3) == 1 and w._overlap(0, 6 * w.SIDE, 3) == pytest.approx(1 / 7)
    assert w._overlap(0, 11, 3) == pytest.approx(6 / 7)   # the world wraps round


def test_camps_never_hold_more_than_their_places():
    m = run(start=1.0, evolve=True, places=9)
    assert m["camp_mates"] <= 8 and m["predators"] <= 9 * w.CAMPS


def test_screen_judge_finds_the_widest_run_of_passing_costs():
    from ecological_models.camp_fire_screen.screen import COSTS, widest
    assert COSTS[4] / COSTS[0] == pytest.approx(1.5)
    assert widest([False, True, True, True, True, True, False, True, False, False]) == pytest.approx(1.5)
    assert widest([True, True, False, True, True, True, True, False, False, False]) == pytest.approx(1.5 ** 0.75)
    assert widest([False] * 10) == 0


def test_without_following_nobody_follows():
    m = run(start=0.5, evolve=True, follow=False)
    assert m["move"] == 0 and m["fuel"] != 0.5
