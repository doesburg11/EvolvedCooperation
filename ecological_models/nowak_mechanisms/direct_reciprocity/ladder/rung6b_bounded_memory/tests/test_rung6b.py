"""Tests for rung 6b (bounded memory). All simulations use unregistered seeds (not 700-799)."""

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

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.config import (
    direct_reciprocity_well_mixed_async_config as async_config_module,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    DEFECT,
    STRATEGY_IDS,
)

from ...rung3_alternating.model import NO_RECORD
from ...rung4_failed_help.model import FailedHelpAsyncModel, ShuffledFailedHelpAsyncModel
from ...rung6a_large_population import run as rung6a
from .. import run as rung6b
from ..model import BoundedMemoryFailedHelpAsyncModel, BoundedShuffledFailedHelpAsyncModel

REPO = Path(__file__).resolve().parents[6]
RUNG6A_RUN_COMMIT = "0caca56"
OLD_CLASS = {"test": FailedHelpAsyncModel, "shuffled": ShuffledFailedHelpAsyncModel, "p0": FailedHelpAsyncModel}
NEW_CLASS = {"test": BoundedMemoryFailedHelpAsyncModel, "shuffled": BoundedShuffledFailedHelpAsyncModel,
             "p0": BoundedMemoryFailedHelpAsyncModel}


def small_model(arm="test", n=8, capacity=2, seed=9700):
    cfg = {**rung6b.model_config(arm, seed, steps=10, n_sites=n), "memory_capacity": capacity}
    return NEW_CLASS[arm](cfg)


# --- frozen configuration ----------------------------------------------------------------------------------


def test_frozen_config_is_rung6a_at_its_run_commit_plus_memory_capacity(tmp_path):
    archive = subprocess.run(
        ["git", "archive", RUNG6A_RUN_COMMIT, "ecological_models/__init__.py", "ecological_models/nowak_mechanisms",
         "moran_models/__init__.py", "moran_models/nowak_mechanisms/__init__.py",
         "moran_models/nowak_mechanisms/direct_reciprocity", "moran_models/interaction_kernel"],
        cwd=REPO, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(archive)).extractall(tmp_path, filter="data")
    code = (f"import json, sys\nsys.path.insert(0, {str(tmp_path)!r})\n"
            "from ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung6a_large_population import run as r\n"
            "print(json.dumps({'file': r.__file__, **{a: r.FROZEN[a] for a in r.ARMS}}))\n")
    proc = subprocess.run([sys.executable, "-I", "-c", code], cwd=tmp_path, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    old = json.loads(proc.stdout)
    assert old["file"].startswith(str(tmp_path))
    for arm in rung6b.ARMS:
        assert rung6b.FROZEN[arm] == {**old[arm], "memory_capacity": 5}


def test_effective_config_passes_the_pre_run_check():
    rung6b.check_setup()
    for arm in rung6b.ARMS:
        assert rung6b.scientific(rung6b.model_config(arm, 9701)) == rung6b.FROZEN[arm]


def test_pre_run_check_stops_on_a_changed_shared_setting(monkeypatch):
    monkeypatch.setitem(async_config_module.config, "gtft_forgiveness_probability", 0.5)
    with pytest.raises(RuntimeError, match="gtft_forgiveness_probability"):
        rung6b.check_setup()


def test_pre_run_check_stops_on_a_changed_memory_capacity(monkeypatch):
    monkeypatch.setattr(rung6b, "MEMORY_CAPACITY", 6)
    with pytest.raises(RuntimeError, match="memory_capacity"):
        rung6b.check_setup()


def test_pre_run_check_stops_on_a_changed_scenario_setting(monkeypatch):
    monkeypatch.setitem(rung6b.DONATION_SCENARIO["updates"], "selection_temperature", 100.0)
    with pytest.raises(RuntimeError, match="selection_temperature"):
        rung6b.check_setup()


@pytest.mark.parametrize("swap", [BoundedShuffledFailedHelpAsyncModel, FailedHelpAsyncModel])
def test_pre_run_check_stops_on_a_swapped_class(monkeypatch, swap):
    monkeypatch.setitem(rung6b.ARM_CLASS, "test", swap)
    with pytest.raises(RuntimeError, match="model class"):
        rung6b.check_setup()


def test_pre_run_check_stops_on_changed_shared_thresholds(monkeypatch):
    monkeypatch.setattr(rung6b.proof, "FINAL_ALLD_SUCCESS_THRESHOLD", 0.5)
    with pytest.raises(RuntimeError, match="thresholds"):
        rung6b.check_setup()


def test_constants():
    assert rung6b.SEEDS == list(range(700, 800))
    assert (rung6b.N_SITES, rung6b.STEPS, rung6b.MEMORY_CAPACITY) == (2000, 50_000, 5)
    assert (rung6b.COOP_MIN, rung6b.RECIP_MIN, rung6b.ALLD_MAX) == (0.60, 0.50, 0.25)
    assert rung6b.ALLC_DOOR == 0.15 and rung6b.ARMS == ("test", "shuffled", "p0")
    assert (rung6b.TEST_PASS_MIN, rung6b.CONTROL_PASS_MAX) == (80, 20)
    assert {a: rung6b.REGISTERED[a]["model_class"] for a in rung6b.ARMS} == {
        "test": "BoundedMemoryFailedHelpAsyncModel", "shuffled": "BoundedShuffledFailedHelpAsyncModel",
        "p0": "BoundedMemoryFailedHelpAsyncModel"}
    assert all(rung6b.REGISTERED[a]["memory_capacity"] == 5 for a in rung6b.ARMS)


def test_crossing_diagnostics_matches_rung6a():
    for allc, alld in (([0.0, 0.10, 0.16, 0.12, 0.20], [0.30, 0.05, 0.01, 0.08, 0.02]), ([0.15], [0.0])):
        assert rung6b.crossing_diagnostics(allc, alld) == rung6a.crossing_diagnostics(allc, alld)


# --- reduction to rung 6a: with M = N - 1 nothing is removed ------------------------------------------------


@pytest.mark.parametrize("arm", rung6b.ARMS)
def test_full_capacity_reproduces_rung6a_exactly(arm):
    cfg = rung6a.model_config(arm, 9702, steps=600, n_sites=200)
    old = OLD_CLASS[arm](cfg)
    new = NEW_CLASS[arm]({**cfg, "memory_capacity": 199})
    for _ in range(600):
        old.step()
        new.step()
    assert new.history == old.history
    assert np.array_equal(new.strategy, old.strategy)
    assert np.array_equal(new.last_action, old.last_action)
    assert new.rng.bit_generator.state == old.rng.bit_generator.state
    if arm == "shuffled":
        assert new.shuffle_rng.bit_generator.state == old.shuffle_rng.bit_generator.state
        assert (new.default_reads, new.redirected_reads) == (old.default_reads, old.redirected_reads)
    assert (new.failed_gives, new.intended_gives) == (old.failed_gives, old.intended_gives)
    assert new.evictions == 0 and new.new_pairs > 0
    # Every individual's own view equals the shared matrix wherever it remembers the partner.
    for i in range(200):
        for j in new.memory[i]:
            assert new.own_view[i, j] == old.last_action[i, j]
            assert new.partner_view[i, j] == old.last_action[j, i]


def test_runner_rows_at_full_capacity_match_rung6a_rows(monkeypatch):
    monkeypatch.setattr(rung6b, "MEMORY_CAPACITY", 199)
    for arm in rung6b.ARMS:
        new = rung6b.run_arm(arm, 9703, steps=200, n_sites=200)
        old = rung6a.run_arm(arm, 9703, steps=200, n_sites=200)
        for key, value in old.items():
            if key in ("model_class", "config_fingerprint"):
                continue
            if isinstance(value, float) and math.isnan(value):
                assert math.isnan(new[key])
            else:
                assert new[key] == value, key


# --- the memory rule ----------------------------------------------------------------------------------------


def test_capacity_is_never_exceeded_and_the_current_partner_is_kept():
    m = small_model("p0", n=40, capacity=3, seed=9704)
    play = m._play_pair_games
    checked = []

    def play_and_check():  # after the games, before the step's replacement (which may clear one individual)
        result = play()
        assert max(len(x) for x in m.memory) <= 3
        assert np.array_equal(m.remembered.sum(axis=1), m.memory_sizes())
        for i, j in m.current_pairs:
            assert m.remembered[i, j] and m.remembered[j, i]
        checked.append(1)
        return result

    m._play_pair_games = play_and_check
    for _ in range(60):
        m.step()
        assert max(len(x) for x in m.memory) <= 3
    assert len(checked) == 60 and m.evictions > 0


def test_the_least_recently_met_partner_is_removed():
    m = small_model(n=8, capacity=2)
    for step, pairs in enumerate(([(0, 1)], [(0, 2)], [(0, 3)])):
        m.step_index = step
        m._update_memory([], pairs)
    assert sorted(m.memory[0]) == [2, 3]  # 1 was met longest ago
    assert not m.remembered[0, 1] and m.remembered[1, 0]  # 1 still remembers 0
    assert m.evictions == 1


def test_removal_is_least_recently_met_not_first_in():
    m = small_model(n=8, capacity=2)
    for step, partner in enumerate((1, 2, 1, 3)):  # 1 is met again (newly formed pair) after 2
        m.step_index = step
        m._update_memory([], [(0, partner)])
    assert sorted(m.memory[0]) == [1, 3]  # 2 is removed; first-in-first-out would remove 1


def test_a_kept_partner_is_refreshed_and_not_removed():
    m = small_model(n=8, capacity=2)
    m.step_index = 0
    m._update_memory([], [(0, 1)])
    m.step_index = 1
    m._update_memory([], [(0, 2)])
    m.step_index = 2
    m._update_memory([(0, 2)], [])  # kept: refreshed
    m.step_index = 3
    m._update_memory([], [(0, 3)])  # removes 1, not 2
    assert sorted(m.memory[0]) == [2, 3]


def test_forgetting_is_one_sided_and_records_restart_from_the_default():
    m = small_model(n=8, capacity=2)
    m.strategy[:] = STRATEGY_IDS["TFT"]
    m.failure_probability = 0.0
    m.step_index = 0
    m._update_memory([], [(0, 1)])
    m._write_views([(1, 0, DEFECT), (0, 1, DEFECT)])
    assert m._choose_action(0, 1, m.last_action, m.last_payoff) == DEFECT
    for step, partner in ((1, 2), (2, 3)):
        m.step_index = step
        m._update_memory([], [(0, partner)])
    assert not m.remembered[0, 1]
    assert m._choose_action(0, 1, m.last_action, m.last_payoff) == COOPERATE  # 0 forgot 1: default
    assert m._choose_action(1, 0, m.last_action, m.last_payoff) == DEFECT  # 1 still holds 0's D
    m.step_index = 3
    m._update_memory([], [(0, 1)])  # re-meeting: counted as "one remembered"
    assert m.remeet_one == 1 and (m.own_view[0, 1], m.partner_view[0, 1]) == (COOPERATE, COOPERATE)
    assert (m.own_view[1, 0], m.partner_view[1, 0]) == (DEFECT, DEFECT)
    m._write_views([(0, 1, COOPERATE)])  # an act after the re-meeting updates both records
    assert m.own_view[0, 1] == COOPERATE and m.partner_view[1, 0] == COOPERATE
    assert m._choose_action(1, 0, m.last_action, m.last_payoff) == COOPERATE


def test_wsls_reads_both_acts_from_the_actors_own_view():
    m = small_model(n=8, capacity=2)
    m.strategy[:] = STRATEGY_IDS["WSLS"]
    m.failure_probability = 0.0
    m.step_index = 0
    m._update_memory([], [(0, 1)])
    m._write_views([(0, 1, COOPERATE), (1, 0, DEFECT)])  # 0 gave, 1 refused: cycle value -c < aspiration
    m.last_action[:] = COOPERATE  # the shared matrix is not read
    assert m._choose_action(0, 1, m.last_action, m.last_payoff) == DEFECT  # switch
    m._write_views([(0, 1, COOPERATE), (1, 0, COOPERATE)])
    assert m._choose_action(0, 1, m.last_action, m.last_payoff) == COOPERATE  # b - c = 1 >= aspiration: stay


def test_remeeting_counts_on_a_scripted_sequence():
    m = small_model(n=8, capacity=2)
    script = [
        ([], [(0, 1), (2, 3), (4, 5)]),  # all new, neither remembered
        ([], [(0, 1), (2, 4), (3, 5)]),  # (0, 1): immediate re-pairing, both remembered
        ([(0, 1)], [(2, 6), (3, 7)]),  # neither
        ([], [(0, 2)]),  # 0 and 2 never met: neither
        ([], [(0, 3)]),  # neither; 0 now forgets 1 (last met at step 2)
        ([], [(0, 1)]),  # 0 forgot 1, 1 still remembers 0: one
    ]
    for step, (kept, new) in enumerate(script):
        m.step_index = step
        m._update_memory(kept, new)
    assert m.new_pairs == 3 + 3 + 2 + 1 + 1 + 1
    assert (m.remeet_both, m.remeet_one) == (1, 1)
    assert m.remeet_neither == m.new_pairs - 2
    assert m.immediate_repairs == 1


def test_replacement_clears_the_new_individuals_memory_and_every_record_of_it():
    m = small_model(n=8, capacity=3)
    m.step_index = 0
    m._update_memory([], [(0, 1), (2, 3)])
    m.step_index = 1
    m._update_memory([], [(0, 2), (1, 3)])
    m._write_views([(2, 0, DEFECT)])
    m._reset_death_site_memory(0)
    assert m.memory[0] == [] and 0 not in m.memory[1] and 0 not in m.memory[2]
    assert not m.remembered[:, 0].any() and not m.remembered[0].any()
    assert m.own_view[2, 0] == COOPERATE and m.partner_view[0, 2] == COOPERATE
    assert m.replacement_deletions == 2 + 2  # 1 and 2 held a record of 0; 0 held two


class _ScriptedRng:
    """Parent 0, death 0, a scripted mutation draw, offset 1."""

    def __init__(self, mutation_draw):
        self.mutation_draw = mutation_draw

    def choice(self, n, p=None):
        return 0

    def integers(self, low, high=None):
        return 0 if low == 0 else 1

    def random(self):
        return self.mutation_draw


def test_an_unmutated_offspring_on_its_parents_site_keeps_the_memory():
    m = small_model(n=8, capacity=3)
    m.step_index = 0
    m._update_memory([], [(0, 1)])
    m.rng = _ScriptedRng(0.99)
    m._apply_moran_replacement(np.ones(8))
    assert m.memory[0] == [1] and m.remembered[1, 0]


def test_a_mutant_on_its_parents_site_starts_with_an_empty_memory():
    m = small_model(n=8, capacity=3)
    m.step_index = 0
    m._update_memory([], [(0, 1)])
    m.rng = _ScriptedRng(0.0)
    m._apply_moran_replacement(np.ones(8))
    assert m.memory[0] == [] and not m.remembered[1, 0]


# --- the control --------------------------------------------------------------------------------------------


def test_control_redirects_only_to_other_remembered_partners_in_ascending_order():
    m = small_model("shuffled", n=10, capacity=4)
    for step, partner in enumerate((7, 2, 5)):
        m.step_index = step
        m._update_memory([], [(0, partner)])
    seen = set()
    for _ in range(200):
        seen.add(m._record_source(0, 5))
    assert seen == {2, 7}
    state = m.shuffle_rng.bit_generator.state
    pick = m._record_source(0, 5)
    m.shuffle_rng.bit_generator.state = state
    assert pick == [2, 7][int(m.shuffle_rng.integers(0, 2))]


def test_control_takes_the_default_with_no_other_remembered_partner():
    m = small_model("shuffled", n=10, capacity=4)
    m.step_index = 0
    m._update_memory([], [(0, 1)])
    assert m._record_source(0, 1) == NO_RECORD
    m.strategy[:] = STRATEGY_IDS["TFT"]
    m.failure_probability = 0.0
    m._write_views([(1, 0, DEFECT)])
    before = m.default_reads
    assert m._choose_action(0, 1, m.last_action, m.last_payoff) == COOPERATE
    assert m.default_reads == before + 1


def test_control_reads_the_actors_own_record_of_the_redirect_source():
    m = small_model("shuffled", n=10, capacity=4)
    m.strategy[:] = STRATEGY_IDS["TFT"]
    m.failure_probability = 0.0
    m.step_index = 0
    m._update_memory([], [(0, 3)])
    m._write_views([(3, 0, DEFECT)])
    m.step_index = 1
    m._update_memory([], [(0, 4)])
    assert m._choose_action(0, 4, m.last_action, m.last_payoff) == DEFECT  # read 0's record of 3


@pytest.mark.parametrize("capacity", [1, 0, 5.0, 10])
def test_invalid_capacities_are_refused(capacity):
    cfg = {**rung6b.model_config("shuffled", 9705, steps=10, n_sites=10), "memory_capacity": capacity}
    with pytest.raises(ValueError):
        BoundedShuffledFailedHelpAsyncModel(cfg)
    with pytest.raises(ValueError):
        BoundedMemoryFailedHelpAsyncModel(cfg)


# --- the runner -----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("arm", rung6b.ARMS)
def test_short_run_at_n2000_is_deterministic_and_valid(arm):
    a = rung6b.run_arm(arm, 9706, steps=30)
    assert a == rung6b.run_arm(arm, 9706, steps=30)
    assert a["n_sites"] == 2000 and a["memory_capacity"] == 5 and a["history_length"] == 30
    assert a["model_class"] == rung6b.REGISTERED_CLASS[arm]
    rung6b.validate_memory(a, arm, 30)
    assert a["max_memory_end"] <= 5 and a["new_pairs"] > 0


def _instrumented(name, calls):
    entry = {"mean_cooperation_rate": 0.8, "reciprocal_strategy_frequency": 0.9, "ALLD_frequency": 0.05,
             "ALLC_frequency": 0.05, "TFT_frequency": 0.1, "GTFT_frequency": 0.7, "WSLS_frequency": 0.1}

    def __init__(self, cfg):
        self.cfg, self.history, self.steps = cfg, [], 0
        self.n_sites = cfg["n_sites"]
        self.strategy = np.full(cfg["n_sites"], STRATEGY_IDS["GTFT"])
        self.failed_gives, self.intended_gives = 5, 100
        self.redirected_reads, self.default_reads = 99, 1
        self.new_pairs, self.remeet_both, self.remeet_one, self.remeet_neither = 10, 1, 1, 8
        self.immediate_repairs, self.evictions, self.replacement_deletions = 1, 7, 3

    def step(self):
        self.steps += 1
        self.history.append(entry)
        if self.steps == int(self.cfg["simulation_steps"]):
            calls.append((name, self.cfg["random_seed"], self.cfg["n_sites"], self.steps,
                          self.cfg["memory_capacity"]))

    def memory_sizes(self):
        return np.full(self.n_sites, 5)

    return type(name, (), {"__init__": __init__, "step": step, "memory_sizes": memory_sizes})


def test_production_path_dispatches_n_steps_capacity_and_metadata(monkeypatch, tmp_path):
    calls, checks = [], []
    stubs = {arm: _instrumented(rung6b.REGISTERED_CLASS[arm], calls) for arm in rung6b.ARMS}
    monkeypatch.setattr(rung6b, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung6b, "check_setup", lambda: checks.append(len(calls)))
    met, counts, rows = rung6b.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert checks == [0]
    assert met is False and counts == {"test": 100, "shuffled": 100, "p0": 100}
    assert len(calls) == 300 and {c[2:] for c in calls} == {(2000, 50_000, 5)}
    assert sorted((c[0], c[1]) for c in calls) == sorted(
        (rung6b.REGISTERED_CLASS[a], s) for a in rung6b.ARMS for s in rung6b.SEEDS)
    for r in rows:
        assert r["config_fingerprint"] == rung6b.REGISTERED[r["arm"]]["config_fingerprint"]
        assert r["remeet_both_share"] == 0.1 and r["evictions_per_individual_step"] == 7 / (2000 * 50_000)
    assert len((tmp_path / "rung6b_partial.jsonl").read_text().splitlines()) == 300
    csv_lines = (tmp_path / "rung6b_replicates.csv").read_text().splitlines()
    assert len(csv_lines) == 301 and csv_lines[1].startswith("abc123,test,700")


def test_an_invalid_set_writes_no_csv(monkeypatch, tmp_path):
    calls = []
    stubs = {arm: _instrumented(rung6b.REGISTERED_CLASS[arm], calls) for arm in rung6b.ARMS}
    monkeypatch.setattr(rung6b, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung6b, "check_setup", lambda: None)
    monkeypatch.setattr(rung6b, "registered_tasks", lambda: [("test", 700)])
    with pytest.raises(RuntimeError, match="missing"):
        rung6b.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert not (tmp_path / "rung6b_replicates.csv").exists()


def _rows(test_ok, shuffled_ok):
    rows = []
    for arm, ok in (("test", test_ok), ("shuffled", shuffled_ok), ("p0", 100)):
        for k, seed in enumerate(rung6b.SEEDS):
            good = k < ok
            door = k % 7 == 0
            rows.append({
                "arm": arm, "seed": seed, **rung6b.REGISTERED[arm], "history_length": rung6b.STEPS,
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
            })
    return rows


def test_verdict_boundaries():
    assert rung6b.verdict(_rows(80, 20)) == (True, {"test": 80, "shuffled": 20, "p0": 100})
    assert rung6b.verdict(_rows(79, 20))[0] is False
    assert rung6b.verdict(_rows(80, 21))[0] is False


@pytest.mark.parametrize("mutate", [
    lambda r: r[3].update(memory_capacity=6),
    lambda r: r[3].update(memory_capacity=5.0),
    lambda r: r[3].update(model_class="FailedHelpAsyncModel"),
    lambda r: r[3].update(config_fingerprint=rung6a.REGISTERED["test"]["config_fingerprint"]),
    lambda r: r[3].update(n_sites=200),
    lambda r: r[3].update(history_length=49_999),
    lambda r: r[3].update(remeet_neither=992),
    lambda r: r[3].update(remeet_both=-1, remeet_neither=996),
    lambda r: r[3].update(new_pairs=0, remeet_both=0, remeet_one=0, remeet_neither=0),
    lambda r: r[3].update(immediate_repairs=1001),
    lambda r: r[3].update(evictions=9000.0),
    lambda r: r[3].update(remeet_both_share=0.5),
    lambda r: r[3].update(immediate_repairs_share=""),
    lambda r: r[3].update(evictions_per_individual_step=math.nan),
    lambda r: r[3].update(replacement_deletions_per_individual_step=-1.0),
    lambda r: r[3].update(evictions_per_individual_step=999.0),
    lambda r: r[3].update(replacement_deletions_per_individual_step=4e-6),
    lambda r: r[3].update(realized_failure_rate=-1.0),
    lambda r: r[3].update(realized_failure_rate=math.nan),
    lambda r: r[150].update(default_read_fraction=math.nan),
    lambda r: r[150].update(default_read_fraction=""),
    lambda r: r[3].update(default_read_fraction=0.0),
    lambda r: r[3].update(max_memory_end=6),
    lambda r: r[3].update(mean_memory_end=5.5),
    lambda r: r[3].update(final_GTFT_frequency=0.5),
    lambda r: r[0].update(max_ALLD_after_door=0.01),
    lambda r: r[7].update(final_threshold_success=0),
    lambda r: r.pop(),
])
def test_invalid_rows_give_no_verdict(mutate):
    rows = _rows(80, 20)
    mutate(rows)
    with pytest.raises(RuntimeError):
        rung6b.verdict(rows)
