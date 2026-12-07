"""Tests for rung 13a (prey as food on rung 11b's model). Unregistered seeds only."""

from __future__ import annotations

import copy
import json

import numpy as np
import pytest

from ...rung11a_grid import run as r11a
from ...rung11b_local_births import run as r11b
from ...rung11c_slow_movement import run as r11c
from ...rung12_grass import run as r12g
from ...rung12_grass import screen
from .. import model as m13
from .. import run as r13

SHORT = 300
SEED = 17018


def _counts(gt, gs, lt, ls, gs2=None, ls2=None):
    e1 = {"grid_test": gt, "grid_shuffled": gs, "local_test": lt, "local_shuffled": ls}
    e2 = {"grid_test": gt, "grid_shuffled": gs if gs2 is None else gs2, "local_test": lt,
          "local_shuffled": ls if ls2 is None else ls2}
    return e1, e2


# --- registration ---------------------------------------------------------------------------------------------------


def test_arms_differ_from_rung11b_only_in_the_food_rule():
    assert r13.ARMS == ("grid_test", "grid_shuffled", "local_test", "local_shuffled")
    for arm in r13.ARMS:
        cls = r13.ARM_CLASS[arm]
        assert cls.__mro__[1] is m13.PreyMixin and cls.__mro__[2] is r11b.ARM_CLASS[arm]
        assert cls.__name__ == r13.REGISTERED_CLASS[arm] and cls.birth_placement == r11b.PLACEMENT[arm]
        assert r13.FROZEN[arm] == {**r11b.FROZEN[arm], "food_source": "prey"}
        new, old = r13.model_config(arm, 17000), r11b.model_config(arm, 17000)
        assert new.keys() - old.keys() == {"food_source"} and all(new[k] == old[k] for k in old)
        assert new["move_probability"] == 0.2 and new["food_per_step"] == 2000 and new["grid_side"] == 30
        reg_new, reg_old = r13.REGISTERED[arm], r11b.REGISTERED[arm]
        assert {k for k in reg_new if reg_new[k] != reg_old.get(k)} == {"food_source", "model_class", "config_fingerprint"}
    assert (r13.STEPS, r13.N_START, r13.TEST_PASS_MIN, r13.CONTROL_PASS_MAX) == (50_000, 2000, 80, 20)


def test_seeds_are_fresh():
    assert r13.SEEDS == list(range(1800, 1900))
    assert not set(r13.SEEDS) & (set(r12g.SEEDS) | set(r11c.SEEDS) | set(r11b.SEEDS) | set(r11a.SEEDS))
    assert not set(r13.SEEDS) & {s for _, seeds in screen.MODES.values() for s in seeds}


def test_rung11b_is_unchanged():
    assert r11b.SEEDS == list(range(1500, 1600))
    assert {a: r11b.PINNED_FINGERPRINT[a] for a in r13.ARMS} == r13.RUNG11B_PINNED
    assert "food_source" not in r11b.model_config("local_test", 1) and "food_source" not in r11b.FROZEN["local_test"]
    r11b.check_setup()


def test_frozen_fingerprints_are_pinned(monkeypatch):
    for arm in r13.ARMS:
        assert r13.REGISTERED[arm]["config_fingerprint"] == r13.PINNED_FINGERPRINT[arm]
        assert r13.fingerprint(r13.FROZEN[arm]) == r13.PINNED_FINGERPRINT[arm] != r11b.PINNED_FINGERPRINT[arm]
    monkeypatch.setitem(r13.FROZEN, "local_test", {**r13.FROZEN["local_test"], "catch_size": 10})
    with pytest.raises(RuntimeError, match="pinned"):
        r13.check_setup()


def test_check_setup_stops_on_changes(monkeypatch):
    r13.check_setup()
    for name, value in (("SEEDS", [14980]), ("SEEDS", list(range(1800, 1899))), ("TEST_PASS_MIN", 0),
                        ("CONTROL_PASS_MAX", 100), ("ARMS", ("grid_test", "local_test")), ("STEPS", 10_000),
                        ("PREY_PER_STEP", 50), ("PREY_VALUE", 40), ("FOOD_SOURCE", "grass")):
        with monkeypatch.context() as m:
            m.setattr(r13, name, value)
            with pytest.raises(RuntimeError):
                r13.check_setup()
    with monkeypatch.context() as m:  # a class without the prey rule, or the wrong rung 11b class under it
        m.setitem(r13.ARM_CLASS, "local_test", r11b.ARM_CLASS["local_test"])
        with pytest.raises(RuntimeError):
            r13.check_setup()
    with monkeypatch.context() as m:
        m.setitem(r13.ARM_CLASS, "local_test", m13.PreyGridTest)
        with pytest.raises(RuntimeError):
            r13.check_setup()
    with monkeypatch.context() as m:
        m.setitem(r11b.PINNED_FINGERPRINT, "grid_test", "0" * 16)
        with pytest.raises(RuntimeError):
            r13.check_setup()
    with monkeypatch.context() as m:  # a second configuration difference from rung 11b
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


def test_model_rejects_a_wrong_food_configuration():
    cfg = r13.model_config("grid_test", SEED, 5)
    for bad in ({"food_source": "catches"}, {"food_source": "grass"}):
        with pytest.raises(ValueError):
            m13.PreyGridTest({**cfg, **bad})


# --- verdict --------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("counts,met,phrase", [
    (_counts(100, 0, 100, 0), True, "met: consistent"),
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
    assert got is met and phrase in reading and "prey as food" in reading
    assert "unexpected" not in reading


def test_decide_agrees_with_rungs_11c_and_12_on_met():
    for gt in (79, 80):
        for gs in (20, 21):
            for lt in (79, 80):
                for ls in (20, 21):
                    c = _counts(gt, gs, lt, ls)
                    assert r13.decide(*c)[0] is r11c.decide(*c)[0] is r12g.decide(*c)[0]


# --- the prey rule on hand-built states -----------------------------------------------------------------------------


def _model(arm="grid_test"):
    return r13.ARM_CLASS[arm](r13.model_config(arm, SEED, 50))


class Script:
    """A stand-in food stream that returns scripted draws and records the calls."""

    def __init__(self, *draws):
        self.draws, self.calls = [np.array(d, dtype=np.int64) for d in draws], []

    def integers(self, low, high, size):
        self.calls.append((low, high, size))
        out = self.draws.pop(0)
        assert len(out) == size and (out >= low).all() and (out < high).all()
        return out


def _everyone_on_cell_zero(model):
    model.x[:] = 0
    model.y[:] = 0


def test_cells_start_without_prey_and_the_arrivals_are_the_catches():
    model = _model()
    assert model.cells == 900 and model.prey.shape == (900,) and model.prey.dtype == np.int64
    assert int(model.prey.sum()) == 0 and model.prey_per_step == 100 and model.prey_value == 20


def test_capture_on_a_hand_built_state():
    model = _model()
    n = model.n_sites
    _everyone_on_cell_zero(model)
    model.x[3], model.y[3] = 1, 2      # cell 32: individuals 3 and 7
    model.x[7], model.y[7] = 1, 2
    model.x[5], model.y[5] = 3, 4      # cell 94: individual 5 alone
    # Arrivals: 3 prey on cell 32, 2 on cell 94, 4 on the empty cell 155, 91 on cell 0 (everyone else).
    arrivals = [32] * 3 + [94] * 2 + [155] * 4 + [0] * 91
    crowd = [i for i in range(n) if i not in (3, 5, 7)]
    # Capture calls in increasing cell index: cell 0 (91 prey), cell 32 (3 prey), cell 94 (2 prey).
    script = Script(arrivals, list(range(91)), [0, 1, 1], [0, 0])
    model.food_rng = script
    food = model._draw_food()
    assert script.calls == [(0, 900, 100), (0, n - 3, 91), (0, 2, 3), (0, 1, 2)] and not script.draws
    assert food[3] == 20.0 and food[7] == 40.0 and food[5] == 40.0  # predators in index order within a cell
    assert all(food[crowd[i]] == 20.0 for i in range(91)) and float(food.sum()) == 96 * 20.0
    assert model.prey[155] == 4 and int(model.prey.sum()) == 4 and model.prey[0] == model.prey[32] == 0
    assert (model.prey_appeared, model.prey_caught, model.prey_standing_sum) == (100, 96, 4)
    assert model.fed_individual_steps == 94 and model.prey_predator_weighted == 91 * (n - 3) + 3 * 2 + 2 * 1
    assert model.food_per_step == 96 * 20 and int(model.food_by_strategy.sum()) == 96 * 20
    assert model.food_squared_sum == 92 * 400 + 2 * 1600


def test_a_prey_on_an_empty_cell_waits_for_the_first_arrival():
    model = _model()
    _everyone_on_cell_zero(model)
    model.food_rng = Script([155] * 100, [0] * 100, [0] * 100, [0] * 200)
    model._draw_food()
    assert model.prey[155] == 100 and model.prey_caught == 0 and model.fed_individual_steps == 0
    model.food_rng.draws[0] = np.zeros(100, dtype=np.int64)  # the second step's arrivals land on cell 0
    food = model._draw_food()
    assert model.prey[155] == 100 and model.prey_caught == 100 and float(food.sum()) == 2000.0
    model.x[5], model.y[5] = 5, 5   # individual 5 arrives on cell 155; this step's arrivals land there too
    model.food_rng = Script([155] * 100, [0] * 200)
    food = model._draw_food()
    assert food[5] == 200 * 20.0 and float(food.sum()) == 200 * 20.0 and int(model.prey.sum()) == 0
    assert (model.prey_appeared, model.prey_caught) == (300, 300)


def test_every_prey_on_a_cell_with_a_predator_is_caught_in_that_step():
    model = _model("local_test")
    food = model._draw_food

    def _draw_food():
        out = food()
        cell = model.x * 30 + model.y  # the positions of the food phase
        assert int(model.prey[np.unique(cell)].sum()) == 0
        return out

    model._draw_food = _draw_food
    for _ in range(40):
        model.step()
        assert model.prey_appeared == model.prey_caught + int(model.prey.sum())
    assert model.prey_food_steps == 40 and model.prey_appeared == 4000 and 0 < model.prey_caught < 4000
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
    lambda m: m.prey.__setitem__(3, -1),
    lambda m: m.prey.__setitem__(3, 5),                      # prey that never appeared
    lambda m: setattr(m, "prey", m.prey.astype(float)),
    lambda m: setattr(m, "prey", m.prey[:-1]),
])
def test_an_invalid_incoming_prey_state_stops_the_run(change):
    model = _model()
    _everyone_on_cell_zero(model)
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
    assert model.births_total > 0 and model.prey_food_steps == 40


def test_the_late_window_excludes_earlier_steps():
    cfg = r13.model_config("grid_test", SEED, 10_000 + 8)  # the late window is the last 10,000 steps
    model = m13.PreyGridTest(cfg)
    caught = []
    for _ in range(20):
        before = model.prey_caught
        model.step()
        caught.append(model.prey_caught - before)
    assert model.prey_food_steps == 20 and model.prey_late_steps == 12
    assert model.prey_caught_late == sum(caught[8:])
    assert 0 < model.prey_caught_late < model.prey_caught and model.prey_standing_sum_late < model.prey_standing_sum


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
        assert row["food_source"] == "prey" and row["move_probability"] == 0.2
        assert row["model_class"] == r13.REGISTERED_CLASS[arm] and row["extinct_step"] == ""
        relax(monkeypatch, row)
        r13.validate_row(row, SHORT)
        json.dumps(row)
        assert row["prey_food_steps"] == SHORT and row["prey_appeared_total"] == 100 * SHORT
        assert row["prey_appeared_total"] == row["prey_caught_total"] + row["prey_standing_final"]
        assert row["food_units_total"] == 20 * row["prey_caught_total"]
        assert 0.0 < row["units_caught_per_step"] < 2000.0 and row["predators_per_prey_caught"] >= 1.0
        assert 0.0 < row["fed_share"] < 0.2
    assert short_rows["local_test"]["newborn_position_checks"] == short_rows["local_test"]["births_total"] > 0
    assert short_rows["grid_test"]["newborn_position_checks"] == 0


def test_registered_metadata_is_checked(monkeypatch, short_rows):
    row = short_rows["local_test"]
    with pytest.raises(RuntimeError, match="registered"):  # a short horizon is not the registration
        r13.validate_row(row)
    with pytest.raises(RuntimeError, match="config_fingerprint"):  # the fingerprint covers the horizon
        r13.validate_row(row, SHORT)
    relax(monkeypatch, row)
    r13.validate_row(row, SHORT)
    for key, value in (("catch_size", 10), ("food_source", "grass"), ("model_class", "LocalTest"),
                       ("move_probability", 0.05), ("grid_side", 31)):
        with pytest.raises(RuntimeError, match=key):
            r13.validate_row({**row, key: value}, SHORT)


@pytest.mark.parametrize("arm", ["local_shuffled", "grid_test"])
def test_a_run_reproduces_the_pilot_on_the_same_seed(arm):
    """The pilot screen's packets rule and the registered model give the same run for the same seed."""
    mine = r13.run_arm(arm, 14980, 150)
    theirs = screen.job((arm, "packets", 14980, 150))
    for key in ("final_mean_cooperation_rate", "final_ALLD_frequency", "n_after_final", "fam_r_pair_steps",
                "fam_pair_steps", "retention", "unpaired_share", "births_total", "deaths_total", "moves_total",
                "end_store_min", "end_store_max", "gives_total"):
        assert mine[key] == theirs[key], key
    assert mine["units_caught_per_step"] == pytest.approx(theirs["eaten_per_step"], rel=1e-12)


def test_food_differs_from_rung11b_on_the_same_seed():
    prey = r13.run_arm("grid_test", SEED, 100)
    catches = r11b.run_arm("grid_test", SEED, 100)
    assert catches["food_units_total"] == 2000 * 100 and prey["food_units_total"] < 2000 * 100
    assert prey["prey_standing_final"] > 0 and prey["n_after_final"] != catches["n_after_final"]


def test_repeatability():
    a = r13.run_arm("local_shuffled", 17020, 200)
    b = r13.run_arm("local_shuffled", 17020, 200)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


@pytest.mark.parametrize("change", [
    lambda r: r.update(prey_caught_total=r["prey_caught_total"] + 1),
    lambda r: r.update(prey_appeared_total=r["prey_appeared_total"] + 100),
    lambda r: r.update(prey_standing_final=r["prey_standing_final"] + 1),
    lambda r: r.update(prey_standing_final=-1),
    lambda r: r.update(prey_caught_total=float(r["prey_caught_total"])),
    lambda r: r.update(food_units_total=r["food_units_total"] + 20),
    lambda r: r.update(food_units_total=2000 * SHORT),
    lambda r: r.update(food_units_TFT=r["food_units_TFT"] + 20, food_units_ALLD=r["food_units_ALLD"] - 20),
    lambda r: r.update(food_units_TFT=r["food_units_TFT"] + 1, food_units_ALLD=r["food_units_ALLD"] - 1,
                       food_per_individual_step_TFT=(r["food_units_TFT"] + 1) / r["individual_steps_TFT"],
                       food_per_individual_step_ALLD=(r["food_units_ALLD"] - 1) / r["individual_steps_ALLD"]),
    lambda r: r.update(prey_food_steps=r["prey_food_steps"] - 1),
    lambda r: r.update(prey_per_step=50),
    lambda r: r.update(prey_value=10),
    lambda r: r.update(prey_cells=899),
    lambda r: r.update(units_caught_per_step=2000.0),
    lambda r: r.update(units_caught_per_step_late=2000.0),
    lambda r: r.update(prey_standing_mean=0.0),
    lambda r: r.update(food_per_individual_step_TFT=1.0),
    lambda r: r.update(fed_individual_steps=r["prey_caught_total"] + 1,
                       fed_share=(r["prey_caught_total"] + 1) / r["individual_steps_total"]),
    lambda r: r.update(fed_share=0.5),
    lambda r: r.update(predators_per_prey_caught=1.0),
    lambda r: r.update(prey_predator_weighted=r["prey_caught_total"] - 1,
                       predators_per_prey_caught=(r["prey_caught_total"] - 1) / r["prey_caught_total"]),
    lambda r: r.update(prey_caught_late=r["prey_caught_total"] + 5),
    # A coordinated impossible history: nothing caught, everything standing, all rates consistent.
    lambda r: r.update(prey_caught_total=0, prey_caught_late=0, prey_standing_final=r["prey_appeared_total"],
                       food_units_total=0, units_caught_per_step=0.0, units_caught_per_step_late=0.0,
                       prey_predator_weighted=0, predators_per_prey_caught="",
                       **{f"food_units_{n}": 0 for n in r13.STRATEGY_NAMES},
                       **{f"food_per_individual_step_{n}": (0.0 if r[f"individual_steps_{n}"] else "")
                          for n in r13.STRATEGY_NAMES}),
    lambda r: r.update(prey_caught_late=r["prey_caught_late"] - 1,
                       units_caught_per_step_late=20 * (r["prey_caught_late"] - 1) / r["prey_late_steps"]),
    lambda r: r.update(prey_standing_sum_late=r["prey_standing_sum_late"] - 1,
                       prey_standing_mean_late=(r["prey_standing_sum_late"] - 1) / r["prey_late_steps"]),
    # Standing sums that the final stock rules out (the stock grows by at most 100 per step).
    lambda r: r.update(prey_standing_sum=r["prey_standing_final"], prey_standing_sum_late=r["prey_standing_final"],
                       prey_standing_mean=r["prey_standing_final"] / SHORT,
                       prey_standing_mean_late=r["prey_standing_final"] / SHORT),
    # Fewer fed individual-steps than strategies that ate.
    lambda r: r.update(fed_individual_steps=1, fed_share=1 / r["individual_steps_total"]),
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


def test_min_standing_sum():
    assert r13.min_standing_sum(370, 100, 300) == 370 + 270 + 170 + 70
    assert r13.min_standing_sum(370, 100, 2) == 370 + 270 and r13.min_standing_sum(0, 100, 50) == 0
    assert r13.min_standing_sum(300, 100, 10) == 300 + 200 + 100 and r13.min_standing_sum(370, 100, 0) == 0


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
    assert sorted(p.name for p in (tmp_path / "ok").iterdir()) == ["rung13a_partial.jsonl", "rung13a_replicates.csv",
                                                                   "rung13a_row_log.jsonl"]
    assert [r["arm"] for r in out] == list(r13.ARMS) and isinstance(met, bool) and reading
    header = (tmp_path / "ok" / "rung13a_replicates.csv").read_text().splitlines()[0].split(",")
    assert "prey_caught_total" in header and "food_units_total" in header and "family_log" not in header
    bad_rows = copy.deepcopy(rows)
    bad_rows[("local_test", SEED)]["prey_caught_total"] += 10
    bad = lambda f, tasks: (bad_rows[t] for t in tasks)  # noqa: E731
    with pytest.raises(RuntimeError, match="prey balance"):
        r13.run_all(bad, "abc", tmp_path / "bad")
    assert sorted(p.name for p in (tmp_path / "bad").iterdir()) == ["rung13a_partial.jsonl"]
    short = lambda f, tasks: (rows[t] for t in list(tasks)[:-1])  # noqa: E731
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        r13.run_all(short, "abc", tmp_path / "short")
    assert sorted(p.name for p in (tmp_path / "short").iterdir()) == ["rung13a_partial.jsonl"]


def test_registered_tasks_cover_every_arm_and_seed_once():
    tasks = r13.registered_tasks()
    assert len(tasks) == len(set(tasks)) == 400 and set(tasks) == {(a, s) for a in r13.ARMS for s in r13.SEEDS}
