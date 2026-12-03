"""Tests for rung 8b (lumpy food). All simulations use unregistered seeds (not 1100-1199)."""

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
    COOPERATE,
    DEFECT,
    STRATEGY_IDS,
    STRATEGY_NAMES,
)

from ...rung6b_bounded_memory import run as rung6b
from ...rung7a_energy_store import run as rung7a
from ...rung7b_birth_cost import run as rung7b
from ...rung8a_food import run as rung8a
from ...rung8a_food.model import FoodBirthCostStoreFailedHelpAsyncModel, FoodBirthCostStoreShuffledFailedHelpAsyncModel
from ...rung8a_food.tests import test_rung8a as t8a
from .. import run as rung8b
from ..model import (
    N_BINS,
    LumpyFoodBirthCostStoreFailedHelpAsyncModel,
    LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel,
    store_bins,
)

REPO = Path(__file__).resolve().parents[6]
RUNG8A_RUN_COMMIT = "15fbb28"
OLD_CLASS = {"test": FoodBirthCostStoreFailedHelpAsyncModel, "shuffled": FoodBirthCostStoreShuffledFailedHelpAsyncModel,
             "p0": FoodBirthCostStoreFailedHelpAsyncModel, "unconditional": FoodBirthCostStoreFailedHelpAsyncModel}
NEW_CLASS = {"test": LumpyFoodBirthCostStoreFailedHelpAsyncModel,
             "shuffled": LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel,
             "p0": LumpyFoodBirthCostStoreFailedHelpAsyncModel,
             "unconditional": LumpyFoodBirthCostStoreFailedHelpAsyncModel}


def small_model(arm="test", n=20, seed=11900, **overrides):
    cfg = {**rung8b.model_config(arm, seed, steps=10, n_sites=n), **overrides}
    return NEW_CLASS[arm](cfg)


# --- frozen configuration ----------------------------------------------------------------------------------


def test_frozen_config_is_rung8a_at_its_run_commit_plus_the_catch_size(tmp_path):
    archive = subprocess.run(
        ["git", "archive", RUNG8A_RUN_COMMIT, "ecological_models/__init__.py", "ecological_models/nowak_mechanisms",
         "moran_models/__init__.py", "moran_models/nowak_mechanisms/__init__.py",
         "moran_models/nowak_mechanisms/direct_reciprocity", "moran_models/interaction_kernel"],
        cwd=REPO, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(archive)).extractall(tmp_path, filter="data")
    code = (f"import json, sys\nsys.path.insert(0, {str(tmp_path)!r})\n"
            "from ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8a_food import run as r\n"
            "print(json.dumps({'file': r.__file__, **{a: r.FROZEN[a] for a in r.ARMS}}))\n")
    proc = subprocess.run([sys.executable, "-I", "-c", code], cwd=tmp_path, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    old = json.loads(proc.stdout)
    assert old["file"].startswith(str(tmp_path))
    for arm in rung8b.ARMS:
        assert rung8b.FROZEN[arm] == {**old[arm], "catch_size": 20}


def test_effective_config_passes_the_pre_run_check():
    rung8b.check_setup()
    for arm in rung8b.ARMS:
        assert rung8b.scientific(rung8b.model_config(arm, 11901)) == rung8b.FROZEN[arm]


@pytest.mark.parametrize("module, key, value", [
    ("rung8b", "CATCH_SIZE", 25), ("rung8a", "FOOD_PER_STEP", 1999), ("rung8a", "FOOD_DISTRIBUTION", "even"),
    ("rung7b", "BIRTH_COST", 50.0),
])
def test_pre_run_check_stops_on_a_changed_setting(monkeypatch, module, key, value):
    monkeypatch.setattr({"rung8b": rung8b, "rung8a": rung8a, "rung7b": rung7b}[module], key, value)
    with pytest.raises((RuntimeError, ValueError)):
        rung8b.check_setup()


@pytest.mark.parametrize("swap", [LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel,
                                  FoodBirthCostStoreFailedHelpAsyncModel])
def test_pre_run_check_stops_on_a_swapped_class(monkeypatch, swap):
    monkeypatch.setitem(rung8b.ARM_CLASS, "unconditional", swap)
    with pytest.raises(RuntimeError, match="model class"):
        rung8b.check_setup()


def test_constants():
    assert rung8b.SEEDS == list(range(1100, 1200))
    assert (rung8b.N_SITES, rung8b.STEPS, rung8b.CATCH_SIZE, rung8b.SETUP_CHECK_N) == (2000, 50_000, 20, 20)
    assert (rung8b.COOP_MIN, rung8b.RECIP_MIN, rung8b.ALLD_MAX) == (0.60, 0.50, 0.25)
    assert rung8b.ARMS == ("test", "shuffled", "p0", "unconditional")
    assert (rung8b.TEST_PASS_MIN, rung8b.CONTROL_PASS_MAX) == (80, 20)
    assert len({rung8b.REGISTERED[a]["config_fingerprint"] for a in rung8b.ARMS}) == 3
    assert rung8b.REGISTERED["test"]["config_fingerprint"] != rung8a.REGISTERED["test"]["config_fingerprint"]
    assert set(rung8b.SEEDS).isdisjoint(rung8a.SEEDS)
    assert rung8b.HISTORY_STEPS == list(range(1000, 50_001, 1000))
    assert 2000 % rung8b.CATCH_SIZE == 0 and rung8b.SETUP_CHECK_N % rung8b.CATCH_SIZE == 0


# --- reduction to rung 8a: catch_size = 1 ------------------------------------------------------------------


@pytest.mark.parametrize("arm", ("test", "shuffled", "p0", "unconditional"))
def test_catch_size_one_reproduces_rung8a_exactly(arm):
    cfg = rung8a.model_config(arm, 11903, steps=600, n_sites=200)
    old = OLD_CLASS[arm](cfg)
    new = NEW_CLASS[arm]({**cfg, "catch_size": 1})
    for _ in range(600):
        old.step()
        new.step()
    assert new.history == old.history
    for field in ("strategy", "lineage", "store", "age", "latest_fitness", "latest_payoff", "latest_food",
                  "own_view", "partner_view", "remembered", "last_met", "previous_partner", "last_action",
                  "funded_by_strategy", "barred_draws", "present_draws", "barred_draws_late", "present_draws_late",
                  "gives_by_strategy", "received_by_strategy", "individual_steps", "food_by_strategy"):
        assert np.array_equal(getattr(new, field), getattr(old, field)), field
    assert new.memory == old.memory
    for stream in ("rng", "food_rng"):
        assert getattr(new, stream).bit_generator.state == getattr(old, stream).bit_generator.state, stream
    if arm == "shuffled":
        assert new.shuffle_rng.bit_generator.state == old.shuffle_rng.bit_generator.state
        assert (new.redirected_reads, new.default_reads) == (old.redirected_reads, old.default_reads)
    for field in ("failed_gives", "intended_gives", "parent_draws", "young_parent_draws", "young_population_sum",
                  "funded_births", "unfunded_births", "self_replacements_eligible", "self_replacements_fallback",
                  "no_eligible_draws", "food_squared_sum", *rung6b.COUNT_FIELDS):
        assert getattr(new, field) == getattr(old, field), field
    assert new.gift_count == int(new.gives_by_strategy.sum())


def test_catch_size_twenty_keeps_the_main_stream_on_the_first_step_and_draws_k_catches():
    cfg = rung8b.model_config("shuffled", 11904, steps=5, n_sites=200)
    one = NEW_CLASS["shuffled"]({**cfg, "catch_size": 1})
    lumpy = NEW_CLASS["shuffled"](cfg)
    assert lumpy.catches_per_step == 10
    one.step()
    lumpy.step()
    assert np.array_equal(one.latest_payoff, lumpy.latest_payoff)  # same pairs and acts
    assert one.history[0]["mean_cooperation_rate"] == lumpy.history[0]["mean_cooperation_rate"]
    assert np.array_equal(one.last_action, lumpy.last_action)
    assert one.shuffle_rng.bit_generator.state == lumpy.shuffle_rng.bit_generator.state
    assert one.rng.bit_generator.state == lumpy.rng.bit_generator.state  # no extra main-stream draw
    reference = np.random.default_rng([11904, 2])
    expected = 20 * np.bincount(reference.integers(0, 200, size=10), minlength=200)
    assert np.array_equal(lumpy.latest_food, expected)
    assert lumpy.food_rng.bit_generator.state == reference.bit_generator.state
    assert lumpy.latest_food.sum() == 200


# --- the catch draw --------------------------------------------------------------------------------------------


def test_frozen_sampling_of_the_catch_stream():
    m = small_model("test", n=50, seed=31, food_per_step=50, catch_size=5)
    assert m.food_rng.bit_generator.state == np.random.default_rng([31, 2]).bit_generator.state
    totals = np.zeros(50)
    squares = np.zeros(50)
    steps = 100_000
    for _ in range(steps):
        food = m._draw_food()
        assert food.sum() == 50 and not np.any(food % 5)
        totals += food
        squares += food * food
    mean = totals / steps
    var = squares / steps - mean ** 2
    assert np.max(np.abs(mean - 1.0)) < 0.05
    assert np.max(np.abs(var / (5 * (1 - 1 / 50)) - 1.0)) < 0.05
    slope = np.polyfit(np.arange(50), mean, 1)[0]
    assert abs(slope) < 2.5e-3
    assert int(m.food_by_strategy.sum()) == 50 * steps
    assert m.food_squared_sum == int(squares.sum())


def test_catch_counts_on_scripted_draws():
    m = small_model("test", n=20, food_per_step=20, catch_size=5)
    ids = STRATEGY_IDS
    m.strategy[:] = ids["GTFT"]
    m.strategy[3] = ids["ALLD"]
    m.food_rng = t8a._ScriptedFood([[3, 3, 7, 19]])
    food = m._draw_food()
    expected = np.zeros(20)
    expected[[3, 7, 19]] = [10, 5, 5]
    assert np.array_equal(food, expected)
    assert m.food_by_strategy[ids["ALLD"]] == 10 and m.food_by_strategy[ids["GTFT"]] == 10
    assert m.food_squared_sum == 100 + 25 + 25


@pytest.mark.parametrize("overrides", [
    {"catch_size": 0},
    {"catch_size": -20},
    {"catch_size": 20.0},
    {"catch_size": True},
    {"catch_size": 3},  # does not divide F = 20
    {"catch_size": 20, "food_distribution": "even"},
])
def test_invalid_catch_sizes_are_refused(overrides):
    for arm in ("test", "shuffled"):
        with pytest.raises(ValueError):
            small_model(arm, n=20, **overrides)


def test_even_food_with_catch_size_one_is_rung8a_s_even_branch():
    m = small_model("test", n=20, food_distribution="even", catch_size=1)
    for _ in range(3):
        m.step()
    assert m.food_squared_sum == 60 and int(m.food_by_strategy.sum()) == 60
    assert m.food_rng.bit_generator.state == np.random.default_rng([11900, 2]).bit_generator.state


# --- stores at gifts -------------------------------------------------------------------------------------------


def test_store_bins_edges():
    values = np.array([-1e9, -0.001, 0.0, 24.999, 25.0, 999.999, 1000.0, 1000.001, 5e6])
    assert store_bins(values).tolist() == [0, 0, 1, 1, 2, 40, 41, 41, 41]


def test_gift_store_counters_on_scripted_acts():
    m = small_model("test", n=20)
    m.store[:] = 100.0
    m.store[[0, 1, 2, 3, 4]] = [-5.0, 0.0, 1000.0, 1200.0, 30.0]
    m._after_turn([(0, 1, COOPERATE), (2, 3, DEFECT), (4, 2, COOPERATE), (3, 4, COOPERATE)])
    d, r = np.array([-5.0, 30.0, 1200.0]), np.array([0.0, 1000.0, 30.0])
    assert m.gift_count == 3
    assert m.gift_donor_sum == d.sum() and m.gift_recipient_sum == r.sum()
    assert m.gift_donor_sq_sum == np.dot(d, d) and m.gift_recipient_sq_sum == np.dot(r, r)
    assert m.gift_product_sum == np.dot(d, r)
    assert m.gift_outside_count == 3
    assert (m.gift_donor_min, m.gift_donor_max, m.gift_recipient_min, m.gift_recipient_max) == (-5.0, 1200.0,
                                                                                                0.0, 1000.0)
    expected = np.zeros((N_BINS, N_BINS), dtype=np.int64)
    expected[0, 1] += 1   # (-5, 0)
    expected[2, 41] += 1  # (30, 1000)
    expected[41, 2] += 1  # (1200, 30)
    assert np.array_equal(m.gift_histogram, expected)
    m._after_turn([(5, 6, COOPERATE)])
    assert m.gift_outside_count == 3 and m.gift_histogram[5, 5] == 1  # 100 is in bin 1 + 4


@pytest.mark.parametrize("arm", ("test", "shuffled"))
def test_gift_stores_use_start_of_step_stores_of_the_actual_pair(arm):
    m = small_model(arm, n=20, seed=11905)
    m.store[:] = np.arange(20, dtype=float) * 10.0 + 50.0
    start = m.store.copy()
    m.strategy[:] = STRATEGY_IDS["ALLC"]
    m.strategy[[1, 3]] = STRATEGY_IDS["TFT"]
    pairs = [(0, 1), (2, 3)]
    m._sample_interaction_pairs = lambda: pairs
    if arm == "shuffled":
        m._record_source = lambda actor, partner: 19  # a redirected read from individual 19 (store 240)
    seen = []
    m._apply_moran_replacement = lambda weight: None
    original = type(m).__mro__[1]._after_turn

    def spy(acts):
        seen.extend(acts)
        original(m, acts)

    m._after_turn = spy
    m.step()
    gifts = [(d, r) for d, r, a in seen if a == COOPERATE]
    assert gifts and all({d, r} in ({0, 1}, {2, 3}) for d, r in gifts)
    assert m.gift_count == len(gifts) == int(m.gives_by_strategy.sum())
    assert m.gift_donor_sum == sum(start[d] for d, _ in gifts)
    assert m.gift_recipient_sum == sum(start[r] for _, r in gifts)
    assert m.gift_recipient_max < start[19]
    assert not np.array_equal(m.store, start)  # the store update came after the turns


def test_thinned_history_records_the_shares_after_the_replacement():
    m = small_model("test", n=20, seed=11907, simulation_steps=1000)
    for _ in range(999):
        m.step()
    original = m._apply_moran_replacement
    ids = STRATEGY_IDS

    def changing_replacement(weight):
        original(weight)
        m.strategy[:10] = ids["ALLD"]  # a replacement that changes the shares at the sampled step

    m._apply_moran_replacement = changing_replacement
    m.step()
    step, shares = m.share_history[-1]
    assert step == 1000
    assert shares == (np.bincount(m.strategy, minlength=5) / 20).tolist()
    pre = [m.history[-1][f"{name}_frequency"] for name in STRATEGY_NAMES]
    assert not np.allclose(shares, pre)


def test_thinned_history_after_replacement():
    m = small_model("unconditional", n=20, seed=11906, simulation_steps=2500)
    snapshots = {}
    for t in range(1, 2501):
        m.step()
        if t % 1000 == 0:
            snapshots[t] = (np.bincount(m.strategy, minlength=5) / 20).tolist()
    assert [s for s, _ in m.share_history] == [1000, 2000]
    for step, shares in m.share_history:
        assert shares == snapshots[step]


# --- the runner -----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("arm", rung8b.ARMS)
def test_short_run_at_n2000_is_deterministic_and_valid(arm):
    a = rung8b.run_arm(arm, 11929, steps=30)
    assert a == rung8b.run_arm(arm, 11929, steps=30)
    assert a["n_sites"] == 2000 and a["food_per_step"] == 2000 and a["catch_size"] == 20
    assert a["history_length"] == 30 and a["model_class"] == rung8b.REGISTERED_CLASS[arm]
    rung6b.validate_memory(a, arm, 30)
    rung7a.validate_store(a, arm, 30)
    rung7b.validate_births(a, arm, 30)
    rung8b.validate_lumpy_food(a, arm, 30)
    rung8b.validate_gift_stores(a, arm)
    rung8b.validate_share_history(a, arm, 30)
    assert a["share_history"] == []
    assert 15 < a["food_variance"] < 25


def test_run_of_2000_steps_has_two_history_entries_and_valid_gift_stores():
    a = rung8b.run_arm("test", 11930, steps=2000, n_sites=200)
    assert [s for s, _ in a["share_history"]] == [1000, 2000]
    rung8b.validate_share_history(a, "x", 2000)
    rung8b.validate_gift_stores(a, "x")
    rung8b.validate_lumpy_food(a, "x", 2000)


def _instrumented(name, calls):
    base = t8a._instrumented(name, calls)

    def __init__(self, cfg):
        base.__init__(self, cfg)
        self.gift_count = 0
        self.gift_donor_sum = self.gift_recipient_sum = 0.0
        self.gift_donor_sq_sum = self.gift_recipient_sq_sum = self.gift_product_sum = 0.0
        self.gift_outside_count = 0
        self.gift_donor_min = self.gift_recipient_min = math.inf
        self.gift_donor_max = self.gift_recipient_max = -math.inf
        self.gift_histogram = np.zeros((N_BINS, N_BINS), dtype=np.int64)
        self.share_history = []

    def step(self):
        base.step(self)
        # Rung 8a's stub gives one unit per individual (per-strategy totals are multiples of 20); here sum food^2
        # is that of 100 catches of 20 to distinct individuals: 100 x 400 per step.
        self.food_squared_sum += 100 * 400 - int(self.n_sites)
        self.gift_count += 3000
        self.gift_donor_sum += 3000 * 150.0
        self.gift_recipient_sum += 3000 * 120.0
        self.gift_donor_sq_sum += 3000 * 150.0 ** 2
        self.gift_recipient_sq_sum += 3000 * 120.0 ** 2
        self.gift_product_sum += 3000 * 150.0 * 120.0
        self.gift_donor_min = self.gift_donor_max = 150.0
        self.gift_recipient_min = self.gift_recipient_max = 120.0
        self.gift_histogram[7, 5] += 3000
        if self.steps % 1000 == 0:
            self.share_history.append((self.steps, [0.05, 0.05, 0.1, 0.7, 0.1]))
        if self.steps == int(self.cfg["simulation_steps"]):
            calls[-1] = calls[-1] + (self.cfg["catch_size"],)

    return type(name, (base,), {"__init__": __init__, "step": step})


def test_production_path_dispatches_arms_keys_and_metadata(monkeypatch, tmp_path):
    calls, checks = [], []
    stubs = {arm: _instrumented(rung8b.REGISTERED_CLASS[arm], calls) for arm in rung8b.ARMS}
    monkeypatch.setattr(rung8b, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung8b, "check_setup", lambda: checks.append(len(calls)))
    met, counts, rows = rung8b.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert checks == [0]
    assert met is False and counts == {"test": 100, "shuffled": 100, "p0": 100, "unconditional": 100}
    assert len(calls) == 400 and {c[2:5] for c in calls} == {(2000, 50_000, 100.0)}
    assert {c[6:] for c in calls} == {(2000, "random", 20)}
    assert sorted(c[5] for c in calls) == [0.0] * 300 + [1.0] * 100
    for r in rows:
        assert r["config_fingerprint"] == rung8b.REGISTERED[r["arm"]]["config_fingerprint"]
        assert r["gift_store_count"] == 3000 * 50_000 and r["gift_store_donor_min"] == 150.0
    assert len((tmp_path / "rung8b_partial.jsonl").read_text().splitlines()) == 400
    csv_lines = (tmp_path / "rung8b_replicates.csv").read_text().splitlines()
    assert len(csv_lines) == 401 and csv_lines[1].startswith("abc123,test,1100")
    assert "gift_store_histogram" not in csv_lines[0] and "share_history" not in csv_lines[0]
    assert "catch_size" in csv_lines[0].split(",") and "gift_store_product_sum" in csv_lines[0].split(",")
    log = [json.loads(line) for line in (tmp_path / "rung8b_row_log.jsonl").read_text().splitlines()]
    assert len(log) == 400 and (log[0]["arm"], log[0]["seed"], log[0]["commit"]) == ("test", 1100, "abc123")
    assert log[0]["gift_store_histogram"][7][5] == 3000 * 50_000
    assert [s for s, _ in log[0]["share_history"]] == rung8b.HISTORY_STEPS


def test_an_invalid_set_writes_no_output(monkeypatch, tmp_path):
    calls = []
    stubs = {arm: _instrumented(rung8b.REGISTERED_CLASS[arm], calls) for arm in rung8b.ARMS}
    monkeypatch.setattr(rung8b, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung8b, "check_setup", lambda: None)
    monkeypatch.setattr(rung8b, "registered_tasks", lambda: [("test", 1100)])
    with pytest.raises(RuntimeError, match="missing"):
        rung8b.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert not (tmp_path / "rung8b_replicates.csv").exists()
    assert not (tmp_path / "rung8b_row_log.jsonl").exists()


def _extra_fields():
    out = {}
    for name in STRATEGY_NAMES:
        out.update({f"food_units_{name}": 20_000_000, f"food_per_individual_step_{name}": 1.0})
    out.update({"food_squared_sum": 400 * 2000 * 50_000 // 20, "catch_size": 20})
    out["food_variance"] = rung8a.food_variance(out["food_squared_sum"], 2000, 50_000, 2000)
    count = 5 * 10_000_000  # rung 7b's row template: 10,000,000 gives per strategy
    # Realizable gifts: (count - 10) at (150, 120), 4 at (-3, 110), 6 at (1500, 1200).
    groups = [(count - 10, 150.0, 120.0), (4, -3.0, 110.0), (6, 1500.0, 1200.0)]
    hist = [[0] * N_BINS for _ in range(N_BINS)]
    for n, d, r in groups:
        hist[int(store_bins(np.array([d]))[0])][int(store_bins(np.array([r]))[0])] += n
    out.update({"gift_store_count": count,
                "gift_store_donor_sum": sum(n * d for n, d, _ in groups),
                "gift_store_recipient_sum": sum(n * r for n, _, r in groups),
                "gift_store_donor_sq_sum": sum(n * d * d for n, d, _ in groups),
                "gift_store_recipient_sq_sum": sum(n * r * r for n, _, r in groups),
                "gift_store_product_sum": sum(n * d * r for n, d, r in groups),
                "gift_store_outside_count": 10, "gift_store_donor_min": -3.0, "gift_store_donor_max": 1500.0,
                "gift_store_recipient_min": 110.0, "gift_store_recipient_max": 1200.0,
                "gift_store_histogram": hist,
                "share_history": [[s, [0.05, 0.05, 0.1, 0.7, 0.1]] for s in rung8b.HISTORY_STEPS]})
    return out


def _rows(test_ok, shuffled_ok):
    rows = t8a._rows(test_ok, shuffled_ok)
    for r in rows:
        r["seed"] = r["seed"] + 100
        r.update({**rung8b.REGISTERED[r["arm"]], **_extra_fields()})
    return rows


def test_validate_extra_fields_template_is_consistent():
    r = _extra_fields()
    r.update({f"gives_{n}": 10_000_000 for n in STRATEGY_NAMES})
    rung8b.validate_gift_stores(r, "row")
    rung8b.validate_share_history(r, "row", 50_000)


def test_verdict_boundaries_ignore_the_reported_arms():
    assert rung8b.verdict(_rows(80, 20)) == (True, {"test": 80, "shuffled": 20, "p0": 100, "unconditional": 0})
    assert rung8b.verdict(_rows(79, 20))[0] is False
    assert rung8b.verdict(_rows(80, 21))[0] is False


def _hist_with(cell, delta):
    def mutate(rows):
        h = [row[:] for row in rows[3]["gift_store_histogram"]]
        h[cell[0]][cell[1]] += delta
        h[7][5] -= delta
        rows[3]["gift_store_histogram"] = h
    return mutate


@pytest.mark.parametrize("mutate", [
    lambda r: r[3].update(catch_size=1),
    lambda r: r[3].update(catch_size=20.0),
    lambda r: r[3].pop("catch_size"),
    lambda r: r[3].update(config_fingerprint=rung8a.REGISTERED["test"]["config_fingerprint"]),
    lambda r: r[3].update(model_class="FoodBirthCostStoreFailedHelpAsyncModel"),
    lambda r: r[3].update(food_units_ALLC=20_000_010, food_per_individual_step_ALLC=20_000_010 / 20_000_000,
                          food_units_ALLD=19_999_990, food_per_individual_step_ALLD=19_999_990 / 20_000_000),
    lambda r: r[3].update(food_squared_sum=1999 * 50_000 * 20),  # below L x F x steps
    lambda r: r[3].update(food_squared_sum=r[3]["food_squared_sum"] + 20),  # not a multiple of L^2
    lambda r: r[3].update(gift_store_count=r[3]["gift_store_count"] + 1),
    lambda r: r[3].update(gift_store_count=float(r[3]["gift_store_count"])),
    lambda r: r[3].update(gift_store_outside_count=9),
    lambda r: r[3].update(gift_store_donor_sum=math.nan),
    lambda r: r[3].update(gift_store_donor_sq_sum=-1.0),
    lambda r: r[3].update(gift_store_donor_min=2000.0),
    lambda r: r[3].update(gift_store_donor_min=""),
    lambda r: r[3].update(gift_store_donor_min=1.0, gift_store_donor_max=999.0,
                          gift_store_recipient_max=900.0),  # extremes all inside, outside count 10
    lambda r: r[3].update(gift_store_donor_max=100.0),  # mean 150 above the maximum
    lambda r: r[3].update(gift_store_donor_sq_sum=0.0, gift_store_recipient_sq_sum=0.0),
    lambda r: r[3].update(gift_store_donor_sq_sum=1e30),
    lambda r: r[3].update(gift_store_product_sum=1e30),
    lambda r: r[3].update(gift_store_product_sum=-1e30),
    lambda r: r[3].update(gift_store_donor_sq_sum=1e14),  # above the histogram's bound (about 1.5e12)
    lambda r: r[3].update(gift_store_product_sum=-1e11),  # nearly all products are positive
    _hist_with((1, 1), 50_000_000 - 10),  # every interior gift moved to [0, 25) x [0, 25)
    _hist_with((7, 41), 1),  # an overflow cell gains a gift that the outside count lacks
    lambda r: r[3].update(gift_store_recipient_max=999.0),  # top occupied recipient bin is 41, not 40
    lambda r: r[3].update(gift_store_recipient_min=130.0),  # bin of the minimum (6) is not the lowest occupied
    _hist_with((0, 0), 1),  # one more overflow cell than the outside count
    lambda r: r[3]["gift_store_histogram"][7].__setitem__(5, r[3]["gift_store_histogram"][7][5] + 1),
    lambda r: r[3]["gift_store_histogram"][7].__setitem__(4, -1),
    lambda r: r[3]["gift_store_histogram"].pop(),
    lambda r: r[3].update(share_history=r[3]["share_history"][:-1]),
    lambda r: r[3]["share_history"].__setitem__(0, [1001, [0.05, 0.05, 0.1, 0.7, 0.1]]),
    lambda r: r[3]["share_history"].__setitem__(4, [5000, [0.05, 0.05, 0.1, 0.7, 0.2]]),
    lambda r: r[3]["share_history"].__setitem__(4, [5000, [0.05, 0.05, 0.1, 0.8]]),
    lambda r: r[3]["share_history"].__setitem__(4, [5000, [-0.05, 0.15, 0.1, 0.7, 0.1]]),
    lambda r: r[3].update(seed=1000),
    lambda r: r.pop(),
])
def test_invalid_rows_give_no_verdict(mutate):
    rows = _rows(80, 20)
    mutate(rows)
    with pytest.raises(RuntimeError):
        rung8b.verdict(rows)


def test_a_histogram_move_inside_the_range_keeps_the_row_valid():
    rows = _rows(80, 20)
    _hist_with((7, 6), 1)(rows)
    assert rung8b.verdict(rows)[0] is True
