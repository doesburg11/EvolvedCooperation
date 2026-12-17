import numpy as np
import pytest

from ecological_models.rotting_meat_exchange import screen as s
from ecological_models.rotting_meat_exchange import world as w

E = (20, 1, 0.0, 0.01)


def run(taken, N=250.0, cheaters=0.1, full=True):
    x = np.zeros(s.DAYS // s.STRETCH) + taken
    return dict(taken=x, N=np.zeros(len(x)) + N, cheaters=np.zeros(len(x)) + cheaters, full=full)


def test_lasts_and_lost():
    assert s.lasts(run(0.4), 0.7) and not s.lasts(run(0.3), 0.7) and not s.lasts(run(0.4, full=False), 0.7)
    assert not s.lasts(run(0.4, cheaters=0.3), 0.7) and s.lasts(run(0.4, cheaters=0.3), 0.7, cheaters=False)
    x = run(0.4)
    x["taken"][:50] = 0                                      # the first half is not judged
    x["taken"][60:65] = 0
    assert s.lasts(x, 0.7)
    x["taken"][70] = 0
    assert not s.lasts(x, 0.7)
    y = run(0.4)
    y["taken"][-1] = 0
    assert not s.lasts(y, 0.7)
    assert s.lost(run(0.17), 0.7) and not s.lost(run(0.18), 0.7) and not s.lost(run(0.1, full=False), 0.7)


@pytest.mark.parametrize("level,main,control", [(2, "memory", "shuffled"), (1, "rare", "rare shuffled")])
def test_first_stage(level, main, control):
    good = {main: [run(0.5)] * 16 + [run(0)] * 4, control: [run(0.1)] * 16 + [run(0.5)] * 4, "all give": [run(0.7)] * 20, "none give": [run(0, N=200.0)] * 20}
    assert all(s.first_stage(good, level).values())
    assert s.first_stage({**good, main: [run(0.5)] * 15 + [run(0)] * 5}, level)["giving lasts"] is False
    assert s.first_stage({**good, main: [run(0.5, N=209.0)] * 20}, level)["more foragers"] is False
    for a in ("all give", "none give"):                      # a reference that died out gives no bar
        assert not any(s.first_stage({**good, a: [run(0, full=False)] + good[a][1:]}, level).values())
    assert s.first_stage({**good, control: [run(0.5)] * 5 + [run(0.1)] * 15}, level)["control loses it"] is False


def takeovers(**rate):
    r = np.random.default_rng(1)
    return {k.replace("__", ", ").replace("_", "-"): [dict(won=x / 1000, undecided=0.0, rare=v + 1e-5 * x) for x in r.binomial(1000, v, 20)] for k, v in rate.items()}


def test_second_stage():
    z = takeovers(never=0.0005, half_hearted=0.0005, neutral=0.004, never__shuffled=0.03, half_hearted__shuffled=0.03, neutral__shuffled=0.004)
    assert all(s.second_stage(z, 2).values())
    minority = {**z, "never": [dict(x, rare=0.01) for x in z["never"]]}              # grows while rare, never takes over: not selected out
    assert not s.second_stage(minority, 2)["never-giver selected out"]
    assert not s.second_stage({**z, "half-hearted, shuffled": z["half-hearted"]}, 2)["cheating pays without memory"]
    same = takeovers(never=0.004, half_hearted=0.004, neutral=0.004, never__shuffled=0.004, half_hearted__shuffled=0.004, neutral__shuffled=0.004)
    assert not any(s.second_stage(same, 2).values())
    for x in z["never"]:
        x["undecided"] = 0.01                                # undecided trials count against the conclusion
    assert not s.second_stage(z, 2)["never-giver selected out"]
    z = takeovers(giver=0.02, neutral=0.005, never=0.001, never__shuffled=0.03, neutral__shuffled=0.004)
    assert all(s.second_stage(z, 1).values())


def test_neighbours_and_verdict():
    assert len(w.ECOLOGIES) == 24 and len(s.neighbours(E)) == 5 and len(s.neighbours((10, 1, 0.0, 0.01))) == 4
    assert all(e in s.neighbours(x) for e in w.ECOLOGIES for x in s.neighbours(e))
    none = dict.fromkeys(w.ECOLOGIES, False)
    assert s.verdict(none) == ([], "NOT PASSED")
    block = {e: e[1] == 1 and e[0] >= 20 for e in w.ECOLOGIES}
    assert len(s.verdict(block)[0]) == 8 and s.verdict(block)[1] == "PASSED"
    alone = {e: e == E for e in w.ECOLOGIES}
    assert s.verdict(alone) == ([], "NOT PASSED")


def test_newcomers_and_invade(monkeypatch):
    pop = w.population(50, (7, 3, 1), 1)
    for kind, want in (("neutral", (7, 3, 1)), ("never", (7, 0, 1)), ("half-hearted", (10, 3, 1)), ("always", (7, 9, 1)), ("giver", w.START)):
        x = pop.copy()
        s.newcomer(x, 4, kind)
        assert tuple(x[4, w.K:w.F + 1]) == want and x[:, w.TAG].sum() == 1 and (np.delete(x, 4, 0) == np.delete(pop, 4, 0)).all()
    monkeypatch.setattr(s, "TRIALS", 5)
    r = s.invade((E, 2, "neutral", 0, pop[:50].tolist()))
    assert r["undecided"] == 0 and 0 <= r["won"] <= 1 and 0 <= r["rare"] <= 1


def test_evolve_is_reproducible(monkeypatch):
    monkeypatch.setattr(s, "DAYS", 2_000)
    monkeypatch.setattr(s, "STRETCH", 1_000)
    a, b = s.evolve((E, "memory", 0)), s.evolve((E, "memory", 0))
    assert a == b and a["full"] and len(a["taken"]) == 2 and len(a["final"][0]) == w.COLUMNS
    assert s.evolve((E, "memory", 1)) != a
