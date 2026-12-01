"""Tests for rung 6a (larger population). All simulations use unregistered seeds (not 600-699)."""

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
    STRATEGY_IDS,
)

from ...rung5_mutation import run as rung5
from .. import run as rung6a

REPO = Path(__file__).resolve().parents[6]
RUNG5_RUN_COMMIT = "2da56e1"


# --- frozen configuration ----------------------------------------------------------------------------------


def test_frozen_config_equals_rung5_at_its_run_commit_except_n_and_steps(tmp_path):
    archive = subprocess.run(
        ["git", "archive", RUNG5_RUN_COMMIT, "ecological_models/__init__.py", "ecological_models/nowak_mechanisms",
         "moran_models/__init__.py", "moran_models/nowak_mechanisms/__init__.py",
         "moran_models/nowak_mechanisms/direct_reciprocity", "moran_models/interaction_kernel"],
        cwd=REPO, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(archive)).extractall(tmp_path, filter="data")
    code = (f"import json, sys\nsys.path.insert(0, {str(tmp_path)!r})\n"
            "from ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung5_mutation import run as r\n"
            "print(json.dumps({'file': r.__file__, **{a: r.model_config(a, 0) for a in r.ARMS}}))\n")
    proc = subprocess.run([sys.executable, "-I", "-c", code], cwd=tmp_path, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    old = json.loads(proc.stdout)
    assert old["file"].startswith(str(tmp_path))  # the archived rung-5 runner was imported, not this checkout
    for arm in rung6a.ARMS:
        old_sci = rung6a.scientific(old[arm])
        assert set(old_sci) == set(rung6a.FROZEN[arm])
        diff = {k for k in old_sci if old_sci[k] != rung6a.FROZEN[arm][k]}
        assert diff == {"n_sites", "simulation_steps"}
        assert (old_sci["n_sites"], old_sci["simulation_steps"]) == (200, 5000)
        assert (rung6a.FROZEN[arm]["n_sites"], rung6a.FROZEN[arm]["simulation_steps"]) == (2000, 50_000)


def test_effective_config_passes_the_pre_run_check():
    rung6a.check_setup()
    for arm in rung6a.ARMS:
        assert rung6a.scientific(rung6a.model_config(arm, 9601)) == rung6a.FROZEN[arm]


def test_pre_run_check_stops_on_a_changed_shared_setting(monkeypatch):
    monkeypatch.setitem(async_config_module.config, "gtft_forgiveness_probability", 0.5)
    with pytest.raises(RuntimeError, match="gtft_forgiveness_probability"):
        rung6a.check_setup()


def test_pre_run_check_stops_on_a_changed_scenario_setting(monkeypatch):
    monkeypatch.setitem(rung6a.DONATION_SCENARIO["updates"], "selection_temperature", 100.0)
    with pytest.raises(RuntimeError, match="selection_temperature"):
        rung6a.check_setup()


def test_pre_run_check_stops_on_a_swapped_class(monkeypatch):
    monkeypatch.setitem(rung6a.ARM_CLASS, "test", rung6a.ShuffledFailedHelpAsyncModel)
    with pytest.raises(RuntimeError, match="model class"):
        rung6a.check_setup()


def test_pre_run_check_stops_on_changed_shared_thresholds(monkeypatch):
    monkeypatch.setattr(rung6a.proof, "FINAL_COOPERATION_SUCCESS_THRESHOLD", 0.30)
    with pytest.raises(RuntimeError, match="thresholds"):
        rung6a.check_setup()


def test_endpoint_boundaries_are_the_registered_literals():
    assert (rung6a.COOP_MIN, rung6a.RECIP_MIN, rung6a.ALLD_MAX) == (0.60, 0.50, 0.25)
    assert rung6a.meets_endpoints(0.60, 0.50, 0.25)
    assert not rung6a.meets_endpoints(0.5999, 0.50, 0.25)
    assert not rung6a.meets_endpoints(0.60, 0.4999, 0.25)
    assert not rung6a.meets_endpoints(0.60, 0.50, 0.2501)


def test_crossing_diagnostics_matches_rung5():
    for allc, alld in (([0.0, 0.10, 0.16, 0.12, 0.20], [0.30, 0.05, 0.01, 0.08, 0.02]),
                       ([0.0, 0.149], [0.1, 0.2]), ([0.15], [0.0]), ([0.0, 0.0, 0.2], [0.5, 0.1, 0.05])):
        assert rung6a.crossing_diagnostics(allc, alld) == rung5.crossing_diagnostics(allc, alld)
    with pytest.raises(ValueError):
        rung6a.crossing_diagnostics([0.1], [])


def test_constants():
    assert rung6a.SEEDS == list(range(600, 700))
    assert (rung6a.N_SITES, rung6a.STEPS) == (2000, 50_000) and rung6a.STEPS == 25 * rung6a.N_SITES
    assert rung6a.ALLC_DOOR == rung5.ALLC_DOOR == 0.15
    assert rung6a.ARMS == ("test", "shuffled", "p0")
    assert (rung6a.TEST_PASS_MIN, rung6a.CONTROL_PASS_MAX) == (80, 20)
    assert len({rung6a.REGISTERED[a]["config_fingerprint"] for a in rung6a.ARMS}) == 2  # p0 differs
    assert {a: rung6a.REGISTERED[a]["model_class"] for a in rung6a.ARMS} == {
        "test": "FailedHelpAsyncModel", "shuffled": "ShuffledFailedHelpAsyncModel", "p0": "FailedHelpAsyncModel"}


# --- reduction to rung 5 -----------------------------------------------------------------------------------


@pytest.mark.parametrize("arm", rung6a.ARMS)
def test_at_n200_the_runner_reproduces_rung5_rows(arm):
    new = rung6a.run_arm(arm, 9602, steps=300, n_sites=200)
    old = rung5.run_arm(arm, 9602, steps=300)
    for key, value in old.items():
        if isinstance(value, float) and math.isnan(value):
            assert math.isnan(new[key])
        else:
            assert new[key] == value, key


@pytest.mark.parametrize("arm", rung6a.ARMS)
def test_short_run_at_n2000_is_deterministic_and_consistent(arm):
    a = rung6a.run_arm(arm, 9603, steps=40)
    assert a == rung6a.run_arm(arm, 9603, steps=40)
    assert a["n_sites"] == 2000 and type(a["n_sites"]) is int and a["history_length"] == 40
    assert a["model_class"] == rung6a.ARM_CLASS[arm].__name__
    total = a["final_ALLC_frequency"] + a["final_ALLD_frequency"] + a["final_reciprocal_strategy_frequency"]
    assert math.isclose(total, 1.0, abs_tol=1e-12)


# --- production path with an instrumented stand-in ---------------------------------------------------------


def _instrumented(name, calls):
    entry = {"mean_cooperation_rate": 0.8, "reciprocal_strategy_frequency": 0.9, "ALLD_frequency": 0.05,
             "ALLC_frequency": 0.05, "TFT_frequency": 0.1, "GTFT_frequency": 0.7, "WSLS_frequency": 0.1}

    def __init__(self, cfg):
        self.cfg, self.history, self.steps = cfg, [], 0
        self.strategy = np.full(cfg["n_sites"], STRATEGY_IDS["GTFT"])
        self.failed_gives, self.intended_gives = 5, 100
        self.redirected_reads, self.default_reads = 99, 1

    def step(self):
        self.steps += 1
        self.history.append(entry)
        if self.steps == int(self.cfg["simulation_steps"]):
            calls.append((name, self.cfg["random_seed"], self.cfg["n_sites"], self.steps))

    return type(name, (), {"__init__": __init__, "step": step})


def test_production_path_dispatches_n_steps_and_metadata(monkeypatch, tmp_path):
    calls, checks = [], []
    stubs = {arm: _instrumented(rung6a.REGISTERED_CLASS[arm], calls) for arm in rung6a.ARMS}
    monkeypatch.setattr(rung6a, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung6a, "check_setup", lambda: checks.append(len(calls)))  # the real one rejects stubs
    met, counts, rows = rung6a.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert checks == [0]  # the pre-run check came before any simulation
    assert met is False and counts == {"test": 100, "shuffled": 100, "p0": 100}  # the stub control "meets" too
    assert len(calls) == 300 and {c[2:] for c in calls} == {(2000, 50_000)}
    assert sorted((c[0], c[1]) for c in calls) == sorted(
        (rung6a.REGISTERED_CLASS[a], s) for a in rung6a.ARMS for s in rung6a.SEEDS)
    for r in rows:
        assert type(r["n_sites"]) is int and type(r["simulation_steps"]) is int and type(r["seed"]) is int
        assert r["config_fingerprint"] == rung6a.REGISTERED[r["arm"]]["config_fingerprint"]
    partial = (tmp_path / "rung6a_partial.jsonl").read_text().splitlines()
    assert len(partial) == 300 and json.loads(partial[0])["commit"] == "abc123"
    csv_lines = (tmp_path / "rung6a_replicates.csv").read_text().splitlines()
    assert len(csv_lines) == 301 and csv_lines[0].startswith("commit,arm,seed")
    assert csv_lines[1].startswith("abc123,test,600") and not (tmp_path / "rung6a_replicates.csv.tmp").exists()


def test_an_invalid_set_writes_no_csv(monkeypatch, tmp_path):
    calls = []
    stubs = {arm: _instrumented(rung6a.REGISTERED_CLASS[arm], calls) for arm in rung6a.ARMS}
    monkeypatch.setattr(rung6a, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung6a, "check_setup", lambda: None)
    monkeypatch.setattr(rung6a, "registered_tasks", lambda: [("test", 600)])  # incomplete
    with pytest.raises(RuntimeError, match="missing"):
        rung6a.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert not (tmp_path / "rung6a_replicates.csv").exists()
    assert len((tmp_path / "rung6a_partial.jsonl").read_text().splitlines()) == 1


# --- validation ----------------------------------------------------------------------------------------------


def _rows(test_ok, shuffled_ok):
    rows = []
    for arm, ok in (("test", test_ok), ("shuffled", shuffled_ok), ("p0", 100)):
        for k, seed in enumerate(rung6a.SEEDS):
            good = k < ok
            door = k % 7 == 0
            rows.append({
                "arm": arm, "seed": seed, **rung6a.REGISTERED[arm], "history_length": rung6a.STEPS,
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
            })
    return rows


def test_verdict_boundaries():
    assert rung6a.verdict(_rows(80, 20)) == (True, {"test": 80, "shuffled": 20, "p0": 100})
    assert rung6a.verdict(_rows(79, 20))[0] is False
    assert rung6a.verdict(_rows(80, 21))[0] is False


@pytest.mark.parametrize("mutate", [
    lambda r: r[3].update(n_sites=200),
    lambda r: r[3].update(n_sites=2000.0),
    lambda r: r[3].update(simulation_steps=5000, history_length=5000),
    lambda r: r[3].update(simulation_steps=50_000.0),
    lambda r: r[3].update(history_length=49_999),
    lambda r: r[3].update(model_class="ShuffledFailedHelpAsyncModel"),  # a test row run with the control class
    lambda r: r[3].update(config_fingerprint=rung6a.fingerprint({**rung6a.FROZEN["test"],
                                                                 "selection_temperature": 100.0})),
    lambda r: r[3].update(config_fingerprint=rung6a.REGISTERED["p0"]["config_fingerprint"]),
    lambda r: r[3].update(mutation_rate=0.0),
    lambda r: r[3].update(failed_help_probability=0.0),
    lambda r: r[250].update(partner_persistence_probability=0.9),
    lambda r: r[3].update(final_ALLC_frequency=0.1),
    lambda r: r[3].update(final_GTFT_frequency=0.5),
    lambda r: r[3].update(max_ALLC_frequency=0.01),
    lambda r: r[3].update(max_ALLD_frequency=0.0),
    lambda r: r[3].update(max_ALLC_frequency=math.nan),
    lambda r: r[1].update(allc_reached_door=1),
    lambda r: r[0].update(allc_reached_door=0),
    lambda r: r[0].update(first_door_step=""),
    lambda r: r[0].update(first_door_step=50_001),
    lambda r: r[0].update(max_ALLD_after_door=0.95),
    lambda r: r[0].update(max_ALLD_after_door=0.01),
    lambda r: r[1].update(first_door_step=10),
    lambda r: r[150].update(final_ALLD_frequency=math.nan),
    lambda r: r[7].update(final_threshold_success=0),
    lambda r: r[7].update(final_threshold_success=True),
    lambda r: r[7].update(seed=600.0),
    lambda r: r.pop(),
    lambda r: r.append(dict(r[0])),
])
def test_invalid_rows_give_no_verdict(mutate):
    rows = _rows(80, 20)
    mutate(rows)
    with pytest.raises(RuntimeError):
        rung6a.verdict(rows)
