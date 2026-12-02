#!/usr/bin/env python3
"""Rung 6b of the direct-reciprocity ladder: bounded memory (M = 5 partners per individual), at rung 6a's scale.

Pre-registration: ../README.md, section "Rung 6b" (agreed 2026-12-01). Rung 6a's configuration (N = 2,000,
50,000 steps = 25 turnovers, alternating donation game b = 1.5, c = 0.5, failed help e = 0.05, mutation 0.01 per
birth) plus `memory_capacity` = 5, seeds 700-799, three arms:

- test:     `BoundedMemoryFailedHelpAsyncModel` (model.py);
- shuffled: `BoundedShuffledFailedHelpAsyncModel` (model.py);
- p0:       the test arm with partner_persistence_probability = 0 (reported, no bar).

The full scientific configuration of each arm is frozen below (`FROZEN`): rung 6a's literal plus memory_capacity.
The run stops before simulating if any arm's effective configuration or class differs, and every row records its
class and a configuration fingerprint, checked in validation.

Met if the test arm meets all three endpoints in >= 80/100 runs and the shuffled control in <= 20/100.
Reported diagnostics as in rung 6a, plus re-meetings, memory occupancy, evictions and replacement deletions.

Run from the repository root (about 4 hours on 16 processes):
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung6b_bounded_memory.run
"""

from __future__ import annotations

import csv
import hashlib
import os
import json
import math
import subprocess
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.config.direct_reciprocity_well_mixed_async_config import (
    config as async_config,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_IDS,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.utils import proof_stability_vs_invasion as proof
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.utils.proof_stability_vs_invasion import (
    _time_average,
)

from ..rung2_donation.run import DONATION_SCENARIO
from .model import BoundedMemoryFailedHelpAsyncModel, BoundedShuffledFailedHelpAsyncModel

N_SITES = 2000
STEPS = 50_000  # 25 turnovers of N one-birth/one-death steps
MUTATION_RATE = 0.01
MEMORY_CAPACITY = 5
FAILED_HELP_PROBABILITY = 0.05
ALLC_DOOR = 0.15
# Registered endpoints (cooperation >=, reciprocal >=, ALLD <=), frozen here; the shared proof script must agree.
COOP_MIN, RECIP_MIN, ALLD_MAX = 0.60, 0.50, 0.25
SEEDS = list(range(700, 800))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("test", "shuffled", "p0")
ENDPOINT_FIELDS = ("final_mean_cooperation_rate", "final_reciprocal_strategy_frequency", "final_ALLD_frequency")
SHARE_FIELDS = ("final_TFT_frequency", "final_GTFT_frequency", "final_WSLS_frequency")
NON_SCIENTIFIC_KEYS = frozenset({"random_seed", "write_log", "log_output_path", "summary_interval_steps"})

ARM_CLASS = {"test": BoundedMemoryFailedHelpAsyncModel, "shuffled": BoundedShuffledFailedHelpAsyncModel,
             "p0": BoundedMemoryFailedHelpAsyncModel}
# Registered class per arm, written out independently of the dispatch table above.
REGISTERED_CLASS = {"test": "BoundedMemoryFailedHelpAsyncModel", "shuffled": "BoundedShuffledFailedHelpAsyncModel",
                    "p0": "BoundedMemoryFailedHelpAsyncModel"}

# Rung 6a's frozen literal at 0caca56 (rung 5's effective configuration at 2da56e1 with n_sites 2,000 and 50,000
# steps), plus memory_capacity for this rung.
_FROZEN_TEST: dict[str, Any] = {
    "action_error_probability": 0.0,
    "base_fitness": 1.0,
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
    "sucker_payoff": -0.5,
    "temptation_payoff": 1.5,
    "wsls_aspiration_payoff": 1.0,
}
FROZEN = {
    "test": _FROZEN_TEST,
    "shuffled": _FROZEN_TEST,
    "p0": {**_FROZEN_TEST, "partner_persistence_probability": 0.0},
}


def scientific(cfg: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in cfg.items() if k not in NON_SCIENTIFIC_KEYS}


def fingerprint(cfg: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(scientific(cfg), sort_keys=True).encode()).hexdigest()[:16]


# Registered per-row metadata, checked in validation.
REGISTERED = {
    arm: {
        "mutation_rate": MUTATION_RATE,
        "failed_help_probability": FAILED_HELP_PROBABILITY,
        "partner_persistence_probability": FROZEN[arm]["partner_persistence_probability"],
        "simulation_steps": STEPS,
        "n_sites": N_SITES,
        "memory_capacity": MEMORY_CAPACITY,
        "model_class": REGISTERED_CLASS[arm],
        "config_fingerprint": fingerprint(FROZEN[arm]),
    }
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    """Built along rung 6a's path (base async config, donation scenario, failure, mutation, N and steps), plus the
    memory capacity."""
    cfg = dict(async_config)
    cfg.update(dict(DONATION_SCENARIO["updates"]))
    cfg.update({"failed_help_probability": FAILED_HELP_PROBABILITY, "mutation_rate": MUTATION_RATE,
                "memory_capacity": MEMORY_CAPACITY})
    if arm == "p0":
        cfg["partner_persistence_probability"] = 0.0
    cfg.update({"n_sites": n_sites, "simulation_steps": steps, "random_seed": seed,
                "summary_interval_steps": steps, "write_log": False})
    return cfg


def check_setup() -> None:
    """Stop before any simulation if an arm's class, effective configuration or the endpoints differ from the
    registration."""
    registered_objects = {"BoundedMemoryFailedHelpAsyncModel": BoundedMemoryFailedHelpAsyncModel,
                          "BoundedShuffledFailedHelpAsyncModel": BoundedShuffledFailedHelpAsyncModel}
    for arm in ARMS:
        if ARM_CLASS[arm] is not registered_objects[REGISTERED_CLASS[arm]]:
            raise RuntimeError(f"{arm}: model class {ARM_CLASS[arm].__name__} is not the registered "
                               f"{REGISTERED_CLASS[arm]}: no run")
    shared = (proof.FINAL_COOPERATION_SUCCESS_THRESHOLD, proof.FINAL_RECIPROCAL_SUCCESS_THRESHOLD,
              proof.FINAL_ALLD_SUCCESS_THRESHOLD)
    if shared != (COOP_MIN, RECIP_MIN, ALLD_MAX):
        raise RuntimeError(f"shared endpoint thresholds {shared} differ from the registered ones: no run")
    for arm in ARMS:
        effective = scientific(model_config(arm, SEEDS[0]))
        if effective != FROZEN[arm]:
            diff = sorted(k for k in effective.keys() | FROZEN[arm].keys() if effective.get(k) != FROZEN[arm].get(k))
            raise RuntimeError(f"{arm}: effective configuration differs from the frozen one in {diff}: no run")


def meets_endpoints(coop: float, recip: float, alld: float) -> bool:
    return coop >= COOP_MIN and recip >= RECIP_MIN and alld <= ALLD_MAX


def crossing_diagnostics(allc: list[float], alld: list[float]) -> dict[str, Any]:
    """As rung 5: maxima and the ALLC crossing over a share series (history entries plus the population after the
    last replacement). The first-crossing step is the series index; index len - 1 is the terminal population."""
    if len(allc) != len(alld) or not allc:
        raise ValueError("share series must be non-empty and of equal length")
    crossed = [k for k, v in enumerate(allc) if v >= ALLC_DOOR]
    first = crossed[0] if crossed else None
    return {
        "max_ALLC_frequency": max(allc),
        "max_ALLD_frequency": max(alld),
        "allc_reached_door": int(first is not None),
        "first_door_step": "" if first is None else first,
        "max_ALLD_after_door": "" if first is None else max(alld[first:]),
    }


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    cfg = model_config(arm, seed, steps, n_sites)
    cls = ARM_CLASS[arm]
    model = cls(cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()

    final = model.history[-1]  # recorded before the last replacement, as in rungs 0-5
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
    }
    if arm == "shuffled":
        reads = model.redirected_reads + model.default_reads
        row["default_read_fraction"] = model.default_reads / reads if reads else float("nan")
    return row


REMEET_FIELDS = ("remeet_both", "remeet_one", "remeet_neither")
COUNT_FIELDS = ("new_pairs", *REMEET_FIELDS, "immediate_repairs", "evictions", "replacement_deletions")


def memory_diagnostics(model, steps: int) -> dict[str, Any]:
    """Reported memory diagnostics: integer counts, shares of newly formed pairs, per-individual rates, end occupancy."""
    counts = {field: int(getattr(model, field)) for field in COUNT_FIELDS}
    new = counts["new_pairs"]
    sizes = model.memory_sizes()
    individual_steps = model.n_sites * steps
    return {
        **counts,
        **{f"{field}_share": (counts[field] / new if new else "") for field in (*REMEET_FIELDS, "immediate_repairs")},
        "evictions_per_individual_step": counts["evictions"] / individual_steps,
        "replacement_deletions_per_individual_step": counts["replacement_deletions"] / individual_steps,
        "mean_memory_end": float(sizes.mean()),
        "max_memory_end": int(sizes.max()),
    }


def _run(task: tuple[str, int]) -> dict[str, Any]:
    started = time.time()
    row = run_arm(*task)
    row["wall_seconds"] = round(time.time() - started, 1)
    return row


def _unit(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and 0.0 <= v <= 1.0


def validate(rows: list[dict[str, Any]]) -> None:
    """Rung 6a's checks with rung 6b's registered values (incl. N, memory capacity, class, fingerprint), plus the
    memory diagnostics; else no verdict."""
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
            if step < STEPS and after < r["final_ALLD_frequency"]:  # the final entry comes after the crossing
                raise RuntimeError(f"ALLD maximum after the door is below the final share in {where}: no verdict")
        elif r["first_door_step"] != "" or r["max_ALLD_after_door"] != "":
            raise RuntimeError(f"door diagnostics present without a crossing in {where}: no verdict")
        validate_memory(r, where, STEPS)
        flag = r["final_threshold_success"]
        if type(flag) is not int or flag not in (0, 1):
            raise RuntimeError(f"invalid success flag in {where}: no verdict")
        if flag != int(meets_endpoints(*(float(r[f]) for f in ENDPOINT_FIELDS))):
            raise RuntimeError(f"success flag contradicts endpoints in {where}: no verdict")


def validate_memory(r: dict[str, Any], where: str, steps: int) -> None:
    for field in COUNT_FIELDS:
        if type(r[field]) is not int or r[field] < 0:
            raise RuntimeError(f"invalid count {field}={r[field]!r} in {where}: no verdict")
    if sum(r[f] for f in REMEET_FIELDS) != r["new_pairs"] or r["new_pairs"] == 0:
        raise RuntimeError(f"re-meeting counts do not add up to the newly formed pairs in {where}: no verdict")
    if r["immediate_repairs"] > r["new_pairs"]:
        raise RuntimeError(f"more immediate re-pairings than new pairs in {where}: no verdict")
    for field in (*REMEET_FIELDS, "immediate_repairs"):
        if not _unit(r[f"{field}_share"]) or not math.isclose(r[f"{field}_share"], r[field] / r["new_pairs"]):
            raise RuntimeError(f"invalid {field}_share in {where}: no verdict")
    for field, count in (("evictions_per_individual_step", "evictions"),
                         ("replacement_deletions_per_individual_step", "replacement_deletions")):
        value = r[field]
        if not (isinstance(value, float) and math.isfinite(value)
                and math.isclose(value, r[count] / (N_SITES * steps), rel_tol=1e-12, abs_tol=0.0)):
            raise RuntimeError(f"{field}={value!r} does not match {count} / (N x steps) in {where}: no verdict")
    if not _unit(r["realized_failure_rate"]):
        raise RuntimeError(f"invalid realized_failure_rate={r['realized_failure_rate']!r} in {where}: no verdict")
    default = r["default_read_fraction"]
    if (r["arm"] == "shuffled" and not _unit(default)) or (r["arm"] != "shuffled" and default != ""):
        raise RuntimeError(f"invalid default_read_fraction={default!r} in {where}: no verdict")
    if type(r["max_memory_end"]) is not int or not 0 <= r["max_memory_end"] <= MEMORY_CAPACITY \
            or not 0.0 <= r["mean_memory_end"] <= r["max_memory_end"]:
        raise RuntimeError(f"memory occupancy outside 0..{MEMORY_CAPACITY} in {where}: no verdict")


def verdict(rows: list[dict[str, Any]]) -> tuple[bool, dict[str, int]]:
    validate(rows)
    counts = {arm: sum(r["final_threshold_success"] for r in rows if r["arm"] == arm) for arm in ARMS}
    return counts["test"] >= TEST_PASS_MIN and counts["shuffled"] <= CONTROL_PASS_MAX, counts


def registered_tasks() -> list[tuple[str, int]]:
    """Every (arm, seed) once; the slow control first, so the pool ends with short tasks."""
    return [(arm, seed) for arm in ("shuffled", "test", "p0") for seed in SEEDS]


def _write_csv_atomically(rows: list[dict[str, Any]], commit: str, out: Path) -> None:
    tmp = out.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["commit", *rows[0].keys()], lineterminator="\n")
        writer.writeheader()
        writer.writerows({"commit": commit, **r} for r in rows)
    os.replace(tmp, out)


def run_all(imap, commit: str, out_dir: Path) -> tuple[bool, dict[str, int], list[dict[str, Any]]]:
    """Pre-run check, all registered tasks through `imap(_run, tasks)`, each finished row appended to a
    provisional JSON-lines file, then the verdict and the final CSV (only for a complete, valid set)."""
    check_setup()
    tasks = registered_tasks()
    out_dir.mkdir(parents=True, exist_ok=True)
    partial = out_dir / "rung6b_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            print(f"[rung6b] {len(rows):3d}/{len(tasks)} {row['arm']:8s} seed {row['seed']} "
                  f"met {row['final_threshold_success']} ({row['wall_seconds']:.0f} s; "
                  f"elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, counts = verdict(rows)  # raises before the CSV is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    _write_csv_atomically(rows, commit, out_dir / "rung6b_replicates.csv")
    return met, counts, rows


def main() -> None:
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    inputs = [str(Path(__file__).resolve().parent.parent),  # the ladder: registration, earlier rungs, this rung
              "moran_models/nowak_mechanisms/direct_reciprocity/well_mixed"]  # base models, config, proof script
    dirty = subprocess.run(["git", "status", "--porcelain", "--", *inputs],
                           capture_output=True, text=True, check=True).stdout.strip()
    if dirty:
        raise RuntimeError(f"uncommitted changes in the run's inputs: commit before the registered run\n{dirty}")
    check_setup()  # also inside run_all; here so a mismatch stops before the pool starts

    with Pool(PROCESSES) as pool:
        met, counts, rows = run_all(lambda f, t: pool.imap_unordered(f, t, chunksize=1), commit, OUT_DIR)

    print(f"[rung6b] commit {commit}")
    print(f"[rung6b] wrote {OUT_DIR / 'rung6b_replicates.csv'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows) / n  # noqa: E731
        doors = [r for r in arm_rows if r["allc_reached_door"]]
        print(
            f"[rung6b] {arm:8s} met {counts[arm]:3d}/{n}  coop {mean('final_mean_cooperation_rate'):.3f}"
            f"  recip {mean('final_reciprocal_strategy_frequency'):.3f}  ALLD {mean('final_ALLD_frequency'):.3f}"
            f"  ALLC {mean('final_ALLC_frequency'):.3f}  TFT {mean('final_TFT_frequency'):.3f}"
            f"  GTFT {mean('final_GTFT_frequency'):.3f}  WSLS {mean('final_WSLS_frequency'):.3f}"
            f"  max ALLC {mean('max_ALLC_frequency'):.3f}  max ALLD {mean('max_ALLD_frequency'):.3f}"
            f"  ALLC reached {ALLC_DOOR}: {len(doors)}"
        )
        for r in doors:
            print(f"[rung6b]   {arm} seed {r['seed']}: ALLC >= {ALLC_DOOR} first at step {r['first_door_step']},"
                  f" max ALLD after {r['max_ALLD_after_door']:.3f}, final ALLD {r['final_ALLD_frequency']:.3f},"
                  f" met {r['final_threshold_success']}")
    print(f"[rung6b] verdict: {'MET' if met else 'NOT MET'} "
          f"(test {counts['test']} >= {TEST_PASS_MIN}, shuffled {counts['shuffled']} <= {CONTROL_PASS_MAX}; "
          f"p0 reported: {counts['p0']})")


if __name__ == "__main__":
    main()
