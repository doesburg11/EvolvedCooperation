"""Checks of the camp fire gate: the clone reproduces the camp fire, the gate decides as specified, crowding, outcasts."""

import numpy as np
import pytest

from ecological_models.camp_fire_gate import trial as T
from ecological_models.camp_fire_gate import world as W
from ecological_models.camp_fire_screen import world as F


def test_without_gate_and_crowding_it_is_the_camp_fire():
    a = F.simulate(5, 2 * F.G0, 3, F.PLACES, F.OWN, F.OWN, 0.5, False, True, True, 6000, 1000)
    b = W.simulate(5, 2 * F.G0, 3, F.PLACES, 0.5, 0.5, W.NONE, False, 0.0, 0.0, 6000, 1000)
    assert np.array_equal(a, b[:, :len(F.FIELDS)], equal_nan=True)


def test_same_seed_same_run():
    a, b = (W.simulate(9, 2.9 * F.G0, 3, F.PLACES, 1.0, 0.5, W.REAL, True, 0.0, 0.0, 3000, 1000) for _ in range(2))
    assert np.array_equal(a, b, equal_nan=True)


def _arrays():
    n = 4
    camp = np.array([0, 0, 0, 1], np.int64)
    alive = np.ones(n, np.bool_)
    out = np.zeros(n, np.bool_)
    fuel = np.array([1.0, 0.0, 0.6, 0.0])
    strict = np.array([0.5, 0.9, 0.5, 0.0])
    seen = np.array([1.0, 0.0, 0.6, 0.0])
    start = np.zeros(W.CAMPS + 1, np.int64)
    start[1:] = 3
    start[2:] = 4
    members = np.zeros(F.SPACE, np.int64)
    members[:4] = [0, 1, 2, 3]
    return n, camp, alive, out, fuel, strict, seen, start, members


def test_judge_refuses_low_standing_only_when_the_judge_meets_its_own_standard():
    n, camp, alive, out, fuel, strict, seen, start, members = _arrays()
    np.random.seed(0)
    res = {W._judge(0, 3, n, W.REAL, 0.0, start, members, camp, out, alive, fuel, strict, seen) for _ in range(300)}
    # judges 0 and 2 meet their standard (fuel >= 0.5) and refuse seen fuel 0; judge 1 (fuel 0 < strict 0.9) makes no decision
    assert res == {1, -1}
    seen[3] = 0.7
    res = {W._judge(0, 3, n, W.REAL, 0.0, start, members, camp, out, alive, fuel, strict, seen) for _ in range(300)}
    assert res == {0, -1}
    seen[3] = -1.0                                            # unseen: admitted
    res = {W._judge(0, 3, n, W.REAL, 0.0, start, members, camp, out, alive, fuel, strict, seen) for _ in range(300)}
    assert res == {0, -1}


def test_judge_random_refusal_and_empty_camp():
    n, camp, alive, out, fuel, strict, seen, start, members = _arrays()
    np.random.seed(1)
    assert {W._judge(0, 3, n, W.RAND, 0.0, start, members, camp, out, alive, fuel, strict, seen) for _ in range(200)} == {0, -1}
    assert {W._judge(0, 3, n, W.RAND, 1.0, start, members, camp, out, alive, fuel, strict, seen) for _ in range(200)} == {1, -1}
    assert W._judge(2, 3, n, W.REAL, 0.0, start, members, camp, out, alive, fuel, strict, seen) == -1     # nobody at that fire
    out[:3] = True                                            # stale members who left the fire make no decision
    assert {W._judge(0, 3, n, W.REAL, 0.0, start, members, camp, out, alive, fuel, strict, seen) for _ in range(100)} == {-1}


def test_strictness_zero_refuses_nobody():
    r = W.summary(W.simulate(3, 2.9 * F.G0, 3, F.PLACES, 1.0, 0.0, W.REAL, True, 0.0, 0.0, 3000, 1000))
    # mutation can raise strictness in a few newborns; at 3,000 steps refusals stay rare
    assert r["join_refusal_rate"] < 0.15 and r["outcasts"] < 0.01


def test_crowding_lowers_warmth():
    a = W.summary(W.simulate(4, 1.0 * F.G0, 3, F.PLACES, 1.0, 0.5, W.NONE, False, 0.0, 0.0, 5000, 1000))
    b = W.summary(W.simulate(4, 1.0 * F.G0, 3, F.PLACES, 1.0, 0.5, W.NONE, True, 0.0, 0.0, 5000, 1000))
    assert b["warmth"] < a["warmth"]


def test_no_gate_has_no_outcasts_and_strictness_stays():
    r = W.summary(W.simulate(6, 2.3 * F.G0, 3, F.PLACES, 1.0, 0.4, W.NONE, True, 0.0, 0.0, 5000, 1000))
    assert r["outcasts"] == 0 and r["strict"] == pytest.approx(0.4) and r["decisions"] == 0


def test_go_rule():
    good = {"fuel": 0.3, "strict": 0.4, "died out": 0}
    low = {"fuel": 0.1, "strict": 0.5, "died out": 0}
    table = {str(c): {"gate": dict(good), "shuffled gate": dict(low), "random refusal": dict(low), "no gate": dict(low),
                      "camp fire": dict(low)} for c in T.JUDGED}
    assert T.go_rule(table)[1]
    table["3.5"]["gate"]["strict"] = 0.29
    assert not T.go_rule(table)[1]
    table["3.5"]["gate"]["strict"] = 0.4
    table["2.9"]["random refusal"]["fuel"] = 0.16
    assert not T.go_rule(table)[1]
    table["2.9"]["random refusal"]["fuel"] = 0.1
    table["2.9"]["no gate"]["died out"] = 2
    assert not T.go_rule(table)[1]


def test_rates_pool_over_runs():
    rows = [{"arm": "gate", "cost": c, "join_tries": 10, "join_refused": 5, "expel_tries": 100, "expel_refused": 1}
            for c in T.COSTS for _ in range(2)]
    assert T.rates(rows)[2.9] == (0.5, 0.01)


def test_judge_never_judges_itself_and_redraws_among_those_still_at_the_fire():
    n, camp, alive, out, fuel, strict, seen, start, members = _arrays()
    seen[0] = 0.0
    np.random.seed(2)
    # predator 0 judged in its own camp: judges can only be 1 (no standard met: -1) or 2 (refuses seen 0: 1), never 0 itself
    res = [W._judge(0, 0, n, W.REAL, 0.0, start, members, camp, out, alive, fuel, strict, seen) for _ in range(400)]
    assert set(res) == {1, -1} and 0.35 < res.count(1) / 400 < 0.65
    alive[1] = False                                           # the only other judge left is 2: always a decision
    assert {W._judge(0, 0, n, W.REAL, 0.0, start, members, camp, out, alive, fuel, strict, seen) for _ in range(100)} == {1}


def test_shuffled_gate_looks_at_a_random_predator():
    n, camp, alive, out, fuel, strict, seen, start, members = _arrays()
    seen[:] = [0.0, 0.0, 0.0, 1.0]                             # predator 3 itself is good; most others are not
    alive[1] = False
    np.random.seed(3)
    res = [W._judge(0, 3, n, W.SHUF, 0.0, start, members, camp, out, alive, fuel, strict, seen) for _ in range(400)]
    assert 0.6 < res.count(1) / 400 < 0.9                     # refused whenever the random predator drawn is one of 0, 1, 2


def test_summary_of_a_run_without_rows_adds_no_decisions():
    m = W.summary(np.full((4, len(W.FIELDS)), np.nan))
    assert m["join_tries"] == 0 and m["expel_tries"] == 0 and m["rows"] == 0
    rows = [{"arm": "gate", "cost": 2.9, "join_tries": 0.0, "join_refused": 0.0, "expel_tries": 0.0, "expel_refused": 0.0},
            {"arm": "gate", "cost": 2.9, "join_tries": 10.0, "join_refused": 4.0, "expel_tries": 50.0, "expel_refused": 5.0}]
    rows += [{"arm": "gate", "cost": c, "join_tries": 1.0, "join_refused": 0.0, "expel_tries": 1.0, "expel_refused": 0.0}
             for c in T.COSTS if c != 2.9]
    assert T.rates(rows)[2.9] == (0.4, 0.1)


def test_only_judges_who_meet_their_own_standard_decide():
    lazy = W.summary(W.simulate(8, 2.9 * F.G0, 3, F.PLACES, 0.0, 1.0, W.REAL, True, 0.0, 0.0, 3000, 1000))
    busy = W.summary(W.simulate(8, 2.9 * F.G0, 3, F.PLACES, 1.0, 0.95, W.REAL, True, 0.0, 0.0, 3000, 1000))
    # nobody brings fuel: a judge meets a standard near 1 only after mutation, so decisions are rare
    assert lazy["decisions"] < 0.05 * busy["decisions"] and busy["expel_tries"] > 0
