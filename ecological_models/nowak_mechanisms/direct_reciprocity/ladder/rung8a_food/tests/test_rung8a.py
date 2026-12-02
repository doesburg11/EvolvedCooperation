"""Tests for rung 8a (food from the environment). All simulations use unregistered seeds (not 1000-1099)."""

from __future__ import annotations

import io
import json
import math
import subprocess
import sys
import tarfile
from pathlib import Path

import numpy as np
import pytest

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_IDS,
    STRATEGY_NAMES,
)

from ...rung6b_bounded_memory import run as rung6b
from ...rung7a_energy_store import run as rung7a
from ...rung7b_birth_cost import run as rung7b
from ...rung7b_birth_cost.model import BirthCostStoreFailedHelpAsyncModel, BirthCostStoreShuffledFailedHelpAsyncModel
from ...rung7b_birth_cost.tests import test_rung7b as t7b
from .. import run as rung8a
from ..model import FoodBirthCostStoreFailedHelpAsyncModel, FoodBirthCostStoreShuffledFailedHelpAsyncModel

REPO = Path(__file__).resolve().parents[6]
RUNG7B_RUN_COMMIT = "5322274"
OLD_CLASS = {"test": BirthCostStoreFailedHelpAsyncModel, "shuffled": BirthCostStoreShuffledFailedHelpAsyncModel,
             "p0": BirthCostStoreFailedHelpAsyncModel, "unconditional": BirthCostStoreFailedHelpAsyncModel}
NEW_CLASS = {"test": FoodBirthCostStoreFailedHelpAsyncModel, "shuffled": FoodBirthCostStoreShuffledFailedHelpAsyncModel,
             "p0": FoodBirthCostStoreFailedHelpAsyncModel, "unconditional": FoodBirthCostStoreFailedHelpAsyncModel}


def small_model(arm="test", n=8, seed=10900, **overrides):
    cfg = {**rung8a.model_config(arm, seed, steps=10, n_sites=n), **overrides}
    return NEW_CLASS[arm](cfg)


class _ScriptedFood:
    """Scripted food units: each call returns the next array of unit recipients."""

    def __init__(self, draws):
        self.draws = [np.asarray(d) for d in draws]

    def integers(self, low, high, size):
        d = self.draws.pop(0)
        assert low == 0 and len(d) == size
        return d


# --- frozen configuration ----------------------------------------------------------------------------------


def test_frozen_config_is_rung7b_at_its_run_commit_plus_the_food_keys(tmp_path):
    archive = subprocess.run(
        ["git", "archive", RUNG7B_RUN_COMMIT, "ecological_models/__init__.py", "ecological_models/nowak_mechanisms",
         "moran_models/__init__.py", "moran_models/nowak_mechanisms/__init__.py",
         "moran_models/nowak_mechanisms/direct_reciprocity", "moran_models/interaction_kernel"],
        cwd=REPO, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(archive)).extractall(tmp_path, filter="data")
    code = (f"import json, sys\nsys.path.insert(0, {str(tmp_path)!r})\n"
            "from ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung7b_birth_cost import run as r\n"
            "print(json.dumps({'file': r.__file__, **{a: r.FROZEN[a] for a in r.ARMS}}))\n")
    proc = subprocess.run([sys.executable, "-I", "-c", code], cwd=tmp_path, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    old = json.loads(proc.stdout)
    assert old["file"].startswith(str(tmp_path))
    for arm in rung8a.ARMS:
        assert rung8a.FROZEN[arm] == {**old[arm], "food_per_step": 2000, "food_distribution": "random"}


def test_effective_config_passes_the_pre_run_check():
    rung8a.check_setup()
    for arm in rung8a.ARMS:
        assert rung8a.scientific(rung8a.model_config(arm, 10901)) == rung8a.FROZEN[arm]


@pytest.mark.parametrize("key, value", [("FOOD_PER_STEP", 1999), ("FOOD_DISTRIBUTION", "even")])
def test_pre_run_check_stops_on_a_changed_food_key(monkeypatch, key, value):
    monkeypatch.setattr(rung8a, key, value)
    with pytest.raises((RuntimeError, ValueError)):
        rung8a.check_setup()


def test_pre_run_check_stops_on_a_changed_rung7b_setting(monkeypatch):
    monkeypatch.setattr(rung7b, "BIRTH_COST", 50.0)
    with pytest.raises(RuntimeError, match="birth_cost"):
        rung8a.check_setup()


@pytest.mark.parametrize("swap", [FoodBirthCostStoreShuffledFailedHelpAsyncModel, BirthCostStoreFailedHelpAsyncModel])
def test_pre_run_check_stops_on_a_swapped_class(monkeypatch, swap):
    monkeypatch.setitem(rung8a.ARM_CLASS, "unconditional", swap)
    with pytest.raises(RuntimeError, match="model class"):
        rung8a.check_setup()


def test_constants():
    assert rung8a.SEEDS == list(range(1000, 1100))
    assert (rung8a.N_SITES, rung8a.STEPS, rung8a.MEMORY_CAPACITY, rung8a.BIRTH_COST) == (2000, 50_000, 5, 100.0)
    assert (rung8a.FOOD_PER_STEP, rung8a.FOOD_DISTRIBUTION) == (2000, "random")
    assert rung8a.FOOD_PER_STEP == rung8a.N_SITES * rung8a.BASELINE_INCOME
    assert (rung8a.COOP_MIN, rung8a.RECIP_MIN, rung8a.ALLD_MAX) == (0.60, 0.50, 0.25)
    assert rung8a.ARMS == ("test", "shuffled", "p0", "unconditional")
    assert (rung8a.TEST_PASS_MIN, rung8a.CONTROL_PASS_MAX) == (80, 20)
    assert len({rung8a.REGISTERED[a]["config_fingerprint"] for a in rung8a.ARMS}) == 3
    assert rung8a.REGISTERED["test"]["config_fingerprint"] != rung7b.REGISTERED["test"]["config_fingerprint"]
    assert set(rung8a.SEEDS).isdisjoint(rung7b.SEEDS)


def test_reduced_n_configs_set_food_to_n_times_y():
    assert rung8a.model_config("test", 10902, steps=1, n_sites=10)["food_per_step"] == 10
    assert rung8a.model_config("test", 10902, steps=1, n_sites=200)["food_per_step"] == 200
    assert rung8a.model_config("test", 10902)["food_per_step"] == 2000


# --- reduction to rung 7b: food_distribution = "even" ------------------------------------------------------


@pytest.mark.parametrize("arm", ("test", "shuffled", "p0", "unconditional"))
def test_even_food_reproduces_rung7b_exactly(arm):
    cfg = rung8a.model_config(arm, 10903, steps=600, n_sites=200)
    old = OLD_CLASS[arm]({k: v for k, v in cfg.items() if not k.startswith("food_")})
    new = NEW_CLASS[arm]({**cfg, "food_distribution": "even"})
    for _ in range(600):
        old.step()
        new.step()
    assert new.history == old.history
    for field in ("strategy", "lineage", "store", "age", "latest_fitness", "latest_payoff", "own_view",
                  "partner_view", "remembered", "last_met", "previous_partner", "last_action",
                  "funded_by_strategy", "barred_draws", "present_draws", "barred_draws_late", "present_draws_late",
                  "gives_by_strategy", "received_by_strategy", "individual_steps"):
        assert np.array_equal(getattr(new, field), getattr(old, field)), field
    assert new.memory == old.memory
    assert new.rng.bit_generator.state == old.rng.bit_generator.state
    if arm == "shuffled":
        assert new.shuffle_rng.bit_generator.state == old.shuffle_rng.bit_generator.state
    for field in ("failed_gives", "intended_gives", "parent_draws", "young_parent_draws", "young_population_sum",
                  "funded_births", "unfunded_births", "self_replacements_eligible", "self_replacements_fallback",
                  "no_eligible_draws", *rung6b.COUNT_FIELDS):
        assert getattr(new, field) == getattr(old, field), field
    assert new.food_rng.bit_generator.state == np.random.default_rng([10903, 2]).bit_generator.state  # no draws


def test_random_food_keeps_the_main_stream_on_the_first_step_and_uses_its_own_stream():
    cfg = rung8a.model_config("shuffled", 10904, steps=5, n_sites=200)
    even = NEW_CLASS["shuffled"]({**cfg, "food_distribution": "even"})
    rand = NEW_CLASS["shuffled"](cfg)
    even.step()
    rand.step()
    assert np.array_equal(even.latest_payoff, rand.latest_payoff)  # same pairs and acts
    assert even.history[0]["mean_cooperation_rate"] == rand.history[0]["mean_cooperation_rate"]
    assert np.array_equal(even.last_action, rand.last_action)
    assert even.shuffle_rng.bit_generator.state == rand.shuffle_rng.bit_generator.state
    reference = np.random.default_rng([10904, 2])
    expected = np.bincount(reference.integers(0, 200, size=200), minlength=200)
    assert np.array_equal(rand.latest_food, expected)
    assert rand.food_rng.bit_generator.state == reference.bit_generator.state
    assert not np.array_equal(even.store, rand.store)


# --- the food draw ---------------------------------------------------------------------------------------------


def test_frozen_sampling_of_the_food_stream():
    m = small_model("test", n=50, seed=31, food_per_step=50)
    totals = np.zeros(50)
    squares = np.zeros(50)
    steps = 100_000
    for _ in range(steps):
        food = m._draw_food()
        totals += food
        squares += food * food
    mean = totals / steps
    var = squares / steps - mean ** 2
    assert np.max(np.abs(mean - 1.0)) < 0.02
    assert np.max(np.abs(var / (1 - 1 / 50) - 1.0)) < 0.05
    slope = np.polyfit(np.arange(50), mean, 1)[0]
    assert abs(slope) < 5e-4
    assert int(m.food_by_strategy.sum()) == 50 * steps
    assert m.food_squared_sum == int(squares.sum())


def test_food_squared_sum_and_variance_on_scripted_draws():
    m = small_model("test", n=8, food_per_step=8)
    m.food_rng = _ScriptedFood([[0] * 8, list(range(8)), [7, 7, 1, 1, 2, 2, 3, 3]])
    for _ in range(3):
        m._draw_food()
    assert m.food_squared_sum == 64 + 8 + 16
    assert rung8a.food_variance(m.food_squared_sum, 8, 3, 8) == pytest.approx(88 / 24 - 1.0)


def test_food_per_strategy_uses_the_strategies_during_the_step():
    m = small_model("test", n=8, food_per_step=8)
    ids = STRATEGY_IDS
    m.strategy[:] = [ids["ALLD"], ids["TFT"], ids["TFT"], ids["GTFT"], ids["WSLS"], ids["WSLS"], ids["ALLC"],
                     ids["ALLD"]]
    m.food_rng = _ScriptedFood([[0, 0, 1, 3, 7, 7, 7, 5]])
    food = m._draw_food()
    assert list(food) == [2.0, 1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 3.0]
    assert m.food_by_strategy[ids["ALLD"]] == 5
    assert m.food_by_strategy[ids["TFT"]] == 1
    assert m.food_by_strategy[ids["GTFT"]] == 1
    assert m.food_by_strategy[ids["WSLS"]] == 1
    assert m.food_by_strategy[ids["ALLC"]] == 0


def test_food_counts_on_a_scripted_step_use_the_strategies_before_the_replacement():
    m = small_model("test", n=8, food_per_step=8)
    ids = STRATEGY_IDS
    m.strategy[:] = [ids["ALLD"], ids["TFT"], ids["TFT"], ids["GTFT"], ids["WSLS"], ids["WSLS"], ids["ALLC"],
                     ids["GTFT"]]
    m.store[:] = 100.0
    m.store[0] = 500.0
    m.food_rng = _ScriptedFood([[3, 3, 3, 0, 1, 2, 4, 7]])
    original = m._apply_moran_replacement

    def scripted_replacement(weight):
        m.rng = t7b._ScriptedRng(parent=0, death=3, mutation_draw=0.99)  # ALLD at site 0 replaces GTFT at site 3
        original(weight)

    m._apply_moran_replacement = scripted_replacement
    m.step()
    assert m.strategy[3] == ids["ALLD"] and m.funded_births == 1
    assert m.food_by_strategy[ids["GTFT"]] == 4  # site 3's three units and site 7's one, counted as GTFT
    assert m.food_by_strategy[ids["ALLD"]] == 1
    assert m.food_by_strategy[ids["TFT"]] == 2 and m.food_by_strategy[ids["WSLS"]] == 1
    assert m.food_by_strategy[ids["ALLC"]] == 0
    out = rung8a.food_diagnostics(m, 1)
    assert m.individual_steps[ids["GTFT"]] == 2 and out["food_per_individual_step_GTFT"] == 2.0
    assert out["food_per_individual_step_ALLD"] == 1.0 and out["food_per_individual_step_ALLC"] == 0.0
    assert out["food_squared_sum"] == 9 + 1 + 1 + 1 + 1 + 1
    assert out["food_variance"] == pytest.approx(14 / 8 - 1.0)


def test_even_food_counters_record_y_per_individual():
    m = small_model("test", n=8, food_per_step=8, food_distribution="even")
    for _ in range(3):
        m.step()
    out = rung8a.food_diagnostics(m, 3)
    assert sum(out[f"food_units_{n}"] for n in STRATEGY_NAMES) == 24
    assert out["food_squared_sum"] == 24 and out["food_variance"] == 0.0


def _valid_food_row():
    r = {"food_per_step": 4, "n_sites": 4, **{f"individual_steps_{n}": 2 for n in STRATEGY_NAMES}}
    r.update({f"food_units_{n}": 2 for n in STRATEGY_NAMES})
    r.update({f"food_per_individual_step_{n}": 1.0 for n in STRATEGY_NAMES})
    r.update({"food_squared_sum": 12, "food_variance": rung8a.food_variance(12, 4, 2, 4)})
    r["individual_steps_ALLC"], r["food_units_ALLC"], r["food_per_individual_step_ALLC"] = 0, 0, ""
    r["food_units_ALLD"], r["food_per_individual_step_ALLD"] = 2, 1.0
    r["food_units_TFT"] = 2
    return r


def test_validate_food_accepts_an_absent_strategy():
    r = _valid_food_row()
    r["food_units_GTFT"], r["food_per_individual_step_GTFT"] = 4, 2.0  # totals: 0 + 2 + 2 + 4 = 8 = F x steps
    r["food_units_WSLS"], r["food_per_individual_step_WSLS"] = 0, 0.0
    rung8a.validate_food(r, "row", 2)


@pytest.mark.parametrize("mutate", [
    lambda r: r.update(food_units_ALLC=1, food_units_GTFT=3, food_per_individual_step_GTFT=1.5),
    lambda r: r.update(food_per_individual_step_ALLC=0.0),
    lambda r: r.update(food_units_TFT=-2, food_units_GTFT=8, food_per_individual_step_GTFT=4.0,
                       food_per_individual_step_TFT=-1.0),
    lambda r: r.update(food_per_individual_step_TFT=math.inf),
])
def test_validate_food_rejects_absent_negative_and_infinite_cases(mutate):
    r = _valid_food_row()
    r["food_units_GTFT"], r["food_per_individual_step_GTFT"] = 4, 2.0
    r["food_units_WSLS"], r["food_per_individual_step_WSLS"] = 0, 0.0
    mutate(r)
    with pytest.raises(RuntimeError):
        rung8a.validate_food(r, "row", 2)


def test_the_store_update_uses_the_step_s_food():
    m = small_model("test", n=8, food_per_step=8)
    m.food_rng = _ScriptedFood([[0, 0, 0, 1, 1, 2, 5, 5]])
    store_before = m.store.copy()
    replaced = {}
    m._apply_moran_replacement = lambda weight: replaced.setdefault("w", weight.copy())  # no replacement
    m.step()
    food = np.array([3, 2, 1, 0, 0, 2, 0, 0], dtype=float)
    expected = ((1 - m.leak) * store_before + food) + m.latest_payoff
    assert np.array_equal(m.store, expected)
    assert np.array_equal(replaced["w"], m.leak * expected)
    assert np.array_equal(m.latest_food, food)


@pytest.mark.parametrize("overrides", [
    {"food_per_step": 7},
    {"food_per_step": -8},
    {"food_per_step": 8.0},
    {"food_per_step": True},
    {"food_distribution": "lumpy"},
    {"food_per_step": 16, "baseline_income": 1.0},
])
def test_invalid_food_settings_are_refused(overrides):
    for arm in ("test", "shuffled"):
        with pytest.raises(ValueError):
            small_model(arm, n=8, **overrides)


# --- the runner -----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("arm", rung8a.ARMS)
def test_short_run_at_n2000_is_deterministic_and_valid(arm):
    a = rung8a.run_arm(arm, 10929, steps=30)
    assert a == rung8a.run_arm(arm, 10929, steps=30)
    assert a["n_sites"] == 2000 and a["food_per_step"] == 2000 and a["history_length"] == 30
    assert a["model_class"] == rung8a.REGISTERED_CLASS[arm]
    rung6b.validate_memory(a, arm, 30)
    rung7a.validate_store(a, arm, 30)
    rung7b.validate_births(a, arm, 30)
    rung8a.validate_food(a, arm, 30)
    assert 0.9 < a["food_variance"] < 1.1


def _instrumented(name, calls):
    base = t7b._instrumented(name, calls)

    def __init__(self, cfg):
        base.__init__(self, cfg)
        self.food_per_step = cfg["food_per_step"]
        self.food_by_strategy = np.zeros(5, dtype=np.int64)
        self.food_squared_sum = 0

    def step(self):
        base.step(self)
        self.food_by_strategy += self.counts  # one unit per individual per step
        self.food_squared_sum += int(self.n_sites)
        if self.steps == int(self.cfg["simulation_steps"]):
            calls[-1] = calls[-1] + (self.cfg["food_per_step"], self.cfg["food_distribution"])

    return type(name, (base,), {"__init__": __init__, "step": step})


def test_production_path_dispatches_arms_keys_and_metadata(monkeypatch, tmp_path):
    calls, checks = [], []
    stubs = {arm: _instrumented(rung8a.REGISTERED_CLASS[arm], calls) for arm in rung8a.ARMS}
    monkeypatch.setattr(rung8a, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung8a, "check_setup", lambda: checks.append(len(calls)))
    met, counts, rows = rung8a.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert checks == [0]
    assert met is False and counts == {"test": 100, "shuffled": 100, "p0": 100, "unconditional": 100}
    assert len(calls) == 400 and {c[2:5] for c in calls} == {(2000, 50_000, 100.0)}
    assert {c[6:] for c in calls} == {(2000, "random")}
    assert sorted(c[5] for c in calls) == [0.0] * 300 + [1.0] * 100
    for r in rows:
        assert r["config_fingerprint"] == rung8a.REGISTERED[r["arm"]]["config_fingerprint"]
        assert r["food_units_GTFT"] == 1400 * 50_000 and r["food_per_individual_step_GTFT"] == 1.0
        assert r["food_variance"] == 0.0
    assert len((tmp_path / "rung8a_partial.jsonl").read_text().splitlines()) == 400
    csv_lines = (tmp_path / "rung8a_replicates.csv").read_text().splitlines()
    assert len(csv_lines) == 401 and csv_lines[1].startswith("abc123,test,1000")


def test_an_invalid_set_writes_no_csv(monkeypatch, tmp_path):
    calls = []
    stubs = {arm: _instrumented(rung8a.REGISTERED_CLASS[arm], calls) for arm in rung8a.ARMS}
    monkeypatch.setattr(rung8a, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung8a, "check_setup", lambda: None)
    monkeypatch.setattr(rung8a, "registered_tasks", lambda: [("test", 1000)])
    with pytest.raises(RuntimeError, match="missing"):
        rung8a.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert not (tmp_path / "rung8a_replicates.csv").exists()


def _food_fields():
    out = {}
    for name in STRATEGY_NAMES:
        out.update({f"food_units_{name}": 20_000_000, f"food_per_individual_step_{name}": 1.0})
    out.update({"food_squared_sum": 199_950_000, "food_variance": 199_950_000 / 100_000_000 - 1.0})
    return out


def _rows(test_ok, shuffled_ok):
    rows = t7b._rows(test_ok, shuffled_ok)
    for r in rows:
        r["seed"] = r["seed"] + 100
        r.update({**rung8a.REGISTERED[r["arm"]], **_food_fields()})
    return rows


def test_verdict_boundaries_ignore_the_reported_arms():
    assert rung8a.verdict(_rows(80, 20)) == (True, {"test": 80, "shuffled": 20, "p0": 100, "unconditional": 0})
    assert rung8a.verdict(_rows(79, 20))[0] is False
    assert rung8a.verdict(_rows(80, 21))[0] is False


@pytest.mark.parametrize("mutate", [
    lambda r: r[3].update(food_per_step=1999),
    lambda r: r[3].update(food_per_step=2000.0),
    lambda r: r[3].update(food_distribution="even"),
    lambda r: r[350].update(config_fingerprint=rung8a.REGISTERED["test"]["config_fingerprint"]),
    lambda r: r[3].update(model_class="BirthCostStoreFailedHelpAsyncModel"),
    lambda r: r[3].update(food_units_ALLC=20_000_001),
    lambda r: r[3].update(food_units_ALLC=19_999_999, food_units_ALLD=20_000_001),
    lambda r: r[3].update(food_units_ALLC=20_000_000.0),
    lambda r: r[3].update(food_per_individual_step_ALLC=1.1),
    lambda r: r[3].update(food_per_individual_step_ALLC=""),
    lambda r: r[3].update(food_squared_sum=99_999_999),
    lambda r: r[3].update(food_squared_sum=199_950_000.0),
    lambda r: r[3].update(food_variance=1.0),
    lambda r: r[3].update(food_variance=math.nan),
    lambda r: r[3].update(funded_births=49_001),
    lambda r: r[3].update(seed=900),
    lambda r: r.pop(),
])
def test_invalid_rows_give_no_verdict(mutate):
    rows = _rows(80, 20)
    mutate(rows)
    with pytest.raises(RuntimeError):
        rung8a.verdict(rows)
