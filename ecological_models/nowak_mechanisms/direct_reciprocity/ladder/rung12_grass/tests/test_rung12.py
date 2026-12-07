"""Tests for rung 12 (food from local renewable grass on rung 11b's model). Unregistered seeds only."""

from __future__ import annotations

import copy
import json

import numpy as np
import pytest

from ...rung11a_grid import run as r11a
from ...rung11b_local_births import run as r11b
from ...rung11c_slow_movement import run as r11c
from .. import model as m12
from .. import run as r12
from .. import screen

SHORT = 300
SEED = 17018


def _counts(gt, gs, lt, ls, gs2=None, ls2=None):
    e1 = {"grid_test": gt, "grid_shuffled": gs, "local_test": lt, "local_shuffled": ls}
    e2 = {"grid_test": gt, "grid_shuffled": gs if gs2 is None else gs2, "local_test": lt,
          "local_shuffled": ls if ls2 is None else ls2}
    return e1, e2


# --- registration ---------------------------------------------------------------------------------------------------


def test_arms_differ_from_rung11b_only_in_the_food_rule():
    assert r12.ARMS == ("grid_test", "grid_shuffled", "local_test", "local_shuffled")
    for arm in r12.ARMS:
        cls = r12.ARM_CLASS[arm]
        assert cls.__mro__[1] is m12.GrassMixin and cls.__mro__[2] is r11b.ARM_CLASS[arm]
        assert cls.__name__ == r12.REGISTERED_CLASS[arm] and cls.birth_placement == r11b.PLACEMENT[arm]
        assert r12.FROZEN[arm] == {**r11b.FROZEN[arm], "food_source": "grass", "grass_cap": 20.0}
        new, old = r12.model_config(arm, 17000), r11b.model_config(arm, 17000)
        assert new.keys() - old.keys() == {"food_source", "grass_cap"} and all(new[k] == old[k] for k in old)
        assert new["move_probability"] == 0.2 and new["food_per_step"] == 2000 and new["grid_side"] == 30
        reg_new, reg_old = r12.REGISTERED[arm], r11b.REGISTERED[arm]
        assert {k for k in reg_new if reg_new[k] != reg_old.get(k)} == {"food_source", "grass_cap", "model_class",
                                                                        "config_fingerprint"}
    assert (r12.STEPS, r12.N_START, r12.TEST_PASS_MIN, r12.CONTROL_PASS_MAX) == (50_000, 2000, 80, 20)


def test_seeds_are_fresh():
    assert r12.SEEDS == list(range(1700, 1800))
    assert not set(r12.SEEDS) & (set(r11c.SEEDS) | set(r11b.SEEDS) | set(r11a.SEEDS))
    assert not set(r12.SEEDS) & {s for _, seeds in screen.MODES.values() for s in seeds}


def test_rung11b_is_unchanged():
    assert r11b.SEEDS == list(range(1500, 1600))
    assert {a: r11b.PINNED_FINGERPRINT[a] for a in r12.ARMS} == r12.RUNG11B_PINNED
    assert "food_source" not in r11b.model_config("local_test", 1) and "grass_cap" not in r11b.FROZEN["local_test"]
    r11b.check_setup()


def test_frozen_fingerprints_are_pinned(monkeypatch):
    for arm in r12.ARMS:
        assert r12.REGISTERED[arm]["config_fingerprint"] == r12.PINNED_FINGERPRINT[arm]
        assert r12.fingerprint(r12.FROZEN[arm]) == r12.PINNED_FINGERPRINT[arm] != r11b.PINNED_FINGERPRINT[arm]
    monkeypatch.setitem(r12.FROZEN, "local_test", {**r12.FROZEN["local_test"], "grass_cap": 30.0})
    with pytest.raises(RuntimeError, match="pinned"):
        r12.check_setup()


def test_check_setup_stops_on_changes(monkeypatch):
    r12.check_setup()
    for name, value in (("SEEDS", [14980]), ("SEEDS", list(range(1700, 1799))), ("TEST_PASS_MIN", 0),
                        ("CONTROL_PASS_MAX", 100), ("ARMS", ("grid_test", "local_test")), ("STEPS", 10_000),
                        ("GRASS_CAP", 40.0), ("FOOD_SOURCE", "packets")):
        with monkeypatch.context() as m:
            m.setattr(r12, name, value)
            with pytest.raises(RuntimeError):
                r12.check_setup()
    with monkeypatch.context() as m:  # a class without the grass rule, or the wrong rung 11b class under it
        m.setitem(r12.ARM_CLASS, "local_test", r11b.ARM_CLASS["local_test"])
        with pytest.raises(RuntimeError):
            r12.check_setup()
    with monkeypatch.context() as m:
        m.setitem(r12.ARM_CLASS, "local_test", m12.GrassGridTest)
        with pytest.raises(RuntimeError):
            r12.check_setup()
    with monkeypatch.context() as m:
        m.setitem(r11b.PINNED_FINGERPRINT, "grid_test", "0" * 16)
        with pytest.raises(RuntimeError):
            r12.check_setup()
    with monkeypatch.context() as m:  # a second configuration difference from rung 11b
        real = r12.model_config
        m.setattr(r12, "model_config", lambda *a, **k: {**real(*a, **k), "move_probability": 0.05})
        with pytest.raises(RuntimeError):
            r12.check_setup()
    with monkeypatch.context() as m:  # a configuration that carries another seed than the one asked for
        real = r12.model_config
        m.setattr(r12, "model_config", lambda arm, seed, *a, **k: {**real(arm, seed, *a, **k), "random_seed": 14980})
        with pytest.raises(RuntimeError, match="seed"):
            r12.check_setup()
        with pytest.raises(RuntimeError, match="seed"):
            r12.run_arm("grid_test", SEED, 5)
    r12.check_setup()


def test_model_rejects_a_wrong_food_configuration():
    cfg = r12.model_config("grid_test", SEED, 5)
    for bad in ({"food_source": "catches"}, {"grass_cap": 0.0}, {"grass_cap": True}, {"grass_cap": float("inf")}):
        with pytest.raises(ValueError):
            m12.GrassGridTest({**cfg, **bad})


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
    got, reading = r12.decide(*counts)
    assert got is met and phrase in reading and "food from grass" in reading
    assert "unexpected" not in reading


def test_decide_agrees_with_rung11c_on_met():
    for gt in (79, 80):
        for gs in (20, 21):
            for lt in (79, 80):
                for ls in (20, 21):
                    c = _counts(gt, gs, lt, ls)
                    assert r12.decide(*c)[0] is r11c.decide(*c)[0]


# --- the grass rule on hand-built states ----------------------------------------------------------------------------


def _model(arm="grid_test"):
    return r12.ARM_CLASS[arm](r12.model_config(arm, SEED, 50))


def test_cells_start_empty_and_regrowth_is_the_inflow_per_cell():
    model = _model()
    assert model.cells == 900 and model.grass.shape == (900,) and float(model.grass.sum()) == 0.0
    assert model.regrowth == 2000 / 900 and model.grass_cap == 20.0 and model.potential_per_step == 2000


def test_grazing_on_a_hand_built_state():
    model = _model()
    n = model.n_sites
    # Everyone on cell (0, 0), except two on cell (1, 2) and one on cell (3, 4).
    model.x[:] = 0
    model.y[:] = 0
    model.x[0], model.y[0] = 1, 2
    model.x[1], model.y[1] = 1, 2
    model.x[2], model.y[2] = 3, 4
    g = 2000 / 900
    model.grass[:] = 0.0
    model.grass[1 * 30 + 2] = 10.0   # regrows to 10 + g, split between two
    model.grass[3 * 30 + 4] = 19.0   # regrows to the cap 20 (19 + g would be above it), eaten by one
    model.grass[5 * 30 + 5] = 19.5   # empty cell: capped at 20, kept
    model.grass[6 * 30 + 6] = 3.0    # empty cell: 3 + g, kept
    food = model._draw_food()
    assert len(food) == n
    assert food[0] == food[1] == pytest.approx((10.0 + g) / 2)
    assert food[2] == pytest.approx(20.0)
    assert np.allclose(food[3:], g / (n - 3))
    assert model.grass[1 * 30 + 2] == model.grass[3 * 30 + 4] == model.grass[0] == 0.0
    assert model.grass[5 * 30 + 5] == 20.0 and model.grass[6 * 30 + 6] == pytest.approx(3.0 + g)
    # Every other (empty) cell holds exactly one step of regrowth.
    others = np.ones(900, dtype=bool)
    others[[0, 32, 94, 155, 186]] = False
    assert np.allclose(model.grass[others], g)
    lost = (19.0 + g - 20.0) + (19.5 + g - 20.0)
    assert model.grass_lost == pytest.approx(lost) and model.grass_grown == pytest.approx(2000 - lost)
    assert model.grass_eaten == pytest.approx(float(food.sum())) == pytest.approx(10.0 + g + 20.0 + g)
    assert model.food_per_step == float(np.sum(food))
    assert model.fed_individual_steps == n
    assert model.grass_occupant_weighted == pytest.approx((10.0 + g) * 2 + 20.0 * 1 + g * (n - 3))
    assert model.grass_eaten_by_strategy.sum() == pytest.approx(model.grass_eaten)


def test_an_empty_cell_fills_to_the_cap_and_the_first_arrival_eats_it():
    model = _model()
    model.x[:] = 0
    model.y[:] = 0
    for _ in range(12):  # 12 x 2.22 > 20
        model._draw_food()
    assert model.grass[7 * 30 + 7] == 20.0 and model.grass[0] == 0.0
    assert model.grass_lost > 0.0
    model.x[5], model.y[5] = 7, 7
    food = model._draw_food()
    assert food[5] == 20.0 and model.grass[7 * 30 + 7] == 0.0


def test_the_rule_makes_no_random_draws():
    model = _model("local_shuffled")
    states = [json.dumps(g.bit_generator.state, default=str) for g in (model.rng, model.food_rng, model.space_rng,
                                                                      model.shuffle_rng)]
    model._draw_food()
    assert states == [json.dumps(g.bit_generator.state, default=str)
                      for g in (model.rng, model.food_rng, model.space_rng, model.shuffle_rng)]


@pytest.mark.parametrize("cellvalues", [{3: 25.0}, {0: -1.0, 1: 1.0}, {7: float("nan")}, {7: float("inf")}])
def test_an_invalid_incoming_grass_state_stops_the_run(cellvalues):
    model = _model()
    model.x[:] = 0
    model.y[:] = 0
    for c, v in cellvalues.items():
        model.grass[c] = v
    with pytest.raises(RuntimeError, match="before regrowth"):
        model._draw_food()


def test_a_broken_balance_stops_the_run(monkeypatch):
    model = _model()
    real = np.minimum

    class Leaky:  # a regrowth step that hands out grass it then also keeps
        def __getattr__(self, name):
            return getattr(np, name)

        @staticmethod
        def bincount(*a, **k):
            out = np.bincount(*a, **k)
            return out + 1 if "weights" not in k and len(out) == 900 else out

    assert real is np.minimum
    monkeypatch.setattr(m12, "np", Leaky())
    with pytest.raises(RuntimeError, match="grass balance"):
        model._draw_food()


def test_grazing_uses_the_positions_after_the_move_and_before_deaths_and_births():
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
    assert model.births_total > 0 and model.grass_food_steps == 40


def test_the_late_window_excludes_earlier_steps():
    cfg = r12.model_config("grid_test", SEED, 10_000 + 8)  # the late window is the last 10,000 steps
    model = m12.GrassGridTest(cfg)
    eaten = []
    for _ in range(20):
        before = model.grass_eaten
        model.step()
        eaten.append(model.grass_eaten - before)
    assert model.grass_food_steps == 20 and model.grass_late_steps == 12
    assert model.grass_eaten_late == pytest.approx(sum(eaten[8:]))
    assert 0.0 < model.grass_eaten_late < model.grass_eaten and model.grass_standing_sum_late < model.grass_standing_sum


def test_the_food_stream_is_never_used_in_a_run():
    model = _model("local_test")
    before = json.dumps(model.food_rng.bit_generator.state, default=str)
    for _ in range(50):
        model.step()
    assert json.dumps(model.food_rng.bit_generator.state, default=str) == before
    assert int(model.food_by_strategy.sum()) == 0 and int(model.food_squared_sum) == 0
    assert model.grass_food_steps == 50


# --- runs -----------------------------------------------------------------------------------------------------------


def relax(monkeypatch, row):
    reg = {**r12.REGISTERED[row["arm"]]}
    for key in reg:
        reg[key] = row[key]
    monkeypatch.setitem(r12.REGISTERED, row["arm"], reg)


@pytest.fixture(scope="module")
def short_rows():
    return {arm: r12.run_arm(arm, SEED, SHORT) for arm in r12.ARMS}


def test_short_rows_validate(monkeypatch, short_rows):
    for arm, row in short_rows.items():
        assert row["food_source"] == "grass" and row["grass_cap"] == 20.0 and row["move_probability"] == 0.2
        assert row["model_class"] == r12.REGISTERED_CLASS[arm] and row["extinct_step"] == ""
        assert not any(k in row for k in r12.INHERITED_FOOD_FIELDS)
        relax(monkeypatch, row)
        r12.validate_row(row, SHORT)
        json.dumps(row)
        assert row["grass_food_steps"] == SHORT and row["grass_potential_total"] == 2000 * SHORT
        assert row["grass_grown_total"] + row["grass_lost_total"] == pytest.approx(2000 * SHORT)
        assert row["grass_grown_total"] == pytest.approx(row["grass_eaten_total"] + row["grass_standing_final"])
        assert 0.0 < row["grass_eaten_per_step"] < 2000.0 and row["occupants_per_unit_eaten"] >= 1.0
    assert short_rows["local_test"]["newborn_position_checks"] == short_rows["local_test"]["births_total"] > 0
    assert short_rows["grid_test"]["newborn_position_checks"] == 0


def test_registered_metadata_is_checked(monkeypatch, short_rows):
    row = short_rows["local_test"]
    with pytest.raises(RuntimeError, match="registered"):  # a short horizon is not the registration
        r12.validate_row(row)
    with pytest.raises(RuntimeError, match="config_fingerprint"):  # the fingerprint covers the horizon
        r12.validate_row(row, SHORT)
    relax(monkeypatch, row)
    r12.validate_row(row, SHORT)
    for key, value in (("grass_cap", 40.0), ("food_source", "catches"), ("model_class", "LocalTest"),
                       ("move_probability", 0.05), ("grid_side", 31)):
        with pytest.raises(RuntimeError, match=key):
            r12.validate_row({**row, key: value}, SHORT)


@pytest.mark.parametrize("arm", ["local_shuffled", "grid_test"])
def test_a_run_reproduces_the_pilot_on_the_same_seed(arm):
    """The pilot screen's grass rule and the registered model give the same run for the same seed."""
    mine = r12.run_arm(arm, 14980, 150)
    theirs = screen.job((arm, "grass", 14980, 150))
    for key in ("final_mean_cooperation_rate", "final_ALLD_frequency", "n_after_final", "fam_r_pair_steps",
                "fam_pair_steps", "retention", "unpaired_share", "births_total", "deaths_total", "moves_total",
                "end_store_min"):
        assert mine[key] == theirs[key], key
    assert mine["grass_eaten_per_step"] == pytest.approx(theirs["eaten_per_step"], rel=1e-12)


def test_food_differs_from_rung11b_on_the_same_seed():
    grass = r12.run_arm("grid_test", SEED, 100)
    catches = r11b.run_arm("grid_test", SEED, 100)
    assert catches["food_units_total"] == 2000 * 100 and grass["grass_eaten_total"] < 2000 * 100
    assert grass["fed_share"] > 0.99  # everyone on a cell with grass eats every step


def test_repeatability():
    a = r12.run_arm("local_shuffled", 17020, 200)
    b = r12.run_arm("local_shuffled", 17020, 200)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


@pytest.mark.parametrize("change", [
    lambda r: r.update(grass_eaten_total=r["grass_eaten_total"] + 1.0),
    lambda r: r.update(grass_grown_total=r["grass_grown_total"] + 1.0),
    lambda r: r.update(grass_lost_total=-5.0),
    lambda r: r.update(grass_standing_final=r["grass_standing_final"] + 1.0),
    lambda r: r.update(grass_eaten_TFT=r["grass_eaten_TFT"] + 1.0),
    lambda r: r.update(grass_potential_total=r["grass_potential_total"] + 2000),
    lambda r: r.update(grass_food_steps=r["grass_food_steps"] - 1),
    lambda r: r.update(grass_eaten_per_step=2000.0),
    lambda r: r.update(food_per_individual_step_TFT=1.0),
    lambda r: r.update(fed_individual_steps=r["individual_steps_total"] + 1),
    lambda r: r.update(fed_share=0.5),
    lambda r: r.update(occupants_per_unit_eaten=1.0),
    lambda r: r.update(grass_residual_max=1.0),
    lambda r: r.update(grass_regrowth_per_cell=2.0),
    lambda r: r.update(grass_eaten_late=r["grass_eaten_total"] + 5.0),
    lambda r: r.update(food_units_total=600000),
    lambda r: r.update(fed_individual_steps=r["fed_individual_steps"] - 1,
                       fed_share=(r["fed_individual_steps"] - 1) / r["individual_steps_total"]),
    # A coordinated impossible history: nothing eaten, nothing standing, all regrowth lost, all rates consistent.
    lambda r: r.update(grass_eaten_total=0.0, grass_eaten_late=0.0, grass_standing_final=0.0, grass_grown_total=0.0,
                       grass_lost_total=float(r["grass_potential_total"]), grass_eaten_per_step=0.0,
                       grass_eaten_per_step_late=0.0, grass_occupant_weighted=0.0, occupants_per_unit_eaten="",
                       fed_individual_steps=0, fed_share=0.0,
                       **{f"grass_eaten_{n}": 0.0 for n in r12.STRATEGY_NAMES},
                       **{f"food_per_individual_step_{n}": (0.0 if r[f"individual_steps_{n}"] else "")
                          for n in r12.STRATEGY_NAMES}),
    lambda r: r.update(grass_eaten_late=r["grass_eaten_late"] - 1.0,
                       grass_eaten_per_step_late=(r["grass_eaten_late"] - 1.0) / r["grass_late_steps"]),
    lambda r: r.update(grass_standing_sum_late=r["grass_standing_sum_late"] - 1.0,
                       grass_standing_mean_late=(r["grass_standing_sum_late"] - 1.0) / r["grass_late_steps"]),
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
    r12.validate_row(row, SHORT)
    change(row)
    with pytest.raises(RuntimeError):
        r12.validate_row(row, SHORT)


def test_validate_needs_every_arm_and_seed_once(monkeypatch, short_rows):
    monkeypatch.setattr(r12, "SEEDS", [SEED])
    for row in short_rows.values():
        relax(monkeypatch, row)
    rows = list(short_rows.values())
    r12.validate(rows, SHORT)
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        r12.validate(rows[:-1], SHORT)
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        r12.validate(rows + rows[:1], SHORT)
    with pytest.raises(RuntimeError, match="non-integer seed"):
        r12.validate([{**rows[0], "seed": float(SEED)}, *rows[1:]], SHORT)


def test_run_all_writes_outputs_only_for_a_valid_batch(monkeypatch, tmp_path, short_rows):
    monkeypatch.setattr(r12, "SEEDS", [SEED])
    monkeypatch.setattr(r12, "check_setup", lambda: None)
    monkeypatch.setattr(r12, "STEPS", SHORT)
    for row in short_rows.values():
        relax(monkeypatch, row)
    rows = {(r["arm"], r["seed"]): {**copy.deepcopy(r), "wall_seconds": 0.0} for r in short_rows.values()}
    good = lambda f, tasks: (rows[t] for t in tasks)  # noqa: E731
    met, reading, e1, e2, out = r12.run_all(good, "abc", tmp_path / "ok")
    assert sorted(p.name for p in (tmp_path / "ok").iterdir()) == ["rung12_partial.jsonl", "rung12_replicates.csv",
                                                                   "rung12_row_log.jsonl"]
    assert [r["arm"] for r in out] == list(r12.ARMS) and isinstance(met, bool) and reading
    header = (tmp_path / "ok" / "rung12_replicates.csv").read_text().splitlines()[0].split(",")
    assert "grass_eaten_total" in header and "food_units_total" not in header and "family_log" not in header
    bad_rows = copy.deepcopy(rows)
    bad_rows[("local_test", SEED)]["grass_eaten_total"] += 10.0
    bad = lambda f, tasks: (bad_rows[t] for t in tasks)  # noqa: E731
    with pytest.raises(RuntimeError, match="grass balance"):
        r12.run_all(bad, "abc", tmp_path / "bad")
    assert sorted(p.name for p in (tmp_path / "bad").iterdir()) == ["rung12_partial.jsonl"]
    short = lambda f, tasks: (rows[t] for t in list(tasks)[:-1])  # noqa: E731
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        r12.run_all(short, "abc", tmp_path / "short")
    assert sorted(p.name for p in (tmp_path / "short").iterdir()) == ["rung12_partial.jsonl"]


def test_registered_tasks_cover_every_arm_and_seed_once():
    tasks = r12.registered_tasks()
    assert len(tasks) == len(set(tasks)) == 400 and set(tasks) == {(a, s) for a in r12.ARMS for s in r12.SEEDS}
