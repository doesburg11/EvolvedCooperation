import json

import numpy as np
import pytest

from ecological_models.rotting_meat_exchange import screen as s
from ecological_models.rotting_meat_exchange import steps as st
from ecological_models.rotting_meat_exchange import world as w

E = (20, 1, 0.0, 0.01)
ALL = st.JUDGED | st.REPORTED


def fake(gain, N=250.0):
    """Runs as `evaluate` gives them; gain: type, neighbour -> advantage."""
    return lambda todo: [[dict(N=N, births=[1.0] + [1 + gain(t, x) for _, x in st.around(t)])] * 2 for _, t in todo]


def test_around():
    assert len(st.around((5, 5, 5))) == 6 and len(st.around((0, 0, 0))) == 3 and len(st.around((10, 9, 7))) == 3
    assert (0, (2, 2, 2)) in st.around(w.START) and (2, (1, 2, 1)) in st.around(w.START)
    assert all(sum(abs(a - b) for a, b in zip(x, w.START)) == 1 for _, x in st.around(w.START))


def test_pays():
    runs = fake(lambda t, x: 0.01 if x[0] > t[0] else 0.005 if x[1] > t[1] else -0.01)([(E, w.START)])[0]
    assert st.pays(runs, w.START, (0, 1, 2)) == (2, 2, 2) and st.pays(runs, w.START, (1,)) == (1, 3, 2) and st.pays(runs, w.START, (2,)) is None
    assert st.pays([dict(r, N=150.0) for r in runs], w.START, (1,)) is None      # 0.005 is below 1 / 150


def test_follow_ends_circles_reuse_and_long_paths():
    asked = []

    def do(todo):
        asked.extend(todo)
        return fake(lambda t, x: 0.01 if x[0] > t[0] and x[0] <= 7 else -0.01)(todo)

    r = st.follow([E], ALL, do)
    way, end = r[E, "from givers"]
    assert end == [(7, 2, 2)] and len(way) == 7 and r[E, "only keep"] == (way, end) and r[E, "only limit"][1] == [w.START]
    assert r[E, "from never-givers"][1] == [(7, 0, 2)] and len(asked) == len(set(asked)) == 14
    circle = {(1, 2, 2): (2, 2, 2), (2, 2, 2): (2, 3, 2), (2, 3, 2): (1, 3, 2), (1, 3, 2): (1, 2, 2)}
    r = st.follow([E], ALL, fake(lambda t, x: 0.01 if circle.get(t) == x else -0.01))
    assert set(r[E, "from givers"][1]) == set(circle)
    snake = [(k, l, 2) for k in range(11) for l in (range(10) if k % 2 == 0 else range(9, -1, -1))]
    snake = snake[snake.index(w.START):]
    after = dict(zip(snake, snake[1:]))
    way, end = st.follow([E], st.JUDGED, fake(lambda t, x: 0.01 if after.get(t) == x else -0.01))[E, "from givers"]
    assert way == snake and end == [snake[-1]]               # no limit on the length


def test_left():
    a, b = (5, 2, 2), (6, 2, 2)
    assert st.left([a], "from givers", {a: 0.5}) and not st.left([a], "from givers", {a: 0.49})
    assert not st.left([b], "from givers", {b: 0.9}) and st.left([b], "from never-givers", {b: 0.9})
    assert not st.left([a, b], "from givers", {a: 0.9, b: 0.9})


def test_advice_and_right():
    assert [st.advice(c) for c in ((0, 4), (4, 5), (5, 24))] == ["stop", "unclear", "go on"]
    assert st.right("stop", 4) == st.right("go on", 5) == "right" and st.right("stop", 5) == st.right("go on", 4) == "wrong"
    assert st.right("unclear", 0) == "undecided"


def test_evaluate_and_giving(monkeypatch):
    monkeypatch.setattr(st, "DAYS", 200_000)
    r = [st.evaluate((E, w.START, i)) for i in range(4)]
    assert r[0] == st.evaluate((E, w.START, 0)) and r[0] != r[1] and len(r[0]["births"]) == 7
    assert abs(np.mean([x["births"][0] for x in r]) - 1) < 0.03                  # the residents' own type
    json.dumps(r)
    g = st.giving((E, w.START, 0))
    assert 0.3 < g <= 1 and st.giving((E, w.NEVER, 0)) == 0 and st.giving((E, (8, 2, 2), 0)) < g


def test_seeds_differ():
    n = [st.number(e, (k, l, f), x) for e in w.ECOLOGIES for k in range(11) for l in range(10) for f in range(8) for x in (0, 23, 500, 507)]
    assert len(set(n)) == len(n) and max(n) < 2**32


def test_finals(tmp_path):
    runs = [dict(eco=e, arm=a, seed=x, full=True, final=[[i, x, a == "memory"]]) for i, e in enumerate(w.ECOLOGIES) for a in ("memory", "shuffled") for x in range(s.SEEDS)]
    (tmp_path / "runs.jsonl").write_text("\n".join(map(json.dumps, runs)))
    r = st.finals(tmp_path)
    assert r[w.ECOLOGIES[3], 7] == [[3, 7, True]] and len(r) == 480
    (tmp_path / "runs.jsonl").write_text("\n".join(map(json.dumps, runs[1:])))
    with pytest.raises(AssertionError):
        st.finals(tmp_path)


def test_criteria():
    """In one ecology cheaters lose with memory and gain without, in the other nothing differs."""
    def trials(eco, **rate):
        r = np.random.default_rng(1)
        return [dict(eco=eco, level=2, name=n, seed=i, won=x / 1000, undecided=0.0, rare=1e-3 * x)
                for n in st.NEWCOMERS for i, x in enumerate(r.binomial(1000, rate.get(n.replace("-", "_").replace(", ", "__"), 0.004), s.SEEDS))]
    a, b = st.criteria(trials(E, never=0.0002, half_hearted=0.0002, never__shuffled=0.03, half_hearted__shuffled=0.03) + trials(w.ECOLOGIES[0]))
    assert a == {"eco": E, "never-giver selected out": True, "half-hearted giver selected out": True, "cheating pays without memory": True}
    assert b["eco"] == w.ECOLOGIES[0] and not any(list(b.values())[1:])
