#!/usr/bin/env python3
"""Rung 0 of the direct-reciprocity ladder: reproduce the Moran base.

Runs scenario `coop_majority_no_allc` of the existing proof script, unchanged, for the
registered seeds 0-99, and compares every replicate with the recorded 2026-05-02 file.
Pre-registration: ../README.md, section "Rung 0".

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung0_base.run
"""

from __future__ import annotations

import csv
import subprocess
from multiprocessing import Pool
from pathlib import Path

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.utils.proof_stability_vs_invasion import (
    SCENARIOS,
    _run_one,
)

SCENARIO_NAME = "coop_majority_no_allc"
SEEDS = list(range(100))
PASS_COUNT = 95  # registered: met if >= 95/100 runs meet all three endpoints
PROCESSES = 16
RECORDED = Path(
    "moran_models/nowak_mechanisms/direct_reciprocity/well_mixed/data/"
    "direct_reciprocity_stability_vs_invasion_20260502_202922_replicates.csv"
)
OUT_DIR = Path(__file__).resolve().parent / "data"
COMPARED_FIELDS = (
    "final_mean_cooperation_rate",
    "final_reciprocal_strategy_frequency",
    "final_ALLD_frequency",
    "final_threshold_success",
)

SCENARIO = next(s for s in SCENARIOS if s["scenario"] == SCENARIO_NAME)


def _run(seed: int) -> dict:
    return _run_one(SCENARIO, seed)


def _recorded_rows() -> dict[int, dict[str, str]]:
    with RECORDED.open(encoding="utf-8") as f:
        return {int(r["seed"]): r for r in csv.DictReader(f) if r["scenario"] == SCENARIO_NAME}


def main() -> None:
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    with Pool(PROCESSES) as pool:
        rows = pool.map(_run, SEEDS)

    if len(rows) != len(SEEDS):
        raise RuntimeError("missing runs: no verdict")

    recorded = _recorded_rows()
    mismatches = []
    for row in rows:
        ref = recorded[int(row["seed"])]
        for field in COMPARED_FIELDS:
            if abs(float(row[field]) - float(ref[field])) > 1e-12:
                mismatches.append((row["seed"], field, row[field], ref[field]))

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "rung0_replicates.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["commit", *rows[0].keys()], lineterminator="\n")
        writer.writeheader()
        writer.writerows({"commit": commit, **r} for r in rows)

    successes = sum(int(r["final_threshold_success"]) for r in rows)
    print(f"[rung0] commit {commit}")
    print(f"[rung0] wrote {out}")
    print(f"[rung0] endpoints met: {successes}/{len(rows)} (registered bar {PASS_COUNT})")
    print(f"[rung0] verdict: {'MET' if successes >= PASS_COUNT else 'NOT MET'}")
    print(f"[rung0] replicate mismatches against recorded file: {len(mismatches)}")
    for m in mismatches[:10]:
        print("   ", m)


if __name__ == "__main__":
    main()
