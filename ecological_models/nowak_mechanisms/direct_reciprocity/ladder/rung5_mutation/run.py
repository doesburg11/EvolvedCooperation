#!/usr/bin/env python3
"""Rung 5 of the direct-reciprocity ladder: mutation (mu = 0.01) on top of rung 4 (failed help).

Pre-registration: ../README.md, section "Rung 5" (agreed 2026-12-01). Rung-4 settings (alternating donation game,
b = 1.5, c = 0.5, 6 turns per step, failed help e = 0.05) plus the base model's mutation rule, seeds 500-599,
three arms:

- test:     rung 4's `FailedHelpAsyncModel`, mutation_rate = 0.01;
- shuffled: rung 4's `ShuffledFailedHelpAsyncModel`, mutation_rate = 0.01;
- p0:       the test arm with partner_persistence_probability = 0 (reported, no bar).

Met if the test arm meets all three endpoints in >= 80/100 runs and the shuffled control in <= 20/100.
Also reported (no bar): final strategy shares; maximum ALLC and ALLD shares over all history entries plus the
population after the last replacement; whether ALLC ever reached 0.15, the first step it did, and the maximum
ALLD share from then on.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung5_mutation.run
"""

from __future__ import annotations

import csv
import math
import subprocess
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_IDS,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.utils.proof_stability_vs_invasion import (
    SIMULATION_STEPS,
    _time_average,
)

from ..rung4_failed_help import run as rung4

MUTATION_RATE = 0.01
ALLC_DOOR = 0.15
SEEDS = list(range(500, 600))
TEST_PASS_MIN = rung4.TEST_PASS_MIN
CONTROL_PASS_MAX = rung4.CONTROL_PASS_MAX
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = rung4.ARMS
ENDPOINT_FIELDS = rung4.ENDPOINT_FIELDS
SHARE_FIELDS = rung4.SHARE_FIELDS
meets_endpoints = rung4.meets_endpoints

# Registered configuration per arm, checked on every row.
REGISTERED = {
    arm: {
        "mutation_rate": MUTATION_RATE,
        "failed_help_probability": rung4.FAILED_HELP_PROBABILITY,
        "partner_persistence_probability": 0.0 if arm == "p0" else 0.9,
        "simulation_steps": SIMULATION_STEPS,
    }
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = SIMULATION_STEPS) -> dict[str, Any]:
    return rung4.model_config(arm, seed, steps) | {"mutation_rate": MUTATION_RATE}


def crossing_diagnostics(allc: list[float], alld: list[float]) -> dict[str, Any]:
    """Maxima and the ALLC crossing over a share series (history entries plus the population after the last
    replacement). The first-crossing step is the series index; index len - 1 is the terminal population."""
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


def run_arm(arm: str, seed: int, steps: int = SIMULATION_STEPS) -> dict[str, Any]:
    cfg = model_config(arm, seed, steps)
    model = rung4.ARM_SETUP[arm][0](cfg)
    for _ in range(steps):
        model.step()

    final = model.history[-1]  # recorded before the last replacement, as in rungs 0-4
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
        **{k: (int(cfg[k]) if k == "simulation_steps" else float(cfg[k])) for k in REGISTERED[arm]},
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
    }
    if arm == "shuffled":
        reads = model.redirected_reads + model.default_reads
        row["default_read_fraction"] = model.default_reads / reads if reads else float("nan")
    return row


def _run(task: tuple[str, int]) -> dict[str, Any]:
    return run_arm(*task)


def _unit(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and 0.0 <= v <= 1.0


def validate(rows: list[dict[str, Any]]) -> None:
    """Rung 4's checks plus the registered configuration, history length and diagnostics; else no verdict."""
    if any(type(r["seed"]) is not int for r in rows):
        raise RuntimeError("non-integer seed: no verdict")
    if sorted((r["arm"], r["seed"]) for r in rows) != sorted((a, s) for a in ARMS for s in SEEDS):
        raise RuntimeError("runs missing or duplicated: no verdict")
    for r in rows:
        where = f"{r['arm']} seed {r['seed']}"
        for key, value in REGISTERED[r["arm"]].items():
            if r[key] != value or type(r[key]) is not type(value):
                raise RuntimeError(f"{key}={r[key]!r} differs from the registered {value!r} in {where}: no verdict")
        if r["history_length"] != r["simulation_steps"]:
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
            if type(step) is not int or not 0 <= step <= r["simulation_steps"] or not _unit(after) \
                    or after > r["max_ALLD_frequency"]:
                raise RuntimeError(f"invalid door diagnostics in {where}: no verdict")
            if step < r["simulation_steps"] and after < r["final_ALLD_frequency"]:  # the final entry is after it
                raise RuntimeError(f"ALLD maximum after the door is below the final share in {where}: no verdict")
        elif r["first_door_step"] != "" or r["max_ALLD_after_door"] != "":
            raise RuntimeError(f"door diagnostics present without a crossing in {where}: no verdict")
        flag = r["final_threshold_success"]
        if type(flag) is not int or flag not in (0, 1):
            raise RuntimeError(f"invalid success flag in {where}: no verdict")
        if flag != int(meets_endpoints(*(float(r[f]) for f in ENDPOINT_FIELDS))):
            raise RuntimeError(f"success flag contradicts endpoints in {where}: no verdict")


def verdict(rows: list[dict[str, Any]]) -> tuple[bool, dict[str, int]]:
    validate(rows)
    counts = {arm: sum(r["final_threshold_success"] for r in rows if r["arm"] == arm) for arm in ARMS}
    return counts["test"] >= TEST_PASS_MIN and counts["shuffled"] <= CONTROL_PASS_MAX, counts


def main() -> None:
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    inputs = [str(Path(__file__).resolve().parent.parent),  # the ladder: registration, earlier rungs, this rung
              "moran_models/nowak_mechanisms/direct_reciprocity/well_mixed"]  # base models, config, proof script
    dirty = subprocess.run(["git", "status", "--porcelain", "--", *inputs],
                           capture_output=True, text=True, check=True).stdout.strip()
    if dirty:
        raise RuntimeError(f"uncommitted changes in the run's inputs: commit before the registered run\n{dirty}")

    tasks = [(arm, seed) for arm in ARMS for seed in SEEDS]
    with Pool(PROCESSES) as pool:
        rows = pool.map(_run, tasks)
    met, counts = verdict(rows)  # raises before anything is written if a run is invalid

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "rung5_replicates.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["commit", *rows[0].keys()], lineterminator="\n")
        writer.writeheader()
        writer.writerows({"commit": commit, **r} for r in rows)

    print(f"[rung5] commit {commit}")
    print(f"[rung5] wrote {out}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows) / n  # noqa: E731
        doors = [r for r in arm_rows if r["allc_reached_door"]]
        print(
            f"[rung5] {arm:8s} met {counts[arm]:3d}/{n}  coop {mean('final_mean_cooperation_rate'):.3f}"
            f"  recip {mean('final_reciprocal_strategy_frequency'):.3f}  ALLD {mean('final_ALLD_frequency'):.3f}"
            f"  ALLC {mean('final_ALLC_frequency'):.3f}  TFT {mean('final_TFT_frequency'):.3f}"
            f"  GTFT {mean('final_GTFT_frequency'):.3f}  WSLS {mean('final_WSLS_frequency'):.3f}"
            f"  max ALLC {mean('max_ALLC_frequency'):.3f}  max ALLD {mean('max_ALLD_frequency'):.3f}"
            f"  ALLC reached {ALLC_DOOR}: {len(doors)}"
        )
        for r in doors:
            print(f"[rung5]   {arm} seed {r['seed']}: ALLC >= {ALLC_DOOR} first at step {r['first_door_step']},"
                  f" max ALLD after {r['max_ALLD_after_door']:.3f}, final ALLD {r['final_ALLD_frequency']:.3f},"
                  f" met {r['final_threshold_success']}")
    print(f"[rung5] verdict: {'MET' if met else 'NOT MET'} "
          f"(test {counts['test']} >= {TEST_PASS_MIN}, shuffled {counts['shuffled']} <= {CONTROL_PASS_MAX}; "
          f"p0 reported: {counts['p0']})")


if __name__ == "__main__":
    main()
