import numpy as np
import pytest
from ecological_models.social_learning_screen.config import ALL, MU, SIGMA, WORLD
from ecological_models.social_learning_screen.model import C, G, I, S, TYPE_GENES, rogers, rogers_equilibrium, run


def go(seed=1, steps=6000, burn=1000, T=300, c=4.0, a=0.7, shuffled=False, start=G, mu=0.0, sigma=0.0, flow=None,
       intro_step=-1, intro_type=-1, max_n=None):
    w = WORLD
    return run(seed, steps, burn, T, c, a, shuffled, start, mu, ALL, sigma, w["flow"] if flow is None else flow,
               w["upkeep"], w["d"], w["e_birth"], w["e_child"], w["k_foods"], w["n0"], TYPE_GENES, intro_step, 20,
               intro_type, w["max_n"] if max_n is None else max_n)


def test_equilibrium_formula():
    assert rogers_equilibrium(0.2, 0.5) == pytest.approx(0.75)
    assert rogers_equilibrium(0.6, 0.5) == 0.0


def reference(seed, n, gens, burn, u, b, c, mu, start):
    """Rogers' model as a plain loop over individuals."""
    r = np.random.default_rng(seed)
    env, soc, beh, out = 0, np.arange(n) < start * n, np.zeros(n, int), []
    for t in range(gens):
        if r.random() < u:
            env = r.integers(2)
        beh = np.where(soc, beh[r.integers(0, n, n)], env)
        w = np.where(soc, 1 + b * np.where(beh == env, 1, -1), 1 + b * (1 - c))
        if t >= burn:
            out.append(soc.mean())
        soc = soc[r.choice(n, n, p=w / w.sum())] ^ (r.random(n) < mu)
    return np.mean(out)


def test_counts_match_loop_over_individuals():
    a = [reference(s, 500, 3000, 500, 0.2, 0.1, 0.5, 1e-3, 0.5) for s in range(8)]
    b = [rogers(s, 500, 3000, 500, 0.2, 0.1, 0.5, 0.0, 1e-3, 0.5)[0] for s in range(200)]
    se = np.hypot(np.std(a, ddof=1) / 8**0.5, np.std(b, ddof=1) / 200**0.5)
    assert abs(np.mean(a) - np.mean(b)) < 4 * se


def test_types_do_what_they_say():
    births, pays, copies = 9, 10, 11
    o = {k: go(start=k)[0] for k in (I, G, S, C)}
    assert o[I][pays] == o[I][births] and o[I][copies] == 0
    assert o[G][copies] == 0 and 0.70 < o[G][pays] / o[G][births] < 0.80  # guesses right 1 in 4
    assert o[S][pays] == 0 and o[S][copies] == o[S][births]
    assert o[C][copies] == o[C][births] and o[C][pays] < 0.5 * o[G][pays]
    for k, x in o.items():
        assert x[1 + k] == pytest.approx(1)


def test_shuffled_copier_pays_as_often_as_a_guesser():
    o = go(start=C, shuffled=True, steps=20000)[0]
    assert 0.72 < o[10] / o[9] < 0.78


def test_energy_balance_without_learning():
    # a = 1, c = 0: all food is used, so in balance flow = upkeep + stores lost at death (births only move energy)
    o, full = go(a=1.0, c=0.0, steps=20000, burn=5000)
    births_per_step = o[9] / 15000
    assert not full and births_per_step == pytest.approx(WORLD["d"] * o[0], rel=0.03)
    mean_store = (WORLD["flow"] - o[0]) / (WORLD["d"] * o[0])
    assert WORLD["e_child"] < mean_store < WORLD["e_birth"]


def test_neutral_label_stays_rare_on_average():
    x = [go(seed=s, steps=1500, burn=500, intro_step=500)[0][8] for s in range(300)]
    assert abs(np.mean(x) - 0.021) < 4 * np.std(x, ddof=1) / 300**0.5


def test_mutation_reaches_all_types_and_genes_move():
    assert (go(mu=MU, steps=20000)[0][1:5] > 0).all()
    o = go(mu=0.05, sigma=SIGMA)[0]
    assert o[1] == 0 and 0 < o[6] < 1


def test_repeatable_and_reports_full():
    assert (go(seed=3)[0] == go(seed=3)[0]).all()
    assert go(flow=5000.0, max_n=1100)[1]
    # a limit equal to the largest population of an unlimited run is reached, one above it is not
    grow = [go(flow=2000.0, steps=t, burn=t - 1)[0][0] for t in range(2, 200)]
    top = int(max(grow))
    assert top > 1100
    assert go(flow=2000.0, steps=199, burn=1, max_n=top)[1]
    assert not go(flow=2000.0, steps=199, burn=1, max_n=top + 1)[1]
    with pytest.raises(ValueError):
        go(max_n=1000)
