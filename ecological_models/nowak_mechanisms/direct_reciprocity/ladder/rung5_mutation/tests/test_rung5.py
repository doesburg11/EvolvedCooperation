"""Tests for rung 5 (mutation). All simulations use unregistered seeds (not 500-599)."""

from __future__ import annotations

import math
from collections import Counter

import numpy as np
import pytest

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE as C,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    DEFECT as D,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_IDS,
    STRATEGY_NAMES,
)

from ...rung4_failed_help import run as rung4
from ...rung4_failed_help.model import FailedHelpAsyncModel, ShuffledFailedHelpAsyncModel
from .. import run as rung5

N_STRATS = len(STRATEGY_NAMES)


# --- reduction to rung 4 and configuration -----------------------------------------------------------------


@pytest.mark.parametrize("arm", rung5.ARMS)
def test_zero_mutation_reproduces_rung4_rows(arm, monkeypatch):
    monkeypatch.setattr(rung5, "MUTATION_RATE", 0.0)
    new = rung5.run_arm(arm, 9501, steps=300)
    old = rung4.run_arm(arm, 9501, steps=300)
    for key, value in old.items():
        if isinstance(value, float) and math.isnan(value):
            assert math.isnan(new[key])
        else:
            assert new[key] == value, key


def test_config_differs_from_rung4_only_in_mutation():
    for arm in rung5.ARMS:
        new, old = rung5.model_config(arm, 9502), rung4.model_config(arm, 9502)
        assert {k for k in new.keys() | old.keys() if new.get(k) != old.get(k)} == {"mutation_rate"}
        assert new["mutation_rate"] == 0.01 and old["mutation_rate"] == 0.0
        for key, value in rung5.REGISTERED[arm].items():
            assert new[key] == value
    assert rung5.SEEDS == list(range(500, 600))
    assert rung5.ARMS == ("test", "shuffled", "p0")


# --- the mutation rule -------------------------------------------------------------------------------------


def _forced_parent_model(cls, mu, seed, parent=0):
    m = cls(rung5.model_config("shuffled" if cls is ShuffledFailedHelpAsyncModel else "test", seed, steps=10)
            | {"mutation_rate": mu})
    fitness = np.zeros(m.n_sites)
    fitness[parent] = 1000.0  # softmax picks this parent with probability 1 to machine precision
    return m, fitness


def test_realized_mutation_rate_is_close_to_mu():
    m, fitness = _forced_parent_model(FailedHelpAsyncModel, 0.01, 9503)
    m.strategy[:] = STRATEGY_IDS["GTFT"]
    mutations, trials = 0, 60_000
    for _ in range(trials):
        m._apply_moran_replacement(fitness)
        changed = np.flatnonzero(m.strategy != STRATEGY_IDS["GTFT"])
        mutations += changed.size
        m.strategy[changed] = STRATEGY_IDS["GTFT"]
    assert abs(mutations / trials - 0.01) < 4 * math.sqrt(0.01 * 0.99 / trials)


@pytest.mark.parametrize("parent_strategy", STRATEGY_NAMES)
def test_targets_are_uniform_among_the_other_four_for_each_parent(parent_strategy):
    m, fitness = _forced_parent_model(FailedHelpAsyncModel, 1.0, 9504)
    pid = STRATEGY_IDS[parent_strategy]
    targets = Counter()
    trials = 8_000
    for _ in range(trials):
        m.strategy[:] = pid
        m._apply_moran_replacement(fitness)
        changed = np.flatnonzero(m.strategy != pid)
        assert changed.size == 1  # mu = 1: the offspring always differs from its parent
        targets[int(m.strategy[changed[0]])] += 1
    assert pid not in targets
    assert set(targets) == set(range(N_STRATS)) - {pid}
    for count in targets.values():  # each 1/4; 5 standard deviations
        assert abs(count / trials - 0.25) < 5 * math.sqrt(0.25 * 0.75 / trials)


class _DeathAtZero:
    """Main stream with the death-site draw fixed to site 0; every other draw passes through."""

    def __init__(self, rng, n_sites):
        self._rng, self._n = rng, n_sites
        self.death_draws = 0

    def integers(self, low, high=None, *args, **kwargs):
        if (low, high) == (0, self._n):
            self.death_draws += 1
            return 0
        return self._rng.integers(low, high, *args, **kwargs)

    def __getattr__(self, name):
        return getattr(self._rng, name)


def _dirty_site_zero(m, shuffled):
    m.last_action[0, :] = D
    m.last_action[:, 0] = D
    if shuffled:
        m.met[0, :] = True
        m.met[:, 0] = True
        m.met[0, 0] = False


@pytest.mark.parametrize("cls", [FailedHelpAsyncModel, ShuffledFailedHelpAsyncModel])
def test_mutant_on_its_parents_own_site_gets_reset_memory(cls):
    shuffled = cls is ShuffledFailedHelpAsyncModel
    m, fitness = _forced_parent_model(cls, 1.0, 9505)  # parent 0, always mutates
    m.rng = _DeathAtZero(m.rng, m.n_sites)  # death 0: parent == death
    m.strategy[:] = STRATEGY_IDS["TFT"]
    _dirty_site_zero(m, shuffled)
    m._apply_moran_replacement(fitness)
    assert m.rng.death_draws == 1 and m.strategy[0] != STRATEGY_IDS["TFT"]
    assert np.all(m.last_action[0, :] == C) and np.all(m.last_action[:, 0] == C)
    if shuffled:
        assert not m.met[0, :].any() and not m.met[:, 0].any()


@pytest.mark.parametrize("cls", [FailedHelpAsyncModel, ShuffledFailedHelpAsyncModel])
def test_same_site_copy_without_mutation_keeps_memory(cls):
    shuffled = cls is ShuffledFailedHelpAsyncModel
    m, fitness = _forced_parent_model(cls, 0.0, 9506)  # parent 0, never mutates
    m.rng = _DeathAtZero(m.rng, m.n_sites)
    m.strategy[:] = STRATEGY_IDS["TFT"]
    _dirty_site_zero(m, shuffled)
    m._apply_moran_replacement(fitness)
    assert m.rng.death_draws == 1 and m.strategy[0] == STRATEGY_IDS["TFT"]
    assert np.all(m.last_action[0, :] == D) and np.all(m.last_action[:, 0] == D)
    if shuffled:
        assert m.met[0, 1:].all()


# --- diagnostics -------------------------------------------------------------------------------------------


def test_crossing_diagnostics_on_a_scripted_series():
    allc = [0.0, 0.10, 0.16, 0.12, 0.20]
    alld = [0.30, 0.05, 0.01, 0.08, 0.02]
    d = rung5.crossing_diagnostics(allc, alld)
    assert d == {"max_ALLC_frequency": 0.20, "max_ALLD_frequency": 0.30, "allc_reached_door": 1,
                 "first_door_step": 2, "max_ALLD_after_door": 0.08}
    d = rung5.crossing_diagnostics([0.0, 0.149], [0.1, 0.2])
    assert d["allc_reached_door"] == 0 and d["first_door_step"] == "" and d["max_ALLD_after_door"] == ""
    assert rung5.crossing_diagnostics([0.15], [0.0])["first_door_step"] == 0  # the threshold is inclusive
    with pytest.raises(ValueError):
        rung5.crossing_diagnostics([0.1], [])


class _Stub:
    """Three history entries; the last replacement turns 40 of 200 sites into ALLC."""

    failed_gives, intended_gives = 1, 20

    def __init__(self, cfg):
        self.history = []
        self.strategy = np.full(200, STRATEGY_IDS["GTFT"])

    def step(self):
        last = len(self.history) == 2
        self.history.append({
            "mean_cooperation_rate": 0.60 if last else 0.0,
            "reciprocal_strategy_frequency": 0.50 if last else 0.0,
            "ALLD_frequency": 0.25 if last else 0.9,
            "ALLC_frequency": 0.25 if last else 0.1,
            "TFT_frequency": 0.1 if last else 0.0,
            "GTFT_frequency": 0.3 if last else 0.0,
            "WSLS_frequency": 0.1 if last else 0.0,
        })
        if last:
            self.strategy[:40] = STRATEGY_IDS["ALLC"]
            self.strategy[40:50] = STRATEGY_IDS["ALLD"]


def test_run_arm_reads_the_final_entry_and_includes_the_terminal_population(monkeypatch):
    monkeypatch.setitem(rung4.ARM_SETUP, "test", (_Stub, rung4.ARM_SETUP["test"][1]))
    row = rung5.run_arm("test", 9507, steps=3)
    assert row["final_threshold_success"] == 1
    assert row["final_ALLC_frequency"] == 0.25 and row["final_GTFT_frequency"] == 0.3
    assert row["history_length"] == 3 and row["simulation_steps"] == 3
    assert row["mutation_rate"] == 0.01
    # terminal population: ALLC 40/200 = 0.20 < 0.25 from the last entry; ALLD 10/200
    assert row["max_ALLC_frequency"] == 0.25 and row["first_door_step"] == 2
    assert row["max_ALLD_frequency"] == 0.9 and row["max_ALLD_after_door"] == 0.25


def test_a_crossing_caused_only_by_the_last_replacement_is_counted(monkeypatch):
    class Late(_Stub):
        def step(self):
            super().step()
            self.history[-1]["ALLC_frequency"] = 0.0

    monkeypatch.setitem(rung4.ARM_SETUP, "test", (Late, rung4.ARM_SETUP["test"][1]))
    row = rung5.run_arm("test", 9508, steps=3)
    assert row["allc_reached_door"] == 1 and row["first_door_step"] == 3  # index 3 = after the last replacement
    assert row["max_ALLC_frequency"] == 0.20 and row["max_ALLD_after_door"] == 0.05


def test_terminal_alld_counts_in_the_overall_maximum(monkeypatch):
    class LateAlld(_Stub):
        def step(self):
            super().step()
            self.history[-1]["ALLD_frequency"] = min(self.history[-1]["ALLD_frequency"], 0.04)
            if len(self.history) == 3:
                self.strategy[40:180] = STRATEGY_IDS["ALLD"]  # terminal ALLD 0.70, above every history entry

    monkeypatch.setitem(rung4.ARM_SETUP, "test", (LateAlld, rung4.ARM_SETUP["test"][1]))
    row = rung5.run_arm("test", 9511, steps=3)
    assert row["max_ALLD_frequency"] == 0.70 and row["max_ALLD_after_door"] == 0.70


def test_short_arm_runs_are_deterministic_and_mutate():
    for arm in rung5.ARMS:
        a, b = rung5.run_arm(arm, 9509, steps=400), rung5.run_arm(arm, 9509, steps=400)
        assert a == b
    m = FailedHelpAsyncModel(rung5.model_config("test", 9510, steps=10))
    assert not (m.strategy == STRATEGY_IDS["ALLC"]).any()  # the start has no ALLC
    for _ in range(2000):
        m.step()
    assert any(h["ALLC_frequency"] > 0 for h in m.history)  # ALLC arrives only by mutation


# --- validation and verdict --------------------------------------------------------------------------------


def _rows(test_ok, shuffled_ok):
    rows = []
    for arm, ok in (("test", test_ok), ("shuffled", shuffled_ok), ("p0", 100)):
        for k, seed in enumerate(rung5.SEEDS):
            good = k < ok
            door = k % 7 == 0
            rows.append({
                "arm": arm, "seed": seed, **rung5.REGISTERED[arm], "history_length": rung5.SIMULATION_STEPS,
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
                "first_door_step": 1200 if door else "",
                "max_ALLD_after_door": 0.9 if door else "",
            })
    return rows


def test_verdict_boundaries():
    assert rung5.verdict(_rows(80, 20)) == (True, {"test": 80, "shuffled": 20, "p0": 100})
    assert rung5.verdict(_rows(79, 20))[0] is False
    assert rung5.verdict(_rows(80, 21))[0] is False


@pytest.mark.parametrize("mutate", [
    lambda r: r[3].update(mutation_rate=0.0),
    lambda r: r[3].update(mutation_rate=0.001),
    lambda r: r[3].update(failed_help_probability=0.0),
    lambda r: r[250].update(partner_persistence_probability=0.9),  # a p0 row with persistence
    lambda r: r[3].update(simulation_steps=4999, history_length=4999),
    lambda r: r[3].update(simulation_steps=5000.0),
    lambda r: r[3].update(history_length=4999),
    lambda r: r[3].update(final_ALLC_frequency=0.1),  # ALLC + ALLD + reciprocal != 1
    lambda r: r[3].update(final_GTFT_frequency=0.5),  # reciprocal shares do not add up
    lambda r: r[3].update(max_ALLC_frequency=0.01),  # below the final share
    lambda r: r[3].update(max_ALLD_frequency=0.0),
    lambda r: r[3].update(max_ALLC_frequency=math.nan),
    lambda r: r[1].update(allc_reached_door=1),  # flag without a maximum >= 0.15
    lambda r: r[0].update(allc_reached_door=0),  # maximum >= 0.15 without the flag
    lambda r: r[0].update(first_door_step=""),
    lambda r: r[0].update(first_door_step=5001),
    lambda r: r[0].update(max_ALLD_after_door=0.95),  # above the overall maximum
    lambda r: r[0].update(max_ALLD_after_door=0.01),  # below the final share, which comes after the crossing
    lambda r: r[1].update(first_door_step=10),  # diagnostics without a crossing
    lambda r: r[150].update(final_ALLD_frequency=math.nan),
    lambda r: r[7].update(final_threshold_success=0),
    lambda r: r[7].update(final_threshold_success=True),
    lambda r: r[7].update(seed=500.0),
    lambda r: r.pop(),
    lambda r: r.append(dict(r[0])),
])
def test_invalid_rows_give_no_verdict(mutate):
    rows = _rows(80, 20)
    mutate(rows)
    with pytest.raises(RuntimeError):
        rung5.verdict(rows)
