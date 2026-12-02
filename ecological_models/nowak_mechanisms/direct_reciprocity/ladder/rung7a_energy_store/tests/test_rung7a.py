"""Tests for rung 7a (energy store). All simulations use unregistered seeds (not 800-899)."""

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
    STRATEGY_IDS,
    STRATEGY_NAMES,
)

from ...rung6b_bounded_memory import run as rung6b
from ...rung6b_bounded_memory.model import BoundedMemoryFailedHelpAsyncModel, BoundedShuffledFailedHelpAsyncModel
from .. import run as rung7a
from ..model import StoreBoundedMemoryFailedHelpAsyncModel, StoreBoundedShuffledFailedHelpAsyncModel, adjustment_age

REPO = Path(__file__).resolve().parents[6]
RUNG6B_RUN_COMMIT = "2585b30"
OLD_CLASS = {"test": BoundedMemoryFailedHelpAsyncModel, "shuffled": BoundedShuffledFailedHelpAsyncModel,
             "p0": BoundedMemoryFailedHelpAsyncModel}
NEW_CLASS = {"test": StoreBoundedMemoryFailedHelpAsyncModel, "shuffled": StoreBoundedShuffledFailedHelpAsyncModel,
             "p0": StoreBoundedMemoryFailedHelpAsyncModel}


def small_model(arm="test", n=8, seed=9800, **overrides):
    cfg = {**rung7a.model_config(arm, seed, steps=10, n_sites=n), **overrides}
    return NEW_CLASS[arm](cfg)


def constant_income(model, x):
    """Replace the games by a constant gift balance x for everyone (no random draws)."""
    model._play_pair_games = lambda: (np.full(model.n_sites, float(x)), 0.5)


# --- frozen configuration ----------------------------------------------------------------------------------


def test_frozen_config_is_rung6b_at_its_run_commit_plus_the_store_keys(tmp_path):
    archive = subprocess.run(
        ["git", "archive", RUNG6B_RUN_COMMIT, "ecological_models/__init__.py", "ecological_models/nowak_mechanisms",
         "moran_models/__init__.py", "moran_models/nowak_mechanisms/__init__.py",
         "moran_models/nowak_mechanisms/direct_reciprocity", "moran_models/interaction_kernel"],
        cwd=REPO, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(archive)).extractall(tmp_path, filter="data")
    code = (f"import json, sys\nsys.path.insert(0, {str(tmp_path)!r})\n"
            "from ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung6b_bounded_memory import run as r\n"
            "print(json.dumps({'file': r.__file__, **{a: r.FROZEN[a] for a in r.ARMS}}))\n")
    proc = subprocess.run([sys.executable, "-I", "-c", code], cwd=tmp_path, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    old = json.loads(proc.stdout)
    assert old["file"].startswith(str(tmp_path))
    for arm in rung7a.ARMS:
        assert rung7a.FROZEN[arm] == {**old[arm], "baseline_income": 1.0, "store_leak": 0.01}


def test_effective_config_passes_the_pre_run_check():
    rung7a.check_setup()
    for arm in rung7a.ARMS:
        assert rung7a.scientific(rung7a.model_config(arm, 9801)) == rung7a.FROZEN[arm]


@pytest.mark.parametrize("name,value", [("STORE_LEAK", 0.1), ("BASELINE_INCOME", 2.0)])
def test_pre_run_check_stops_on_a_changed_store_key(monkeypatch, name, value):
    monkeypatch.setattr(rung7a, name, value)
    with pytest.raises(RuntimeError, match="baseline_income|store_leak"):
        rung7a.check_setup()


def test_pre_run_check_stops_on_a_changed_rung6b_setting(monkeypatch):
    monkeypatch.setattr(rung6b, "MEMORY_CAPACITY", 6)
    with pytest.raises(RuntimeError, match="memory_capacity"):
        rung7a.check_setup()


@pytest.mark.parametrize("swap", [StoreBoundedShuffledFailedHelpAsyncModel, BoundedMemoryFailedHelpAsyncModel])
def test_pre_run_check_stops_on_a_swapped_class(monkeypatch, swap):
    monkeypatch.setitem(rung7a.ARM_CLASS, "test", swap)
    with pytest.raises(RuntimeError, match="model class"):
        rung7a.check_setup()


def test_pre_run_check_stops_on_changed_shared_thresholds(monkeypatch):
    monkeypatch.setattr(rung7a.proof, "FINAL_ALLD_SUCCESS_THRESHOLD", 0.5)
    with pytest.raises(RuntimeError, match="thresholds"):
        rung7a.check_setup()


def test_pre_run_check_stops_on_a_changed_adjustment_age(monkeypatch):
    monkeypatch.setattr(rung7a, "YOUNG_AGE", 229)
    with pytest.raises(RuntimeError, match="adjustment age"):
        rung7a.check_setup()


def test_constants():
    assert rung7a.SEEDS == list(range(800, 900))
    assert (rung7a.N_SITES, rung7a.STEPS, rung7a.MEMORY_CAPACITY) == (2000, 50_000, 5)
    assert (rung7a.BASELINE_INCOME, rung7a.STORE_LEAK, rung7a.YOUNG_AGE) == (1.0, 0.01, 230)
    assert (rung7a.COOP_MIN, rung7a.RECIP_MIN, rung7a.ALLD_MAX) == (0.60, 0.50, 0.25)
    assert rung7a.ALLC_DOOR == 0.15 and rung7a.ARMS == ("test", "shuffled", "p0")
    assert (rung7a.TEST_PASS_MIN, rung7a.CONTROL_PASS_MAX) == (80, 20)
    assert {a: rung7a.REGISTERED[a]["model_class"] for a in rung7a.ARMS} == {
        "test": "StoreBoundedMemoryFailedHelpAsyncModel", "shuffled": "StoreBoundedShuffledFailedHelpAsyncModel",
        "p0": "StoreBoundedMemoryFailedHelpAsyncModel"}
    assert len({rung7a.REGISTERED[a]["config_fingerprint"] for a in rung7a.ARMS}) == 2
    assert rung7a.REGISTERED["test"]["config_fingerprint"] != rung6b.REGISTERED["test"]["config_fingerprint"]


def test_adjustment_age():
    assert adjustment_age(0.01) == 230
    assert adjustment_age(1.0) == 1
    for delta in (0.01, 0.1, 0.5):
        a = adjustment_age(delta)
        assert 1 - (1 - delta) ** a >= 0.9 > 1 - (1 - delta) ** (a - 1)


# --- reduction to rung 6b: with delta = 1 the store is this step's fitness ---------------------------------


@pytest.mark.parametrize("arm", rung7a.ARMS)
def test_unit_leak_reproduces_rung6b_exactly(arm):
    cfg = rung6b.model_config(arm, 9802, steps=600, n_sites=200)
    old = OLD_CLASS[arm](cfg)
    new = NEW_CLASS[arm]({**cfg, "baseline_income": 1.0, "store_leak": 1.0})
    for _ in range(600):
        old.step()
        new.step()
    assert new.history == old.history
    assert np.array_equal(new.strategy, old.strategy) and np.array_equal(new.lineage, old.lineage)
    assert np.array_equal(new.latest_fitness, old.latest_fitness)
    for field in ("own_view", "partner_view", "remembered", "last_met", "previous_partner", "last_action"):
        assert np.array_equal(getattr(new, field), getattr(old, field)), field
    assert new.memory == old.memory
    assert new.rng.bit_generator.state == old.rng.bit_generator.state
    if arm == "shuffled":
        assert new.shuffle_rng.bit_generator.state == old.shuffle_rng.bit_generator.state
        assert (new.default_reads, new.redirected_reads) == (old.default_reads, old.redirected_reads)
    for field in ("failed_gives", "intended_gives", *rung6b.COUNT_FIELDS):
        assert getattr(new, field) == getattr(old, field), field
    assert new.parent_draws == 600 and new.young_parent_draws == 0  # every age is >= 1 at a draw


def test_runner_rows_at_unit_leak_match_rung6b_rows(monkeypatch):
    monkeypatch.setattr(rung7a, "STORE_LEAK", 1.0)
    for arm in rung7a.ARMS:
        new = rung7a.run_arm(arm, 9803, steps=200, n_sites=200)
        old = rung6b.run_arm(arm, 9803, steps=200, n_sites=200)
        for key, value in old.items():
            if key in ("model_class", "config_fingerprint"):
                continue
            if isinstance(value, float) and math.isnan(value):
                assert math.isnan(new[key])
            else:
                assert new[key] == value, key


# --- the store ------------------------------------------------------------------------------------------------


def test_store_starts_at_income_over_leak_and_base_fitness_is_not_read():
    m = small_model()
    assert np.all(m.store == 100.0) and np.all(m.age == 0)
    a = rung7a.run_arm("test", 9804, steps=150, n_sites=60)
    rung7a_cfg = rung7a.model_config
    try:
        rung7a.model_config = lambda *args, **kw: {**rung7a_cfg(*args, **kw), "base_fitness": 5.0}
        b = rung7a.run_arm("test", 9804, steps=150, n_sites=60)
    finally:
        rung7a.model_config = rung7a_cfg
    assert {k: v for k, v in a.items() if k != "config_fingerprint"} == \
        {k: v for k, v in b.items() if k != "config_fingerprint"}


@pytest.mark.parametrize("failure,expected", [(0.0, 3 * (1.5 - 0.5)), (1.0, 0.0)])
def test_store_update_on_a_scripted_step(failure, expected):
    """All ALLC: each individual is donor 3 times and recipient 3 times per step. With no failures the gift
    balance is 3 (b - c); with every give failed (failed gives count as no give) it is 0."""
    m = small_model(n=6, failed_help_probability=failure, mutation_rate=0.0)
    m.failure_probability = failure
    m.strategy[:] = STRATEGY_IDS["ALLC"]
    m.store[:] = np.array([100.0, 50.0, -20.0, 0.0, 300.0, 7.5])
    before = m.store.copy()
    captured = {}
    replace = m._apply_moran_replacement
    m._apply_moran_replacement = lambda w: captured.update(weight=w.copy(), store=m.store.copy())
    m.step()
    assert np.array_equal(m.latest_payoff, np.full(6, expected))
    assert np.array_equal(captured["store"], ((1 - 0.01) * before + 1.0) + expected)
    assert np.array_equal(captured["weight"], 0.01 * captured["store"])
    assert m.history[-1]["mean_fitness"] == float(np.mean(captured["weight"]))
    m._apply_moran_replacement = replace


def test_store_update_with_mixed_donors_and_failures_in_one_step():
    """ALLC and ALLD mixed, half of the intended gives fail: each store gains -c per own executed give and +b per
    gift received, from the acts the turns actually executed."""
    m = small_model(n=12, seed=9808, failed_help_probability=0.5)
    m.strategy[:] = [STRATEGY_IDS["ALLC"], STRATEGY_IDS["ALLD"]] * 6
    m.store[:] = np.linspace(-50.0, 250.0, 12)
    before = m.store.copy()
    acts = []
    after_turn = m._after_turn
    m._after_turn = lambda turn_acts: (acts.extend(turn_acts), after_turn(turn_acts))
    captured = {}
    m._apply_moran_replacement = lambda w: captured.update(store=m.store.copy())
    m.step()
    balance = np.zeros(12)
    for donor, recipient, act in acts:
        if act == COOPERATE:
            balance[donor] -= 0.5
            balance[recipient] += 1.5
    assert m.failed_gives > 0 and any(act == COOPERATE for _, _, act in acts)
    assert any(balance[i] != balance[j] for i, j in m.current_pairs)
    assert np.array_equal(captured["store"], ((1 - 0.01) * before + 1.0) + balance)


def test_a_real_step_snapshots_strategies_before_the_replacement():
    m = small_model(n=6)
    m.strategy[:] = [STRATEGY_IDS[s] for s in ("ALLD", "TFT", "GTFT", "GTFT", "WSLS", "ALLC")]
    m._play_pair_games = lambda: (np.array([1.5, 3.0, 2.0, 2.0, 1.0, -0.5]), 0.5)
    m.rng = _ScriptedRng(parent=1, death=0, mutation_draw=0.99)  # a TFT offspring replaces the ALLD at site 0
    m.step()
    assert m.pre_replacement_strategy[0] == STRATEGY_IDS["ALLD"] and m.strategy[0] == STRATEGY_IDS["TFT"]
    assert (m.store[0], m.age[0]) == (100.0, 0)
    d = rung7a.store_diagnostics(m)
    assert (d["last_payoff_ALLD_count"], d["last_payoff_ALLD_mean"]) == (1, 1.5)
    assert (d["last_payoff_TFT_count"], d["last_payoff_TFT_mean"]) == (1, 3.0)
    assert d["end_store_ALLD_count"] == 0 and d["end_store_TFT_count"] == 2
    assert d["end_store_TFT_mean"] == pytest.approx((1.0 + 0.01 * (99.0 + 1.0 + 3.0)) / 2)
    assert d["young_parent_share"] == 1.0 and d["young_population_share"] == 1.0


def test_base_fitness_does_not_enter_the_initial_state():
    a, b = small_model(base_fitness=1.0), small_model(base_fitness=-7.0)
    assert np.array_equal(a.latest_fitness, 0.01 * a.store) and np.array_equal(a.latest_fitness, b.latest_fitness)


@pytest.mark.parametrize("x", [2.0, -3.0])
def test_constant_income_converges_geometrically_and_negative_stores_are_kept(x):
    m = small_model(n=30, seed=9805)
    constant_income(m, x)
    m.rng = _ScriptedRng(parent=0, death=0, mutation_draw=0.99)  # no replacement changes anyone
    for k in range(1, 400):
        m.step()
        assert np.all(m.age == k)
        expected = 1.0 + x * (1 - (1 - 0.01) ** k)  # from y / delta, k updates at rate 1 - delta
        assert np.allclose(0.01 * m.store, expected, rtol=0, atol=1e-9)
    assert np.allclose(0.01 * m.store, 1.0 + x, atol=0.06)
    if x < 0:
        assert np.all(m.store < 0)  # delta S near y + x = -2: not clipped


def test_parent_draw_uses_the_centered_softmax_of_the_weighted_store():
    m = small_model(n=12, seed=9806)
    m.store[:] = np.linspace(-300.0, 400.0, 12)
    weight = 0.01 * m.store
    p = m._global_softmax_probabilities(weight)
    direct = np.exp(weight - weight.max()) / np.exp(weight - weight.max()).sum()
    assert np.allclose(p, direct, rtol=0, atol=1e-15)
    state = m.rng.bit_generator.state
    m._apply_moran_replacement(weight)
    probe = np.random.default_rng()
    probe.bit_generator.state = state
    assert m.last_parent == int(probe.choice(12, p=direct))


class _ScriptedRng:
    """Scripted parent and death, a scripted mutation draw, offset 1."""

    def __init__(self, parent, death, mutation_draw):
        self.parent, self.death, self.mutation_draw = parent, death, mutation_draw

    def choice(self, n, p=None):
        return self.parent

    def integers(self, low, high=None):
        return self.death if low == 0 else 1

    def random(self):
        return self.mutation_draw


@pytest.mark.parametrize("parent,death,draw,changed", [
    (1, 0, 0.99, True),  # a different parent
    (0, 0, 0.0, True),  # a mutant on its parent's own site
    (0, 0, 0.99, False),  # an unmutated offspring on its parent's own site
])
def test_replacement_store_and_age(parent, death, draw, changed):
    m = small_model(n=8)
    m.store[:] = np.arange(8, dtype=float) * 10 - 5
    m.age[:] = np.arange(8) + 300
    before_store, before_age = m.store.copy(), m.age.copy()
    m.rng = _ScriptedRng(parent, death, draw)
    m._apply_moran_replacement(0.01 * m.store)
    others = np.arange(8) != death
    assert np.array_equal(m.store[others], before_store[others]) and np.array_equal(m.age[others], before_age[others])
    if changed:
        assert (m.store[death], m.age[death]) == (100.0, 0)
    else:
        assert (m.store[death], m.age[death]) == (before_store[death], before_age[death])
    assert m.last_parent == parent and m.parent_draws == 1


def test_age_is_read_after_the_update_and_the_young_shares_count_correctly():
    m = small_model(n=10)
    constant_income(m, 0.0)
    m.age[:] = [0, 0, 228, 229, 230, 231, 500, 0, 1, 229]  # after the update: 1, 1, 229, 230, 231, 232, ...
    m.rng = _ScriptedRng(parent=2, death=2, mutation_draw=0.99)  # parent age 229 at the draw: young
    m.step()
    assert m.young_parent_draws == 1 and m.age[2] == 229  # kept through an unmutated self-replacement
    assert m.young_population_sum == pytest.approx(5 / 10)  # ages after the update: 1, 1, 229, 1, 2 are below 230
    m.rng = _ScriptedRng(parent=3, death=5, mutation_draw=0.99)  # parent age 231: not young
    m.step()
    assert m.young_parent_draws == 1 and m.parent_draws == 2 and m.age[5] == 0


def test_store_diagnostics_on_a_scripted_state():
    m = small_model(n=6)
    m.strategy[:] = [STRATEGY_IDS[s] for s in ("ALLD", "ALLD", "GTFT", "GTFT", "GTFT", "TFT")]
    m.pre_replacement_strategy = m.strategy.copy()
    m.pre_replacement_strategy[5] = STRATEGY_IDS["WSLS"]
    m.store[:] = [-100.0, 300.0, 100.0, 200.0, 300.0, 50.0]
    m.latest_payoff = np.array([1.5, 0.0, 3.0, 2.0, 1.0, -0.5])
    m.parent_draws, m.young_parent_draws, m.young_population_sum = 4, 1, 0.5
    d = rung7a.store_diagnostics(m)
    assert (d["end_store_ALLD_count"], d["end_store_ALLD_mean"], d["end_store_ALLD_var"]) == (2, 1.0, 4.0)
    assert d["end_store_GTFT_mean"] == pytest.approx(2.0) and d["end_store_GTFT_var"] == pytest.approx(2 / 3)
    assert d["end_store_ALLC_count"] == 0 and d["end_store_ALLC_mean"] == "" and d["end_store_ALLC_var"] == ""
    assert d["end_store_WSLS_count"] == 0 and d["last_payoff_WSLS_count"] == 1 and d["last_payoff_TFT_count"] == 0
    assert d["last_payoff_WSLS_mean"] == -0.5 and d["last_payoff_GTFT_mean"] == 2.0
    assert (d["end_store_min"], d["end_store_max"], d["end_negative_store_share"]) == (-1.0, 3.0, 1 / 6)
    assert (d["young_parent_share"], d["young_population_share"]) == (0.25, 0.125)


@pytest.mark.parametrize("key,value", [
    ("store_leak", 0.0), ("store_leak", -0.1), ("store_leak", 1.5), ("store_leak", math.nan),
    ("store_leak", math.inf), ("store_leak", True), ("store_leak", "0.01"),
    ("baseline_income", math.nan), ("baseline_income", math.inf), ("baseline_income", None),
    ("baseline_income", 1e308), ("store_leak", 1e-320),
])
def test_invalid_store_settings_are_refused(key, value):
    for arm in ("test", "shuffled"):
        with pytest.raises(ValueError):
            small_model(arm, **{key: value})


# --- the runner -----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("arm", rung7a.ARMS)
def test_short_run_at_n2000_is_deterministic_and_valid(arm):
    a = rung7a.run_arm(arm, 9807, steps=30)
    assert a == rung7a.run_arm(arm, 9807, steps=30)
    assert a["n_sites"] == 2000 and a["store_leak"] == 0.01 and a["history_length"] == 30
    assert a["model_class"] == rung7a.REGISTERED_CLASS[arm]
    rung6b.validate_memory(a, arm, 30)
    rung7a.validate_store(a, arm, 30)
    assert a["young_parent_share"] == 1.0 and a["young_population_share"] == 1.0


def _instrumented(name, calls):
    entry = {"mean_cooperation_rate": 0.8, "reciprocal_strategy_frequency": 0.9, "ALLD_frequency": 0.05,
             "ALLC_frequency": 0.05, "TFT_frequency": 0.1, "GTFT_frequency": 0.7, "WSLS_frequency": 0.1}

    def __init__(self, cfg):
        self.cfg, self.history, self.steps = cfg, [], 0
        self.n_sites = n = cfg["n_sites"]
        self.strategy = np.array([STRATEGY_IDS["ALLC"]] * 100 + [STRATEGY_IDS["ALLD"]] * 100
                                 + [STRATEGY_IDS["TFT"]] * 200 + [STRATEGY_IDS["GTFT"]] * 1400
                                 + [STRATEGY_IDS["WSLS"]] * 200)
        self.pre_replacement_strategy = self.strategy.copy()
        self.leak = cfg["store_leak"]
        self.store = np.linspace(-10.0, 300.0, n)
        self.latest_payoff = np.ones(n)
        self.parent_draws = self.young_parent_draws = 0
        self.young_population_sum = 0.0
        self.failed_gives, self.intended_gives = 5, 100
        self.redirected_reads, self.default_reads = 99, 1
        self.new_pairs, self.remeet_both, self.remeet_one, self.remeet_neither = 10, 1, 1, 8
        self.immediate_repairs, self.evictions, self.replacement_deletions = 1, 7, 3

    def step(self):
        self.steps += 1
        self.parent_draws += 1
        self.young_parent_draws += int(self.steps <= 230)
        self.young_population_sum += 0.1
        self.history.append(entry)
        if self.steps == int(self.cfg["simulation_steps"]):
            calls.append((name, self.cfg["random_seed"], self.cfg["n_sites"], self.steps,
                          self.cfg["memory_capacity"], self.cfg["store_leak"], self.cfg["baseline_income"]))

    def memory_sizes(self):
        return np.full(self.n_sites, 5)

    return type(name, (), {"__init__": __init__, "step": step, "memory_sizes": memory_sizes})


def test_production_path_dispatches_n_steps_store_keys_and_metadata(monkeypatch, tmp_path):
    calls, checks = [], []
    stubs = {arm: _instrumented(rung7a.REGISTERED_CLASS[arm], calls) for arm in rung7a.ARMS}
    monkeypatch.setattr(rung7a, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung7a, "check_setup", lambda: checks.append(len(calls)))
    met, counts, rows = rung7a.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert checks == [0]
    assert met is False and counts == {"test": 100, "shuffled": 100, "p0": 100}
    assert len(calls) == 300 and {c[2:] for c in calls} == {(2000, 50_000, 5, 0.01, 1.0)}
    assert sorted((c[0], c[1]) for c in calls) == sorted(
        (rung7a.REGISTERED_CLASS[a], s) for a in rung7a.ARMS for s in rung7a.SEEDS)
    for r in rows:
        assert r["config_fingerprint"] == rung7a.REGISTERED[r["arm"]]["config_fingerprint"]
        assert r["young_parent_share"] == 230 / 50_000 and r["end_store_GTFT_count"] == 1400
    assert len((tmp_path / "rung7a_partial.jsonl").read_text().splitlines()) == 300
    csv_lines = (tmp_path / "rung7a_replicates.csv").read_text().splitlines()
    assert len(csv_lines) == 301 and csv_lines[1].startswith("abc123,test,800")


def test_an_invalid_set_writes_no_csv(monkeypatch, tmp_path):
    calls = []
    stubs = {arm: _instrumented(rung7a.REGISTERED_CLASS[arm], calls) for arm in rung7a.ARMS}
    monkeypatch.setattr(rung7a, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung7a, "check_setup", lambda: None)
    monkeypatch.setattr(rung7a, "registered_tasks", lambda: [("test", 800)])
    with pytest.raises(RuntimeError, match="missing"):
        rung7a.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert not (tmp_path / "rung7a_replicates.csv").exists()


def _store_fields(good):
    counts = {"ALLC": 100, "ALLD": 100, "TFT": 600, "GTFT": 600, "WSLS": 600} if good else \
        {"ALLC": 100, "ALLD": 1700, "TFT": 200, "GTFT": 0, "WSLS": 0}
    out = {}
    for prefix in ("end_store", "last_payoff"):
        for name in STRATEGY_NAMES:
            c = counts[name]
            out.update({f"{prefix}_{name}_count": c, f"{prefix}_{name}_mean": 1.5 if c else "",
                        f"{prefix}_{name}_var": 0.2 if c else ""})
    out.update({"end_store_min": -0.5, "end_store_max": 4.0, "end_negative_store_share": 0.001,
                "parent_draws": rung7a.STEPS, "young_parent_draws": 5000, "young_parent_share": 0.1,
                "young_population_share": 0.11})
    return out


def _rows(test_ok, shuffled_ok):
    rows = []
    for arm, ok in (("test", test_ok), ("shuffled", shuffled_ok), ("p0", 100)):
        for k, seed in enumerate(rung7a.SEEDS):
            good = k < ok
            door = k % 7 == 0
            rows.append({
                "arm": arm, "seed": seed, **rung7a.REGISTERED[arm], "history_length": rung7a.STEPS,
                "final_mean_cooperation_rate": 0.9 if good else 0.1,
                "final_reciprocal_strategy_frequency": 0.9 if good else 0.1,
                "final_ALLD_frequency": 0.05 if good else 0.85,
                "final_ALLC_frequency": 0.05,
                "final_TFT_frequency": 0.3 if good else 0.1, "final_GTFT_frequency": 0.3 if good else 0.0,
                "final_WSLS_frequency": 0.3 if good else 0.0,
                "final_threshold_success": int(good),
                "max_ALLC_frequency": 0.2 if door else 0.1,
                "max_ALLD_frequency": 0.9,
                "allc_reached_door": int(door),
                "first_door_step": 12_000 if door else "",
                "max_ALLD_after_door": 0.9 if door else "",
                "new_pairs": 1000, "remeet_both": 5, "remeet_one": 2, "remeet_neither": 993,
                "immediate_repairs": 4, "evictions": 9000, "replacement_deletions": 500,
                "remeet_both_share": 0.005, "remeet_one_share": 0.002, "remeet_neither_share": 0.993,
                "immediate_repairs_share": 0.004,
                "evictions_per_individual_step": 9e-5, "replacement_deletions_per_individual_step": 5e-6,
                "mean_memory_end": 4.5, "max_memory_end": 5,
                "realized_failure_rate": 0.05, "default_read_fraction": 0.01 if arm == "shuffled" else "",
                **_store_fields(good),
            })
    return rows


def test_verdict_boundaries():
    assert rung7a.verdict(_rows(80, 20)) == (True, {"test": 80, "shuffled": 20, "p0": 100})
    assert rung7a.verdict(_rows(79, 20))[0] is False
    assert rung7a.verdict(_rows(80, 21))[0] is False


@pytest.mark.parametrize("mutate", [
    lambda r: r[3].update(store_leak=0.1),
    lambda r: r[3].update(store_leak=1),
    lambda r: r[3].update(baseline_income=2.0),
    lambda r: r[3].update(model_class="BoundedMemoryFailedHelpAsyncModel"),
    lambda r: r[3].update(config_fingerprint=rung6b.REGISTERED["test"]["config_fingerprint"]),
    lambda r: r[3].update(memory_capacity=6),
    lambda r: r[3].update(history_length=49_999),
    lambda r: r[3].update(end_store_TFT_count=601),
    lambda r: r[3].update(end_store_TFT_count=600.0),
    lambda r: r[3].update(end_store_TFT_count=-1, end_store_GTFT_count=1201),
    lambda r: r[3].update(end_store_TFT_count=599, end_store_GTFT_count=601),  # allowed: one replacement
    lambda r: r[3].update(end_store_TFT_count=598, end_store_GTFT_count=602),
    lambda r: r[3].update(last_payoff_TFT_count=599, last_payoff_GTFT_count=601),
    lambda r: r[3].update(end_store_TFT_mean=math.nan),
    lambda r: r[3].update(end_store_TFT_var=-0.1),
    lambda r: r[3].update(last_payoff_TFT_mean=""),
    lambda r: r[85].update(end_store_GTFT_mean=1.0),
    lambda r: r[3].update(end_store_min=5.0),
    lambda r: r[3].update(end_store_max=math.inf),
    lambda r: r[3].update(end_negative_store_share=1.5),
    lambda r: r[3].update(young_parent_share=0.2),
    lambda r: r[3].update(young_population_share=-0.1),
    lambda r: r[3].update(parent_draws=49_999),
    lambda r: r[3].update(young_parent_draws=50_001, young_parent_share=1.00002),
    lambda r: r[3].update(remeet_neither=992),
    lambda r: r[150].update(default_read_fraction=""),
    lambda r: r[3].update(final_GTFT_frequency=0.5),
    lambda r: r[7].update(final_threshold_success=0),
    lambda r: r.pop(),
])
def test_invalid_rows_give_no_verdict(mutate):
    rows = _rows(80, 20)
    mutate(rows)
    if rows[3].get("end_store_GTFT_count") == 601 and rows[3]["end_store_TFT_count"] == 599:
        assert rung7a.verdict(rows)[0] is True  # one replacement may move one individual
        return
    with pytest.raises(RuntimeError):
        rung7a.verdict(rows)
