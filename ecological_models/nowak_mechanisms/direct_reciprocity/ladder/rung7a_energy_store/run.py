#!/usr/bin/env python3
"""Rung 7a of the direct-reciprocity ladder: an energy store (delta = 0.01) on top of rung 6b.

Pre-registration: ../README.md, section "Rung 7a" (agreed 2026-12-02). Rung 6b's configuration (N = 2,000,
50,000 steps = 25 turnovers, alternating donation game b = 1.5, c = 0.5, failed help e = 0.05, mutation 0.01 per
birth, memory of M = 5 partners) plus `baseline_income` = 1.0 and `store_leak` = 0.01, seeds 800-899, three arms:

- test:     `StoreBoundedMemoryFailedHelpAsyncModel` (model.py);
- shuffled: `StoreBoundedShuffledFailedHelpAsyncModel` (model.py);
- p0:       the test arm with partner_persistence_probability = 0 (reported, no bar).

The full scientific configuration of each arm is frozen below (`FROZEN`): rung 6b's literal plus the two keys. The
run stops before simulating if any arm's effective configuration or class differs, and every row records its class
and a configuration fingerprint, checked in validation.

Met if the test arm meets all three endpoints in >= 80/100 runs and the shuffled control in <= 20/100.
Reported diagnostics as in rung 6b, plus the store per strategy at the end, the last step's gift balance per
strategy, the store range and negative share, and the adjustment-period shares.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung7a_energy_store.run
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
from .model import StoreBoundedMemoryFailedHelpAsyncModel, StoreBoundedShuffledFailedHelpAsyncModel

N_SITES = 2000
STEPS = 50_000
MUTATION_RATE = 0.01
MEMORY_CAPACITY = 5
FAILED_HELP_PROBABILITY = 0.05
BASELINE_INCOME = 1.0
STORE_LEAK = 0.01
YOUNG_AGE = 230  # ln 10 / delta, rounded: the age at which a constant income has completed 90% of the adjustment
ALLC_DOOR = 0.15
COOP_MIN, RECIP_MIN, ALLD_MAX = 0.60, 0.50, 0.25
SEEDS = list(range(800, 900))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("test", "shuffled", "p0")
ENDPOINT_FIELDS = rung6b.ENDPOINT_FIELDS
SHARE_FIELDS = rung6b.SHARE_FIELDS

ARM_CLASS = {"test": StoreBoundedMemoryFailedHelpAsyncModel, "shuffled": StoreBoundedShuffledFailedHelpAsyncModel,
             "p0": StoreBoundedMemoryFailedHelpAsyncModel}
REGISTERED_CLASS = {"test": "StoreBoundedMemoryFailedHelpAsyncModel",
                    "shuffled": "StoreBoundedShuffledFailedHelpAsyncModel",
                    "p0": "StoreBoundedMemoryFailedHelpAsyncModel"}

# Rung 6b's frozen literal at 2585b30 (its run commit's code), plus the two keys of this rung.
_FROZEN_TEST: dict[str, Any] = {
    "action_error_probability": 0.0,
    "base_fitness": 1.0,
    "baseline_income": BASELINE_INCOME,
    "failed_help_probability": 0.05,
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
}

scientific = rung6b.scientific
fingerprint = rung6b.fingerprint
meets_endpoints = rung6b.meets_endpoints
crossing_diagnostics = rung6b.crossing_diagnostics
memory_diagnostics = rung6b.memory_diagnostics
_unit = rung6b._unit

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
        "model_class": REGISTERED_CLASS[arm],
        "config_fingerprint": fingerprint(FROZEN[arm]),
    }
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    """Built along rung 6b's path, plus the two store keys."""
    cfg = rung6b.model_config(arm, seed, steps, n_sites)
    cfg.update({"baseline_income": BASELINE_INCOME, "store_leak": STORE_LEAK})
    return cfg


def check_setup() -> None:
    """Stop before any simulation if an arm's class, effective configuration, the adjustment age or the endpoints
    differ from the registration."""
    registered_objects = {"StoreBoundedMemoryFailedHelpAsyncModel": StoreBoundedMemoryFailedHelpAsyncModel,
                          "StoreBoundedShuffledFailedHelpAsyncModel": StoreBoundedShuffledFailedHelpAsyncModel}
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
        if model.young_age != YOUNG_AGE:
            raise RuntimeError(f"{arm}: adjustment age {model.young_age} is not the registered {YOUNG_AGE}: no run")


def _group(values: np.ndarray, strategy: np.ndarray, prefix: str) -> dict[str, Any]:
    """Per strategy: count, mean and across-individual (population, ddof = 0) variance; empty when the count is 0."""
    out: dict[str, Any] = {}
    for sid, name in enumerate(STRATEGY_NAMES):
        v = values[strategy == sid]
        out[f"{prefix}_{name}_count"] = int(v.size)
        out[f"{prefix}_{name}_mean"] = float(v.mean()) if v.size else ""
        out[f"{prefix}_{name}_var"] = float(v.var()) if v.size else ""
    return out


def store_diagnostics(model) -> dict[str, Any]:
    """The store at the end (after the last replacement) per strategy, the last step's gift balance per strategy
    (before the last replacement), the store range and negative share, and the adjustment-period shares."""
    weight = model.leak * np.asarray(model.store, dtype=float)
    draws = int(model.parent_draws)
    return {
        **_group(weight, np.asarray(model.strategy), "end_store"),
        **_group(np.asarray(model.latest_payoff, dtype=float), np.asarray(model.pre_replacement_strategy),
                 "last_payoff"),
        "end_store_min": float(weight.min()),
        "end_store_max": float(weight.max()),
        "end_negative_store_share": float(np.mean(model.store < 0.0)),
        "parent_draws": draws,
        "young_parent_draws": int(model.young_parent_draws),
        "young_parent_share": model.young_parent_draws / draws if draws else "",
        "young_population_share": model.young_population_sum / draws if draws else "",
    }


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    cfg = model_config(arm, seed, steps, n_sites)
    cls = ARM_CLASS[arm]
    model = cls(cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()

    final = model.history[-1]  # recorded before the last replacement, as in rungs 0-6b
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


def _finite(v: Any) -> bool:
    return isinstance(v, float) and math.isfinite(v)


def validate(rows: list[dict[str, Any]]) -> None:
    """Rung 6b's checks with rung 7a's registered values (incl. the store keys, class, fingerprint), plus the store
    diagnostics; else no verdict."""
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
        validate_store(r, where, STEPS)
        flag = r["final_threshold_success"]
        if type(flag) is not int or flag not in (0, 1):
            raise RuntimeError(f"invalid success flag in {where}: no verdict")
        if flag != int(meets_endpoints(*(float(r[f]) for f in ENDPOINT_FIELDS))):
            raise RuntimeError(f"success flag contradicts endpoints in {where}: no verdict")


def validate_store(r: dict[str, Any], where: str, steps: int) -> None:
    for prefix in ("end_store", "last_payoff"):
        counts = [r[f"{prefix}_{name}_count"] for name in STRATEGY_NAMES]
        if any(type(c) is not int or c < 0 for c in counts) or sum(counts) != N_SITES:
            raise RuntimeError(f"{prefix} counts {counts} are not non-negative integers adding up to N in {where}: "
                               f"no verdict")
        for name, count in zip(STRATEGY_NAMES, counts):
            mean, var = r[f"{prefix}_{name}_mean"], r[f"{prefix}_{name}_var"]
            if count and not (_finite(mean) and _finite(var) and var >= 0.0):
                raise RuntimeError(f"invalid {prefix} fields for {name} in {where}: no verdict")
            if not count and (mean != "" or var != ""):
                raise RuntimeError(f"{prefix} fields present for absent {name} in {where}: no verdict")
    end_counts = [r[f"end_store_{name}_count"] for name in STRATEGY_NAMES]
    pre_counts = {name: r[f"last_payoff_{name}_count"] for name in STRATEGY_NAMES}
    if any(not math.isclose(pre_counts[name] / N_SITES, r[f"final_{name}_frequency"], abs_tol=1e-12)
           for name in STRATEGY_NAMES):
        raise RuntimeError(f"last-step strategy counts contradict the final history shares in {where}: no verdict")
    if sum(abs(a - b) for a, b in zip(end_counts, (pre_counts[n] for n in STRATEGY_NAMES))) > 2:
        raise RuntimeError(f"end counts differ from the last-step counts by more than one replacement in {where}: "
                           f"no verdict")
    lo, hi = r["end_store_min"], r["end_store_max"]
    if not (_finite(lo) and _finite(hi) and lo <= hi):
        raise RuntimeError(f"invalid store range [{lo!r}, {hi!r}] in {where}: no verdict")
    for field in ("end_negative_store_share", "young_parent_share", "young_population_share"):
        if not _unit(r[field]):
            raise RuntimeError(f"invalid {field}={r[field]!r} in {where}: no verdict")
    if type(r["parent_draws"]) is not int or r["parent_draws"] != steps:
        raise RuntimeError(f"parent_draws={r['parent_draws']!r} is not the number of steps in {where}: no verdict")
    young = r["young_parent_draws"]
    if type(young) is not int or not 0 <= young <= steps \
            or not math.isclose(r["young_parent_share"], young / steps, rel_tol=1e-12, abs_tol=0.0):
        raise RuntimeError(f"young_parent_share does not match young_parent_draws / steps in {where}: no verdict")


def verdict(rows: list[dict[str, Any]]) -> tuple[bool, dict[str, int]]:
    validate(rows)
    counts = {arm: sum(r["final_threshold_success"] for r in rows if r["arm"] == arm) for arm in ARMS}
    return counts["test"] >= TEST_PASS_MIN and counts["shuffled"] <= CONTROL_PASS_MAX, counts


def registered_tasks() -> list[tuple[str, int]]:
    """Every (arm, seed) once; the slow control first, so the pool ends with short tasks."""
    return [(arm, seed) for arm in ("shuffled", "test", "p0") for seed in SEEDS]


def run_all(imap, commit: str, out_dir: Path) -> tuple[bool, dict[str, int], list[dict[str, Any]]]:
    """Pre-run check, all registered tasks through `imap(_run, tasks)`, each finished row appended to a
    provisional JSON-lines file, then the verdict and the final CSV (only for a complete, valid set)."""
    check_setup()
    tasks = registered_tasks()
    out_dir.mkdir(parents=True, exist_ok=True)
    partial = out_dir / "rung7a_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            print(f"[rung7a] {len(rows):3d}/{len(tasks)} {row['arm']:8s} seed {row['seed']} "
                  f"met {row['final_threshold_success']} ({row['wall_seconds']:.0f} s; "
                  f"elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, counts = verdict(rows)  # raises before the CSV is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    rung6b._write_csv_atomically(rows, commit, out_dir / "rung7a_replicates.csv")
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

    print(f"[rung7a] commit {commit}")
    print(f"[rung7a] wrote {OUT_DIR / 'rung7a_replicates.csv'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows) / n  # noqa: E731
        doors = [r for r in arm_rows if r["allc_reached_door"]]
        print(
            f"[rung7a] {arm:8s} met {counts[arm]:3d}/{n}  coop {mean('final_mean_cooperation_rate'):.3f}"
            f"  recip {mean('final_reciprocal_strategy_frequency'):.3f}  ALLD {mean('final_ALLD_frequency'):.3f}"
            f"  ALLC {mean('final_ALLC_frequency'):.3f}  TFT {mean('final_TFT_frequency'):.3f}"
            f"  GTFT {mean('final_GTFT_frequency'):.3f}  WSLS {mean('final_WSLS_frequency'):.3f}"
            f"  max ALLC {mean('max_ALLC_frequency'):.3f}  max ALLD {mean('max_ALLD_frequency'):.3f}"
            f"  ALLC reached {ALLC_DOOR}: {len(doors)}"
            f"  young parents {mean('young_parent_share'):.3f}  young pop {mean('young_population_share'):.3f}"
            f"  negative stores {mean('end_negative_store_share'):.4f}"
        )
        for r in doors:
            print(f"[rung7a]   {arm} seed {r['seed']}: ALLC >= {ALLC_DOOR} first at step {r['first_door_step']},"
                  f" max ALLD after {r['max_ALLD_after_door']:.3f}, final ALLD {r['final_ALLD_frequency']:.3f},"
                  f" met {r['final_threshold_success']}")
    print(f"[rung7a] verdict: {'MET' if met else 'NOT MET'} "
          f"(test {counts['test']} >= {TEST_PASS_MIN}, shuffled {counts['shuffled']} <= {CONTROL_PASS_MAX}; "
          f"p0 reported: {counts['p0']})")


if __name__ == "__main__":
    main()
