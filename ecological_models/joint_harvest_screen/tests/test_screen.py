"""Payoffs by hand, Hamilton's rule in the linear case, brute force, and the pass rule."""
import itertools

import numpy as np
import pytest

from ecological_models.joint_harvest_screen import screen as s


def ix(x):
    return int(np.flatnonzero(np.isclose(s.EFFORT, x))[0])


def test_payoffs_by_hand():
    own, group = s.payoffs(4, 1.5, 0.1, 3, 0.0, 0.05)
    food = 2**4 / (2**4 + 1.5**4)  # one idler, two full workers
    assert np.isclose(own[0, ix(0), ix(1)], food / 3) and np.isclose(group[0, ix(0), ix(1)], (food - 0.2) / 3)
    assert np.isclose(own[0, s.LONER, ix(1)], 0.05)
    assert np.isclose(group[0, s.LONER, ix(1)], (0.05 + food - 0.2) / 3)
    assert np.isclose(group[2, s.LONER, ix(1)], 0.05)
    own, _ = s.payoffs(4, 1.5, 0.1, 3, 0.5, 0.0)
    assert np.isclose(own[0, ix(0), ix(1)], food / 6)  # half the food goes by effort
    assert np.isclose(own[1, ix(0), ix(0)], 0.0)  # nobody works


@pytest.mark.parametrize("r,local", [(0.0, 0.0), (0.2, 0.0), (0.3, 0.5)])
def test_advantage_equals_enumeration(r, local):
    n, c, tie = 4, 0.1, 0.25
    own, group = s.payoffs(4, 1.5, c, n, tie, 0.05)
    adv = s.advantage(own, group, r, local)
    u, e = 0.3, 0.8

    def pay(x):
        x = np.array(x)
        return s.harvest(x.sum(), 4, 1.5) * ((1 - tie) / n + tie * x / x.sum()) - c * x
    tot = 0.0
    for kin in itertools.product([0, 1], repeat=n - 1):
        p = np.prod([r if q else 1 - r for q in kin])
        x = pay([u] + [u if q else e for q in kin])
        tot += p * (x[0] - local * x.mean())
    assert np.isclose(adv[ix(u), ix(e)], tot - (1 - local) * pay([e] * n)[0])


def test_linear_case_is_hamiltons_rule():
    """Harvest linear in effort: full work resists idlers exactly when (b / n)(1 + (n - 1) r) > c."""
    n, b = 4, 1 / 3  # harvest(E) = E / 3
    for c, r in itertools.product((0.06, 0.1, 0.15, 0.25), (0.0, 0.1, 0.3)):
        own, group = s.payoffs(0, 3.0, c, n, 0.0, 0.0)
        assert (s.advantage(own, group, r, 0.0)[ix(0), ix(1)] < 0) == (b / n * (1 + (n - 1) * r) > c)


def test_only_local_competition_favours_slackers():
    """Competing with the own group only, an idler among unrelated workers always gains."""
    own, group = s.payoffs(4, 1.5, 0.1, 4, 0.0, 0.0)
    assert s.advantage(own, group, 0.0, 1.0)[ix(0), ix(1)] > 0


def test_assess_dilemma_and_no_dilemma():
    # two people, both needed, cheap work: slacking does not pay, so cooperation is the easy case
    eco = (8, 1.5, 0.02, 2, 0.0, 0.0)
    a = s.assess(*s.payoffs(*eco), 0.0, 0.0, eco)
    assert a and a["effort"] >= 0.9 and not s.good(a)
    for eco in s.ECOLOGIES[::37]:
        own, group = s.payoffs(*eco)
        a = s.assess(own, group, 0.0, 0.0, eco)
        assert a is None or not a["dilemma"]  # without kin or local competition nothing that tempts is resisted
        a = s.assess(own, group, 0.3, 0.0, eco)
        if a:
            e = ix(a["effort"])
            assert (np.delete(s.advantage(own, group, 0.3, 0.0)[:, e], e) < 0).all()


def _rows(hit, l1=False):
    g = {"effort": 0.5, "strong": True, "dilemma": True, "cheats_win_without_kin": True, "invades_idlers": l1,
         "invades_loners": True, "costly_among_idlers": True, "costly_among_loners": False}
    return [{"eco": list(q), "cells": {f"{r}_{a}": (g if hit(q, r) else None) for r in s.R for a in s.LOCAL}}
            for q in s.ECOLOGIES]


def test_judge_needs_neighbours():
    v = s.judge(_rows(lambda q, r: True, True))
    assert v["passed"] and v["robust"] == v["robust_rare_invades_at_cost"] == 810
    v = s.judge(_rows(lambda q, r: q[2] == 0.1))  # one cost only: no robust setting
    assert v["good_at_judged"] == 270 and v["robust"] == 0 and not v["passed"]
    assert s.judge(_rows(lambda q, r: r == 0.2))["robust"] == 0
    assert s.judge(_rows(lambda q, r: q[2] <= 0.05))["robust"] == 0  # the edge of the grid is never robust
    assert s.judge(_rows(lambda q, r: q[2] <= 0.1))["robust"] == 270


@pytest.mark.parametrize("count,passed", [(67, False), (68, True)])
def test_pass_boundary(count, passed):
    base = [q for q in s.ECOLOGIES if q[2] == 0.1][:count]
    keep = {(q[0], q[1], *q[3:]) for q in base}
    v = s.judge(_rows(lambda q, r: 0.05 <= q[2] <= 0.2 and (q[0], q[1], *q[3:]) in keep))
    assert v["robust"] == count and v["passed"] is passed


def test_judge_uses_the_registered_local_competition():
    rows = _rows(lambda q, r: True)
    for x in rows:
        x["cells"] = {key: (a if not key.endswith("_0.5") else None) for key, a in x["cells"].items()}
    assert s.judge(rows)["robust"] == 0


def _linear(c, r, solo=0.0):
    """Harvest E / 3 among four: each unit of work returns 1/12 to the worker, (1 + 3 r) / 12 with kin counted."""
    eco = (0, 3.0, c, 4, 0.0, solo)
    return s.assess(*s.payoffs(*eco), r, 0.0, eco)


def test_good_and_each_way_to_miss_it():
    a = _linear(0.1, 0.2)
    assert a["effort"] == 1 and s.good(a) and a["best_cheat"] == 0.0
    assert a["invades_idlers"] and a["costly_among_idlers"]
    a = _linear(0.1325, 0.2)  # resists, by less than the margin
    assert a["effort"] == 1 and a["dilemma"] and not a["strong"] and not s.good(a)
    a = _linear(0.05, 0.2)  # work pays the worker: no dilemma
    assert a["strong"] and not a["dilemma"] and not s.good(a) and not a["costly_among_idlers"]
    assert _linear(0.1, 0.2, solo=0.3) is None  # loners do better than full workers (0.233)
    assert _linear(0.1, 0.0) is None


def test_working_can_pay_among_kin_but_not_alone():
    """Codex's case: the rare worker loses alone, but gains by working next to its actual mates."""
    eco = (8, 1.5, 0.05, 4, 0.0, 0.0)
    own, group = s.payoffs(*eco)
    assert np.isclose(own[0, ix(1), 0], -0.040612, atol=1e-6)
    a = s.rare_worker(own, group, eco, ix(1), 0.2, 0.5)
    assert a["invades_idlers"] and not a["costly_among_idlers"]


@pytest.mark.parametrize("solo", [0.05, 0.3])
def test_loners_by_enumeration(solo):
    """Rare loners among workers, and rare workers among loners."""
    n, c, r, local, e = 4, 0.1, 0.2, 0.5, 0.8
    eco = (4, 1.5, c, n, 0.25, solo)
    own, group = s.payoffs(*eco)

    def pay(works):
        w = sum(works)
        return np.array([float(s.harvest(w * e, 4, 1.5)) / w - c * e if q else solo for q in works])
    out = {}
    for rare in (0, 1):
        tot = 0.0
        for kin in itertools.product([0, 1], repeat=n - 1):
            x = pay([rare] + [rare if q else 1 - rare for q in kin])
            tot += np.prod([r if q else 1 - r for q in kin]) * (x[0] - local * x.mean())
        out[rare] = tot - (1 - local) * pay([1 - rare] * n)[0]
    assert np.isclose(s.advantage(own, group, r, local)[s.LONER, ix(e)], out[0])
    assert s.rare_worker(own, group, eco, ix(e), r, local)["invades_loners"] == (out[1] > 0)
