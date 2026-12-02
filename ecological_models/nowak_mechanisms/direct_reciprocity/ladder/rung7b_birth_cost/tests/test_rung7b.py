"""Tests for rung 7b (births that need energy). All simulations use unregistered seeds (not 900-999)."""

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
from ...rung7a_energy_store.model import (
    StoreBoundedMemoryFailedHelpAsyncModel,
    StoreBoundedShuffledFailedHelpAsyncModel,
)
from .. import run as rung7b
from ..model import BirthCostStoreFailedHelpAsyncModel, BirthCostStoreShuffledFailedHelpAsyncModel

REPO = Path(__file__).resolve().parents[6]
RUNG7A_RUN_COMMIT = "7d9919b"
OLD_CLASS = {"test": StoreBoundedMemoryFailedHelpAsyncModel, "shuffled": StoreBoundedShuffledFailedHelpAsyncModel,
             "p0": StoreBoundedMemoryFailedHelpAsyncModel}
NEW_CLASS = {"test": BirthCostStoreFailedHelpAsyncModel, "shuffled": BirthCostStoreShuffledFailedHelpAsyncModel,
             "p0": BirthCostStoreFailedHelpAsyncModel, "unconditional": BirthCostStoreFailedHelpAsyncModel}


def small_model(arm="test", n=8, seed=9900, **overrides):
    cfg = {**rung7b.model_config(arm, seed, steps=10, n_sites=n), **overrides}
    return NEW_CLASS[arm](cfg)


class _ScriptedRng:
    """Scripted parent (or the first index with positive probability) and death, a scripted mutation draw."""

    def __init__(self, parent, death, mutation_draw):
        self.parent, self.death, self.mutation_draw = parent, death, mutation_draw
        self.p = None

    def choice(self, n, p=None):
        self.p = np.array(p)
        return self.parent

    def integers(self, low, high=None):
        return self.death if low == 0 else 1

    def random(self):
        return self.mutation_draw


# --- frozen configuration ----------------------------------------------------------------------------------


def test_frozen_config_is_rung7a_at_its_run_commit_plus_the_birth_cost(tmp_path):
    archive = subprocess.run(
        ["git", "archive", RUNG7A_RUN_COMMIT, "ecological_models/__init__.py", "ecological_models/nowak_mechanisms",
         "moran_models/__init__.py", "moran_models/nowak_mechanisms/__init__.py",
         "moran_models/nowak_mechanisms/direct_reciprocity", "moran_models/interaction_kernel"],
        cwd=REPO, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(archive)).extractall(tmp_path, filter="data")
    code = (f"import json, sys\nsys.path.insert(0, {str(tmp_path)!r})\n"
            "from ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung7a_energy_store import run as r\n"
            "print(json.dumps({'file': r.__file__, **{a: r.FROZEN[a] for a in r.ARMS}}))\n")
    proc = subprocess.run([sys.executable, "-I", "-c", code], cwd=tmp_path, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    old = json.loads(proc.stdout)
    assert old["file"].startswith(str(tmp_path))
    for arm in ("test", "shuffled", "p0"):
        assert rung7b.FROZEN[arm] == {**old[arm], "birth_cost": 100.0}
    assert rung7b.FROZEN["unconditional"] == {
        **old["test"], "birth_cost": 100.0,
        "initial_strategy_frequencies": {"ALLC": 1.0, "ALLD": 0.0, "GTFT": 0.0, "TFT": 0.0, "WSLS": 0.0}}


def test_effective_config_passes_the_pre_run_check():
    rung7b.check_setup()
    for arm in rung7b.ARMS:
        assert rung7b.scientific(rung7b.model_config(arm, 9901)) == rung7b.FROZEN[arm]


def test_pre_run_check_stops_on_a_changed_birth_cost(monkeypatch):
    monkeypatch.setattr(rung7b, "BIRTH_COST", 50.0)
    with pytest.raises(RuntimeError, match="birth_cost"):
        rung7b.check_setup()


def test_pre_run_check_stops_on_a_changed_rung7a_setting(monkeypatch):
    monkeypatch.setattr(rung7a, "STORE_LEAK", 0.1)
    with pytest.raises(RuntimeError, match="store_leak"):
        rung7b.check_setup()


@pytest.mark.parametrize("swap", [BirthCostStoreShuffledFailedHelpAsyncModel, StoreBoundedMemoryFailedHelpAsyncModel])
def test_pre_run_check_stops_on_a_swapped_class(monkeypatch, swap):
    monkeypatch.setitem(rung7b.ARM_CLASS, "unconditional", swap)
    with pytest.raises(RuntimeError, match="model class"):
        rung7b.check_setup()


def test_pre_run_check_stops_on_changed_shared_thresholds(monkeypatch):
    monkeypatch.setattr(rung7b.proof, "FINAL_ALLD_SUCCESS_THRESHOLD", 0.5)
    with pytest.raises(RuntimeError, match="thresholds"):
        rung7b.check_setup()


def test_constants():
    assert rung7b.SEEDS == list(range(900, 1000))
    assert (rung7b.N_SITES, rung7b.STEPS, rung7b.MEMORY_CAPACITY, rung7b.BIRTH_COST) == (2000, 50_000, 5, 100.0)
    assert (rung7b.BASELINE_INCOME, rung7b.STORE_LEAK) == (1.0, 0.01)
    assert rung7b.BIRTH_COST == rung7b.BASELINE_INCOME / rung7b.STORE_LEAK
    assert (rung7b.COOP_MIN, rung7b.RECIP_MIN, rung7b.ALLD_MAX) == (0.60, 0.50, 0.25)
    assert rung7b.ARMS == ("test", "shuffled", "p0", "unconditional")
    assert (rung7b.TEST_PASS_MIN, rung7b.CONTROL_PASS_MAX) == (80, 20)
    assert len({rung7b.REGISTERED[a]["config_fingerprint"] for a in rung7b.ARMS}) == 3
    assert rung7b.REGISTERED["test"]["config_fingerprint"] != rung7a.REGISTERED["test"]["config_fingerprint"]


def test_the_unconditional_arm_starts_with_every_individual_allc():
    m = small_model("unconditional", n=200)
    assert np.all(m.strategy == STRATEGY_IDS["ALLC"])
    assert m.cfg["partner_persistence_probability"] == 0.9


# --- reduction to rung 7a: kappa = 0 ------------------------------------------------------------------------


@pytest.mark.parametrize("arm", ("test", "shuffled", "p0"))
def test_zero_cost_reproduces_rung7a_exactly(arm):
    cfg = rung7a.model_config(arm, 9902, steps=600, n_sites=200)
    old = OLD_CLASS[arm](cfg)
    new = NEW_CLASS[arm]({**cfg, "birth_cost": 0.0})
    for _ in range(600):
        old.step()
        new.step()
    assert new.history == old.history
    for field in ("strategy", "lineage", "store", "age", "latest_fitness", "latest_payoff", "own_view",
                  "partner_view", "remembered", "last_met", "previous_partner", "last_action"):
        assert np.array_equal(getattr(new, field), getattr(old, field)), field
    assert new.memory == old.memory
    assert new.rng.bit_generator.state == old.rng.bit_generator.state
    if arm == "shuffled":
        assert new.shuffle_rng.bit_generator.state == old.shuffle_rng.bit_generator.state
    for field in ("failed_gives", "intended_gives", "parent_draws", "young_parent_draws", "young_population_sum",
                  *rung6b.COUNT_FIELDS):
        assert getattr(new, field) == getattr(old, field), field
    assert new.funded_births == new.unfunded_births == new.no_eligible_draws == 0


def test_runner_rows_at_zero_cost_match_rung7a_rows(monkeypatch):
    monkeypatch.setattr(rung7b, "BIRTH_COST", 0.0)
    for arm in ("test", "shuffled", "p0"):
        new = rung7b.run_arm(arm, 9903, steps=200, n_sites=200)
        old = rung7a.run_arm(arm, 9903, steps=200, n_sites=200)
        for key, value in old.items():
            if key in ("model_class", "config_fingerprint"):
                continue
            if isinstance(value, float) and math.isnan(value):
                assert math.isnan(new[key])
            else:
                assert new[key] == value, key


# --- eligibility and the cost ----------------------------------------------------------------------------------


def test_an_ineligible_individual_is_never_drawn_and_the_draw_is_the_restricted_softmax():
    m = small_model(n=10, seed=9904)
    m.store[:] = [50.0, 150.0, 99.999, 100.0, 300.0, -20.0, 120.0, 0.0, 250.0, 99.0]
    weight = 0.01 * m.store
    eligible = m.store >= 100.0
    direct = np.where(eligible, np.exp(weight - weight[eligible].max()), 0.0)
    direct /= direct.sum()
    state = m.rng.bit_generator.state
    m._apply_moran_replacement(weight)
    probe = np.random.default_rng()
    probe.bit_generator.state = state
    assert m.last_parent == int(probe.choice(10, p=direct))
    scripted = small_model(n=10, seed=9904)
    scripted.store[:] = [50.0, 150.0, 99.999, 100.0, 300.0, -20.0, 120.0, 0.0, 250.0, 99.0]
    scripted.rng = _ScriptedRng(parent=1, death=2, mutation_draw=0.99)
    scripted._apply_moran_replacement(0.01 * scripted.store)
    assert np.allclose(scripted.rng.p, direct, rtol=0, atol=1e-15)
    assert np.all(scripted.rng.p[~eligible] == 0.0)
    for seed in range(9905, 9925):  # many real draws: never an ineligible parent
        m = small_model(n=10, seed=seed)
        m.store[:] = [50.0, 150.0, 99.999, 100.0, 300.0, -20.0, 120.0, 0.0, 250.0, 99.0]
        m._apply_moran_replacement(0.01 * m.store)
        assert eligible[m.last_parent]


def test_with_everyone_eligible_the_draw_is_rung7a_s():
    m = small_model(n=12, seed=9926)
    m.store[:] = np.linspace(100.0, 400.0, 12)
    old = StoreBoundedMemoryFailedHelpAsyncModel(
        {k: v for k, v in rung7b.model_config("test", 9926, steps=10, n_sites=12).items() if k != "birth_cost"})
    old.store[:] = m.store
    m._apply_moran_replacement(0.01 * m.store)
    old._apply_moran_replacement(0.01 * old.store)
    assert m.last_parent == old.last_parent
    assert m.rng.bit_generator.state == old.rng.bit_generator.state


@pytest.mark.parametrize("parent,death,draw,category", [
    (1, 0, 0.99, "funded"),  # a birth to another site
    (0, 0, 0.0, "funded_self_mutant"),  # a mutant on its parent's own site
    (0, 0, 0.99, "self"),  # an unmutated offspring on its parent's own site: no birth
])
def test_the_cost_by_case(parent, death, draw, category):
    m = small_model(n=8)
    m.store[:] = np.arange(8, dtype=float) * 50 + 120.0
    m.age[:] = np.arange(8) + 300
    m.strategy[:] = STRATEGY_IDS["GTFT"]
    before_store, before_age = m.store.copy(), m.age.copy()
    m.rng = _ScriptedRng(parent, death, draw)
    m._apply_moran_replacement(0.01 * m.store)
    untouched = (np.arange(8) != death) & (np.arange(8) != parent)
    assert np.array_equal(m.store[untouched], before_store[untouched])
    assert np.array_equal(m.age[untouched], before_age[untouched])
    if category == "funded":
        assert m.store[parent] == before_store[parent] - 100.0 and m.age[parent] == before_age[parent]
        assert (m.store[death], m.age[death]) == (100.0, 0)
        assert (m.funded_births, m.funded_by_strategy[STRATEGY_IDS["GTFT"]]) == (1, 1)
    elif category == "funded_self_mutant":
        assert (m.store[0], m.age[0]) == (100.0, 0) and m.funded_births == 1
        assert m.funded_by_strategy[STRATEGY_IDS["GTFT"]] == 1  # the parent's strategy before mutation
        assert m.strategy[0] != STRATEGY_IDS["GTFT"]
    else:
        assert (m.store[0], m.age[0]) == (before_store[0], before_age[0])
        assert m.funded_births == 0 and m.self_replacements_eligible == 1
    assert m.unfunded_births == m.self_replacements_fallback == m.no_eligible_draws == 0


@pytest.mark.parametrize("death,draw,category", [(3, 0.99, "unfunded"), (2, 0.99, "fallback_self"),
                                                 (2, 0.0, "unfunded")])
def test_a_fallback_draw_uses_rung7a_weights_and_costs_nothing(death, draw, category):
    m = small_model(n=8)
    m.store[:] = np.linspace(-50.0, 99.0, 8)  # nobody eligible
    weight = 0.01 * m.store
    before = m.store.copy()
    m.rng = _ScriptedRng(parent=2, death=death, mutation_draw=draw)
    m._apply_moran_replacement(weight)
    assert np.allclose(m.rng.p, m._global_softmax_probabilities(weight), rtol=0, atol=1e-15)
    assert m.store[2] == (100.0 if death == 2 and draw == 0.0 else before[2])  # the parent pays nothing
    assert m.no_eligible_draws == 1 and m.funded_births == 0 and m.self_replacements_eligible == 0
    if category == "unfunded":
        assert m.unfunded_births == 1 and m.self_replacements_fallback == 0
        assert (m.store[death], m.age[death]) == (100.0, 0)
    else:
        assert m.unfunded_births == 0 and m.self_replacements_fallback == 1


def test_barred_shares_count_individual_draws_per_strategy_and_the_late_window():
    m = small_model(n=6, simulation_steps=10_002)
    m.strategy[:] = [STRATEGY_IDS[s] for s in ("ALLD", "ALLD", "GTFT", "GTFT", "GTFT", "TFT")]
    m.store[:] = [50.0, 200.0, 100.0, 99.0, 300.0, 10.0]
    m.rng = _ScriptedRng(parent=4, death=4, mutation_draw=0.99)
    m.step_index = 1  # before the late window (it starts at step index 2)
    m._apply_moran_replacement(0.01 * m.store)
    m.step_index = 2
    m._apply_moran_replacement(0.01 * m.store)
    a, g, t = STRATEGY_IDS["ALLD"], STRATEGY_IDS["GTFT"], STRATEGY_IDS["TFT"]
    assert (m.present_draws[a], m.barred_draws[a]) == (4, 2)
    assert (m.present_draws[g], m.barred_draws[g]) == (6, 2)
    assert (m.present_draws[t], m.barred_draws[t]) == (2, 2)
    assert (m.present_draws_late[g], m.barred_draws_late[g]) == (3, 1)
    m.parent_draws = 2
    d = rung7b.birth_diagnostics(m)
    assert d["barred_share_ALLD"] == 0.5 and d["barred_share_TFT"] == 1.0 and d["barred_share_ALLC"] == ""
    assert d["barred_share_all"] == 6 / 12 and d["barred_share_late_all"] == 3 / 6


def test_barred_shares_pool_individual_draws_when_the_mix_changes():
    """Pooled exposure, not an average of per-draw fractions: ALLD is 1 of 8 individuals (barred) at the first draw
    and 3 of 8 (none barred) at the second, so its share is 1/4, not (1 + 0) / 2."""
    m = small_model(n=8)
    m.rng = _ScriptedRng(parent=7, death=7, mutation_draw=0.99)
    g, a = STRATEGY_IDS["GTFT"], STRATEGY_IDS["ALLD"]
    m.strategy[:] = [a] + [g] * 7
    m.store[:] = [50.0] + [200.0] * 7
    m._apply_moran_replacement(0.01 * m.store)
    m.strategy[:] = [a] * 3 + [g] * 5
    m.store[:] = 200.0
    m._apply_moran_replacement(0.01 * m.store)
    m.parent_draws = 2
    d = rung7b.birth_diagnostics(m)
    assert (d["barred_draws_ALLD"], d["present_draws_ALLD"], d["barred_share_ALLD"]) == (1, 4, 0.25)
    assert (d["barred_draws_GTFT"], d["present_draws_GTFT"], d["barred_share_GTFT"]) == (0, 12, 0.0)


def test_donor_energy_on_a_real_step_with_failures_and_a_replacement():
    """A real step (mixed strategies, failed help 0.5): gives and receipts per strategy equal the executed acts,
    counted with the strategies during the turns, although the replacement then changes one individual."""
    m = small_model(n=40, seed=9931, failed_help_probability=0.5)
    m.strategy[:] = np.arange(40) % 5
    during = m.strategy.copy()
    acts = []
    write = m._write_views
    m._write_views = lambda turn_acts: (acts.extend(turn_acts), write(turn_acts))
    while True:  # find a step whose replacement changes someone's strategy
        snapshot = (m.strategy.copy(), m.gives_by_strategy.copy(), m.received_by_strategy.copy(),
                    m.individual_steps.copy())
        acts.clear()
        during = m.strategy.copy()
        failed_before = m.failed_gives
        m.step()
        if not np.array_equal(m.strategy, during) and m.failed_gives > failed_before:
            break
    gives = np.zeros(5, dtype=int)
    received = np.zeros(5, dtype=int)
    for donor, recipient, act in acts:
        if act == COOPERATE:
            gives[during[donor]] += 1
            received[during[recipient]] += 1
    assert np.array_equal(m.gives_by_strategy - snapshot[1], gives)
    assert np.array_equal(m.received_by_strategy - snapshot[2], received)
    assert np.array_equal(m.individual_steps - snapshot[3], np.bincount(during, minlength=5))
    d = rung7b.birth_diagnostics(m)
    for sid, name in enumerate(STRATEGY_NAMES):
        steps_k = int(m.individual_steps[sid])
        assert d[f"gives_per_individual_step_{name}"] == m.gives_by_strategy[sid] / steps_k
        assert d[f"energy_given_per_individual_step_{name}"] == 0.5 * m.gives_by_strategy[sid] / steps_k
        assert d[f"energy_received_per_individual_step_{name}"] == 1.5 * m.received_by_strategy[sid] / steps_k


def test_donor_energy_counts_on_a_scripted_turn():
    m = small_model(n=6)
    m.strategy[:] = [STRATEGY_IDS[s] for s in ("ALLC", "ALLD", "TFT", "GTFT", "ALLC", "WSLS")]
    m._write_views = lambda acts: None
    m._after_turn([(0, 1, COOPERATE), (1, 0, DEFECT), (2, 3, COOPERATE), (4, 5, COOPERATE), (5, 4, DEFECT)])
    c = STRATEGY_IDS
    assert m.gives_by_strategy[c["ALLC"]] == 2 and m.gives_by_strategy[c["TFT"]] == 1
    assert m.gives_by_strategy[c["ALLD"]] == 0 and m.gives_by_strategy.sum() == 3
    assert m.received_by_strategy[c["ALLD"]] == 1 and m.received_by_strategy[c["GTFT"]] == 1
    assert m.received_by_strategy[c["WSLS"]] == 1 and m.received_by_strategy.sum() == 3


def test_individual_steps_are_counted_once_per_step_with_the_strategies_during_the_turns():
    m = small_model(n=20, seed=9927)
    strategies = []
    for _ in range(5):
        strategies.append(m.strategy.copy())
        m.step()
    expected = sum(np.bincount(s, minlength=5) for s in strategies)
    assert np.array_equal(m.individual_steps, expected) and m.individual_steps.sum() == 100


def test_a_real_run_s_gives_match_the_payoffs():
    """Every step: sum of payoffs = (b - c) x executed gives; checked over a short run."""
    m = small_model(n=40, seed=9928)
    for _ in range(50):
        before = int(m.gives_by_strategy.sum())
        m.step()
        gives = int(m.gives_by_strategy.sum()) - before
        assert math.isclose(float(m.latest_payoff.sum()), (1.5 - 0.5) * gives, abs_tol=1e-9)


@pytest.mark.parametrize("kappa", [-1.0, math.nan, math.inf, True, "100"])
def test_invalid_birth_costs_are_refused(kappa):
    for arm in ("test", "shuffled"):
        with pytest.raises(ValueError):
            small_model(arm, birth_cost=kappa)


# --- the runner -----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("arm", rung7b.ARMS)
def test_short_run_at_n2000_is_deterministic_and_valid(arm):
    a = rung7b.run_arm(arm, 9929, steps=30)
    assert a == rung7b.run_arm(arm, 9929, steps=30)
    assert a["n_sites"] == 2000 and a["birth_cost"] == 100.0 and a["history_length"] == 30
    assert a["model_class"] == rung7b.REGISTERED_CLASS[arm]
    rung6b.validate_memory(a, arm, 30)
    rung7a.validate_store(a, arm, 30)
    rung7b.validate_births(a, arm, 30)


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
        self.funded_births = self.unfunded_births = self.self_replacements_eligible = 0
        self.self_replacements_fallback = self.no_eligible_draws = 0
        self.funded_by_strategy = np.zeros(5, dtype=np.int64)
        self.barred_draws = np.zeros(5, dtype=np.int64)
        self.present_draws = np.zeros(5, dtype=np.int64)
        self.barred_draws_late = np.zeros(5, dtype=np.int64)
        self.present_draws_late = np.zeros(5, dtype=np.int64)
        self.gives_by_strategy = np.zeros(5, dtype=np.int64)
        self.received_by_strategy = np.zeros(5, dtype=np.int64)
        self.individual_steps = np.zeros(5, dtype=np.int64)
        self.counts = np.bincount(self.strategy, minlength=5)

    def step(self):
        self.steps += 1
        self.parent_draws += 1
        self.young_parent_draws += int(self.steps <= 230)
        self.young_population_sum += 0.1
        self.funded_births += 1
        self.funded_by_strategy[STRATEGY_IDS["GTFT"]] += 1
        self.present_draws += self.counts
        self.barred_draws[STRATEGY_IDS["ALLD"]] += 10
        if self.steps > 40_000:
            self.present_draws_late += self.counts
            self.barred_draws_late[STRATEGY_IDS["ALLD"]] += 10
        self.individual_steps += self.counts
        self.gives_by_strategy[STRATEGY_IDS["GTFT"]] += 3000
        self.received_by_strategy[STRATEGY_IDS["GTFT"]] += 3000
        self.history.append(entry)
        if self.steps == int(self.cfg["simulation_steps"]):
            calls.append((name, self.cfg["random_seed"], self.cfg["n_sites"], self.steps,
                          self.cfg["birth_cost"], self.cfg["initial_strategy_frequencies"]["ALLC"]))

    def memory_sizes(self):
        return np.full(self.n_sites, 5)

    return type(name, (), {"__init__": __init__, "step": step, "memory_sizes": memory_sizes})


def test_production_path_dispatches_arms_keys_and_metadata(monkeypatch, tmp_path):
    calls, checks = [], []
    stubs = {arm: _instrumented(rung7b.REGISTERED_CLASS[arm], calls) for arm in rung7b.ARMS}
    monkeypatch.setattr(rung7b, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung7b, "check_setup", lambda: checks.append(len(calls)))
    met, counts, rows = rung7b.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert checks == [0]
    assert met is False and counts == {"test": 100, "shuffled": 100, "p0": 100, "unconditional": 100}
    assert len(calls) == 400 and {c[2:5] for c in calls} == {(2000, 50_000, 100.0)}
    assert sorted(c[5] for c in calls) == [0.0] * 300 + [1.0] * 100
    for r in rows:
        assert r["config_fingerprint"] == rung7b.REGISTERED[r["arm"]]["config_fingerprint"]
        assert r["funded_births_GTFT"] == 50_000 and r["barred_share_ALLD"] == 0.1
        assert r["energy_given_per_individual_step_GTFT"] == 0.5 * 3000 / 1400
    assert len((tmp_path / "rung7b_partial.jsonl").read_text().splitlines()) == 400
    csv_lines = (tmp_path / "rung7b_replicates.csv").read_text().splitlines()
    assert len(csv_lines) == 401 and csv_lines[1].startswith("abc123,test,900")


def test_an_invalid_set_writes_no_csv(monkeypatch, tmp_path):
    calls = []
    stubs = {arm: _instrumented(rung7b.REGISTERED_CLASS[arm], calls) for arm in rung7b.ARMS}
    monkeypatch.setattr(rung7b, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung7b, "check_setup", lambda: None)
    monkeypatch.setattr(rung7b, "registered_tasks", lambda: [("test", 900)])
    with pytest.raises(RuntimeError, match="missing"):
        rung7b.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert not (tmp_path / "rung7b_replicates.csv").exists()


def _birth_fields():
    out = {"funded_births": 49_000, "unfunded_births": 10, "self_replacements_eligible": 980,
           "self_replacements_fallback": 10, "no_eligible_draws": 20}
    for name in STRATEGY_NAMES:
        out.update({f"funded_births_{name}": 9800, f"individual_steps_{name}": 20_000_000,
                    f"gives_{name}": 10_000_000, f"received_{name}": 10_000_000,
                    f"gives_per_individual_step_{name}": 0.5,
                    f"energy_given_per_individual_step_{name}": 0.25,
                    f"energy_received_per_individual_step_{name}": 0.75,
                    f"barred_draws_{name}": 2_000_000, f"present_draws_{name}": 20_000_000,
                    f"barred_share_{name}": 0.1,
                    f"barred_draws_late_{name}": 480_000, f"present_draws_late_{name}": 4_000_000,
                    f"barred_share_late_{name}": 0.12})
    out.update({"barred_draws_all": 10_000_000, "present_draws_all": 100_000_000, "barred_share_all": 0.1,
                "barred_draws_late_all": 2_400_000, "present_draws_late_all": 20_000_000,
                "barred_share_late_all": 0.12})
    return out


def _rows(test_ok, shuffled_ok):
    base = {r["arm"] + str(r["seed"]): r for r in _rows7a(test_ok, shuffled_ok)}
    rows = []
    for arm, ok in (("test", test_ok), ("shuffled", shuffled_ok), ("p0", 100), ("unconditional", 0)):
        for k, seed in enumerate(rung7b.SEEDS):
            template = base[("test" if arm == "unconditional" else arm) + str(k)]
            rows.append({**template, "arm": arm, "seed": seed, **rung7b.REGISTERED[arm], **_birth_fields(),
                         "default_read_fraction": 0.01 if arm == "shuffled" else ""})
            if arm == "unconditional":
                rows[-1].update({k2: template_bad[k2] for k2 in template_bad})
    return rows


def _rows7a(test_ok, shuffled_ok):
    from ...rung7a_energy_store.tests import test_rung7a as t7a
    rows = t7a._rows(test_ok, shuffled_ok)
    for r in rows:
        r["seed"] = r["seed"] - 800
    return rows


template_bad = {k: v for k, v in _rows7a(0, 0)[0].items()
                if k.startswith("final_") or k.startswith("end_store_") or k.startswith("last_payoff_")}


def test_verdict_boundaries_ignore_the_reported_arms():
    assert rung7b.verdict(_rows(80, 20)) == (True, {"test": 80, "shuffled": 20, "p0": 100, "unconditional": 0})
    assert rung7b.verdict(_rows(79, 20))[0] is False
    assert rung7b.verdict(_rows(80, 21))[0] is False


@pytest.mark.parametrize("mutate", [
    lambda r: r[3].update(birth_cost=50.0),
    lambda r: r[3].update(birth_cost=100),
    lambda r: r[350].update(config_fingerprint=rung7b.REGISTERED["test"]["config_fingerprint"]),
    lambda r: r[3].update(model_class="StoreBoundedMemoryFailedHelpAsyncModel"),
    lambda r: r[3].update(funded_births=49_001),
    lambda r: r[3].update(unfunded_births=11, funded_births=48_999),
    lambda r: r[3].update(no_eligible_draws=21),
    lambda r: r[3].update(funded_births_ALLC=9801),
    lambda r: r[3].update(funded_births=49_000.0),
    lambda r: r[3].update(individual_steps_ALLC=20_000_001),
    lambda r: r[3].update(gives_ALLC=10_000_001),
    lambda r: r[3].update(energy_given_per_individual_step_ALLC=0.3),
    lambda r: r[3].update(energy_received_per_individual_step_TFT=""),
    lambda r: r[3].update(barred_share_ALLD=1.5),
    lambda r: r[3].update(barred_share_late_all=""),
    lambda r: r[3].update(barred_share_all=math.nan),
    lambda r: r[3].update(barred_share_ALLD=""),
    lambda r: r[3].update(barred_share_late_ALLD=""),
    lambda r: r[3].update(barred_share_ALLD=0.11),
    lambda r: r[3].update(barred_draws_ALLD=2_000_001),
    lambda r: r[3].update(present_draws_late_ALLD=3_999_999),
    lambda r: r[3].update(present_draws_ALLC=19_999_999),
    lambda r: r[3].update(barred_draws_ALLC=20_000_001),
    lambda r: r[3].update(individual_steps_ALLC=0, gives_ALLC=0, received_ALLC=0, gives_per_individual_step_ALLC="",
                          energy_given_per_individual_step_ALLC="", energy_received_per_individual_step_ALLC=""),
    lambda r: r[3].update(gives_per_individual_step_ALLC=0.6),
    lambda r: r[3].update(gives_per_individual_step_ALLC=""),
    lambda r: r[3].update(store_leak=0.1),
    lambda r: r[3].update(end_store_TFT_count=601),
    lambda r: r[3].update(history_length=49_999),
    lambda r: r[7].update(final_threshold_success=0),
    lambda r: r.pop(),
])
def test_invalid_rows_give_no_verdict(mutate):
    rows = _rows(80, 20)
    mutate(rows)
    with pytest.raises(RuntimeError):
        rung7b.verdict(rows)
