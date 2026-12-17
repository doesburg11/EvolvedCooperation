import gzip
import json

import numpy as np

from ecological_models.rotting_meat_exchange import long_lives as ll
from ecological_models.rotting_meat_exchange import screen as s
from ecological_models.rotting_meat_exchange import world as w


def one_day(x, size):
    """Four foragers with much food and no partner's need; the first has body energy x. Returns the population after a day."""
    pop = w.population(4, w.NEVER, 0)
    pop[:4, w.X], pop[:4, w.Y], pop[0, w.X] = 6 * size, 10, x
    n, *_ = w.live(pop, 4, 1, 1, 20, 2, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, w.NOBODY, 1, size)
    return pop[:n]


def test_larger_bodies_give_birth_later_to_larger_children():
    assert len(one_day(46, 4)) == 4                          # eats 2, pays 1: 47, below 48
    pop = one_day(47, 4)
    assert len(pop) == 5 and pop[0, w.X] == 48 - 20 and pop[4, w.X] == 20
    pop = one_day(11, 1)
    assert len(pop) == 5 and pop[0, w.X] == 12 - 5 and pop[4, w.X] == 5


def test_size_one_still_gives_a_stored_run_of_the_corrected_screen():
    with gzip.open(ll.Path(ll.__file__).with_name("data") / "screen_corrected" / "runs.jsonl.gz", "rt") as f:
        old = json.loads(f.readline())
    assert old["arm"] == "memory"
    new = s.evolve((tuple(old["eco"]), old["arm"], old["seed"]))
    del new["final"]
    assert json.loads(json.dumps(new)) == old


def test_the_ecologies_are_the_eight_with_the_best_prospects():
    assert [(P, h, 10 * mu, sep) for P, h, mu, sep in ll.ECOLOGIES] == [e for e in w.ECOLOGIES if e[1] == 1 and e[0] >= 20]
    assert ll.SUPPLY[20, 0.0] == 35.9 and np.isclose(ll.SUPPLY[20, 0.001], 35.9 + 0.4 * 3.4)


def test_life_is_long_and_holds_many_gifts():
    _, lived, o = ll.live(w.START, ll.ECOLOGIES[0], 200_000, 3, 100_000)
    assert lived == 200_000 and 330 < o[1, 0] / o[1, 4] < 440 and 30 < o[1, 2] / o[1, 4] < 46


def runs(**change):
    def r(taken, N=250.0, cheaters=0.0, full=True, last=None):
        t = [taken] * 99 + [taken if last is None else last]
        return dict(taken=t, N=[N] * 100, cheaters=[cheaters] * 100, full=full)
    base = {"memory": [r(0.3)] * 8 + [r(0.0)] * 2, "shuffled": [r(0.14)] * 8 + [r(0.6)] * 2, "all give": [r(0.6)] * 10, "none give": [r(0.0, 200.0)] * 10}
    return base | {k: f(r) for k, f in change.items()}


def test_judge():
    yes = {"giving lasts": True, "more foragers": True, "control loses it": True}
    assert ll.judge(runs()) == yes
    assert ll.judge(runs(memory=lambda r: [r(0.3)] * 6 + [r(0.0)] * 4))["giving lasts"]
    assert ll.judge(runs(memory=lambda r: [r(0.3)] * 5 + [r(0.0)] * 5)) == yes | {"giving lasts": False}
    assert not ll.judge(runs(memory=lambda r: [r(0.3, cheaters=0.26)] * 10))["giving lasts"]
    assert not ll.judge(runs(memory=lambda r: [r(0.3, last=0.1)] * 10))["giving lasts"]
    assert not ll.judge(runs(memory=lambda r: [r(0.3, 209.0)] * 10))["more foragers"]
    assert not ll.judge(runs(shuffled=lambda r: [r(0.14)] * 5 + [r(0.16)] * 5))["control loses it"]
    assert not any(ll.judge(runs(**{"all give": lambda r: [r(0.6)] * 9 + [r(0.6, full=False)]})).values())


def test_decide_needs_four_ecologies_with_all_three():
    yes, no = {"a": True, "b": True}, {"a": True, "b": False}
    assert ll.decide(dict(enumerate([yes] * 4 + [no] * 4))) == (4, "GO ON")
    assert ll.decide(dict(enumerate([yes] * 3 + [no] * 5))) == (3, "STOP")


def test_seeds_differ_and_references_have_a_hundred_windows(monkeypatch):
    seen = []
    monkeypatch.setattr(ll, "live", lambda kind, eco, days, seed, window, **k: (seen.append((seed, days // window)), (np.zeros((4, w.COLUMNS), int), days, np.ones((100, w.STATS))))[1])
    for a in ll.ARMS:
        for e in ll.ECOLOGIES:
            for x in range(ll.SEEDS):
                assert ll.evolve((e, a, x))["full"]
    assert len({x for x, _ in seen}) == len(seen) == 320 and {n for _, n in seen} == {100}


def test_evolve_keeps_what_the_criteria_need(monkeypatch):
    monkeypatch.setitem(ll.ARMS, "memory", (w.START, False, 0.02, 20_000))
    r = ll.evolve((ll.ECOLOGIES[3], "memory", 0))
    assert r["full"] and all(len(r[k]) == 100 for k in ("taken", "N", "cheaters", "never", "keep", "limit", "forget", "life", "gifts"))
    assert 150 < np.mean(s.judged(r["N"])) < 350 and len(r["types"]) > 100 and len(r["types"][0]) == 3
