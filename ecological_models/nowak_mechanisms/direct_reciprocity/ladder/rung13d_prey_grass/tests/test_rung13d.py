"""Tests for rung 13d (prey that eat grass and starve, in place of rung 13c's crowding limit). Unregistered seeds
only."""

from __future__ import annotations

import copy
import json

import numpy as np
import pytest

from ...rung10_population import model as m10
from ...rung11a_grid import run as r11a
from ...rung11b_local_births import run as r11b
from ...rung11c_slow_movement import run as r11c
from ...rung12_grass import run as r12g
from ...rung13a_prey import run as r13a
from ...rung13b_prey_births import run as r13b
from ...rung13c_prey_move import run as r13c
from ...rung13c_prey_move import screen as screen13c
from .. import model as m13
from .. import run as r13
from .. import screen

SHORT = 300
SEED = 17318
G = 2000 / 900
PREY = {"food_source": "prey_grass", "prey_birth_rate": 0.3, "prey_immigrants": 5, "prey_start": 100,
        "prey_move_probability": 0.2, "grass_cap": 20.0, "prey_store_cap": 20.0, "prey_need_cells": 1}


def _counts(gt, gs, lt, ls, gs2=None, ls2=None):
    e1 = {"grid_test": gt, "grid_shuffled": gs, "local_test": lt, "local_shuffled": ls}
    e2 = {"grid_test": gt, "grid_shuffled": gs if gs2 is None else gs2, "local_test": lt,
          "local_shuffled": ls if ls2 is None else ls2}
    return e1, e2


# --- registration ---------------------------------------------------------------------------------------------------


def test_arms_differ_from_rung13c_only_in_the_grass_and_the_prey_stores():
    assert r13.ARMS == ("grid_test", "grid_shuffled", "local_test", "local_shuffled")
    for arm in r13.ARMS:
        cls = r13.ARM_CLASS[arm]
        assert cls.__mro__[1] is m13.PreyGrassMixin and cls.__mro__[2] is r11b.ARM_CLASS[arm]
        assert cls.__name__ == r13.REGISTERED_CLASS[arm] and cls.birth_placement == r11b.PLACEMENT[arm]
        assert r13.FROZEN[arm] == {**r11b.FROZEN[arm], **PREY} == {**r13c.FROZEN[arm], **PREY}
        new, old = r13.model_config(arm, 17300), r13c.model_config(arm, 17300)
        assert new.keys() - old.keys() == {"grass_cap", "prey_store_cap", "prey_need_cells"}
        assert {k for k in old if new[k] != old[k]} == {"food_source"}
        assert new["move_probability"] == 0.2 and new["catch_size"] == 20 and new["grid_side"] == 30
        assert new["food_per_step"] == 2000
        reg_new, reg_old = r13.REGISTERED[arm], r13c.REGISTERED[arm]
        assert {k for k in reg_new if reg_new[k] != reg_old.get(k)} == {
            "food_source", "grass_cap", "prey_store_cap", "prey_need_cells", "model_class", "config_fingerprint"}
    assert (r13.STEPS, r13.N_START, r13.TEST_PASS_MIN, r13.CONTROL_PASS_MAX) == (50_000, 2000, 80, 20)
    assert r13.PREY_KEYS == PREY


def test_the_bounds_follow_from_the_rule():
    m = G
    assert m13.PREY_ENERGY_BOUND == pytest.approx((20 * 5 + 20 * 900) * 20 / m, rel=1e-12) == 162_900.0
    assert m13.PREY_BOUND == pytest.approx((162_900 + 18_100) / m, rel=1e-12) == 81_450
    assert m13.ENERGY_BOUND == 20 * (2 * 81_450 + 5) / 0.01 == 325_810_000.0
    assert m13.N_BOUND == m13.ENERGY_BOUND / 25 == 13_032_400
    assert (m13.STARVE_TOL, m13.BALANCE_TOL) == (1e-9, 1e-6)


def test_seeds_are_fresh():
    assert r13.SEEDS == list(range(2100, 2200))
    assert not set(r13.SEEDS) & (set(r13c.SEEDS) | set(r13b.SEEDS) | set(r13a.SEEDS) | set(r12g.SEEDS)
                                 | set(r11c.SEEDS) | set(r11b.SEEDS) | set(r11a.SEEDS))
    pilots = {s for mod in (screen, screen13c) for _, seeds in mod.MODES.values() for s in seeds}
    assert not set(r13.SEEDS) & pilots and SEED not in pilots


def test_earlier_rungs_are_unchanged():
    assert r13c.SEEDS == list(range(2000, 2100)) and r13b.SEEDS == list(range(1900, 2000))
    assert r13a.SEEDS == list(range(1800, 1900)) and r11b.SEEDS == list(range(1500, 1600))
    assert {a: r13c.PINNED_FINGERPRINT[a] for a in r13.ARMS} == r13.RUNG13C_PINNED
    assert {a: r13b.PINNED_FINGERPRINT[a] for a in r13.ARMS} == r13.RUNG13B_PINNED
    assert {a: r13a.PINNED_FINGERPRINT[a] for a in r13.ARMS} == r13.RUNG13A_PINNED
    assert {a: r11b.PINNED_FINGERPRINT[a] for a in r13.ARMS} == r13.RUNG11B_PINNED
    assert r13c.model_config("local_test", 1)["food_source"] == "prey_births_move"
    assert "grass_cap" not in r13c.FROZEN["local_test"] and "prey_store_cap" not in r13c.FROZEN["local_test"]
    assert (m10.N_MAX, m10.ENERGY_MAX) == (8_000, 200_000.0)
    assert (r11a.REGISTERED_N_MAX, r11a.REGISTERED_ENERGY_MAX) == (8_000, 200_000.0)
    r13c.check_setup()


def test_frozen_fingerprints_are_pinned(monkeypatch):
    for arm in r13.ARMS:
        assert r13.REGISTERED[arm]["config_fingerprint"] == r13.PINNED_FINGERPRINT[arm]
        assert r13.fingerprint(r13.FROZEN[arm]) == r13.PINNED_FINGERPRINT[arm]
        assert r13.PINNED_FINGERPRINT[arm] not in (r13c.PINNED_FINGERPRINT[arm], r13b.PINNED_FINGERPRINT[arm],
                                                 r13a.PINNED_FINGERPRINT[arm], r11b.PINNED_FINGERPRINT[arm])
    monkeypatch.setitem(r13.FROZEN, "local_test", {**r13.FROZEN["local_test"], "prey_need_cells": 2})
    with pytest.raises(RuntimeError, match="pinned"):
        r13.check_setup()


def test_check_setup_stops_on_changes(monkeypatch):
    r13.check_setup()
    for name, value in (("SEEDS", [14990]), ("SEEDS", list(range(2100, 2199))), ("SEEDS", list(range(2000, 2100))),
                        ("TEST_PASS_MIN", 0), ("CONTROL_PASS_MAX", 100), ("ARMS", ("grid_test", "local_test")),
                        ("STEPS", 10_000), ("PREY_BIRTH_RATE", 0.1), ("PREY_IMMIGRANTS", 0), ("PREY_START", 450),
                        ("PREY_VALUE", 40), ("FOOD_SOURCE", "prey_births_move"), ("PREY_MOVE_PROBABILITY", 0.5),
                        ("GRASS_CAP", 10.0), ("GRASS_CAP", 20), ("PREY_STORE_CAP", 40.0), ("PREY_NEED_CELLS", 2)):
        with monkeypatch.context() as m:
            m.setattr(r13, name, value)
            with pytest.raises(RuntimeError):
                r13.check_setup()
    for name, value in (("ENERGY_BOUND", 1e12), ("N_BOUND", 10**9), ("PREY_BOUND", 10**6),
                        ("PREY_ENERGY_BOUND", 1e9), ("STARVE_TOL", 1e-3), ("BALANCE_TOL", 1.0)):
        with monkeypatch.context() as m:
            m.setattr(m13, name, value)
            with pytest.raises(RuntimeError):
                r13.check_setup()
    for key, value in (("prey_birth_rate", 1.0), ("prey_move_probability", 1.0), ("prey_need_cells", 2),
                       ("grass_cap", 5.0), ("prey_store_cap", 5.0)):
        with monkeypatch.context() as m:  # another prey rule in the configuration
            m.setitem(r13.PREY_KEYS, key, value)
            with pytest.raises(RuntimeError):
                r13.check_setup()
    with monkeypatch.context() as m:  # a class of another rung, or the wrong rung 11b class under the mixin
        m.setitem(r13.ARM_CLASS, "local_test", r13c.ARM_CLASS["local_test"])
        with pytest.raises(RuntimeError):
            r13.check_setup()
    with monkeypatch.context() as m:
        m.setitem(r13.ARM_CLASS, "local_test", m13.PreyGrassGridTest)
        with pytest.raises(RuntimeError):
            r13.check_setup()
    for earlier in (r11b, r13a, r13b, r13c):
        with monkeypatch.context() as m:
            m.setitem(earlier.PINNED_FINGERPRINT, "grid_test", "0" * 16)
            with pytest.raises(RuntimeError):
                r13.check_setup()
    with monkeypatch.context() as m:  # a further configuration difference from rung 13c
        real = r13.model_config
        m.setattr(r13, "model_config", lambda *a, **k: {**real(*a, **k), "move_probability": 0.05})
        with pytest.raises(RuntimeError):
            r13.check_setup()
    with monkeypatch.context() as m:  # a configuration that carries another seed than the one asked for
        real = r13.model_config
        m.setattr(r13, "model_config", lambda arm, seed, *a, **k: {**real(arm, seed, *a, **k), "random_seed": 14990})
        with pytest.raises(RuntimeError, match="seed"):
            r13.check_setup()
        with pytest.raises(RuntimeError, match="seed"):
            r13.run_arm("grid_test", SEED, 5)
    r13.check_setup()


def test_model_rejects_a_wrong_prey_configuration():
    cfg = r13.model_config("grid_test", SEED, 5)
    for bad in ({"food_source": "prey"}, {"food_source": "prey_births_move"}, {"food_source": "grass"},
                {"prey_birth_rate": 1.5}, {"prey_birth_rate": -0.1}, {"prey_move_probability": 1.5},
                {"prey_move_probability": -0.1}, {"prey_move_probability": True}, {"prey_move_probability": "0.2"},
                {"prey_immigrants": -1}, {"prey_immigrants": 5.0}, {"prey_start": 901}, {"prey_start": -1},
                {"prey_need_cells": 0}, {"prey_need_cells": 1.0}, {"prey_need_cells": True},
                {"grass_cap": 0.0}, {"grass_cap": float("inf")}, {"prey_store_cap": -1.0},
                # the following break the derivation of the bounds
                {"grass_cap": 40.0}, {"prey_store_cap": 40.0}, {"prey_immigrants": 100_000}):
        with pytest.raises(ValueError):
            m13.PreyGrassGridTest({**cfg, **bad})
    m13.PreyGrassGridTest({**cfg, "prey_need_cells": 2})  # a higher need lowers the bounds


# --- verdict --------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("counts,met,phrase", [
    (_counts(100, 0, 100, 0), True, "met: consistent with direct reciprocity under both birth rules with prey that "
                                    "breed, move, eat grass and starve"),
    (_counts(80, 20, 80, 20), True, "met: consistent"),
    (_counts(100, 0, 100, 100), False, "with parent-cell births"),
    (_counts(100, 0, 100, 21), False, "with parent-cell births"),
    (_counts(100, 0, 100, 50), False, "local_shuffled E1 50 E2 50"),
    (_counts(100, 50, 100, 0), False, "under random births"),
    (_counts(100, 50, 100, 50), False, "under both birth rules"),
    (_counts(79, 0, 100, 0), False, "failed under random births"),
    (_counts(100, 0, 10, 100), False, "failed under parent_cell births"),
    (_counts(0, 0, 0, 0), False, "failed under random and parent_cell"),
    (_counts(100, 0, 100, 0, ls2=60), False, "local_shuffled E1 0 E2 60"),
    (_counts(100, 0, 100, 0, gs2=21), False, "under random births"),
])
def test_decide_covers_the_outcome_table(counts, met, phrase):
    got, reading = r13.decide(*counts)
    assert got is met and phrase in reading and "prey as food" not in reading
    assert "with prey that breed, move, eat grass and starve" in reading


def test_decide_agrees_with_earlier_rungs_on_met():
    for gt in (79, 80):
        for gs in (20, 21):
            for lt in (79, 80):
                for ls in (20, 21):
                    c = _counts(gt, gs, lt, ls)
                    assert r13.decide(*c)[0] is r13c.decide(*c)[0] is r13b.decide(*c)[0] is r11c.decide(*c)[0]


# --- the prey rule on hand-built states -----------------------------------------------------------------------------


def _model(arm="grid_test", steps=50):
    return r13.ARM_CLASS[arm](r13.model_config(arm, SEED, steps))


class Script:
    """A stand-in food stream that returns scripted draws and records the calls."""

    def __init__(self, *draws):
        self.draws, self.calls = list(draws), []

    def random(self, size):
        self.calls.append(("random", size))
        out = np.array(self.draws.pop(0), dtype=float)
        assert len(out) == size and (out >= 0).all() and (out <= 1).all()
        return out

    def integers(self, low, high, size):
        self.calls.append((low, high, size))
        out = np.array(self.draws.pop(0), dtype=np.int64)
        assert len(out) == size and (out >= low).all() and (out < high).all()
        return out


def _away(model):
    """All predators on cell 899 (29, 29)."""
    model.x[:] = 29
    model.y[:] = 29


def _set_prey(model, cells, stores):
    """Replace the standing prey, keeping the balance."""
    model.prey_cell = np.array(cells, dtype=np.int64)
    model.prey_store = np.array(stores, dtype=float)
    model.prey_appeared = model.prey_start = len(cells)


def test_the_start_has_100_prey_with_full_stores_on_distinct_cells_and_no_grass():
    model = _model()
    assert model.cells == 900 and model.prey_cell.shape == (100,) and model.prey_cell.dtype == np.int64
    assert len(set(model.prey_cell.tolist())) == 100 and (model.prey_store == 20.0).all()
    assert model.grass.shape == (900,) and float(model.grass.sum()) == 0.0 and model.prey_appeared == 100
    assert (model.prey_birth_rate, model.prey_immigrants, model.prey_start, model.prey_value) == (0.3, 5, 100, 20)
    assert model.regrowth == G and model.prey_need == G and model.prey_store_cap == model.grass_cap == 20.0
    # The order is the order in which the food stream's call returns the cells (rung 13b's call).
    old = r13b.ARM_CLASS["grid_test"](r13b.model_config("grid_test", SEED, 50))
    assert sorted(model.prey_cell.tolist()) == np.flatnonzero(old.prey).tolist()
    assert model.prey_cell.tolist() != sorted(model.prey_cell.tolist())
    rng = np.random.default_rng()
    rng.bit_generator.state = _model().food_rng.bit_generator.state
    assert model.food_rng.bit_generator.state == rng.bit_generator.state  # one call, nothing else drawn


def test_births_halve_the_store_and_the_order_of_the_prey():
    model = _model()
    n = model.n_sites
    _away(model)
    _set_prey(model, [10, 20, 30], [20.0, 8.0, 4.0])
    # Nobody moves (no direction call). Births: prey 0 and prey 2 (0.3 is not below 0.3 for prey 1). Their stores
    # become 10 and 2 and the offspring get 10 and 2. Cells: the first offspring on 40, the second on 899 (caught
    # by a predator), the immigrants on 50-54.
    script = Script([1.0, 0.2, 0.9], [0.1, 0.3, 0.29], [40, 899, 50, 51, 52, 53, 54], [0])
    model.food_rng = script
    food = model._draw_food()
    assert script.calls == [("random", 3), ("random", 3), (0, 900, 7), (0, n, 1)] and not script.draws
    assert food[0] == 20.0 and float(food.sum()) == 20.0
    # Grazing: every prey stands alone and the grass is one step's regrowth. The four with room eat g, pay g and
    # keep their store; the immigrants are full, eat nothing and pay g.
    assert model.prey_cell.tolist() == [10, 20, 30, 40, 50, 51, 52, 53, 54]
    assert model.prey_store == pytest.approx([10.0, 8.0, 2.0, 10.0] + [20.0 - G] * 5, abs=1e-12)
    assert model.grass[[10, 20, 30, 40]] == pytest.approx(0.0, abs=1e-12)
    assert model.grass[[50, 51, 52, 53, 54, 899, 0]] == pytest.approx(G)
    c = model.count
    assert (c["born"], c["caught"], c["starved"], c["standing"], c["grazers"], c["grazers_sharing"]) == (2, 1, 0, 9, 9, 0)
    assert c["caught_store"] == 2.0 and c["grass_eaten"] == pytest.approx(4 * G) and c["moves"] == 0
    assert c["store"] == pytest.approx(30.0 + 5 * (20.0 - G)) and c["need_paid"] == pytest.approx(9 * G)
    assert (model.prey_appeared, model.prey_immigrated, model.prey_predator_weighted) == (10, 5, n)
    assert model.food_per_step == 20 and int(model.food_by_strategy.sum()) == 20 and model.food_squared_sum == 400


def test_two_prey_share_a_cells_grass_and_a_nearly_full_prey_leaves_grass():
    model = _model()
    _away(model)
    _set_prey(model, [100, 100, 300], [5.0, 19.0, 19.5])
    model.grass[100] = 6.0
    model.grass[300] = 20.0
    model.food_rng = Script([1.0] * 3, [1.0] * 3, [899] * 5, [0] * 5)   # no moves, no births, immigrants caught
    model._draw_food()
    # Cell 100 holds 6 + g; each prey's share is half of it. The first eats its share; the second has room for 1.
    share = (6.0 + G) / 2
    assert model.prey_store == pytest.approx([5.0 + share - G, 20.0 - G, 20.0 - G], abs=1e-12)
    assert model.grass[100] == pytest.approx(6.0 + G - share - 1.0) and model.grass[300] == pytest.approx(19.5)
    c = model.count
    assert c["grass_eaten"] == pytest.approx(share + 1.0 + 0.5) and (c["grazers"], c["grazers_sharing"]) == (3, 2)
    # Regrowth: 899 cells gain g; cell 300 is at the cap and gains nothing.
    assert c["grass_kept"] == pytest.approx(899 * G) and c["grass_lost"] == pytest.approx(G)
    assert c["caught"] == 5 and c["caught_store"] == 100.0


def test_a_prey_that_is_caught_does_not_graze():
    model = _model()
    n = model.n_sites
    _away(model)
    _set_prey(model, [899, 5], [5.0, 5.0])
    model.grass[899] = 3.0
    model.grass[5] = 3.0
    model.food_rng = Script([1.0] * 2, [1.0] * 2, [700] * 5, [n - 1])
    food = model._draw_food()
    assert food[n - 1] == 20.0 and float(food.sum()) == 20.0        # 20 units whatever the store
    assert model.grass[899] == pytest.approx(3.0 + G) and model.grass[5] == pytest.approx(0.0, abs=1e-12)
    assert model.prey_cell.tolist() == [5] + [700] * 5 and model.count["caught_store"] == 5.0
    assert model.prey_store[0] == pytest.approx(5.0 + 3.0)          # ate 3 + g, paid g
    # The five immigrants share cell 700 but are full: they eat nothing.
    assert model.grass[700] == pytest.approx(G) and model.count["grazers_sharing"] == 5


def test_starvation_at_the_registered_threshold():
    # A prey alone with an empty store on a cell without grass eats g and pays the need. With a need of g it
    # survives at 0. With a need 5e-10 above g its store comes out at -5e-10: within the tolerance, it survives
    # and is set to 0. With 2e-9 above g it dies.
    for extra, survives in ((0.0, True), (5e-10, True), (2e-9, False)):
        model = _model()
        _away(model)
        _set_prey(model, [5], [0.0])
        model.prey_need = G + extra
        model.food_rng = Script([1.0], [1.0], [899] * 5, [0] * 5)
        model._draw_food()
        c = model.count
        assert (len(model.prey_cell) == 1) is survives and c["starved"] == (0 if survives else 1)
        if survives:
            assert model.prey_store.tolist() == [0.0] and c["correction"] == pytest.approx(extra, abs=1e-12)
        else:
            assert c["starved_store"] == pytest.approx(G) and c["correction"] == 0.0 and c["need_paid"] == 0.0
    # Two prey with empty stores sharing a cell without grass each eat g / 2 and die; a third prey between them in
    # the order survives, and the order of the survivors is kept.
    model = _model()
    _away(model)
    _set_prey(model, [5, 6, 5, 7], [0.0, 1.0, 0.0, 3.0])
    model.food_rng = Script([1.0] * 4, [1.0] * 4, [8, 9, 10, 11, 12])
    model._draw_food()
    assert model.prey_cell.tolist() == [6, 7, 8, 9, 10, 11, 12] and model.count["starved"] == 2
    assert model.prey_store[:2] == pytest.approx([1.0, 3.0], abs=1e-12)
    assert model.count["starved_store"] == pytest.approx(G) and model.prey_zero_steps == 0


def test_the_starvation_boundary_is_inclusive():
    # Without regrowth (not the registered rule) a prey with an empty store eats nothing, so its store after the
    # need is exactly minus the need. At exactly -STARVE_TOL it survives; one float below it dies.
    for need, survives in ((m13.STARVE_TOL, True), (float(np.nextafter(m13.STARVE_TOL, 1.0)), False)):
        model = _model()
        _away(model)
        _set_prey(model, [5], [0.0])
        model.regrowth = 0.0
        model.prey_need = need
        model.food_rng = Script([1.0], [1.0], [899] * 5, [0] * 5)
        model._draw_food()
        assert (len(model.prey_cell) == 1) is survives
        assert model.count["correction"] == (m13.STARVE_TOL if survives else 0.0)


def test_capture_goes_by_increasing_cell_and_predators_in_index_order():
    model = _model()
    _away(model)
    model.x[[7, 3]], model.y[[7, 3]] = 1, 2      # cell 32: individuals 3 and 7
    model.x[5], model.y[5] = 0, 10               # cell 10: individual 5
    # Prey in order of appearance: two on cell 32, then one on cell 10. Capture takes cell 10 first (one draw among
    # one predator), then cell 32 (two draws among individuals 3 and 7 in index order: 1 -> 7, 1 -> 7).
    _set_prey(model, [32, 32, 10], [20.0, 1.0, 7.0])
    script = Script([1.0] * 3, [1.0] * 3, [600] * 5, [0], [1, 1])
    model.food_rng = script
    food = model._draw_food()
    assert script.calls == [("random", 3), ("random", 3), (0, 900, 5), (0, 1, 1), (0, 2, 2)] and not script.draws
    assert food[5] == 20.0 and food[7] == 40.0 and food[3] == 0.0 and float(food.sum()) == 60.0
    assert model.count["caught_store"] == 28.0 and model.prey_predator_weighted == 1 + 2 * 2
    assert model.prey_cell.tolist() == [600] * 5 and model.fed_individual_steps == 2


def test_movement_on_a_hand_built_state():
    model = _model()
    _away(model)
    model.x[3], model.y[3] = 0, 1          # individual 3 on cell 1
    # Prey in order of appearance on cells 870 (29,0), 0 (0,0), 31 (1,1), 2 (0,2). Uniforms 0.0, 0.1, 0.2, 0.19:
    # all but the third move (0.2 is not below 0.2). Directions (rung 11a's: 0 = x+1, 1 = x-1, 2 = y+1, 3 = y-1):
    # 870 takes 0 -> (0,0) = cell 0 over the torus edge; 0 takes 2 -> cell 1, onto the predator; 2 takes 3 -> cell 1.
    _set_prey(model, [870, 0, 31, 2], [20.0, 20.0, 20.0, 20.0])
    script = Script([0.0, 0.1, 0.2, 0.19], [0, 2, 3], [1.0] * 4, [600] * 5, [0, 0])
    model.food_rng = script
    food = model._draw_food()
    assert script.calls == [("random", 4), (0, 4, 3), ("random", 4), (0, 900, 5), (0, 1, 2)] and not script.draws
    assert food[3] == 40.0 and float(food.sum()) == 40.0
    assert model.prey_cell.tolist() == [0, 31] + [600] * 5
    c = model.count
    assert (c["move_steps"], c["moves"], c["caught_after_move"], c["caught"]) == (4, 3, 2, 2)


def test_no_draws_for_prey_without_prey_and_the_first_zero_step_is_recorded():
    model = _model()
    _away(model)
    _set_prey(model, [], [])
    script = Script([899] * 5, [0] * 5)   # no uniforms; the 5 immigrants land on the predators' cell
    model.food_rng = script
    food = model._draw_food()
    assert script.calls == [(0, 900, 5), (0, model.n_sites, 5)] and float(food.sum()) == 100.0
    assert model.count["caught"] == 5 and len(model.prey_cell) == 0 and model.prey_store.shape == (0,)
    assert model.prey_first_zero_step == model.step_index and model.prey_zero_steps == 1
    assert model.prey_standing_min == 0 and model.count["grass_kept"] == pytest.approx(2000.0)


def test_any_number_of_prey_may_stand_on_a_cell():
    model = _model()
    _away(model)
    _set_prey(model, [5] * 30, [20.0] * 30)
    model.food_rng = Script([1.0] * 30, [1.0] * 30, [5] * 5)
    model._draw_food()
    assert model.prey_cell.tolist() == [5] * 35 and model.count["starved"] == 0
    assert model.count["grazers_sharing"] == 35


def test_the_balances_hold_and_occupied_cells_are_emptied_every_step():
    model = _model("local_test")
    food = model._draw_food

    def _draw_food():
        out = food()
        cell = model.x * 30 + model.y  # the positions of the food phase
        assert not np.isin(model.prey_cell, cell).any()
        return out

    model._draw_food = _draw_food
    for _ in range(60):
        model.step()
        c = model.count
        assert model.prey_appeared == c["caught"] + c["starved"] + len(model.prey_cell)
        assert model.prey_appeared == 100 + c["born"] + model.prey_immigrated
        assert ((model.prey_store >= 0.0) & (model.prey_store <= 20.0)).all()
        assert 0.0 <= float(model.grass.min()) and float(model.grass.max()) <= 20.0
    c = model.count
    assert c["steps"] == 60 and model.prey_immigrated == 300 and 0 < c["caught"] and 0 < c["grass_eaten"]
    assert int(model.food_by_strategy.sum()) == 20 * c["caught"]
    assert c["grass_kept"] + c["grass_lost"] == pytest.approx(2000 * 60)
    assert c["grass_kept"] + c["grass_floor"] == pytest.approx(c["grass_eaten"] + float(model.grass.sum()))
    assert 2000.0 + 20 * 300 + c["grass_eaten"] - c["caught_store"] - c["starved_store"] - c["need_paid"] \
        + c["correction"] == pytest.approx(float(model.prey_store.sum()))
    assert c["need_paid"] == pytest.approx(G * c["standing"]) and c["grazers"] == c["starved"] + c["standing"]


def test_only_the_food_stream_is_used():
    model = _model("local_shuffled")
    state = lambda g: json.dumps(g.bit_generator.state, default=str)  # noqa: E731
    others = [state(g) for g in (model.rng, model.space_rng, model.shuffle_rng)]
    food_before = state(model.food_rng)
    model._draw_food()
    assert others == [state(g) for g in (model.rng, model.space_rng, model.shuffle_rng)]
    assert state(model.food_rng) != food_before


@pytest.mark.parametrize("change", [
    lambda m: m.prey_store.__setitem__(0, -0.5),
    lambda m: m.prey_store.__setitem__(0, 20.5),
    lambda m: m.prey_store.__setitem__(0, float("nan")),
    lambda m: m.prey_cell.__setitem__(0, 900),
    lambda m: m.prey_cell.__setitem__(0, -1),
    lambda m: setattr(m, "prey_cell", m.prey_cell.astype(float)),
    lambda m: setattr(m, "prey_store", m.prey_store[:-1]),
    lambda m: (setattr(m, "prey_cell", m.prey_cell[:-1]), setattr(m, "prey_store", m.prey_store[:-1])),
    lambda m: (setattr(m, "prey_cell", np.append(m.prey_cell, 3)),   # a prey that never appeared
               setattr(m, "prey_store", np.append(m.prey_store, 1.0))),
    lambda m: m.grass.__setitem__(0, -0.1),
    lambda m: m.grass.__setitem__(0, 20.1),
    lambda m: setattr(m, "grass", m.grass[:-1]),
])
def test_an_invalid_incoming_state_stops_the_run(change):
    model = _model()
    change(model)
    with pytest.raises(RuntimeError, match="before the food phase"):
        model._draw_food()


def test_a_broken_balance_stops_the_run(monkeypatch):
    model = _model()

    class Leaky:  # captures that hand out one catch too many
        def __getattr__(self, name):
            return getattr(np, name)

        class add:
            @staticmethod
            def at(target, index, value):
                np.add.at(target, index, value + 1)

    with monkeypatch.context() as m:
        m.setattr(m13, "np", Leaky())
        with pytest.raises(RuntimeError, match="prey balance"):
            model._draw_food()
    model = _model()
    model.regrowth = 5.0             # more regrowth than F per step
    with pytest.raises(RuntimeError, match="grass balance"):
        model._draw_food()
    model = _model()
    model.prey_need = -30.0          # stores above the cap
    with pytest.raises(RuntimeError, match="prey stores"):
        model._draw_food()
    for name, value in (("PREY_BOUND", 104), ("PREY_ENERGY_BOUND", 2_050.0)):
        model = _model()
        with monkeypatch.context() as m:
            m.setattr(m13, name, value)
            with pytest.raises(RuntimeError, match="prey stores|before the food phase"):
                for _ in range(120):   # the prey pass both values on their way to the early peak
                    model.step()
        assert (m10.N_MAX, m10.ENERGY_MAX) == (8_000, 200_000.0)


def test_a_mover_at_another_distance_stops_the_run(monkeypatch):
    for directions in ([(2, 0), (-2, 0), (0, 2), (0, -2)], [(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        model = _model()
        monkeypatch.setattr(m13, "DIRECTIONS", np.array(directions, dtype=np.int64))
        with pytest.raises(RuntimeError, match="prey movement"):
            for _ in range(5):
                model._draw_food()


def test_all_four_directions_wrap_on_the_torus():
    for start, direction, end in ((0, 1, 870), (0, 3, 29), (899, 0, 29), (899, 2, 870), (435, 0, 465), (435, 1, 405),
                                  (435, 2, 436), (435, 3, 434)):
        model = _model()
        model.x[:] = 20
        model.y[:] = 20
        _set_prey(model, [start], [20.0])
        model.food_rng = Script([0.0], [direction], [1.0], [420] * 5)   # cell 420 = (14, 0): empty
        model._draw_food()
        assert model.prey_cell.tolist() == [end] + [420] * 5, (start, direction)


def test_capture_uses_the_positions_after_the_move_and_before_deaths_and_births():
    model = _model("local_test")
    order, seen = [], {}
    move, food, demo = model._move, model._draw_food, model._demography

    def _move():
        order.append("move")
        move()
        seen["cell_after_move"] = (model.x * 30 + model.y).copy()

    def _draw_food():
        order.append("food")
        seen["cell_at_food"] = (model.x * 30 + model.y).copy()
        seen["n_at_food"] = model.n_sites
        return food()

    def _demography():
        order.append("demography")
        demo()

    model._move, model._draw_food, model._demography = _move, _draw_food, _demography
    for _ in range(40):
        order.clear()
        n_before = model.n_sites
        model.step()
        assert order == ["move", "food", "demography"]
        assert np.array_equal(seen["cell_at_food"], seen["cell_after_move"]) and seen["n_at_food"] == n_before
    assert model.births_total + model.deaths_total > 0 and model.count["steps"] == 40


def test_the_late_window_excludes_earlier_steps():
    model = _model(steps=10_000 + 8)  # the late window is the last 10,000 steps
    keys = (*m13.INT_COUNTERS, *m13.FLOAT_COUNTERS)
    per_step = {k: [] for k in keys}
    for _ in range(20):
        before = dict(model.count)
        model.step()
        for k in keys:
            per_step[k].append(model.count[k] - before[k])
    assert model.count["steps"] == 20 and model.count_late["steps"] == 12
    for k in keys:
        assert model.count_late[k] == pytest.approx(sum(per_step[k][8:]), rel=1e-12, abs=1e-12), k
    assert model.count_late["caught"] < model.count["caught"]
    assert model.count_late["grass_kept"] < model.count["grass_kept"]


# --- the bounds -----------------------------------------------------------------------------------------------------


def test_the_bounds_are_swapped_only_during_demography():
    model = _model()
    seen = {}
    target = type(model).__mro__[2]   # rung 11b's class, below this rung's mixin
    assert target is r11b.ARM_CLASS["grid_test"]
    own = "_demography" in vars(target)
    base = target._demography

    def spy(self):
        seen["inside"] = (m10.N_MAX, m10.ENERGY_MAX)
        return base(self)

    target._demography = spy
    try:
        model.step()
    finally:
        if own:
            target._demography = base
        else:
            del target._demography
    assert seen["inside"] == (m13.N_BOUND, m13.ENERGY_BOUND)
    assert (m10.N_MAX, m10.ENERGY_MAX) == (8_000, 200_000.0)


def test_a_total_store_above_rung_10s_bound_is_accepted_and_one_above_this_rungs_is_not():
    model = _model()
    model.store[:] = 150.0   # 300,000 in total: above rung 10's 200,000
    model.step()
    assert model.extinct_step is None and model.store_total_max > 200_000.0
    model = _model()
    model.store[:] = 200_000.0  # 400,000,000 in total: above this rung's bound
    with pytest.raises(RuntimeError):
        model.step()
    assert (m10.N_MAX, m10.ENERGY_MAX) == (8_000, 200_000.0)   # restored after the error as well


# --- runs -----------------------------------------------------------------------------------------------------------


def relax(monkeypatch, row):
    reg = {**r13.REGISTERED[row["arm"]]}
    for key in reg:
        reg[key] = row[key]
    monkeypatch.setitem(r13.REGISTERED, row["arm"], reg)


@pytest.fixture(scope="module")
def short_rows():
    return {arm: r13.run_arm(arm, SEED, SHORT) for arm in r13.ARMS}


def test_short_rows_validate(monkeypatch, short_rows):
    for arm, row in short_rows.items():
        assert row["food_source"] == "prey_grass" and row["move_probability"] == 0.2
        assert row["prey_move_probability"] == 0.2 and 0.1 < row["prey_move_share"] < 0.3
        assert 0 < row["prey_caught_after_move_total"] < row["prey_moves_total"] < row["prey_move_steps"]
        assert row["prey_move_steps"] == 100 + row["prey_standing_sum"] - row["prey_standing_final"]
        assert (row["prey_birth_rate"], row["prey_immigrants"], row["prey_start"]) == (0.3, 5, 100)
        assert (row["grass_cap"], row["prey_store_cap"], row["prey_need_cells"]) == (20.0, 20.0, 1)
        assert row["prey_need"] == row["grass_regrowth_per_cell"] == G
        assert row["model_class"] == r13.REGISTERED_CLASS[arm] and row["extinct_step"] == ""
        relax(monkeypatch, row)
        r13.validate_row(row, SHORT)
        json.dumps(row)
        assert row["prey_food_steps"] == SHORT and row["prey_immigrated_total"] == 5 * SHORT
        assert row["prey_appeared_total"] == 100 + row["prey_born_total"] + 5 * SHORT
        assert row["prey_appeared_total"] == row["prey_caught_total"] + row["prey_starved_total"] \
            + row["prey_standing_final"]
        assert row["food_units_total"] == 20 * row["prey_caught_total"]
        assert row["predators_per_prey_caught"] >= 1.0 and 0.0 < row["fed_share"] < 0.5
        assert 0 < row["prey_starved_total"] and 0.0 < row["prey_starved_store_mean"] < G
        assert 0.0 < row["prey_caught_store_mean"] < 20.0 and 0.0 < row["prey_store_mean"] < 20.0
        assert 0.0 < row["prey_grazers_sharing_share"] < 1.0 and 0.0 < row["grass_standing_mean"] < 18_000.0
        assert row["grass_potential_total"] == 2000 * SHORT and row["prey_standing_max"] > 100
        assert 200_000.0 <= row["store_total_max"] <= m13.ENERGY_BOUND
    assert short_rows["local_test"]["newborn_position_checks"] == short_rows["local_test"]["births_total"] > 0
    assert short_rows["grid_test"]["newborn_position_checks"] == 0
    assert (r11a.REGISTERED_N_MAX, r11a.REGISTERED_ENERGY_MAX) == (8_000, 200_000.0)


def test_registered_metadata_is_checked(monkeypatch, short_rows):
    row = short_rows["local_test"]
    with pytest.raises(RuntimeError, match="registered"):  # a short horizon is not the registration
        r13.validate_row(row)
    with pytest.raises(RuntimeError, match="config_fingerprint"):  # the fingerprint covers the horizon
        r13.validate_row(row, SHORT)
    relax(monkeypatch, row)
    r13.validate_row(row, SHORT)
    for key, value in (("catch_size", 10), ("food_source", "prey_births_move"), ("model_class", "PreyMoveLocalTest"),
                       ("prey_move_probability", 0.5), ("move_probability", 0.05), ("grid_side", 31),
                       ("prey_birth_rate", 1.0), ("prey_immigrants", 0), ("prey_start", 450), ("grass_cap", 10.0),
                       ("grass_cap", 20), ("prey_store_cap", 10.0), ("prey_need_cells", 2)):
        with pytest.raises(RuntimeError, match=key):
            r13.validate_row({**row, key: value}, SHORT)


@pytest.mark.parametrize("arm", ["local_shuffled", "grid_test"])
def test_a_run_reproduces_the_pilot_on_the_same_seed(arm):
    """The pilot screen's rule at a need of 1 g and the registered model give the same run. The pilot ran with
    rung 10's bounds lifted and with only the count balance of prey checked; the registered checks, bounds and
    accounting have their own tests here."""
    steps = 150
    cfg = r13.model_config(arm, 14990, steps)
    mine = r13.ARM_CLASS[arm](cfg)
    for _ in range(steps):
        mine.step()
    old = (m10.N_MAX, m10.ENERGY_MAX)
    try:
        m10.N_MAX, m10.ENERGY_MAX = m13.N_BOUND, m13.ENERGY_BOUND
        pilot = screen.CLASSES[arm, 1](r11b.model_config(arm, 14990, steps))
        for _ in range(steps):
            pilot.step()
    finally:
        m10.N_MAX, m10.ENERGY_MAX = old
    assert np.array_equal(mine.prey_cell, pilot.prey_cell) and np.array_equal(mine.prey_store, pilot.prey_store)
    assert np.array_equal(mine.grass, pilot.grass) and np.array_equal(mine.store, pilot.store)
    assert np.array_equal(mine.strategy, pilot.strategy) and mine.n_sites == pilot.n_sites
    assert (mine.count["caught"], mine.count["starved"], mine.prey_appeared) == (pilot.caught, pilot.starved,
                                                                                 pilot.appeared)
    assert (mine.prey_standing_max, mine.prey_standing_max_step) == (pilot.prey_max, pilot.prey_max_step)
    assert mine.births_total == pilot.births_total and mine.deaths_total == pilot.deaths_total
    assert mine.moves_total == pilot.moves_total and mine.gives_total == pilot.gives_total
    assert mine.food_rng.bit_generator.state == pilot.food_rng.bit_generator.state


@pytest.mark.parametrize("arm", ["local_test", "grid_shuffled"])
def test_a_row_reproduces_the_pilots_row_on_the_same_seed(arm):
    """The endpoint fields and the late-window diagnostics that the pilot reported, from the registered runner."""
    steps = 10_000 + 150   # 150 steps before the late window
    mine = r13.run_arm(arm, 14990, steps)
    old = (m10.N_MAX, m10.ENERGY_MAX)
    try:
        pilot = screen.job((arm, 1, 14990, steps))   # lifts rung 10's bounds in this process
    finally:
        m10.N_MAX, m10.ENERGY_MAX = old
    for key in ("final_mean_cooperation_rate", "final_reciprocal_strategy_frequency", "final_ALLD_frequency",
                "final_ALLC_frequency", "n_before_mean_late", "n_before_min", "n_before_max", "fam_r_pair_steps",
                "retention", "unpaired_share", "turnovers", "share_history", "pooled_cooperation_last_1000"):
        assert mine[key] == pilot[key], key
    late = pilot["late"]
    assert (pilot["extinct"], pilot["n_end"]) == (None, mine["n_after_final"]) and mine["extinct_step"] == ""
    assert (pilot["prey_extinct"], pilot["prey_min"], pilot["prey_max"], pilot["prey_max_step"]) == (
        mine["prey_first_zero_step"] if mine["prey_first_zero_step"] != "" else None, mine["prey_standing_min"],
        mine["prey_standing_max"], mine["prey_standing_max_step"])
    assert late["steps"] == mine["prey_late_steps"] == 10_000
    for theirs, ours in (("caught", "prey_caught_late"), ("standing", "prey_standing_sum_late"),
                         ("born", "prey_born_late"), ("lost", "prey_starved_late"),
                         ("multi", "prey_grazers_sharing_late"), ("grazers", "prey_grazers_late"),
                         ("grass", "grass_standing_sum_late"), ("eaten", "grass_eaten_late"),
                         ("store", "prey_store_sum_late"), ("caught_store", "prey_caught_store_late")):
        assert late[theirs] == mine[ours], theirs


def test_prey_differ_from_rung_13c_on_the_same_seed():
    grass = r13.run_arm("grid_test", SEED, 100)
    crowd = r13c.run_arm("grid_test", SEED, 100)
    assert grass["prey_starved_total"] > 0 and "prey_starved_total" not in crowd and "prey_lost_total" not in grass
    assert (grass["prey_caught_total"], grass["prey_born_total"]) != (crowd["prey_caught_total"],
                                                                      crowd["prey_born_total"])


def test_repeatability():
    a = r13.run_arm("local_shuffled", 17320, 200)
    b = r13.run_arm("local_shuffled", 17320, 200)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_a_run_in_which_the_predators_die_out_meets_no_endpoint_and_validates(monkeypatch):
    """Without prey at the start and without immigrants (not the registered rule) no prey ever stands and the
    predators starve."""
    monkeypatch.setitem(r13.PREY_KEYS, "prey_immigrants", 0)
    monkeypatch.setitem(r13.PREY_KEYS, "prey_start", 0)
    row = r13.run_arm("grid_shuffled", SEED, 400)
    assert row["extinct_step"] != "" and row["final_threshold_success"] == 0 and row["final_e2_success"] == 0
    assert row["prey_first_zero_step"] == 0 and row["prey_immigrated_total"] == 0 and row["prey_caught_total"] == 0
    assert row["prey_store_mean"] == "" and row["prey_starved_store_mean"] == "" and row["prey_move_share"] == ""
    assert row["prey_caught_store_mean"] == "" and row["prey_grazers_sharing_share"] == ""
    relax(monkeypatch, row)
    r13.validate_row(row, 400)
    assert row["n_after_final"] == 0
    with pytest.raises(RuntimeError, match="extinction status"):  # an extinct run relabelled as surviving
        r13.validate_row({**row, "extinct_step": ""}, 400)


def test_zero_prey_followed_by_recovery_validates(monkeypatch, short_rows):
    rows = [r for r in short_rows.values() if r["prey_first_zero_step"] != ""]
    assert rows, "no short row had a step without prey"
    for row in rows:
        assert row["prey_standing_min"] == 0 and row["prey_zero_steps"] >= 1 and row["prey_standing_final"] > 0
        relax(monkeypatch, row)
        r13.validate_row(row, SHORT)


def _both(r, stem, delta):
    """Change a whole-run total and its late total together (a short row lies wholly in the late window)."""
    r[f"{stem}_total"] += delta
    r[f"{stem}_late"] += delta


@pytest.mark.parametrize("change", [
    lambda r: r.update(prey_caught_total=r["prey_caught_total"] + 1),
    lambda r: r.update(prey_appeared_total=r["prey_appeared_total"] + 100),
    lambda r: r.update(prey_standing_final=r["prey_standing_final"] + 1),
    lambda r: r.update(prey_standing_final=-1),
    lambda r: r.update(prey_starved_total=r["prey_starved_total"] + 1),
    lambda r: r.update(prey_born_total=r["prey_born_total"] + 1),
    lambda r: r.update(prey_immigrated_total=r["prey_immigrated_total"] + 5),
    lambda r: r.update(prey_caught_total=float(r["prey_caught_total"])),
    lambda r: r.update(food_units_total=r["food_units_total"] + 20),
    lambda r: r.update(food_units_TFT=r["food_units_TFT"] + 20, food_units_ALLD=r["food_units_ALLD"] - 20),
    lambda r: r.update(prey_food_steps=r["prey_food_steps"] - 1),
    lambda r: r.update(prey_value=10),
    lambda r: r.update(prey_cells=899),
    lambda r: r.update(prey_need=2 * r["prey_need"]),
    lambda r: r.update(grass_regrowth_per_cell=1.0),
    lambda r: r.update(grass_potential_total=r["grass_potential_total"] + 2000),
    # movement
    lambda r: r.update(prey_moves_total=r["prey_moves_total"] + 1),
    lambda r: r.update(prey_moves_late=r["prey_moves_late"] - 1),          # late = whole run in a short row
    lambda r: r.update(prey_move_steps=r["prey_move_steps"] + 1, prey_move_steps_late=r["prey_move_steps"] + 1,
                       prey_move_share=r["prey_moves_total"] / (r["prey_move_steps"] + 1),
                       prey_move_share_late=r["prey_moves_total"] / (r["prey_move_steps"] + 1)),
    lambda r: r.update(prey_caught_after_move_late=r["prey_caught_after_move_late"] + 1),
    lambda r: r.update(prey_caught_after_move_total=-1),
    lambda r: r.update(prey_move_share=0.2),
    lambda r: r.update(prey_move_probability=1.0),
    # rates
    lambda r: r.update(units_caught_per_step=2000.0),
    lambda r: r.update(prey_caught_per_step_late=100.0),
    lambda r: r.update(prey_born_per_step=0.0),
    lambda r: r.update(prey_starved_per_step=0.0),
    lambda r: r.update(prey_standing_mean=0.0),
    lambda r: r.update(prey_store_mean=20.0),
    lambda r: r.update(prey_caught_store_mean_late=0.0),
    lambda r: r.update(prey_starved_store_mean=""),
    lambda r: r.update(prey_grazers_sharing_share=0.0),
    lambda r: r.update(grass_standing_mean=0.0),
    lambda r: r.update(grass_eaten_per_step_late=0.0),
    lambda r: r.update(grass_lost_per_step=0.0),
    lambda r: r.update(food_per_individual_step_TFT=1.0),
    lambda r: r.update(fed_share=0.5),
    lambda r: r.update(predators_per_prey_caught=1.0),
    lambda r: r.update(prey_predator_weighted=r["prey_caught_total"] - 1,
                       predators_per_prey_caught=(r["prey_caught_total"] - 1) / r["prey_caught_total"]),
    lambda r: r.update(prey_caught_late=r["prey_caught_total"] + 5),
    lambda r: r.update(prey_born_late=r["prey_born_late"] - 1),
    lambda r: r.update(prey_starved_late=r["prey_starved_late"] + 1),
    # standing prey
    lambda r: r.update(prey_standing_max=m13.PREY_BOUND + 1),
    lambda r: r.update(prey_standing_max=r["prey_standing_final"] - 1 if r["prey_standing_final"] > 100 else 99),
    lambda r: r.update(prey_standing_min=r["prey_standing_final"] + 1 if r["prey_standing_final"] < 100 else 101),
    lambda r: r.update(prey_standing_max_step=-1),
    lambda r: r.update(prey_standing_max_step=SHORT),
    lambda r: r.update(prey_standing_max_step=3.0),
    lambda r: r.update(prey_first_zero_step="" if r["prey_first_zero_step"] != "" else 3),
    lambda r: r.update(prey_zero_steps=SHORT + 1),
    lambda r: r.update(prey_first_zero_step=SHORT),
    # grazing counts
    lambda r: _both(r, "prey_grazers", 1),
    lambda r: r.update(prey_grazers_sharing_total=r["prey_grazers_total"] + 2,
                       prey_grazers_sharing_late=r["prey_grazers_total"] + 2,
                       prey_grazers_sharing_share=(r["prey_grazers_total"] + 2) / r["prey_grazers_total"],
                       prey_grazers_sharing_share_late=(r["prey_grazers_total"] + 2) / r["prey_grazers_total"]),
    lambda r: r.update(prey_grazers_sharing_total=1, prey_grazers_sharing_late=1,
                       prey_grazers_sharing_share=1 / r["prey_grazers_total"],
                       prey_grazers_sharing_share_late=1 / r["prey_grazers_total"]),
    lambda r: r.update(prey_grazers_sharing_late=r["prey_grazers_sharing_late"] - 2),
    # grass
    lambda r: _both(r, "grass_kept", 50.0),
    lambda r: _both(r, "grass_lost", 50.0),
    lambda r: _both(r, "grass_eaten", 50.0),
    lambda r: (_both(r, "grass_kept", 50.0), _both(r, "grass_lost", -50.0)),
    lambda r: (_both(r, "grass_kept", 50.0), _both(r, "grass_lost", -50.0), _both(r, "grass_eaten", 50.0)),
    lambda r: r.update(grass_standing_final=r["grass_standing_final"] + 50.0),
    lambda r: r.update(grass_standing_final=18_001.0),
    lambda r: r.update(grass_standing_sum=18_000.0 * SHORT + 1.0, grass_standing_sum_late=18_000.0 * SHORT + 1.0,
                       grass_standing_mean=18_000.0 + 1 / SHORT, grass_standing_mean_late=18_000.0 + 1 / SHORT),
    lambda r: r.update(grass_standing_sum_late=r["grass_standing_sum_late"] - 1.0),
    lambda r: r.update(grass_eaten_late=r["grass_eaten_late"] + 1.0),
    lambda r: r.update(grass_eaten_total=int(r["grass_eaten_total"])),
    lambda r: r.update(grass_kept_total=float("nan")),
    lambda r: _both(r, "grass_floor", 1.0),
    lambda r: r.update(grass_residual_max=1e-3),
    lambda r: r.update(grass_cap=10.0),
    # prey stores
    lambda r: r.update(prey_store_final=r["prey_store_final"] + 5.0),
    lambda r: r.update(prey_store_final=20.0 * r["prey_standing_final"] + 1.0),
    lambda r: _both(r, "prey_caught_store", 5.0),
    lambda r: _both(r, "prey_starved_store", 5.0),
    lambda r: _both(r, "prey_need_paid", 5.0),
    lambda r: (_both(r, "prey_need_paid", 5.0), _both(r, "prey_caught_store", -5.0)),
    lambda r: (_both(r, "prey_starved_store", 10_000.0), _both(r, "prey_caught_store", -10_000.0)),
    lambda r: _both(r, "prey_correction", 1.0),
    lambda r: r.update(prey_store_sum=20.0 * r["prey_standing_sum"] + 1.0,
                       prey_store_sum_late=20.0 * r["prey_standing_sum"] + 1.0,
                       prey_store_mean=20.0 + 1.0 / r["prey_standing_sum"],
                       prey_store_mean_late=20.0 + 1.0 / r["prey_standing_sum"]),
    lambda r: r.update(prey_store_sum_late=r["prey_store_sum_late"] - 1.0),
    lambda r: r.update(prey_store_sum_max=1_000.0),
    lambda r: r.update(prey_store_sum_max=200_000.0),
    lambda r: r.update(prey_store_residual_max=1e-3),
    lambda r: r.update(prey_birth_residual_max=-1e-6),
    lambda r: r.update(grass_residual_max=-1e-9),
    lambda r: _both(r, "prey_correction", -1e-7),
    lambda r: r.update(prey_store_sum_max=-1e-6),
    lambda r: r.update(prey_birth_residual_max=1e-3),
    lambda r: r.update(prey_store_cap=10.0),
    # A surviving run relabelled extinct, with both endpoints set to zero.
    lambda r: r.update(extinct_step=SHORT, final_threshold_success=0, final_e2_success=0),
    lambda r: r.update(fed_individual_steps=1, fed_share=1 / r["individual_steps_total"]),
    lambda r: r.update(store_total_max=400_000_000.0),
    lambda r: r.update(store_total_max=1_000.0),
    lambda r: r.update(store_total_max=250_000),
    lambda r: r.update(n_before_max=14_000_000),
    lambda r: r.update(stable_share_entries=1),
    lambda r: r.update(fam_r_pair_steps=0.5),
    lambda r: r.update(final_e2_success=1 - r["final_e2_success"]),
    lambda r: r.update(birth_placement="random"),
    lambda r: r.update(source_reads=0),
    lambda r: r.update(retention=1.5),
    lambda r: r.update(arm="local_allc"),
])
def test_validator_rejects(monkeypatch, short_rows, change):
    row = copy.deepcopy(short_rows["local_shuffled"])
    relax(monkeypatch, row)
    r13.validate_row(row, SHORT)
    change(row)
    with pytest.raises(RuntimeError):
        r13.validate_row(row, SHORT)
    assert (r11a.REGISTERED_N_MAX, r11a.REGISTERED_ENERGY_MAX) == (8_000, 200_000.0)


def test_validate_needs_every_arm_and_seed_once(monkeypatch, short_rows):
    monkeypatch.setattr(r13, "SEEDS", [SEED])
    for row in short_rows.values():
        relax(monkeypatch, row)
    rows = list(short_rows.values())
    r13.validate(rows, SHORT)
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        r13.validate(rows[:-1], SHORT)
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        r13.validate(rows + rows[:1], SHORT)
    with pytest.raises(RuntimeError, match="non-integer seed"):
        r13.validate([{**rows[0], "seed": float(SEED)}, *rows[1:]], SHORT)


def test_run_all_writes_outputs_only_for_a_valid_batch(monkeypatch, tmp_path, short_rows):
    monkeypatch.setattr(r13, "SEEDS", [SEED])
    monkeypatch.setattr(r13, "check_setup", lambda: None)
    monkeypatch.setattr(r13, "STEPS", SHORT)
    for row in short_rows.values():
        relax(monkeypatch, row)
    rows = {(r["arm"], r["seed"]): {**copy.deepcopy(r), "wall_seconds": 0.0} for r in short_rows.values()}
    good = lambda f, tasks: (rows[t] for t in tasks)  # noqa: E731
    met, reading, e1, e2, out = r13.run_all(good, "abc", tmp_path / "ok")
    assert sorted(p.name for p in (tmp_path / "ok").iterdir()) == ["rung13d_partial.jsonl", "rung13d_replicates.csv",
                                                                   "rung13d_row_log.jsonl"]
    assert [r["arm"] for r in out] == list(r13.ARMS) and isinstance(met, bool) and reading
    header = (tmp_path / "ok" / "rung13d_replicates.csv").read_text().splitlines()[0].split(",")
    assert "prey_born_total" in header and "prey_starved_total" in header and "grass_eaten_total" in header
    assert "prey_store_mean_late" in header and "family_log" not in header
    for field, message in (("prey_caught_total", "prey balance"), ("grass_eaten_total", "grass balance"),
                           ("prey_starved_store_total", "prey stores")):
        bad_rows = copy.deepcopy(rows)
        bad_rows[("local_test", SEED)][field] += 10
        bad = lambda f, tasks: (bad_rows[t] for t in tasks)  # noqa: E731
        with pytest.raises(RuntimeError, match=message):
            r13.run_all(bad, "abc", tmp_path / field)
        assert sorted(p.name for p in (tmp_path / field).iterdir()) == ["rung13d_partial.jsonl"]
    short = lambda f, tasks: (rows[t] for t in list(tasks)[:-1])  # noqa: E731
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        r13.run_all(short, "abc", tmp_path / "short")
    assert sorted(p.name for p in (tmp_path / "short").iterdir()) == ["rung13d_partial.jsonl"]


def test_registered_tasks_cover_every_arm_and_seed_once():
    tasks = r13.registered_tasks()
    assert len(tasks) == len(set(tasks)) == 400 and set(tasks) == {(a, s) for a in r13.ARMS for s in r13.SEEDS}


def test_a_row_with_early_and_late_steps_validates(monkeypatch):
    """The short rows lie wholly inside the late window; this one has 300 steps before it."""
    steps = 10_000 + 300
    row = r13.run_arm("local_shuffled", SEED, steps)
    assert row["prey_late_steps"] == 10_000 and row["prey_food_steps"] == steps
    for stem in (*r13.INT_PAIRS, "grass_eaten", "grass_kept", "grass_lost", "prey_caught_store",
                 "prey_starved_store", "prey_need_paid"):
        assert 0 < row[f"{stem}_late"] < row[f"{stem}_total"], stem
    assert 0 < row["prey_move_steps_late"] < row["prey_move_steps"]
    assert 0 < row["prey_store_sum_late"] < row["prey_store_sum"]
    assert 0 < row["grass_standing_sum_late"] < row["grass_standing_sum"]
    relax(monkeypatch, row)
    r13.validate_row(row, steps)
    for change in (lambda r: r.update(prey_move_steps_late=r["prey_move_steps_late"] + m13.PREY_BOUND + 1),
                   lambda r: r.update(prey_move_steps_late=r["prey_standing_sum_late"] - r["prey_standing_final"] - 1),
                   lambda r: r.update(prey_moves_late=r["prey_moves_total"] + 1),
                   lambda r: r.update(prey_caught_after_move_late=r["prey_caught_after_move_total"] + 1),
                   lambda r: r.update(prey_grazers_late=r["prey_grazers_late"] + 1),
                   lambda r: r.update(prey_starved_late=r["prey_starved_total"] + 1),
                   lambda r: r.update(grass_eaten_late=r["grass_eaten_total"] + 1.0),
                   lambda r: r.update(grass_kept_late=2000.0 * 10_000 + 1.0),
                   lambda r: r.update(prey_need_paid_late=r["prey_need_paid_late"] + 5.0),
                   lambda r: r.update(prey_caught_store_late=r["prey_caught_store_total"] + 1.0),
                   lambda r: r.update(prey_store_sum_late=r["prey_store_sum"] + 1.0),
                   # late regrowth that is missing: kept + lost must be F per late step
                   lambda r: r.update(grass_kept_late=0.0),
                   lambda r: r.update(grass_lost_late=0.0, grass_lost_per_step_late=0.0),
                   lambda r: r.update(grass_kept_late=r["grass_kept_late"] - 50.0)):
        bad = copy.deepcopy(row)
        change(bad)
        with pytest.raises(RuntimeError):
            r13.validate_row(bad, steps)
