#!/usr/bin/env python3
"""Rung 2 of the direct-reciprocity ladder: donation-game payoffs (b = 1.5, c = 0.5).

Pre-registration: ../README.md, section "Rung 2" (agreed 2026-12-01). Rung 1's three arms with
temptation_payoff = 1.5 (T/R/P/S = 1.5/1.0/0.0/-0.5), seeds 200-299.

- test:     `_run_one` of the existing proof script (unchanged code) with the donation scenario.
- shuffled: rung 1's `ShuffledMemoryAsyncModel` (unchanged) with the same configuration.
- p0:       the test arm with partner_persistence_probability = 0 (reported, no bar).

Met if the test arm meets all three endpoints in >= 80/100 runs and the shuffled control in <= 20/100.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung2_donation.run
"""

from __future__ import annotations

import csv
import math
import subprocess
from multiprocessing import Pool
from pathlib import Path
from typing import Any

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.config.direct_reciprocity_well_mixed_async_config import (
    config as async_config,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.utils.proof_stability_vs_invasion import (
    FINAL_ALLD_SUCCESS_THRESHOLD,
    FINAL_COOPERATION_SUCCESS_THRESHOLD,
    FINAL_RECIPROCAL_SUCCESS_THRESHOLD,
    SCENARIOS,
    SIMULATION_STEPS,
    _run_one,
    _time_average,
)

from ..rung1_shuffled.model import ShuffledMemoryAsyncModel

BASE_SCENARIO_NAME = "coop_majority_no_allc"
TEMPTATION = 1.5  # donation game: T = b = 1.5 (R = b - c = 1.0, P = 0, S = -c = -0.5 unchanged)
SEEDS = list(range(200, 300))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("test", "shuffled", "p0")

_BASE = next(s for s in SCENARIOS if s["scenario"] == BASE_SCENARIO_NAME)
DONATION_SCENARIO = {
    "scenario": f"{BASE_SCENARIO_NAME}_donation",
    "updates": {**_BASE["updates"], "temptation_payoff": TEMPTATION},
}
P0_SCENARIO = {
    "scenario": f"{BASE_SCENARIO_NAME}_donation_p0",
    "updates": {**DONATION_SCENARIO["updates"], "partner_persistence_probability": 0.0},
}


def model_config(scenario: dict[str, Any], seed: int, steps: int = SIMULATION_STEPS) -> dict[str, Any]:
    """The configuration `_run_one` builds for a scenario and seed."""
    cfg = dict(async_config)
    cfg.update(dict(scenario["updates"]))
    cfg.update(
        {
            "random_seed": seed,
            "simulation_steps": steps,
            "summary_interval_steps": steps,
            "write_log": False,
        }
    )
    return cfg


def run_shuffled(seed: int, steps: int = SIMULATION_STEPS) -> dict[str, Any]:
    cfg = model_config(DONATION_SCENARIO, seed, steps)
    model = ShuffledMemoryAsyncModel(cfg)
    for _ in range(steps):
        model.step()

    final = model.history[-1]
    coop = float(final["mean_cooperation_rate"])
    recip = float(final["reciprocal_strategy_frequency"])
    alld = float(final["ALLD_frequency"])
    success = (
        coop >= FINAL_COOPERATION_SUCCESS_THRESHOLD
        and recip >= FINAL_RECIPROCAL_SUCCESS_THRESHOLD
        and alld <= FINAL_ALLD_SUCCESS_THRESHOLD
    )
    reads = model.redirected_reads + model.default_reads
    return {
        "scenario": f"{BASE_SCENARIO_NAME}_donation_shuffled",
        "seed": seed,
        "simulation_steps": steps,
        "partner_persistence_probability": float(cfg["partner_persistence_probability"]),
        "selection_temperature": float(cfg["selection_temperature"]),
        "rounds_per_pair_per_step": int(cfg["rounds_per_pair_per_step"]),
        "mean_cooperation_after_burn_in": _time_average(model.history, "mean_cooperation_rate"),
        "mean_ALLD_after_burn_in": _time_average(model.history, "ALLD_frequency"),
        "mean_reciprocal_after_burn_in": _time_average(model.history, "reciprocal_strategy_frequency"),
        "final_mean_cooperation_rate": coop,
        "final_ALLD_frequency": alld,
        "final_reciprocal_strategy_frequency": recip,
        "final_threshold_success": int(success),
        "default_read_fraction": model.default_reads / reads if reads else float("nan"),
    }


def _run(task: tuple[str, int]) -> dict[str, Any]:
    arm, seed = task
    if arm == "test":
        row = _run_one(DONATION_SCENARIO, seed)
    elif arm == "p0":
        row = _run_one(P0_SCENARIO, seed)
    elif arm == "shuffled":
        row = run_shuffled(seed)
    else:
        raise ValueError(arm)
    return {"arm": arm, **row}


ENDPOINT_FIELDS = ("final_mean_cooperation_rate", "final_reciprocal_strategy_frequency", "final_ALLD_frequency")


def validate(rows: list[dict[str, Any]]) -> None:
    """Every registered (arm, seed) once, with finite endpoints in [0, 1]; otherwise no verdict."""
    if any(type(r["seed"]) is not int for r in rows):
        raise RuntimeError("non-integer seed: no verdict")
    keys = sorted((r["arm"], r["seed"]) for r in rows)
    if keys != sorted((arm, seed) for arm in ARMS for seed in SEEDS):
        raise RuntimeError("runs missing or duplicated: no verdict")
    for r in rows:
        for field in ENDPOINT_FIELDS:
            v = float(r[field])
            if not (math.isfinite(v) and 0.0 <= v <= 1.0):
                raise RuntimeError(f"invalid endpoint {field}={v} in {r['arm']} seed {r['seed']}: no verdict")
        if type(r["final_threshold_success"]) is not int or r["final_threshold_success"] not in (0, 1):
            raise RuntimeError(f"invalid success flag in {r['arm']} seed {r['seed']}: no verdict")


def verdict(rows: list[dict[str, Any]]) -> tuple[bool, dict[str, int]]:
    validate(rows)
    counts = {arm: sum(int(r["final_threshold_success"]) for r in rows if r["arm"] == arm) for arm in ARMS}
    return counts["test"] >= TEST_PASS_MIN and counts["shuffled"] <= CONTROL_PASS_MAX, counts


def main() -> None:
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    inputs = [str(Path(__file__).resolve().parent.parent),  # the ladder: registration, rung 1 model, this rung
              "moran_models/nowak_mechanisms/direct_reciprocity/well_mixed"]  # base models, config, proof script
    dirty = subprocess.run(["git", "status", "--porcelain", "--", *inputs],
                           capture_output=True, text=True, check=True).stdout.strip()
    if dirty:
        raise RuntimeError(f"uncommitted changes in the run's inputs: commit before the registered run\n{dirty}")

    tasks = [(arm, seed) for arm in ARMS for seed in SEEDS]
    with Pool(PROCESSES) as pool:
        rows = pool.map(_run, tasks)
    met, counts = verdict(rows)  # raises before anything is written if a run is invalid

    fields = ["commit", "arm", "scenario", "seed", "simulation_steps", "partner_persistence_probability",
              "selection_temperature", "rounds_per_pair_per_step", "mean_cooperation_after_burn_in",
              "mean_ALLD_after_burn_in", "mean_reciprocal_after_burn_in", "final_mean_cooperation_rate",
              "final_ALLD_frequency", "final_reciprocal_strategy_frequency", "final_threshold_success",
              "default_read_fraction"]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "rung2_replicates.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n", restval="")
        writer.writeheader()
        for r in rows:
            writer.writerow({"commit": commit, **{k: v for k, v in r.items() if k in fields}})

    print(f"[rung2] commit {commit}")
    print(f"[rung2] wrote {out}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows) / n  # noqa: E731
        print(
            f"[rung2] {arm:8s} met {counts[arm]:3d}/{n}  final coop {mean('final_mean_cooperation_rate'):.3f}"
            f"  recip {mean('final_reciprocal_strategy_frequency'):.3f}  ALLD {mean('final_ALLD_frequency'):.3f}"
        )
    print(f"[rung2] verdict: {'MET' if met else 'NOT MET'} "
          f"(test {counts['test']} >= {TEST_PASS_MIN}, shuffled {counts['shuffled']} <= {CONTROL_PASS_MAX}; "
          f"p0 reported: {counts['p0']})")


if __name__ == "__main__":
    main()
