#!/usr/bin/env python3
"""Rung 4 of the direct-reciprocity ladder: failed help (e = 0.05, C -> D only).

Pre-registration: ../README.md, section "Rung 4" (agreed 2026-12-01). Rung-3 settings (alternating donation game,
b = 1.5, c = 0.5, 6 turns per step), seeds 400-499, three arms:

- test:     `FailedHelpAsyncModel`;
- shuffled: `ShuffledFailedHelpAsyncModel`;
- p0:       the test arm with partner_persistence_probability = 0 (reported, no bar).

Met if the test arm meets all three endpoints in >= 80/100 runs and the shuffled control in <= 20/100.
Final TFT, GTFT and WSLS shares are reported from the same final history entry.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung4_failed_help.run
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
    SIMULATION_STEPS,
    _time_average,
)

from ..rung2_donation.run import DONATION_SCENARIO
from .model import FailedHelpAsyncModel, ShuffledFailedHelpAsyncModel

FAILED_HELP_PROBABILITY = 0.05
SEEDS = list(range(400, 500))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("test", "shuffled", "p0")
ENDPOINT_FIELDS = ("final_mean_cooperation_rate", "final_reciprocal_strategy_frequency", "final_ALLD_frequency")
SHARE_FIELDS = ("final_TFT_frequency", "final_GTFT_frequency", "final_WSLS_frequency")

_UPDATES = {**DONATION_SCENARIO["updates"], "failed_help_probability": FAILED_HELP_PROBABILITY}
ARM_SETUP = {
    "test": (FailedHelpAsyncModel, _UPDATES),
    "shuffled": (ShuffledFailedHelpAsyncModel, _UPDATES),
    "p0": (FailedHelpAsyncModel, {**_UPDATES, "partner_persistence_probability": 0.0}),
}


def model_config(arm: str, seed: int, steps: int = SIMULATION_STEPS) -> dict[str, Any]:
    cfg = dict(async_config)
    cfg.update(dict(ARM_SETUP[arm][1]))
    cfg.update({"random_seed": seed, "simulation_steps": steps, "summary_interval_steps": steps, "write_log": False})
    return cfg


def meets_endpoints(coop: float, recip: float, alld: float) -> bool:
    return (
        coop >= FINAL_COOPERATION_SUCCESS_THRESHOLD
        and recip >= FINAL_RECIPROCAL_SUCCESS_THRESHOLD
        and alld <= FINAL_ALLD_SUCCESS_THRESHOLD
    )


def run_arm(arm: str, seed: int, steps: int = SIMULATION_STEPS) -> dict[str, Any]:
    cfg = model_config(arm, seed, steps)
    model = ARM_SETUP[arm][0](cfg)
    for _ in range(steps):
        model.step()

    final = model.history[-1]  # recorded before the last replacement, as in rungs 0-3
    coop = float(final["mean_cooperation_rate"])
    recip = float(final["reciprocal_strategy_frequency"])
    alld = float(final["ALLD_frequency"])
    row = {
        "arm": arm,
        "seed": seed,
        "simulation_steps": steps,
        "partner_persistence_probability": float(cfg["partner_persistence_probability"]),
        "mean_cooperation_after_burn_in": _time_average(model.history, "mean_cooperation_rate"),
        "mean_ALLD_after_burn_in": _time_average(model.history, "ALLD_frequency"),
        "mean_reciprocal_after_burn_in": _time_average(model.history, "reciprocal_strategy_frequency"),
        "final_mean_cooperation_rate": coop,
        "final_ALLD_frequency": alld,
        "final_reciprocal_strategy_frequency": recip,
        "final_TFT_frequency": float(final["TFT_frequency"]),
        "final_GTFT_frequency": float(final["GTFT_frequency"]),
        "final_WSLS_frequency": float(final["WSLS_frequency"]),
        "final_threshold_success": int(meets_endpoints(coop, recip, alld)),
        "realized_failure_rate": model.failed_gives / model.intended_gives if model.intended_gives else float("nan"),
        "default_read_fraction": "",
    }
    if arm == "shuffled":
        reads = model.redirected_reads + model.default_reads
        row["default_read_fraction"] = model.default_reads / reads if reads else float("nan")
    return row


def _run(task: tuple[str, int]) -> dict[str, Any]:
    return run_arm(*task)


def validate(rows: list[dict[str, Any]]) -> None:
    """Every registered (arm, seed) once; finite endpoints and shares in [0, 1]; flags consistent; else no verdict."""
    if any(type(r["seed"]) is not int for r in rows):
        raise RuntimeError("non-integer seed: no verdict")
    if sorted((r["arm"], r["seed"]) for r in rows) != sorted((a, s) for a in ARMS for s in SEEDS):
        raise RuntimeError("runs missing or duplicated: no verdict")
    for r in rows:
        where = f"{r['arm']} seed {r['seed']}"
        for field in (*ENDPOINT_FIELDS, *SHARE_FIELDS):
            v = float(r[field])
            if not (math.isfinite(v) and 0.0 <= v <= 1.0):
                raise RuntimeError(f"invalid {field}={v} in {where}: no verdict")
        if not math.isclose(sum(float(r[f]) for f in SHARE_FIELDS), float(r["final_reciprocal_strategy_frequency"]),
                            abs_tol=1e-9):
            raise RuntimeError(f"strategy shares do not add up to the reciprocal share in {where}: no verdict")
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
    out = OUT_DIR / "rung4_replicates.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["commit", *rows[0].keys()], lineterminator="\n")
        writer.writeheader()
        writer.writerows({"commit": commit, **r} for r in rows)

    print(f"[rung4] commit {commit}")
    print(f"[rung4] wrote {out}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows) / n  # noqa: E731
        print(
            f"[rung4] {arm:8s} met {counts[arm]:3d}/{n}  coop {mean('final_mean_cooperation_rate'):.3f}"
            f"  recip {mean('final_reciprocal_strategy_frequency'):.3f}  ALLD {mean('final_ALLD_frequency'):.3f}"
            f"  TFT {mean('final_TFT_frequency'):.3f}  GTFT {mean('final_GTFT_frequency'):.3f}"
            f"  WSLS {mean('final_WSLS_frequency'):.3f}  failure rate {mean('realized_failure_rate'):.4f}"
        )
    print(f"[rung4] verdict: {'MET' if met else 'NOT MET'} "
          f"(test {counts['test']} >= {TEST_PASS_MIN}, shuffled {counts['shuffled']} <= {CONTROL_PASS_MAX}; "
          f"p0 reported: {counts['p0']})")


if __name__ == "__main__":
    main()
