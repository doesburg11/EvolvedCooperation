import numpy as np
import pytest

from ecological_models.restrained_grazing.model import (
    RESTRAINED,
    UNRESTRAINED,
    Params,
    _choose_target,
    _nearest_free,
    _seed,
    initial_state,
    plant_mask,
    run_state,
    simulate,
    summarise,
    world_side_and_patches,
)


def uniform_state(L=23, S=10.0):
    has_plant = np.ones(L * L, dtype=np.bool_)
    return L, has_plant, np.full(L * L, S)


def one(prm, L, has_plant, S0, cell, E, typ, seed=0, steps=1):
    return run_state(prm, L, has_plant, S0, np.array([cell], dtype=np.int64), np.array([E], dtype=float),
                     np.array([typ], dtype=np.int64), seed, steps)


# --- world construction (R1) -------------------------------------------------------------

def test_world_matches_source_examples():
    assert world_side_and_patches(1, 0, 500) == (23, 23)  # uniform 23 x 23
    assert world_side_and_patches(4, 10, 1000) == (112, 8)  # 2002 paper: 64 patches, side 112
    m = plant_mask(4, 10, 1000)
    assert m.shape == (112, 112) and m.sum() == 1024


def test_patch_layout():
    m = plant_mask(3, 2, 500)
    L, n = world_side_and_patches(3, 2, 500)
    assert n * n * 9 >= 500 and (n - 1) ** 2 * 9 < 500
    assert m.sum() == n * n * 9
    assert m[0:3, 0:3].all() and not m[3:5, :].any() and m[5:8, 5:8].all()


# --- plants --------------------------------------------------------------------------------

def test_plant_logistic_growth_without_foragers():
    prm = Params(w=1, g=0)
    L, has_plant, _ = uniform_state()
    S0 = np.linspace(0.0, 10.0, L * L)
    out = run_state(prm, L, has_plant, S0, np.zeros(0, np.int64), np.zeros(0), np.zeros(0, np.int64), 0, 1)
    S1 = out[3]
    assert np.allclose(S1, S0 + 0.2 * S0 * (10 - S0) / 10)


# --- movement (R3) -------------------------------------------------------------------------

def _grid_with(L, center_S, neigh, neigh_S):
    S = np.zeros(L * L)
    has_plant = np.zeros(L * L, dtype=np.bool_)
    c = (L // 2) * L + L // 2
    S[c] = center_S
    has_plant[c] = True
    S[neigh] = neigh_S
    has_plant[neigh] = True
    return S, has_plant, c


@pytest.mark.parametrize("rate,neigh_S,moves", [(0.5, 5.0, True), (0.5, 3.9, False), (0.99, 3.0, True),
                                                (0.99, 2.0, False)])
def test_move_threshold_is_own_harvest(rate, neigh_S, moves):
    L = 9
    neigh = (L // 2) * L + L // 2 + 1
    S, has_plant, c = _grid_with(L, 0.5, neigh, neigh_S)
    occ = -np.ones(L * L, dtype=np.int64)
    occ[c] = 0
    cand = np.empty(9, dtype=np.int64)
    hits = 0
    for s in range(200):
        _seed(s)
        hits += _choose_target(0, c, occ, S, has_plant, L, rate, 2.0, cand) == neigh
    if moves:
        assert hits == 200
    else:
        assert 5 < hits < 60  # random free neighbour: about 1 in 8


def test_move_avoids_occupied_cells():
    L = 9
    neigh = (L // 2) * L + L // 2 + 1
    S, has_plant, c = _grid_with(L, 0.5, neigh, 9.0)
    occ = -np.ones(L * L, dtype=np.int64)
    occ[c] = 0
    occ[neigh] = 1
    cand = np.empty(9, dtype=np.int64)
    for s in range(100):
        _seed(s)
        assert _choose_target(0, c, occ, S, has_plant, L, 0.99, 2.0, cand) != neigh


def test_stays_when_boxed_in_and_hungry():
    L = 5
    c = 2 * L + 2
    S = np.zeros(L * L)
    has_plant = np.zeros(L * L, dtype=np.bool_)
    occ = np.arange(L * L, dtype=np.int64)
    occ[c] = 0
    occ[0] = c
    cand = np.empty(9, dtype=np.int64)
    _seed(1)
    assert _choose_target(0, c, occ, S, has_plant, L, 0.5, 2.0, cand) == c


# --- eating, cost, birth, death ------------------------------------------------------------

@pytest.mark.parametrize("typ,rate", [(RESTRAINED, 0.5), (UNRESTRAINED, 0.99)])
def test_energy_bookkeeping(typ, rate):
    prm = Params(w=1, g=0)
    L, has_plant, S0 = uniform_state(S=10.0)  # plants at K do not grow
    counts, births, deaths, S1, pos, E, ty = one(prm, L, has_plant, S0, 100, 40.0, typ)
    assert counts[0].sum() == 1 and births[0] == 0
    assert E[0] == pytest.approx(40.0 + rate * 10.0 - 2.0)
    left = 10.0 * (1 - rate)
    regrown = left + 0.2 * left * (10 - left) / 10  # the plant may be activated after the forager
    assert S1[pos[0]] == pytest.approx(left) or S1[pos[0]] == pytest.approx(regrown)
    others = np.delete(S1, pos[0])
    assert np.allclose(others, 10.0)


def test_birth_halves_and_places_next_to_parent():
    prm = Params(w=1, g=0)
    L, has_plant, S0 = uniform_state(S=10.0)
    counts, births, deaths, S1, pos, E, ty = one(prm, L, has_plant, S0, 5 * L + 5, 99.0, UNRESTRAINED)
    assert births[0] == 1 and counts[0, UNRESTRAINED] == 2
    assert sorted(E) == pytest.approx([50.0, 99.0 + 9.9 - 2.0 - 50.0])
    (x0, y0), (x1, y1) = divmod(int(pos[0]), L), divmod(int(pos[1]), L)
    assert (x0 - x1) ** 2 + (y0 - y1) ** 2 == 1  # nearest free cell is orthogonal


def test_newborn_not_activated_in_birth_step():
    prm = Params(w=1, g=0)
    L, has_plant, S0 = uniform_state(S=10.0)
    for seed in range(20):
        _, _, _, _, pos, E, _ = one(prm, L, has_plant, S0, 5 * L + 5, 99.0, RESTRAINED, seed=seed)
        assert 50.0 in list(E)  # child keeps exactly the birth energy


def test_threshold_is_strictly_above():
    prm = Params(w=1, g=0)
    L, has_plant, S0 = uniform_state(S=10.0)
    _, births, *_ = one(prm, L, has_plant, S0, 0, 97.0, RESTRAINED)  # 97 + 5 - 2 = 100
    assert births[0] == 0


def test_random_placement_puts_child_far_away():
    prm = Params(w=1, g=0, random_placement=True)
    L, has_plant, S0 = uniform_state(S=10.0)
    far = 0
    for seed in range(30):
        _, births, _, _, pos, _, _ = one(prm, L, has_plant, S0, 5 * L + 5, 99.0, UNRESTRAINED, seed=seed)
        assert births[0] == 1
        (x0, y0), (x1, y1) = divmod(int(pos[0]), L), divmod(int(pos[1]), L)
        far += max(abs(x0 - x1), abs(y0 - y1)) > 1
    assert far >= 25


def test_starved_forager_removed_at_end_of_step():
    prm = Params(w=1, g=0)
    L = 23
    has_plant = np.ones(L * L, dtype=np.bool_)
    S0 = np.zeros(L * L)  # bare plants never regrow from zero
    counts, births, deaths, *_ = one(prm, L, has_plant, S0, 0, 1.5, RESTRAINED)
    assert deaths[0] == 1 and counts[0].sum() == 0


# --- placement helper (R4) -----------------------------------------------------------------

def test_nearest_free_wraps_and_prefers_orthogonal():
    L = 7
    occ = -np.ones(L * L, dtype=np.int64)
    occ[0] = 0
    seen = set()
    for s in range(200):
        _seed(s)
        c = _nearest_free(0, 0, occ, L)
        seen.add(c)
    assert seen == {1, L - 1, L, (L - 1) * L}  # the four orthogonal neighbours across the wrap
    for c in seen:
        occ[c] = 1
    _seed(0)
    c = _nearest_free(0, 0, occ, L)
    x, y = divmod(c, L)
    assert min(x, L - x) == 1 and min(y, L - y) == 1  # then a diagonal


def test_nearest_free_full_grid():
    L = 4
    occ = np.zeros(L * L, dtype=np.int64)
    _seed(0)
    assert _nearest_free(1, 1, occ, L) == -1


# --- whole runs ----------------------------------------------------------------------------

def test_deterministic_by_seed():
    prm = Params(w=4, g=5, steps=300)
    a, b, c = simulate(prm, 7), simulate(prm, 7), simulate(prm, 8)
    assert np.array_equal(a["series"], b["series"])
    assert not np.array_equal(a["series"], c["series"])


def test_initial_state_places_foragers_on_distinct_plants():
    prm = Params(w=3, g=4)
    L, has_plant, S0, pos0, E0, typ0 = initial_state(prm, 3)
    assert len(set(pos0.tolist())) == 40 and has_plant[pos0].all()
    assert (typ0 == RESTRAINED).sum() == 20 and ((0 <= E0) & (E0 < 100)).all()
    assert ((S0[has_plant] >= 0) & (S0[has_plant] < 10)).all() and (S0[~has_plant] == 0).all()


def test_occupancy_never_exceeds_one():
    prm = Params(w=2, g=1)
    L, has_plant, S0, pos0, E0, typ0 = initial_state(prm, 1)
    for steps in (1, 50, 400):
        *_, pos, E, ty = run_state(prm, L, has_plant, S0, pos0, E0, typ0, 1, steps)
        assert len(set(pos.tolist())) == len(pos)
        assert (E > 0).all()


def test_summarise_window_and_extinction():
    counts = np.zeros((2000, 2), dtype=np.int64)
    counts[:, 0] = 3
    counts[:, 1] = 1
    s = summarise(counts, np.zeros(2000, np.int64), np.zeros(2000, np.int64), 10, 10)
    assert s["final_freq"] == pytest.approx(0.75) and not s["extinct"]
    counts[-1] = 0
    s = summarise(counts, np.zeros(2000, np.int64), np.zeros(2000, np.int64), 10, 10)
    assert s["extinct"] and np.isnan(s["final_freq"])
