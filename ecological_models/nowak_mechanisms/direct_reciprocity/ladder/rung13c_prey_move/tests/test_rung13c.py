"""Tests for rung 13c (prey that move, on rung 13b's rule). Unregistered seeds only."""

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
from ...rung12_grass import screen as screen12
from ...rung13a_prey import run as r13a
from ...rung13b_prey_births import model as m13b
from ...rung13b_prey_births import run as r13b
from ...rung13b_prey_births import screen as screen13b
from .. import model as m13
from .. import run as r13
from .. import screen

SHORT = 300
SEED = 17218
PREY = {"food_source": "prey_births_move", "prey_birth_rate": 0.3, "prey_immigrants": 5, "prey_start": 100,
        "prey_move_probability": 0.2}


def _counts(gt, gs, lt, ls, gs2=None, ls2=None):
    e1 = {"grid_test": gt, "grid_shuffled": gs, "local_test": lt, "local_shuffled": ls}
    e2 = {"grid_test": gt, "grid_shuffled": gs if gs2 is None else gs2, "local_test": lt,
          "local_shuffled": ls if ls2 is None else ls2}
    return e1, e2


# --- registration ---------------------------------------------------------------------------------------------------


def test_arms_differ_from_rung13b_only_in_the_movement_of_prey():
    assert r13.ARMS == ("grid_test", "grid_shuffled", "local_test", "local_shuffled")
    for arm in r13.ARMS:
        cls = r13.ARM_CLASS[arm]
        assert cls.__mro__[1] is m13.PreyMoveMixin and cls.__mro__[2] is r13b.ARM_CLASS[arm]
        assert cls.__mro__[3] is m13b.PreyBirthsMixin and cls.__mro__[4] is r11b.ARM_CLASS[arm]
        assert cls.__name__ == r13.REGISTERED_CLASS[arm] and cls.birth_placement == r11b.PLACEMENT[arm]
        assert r13.FROZEN[arm] == {**r11b.FROZEN[arm], **PREY} == {**r13b.FROZEN[arm], **PREY}
        new, old = r13.model_config(arm, 17200), r13b.model_config(arm, 17200)
        assert new.keys() - old.keys() == {"prey_move_probability"}
        assert {k for k in old if new[k] != old[k]} == {"food_source"}
        assert new["move_probability"] == 0.2 and new["catch_size"] == 20 and new["grid_side"] == 30
        assert new["prey_move_probability"] == new["move_probability"]
        reg_new, reg_old = r13.REGISTERED[arm], r13b.REGISTERED[arm]
        assert {k for k in reg_new if reg_new[k] != reg_old.get(k)} == {
            "food_source", "prey_move_probability", "model_class", "config_fingerprint"}
    assert (r13.STEPS, r13.N_START, r13.TEST_PASS_MIN, r13.CONTROL_PASS_MAX) == (50_000, 2000, 80, 20)
    assert r13.PREY_KEYS == PREY and (m13.ENERGY_BOUND, m13.N_BOUND) == (3_610_000.0, 144_400)
    assert m13.ENERGY_BOUND == 20 * (900 + 900 + 5) / 0.01 and m13.N_BOUND == m13.ENERGY_BOUND / 25


def test_seeds_are_fresh():
    assert r13.SEEDS == list(range(2000, 2100))
    assert not set(r13.SEEDS) & (set(r13b.SEEDS) | set(r13a.SEEDS) | set(r12g.SEEDS) | set(r11c.SEEDS) | set(r11b.SEEDS)
                                 | set(r11a.SEEDS))
    pilots = {s for mod in (screen, screen13b, screen12) for _, seeds in mod.MODES.values() for s in seeds}
    assert not set(r13.SEEDS) & pilots and SEED not in pilots


def test_earlier_rungs_are_unchanged():
    assert r13b.SEEDS == list(range(1900, 2000))
    assert r13a.SEEDS == list(range(1800, 1900)) and r11b.SEEDS == list(range(1500, 1600))
    assert {a: r13b.PINNED_FINGERPRINT[a] for a in r13.ARMS} == r13.RUNG13B_PINNED
    assert r13b.model_config("local_test", 1)["food_source"] == "prey_births"
    assert "prey_move_probability" not in r13b.FROZEN["local_test"]
    assert {a: r11b.PINNED_FINGERPRINT[a] for a in r13.ARMS} == r13.RUNG11B_PINNED
    assert {a: r13a.PINNED_FINGERPRINT[a] for a in r13.ARMS} == r13.RUNG13A_PINNED
    assert r13a.model_config("local_test", 1)["food_source"] == "prey" and "prey_start" not in r13a.FROZEN["local_test"]
    assert (m10.N_MAX, m10.ENERGY_MAX) == (8_000, 200_000.0)
    assert (r11a.REGISTERED_N_MAX, r11a.REGISTERED_ENERGY_MAX) == (8_000, 200_000.0)
    r13b.check_setup()


def test_frozen_fingerprints_are_pinned(monkeypatch):
    for arm in r13.ARMS:
        assert r13.REGISTERED[arm]["config_fingerprint"] == r13.PINNED_FINGERPRINT[arm]
        assert r13.fingerprint(r13.FROZEN[arm]) == r13.PINNED_FINGERPRINT[arm]
        assert r13.PINNED_FINGERPRINT[arm] not in (r13b.PINNED_FINGERPRINT[arm], r13a.PINNED_FINGERPRINT[arm],
                                                 r11b.PINNED_FINGERPRINT[arm])
    monkeypatch.setitem(r13.FROZEN, "local_test", {**r13.FROZEN["local_test"], "prey_move_probability": 1.0})
    with pytest.raises(RuntimeError, match="pinned"):
        r13.check_setup()


def test_check_setup_stops_on_changes(monkeypatch):
    r13.check_setup()
    for name, value in (("SEEDS", [14980]), ("SEEDS", list(range(2000, 2099))), ("SEEDS", list(range(1900, 2000))), ("TEST_PASS_MIN", 0),
                        ("CONTROL_PASS_MAX", 100), ("ARMS", ("grid_test", "local_test")), ("STEPS", 10_000),
                        ("PREY_BIRTH_RATE", 0.1), ("PREY_IMMIGRANTS", 0), ("PREY_START", 450), ("PREY_VALUE", 40),
                        ("FOOD_SOURCE", "prey_births"), ("PREY_MOVE_PROBABILITY", 0.5)):
        with monkeypatch.context() as m:
            m.setattr(r13, name, value)
            with pytest.raises(RuntimeError):
                r13.check_setup()
    for name, value in (("ENERGY_BOUND", 1e9), ("N_BOUND", 10**7)):
        with monkeypatch.context() as m:
            m.setattr(m13, name, value)
            with pytest.raises(RuntimeError):
                r13.check_setup()
    with monkeypatch.context() as m:  # another prey rule in the configuration
        m.setitem(r13.PREY_KEYS, "prey_birth_rate", 1.0)
        with pytest.raises(RuntimeError):
            r13.check_setup()
    with monkeypatch.context() as m:
        m.setitem(r13.PREY_KEYS, "prey_move_probability", 1.0)
        with pytest.raises(RuntimeError):
            r13.check_setup()
    with monkeypatch.context() as m:  # a class without the prey rule, or the wrong rung 11b class under it
        m.setitem(r13.ARM_CLASS, "local_test", r13b.ARM_CLASS["local_test"])
        with pytest.raises(RuntimeError):
            r13.check_setup()
    with monkeypatch.context() as m:
        m.setitem(r13.ARM_CLASS, "local_test", m13.PreyMoveGridTest)
        with pytest.raises(RuntimeError):
            r13.check_setup()
    for earlier in (r11b, r13a, r13b):
        with monkeypatch.context() as m:
            m.setitem(earlier.PINNED_FINGERPRINT, "grid_test", "0" * 16)
            with pytest.raises(RuntimeError):
                r13.check_setup()
    with monkeypatch.context() as m:  # a second configuration difference from rung 13b
        real = r13.model_config
        m.setattr(r13, "model_config", lambda *a, **k: {**real(*a, **k), "move_probability": 0.05})
        with pytest.raises(RuntimeError):
            r13.check_setup()
    with monkeypatch.context() as m:  # a configuration that carries another seed than the one asked for
        real = r13.model_config
        m.setattr(r13, "model_config", lambda arm, seed, *a, **k: {**real(arm, seed, *a, **k), "random_seed": 14980})
        with pytest.raises(RuntimeError, match="seed"):
            r13.check_setup()
        with pytest.raises(RuntimeError, match="seed"):
            r13.run_arm("grid_test", SEED, 5)
    r13.check_setup()


def test_model_rejects_a_wrong_prey_configuration():
    cfg = r13.model_config("grid_test", SEED, 5)
    for bad in ({"food_source": "prey"}, {"food_source": "prey_births"}, {"prey_birth_rate": 1.5},
                {"prey_move_probability": 1.5}, {"prey_move_probability": -0.1}, {"prey_move_probability": True},
                {"prey_move_probability": "0.2"},
                {"prey_birth_rate": -0.1}, {"prey_immigrants": -1}, {"prey_start": 901},
                {"prey_immigrants": 100_000}):  # the last breaks the derivation of the bounds
        with pytest.raises(ValueError):
            m13.PreyMoveGridTest({**cfg, **bad})


# --- verdict --------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("counts,met,phrase", [
    (_counts(100, 0, 100, 0), True, "met: consistent with direct reciprocity under both birth rules with prey that breed and move"),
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
    assert "with prey that breed and move" in reading


def test_decide_agrees_with_earlier_rungs_on_met():
    for gt in (79, 80):
        for gs in (20, 21):
            for lt in (79, 80):
                for ls in (20, 21):
                    c = _counts(gt, gs, lt, ls)
                    assert r13.decide(*c)[0] is r13b.decide(*c)[0] is r13a.decide(*c)[0] is r11c.decide(*c)[0]


# --- the prey rule on hand-built states -----------------------------------------------------------------------------


def _model(arm="grid_test", steps=50):
    return r13.ARM_CLASS[arm](r13.model_config(arm, SEED, steps))


class Script:
    """A stand-in food stream that returns scripted draws and records the calls."""

    def __init__(self, *draws):
        self.draws, self.calls = list(draws), []

    def binomial(self, n, p):
        self.calls.append(("binomial", n, p))
        out = self.draws.pop(0)
        assert isinstance(out, int) and 0 <= out <= n
        return out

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


def _everyone_on_cell_zero(model):
    model.x[:] = 0
    model.y[:] = 0


def _set_prey(model, cells):
    """Replace the standing prey by one prey on each given cell, keeping the balance."""
    model.prey[:] = 0
    model.prey[list(cells)] = 1
    model.prey_appeared = model.prey_start = len(cells)


def test_the_start_has_100_prey_on_distinct_cells():
    model = _model()
    assert model.cells == 900 and model.prey.shape == (900,) and model.prey.dtype == np.int64
    assert int(model.prey.sum()) == 100 and int(model.prey.max()) == 1 and model.prey_appeared == 100
    assert (model.prey_birth_rate, model.prey_immigrants, model.prey_start, model.prey_value) == (0.3, 5, 100, 20)
    other = r13.ARM_CLASS["grid_test"](r13.model_config("grid_test", SEED + 1, 50))
    assert not np.array_equal(model.prey, other.prey)


def test_births_capture_and_crowding_on_a_hand_built_state():
    model = _model()
    n = model.n_sites
    _everyone_on_cell_zero(model)
    model.x[3], model.y[3] = 1, 2      # cell 32: individuals 3 and 7
    model.x[7], model.y[7] = 1, 2
    _set_prey(model, [155, 200, 300, 400])   # four prey standing on predator-free cells
    # Births: 3 of the 4 bear an offspring; with the 5 immigrants 8 arrivals: 2 on cell 32, 1 on cell 0 (everyone
    # else), 2 on cell 155 (holds one already), 2 on the empty cell 500, 1 on the empty cell 600.
    arrivals = [32, 32, 0, 155, 155, 500, 500, 600]
    script = Script([1.0] * 4, 3, arrivals, [4], [1, 0])   # capture in increasing cell index: cell 0, then cell 32
    model.food_rng = script
    food = model._draw_food()
    assert script.calls == [("random", 4), ("binomial", 4, 0.3), (0, 900, 8), (0, n - 2, 1), (0, 2, 2)] and not script.draws
    crowd = [i for i in range(n) if i not in (3, 7)]
    assert food[crowd[4]] == 20.0 and food[7] == 20.0 and food[3] == 20.0 and float(food.sum()) == 60.0
    # Crowding: cell 155 held 3 and cell 500 held 2; each keeps one, 3 are lost.
    assert [int(model.prey[c]) for c in (0, 32, 155, 200, 300, 400, 500, 600)] == [0, 0, 1, 1, 1, 1, 1, 1]
    assert (model.prey_appeared, model.prey_born, model.prey_immigrated) == (12, 3, 5)
    assert (model.prey_caught, model.prey_lost, int(model.prey.sum())) == (3, 3, 6)
    assert model.prey_standing_sum == 6 and model.fed_individual_steps == 3
    assert model.prey_predator_weighted == (n - 2) + 2 * 2
    assert model.food_per_step == 60 and int(model.food_by_strategy.sum()) == 60 and model.food_squared_sum == 3 * 400


def test_no_births_without_prey_and_the_first_zero_step_is_recorded():
    model = _model()
    _everyone_on_cell_zero(model)
    _set_prey(model, [])
    script = Script([0] * 5, [0] * 5)   # no binomial call; the 5 immigrants land on cell 0 and are caught
    model.food_rng = script
    food = model._draw_food()
    assert script.calls == [(0, 900, 5), (0, model.n_sites, 5)] and float(food.sum()) == 100.0
    assert model.prey_born == 0 and model.prey_caught == 5 and int(model.prey.sum()) == 0
    assert model.prey_first_zero_step == model.step_index and model.prey_zero_steps == 1
    assert model.prey_standing_min == 0


def test_a_prey_on_an_empty_cell_waits_and_breeds():
    model = _model()
    _everyone_on_cell_zero(model)
    _set_prey(model, [155])
    model.food_rng = Script([1.0], 1, [155, 156, 157, 158, 159, 160])   # the offspring lands on its parent's cell: lost
    food = model._draw_food()
    assert float(food.sum()) == 0.0 and model.prey_lost == 1 and int(model.prey.sum()) == 6
    assert model.prey_caught == 0 and model.fed_individual_steps == 0 and model.prey_first_zero_step is None
    model.x[5], model.y[5] = 5, 5   # individual 5 arrives on cell 155
    model.food_rng = Script([1.0] * 6, 0, [700] * 5, [0])
    food = model._draw_food()
    assert food[5] == 20.0 and float(food.sum()) == 20.0 and model.prey[155] == 0 and model.prey[700] == 1
    assert (model.prey_caught, model.prey_lost, int(model.prey.sum())) == (1, 5, 6)


def test_the_balance_holds_and_occupied_cells_are_emptied_every_step():
    model = _model("local_test")
    food = model._draw_food

    def _draw_food():
        out = food()
        cell = model.x * 30 + model.y  # the positions of the food phase
        assert int(model.prey[np.unique(cell)].sum()) == 0 and int(model.prey.max()) <= 1
        return out

    model._draw_food = _draw_food
    for _ in range(40):
        model.step()
        assert model.prey_appeared == model.prey_caught + model.prey_lost + int(model.prey.sum())
        assert model.prey_appeared == 100 + model.prey_born + model.prey_immigrated
    assert model.prey_food_steps == 40 and model.prey_immigrated == 200 and 0 < model.prey_caught
    assert int(model.food_by_strategy.sum()) == 20 * model.prey_caught


def test_only_the_food_stream_is_used():
    model = _model("local_shuffled")
    state = lambda g: json.dumps(g.bit_generator.state, default=str)  # noqa: E731
    others = [state(g) for g in (model.rng, model.space_rng, model.shuffle_rng)]
    food_before = state(model.food_rng)
    model._draw_food()
    assert others == [state(g) for g in (model.rng, model.space_rng, model.shuffle_rng)]
    assert state(model.food_rng) != food_before


@pytest.mark.parametrize("change", [
    lambda m: m.prey.__setitem__(int(np.flatnonzero(m.prey == 0)[0]), -1),
    lambda m: m.prey.__setitem__(int(np.flatnonzero(m.prey == 0)[0]), 1),   # a prey that never appeared
    lambda m: (m.prey.__setitem__(int(np.flatnonzero(m.prey == 1)[0]), 2),  # two prey on a cell, balance kept
               m.prey.__setitem__(int(np.flatnonzero(m.prey == 1)[0]), 0)),
    lambda m: setattr(m, "prey", m.prey.astype(float)),
    lambda m: setattr(m, "prey", m.prey[:-1]),
])
def test_an_invalid_incoming_prey_state_stops_the_run(change):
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

    monkeypatch.setattr(m13, "np", Leaky())
    with pytest.raises(RuntimeError, match="prey balance"):
        model._draw_food()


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
    assert model.births_total + model.deaths_total > 0 and model.prey_food_steps == 40


def test_the_late_window_excludes_earlier_steps():
    model = _model(steps=10_000 + 8)  # the late window is the last 10,000 steps
    caught, born, lost = [], [], []
    for _ in range(20):
        before = (model.prey_caught, model.prey_born, model.prey_lost)
        model.step()
        caught.append(model.prey_caught - before[0])
        born.append(model.prey_born - before[1])
        lost.append(model.prey_lost - before[2])
    assert model.prey_food_steps == 20 and model.prey_late_steps == 12
    assert model.prey_caught_late == sum(caught[8:]) and model.prey_born_late == sum(born[8:])
    assert model.prey_lost_late == sum(lost[8:]) and model.prey_caught_late < model.prey_caught


# --- the bounds -----------------------------------------------------------------------------------------------------


def test_the_bounds_are_swapped_only_during_demography():
    model = _model()
    seen = {}
    target = type(model).__mro__[4]   # rung 11b's class, below rung 13b's mixin
    assert target is r11b.ARM_CLASS["grid_test"]
    own = "_demography" in vars(target)   # rung 13b's test of the same kind leaves the attribute on the class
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
    model.store[:] = 2_000.0  # 4,000,000 in total: above this rung's bound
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
        assert row["food_source"] == "prey_births_move" and row["move_probability"] == 0.2
        assert row["prey_move_probability"] == 0.2 and 0.1 < row["prey_move_share"] < 0.3
        assert 0 < row["prey_caught_after_move_total"] < row["prey_moves_total"] < row["prey_move_steps"]
        assert row["prey_move_steps"] == 100 + row["prey_standing_sum"] - row["prey_standing_final"]
        assert (row["prey_birth_rate"], row["prey_immigrants"], row["prey_start"]) == (0.3, 5, 100)
        assert row["model_class"] == r13.REGISTERED_CLASS[arm] and row["extinct_step"] == ""
        relax(monkeypatch, row)
        r13.validate_row(row, SHORT)
        json.dumps(row)
        assert row["prey_food_steps"] == SHORT and row["prey_immigrated_total"] == 5 * SHORT
        assert row["prey_appeared_total"] == 100 + row["prey_born_total"] + 5 * SHORT
        assert row["prey_appeared_total"] == row["prey_caught_total"] + row["prey_lost_total"] \
            + row["prey_standing_final"]
        assert row["food_units_total"] == 20 * row["prey_caught_total"]
        assert row["predators_per_prey_caught"] >= 1.0 and 0.0 < row["fed_share"] < 0.5
        assert row["prey_standing_max"] <= 900 and 200_000.0 <= row["store_total_max"] <= m13.ENERGY_BOUND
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
    for key, value in (("catch_size", 10), ("food_source", "prey_births"), ("model_class", "PreyBirthsLocalTest"),
                       ("prey_move_probability", 0.5),
                       ("move_probability", 0.05), ("grid_side", 31), ("prey_birth_rate", 1.0),
                       ("prey_immigrants", 0), ("prey_start", 450)):
        with pytest.raises(RuntimeError, match=key):
            r13.validate_row({**row, key: value}, SHORT)


@pytest.mark.parametrize("arm", ["local_shuffled", "grid_test"])
def test_a_run_reproduces_the_pilot_on_the_same_seed(arm):
    """The pilot screen's rule at prey movement 0.2 and the registered model give the same run. The pilot ran
    with rung 10's bounds lifted and without the per-mover distance check; those have their own tests here."""
    steps = 150
    mine = r13.run_arm(arm, 14980, steps)
    cfg = r11b.model_config(arm, 14980, steps)
    old = (m10.N_MAX, m10.ENERGY_MAX)
    try:
        m10.N_MAX, m10.ENERGY_MAX = m13.N_BOUND, m13.ENERGY_BOUND
        pilot = screen.CLASSES[arm, 0.2](cfg)
        for _ in range(steps):
            pilot.step()
    finally:
        m10.N_MAX, m10.ENERGY_MAX = old
    assert (mine["n_after_final"], mine["prey_standing_final"], mine["prey_caught_total"], mine["prey_lost_total"],
            mine["prey_born_total"]) == (pilot.n_sites, int(pilot.prey.sum()), pilot.caught, pilot.lost, pilot.born)
    assert mine["prey_appeared_total"] == pilot.appeared
    assert (mine["prey_moves_total"], mine["prey_move_steps"]) == (pilot.prey_moves, pilot.prey_move_steps)
    assert mine["births_total"] == pilot.births_total and mine["deaths_total"] == pilot.deaths_total
    assert mine["moves_total"] == pilot.moves_total and mine["gives_total"] == pilot.gives_total


def test_prey_differ_from_rung_13b_on_the_same_seed():
    move = r13.run_arm("grid_test", SEED, 100)
    still = r13b.run_arm("grid_test", SEED, 100)
    assert move["prey_moves_total"] > 0 and "prey_moves_total" not in still
    assert (move["prey_caught_total"], move["prey_born_total"]) != (still["prey_caught_total"],
                                                                    still["prey_born_total"])


# --- the movement rule ----------------------------------------------------------------------------------------------


def _away(model):
    """All predators on cell 899 (29, 29)."""
    model.x[:] = 29
    model.y[:] = 29


def test_movement_on_a_hand_built_state():
    model = _model()
    n = model.n_sites
    _away(model)
    model.x[3], model.y[3] = 0, 1          # individual 3 on cell 1
    # Prey on cells 0 (0,0), 2 (0,2), 31 (1,1), 870 (29,0) and 450 (15,0), in increasing cell index: 0, 2, 31, 450,
    # 870. Uniforms: 0.1, 0.19, 0.5, 0.2, 0.0 -> movers are the prey on cells 0, 2 and 870 (0.2 is not below 0.2).
    _set_prey(model, [0, 2, 31, 450, 870])
    # Directions (rung 11a's: 0 = x+1, 1 = x-1, 2 = y+1, 3 = y-1): cell 0 takes 2 -> (0,1) = cell 1, onto the
    # predator; cell 2 takes 3 -> (0,1) = cell 1 as well; cell 870 takes 0 -> (0,0) = cell 0 over the torus edge.
    # No births; the 5 immigrants land on cell 600. Capture on cell 1: two prey, one predator.
    script = Script([0.1, 0.19, 0.5, 0.2, 0.0], [2, 3, 0], 0, [600] * 5, [0, 0])
    model.food_rng = script
    food = model._draw_food()
    assert script.calls == [("random", 5), (0, 4, 3), ("binomial", 5, 0.3), (0, 900, 5), (0, 1, 2)]
    assert not script.draws
    assert food[3] == 40.0 and float(food.sum()) == 40.0
    assert sorted(np.flatnonzero(model.prey).tolist()) == [0, 31, 450, 600] and int(model.prey.max()) == 1
    assert (model.prey_move_steps, model.prey_moves, model.prey_caught_after_move) == (5, 3, 2)
    assert (model.prey_caught, model.prey_lost, model.prey_born, int(model.prey.sum())) == (2, 4, 0, 4)
    assert model.prey_predator_weighted == 2 and n == model.n_sites


def test_a_prey_that_moves_off_a_predators_cell_escapes_and_two_prey_that_meet_are_crowded():
    model = _model()
    _away(model)
    model.x[3], model.y[3] = 10, 10        # individual 3 has just stepped onto cell 310, which holds a prey
    _set_prey(model, [310, 500, 502])
    # The prey on 310 moves to (10,11) = 311 and is not caught; 500 (16,20) takes y+1 and 502 (16,22) takes y-1:
    # both end on 501 and one is lost to crowding. Immigrants on cell 899 are caught by the crowd there.
    script = Script([0.0, 0.0, 0.0], [2, 2, 3], 0, [899] * 5, [0] * 5)
    model.food_rng = script
    food = model._draw_food()
    assert food[3] == 0.0 and float(food.sum()) == 100.0
    assert np.flatnonzero(model.prey).tolist() == [311, 501]
    assert (model.prey_moves, model.prey_caught_after_move, model.prey_lost, model.prey_caught) == (3, 0, 1, 5)


def test_all_four_directions_wrap_on_the_torus():
    for start, direction, end in ((0, 1, 870), (0, 3, 29), (899, 0, 29), (899, 2, 870), (435, 0, 465), (435, 1, 405),
                                  (435, 2, 436), (435, 3, 434)):
        model = _model()
        model.x[:] = 20
        model.y[:] = 20
        _set_prey(model, [start])
        model.food_rng = Script([0.0], [direction], 0, [420] * 5, [0] * 5)   # cell 420 = (14, 0): empty
        model._draw_food()
        assert sorted(np.flatnonzero(model.prey).tolist()) == sorted([end, 420]), (start, direction)


def test_with_probability_zero_no_prey_moves_but_the_uniforms_are_drawn():
    cfg = {**r13.model_config("grid_test", SEED, 30), "prey_move_probability": 0.0}
    model = m13.PreyMoveGridTest(cfg)
    _away(model)
    _set_prey(model, [5, 6, 7])
    script = Script([0.0, 0.0, 0.0], 0, [600] * 5)
    model.food_rng = script
    model._draw_food()
    assert script.calls[0] == ("random", 3) and script.calls[1][0] == "binomial"
    assert model.prey_moves == 0 and model.prey_move_steps == 3
    model = m13.PreyMoveGridTest(cfg)
    for _ in range(30):
        model.step()
    assert model.prey_moves == 0 and model.prey_caught_after_move == 0 and model.prey_move_steps > 0
    # The uniforms shift the food stream, so the run is not rung 13b's for the same seed.
    still = r13b.ARM_CLASS["grid_test"](r13b.model_config("grid_test", SEED, 30))
    for _ in range(30):
        still.step()
    assert (model.prey_born, model.prey_caught) != (still.prey_born, still.prey_caught)


def test_with_probability_one_every_prey_moves():
    model = m13.PreyMoveGridTest({**r13.model_config("grid_test", SEED, 30), "prey_move_probability": 1.0})
    for _ in range(30):
        model.step()
    assert model.prey_moves == model.prey_move_steps > 0


@pytest.mark.parametrize("arm", ["grid_test", "local_shuffled"])
def test_after_the_movement_the_food_phase_is_rung_13bs(arm):
    """From the same prey state, predator positions and food-stream state, births, capture and crowding give rung
    13b's result. States without two prey on a cell are used, because rung 13b's method refuses the others."""
    compared = 0
    for seed in range(SEED, SEED + 6):
        new = r13.ARM_CLASS[arm](r13.model_config(arm, seed, 60))
        old = r13b.ARM_CLASS[arm](r13b.model_config(arm, seed, 60))
        for _ in range(20):
            new.step()
        # Put rung 13b's model in the same predator state and prey state, after this rung's movement.
        new._move()
        occupants = np.bincount(new.x * 30 + new.y, minlength=900)
        new._move_prey(occupants)
        if int(new.prey.max()) > 1:
            continue
        old.x, old.y, old.strategy = new.x.copy(), new.y.copy(), new.strategy.copy()
        old.n_sites = new.n_sites
        old.prey = new.prey.copy()
        for name in ("prey_appeared", "prey_caught", "prey_lost", "prey_born", "prey_immigrated", "step_index"):
            setattr(old, name, getattr(new, name))
        old.food_rng.bit_generator.state = new.food_rng.bit_generator.state
        # This rung's food phase without its movement (already done above).
        new._move_prey = lambda occ: None
        before = {k: getattr(new, k) for k in ("prey_caught", "prey_lost", "prey_born")}
        a, b = new._draw_food(), old._draw_food()
        assert np.array_equal(a, b) and np.array_equal(new.prey, old.prey)
        assert all(getattr(new, k) == getattr(old, k) for k in before)
        assert new.food_rng.bit_generator.state == old.food_rng.bit_generator.state
        assert new.prey_caught > before["prey_caught"]
        compared += 1
    assert compared >= 2


def test_the_number_of_prey_is_unchanged_by_movement_and_movers_go_one_cell():
    model = _model("local_test")
    move = model._move_prey
    seen = []

    def _move_prey(occupants):
        before = model.prey.copy()
        moves = model.prey_moves
        move(occupants)
        assert int(before.sum()) == int(model.prey.sum()) and int(before.max()) <= 1
        left = np.flatnonzero((before == 1) & (model.prey == 0))
        assert len(left) <= model.prey_moves - moves
        seen.append(model.prey_moves - moves)

    model._move_prey = _move_prey
    for _ in range(40):
        model.step()
    assert sum(seen) == model.prey_moves > 0 and len(seen) == 40


def test_a_mover_at_another_distance_stops_the_run(monkeypatch):
    model = _model()
    monkeypatch.setattr(m13, "DIRECTIONS", np.array([(2, 0), (-2, 0), (0, 2), (0, -2)], dtype=np.int64))
    with pytest.raises(RuntimeError, match="prey movement"):
        for _ in range(5):
            model._draw_food()
    model = _model()
    monkeypatch.setattr(m13, "DIRECTIONS", np.array([(1, 1), (-1, 1), (1, -1), (-1, -1)], dtype=np.int64))
    with pytest.raises(RuntimeError, match="prey movement"):
        for _ in range(5):
            model._draw_food()


def test_the_late_window_of_the_movement_counters():
    model = _model(steps=10_000 + 8)
    moves, steps_, cam = [], [], []
    for _ in range(20):
        before = (model.prey_moves, model.prey_move_steps, model.prey_caught_after_move)
        model.step()
        moves.append(model.prey_moves - before[0])
        steps_.append(model.prey_move_steps - before[1])
        cam.append(model.prey_caught_after_move - before[2])
    assert model.prey_moves_late == sum(moves[8:]) < model.prey_moves
    assert model.prey_move_steps_late == sum(steps_[8:]) < model.prey_move_steps
    assert model.prey_caught_after_move_late == sum(cam[8:])


def test_repeatability():
    a = r13.run_arm("local_shuffled", 17120, 200)
    b = r13.run_arm("local_shuffled", 17120, 200)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_a_run_in_which_the_predators_die_out_meets_no_endpoint_and_validates(monkeypatch):
    """Without immigrants (not the registered rule) the prey are eaten out and the predators starve."""
    monkeypatch.setitem(r13.PREY_KEYS, "prey_immigrants", 0)
    row = r13.run_arm("grid_shuffled", SEED, 400)
    assert row["extinct_step"] != "" and row["final_threshold_success"] == 0 and row["final_e2_success"] == 0
    assert row["prey_first_zero_step"] != "" and row["prey_immigrated_total"] == 0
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


@pytest.mark.parametrize("change", [
    lambda r: r.update(prey_caught_total=r["prey_caught_total"] + 1),
    lambda r: r.update(prey_appeared_total=r["prey_appeared_total"] + 100),
    lambda r: r.update(prey_standing_final=r["prey_standing_final"] + 1),
    lambda r: r.update(prey_standing_final=-1),
    lambda r: r.update(prey_lost_total=r["prey_lost_total"] + 1),
    lambda r: r.update(prey_born_total=r["prey_born_total"] + 1),
    lambda r: r.update(prey_immigrated_total=r["prey_immigrated_total"] + 5),
    lambda r: r.update(prey_caught_total=float(r["prey_caught_total"])),
    lambda r: r.update(food_units_total=r["food_units_total"] + 20),
    lambda r: r.update(food_units_TFT=r["food_units_TFT"] + 20, food_units_ALLD=r["food_units_ALLD"] - 20),
    lambda r: r.update(food_units_TFT=r["food_units_TFT"] + 1, food_units_ALLD=r["food_units_ALLD"] - 1,
                       food_per_individual_step_TFT=(r["food_units_TFT"] + 1) / r["individual_steps_TFT"],
                       food_per_individual_step_ALLD=(r["food_units_ALLD"] - 1) / r["individual_steps_ALLD"]),
    lambda r: r.update(prey_food_steps=r["prey_food_steps"] - 1),
    lambda r: r.update(prey_value=10),
    lambda r: r.update(prey_moves_total=r["prey_moves_total"] + 1),
    lambda r: r.update(prey_moves_total=r["prey_move_steps"] + 1, prey_moves_late=r["prey_move_steps"] + 1,
                       prey_move_share=(r["prey_move_steps"] + 1) / r["prey_move_steps"],
                       prey_move_share_late=(r["prey_move_steps"] + 1) / r["prey_move_steps"]),
    lambda r: r.update(prey_move_steps=r["prey_move_steps"] + 1, prey_move_steps_late=r["prey_move_steps"] + 1,
                       prey_move_share=r["prey_moves_total"] / (r["prey_move_steps"] + 1),
                       prey_move_share_late=r["prey_moves_total"] / (r["prey_move_steps"] + 1)),
    lambda r: r.update(prey_moves_late=r["prey_moves_late"] - 1),          # late = whole run in a short row
    lambda r: r.update(prey_move_steps_late=r["prey_move_steps_late"] - 1),
    lambda r: r.update(prey_caught_after_move_total=r["prey_moves_total"] + 1,
                       prey_caught_after_move_late=r["prey_moves_total"] + 1,
                       prey_caught_after_move_share=(r["prey_moves_total"] + 1) / r["prey_caught_total"],
                       prey_caught_after_move_share_late=(r["prey_moves_total"] + 1) / r["prey_caught_total"]),
    lambda r: r.update(prey_caught_after_move_late=r["prey_caught_after_move_late"] + 1),
    lambda r: r.update(prey_caught_after_move_total=-1),
    lambda r: r.update(prey_moves_total=float(r["prey_moves_total"])),
    lambda r: r.update(prey_move_share=0.2),
    lambda r: r.update(prey_caught_after_move_share=0.0),
    lambda r: r.update(prey_move_probability=1.0),
    lambda r: r.update(prey_cells=899),
    lambda r: r.update(units_caught_per_step=2000.0),
    lambda r: r.update(prey_caught_per_step_late=100.0),
    lambda r: r.update(prey_born_per_step=0.0),
    lambda r: r.update(prey_lost_per_step=0.0),
    lambda r: r.update(prey_standing_mean=0.0),
    lambda r: r.update(food_per_individual_step_TFT=1.0),
    lambda r: r.update(fed_individual_steps=r["prey_caught_total"] + 1,
                       fed_share=(r["prey_caught_total"] + 1) / r["individual_steps_total"]),
    lambda r: r.update(fed_share=0.5),
    lambda r: r.update(predators_per_prey_caught=1.0),
    lambda r: r.update(prey_predator_weighted=r["prey_caught_total"] - 1,
                       predators_per_prey_caught=(r["prey_caught_total"] - 1) / r["prey_caught_total"]),
    lambda r: r.update(prey_caught_late=r["prey_caught_total"] + 5),
    lambda r: r.update(prey_born_late=r["prey_born_late"] - 1),          # late = whole run in a short row
    lambda r: r.update(prey_lost_late=r["prey_lost_late"] + 1),
    # More than one prey per cell on average.
    lambda r: r.update(prey_standing_sum=901 * SHORT, prey_standing_sum_late=901 * SHORT,
                       prey_standing_mean=901.0, prey_standing_mean_late=901.0),
    lambda r: r.update(prey_standing_max=901),
    lambda r: r.update(prey_standing_max=r["prey_standing_final"] - 1 if r["prey_standing_final"] > 100 else 99),
    lambda r: r.update(prey_standing_min=r["prey_standing_final"] + 1 if r["prey_standing_final"] < 100 else 101),
    # Zero-prey records that contradict each other.
    lambda r: r.update(prey_first_zero_step="" if r["prey_first_zero_step"] != "" else 3),
    lambda r: r.update(prey_zero_steps=SHORT + 1),
    # A first zero on the last food phase with prey standing at the end.
    lambda r: r.update(prey_first_zero_step=SHORT - 1, prey_zero_steps=1, prey_standing_min=0),
    # A surviving run relabelled extinct, with both endpoints set to zero.
    lambda r: r.update(extinct_step=SHORT, final_threshold_success=0, final_e2_success=0),
    lambda r: r.update(prey_first_zero_step=SHORT),
    # More births than the prey standing before the steps allow.
    lambda r: r.update(prey_born_total=r["prey_born_total"] + 10**6, prey_born_late=r["prey_born_late"] + 10**6,
                       prey_appeared_total=r["prey_appeared_total"] + 10**6,
                       prey_lost_total=r["prey_lost_total"] + 10**6, prey_lost_late=r["prey_lost_late"] + 10**6,
                       prey_born_per_step=(r["prey_born_total"] + 10**6) / SHORT,
                       prey_born_per_step_late=(r["prey_born_total"] + 10**6) / SHORT,
                       prey_lost_per_step=(r["prey_lost_total"] + 10**6) / SHORT,
                       prey_lost_per_step_late=(r["prey_lost_total"] + 10**6) / SHORT),
    # Fewer fed individual-steps than strategies that ate.
    lambda r: r.update(fed_individual_steps=1, fed_share=1 / r["individual_steps_total"]),
    lambda r: r.update(store_total_max=4_000_000.0),
    lambda r: r.update(store_total_max=1_000.0),
    lambda r: r.update(store_total_max=250_000),
    lambda r: r.update(n_before_max=150_000),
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
    assert sorted(p.name for p in (tmp_path / "ok").iterdir()) == ["rung13c_partial.jsonl", "rung13c_replicates.csv",
                                                                   "rung13c_row_log.jsonl"]
    assert [r["arm"] for r in out] == list(r13.ARMS) and isinstance(met, bool) and reading
    header = (tmp_path / "ok" / "rung13c_replicates.csv").read_text().splitlines()[0].split(",")
    assert "prey_born_total" in header and "prey_lost_total" in header and "prey_moves_total" in header and "family_log" not in header
    bad_rows = copy.deepcopy(rows)
    bad_rows[("local_test", SEED)]["prey_caught_total"] += 10
    bad = lambda f, tasks: (bad_rows[t] for t in tasks)  # noqa: E731
    with pytest.raises(RuntimeError, match="prey balance"):
        r13.run_all(bad, "abc", tmp_path / "bad")
    assert sorted(p.name for p in (tmp_path / "bad").iterdir()) == ["rung13c_partial.jsonl"]
    short = lambda f, tasks: (rows[t] for t in list(tasks)[:-1])  # noqa: E731
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        r13.run_all(short, "abc", tmp_path / "short")
    assert sorted(p.name for p in (tmp_path / "short").iterdir()) == ["rung13c_partial.jsonl"]


def test_registered_tasks_cover_every_arm_and_seed_once():
    tasks = r13.registered_tasks()
    assert len(tasks) == len(set(tasks)) == 400 and set(tasks) == {(a, s) for a in r13.ARMS for s in r13.SEEDS}


def test_a_row_with_early_and_late_steps_validates(monkeypatch):
    """The short rows lie wholly inside the late window; this one has 300 steps before it."""
    steps = 10_000 + 300
    row = r13.run_arm("local_shuffled", SEED, steps)
    assert row["prey_late_steps"] == 10_000 and row["prey_food_steps"] == steps
    assert 0 < row["prey_moves_late"] < row["prey_moves_total"]
    assert 0 < row["prey_move_steps_late"] < row["prey_move_steps"]
    assert 0 < row["prey_caught_after_move_late"] < row["prey_caught_after_move_total"]
    relax(monkeypatch, row)
    r13.validate_row(row, steps)
    for change in (lambda r: r.update(prey_move_steps_late=r["prey_move_steps_late"] + 901),
                   lambda r: r.update(prey_move_steps_late=r["prey_standing_sum_late"] - r["prey_standing_final"] - 1),
                   lambda r: r.update(prey_moves_late=r["prey_moves_total"] + 1),
                   lambda r: r.update(prey_caught_after_move_late=r["prey_caught_after_move_total"] + 1)):
        bad = copy.deepcopy(row)
        change(bad)
        with pytest.raises(RuntimeError):
            r13.validate_row(bad, steps)
