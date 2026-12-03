#!/usr/bin/env python3
"""Rung 8a of the direct-reciprocity ladder: food from the environment on top of rung 7b.

Pre-registration: ../README.md, section "Rung 8a" (agreed 2026-12-02). Rung 7b's configuration (N = 2,000,
50,000 steps, b = 1.5, c = 0.5, e = 0.05, mu = 0.01, M = 5, y = 1, delta = 0.01, kappa = 100) plus
`food_per_step` = 2000 and `food_distribution` = "random", seeds 1000-1099, four arms:

- test:          `FoodBirthCostStoreFailedHelpAsyncModel` (model.py);
- shuffled:      `FoodBirthCostStoreShuffledFailedHelpAsyncModel` (model.py);
- p0:            the test arm with partner_persistence_probability = 0 (reported, no bar);
- unconditional: the test arm starting from 100% ALLC (reported, no bar).

The full scientific configuration of each arm is frozen below (`FROZEN`): rung 7b's literal (at its run commit
5322274) plus the two keys. The run stops before simulating if any arm's effective configuration or class differs,
and every row records its class and a configuration fingerprint, checked in validation.

Met if the test arm meets all three endpoints in >= 80/100 runs and the shuffled control in <= 20/100.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8a_food.run
"""

from __future__ import annotations

import json
import math
import subprocess
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_IDS,
    STRATEGY_NAMES,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.utils import proof_stability_vs_invasion as proof
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.utils.proof_stability_vs_invasion import (
    _time_average,
)

from ..rung6b_bounded_memory import run as rung6b
from ..rung7a_energy_store import run as rung7a
from ..rung7b_birth_cost import run as rung7b
from .model import FoodBirthCostStoreFailedHelpAsyncModel, FoodBirthCostStoreShuffledFailedHelpAsyncModel

N_SITES = 2000
STEPS = 50_000
MUTATION_RATE = 0.01
MEMORY_CAPACITY = 5
FAILED_HELP_PROBABILITY = 0.05
BASELINE_INCOME = 1.0
STORE_LEAK = 0.01
BIRTH_COST = 100.0
FOOD_PER_STEP = 2000
FOOD_DISTRIBUTION = "random"
ALLC_DOOR = 0.15
COOP_MIN, RECIP_MIN, ALLD_MAX = 0.60, 0.50, 0.25
SEEDS = list(range(1000, 1100))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("test", "shuffled", "p0", "unconditional")
ENDPOINT_FIELDS = rung6b.ENDPOINT_FIELDS
SHARE_FIELDS = rung6b.SHARE_FIELDS
UNCONDITIONAL_START = {"ALLC": 1.0, "ALLD": 0.0, "GTFT": 0.0, "TFT": 0.0, "WSLS": 0.0}

ARM_CLASS = {"test": FoodBirthCostStoreFailedHelpAsyncModel, "shuffled": FoodBirthCostStoreShuffledFailedHelpAsyncModel,
             "p0": FoodBirthCostStoreFailedHelpAsyncModel, "unconditional": FoodBirthCostStoreFailedHelpAsyncModel}
REGISTERED_CLASS = {"test": "FoodBirthCostStoreFailedHelpAsyncModel",
                    "shuffled": "FoodBirthCostStoreShuffledFailedHelpAsyncModel",
                    "p0": "FoodBirthCostStoreFailedHelpAsyncModel",
                    "unconditional": "FoodBirthCostStoreFailedHelpAsyncModel"}

# Rung 7b's frozen literal at 5322274 (its run commit's code), plus the two food keys.
_FROZEN_TEST: dict[str, Any] = {
    "action_error_probability": 0.0,
    "base_fitness": 1.0,
    "baseline_income": BASELINE_INCOME,
    "birth_cost": BIRTH_COST,
    "failed_help_probability": 0.05,
    "food_distribution": FOOD_DISTRIBUTION,
    "food_per_step": FOOD_PER_STEP,
    "foothold_strategy_frequencies": {"GTFT": 0.33, "TFT": 0.34, "WSLS": 0.33},
    "gtft_forgiveness_probability": 0.25,
    "initial_lineage_count": 18,
    "initial_strategy_frequencies": {"ALLC": 0.0, "ALLD": 0.05, "GTFT": 0.36, "TFT": 0.32, "WSLS": 0.27},
    "initial_strategy_layout": "random",
    "memory_capacity": MEMORY_CAPACITY,
    "memory_enabled": True,
    "mutation_rate": 0.01,
    "n_sites": N_SITES,
    "normalize_payoff_by_interactions": False,
    "partner_persistence_probability": 0.9,
    "punishment_payoff": 0.0,
    "reset_memory_on_replacement": True,
    "reward_payoff": 1.0,
    "rounds_per_pair_per_step": 3,
    "selection_temperature": 1.0,
    "simulation_steps": STEPS,
    "small_reciprocal_foothold_frequency": 0.05,
    "store_leak": STORE_LEAK,
    "sucker_payoff": -0.5,
    "temptation_payoff": 1.5,
    "wsls_aspiration_payoff": 1.0,
}
FROZEN = {
    "test": _FROZEN_TEST,
    "shuffled": _FROZEN_TEST,
    "p0": {**_FROZEN_TEST, "partner_persistence_probability": 0.0},
    "unconditional": {**_FROZEN_TEST, "initial_strategy_frequencies": UNCONDITIONAL_START},
}

scientific = rung6b.scientific
fingerprint = rung6b.fingerprint
meets_endpoints = rung6b.meets_endpoints
crossing_diagnostics = rung6b.crossing_diagnostics
memory_diagnostics = rung6b.memory_diagnostics
store_diagnostics = rung7a.store_diagnostics
birth_diagnostics = rung7b.birth_diagnostics
_unit = rung6b._unit
_finite = rung7b._finite

REGISTERED = {
    arm: {
        "mutation_rate": MUTATION_RATE,
        "failed_help_probability": FAILED_HELP_PROBABILITY,
        "partner_persistence_probability": FROZEN[arm]["partner_persistence_probability"],
        "simulation_steps": STEPS,
        "n_sites": N_SITES,
        "memory_capacity": MEMORY_CAPACITY,
        "baseline_income": BASELINE_INCOME,
        "store_leak": STORE_LEAK,
        "birth_cost": BIRTH_COST,
        "food_per_step": FOOD_PER_STEP,
        "food_distribution": FOOD_DISTRIBUTION,
        "model_class": REGISTERED_CLASS[arm],
        "config_fingerprint": fingerprint(FROZEN[arm]),
    }
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    """Built along rung 7b's path, plus the food keys. At a reduced N the food total is N x y, so that the model
    accepts it (the registered run uses N = 2,000 and F = 2,000)."""
    cfg = rung7b.model_config(arm, seed, steps, n_sites)
    cfg["food_per_step"] = FOOD_PER_STEP if n_sites == N_SITES else int(round(n_sites * BASELINE_INCOME))
    cfg["food_distribution"] = FOOD_DISTRIBUTION
    return cfg


def check_setup() -> None:
    """Stop before any simulation if an arm's class, effective configuration, the adjustment age or the endpoints
    differ from the registration."""
    registered_objects = {"FoodBirthCostStoreFailedHelpAsyncModel": FoodBirthCostStoreFailedHelpAsyncModel,
                          "FoodBirthCostStoreShuffledFailedHelpAsyncModel": FoodBirthCostStoreShuffledFailedHelpAsyncModel}
    for arm in ARMS:
        if ARM_CLASS[arm] is not registered_objects[REGISTERED_CLASS[arm]]:
            raise RuntimeError(f"{arm}: model class {ARM_CLASS[arm].__name__} is not the registered "
                               f"{REGISTERED_CLASS[arm]}: no run")
    shared = (proof.FINAL_COOPERATION_SUCCESS_THRESHOLD, proof.FINAL_RECIPROCAL_SUCCESS_THRESHOLD,
              proof.FINAL_ALLD_SUCCESS_THRESHOLD)
    if shared != (COOP_MIN, RECIP_MIN, ALLD_MAX) or (rung6b.COOP_MIN, rung6b.RECIP_MIN, rung6b.ALLD_MAX) != shared:
        raise RuntimeError(f"shared endpoint thresholds {shared} differ from the registered ones: no run")
    for arm in ARMS:
        effective = scientific(model_config(arm, SEEDS[0]))
        if effective != FROZEN[arm]:
            diff = sorted(k for k in effective.keys() | FROZEN[arm].keys() if effective.get(k) != FROZEN[arm].get(k))
            raise RuntimeError(f"{arm}: effective configuration differs from the frozen one in {diff}: no run")
        model = ARM_CLASS[arm](model_config(arm, SEEDS[0], steps=1, n_sites=10))
        if model.young_age != rung7a.YOUNG_AGE:
            raise RuntimeError(f"{arm}: adjustment age {model.young_age} is not the registered {rung7a.YOUNG_AGE}")


def food_diagnostics(model, steps: int) -> dict[str, Any]:
    """Food units and units per individual-step per strategy (strategies during the step), sum of food_i^2 over all
    N x steps allocations, and the pooled variance sum food^2 / (N x steps) - (F / N)^2."""
    out: dict[str, Any] = {}
    for sid, name in enumerate(STRATEGY_NAMES):
        units, steps_k = int(model.food_by_strategy[sid]), int(model.individual_steps[sid])
        out[f"food_units_{name}"] = units
        out[f"food_per_individual_step_{name}"] = units / steps_k if steps_k else ""
    out["food_squared_sum"] = int(model.food_squared_sum)
    out["food_variance"] = food_variance(int(model.food_squared_sum), model.n_sites, steps, model.food_per_step)
    return out


def food_variance(squared_sum: int, n: int, steps: int, food: int) -> float:
    return squared_sum / (n * steps) - (food / n) ** 2


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    cfg = model_config(arm, seed, steps, n_sites)
    cls = ARM_CLASS[arm]
    model = cls(cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()

    final = model.history[-1]  # recorded before the last replacement, as in rungs 0-7b
    coop = float(final["mean_cooperation_rate"])
    recip = float(final["reciprocal_strategy_frequency"])
    alld = float(final["ALLD_frequency"])
    strategy = np.asarray(model.strategy)
    allc_series = [float(h["ALLC_frequency"]) for h in model.history]
    allc_series.append(float(np.mean(strategy == STRATEGY_IDS["ALLC"])))
    alld_series = [float(h["ALLD_frequency"]) for h in model.history]
    alld_series.append(float(np.mean(strategy == STRATEGY_IDS["ALLD"])))

    row = {
        "arm": arm,
        "seed": seed,
        "mutation_rate": float(cfg["mutation_rate"]),
        "failed_help_probability": float(cfg["failed_help_probability"]),
        "partner_persistence_probability": float(cfg["partner_persistence_probability"]),
        "simulation_steps": int(cfg["simulation_steps"]),
        "n_sites": int(cfg["n_sites"]),
        "memory_capacity": int(cfg["memory_capacity"]),
        "baseline_income": float(cfg["baseline_income"]),
        "store_leak": float(cfg["store_leak"]),
        "birth_cost": float(cfg["birth_cost"]),
        "food_per_step": int(cfg["food_per_step"]),
        "food_distribution": str(cfg["food_distribution"]),
        "model_class": cls.__name__,
        "config_fingerprint": fingerprint(cfg),
        "history_length": len(model.history),
        "mean_cooperation_after_burn_in": _time_average(model.history, "mean_cooperation_rate"),
        "mean_ALLD_after_burn_in": _time_average(model.history, "ALLD_frequency"),
        "mean_reciprocal_after_burn_in": _time_average(model.history, "reciprocal_strategy_frequency"),
        "final_mean_cooperation_rate": coop,
        "final_ALLD_frequency": alld,
        "final_reciprocal_strategy_frequency": recip,
        "final_ALLC_frequency": float(final["ALLC_frequency"]),
        "final_TFT_frequency": float(final["TFT_frequency"]),
        "final_GTFT_frequency": float(final["GTFT_frequency"]),
        "final_WSLS_frequency": float(final["WSLS_frequency"]),
        "final_threshold_success": int(meets_endpoints(coop, recip, alld)),
        **crossing_diagnostics(allc_series, alld_series),
        "realized_failure_rate": model.failed_gives / model.intended_gives if model.intended_gives else float("nan"),
        "default_read_fraction": "",
        **memory_diagnostics(model, steps),
        **store_diagnostics(model),
        **birth_diagnostics(model),
        **food_diagnostics(model, steps),
    }
    if arm == "shuffled":
        reads = model.redirected_reads + model.default_reads
        row["default_read_fraction"] = model.default_reads / reads if reads else float("nan")
    return row


def _run(task: tuple[str, int]) -> dict[str, Any]:
    started = time.time()
    row = run_arm(*task)
    row["wall_seconds"] = round(time.time() - started, 1)
    return row


def validate(rows: list[dict[str, Any]]) -> None:
    """Rung 7b's checks with rung 8a's registered values, plus the food diagnostics; else no verdict."""
    if any(type(r["seed"]) is not int for r in rows):
        raise RuntimeError("non-integer seed: no verdict")
    if sorted((r["arm"], r["seed"]) for r in rows) != sorted((a, s) for a in ARMS for s in SEEDS):
        raise RuntimeError("runs missing or duplicated: no verdict")
    for r in rows:
        where = f"{r['arm']} seed {r['seed']}"
        for key, value in REGISTERED[r["arm"]].items():
            if r[key] != value or type(r[key]) is not type(value):
                raise RuntimeError(f"{key}={r[key]!r} differs from the registered {value!r} in {where}: no verdict")
        if r["history_length"] != STEPS or type(r["history_length"]) is not int:
            raise RuntimeError(f"history has {r['history_length']} entries in {where}: no verdict")
        for field in (*ENDPOINT_FIELDS, "final_ALLC_frequency", *SHARE_FIELDS,
                      "max_ALLC_frequency", "max_ALLD_frequency"):
            if not _unit(r[field]):
                raise RuntimeError(f"invalid {field}={r[field]!r} in {where}: no verdict")
        recip = float(r["final_reciprocal_strategy_frequency"])
        if not math.isclose(sum(float(r[f]) for f in SHARE_FIELDS), recip, abs_tol=1e-9):
            raise RuntimeError(f"strategy shares do not add up to the reciprocal share in {where}: no verdict")
        if not math.isclose(float(r["final_ALLC_frequency"]) + float(r["final_ALLD_frequency"]) + recip, 1.0,
                            abs_tol=1e-9):
            raise RuntimeError(f"ALLC + ALLD + reciprocal != 1 in {where}: no verdict")
        if r["max_ALLC_frequency"] < r["final_ALLC_frequency"] or r["max_ALLD_frequency"] < r["final_ALLD_frequency"]:
            raise RuntimeError(f"a maximum is below the final share in {where}: no verdict")
        door = r["allc_reached_door"]
        if type(door) is not int or door != int(r["max_ALLC_frequency"] >= ALLC_DOOR):
            raise RuntimeError(f"door flag contradicts the ALLC maximum in {where}: no verdict")
        if door:
            step, after = r["first_door_step"], r["max_ALLD_after_door"]
            if type(step) is not int or not 0 <= step <= STEPS or not _unit(after) \
                    or after > r["max_ALLD_frequency"]:
                raise RuntimeError(f"invalid door diagnostics in {where}: no verdict")
            if step < STEPS and after < r["final_ALLD_frequency"]:
                raise RuntimeError(f"ALLD maximum after the door is below the final share in {where}: no verdict")
        elif r["first_door_step"] != "" or r["max_ALLD_after_door"] != "":
            raise RuntimeError(f"door diagnostics present without a crossing in {where}: no verdict")
        rung6b.validate_memory(r, where, STEPS)
        rung7a.validate_store(r, where, STEPS)
        rung7b.validate_births(r, where, STEPS)
        validate_food(r, where, STEPS)
        flag = r["final_threshold_success"]
        if type(flag) is not int or flag not in (0, 1):
            raise RuntimeError(f"invalid success flag in {where}: no verdict")
        if flag != int(meets_endpoints(*(float(r[f]) for f in ENDPOINT_FIELDS))):
            raise RuntimeError(f"success flag contradicts endpoints in {where}: no verdict")


def validate_food(r: dict[str, Any], where: str, steps: int) -> None:
    total = 0
    for name in STRATEGY_NAMES:
        units, steps_k = r[f"food_units_{name}"], r[f"individual_steps_{name}"]
        rate = r[f"food_per_individual_step_{name}"]
        if type(units) is not int or units < 0:
            raise RuntimeError(f"invalid food_units_{name}={units!r} in {where}: no verdict")
        if steps_k == 0:
            if units != 0 or rate != "":
                raise RuntimeError(f"food for absent {name} in {where}: no verdict")
        elif not (_finite(rate) and math.isclose(rate, units / steps_k, rel_tol=1e-12)):
            raise RuntimeError(f"invalid food_per_individual_step_{name}={rate!r} in {where}: no verdict")
        total += units
    if total != r["food_per_step"] * steps:
        raise RuntimeError(f"food units do not add up to F x steps in {where}: no verdict")
    squared, variance = r["food_squared_sum"], r["food_variance"]
    if type(squared) is not int or squared < r["food_per_step"] * steps:
        raise RuntimeError(f"invalid food_squared_sum={squared!r} in {where}: no verdict")
    expected = food_variance(squared, r["n_sites"], steps, r["food_per_step"])
    if not (_finite(variance) and variance >= 0.0 and math.isclose(variance, expected, rel_tol=1e-12,
                                                                     abs_tol=1e-15)):
        raise RuntimeError(f"invalid food_variance={variance!r} in {where}: no verdict")


def verdict(rows: list[dict[str, Any]]) -> tuple[bool, dict[str, int]]:
    validate(rows)
    counts = {arm: sum(r["final_threshold_success"] for r in rows if r["arm"] == arm) for arm in ARMS}
    return counts["test"] >= TEST_PASS_MIN and counts["shuffled"] <= CONTROL_PASS_MAX, counts


def registered_tasks() -> list[tuple[str, int]]:
    """Every (arm, seed) once; the slow arms first, so the pool ends with short tasks."""
    return [(arm, seed) for arm in ("shuffled", "unconditional", "test", "p0") for seed in SEEDS]


def run_all(imap, commit: str, out_dir: Path) -> tuple[bool, dict[str, int], list[dict[str, Any]]]:
    """Pre-run check, all registered tasks through `imap(_run, tasks)`, each finished row appended to a
    provisional JSON-lines file, then the verdict and the final CSV (only for a complete, valid set)."""
    check_setup()
    tasks = registered_tasks()
    out_dir.mkdir(parents=True, exist_ok=True)
    partial = out_dir / "rung8a_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            print(f"[rung8a] {len(rows):3d}/{len(tasks)} {row['arm']:13s} seed {row['seed']} "
                  f"met {row['final_threshold_success']} ({row['wall_seconds']:.0f} s; "
                  f"elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, counts = verdict(rows)  # raises before the CSV is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    rung6b._write_csv_atomically(rows, commit, out_dir / "rung8a_replicates.csv")
    return met, counts, rows


def main() -> None:
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    inputs = [str(Path(__file__).resolve().parent.parent),
              "moran_models/nowak_mechanisms/direct_reciprocity/well_mixed"]
    dirty = subprocess.run(["git", "status", "--porcelain", "--", *inputs],
                           capture_output=True, text=True, check=True).stdout.strip()
    if dirty:
        raise RuntimeError(f"uncommitted changes in the run's inputs: commit before the registered run\n{dirty}")
    check_setup()

    with Pool(PROCESSES) as pool:
        met, counts, rows = run_all(lambda f, t: pool.imap_unordered(f, t, chunksize=1), commit, OUT_DIR)

    print(f"[rung8a] commit {commit}")
    print(f"[rung8a] wrote {OUT_DIR / 'rung8a_replicates.csv'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows if r[k] != "") / n  # noqa: E731
        print(
            f"[rung8a] {arm:13s} met {counts[arm]:3d}/{n}  coop {mean('final_mean_cooperation_rate'):.3f}"
            f"  recip {mean('final_reciprocal_strategy_frequency'):.3f}  ALLD {mean('final_ALLD_frequency'):.3f}"
            f"  ALLC {mean('final_ALLC_frequency'):.3f}  TFT {mean('final_TFT_frequency'):.3f}"
            f"  GTFT {mean('final_GTFT_frequency'):.3f}  WSLS {mean('final_WSLS_frequency'):.3f}"
            f"  barred {mean('barred_share_all'):.3f} (late {mean('barred_share_late_all'):.3f})"
            f"  food var {mean('food_variance'):.4f}"
        )
    print(f"[rung8a] verdict: {'MET' if met else 'NOT MET'} "
          f"(test {counts['test']} >= {TEST_PASS_MIN}, shuffled {counts['shuffled']} <= {CONTROL_PASS_MAX}; "
          f"p0 reported: {counts['p0']}; unconditional reported: {counts['unconditional']})")


if __name__ == "__main__":
    main()
