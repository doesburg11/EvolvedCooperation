#!/usr/bin/env python3
"""Rung 8b of the direct-reciprocity ladder: lumpy food on top of rung 8a.

Pre-registration: ../README.md, section "Rung 8b" (agreed 2026-12-03). Rung 8a's configuration (N = 2,000,
50,000 steps, b = 1.5, c = 0.5, e = 0.05, mu = 0.01, M = 5, y = 1, delta = 0.01, kappa = 100, F = 2,000 random
food units per step) plus `catch_size` = 20, seeds 1100-1199, four arms:

- test:          `LumpyFoodBirthCostStoreFailedHelpAsyncModel` (model.py);
- shuffled:      `LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel` (model.py);
- p0:            the test arm with partner_persistence_probability = 0 (reported, no bar);
- unconditional: the test arm starting from 100% ALLC (reported, no bar).

The full scientific configuration of each arm is frozen below (`FROZEN`): rung 8a's literal (at its run commit
15fbb28) plus the key. The run stops before simulating if any arm's effective configuration or class differs, and
every row records its class and a configuration fingerprint, checked in validation.

Outputs: `data/rung8b_replicates.csv` (one row per run; the gift-store moments are in it) and
`data/rung8b_row_log.jsonl` (per row: the 42 x 42 joint histogram of donor and recipient stores at gifts and the
thinned post-replacement strategy shares at steps 1,000, ..., 50,000). Both are written only for a complete, valid
set; `data/rung8b_partial.jsonl` is provisional.

Met if the test arm meets all three endpoints in >= 80/100 runs and the shuffled control in <= 20/100.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8b_lumpy_food.run
"""

from __future__ import annotations

import json
import math
import os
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
from ..rung8a_food import run as rung8a
from .model import (
    BIN_TOP,
    BIN_WIDTH,
    HISTORY_EVERY,
    N_BINS,
    store_bins,
    LumpyFoodBirthCostStoreFailedHelpAsyncModel,
    LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel,
)

N_SITES = rung8a.N_SITES
STEPS = rung8a.STEPS
CATCH_SIZE = 20
SETUP_CHECK_N = 20  # reduced N for the setup check's model build (L must divide F = N y)
COOP_MIN, RECIP_MIN, ALLD_MAX = 0.60, 0.50, 0.25
SEEDS = list(range(1100, 1200))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("test", "shuffled", "p0", "unconditional")
ENDPOINT_FIELDS = rung6b.ENDPOINT_FIELDS
SHARE_FIELDS = rung6b.SHARE_FIELDS
ALLC_DOOR = rung8a.ALLC_DOOR
LOG_KEYS = ("gift_store_histogram", "share_history")  # per-row log only, not in the CSV
HISTORY_STEPS = list(range(HISTORY_EVERY, STEPS + 1, HISTORY_EVERY))

ARM_CLASS = {"test": LumpyFoodBirthCostStoreFailedHelpAsyncModel,
             "shuffled": LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel,
             "p0": LumpyFoodBirthCostStoreFailedHelpAsyncModel,
             "unconditional": LumpyFoodBirthCostStoreFailedHelpAsyncModel}
REGISTERED_CLASS = {"test": "LumpyFoodBirthCostStoreFailedHelpAsyncModel",
                    "shuffled": "LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel",
                    "p0": "LumpyFoodBirthCostStoreFailedHelpAsyncModel",
                    "unconditional": "LumpyFoodBirthCostStoreFailedHelpAsyncModel"}

# Rung 8a's frozen literal at 15fbb28 (its run commit's code), written out, plus the catch size.
_FROZEN_TEST: dict[str, Any] = {
    "action_error_probability": 0.0,
    "base_fitness": 1.0,
    "baseline_income": 1.0,
    "birth_cost": 100.0,
    "catch_size": CATCH_SIZE,
    "failed_help_probability": 0.05,
    "food_distribution": "random",
    "food_per_step": 2000,
    "foothold_strategy_frequencies": {"GTFT": 0.33, "TFT": 0.34, "WSLS": 0.33},
    "gtft_forgiveness_probability": 0.25,
    "initial_lineage_count": 18,
    "initial_strategy_frequencies": {"ALLC": 0.0, "ALLD": 0.05, "GTFT": 0.36, "TFT": 0.32, "WSLS": 0.27},
    "initial_strategy_layout": "random",
    "memory_capacity": 5,
    "memory_enabled": True,
    "mutation_rate": 0.01,
    "n_sites": 2000,
    "normalize_payoff_by_interactions": False,
    "partner_persistence_probability": 0.9,
    "punishment_payoff": 0.0,
    "reset_memory_on_replacement": True,
    "reward_payoff": 1.0,
    "rounds_per_pair_per_step": 3,
    "selection_temperature": 1.0,
    "simulation_steps": 50_000,
    "small_reciprocal_foothold_frequency": 0.05,
    "store_leak": 0.01,
    "sucker_payoff": -0.5,
    "temptation_payoff": 1.5,
    "wsls_aspiration_payoff": 1.0,
}
FROZEN = {
    "test": _FROZEN_TEST,
    "shuffled": _FROZEN_TEST,
    "p0": {**_FROZEN_TEST, "partner_persistence_probability": 0.0},
    "unconditional": {**_FROZEN_TEST, "initial_strategy_frequencies": dict(rung8a.UNCONDITIONAL_START)},
}

scientific = rung6b.scientific
fingerprint = rung6b.fingerprint
meets_endpoints = rung6b.meets_endpoints
_unit = rung6b._unit
_finite = rung7b._finite

REGISTERED = {
    arm: {
        "mutation_rate": 0.01,
        "failed_help_probability": 0.05,
        "partner_persistence_probability": FROZEN[arm]["partner_persistence_probability"],
        "simulation_steps": STEPS,
        "n_sites": N_SITES,
        "memory_capacity": 5,
        "baseline_income": 1.0,
        "store_leak": 0.01,
        "birth_cost": 100.0,
        "food_per_step": 2000,
        "food_distribution": "random",
        "catch_size": CATCH_SIZE,
        "model_class": REGISTERED_CLASS[arm],
        "config_fingerprint": fingerprint(FROZEN[arm]),
    }
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    """Built along rung 8a's path (at a reduced N the food total is N x y), plus the catch size."""
    cfg = rung8a.model_config(arm, seed, steps, n_sites)
    cfg["catch_size"] = CATCH_SIZE
    return cfg


def check_setup() -> None:
    """Stop before any simulation if an arm's class, effective configuration, the adjustment age or the endpoints
    differ from the registration."""
    registered_objects = {
        "LumpyFoodBirthCostStoreFailedHelpAsyncModel": LumpyFoodBirthCostStoreFailedHelpAsyncModel,
        "LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel": LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel,
    }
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
        model = ARM_CLASS[arm](model_config(arm, SEEDS[0], steps=1, n_sites=SETUP_CHECK_N))
        if model.young_age != rung7a.YOUNG_AGE:
            raise RuntimeError(f"{arm}: adjustment age {model.young_age} is not the registered {rung7a.YOUNG_AGE}")


def gift_store_diagnostics(model) -> dict[str, Any]:
    """CSV fields for the stores at gifts (min and max empty without a gift)."""
    any_gift = model.gift_count > 0
    return {
        "gift_store_count": int(model.gift_count),
        "gift_store_donor_sum": float(model.gift_donor_sum),
        "gift_store_recipient_sum": float(model.gift_recipient_sum),
        "gift_store_donor_sq_sum": float(model.gift_donor_sq_sum),
        "gift_store_recipient_sq_sum": float(model.gift_recipient_sq_sum),
        "gift_store_product_sum": float(model.gift_product_sum),
        "gift_store_outside_count": int(model.gift_outside_count),
        "gift_store_donor_min": float(model.gift_donor_min) if any_gift else "",
        "gift_store_donor_max": float(model.gift_donor_max) if any_gift else "",
        "gift_store_recipient_min": float(model.gift_recipient_min) if any_gift else "",
        "gift_store_recipient_max": float(model.gift_recipient_max) if any_gift else "",
    }


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    """Rung 8a's row with the catch size and the gift-store moments, plus the two per-row log entries."""
    cfg = model_config(arm, seed, steps, n_sites)
    cls = ARM_CLASS[arm]
    model = cls(cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()

    final = model.history[-1]  # recorded before the last replacement, as in rungs 0-8a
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
        "catch_size": int(cfg["catch_size"]),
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
        **rung6b.crossing_diagnostics(allc_series, alld_series),
        "realized_failure_rate": model.failed_gives / model.intended_gives if model.intended_gives else float("nan"),
        "default_read_fraction": "",
        **rung6b.memory_diagnostics(model, steps),
        **rung7a.store_diagnostics(model),
        **rung7b.birth_diagnostics(model),
        **rung8a.food_diagnostics(model, steps),
        **gift_store_diagnostics(model),
    }
    if arm == "shuffled":
        reads = model.redirected_reads + model.default_reads
        row["default_read_fraction"] = model.default_reads / reads if reads else float("nan")
    row["gift_store_histogram"] = model.gift_histogram.tolist()
    row["share_history"] = [[step, shares] for step, shares in model.share_history]
    return row


def _run(task: tuple[str, int]) -> dict[str, Any]:
    started = time.time()
    row = run_arm(*task)
    row["wall_seconds"] = round(time.time() - started, 1)
    return row


def validate(rows: list[dict[str, Any]]) -> None:
    """Rung 8a's checks with rung 8b's registered values, plus the catch size, the gift stores and the thinned
    history; else no verdict."""
    if any(type(r["seed"]) is not int for r in rows):
        raise RuntimeError("non-integer seed: no verdict")
    if sorted((r["arm"], r["seed"]) for r in rows) != sorted((a, s) for a in ARMS for s in SEEDS):
        raise RuntimeError("runs missing or duplicated: no verdict")
    for r in rows:
        where = f"{r['arm']} seed {r['seed']}"
        missing = sorted({*REGISTERED[r["arm"]], *LOG_KEYS, *GIFT_SUM_FIELDS, *GIFT_EXTREME_FIELDS,
                          "gift_store_count", "gift_store_outside_count"} - r.keys())
        if missing:
            raise RuntimeError(f"fields {missing} missing in {where}: no verdict")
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
        validate_lumpy_food(r, where, STEPS)
        validate_gift_stores(r, where)
        validate_share_history(r, where, STEPS)
        flag = r["final_threshold_success"]
        if type(flag) is not int or flag not in (0, 1):
            raise RuntimeError(f"invalid success flag in {where}: no verdict")
        if flag != int(meets_endpoints(*(float(r[f]) for f in ENDPOINT_FIELDS))):
            raise RuntimeError(f"success flag contradicts endpoints in {where}: no verdict")


def validate_lumpy_food(r: dict[str, Any], where: str, steps: int) -> None:
    """Rung 8a's food checks, with sum food^2 >= L x F x steps and food units per strategy multiples of L."""
    rung8a.validate_food(r, where, steps)
    catch = r["catch_size"]
    if type(catch) is not int or catch <= 0 or r["food_per_step"] % catch:
        raise RuntimeError(f"invalid catch_size={catch!r} in {where}: no verdict")
    for name in STRATEGY_NAMES:
        if r[f"food_units_{name}"] % catch:
            raise RuntimeError(f"food_units_{name} is not a multiple of the catch size in {where}: no verdict")
    if r["food_squared_sum"] < catch * r["food_per_step"] * steps or r["food_squared_sum"] % (catch * catch):
        raise RuntimeError(f"food_squared_sum is inconsistent with catches of {catch} in {where}: no verdict")


GIFT_SUM_FIELDS = ("gift_store_donor_sum", "gift_store_recipient_sum", "gift_store_donor_sq_sum",
                   "gift_store_recipient_sq_sum", "gift_store_product_sum")
GIFT_EXTREME_FIELDS = ("gift_store_donor_min", "gift_store_donor_max", "gift_store_recipient_min",
                       "gift_store_recipient_max")


def validate_gift_stores(r: dict[str, Any], where: str) -> None:
    count, outside = r["gift_store_count"], r["gift_store_outside_count"]
    if type(count) is not int or count < 0 or count != sum(r[f"gives_{name}"] for name in STRATEGY_NAMES):
        raise RuntimeError(f"gift_store_count={count!r} differs from the executed gives in {where}: no verdict")
    if type(outside) is not int or not 0 <= outside <= count:
        raise RuntimeError(f"invalid gift_store_outside_count={outside!r} in {where}: no verdict")
    for field in GIFT_SUM_FIELDS:
        if not (type(r[field]) is float and _finite(r[field])):
            raise RuntimeError(f"invalid {field}={r[field]!r} in {where}: no verdict")
    if r["gift_store_donor_sq_sum"] < 0.0 or r["gift_store_recipient_sq_sum"] < 0.0:
        raise RuntimeError(f"negative sum of squares in {where}: no verdict")
    if count == 0:
        if any(r[f] != 0.0 for f in GIFT_SUM_FIELDS) or any(r[f] != "" for f in GIFT_EXTREME_FIELDS):
            raise RuntimeError(f"gift-store sums or extremes without a gift in {where}: no verdict")
    else:
        if not all(type(r[f]) is float and _finite(r[f]) for f in GIFT_EXTREME_FIELDS):
            raise RuntimeError(f"invalid gift-store extremes in {where}: no verdict")
        lo_d, hi_d, lo_r, hi_r = (r[f] for f in GIFT_EXTREME_FIELDS)
        if lo_d > hi_d or lo_r > hi_r:
            raise RuntimeError(f"gift-store minimum above maximum in {where}: no verdict")
        tol = 1e-9 * max(1.0, abs(lo_d), abs(hi_d), abs(lo_r), abs(hi_r))
        mean_d, mean_r = r["gift_store_donor_sum"] / count, r["gift_store_recipient_sum"] / count
        if not (lo_d - tol <= mean_d <= hi_d + tol and lo_r - tol <= mean_r <= hi_r + tol):
            raise RuntimeError(f"gift-store mean outside its extremes in {where}: no verdict")
        if (outside > 0) != (lo_d < 0.0 or hi_d >= BIN_TOP or lo_r < 0.0 or hi_r >= BIN_TOP):
            raise RuntimeError(f"outside count contradicts the extremes in {where}: no verdict")
        sq_d, sq_r, prod = (r[f] for f in GIFT_SUM_FIELDS[2:])
        big = max(abs(lo_d), abs(hi_d), abs(lo_r), abs(hi_r), 1.0)
        tol2 = 1e-9 * count * big * big
        if sq_d < r["gift_store_donor_sum"] ** 2 / count - tol2 or sq_r < r["gift_store_recipient_sum"] ** 2 / count \
                - tol2:
            raise RuntimeError(f"sum of squares below (sum)^2 / count in {where}: no verdict")
        if sq_d > count * max(lo_d * lo_d, hi_d * hi_d) + tol2 or sq_r > count * max(lo_r * lo_r, hi_r * hi_r) + tol2:
            raise RuntimeError(f"sum of squares above count x (largest |store|)^2 in {where}: no verdict")
        if abs(prod) > math.sqrt(sq_d * sq_r) + tol2:
            raise RuntimeError(f"product sum violates Cauchy-Schwarz in {where}: no verdict")
    hist = r["gift_store_histogram"]
    if not (isinstance(hist, list) and len(hist) == N_BINS
            and all(isinstance(row, list) and len(row) == N_BINS for row in hist)):
        raise RuntimeError(f"gift-store histogram is not {N_BINS} x {N_BINS} in {where}: no verdict")
    cells = [c for row in hist for c in row]
    if any(type(c) is not int or c < 0 for c in cells):
        raise RuntimeError(f"gift-store histogram has invalid counts in {where}: no verdict")
    if sum(cells) != count:
        raise RuntimeError(f"gift-store histogram does not add up to the count in {where}: no verdict")
    edge = N_BINS - 1
    overflow = sum(hist[i][j] for i in range(N_BINS) for j in range(N_BINS) if i in (0, edge) or j in (0, edge))
    if overflow != outside:
        raise RuntimeError(f"histogram overflow cells differ from the outside count in {where}: no verdict")
    if count:
        _check_histogram_bounds(r, hist, lo_d, hi_d, lo_r, hi_r, where)


def _bin_intervals(lo: float, hi: float) -> list[tuple[float, float]]:
    """Closed store interval per bin, the overflow bins bounded by the extremes."""
    out = [(lo, 0.0)]
    out += [((k - 1) * BIN_WIDTH, k * BIN_WIDTH) for k in range(1, N_BINS - 1)]
    out.append((BIN_TOP, hi))
    return [(max(a, lo), min(b, hi)) for a, b in out]


def _square_range(a: float, b: float) -> tuple[float, float]:
    return (0.0 if a <= 0.0 <= b else min(a * a, b * b)), max(a * a, b * b)


def _check_histogram_bounds(r: dict[str, Any], hist: list[list[int]], lo_d: float, hi_d: float, lo_r: float,
                            hi_r: float, where: str) -> None:
    """The occupied bins span exactly the extremes' bins, and each moment lies between the sums of its per-bin
    (sums and squares) or per-cell (product) lower and upper bounds."""
    rows, cols = [sum(row) for row in hist], [sum(col) for col in zip(*hist)]
    iv_d, iv_r = _bin_intervals(lo_d, hi_d), _bin_intervals(lo_r, hi_r)
    for name, counts, lo, hi in (("donor", rows, lo_d, hi_d), ("recipient", cols, lo_r, hi_r)):
        occupied = [k for k, c in enumerate(counts) if c]
        if [occupied[0], occupied[-1]] != [int(b) for b in store_bins(np.array([lo, hi]))]:
            raise RuntimeError(f"{name} histogram bins contradict the extremes in {where}: no verdict")
    bounds = {f: [0.0, 0.0] for f in GIFT_SUM_FIELDS}
    for name, counts, iv in (("donor", rows, iv_d), ("recipient", cols, iv_r)):
        for k, c in enumerate(counts):
            if c:
                a, b = iv[k]
                q_lo, q_hi = _square_range(a, b)
                bounds[f"gift_store_{name}_sum"][0] += c * a
                bounds[f"gift_store_{name}_sum"][1] += c * b
                bounds[f"gift_store_{name}_sq_sum"][0] += c * q_lo
                bounds[f"gift_store_{name}_sq_sum"][1] += c * q_hi
    for i, row in enumerate(hist):
        for j, c in enumerate(row):
            if c:
                corners = [x * y for x in iv_d[i] for y in iv_r[j]]  # a product is bilinear: extremes at corners
                bounds["gift_store_product_sum"][0] += c * min(corners)
                bounds["gift_store_product_sum"][1] += c * max(corners)
    for field, (lower, upper) in bounds.items():
        tol = 1e-9 * max(1.0, abs(lower), abs(upper))
        if not lower - tol <= r[field] <= upper + tol:
            raise RuntimeError(f"{field}={r[field]!r} outside the histogram's bounds [{lower}, {upper}] in {where}: "
                               "no verdict")


def validate_share_history(r: dict[str, Any], where: str, steps: int) -> None:
    history = r["share_history"]
    expected = list(range(HISTORY_EVERY, steps + 1, HISTORY_EVERY))
    if not isinstance(history, list) or [entry[0] if isinstance(entry, list) and len(entry) == 2 else None
                                         for entry in history] != expected:
        raise RuntimeError(f"thinned history steps are not {HISTORY_EVERY}, ..., {steps} in {where}: no verdict")
    for step, shares in history:
        if type(step) is not int or not isinstance(shares, list) or len(shares) != len(STRATEGY_NAMES) \
                or not all(_unit(x) for x in shares) or not math.isclose(sum(shares), 1.0, abs_tol=1e-9):
            raise RuntimeError(f"invalid thinned shares at step {step} in {where}: no verdict")


def verdict(rows: list[dict[str, Any]]) -> tuple[bool, dict[str, int]]:
    validate(rows)
    counts = {arm: sum(r["final_threshold_success"] for r in rows if r["arm"] == arm) for arm in ARMS}
    return counts["test"] >= TEST_PASS_MIN and counts["shuffled"] <= CONTROL_PASS_MAX, counts


def registered_tasks() -> list[tuple[str, int]]:
    """Every (arm, seed) once; the slow arms first, so the pool ends with short tasks."""
    return [(arm, seed) for arm in ("shuffled", "unconditional", "test", "p0") for seed in SEEDS]


def _write_row_log_atomically(rows: list[dict[str, Any]], commit: str, out: Path) -> None:
    tmp = out.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({"commit": commit, "arm": r["arm"], "seed": r["seed"],
                                **{k: r[k] for k in LOG_KEYS}}) + "\n")
    os.replace(tmp, out)


def run_all(imap, commit: str, out_dir: Path) -> tuple[bool, dict[str, int], list[dict[str, Any]]]:
    """Pre-run check, all registered tasks through `imap(_run, tasks)`, each finished row appended to a
    provisional JSON-lines file, then the verdict, the final CSV and the per-row log (only for a complete, valid
    set)."""
    check_setup()
    tasks = registered_tasks()
    out_dir.mkdir(parents=True, exist_ok=True)
    partial = out_dir / "rung8b_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            print(f"[rung8b] {len(rows):3d}/{len(tasks)} {row['arm']:13s} seed {row['seed']} "
                  f"met {row['final_threshold_success']} ({row['wall_seconds']:.0f} s; "
                  f"elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, counts = verdict(rows)  # raises before any output is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    _write_row_log_atomically(rows, commit, out_dir / "rung8b_row_log.jsonl")
    rung6b._write_csv_atomically([{k: v for k, v in r.items() if k not in LOG_KEYS} for r in rows], commit,
                                 out_dir / "rung8b_replicates.csv")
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

    print(f"[rung8b] commit {commit}")
    print(f"[rung8b] wrote {OUT_DIR / 'rung8b_replicates.csv'} and {OUT_DIR / 'rung8b_row_log.jsonl'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows if r[k] != "") / n  # noqa: E731
        print(
            f"[rung8b] {arm:13s} met {counts[arm]:3d}/{n}  coop {mean('final_mean_cooperation_rate'):.3f}"
            f"  recip {mean('final_reciprocal_strategy_frequency'):.3f}  ALLD {mean('final_ALLD_frequency'):.3f}"
            f"  ALLC {mean('final_ALLC_frequency'):.3f}  TFT {mean('final_TFT_frequency'):.3f}"
            f"  GTFT {mean('final_GTFT_frequency'):.3f}  WSLS {mean('final_WSLS_frequency'):.3f}"
            f"  barred {mean('barred_share_all'):.3f} (late {mean('barred_share_late_all'):.3f})"
            f"  food var {mean('food_variance'):.3f}"
        )
    print(f"[rung8b] verdict: {'MET' if met else 'NOT MET'} "
          f"(test {counts['test']} >= {TEST_PASS_MIN}, shuffled {counts['shuffled']} <= {CONTROL_PASS_MAX}; "
          f"p0 reported: {counts['p0']}; unconditional reported: {counts['unconditional']})")


if __name__ == "__main__":
    main()
