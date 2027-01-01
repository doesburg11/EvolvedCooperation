import numpy as np
import pytest

from ecological_models.altruistic_punishment import model as old
from ecological_models.conformist_punishment import model as M
from ecological_models.conformist_punishment.model import C, D, H, P


def pay(types, exc, G=0.5):
    return M.payoffs(np.array(types), np.array(exc, float), G, len(types), 0.8, 0.2, 1.0, 0.25, 0.45)


def test_payoffs_equal_the_old_model():
    rng = np.random.default_rng(0)
    prm = old.Params(n=8, N=1, commons=True)
    for _ in range(50):
        t = rng.integers(0, 3, 8)
        coop = (t != D) & (rng.random(8) > 0.2)
        G = rng.random()
        new = pay(t, ~coop, G)
        assert new == pytest.approx(old.payoffs(t[None], coop[None], np.array([G]), prm)[0])


def test_half_over_grazer_is_half_way():
    c, d, h = (pay([P] * 7 + [t], [0] * 7 + [x]) for t, x in ((C, 0), (D, 1), (H, 0.5)))
    assert h[7] == pytest.approx((c[7] + d[7]) / 2)
    assert h[0] == pytest.approx((c[0] + d[0]) / 2)


def test_dilemma_without_punishment():
    w = M.payoffs(np.array([C] * 4 + [D] * 4), np.array([0.0] * 4 + [1.0] * 4), 0.3, 8, 0.0, 0.0, 1.0, 0.25, 0.45)
    assert w[4] > w[0]  # inside a mixed group the defector earns more
    good = M.payoffs(np.zeros(8, int), np.zeros(8), 0.5, 8, 0.0, 0.0, 1.0, 0.25, 0.45)[0]  # grass 0.5: all restrained
    bad = M.payoffs(np.ones(8, int), np.ones(8), 0.1, 8, 0.0, 0.0, 1.0, 0.25, 0.45)[0]  # grass 0.1: all over-graze
    assert good > bad


def test_majority_model():
    M.seed_rng(1)
    t = np.array([P, P, P, D, C])
    picks = {M.majority_model(t, np.arange(5), D) for _ in range(200)}
    assert picks == {0, 1, 2}
    tie = np.array([P, P, D, D, C])
    assert {tie[M.majority_model(tie, np.arange(5), D)] for _ in range(100)} == {D}  # own type wins a tie
    assert {tie[M.majority_model(tie, np.arange(5), C)] for _ in range(100)} == {P, D}


def test_majority_places_hold_the_majority_type_and_shares_match():
    for name in ("M", "R"):
        assert (M.places(M.arm(name)) != 0).sum(1).tolist() == [10] * 128
    prm = M.arm("M", eps=0.0, mu=0.0, m=0.0, e=0.0)
    types, tags, rules, G = M.start(prm, "common")
    types[:, 5] = D  # a defector in a majority place
    types[:, 20:22] = D  # two in payoff places
    M.seed_rng(2)
    M.period(types, tags, rules, G, *M._args(prm, 0.0))
    assert (types[:, :10] == P).all()


@pytest.mark.parametrize("new_arm,kw", [("P", {}), ("MX", {"f": 0.0}), ("N", {})])
def test_without_special_places_it_reproduces_the_old_model(new_arm, kw):
    oldkw = {"P": {}, "MX": dict(p=0.0, k=0.0), "N": dict(aD=0.25, p=0.0, k=0.0, coin_conflict=True)}[new_arm]
    a = np.array([M.run_mutation(M.arm(new_arm, **kw), "common", s, 1000)["fD"] for s in range(900, 912)])
    b = np.array([old.simulate(old.Params(n=32, commons=True, start="common", periods=1000, **oldkw), s)["fD"]
                  for s in range(6)])
    se = np.sqrt(a.var(ddof=1) / a.size + b.var(ddof=1) / b.size)
    assert abs(a.mean() - b.mean()) < 4 * se + 0.005


def test_same_seed_same_run_and_tags_do_not_matter():
    prm = M.arm("M")
    a, b = (M.run_mutation(prm, "common", 5, 50)["rows"] for _ in range(2))
    assert (a == b).all()
    res = []
    for tag in (0, 7):
        types, tags, rules, G = M.start(prm, "common")
        tags[:] = tag
        M.seed_rng(3)
        for _ in range(20):
            M.period(types, tags, rules, G, *M._args(prm, prm.mu))
        res.append(types.copy())
    assert (res[0] == res[1]).all()


def test_clean_removes_defectors_only():
    t = np.array([[P, D, C, D], [D, D, D, D], [P, P, P, D]])
    out = M.clean(t, np.random.default_rng(0))
    assert (out != D).all() and (out[t != D] == t[t != D]).all() and (out[2] == P).all()


@pytest.mark.parametrize("name", ["M", "R", "RX"])
def test_marker_is_neutral(name):
    """A punisher placed as 'invader' among punishers is a second marker: both fix about 1/size of the time."""
    prm = M.arm(name, N=4, n=8)
    res = (np.full((4, 8), P, np.int64), np.full(4, 0.5))
    out = [M.trial(prm, res, P, s, 100_000, [10])[0] for s in range(3000)]
    assert "censored" not in out
    for lab in "IM":
        assert abs(out.count(lab) / 3000 - 1 / 32) < 4 * np.sqrt(1 / 32 / 3000)


def test_evolving_rule_is_neutral_when_nothing_depends_on_it():
    """All payoffs equal and v = 0: the share of random copiers only drifts around its start."""
    prm = M.replace(M.arm("RE", f=0.5), aD=0.25, p=0.0, k=0.0, coin=True, v=0.0)
    x = np.array([M.run_mutation(prm, "common", s, 200)["special_end"] for s in range(20)])
    assert abs(x.mean() - 0.5) < 4 * x.std(ddof=1) / np.sqrt(20)
