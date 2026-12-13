"""Mechanics of the food-calls model (rules R1-R10 of PREREG.md). Development seeds only (>= 900,000,000)."""
import math

import numpy as np
import pytest

from ecological_models.food_calls.model import (
    Params,
    _forage,
    _heard_direction,
    _wrap,
    evolve,
    forage,
    mean_food,
    mutate,
    newborn_places,
    pick_parents,
    probe_gain,
    trial,
    uptake_by_type,
)

DEV = 900_000_000


def run(q, x, y, patches, seed=DEV, steps=1, life_steps=1000, radius=0.05, turn_sd=0.0, hear=0.15, max_heard=32,
        cost=0.1, directed=True):
    return _forage(np.array(q, dtype=float), np.array(x, dtype=float), np.array(y, dtype=float),
                   np.array(patches, dtype=float), seed, radius, life_steps, steps, 1.0, 0.01, turn_sd, hear,
                   max_heard, cost, directed)


def test_wrap_and_params():
    assert _wrap(0.6) == pytest.approx(-0.4)
    assert _wrap(-0.6) == pytest.approx(0.4)
    assert _wrap(0.2) == 0.2
    p = Params()
    assert (p.n, p.steps, p.life_steps) == (512, 1600, 100)
    assert p.hear_range == pytest.approx(0.15)
    assert p.patch_share == pytest.approx(math.pi * 0.05**2)
    assert Params(patch_life=16.0).life_steps == 1600
    assert Params(radius=0.3).hear_range == pytest.approx(0.9)


def test_heard_direction_range_and_wrap():
    cx = np.array([0.2, 0.9, 0.1])
    cy = np.array([0.1, 0.1, 0.1])
    heard, sx, sy = _heard_direction(0.1, 0.1, cx, cy, 2, 0.15**2)
    assert heard and (sx, sy) == pytest.approx((1.0, 0.0))  # 0.9 is 0.2 away across the edge: out of range
    heard, sx, sy = _heard_direction(0.1, 0.1, cx, cy, 2, 0.25**2)
    assert heard and (sx, sy) == pytest.approx((0.0, 0.0))  # both heard, opposite sides
    heard, sx, sy = _heard_direction(0.5, 0.5, cx, cy, 2, 0.15**2)
    assert not heard
    heard, _, _ = _heard_direction(0.1, 0.1, cx[2:], cy[2:], 1, 0.15**2)
    assert not heard  # a caller at the same spot gives no direction


def test_listener_outside_heads_for_caller():
    # caller at the patch centre, listener 0.1 to its left (outside the patch, within 3R)
    _, in_time, call_time, x, y = run([1.0, 0.0], [0.5, 0.4], [0.5, 0.5], [[0.5, 0.5]])
    assert call_time[0] == pytest.approx(0.01) and in_time[1] == 0.0
    assert (x[1], y[1]) == pytest.approx((0.41, 0.5))


def test_no_response_out_of_range_or_to_a_silent_forager():
    for q0, lx in ((1.0, 0.3), (0.0, 0.4)):  # out of range (0.2 > 0.15); never-caller in the patch
        hits = 0
        for s in range(20):
            _, _, _, x, y = run([q0, 0.0], [0.5, lx], [0.5, 0.5], [[0.5, 0.5]], seed=DEV + s)
            hits += abs(x[1] - (lx + 0.01)) < 1e-9 and abs(y[1] - 0.5) < 1e-9
        assert hits == 0  # headings stay random


def test_foragers_inside_the_patch_ignore_calls():
    for s in range(20):
        _, _, _, x, _ = run([1.0, 1.0], [0.48, 0.52], [0.5, 0.5], [[0.5, 0.5]], seed=DEV + s)
        assert abs((x[1] - x[0]) - 0.02) > 1e-9  # they did not step toward each other


def test_control_heads_for_a_fixed_random_place():
    pos = []
    for steps in (1, 2, 3):
        _, _, _, x, y = run([1.0, 0.0], [0.5, 0.4], [0.5, 0.5], [[0.5, 0.5]], steps=steps, directed=False,
                            radius=0.02, hear=0.3)
        pos.append((x[1], y[1]))
    d1 = (pos[1][0] - pos[0][0], pos[1][1] - pos[0][1])
    d2 = (pos[2][0] - pos[1][0], pos[2][1] - pos[1][1])
    assert math.hypot(*d1) == pytest.approx(0.01)
    assert d1 == pytest.approx(d2, abs=1e-9)  # a straight line: same target while it keeps hearing
    toward = [run([1.0, 0.0], [0.5, 0.4], [0.5, 0.5], [[0.5, 0.5]], seed=DEV + s, directed=False)[3][1]
              for s in range(20)]
    assert sum(abs(v - 0.41) < 1e-6 for v in toward) == 0  # not toward the caller


def test_cost_and_times():
    food, in_time, call_time, _, _ = run([1.0, 0.0], [0.5, 0.5], [0.5, 0.5], [[0.5, 0.5]], steps=3)
    assert in_time == pytest.approx([0.03, 0.03])
    assert call_time == pytest.approx([0.03, 0.0])
    assert food == pytest.approx([0.03 * 0.9, 0.03])


def test_call_decision_once_per_visit():
    called = 0
    for s in range(400):
        _, in_time, call_time, _, _ = run([0.5], [0.5], [0.5], [[0.5, 0.5]], seed=DEV + s, steps=3)
        assert call_time[0] in (pytest.approx(0.0), pytest.approx(in_time[0]))  # all of the visit or none
        called += call_time[0] > 0
    assert 160 <= called <= 240


def test_patch_jump_ends_the_visit():
    _, in_time, call_time, _, _ = run([1.0], [0.5], [0.5], [[0.5, 0.5], [0.1, 0.1]], steps=2, life_steps=1)
    assert in_time[0] == pytest.approx(0.01) and call_time[0] == pytest.approx(0.01)


def test_many_callers_are_capped_but_still_heard():
    n = 60
    xs = [0.5 + 0.01 * math.cos(i) for i in range(n)] + [0.4]
    ys = [0.5 + 0.01 * math.sin(i) for i in range(n)] + [0.5]
    _, _, call_time, x, y = run([1.0] * n + [0.0], xs, ys, [[0.5, 0.5]], max_heard=32)
    assert (call_time[:n] > 0).all()
    assert x[n] > 0.409 and abs(y[n] - 0.5) < 0.002  # the listener heads for the middle of the callers


def test_inputs_unchanged_and_deterministic():
    p = Params(n=32, gen_time=0.5)
    rng = np.random.default_rng(DEV)
    q, x, y = rng.random(32), rng.random(32), rng.random(32)
    x0, y0, q0 = x.copy(), y.copy(), q.copy()
    a = forage(p, q, x, y, DEV + 1)
    b = forage(p, q, x, y, DEV + 1)
    c = forage(p, q, x, y, DEV + 2)
    assert (x == x0).all() and (y == y0).all() and (q == q0).all()
    assert all((u == v).all() for u, v in zip(a, b))
    assert not (a[3] == c[3]).all()


def test_no_calls_gives_the_patch_share_of_the_area():
    # a forager that ignores everybody spends the patch's share of the area in it (paper: asocial baseline)
    p = Params(radius=0.1, patch_life=2.0)
    got = mean_food(p, np.zeros(p.n), 4, DEV + 5)
    assert got == pytest.approx(p.patch_share, rel=0.15)


def test_pick_parents():
    rng = np.random.default_rng(DEV)
    food = np.array([0.0, 1.0, 3.0])
    got = np.concatenate([pick_parents(rng, food) for _ in range(2000)])
    counts = np.bincount(got, minlength=3)
    assert counts[0] == 0 and 2.7 < counts[2] / counts[1] < 3.3
    flat = np.concatenate([pick_parents(rng, np.zeros(3)) for _ in range(2000)])
    assert (np.bincount(flat, minlength=3) > 1700).all()


def test_mutation_kernel():
    rng = np.random.default_rng(DEV)
    q = np.full(4000, 0.5)
    assert mutate(rng, q, Params(mu=0.0)) is q
    small = mutate(rng, q, Params(mu=1.0, mut_small_share=1.0))
    assert small is not q and (q == 0.5).all()
    assert 0.03 < np.abs(small - 0.5).mean() < 0.05 and small.min() >= 0 and small.max() <= 1
    jump = mutate(rng, q, Params(mu=1.0, mut_small_share=0.0))
    assert set(np.unique(jump)) == {0.0, 0.5, 1.0}
    assert (np.bincount((jump * 2).astype(int)) > 1200).all()
    part = mutate(rng, np.full(100_000, 1.0), Params(mu=0.002))
    assert 120 < (part != 1.0).sum() < 280  # about 0.002 of births change (steps above 1 are kept at 1)
    assert mutate(rng, np.ones(1000), Params(mu=1.0, mut_small_share=1.0)).max() <= 1.0


def test_newborn_places():
    rng = np.random.default_rng(DEV)
    ex, ey = np.array([0.1, 0.2, 0.3]), np.array([0.4, 0.5, 0.6])
    parents = np.array([2, 2, 0])
    x, y = newborn_places(rng, Params(n=3, newborn_at_parent=True), ex, ey, parents)
    assert (x == [0.3, 0.3, 0.1]).all() and (y == [0.6, 0.6, 0.4]).all()
    x, y = newborn_places(rng, Params(n=3), ex, ey, parents)
    assert not np.isin(x, ex).any()


def test_evolve_records_and_marks():
    p = Params(n=24, gen_time=0.5, mu=0.5)
    q0 = np.linspace(0, 1, 24)
    r = evolve(p, q0, 5, DEV + 7)
    assert r["generations"] == 5 and len(r["mean_q"]) == 5
    assert r["mean_q"][0] == pytest.approx(0.5) and r["sum_q"][0] == pytest.approx(12.0)
    assert r["low"][0] == pytest.approx(0.5)
    assert r["final_q"].shape == (24,) and r["final_q"].min() >= 0 and r["final_q"].max() <= 1
    assert r["final_x"].shape == (24,) and r["final_y"].shape == (24,)
    r2 = evolve(p, q0, 5, DEV + 7)
    assert (r["final_q"] == r2["final_q"]).all()
    for at_parent in (False, True):
        pp = Params(n=24, gen_time=0.5, newborn_at_parent=at_parent)
        mark = np.zeros(24, dtype=bool)
        mark[0] = True
        t = evolve(pp, np.ones(24), 400, DEV + 8, mark0=mark, stop_when_resolved=True)
        assert t["final_marked"] in (0, 24) and t["generations"] < 400
        assert t["marked"][0] == 1


def test_trial_outcomes():
    p = Params(n=16, gen_time=0.5)
    seen = set()
    for s in range(60):
        r = trial(p, 1.0, 0.0, 300, DEV + 100 + s)
        seen.add(r["outcome"])
        assert (r["outcome"] == "lost") == (r["final_marked"] == 0)
        assert (r["outcome"] == "fixed") == (r["final_marked"] == 16)
    assert {"lost", "fixed"} <= seen
    assert trial(p, 1.0, 1.0, 1, DEV + 1)["outcome"] in ("lost", "present")
    with pytest.raises(AssertionError):
        trial(Params(n=16, mu=0.1), 1.0, 0.0, 5, DEV)


def test_measurement_helpers_run():
    p = Params(n=32, gen_time=1.0)
    u = uptake_by_type(p, 8, DEV + 20)
    assert 0.0 <= u["u_callers"] <= 1.0 and 0.0 <= u["u_never"] <= 1.0
    assert 0.0 <= mean_food(p, np.ones(32), 2, DEV + 22) <= 1.0
    with pytest.raises(AssertionError):
        mean_food(p, np.ones(31), 1, DEV)


def test_mean_food_is_after_the_cost():
    p0 = Params(n=32, gen_time=1.0, radius=0.2, cost=0.0)
    p1 = Params(n=32, gen_time=1.0, radius=0.2, cost=0.5)
    # same seed, same moves: all call on every visit, so food is half the time in the patch
    assert mean_food(p1, np.ones(32), 2, DEV + 23) == pytest.approx(0.5 * mean_food(p0, np.ones(32), 2, DEV + 23))
    assert mean_food(p1, np.zeros(32), 2, DEV + 23) == pytest.approx(mean_food(p0, np.zeros(32), 2, DEV + 23))


def test_probe_gain():
    p = Params(n=32, gen_time=1.0, radius=0.2)
    g = probe_gain(p, np.full(32, 0.3), 5, DEV + 21)
    assert g["used"] + g["skipped"] == 5 and g["used"] > 0
    assert g["w0"] > 0 and g["w1"] > 0 and g["g"] == pytest.approx((g["w0"] - g["w1"]) / g["w1"])
    # nobody can reach food: every generation is skipped and g is undefined
    far = Params(n=8, gen_time=0.05, radius=0.01)
    x0, y0 = np.full(8, 0.5), np.full(8, 0.5)
    empty = probe_gain(far, np.zeros(8), 3, DEV + 24, x0=x0, y0=y0)
    assert empty["skipped"] + empty["used"] == 3
    if empty["used"] == 0:
        assert math.isnan(empty["g"])
    # fixed places are used as given and left unchanged
    rng = np.random.default_rng(DEV + 25)
    x0, y0 = rng.random(32), rng.random(32)
    keep = x0.copy()
    a = probe_gain(p, np.full(32, 0.3), 3, DEV + 26, x0=x0, y0=y0)
    b = probe_gain(p, np.full(32, 0.3), 3, DEV + 26, x0=x0, y0=y0)
    c = probe_gain(p, np.full(32, 0.3), 3, DEV + 26)
    assert (x0 == keep).all() and a == b and a != c
    with pytest.raises(AssertionError):
        probe_gain(p, np.zeros(32), 1, DEV, x0=x0)


def test_probe_gain_uses_food_relative_to_the_generation(monkeypatch):
    import ecological_models.food_calls.model as m

    calls = {"n": 0}

    def fake(p, q, x, y, seed):
        calls["n"] += 1
        if calls["n"] == 2:  # a generation in which nobody eats is skipped
            food = np.zeros(p.n)
        else:  # probes with q = 0 eat 3, with q = 1 eat 1, residents (q = 0.3) eat 2 times a scale
            scale = 10.0 if calls["n"] == 1 else 1.0
            food = np.where(q == 0.0, 3.0, np.where(q == 1.0, 1.0, 2.0)) * scale
        return food, food, food, x, y

    monkeypatch.setattr(m, "forage", fake)
    p = Params(n=32)
    g = m.probe_gain(p, np.full(32, 0.3), 3, DEV + 40)
    mean = (4 * 3.0 + 4 * 1.0 + 24 * 2.0) / 32
    assert (g["used"], g["skipped"]) == (2, 1)
    assert g["w0"] == pytest.approx(3.0 / mean) and g["w1"] == pytest.approx(1.0 / mean)  # the scale drops out
    assert g["g"] == pytest.approx(2.0)


def test_trial_takes_whole_numbers_as_rates():
    # a resident rate given as 1 must not cut a mutant rate of 0.5 down to 0
    p = Params(n=16, gen_time=0.2)
    seen = []
    import ecological_models.food_calls.model as m
    real = m.evolve

    def spy(p_, q0, *a, **k):
        seen.append(q0.copy())
        return real(p_, q0, *a, **k)

    m.evolve = spy
    try:
        m.trial(p, 1, 0.5, 2, DEV + 30)
    finally:
        m.evolve = real
    assert seen[0].dtype == np.float64 and seen[0][0] == 0.5 and (seen[0][1:] == 1.0).all()
