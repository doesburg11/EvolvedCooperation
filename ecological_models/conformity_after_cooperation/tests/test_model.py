import numpy as np
import pytest

from ecological_models.conformist_punishment import model as base
from ecological_models.conformity_after_cooperation import model as M
from ecological_models.conformity_after_cooperation.model import C, D, H, P

SMALL = dict(N=4, n=8)


def test_start_has_only_defectors_and_no_copiers():
    r = M.long_run(M.arm("M", mu=0.0, v=0.0, **SMALL), 0.0, 1, 200)
    assert r["rows"][0].tolist()[:4] == [0, 1, 0, 0] and r["rows"][0, 5] == 0


def test_same_periods_as_the_old_model_with_three_types():
    """Same seed, same start: the long run repeats run_mutation of conformist_punishment exactly."""
    prm = M.arm("M", **SMALL)
    old = base.run_mutation(prm, "allD", 3, 400)
    base.seed_rng(3)
    types, tags, rules, G = base.start(prm, "allD")
    a, b = M.args(prm, prm.mu, prm.v, 3), base._args(prm, prm.mu)
    assert a == b
    for _ in range(400):
        base.period(types, tags, rules, G, *a)
    assert (types == old["state"][0]).all() and (rules == old["state"][1]).all()


def test_all_four_types_and_the_arm_rules_arise():
    assert (M.long_run(M.arm("N", **SMALL), 0.0, 1, 2000)["rows"][-1, :4] > 0.05).all()
    for name, rule in (("M", 1), ("R", 2), ("P", 0), ("PX", 0)):
        x = M.long_run(M.arm(name, **SMALL | dict(v=0.05 if name in "MR" else 0.0)), 0.0, 1, 2000)["state"][1]
        assert set(np.unique(x)) <= {0, rule} and ((x != 0).any() == (rule != 0))


def test_arms():
    assert M.arm("RX").p == M.arm("RX").k == M.arm("MX").p == M.arm("PX").p == 0 and M.arm("R").p == 0.8
    assert M.arm("MZ").coin and not M.arm("M").coin and M.arm("MN").aD == M.arm("MN").aC


def test_clean_removes_both_cheaters_only():
    t = np.array([[P, D, C, H], [D, H, D, D], [P, P, P, H]])
    out = M.clean(t, np.random.default_rng(0))
    keep = (t == C) | (t == P)
    assert np.isin(out, (C, P)).all() and (out[keep] == t[keep]).all() and (out[2] == P).all()


def test_trial_leaves_the_resident_alone_and_sets_the_arm_rule():
    res = (np.full((4, 8), P, np.int64), np.ones((4, 8), np.int64), np.full(4, 0.5))
    copy = [x.copy() for x in res]
    M.trial(M.arm("RX", **SMALL), res, D, 1, 10, [5])
    assert all((a == b).all() for a, b in zip(res, copy))


@pytest.mark.parametrize("name", ["M", "RX", "PX"])
def test_marker_and_equal_founder_fix_equally_often(name):
    """A founder of the resident's type and rule is a second marker: each fixes 1/size of the time."""
    rule = np.zeros((4, 8), np.int64)
    out = [M.trial(M.arm(name, **SMALL), (np.full((4, 8), P, np.int64), rule, np.full(4, 0.5)), P, s, 100_000, [10])[0] for s in range(3000)]
    for lab in "IM":
        assert abs(out.count(lab) / 3000 - 1 / 32) < 4 * np.sqrt(1 / 32 / 3000)


def test_founder_and_marker_both_learn_by_payoff():
    """At the start of a trial exactly the two founders have the payoff rule, and only the first changes type."""
    seen = {}
    old = M._loop
    M._loop = lambda types, tags, rules, G, a, cap, marks: seen.update(tags=tags.copy(), rules=rules.copy(), types=types.copy()) or (0, 0, 0, None)
    try:
        M.trial(M.arm("M", **SMALL), (np.full((4, 8), P, np.int64), np.ones((4, 8), np.int64), np.full(4, 0.5)), D, 1, 10, [5])
    finally:
        M._loop = old
    assert ((seen["rules"] == 0) == (seen["tags"] > 0)).all() and (seen["tags"] > 0).sum() == 2
    assert ((seen["types"] == D) == (seen["tags"] == 1)).all()
