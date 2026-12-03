#!/usr/bin/env python3
"""Rung 9a of the direct-reciprocity ladder: starvation on top of rung 8b.

Pre-registration: ../README.md, section "Rung 9a" (agreed 2026-12-03). Rung 8b's configuration (N = 2,000,
50,000 steps, b = 1.5, c = 0.5, e = 0.05, mu = 0.01, M = 5, y = 1, delta = 0.01, kappa = 100, F = 2,000 food units
per step in catches of L = 20) plus `starvation_line` and `eligibility_margin`, seeds 1200-1299, six arms:

- test:                 `StarvationLumpyFoodFailedHelpAsyncModel`, sigma = 25, m = 25;
- shuffled:             `StarvationLumpyFoodShuffledFailedHelpAsyncModel`, sigma = 25, m = 25;
- p0:                   the test arm with partner_persistence_probability = 0 (reported, no bar);
- unconditional:        the test arm starting from 100% ALLC (reported, no bar);
- margin_only_test:     the test class with sigma = None, m = 25 (reported, no bar);
- margin_only_shuffled: the shuffled class with sigma = None, m = 25 (reported, no bar).

The full scientific configuration of each arm is frozen below (`FROZEN`): rung 8b's literal (at its run commit
f6492db) plus the two keys. The run stops before simulating if any arm's effective configuration or class differs,
and every row records its class and a configuration fingerprint, checked in validation.

Outputs: `data/rung9a_replicates.csv` and `data/rung9a_row_log.jsonl` (as rung 8b's), written only for a complete,
valid set; `data/rung9a_partial.jsonl` is provisional.

Met if the test arm meets all three endpoints in >= 80/100 runs and the shuffled control in <= 20/100.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9a_starvation.run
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
from ..rung8b_lumpy_food import run as rung8b
from .model import StarvationLumpyFoodFailedHelpAsyncModel, StarvationLumpyFoodShuffledFailedHelpAsyncModel

N_SITES = rung8b.N_SITES
STEPS = rung8b.STEPS
STARVATION_LINE = 25.0
ELIGIBILITY_MARGIN = 25.0
SETUP_CHECK_N = rung8b.SETUP_CHECK_N
COOP_MIN, RECIP_MIN, ALLD_MAX = 0.60, 0.50, 0.25
SEEDS = list(range(1200, 1300))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("test", "shuffled", "p0", "unconditional", "margin_only_test", "margin_only_shuffled")
SHUFFLED_ARMS = ("shuffled", "margin_only_shuffled")
BASE_ARM = {"test": "test", "shuffled": "shuffled", "p0": "p0", "unconditional": "unconditional",
            "margin_only_test": "test", "margin_only_shuffled": "shuffled"}
ARM_SIGMA = {arm: (None if arm.startswith("margin_only") else 25.0) for arm in ARMS}  # registered values, literal
ENDPOINT_FIELDS = rung6b.ENDPOINT_FIELDS
SHARE_FIELDS = rung6b.SHARE_FIELDS
ALLC_DOOR = rung8b.ALLC_DOOR
LOG_KEYS = rung8b.LOG_KEYS
YOUNG_AGE = rung7a.YOUNG_AGE

ARM_CLASS = {arm: (StarvationLumpyFoodShuffledFailedHelpAsyncModel if arm in SHUFFLED_ARMS
                   else StarvationLumpyFoodFailedHelpAsyncModel) for arm in ARMS}
REGISTERED_CLASS = {arm: ("StarvationLumpyFoodShuffledFailedHelpAsyncModel" if arm in SHUFFLED_ARMS
                          else "StarvationLumpyFoodFailedHelpAsyncModel") for arm in ARMS}

# Rung 8b's frozen literal at f6492db (its run commit's code), written out, plus the two keys (literal values, not
# the constants above, so that a change of the constants is caught by the pre-run check).
_FROZEN_TEST: dict[str, Any] = {
    "action_error_probability": 0.0,
    "base_fitness": 1.0,
    "baseline_income": 1.0,
    "birth_cost": 100.0,
    "catch_size": 20,
    "eligibility_margin": 25.0,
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
    "starvation_line": 25.0,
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
    "margin_only_test": {**_FROZEN_TEST, "starvation_line": None},
    "margin_only_shuffled": {**_FROZEN_TEST, "starvation_line": None},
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
        "catch_size": 20,
        "starvation_line": ARM_SIGMA[arm],
        "eligibility_margin": 25.0,
        "model_class": REGISTERED_CLASS[arm],
        "config_fingerprint": fingerprint(FROZEN[arm]),
    }
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    """Built along rung 8b's path for the arm's base arm, plus the two keys."""
    cfg = rung8b.model_config(BASE_ARM[arm], seed, steps, n_sites)
    cfg["starvation_line"] = None if arm.startswith("margin_only") else STARVATION_LINE
    cfg["eligibility_margin"] = ELIGIBILITY_MARGIN
    return cfg


def check_setup() -> None:
    """Stop before any simulation if an arm's class, effective configuration, the adjustment age or the endpoints
    differ from the registration."""
    registered_objects = {
        "StarvationLumpyFoodFailedHelpAsyncModel": StarvationLumpyFoodFailedHelpAsyncModel,
        "StarvationLumpyFoodShuffledFailedHelpAsyncModel": StarvationLumpyFoodShuffledFailedHelpAsyncModel,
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
        if model.young_age != YOUNG_AGE:
            raise RuntimeError(f"{arm}: adjustment age {model.young_age} is not the registered {YOUNG_AGE}: no run")


def starvation_diagnostics(model, steps: int) -> dict[str, Any]:
    """Starvation, refill and mutation counters (strategy at death; refill parent strategy)."""
    starved = int(model.starved_by_strategy.sum())
    out: dict[str, Any] = {f"starved_{name}": int(model.starved_by_strategy[i]) for i, name in enumerate(STRATEGY_NAMES)}
    out.update({
        "starved_total": starved,
        "starved_negative_balance": int(model.starved_negative_balance),
        "starved_gave": int(model.starved_gave),
        "starvation_steps": int(model.starvation_steps),
        "final_step_starvations": int(model.last_step_starvations),
        "starved_mean_age": model.starved_age_sum / starved if starved else "",
        "starved_young_share": model.starved_young / starved if starved else "",
        "starvation_death_share": starved / (steps + starved),
        "realized_turnovers": (steps + starved) / model.n_sites,
        "refills_funded": int(model.refills_funded),
        "refills_unfunded": int(model.refills_unfunded),
        "refill_births": int(model.refill_births),
        "refill_mutations": int(model.refill_mutations),
        "usual_mutations": int(model.usual_mutations),
    })
    for i, name in enumerate(STRATEGY_NAMES):
        out[f"refills_parent_{name}"] = int(model.refills_by_parent_strategy[i])
    for sid, name in enumerate(STRATEGY_NAMES):
        steps_k = int(model.individual_steps[sid])
        out[f"starved_per_individual_step_{name}"] = (
            int(model.starved_by_strategy[sid]) / steps_k * model.n_sites if steps_k else "")
    return out


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    """Rung 8b's row with the two keys and the starvation diagnostics, plus the two per-row log entries."""
    cfg = model_config(arm, seed, steps, n_sites)
    cls = ARM_CLASS[arm]
    model = cls(cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()

    final = model.history[-1]  # recorded before the step's starvation and replacement, as in rungs 0-8b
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
        "starvation_line": None if cfg["starvation_line"] is None else float(cfg["starvation_line"]),
        "eligibility_margin": float(cfg["eligibility_margin"]),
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
        **rung8b.gift_store_diagnostics(model),
        **starvation_diagnostics(model, steps),
    }
    if arm in SHUFFLED_ARMS:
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


STARVATION_COUNT_FIELDS = (*(f"starved_{n}" for n in STRATEGY_NAMES), "starved_total", "starved_negative_balance",
                           "starved_gave", "starvation_steps", "final_step_starvations", "refills_funded",
                           "refills_unfunded", "refill_births", "refill_mutations", "usual_mutations",
                           *(f"refills_parent_{n}" for n in STRATEGY_NAMES))
STARVATION_FIELDS = (*STARVATION_COUNT_FIELDS, "starved_mean_age", "starved_young_share", "starvation_death_share",
                     "realized_turnovers", *(f"starved_per_individual_step_{n}" for n in STRATEGY_NAMES))


def validate(rows: list[dict[str, Any]]) -> None:
    """Rung 8b's checks with rung 9a's registered values (two inherited checks changed, see `validate_store` and
    `validate_births`), plus the starvation counters; else no verdict."""
    if any(type(r["seed"]) is not int for r in rows):
        raise RuntimeError("non-integer seed: no verdict")
    if sorted((r["arm"], r["seed"]) for r in rows) != sorted((a, s) for a in ARMS for s in SEEDS):
        raise RuntimeError("runs missing or duplicated: no verdict")
    for r in rows:
        where = f"{r['arm']} seed {r['seed']}"
        missing = sorted({*REGISTERED[r["arm"]], *LOG_KEYS, *rung8b.GIFT_SUM_FIELDS, *rung8b.GIFT_EXTREME_FIELDS,
                          "gift_store_count", "gift_store_outside_count", *STARVATION_FIELDS} - r.keys())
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
        # Rung 6b's memory check reads the arm name for the default-read field: shuffled-class arms as "shuffled".
        rung6b.validate_memory({**r, "arm": "shuffled" if r["arm"] in SHUFFLED_ARMS else "test"}, where, STEPS)
        validate_store(r, where, STEPS)
        validate_births(r, where, STEPS)
        rung8b.validate_lumpy_food(r, where, STEPS)
        rung8b.validate_gift_stores(r, where)
        rung8b.validate_share_history(r, where, STEPS)
        validate_starvation(r, where, STEPS)
        flag = r["final_threshold_success"]
        if type(flag) is not int or flag not in (0, 1):
            raise RuntimeError(f"invalid success flag in {where}: no verdict")
        if flag != int(meets_endpoints(*(float(r[f]) for f in ENDPOINT_FIELDS))):
            raise RuntimeError(f"success flag contradicts endpoints in {where}: no verdict")


def validate_store(r: dict[str, Any], where: str, steps: int) -> None:
    """Rung 7a's store checks, with the end-count bound 2 x (1 + starvations in the final step) (rung 7a: 2)."""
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
    final_starved = r["final_step_starvations"]
    if type(final_starved) is not int or final_starved < 0:
        raise RuntimeError(f"invalid final_step_starvations={final_starved!r} in {where}: no verdict")
    if sum(abs(a - b) for a, b in zip(end_counts, (pre_counts[n] for n in STRATEGY_NAMES))) > 2 * (1 + final_starved):
        raise RuntimeError(f"end counts differ from the last-step counts by more than the final step's replacements "
                           f"in {where}: no verdict")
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


def validate_births(r: dict[str, Any], where: str, steps: int) -> None:
    """Rung 7b's birth checks for the usual replacement, without its per-strategy check present draws ==
    individual-steps (refills can change strategies between the turns and the usual draw); the totals (both N x
    steps) are still checked."""
    categories = ("funded_births", "unfunded_births", "self_replacements_eligible", "self_replacements_fallback",
                  "no_eligible_draws", *(f"funded_births_{n}" for n in STRATEGY_NAMES),
                  *(f"{p}_{n}" for p in ("individual_steps", "gives", "received") for n in STRATEGY_NAMES))
    for field in categories:
        if type(r[field]) is not int or r[field] < 0:
            raise RuntimeError(f"invalid count {field}={r[field]!r} in {where}: no verdict")
    if r["funded_births"] + r["unfunded_births"] + r["self_replacements_eligible"] \
            + r["self_replacements_fallback"] != steps:
        raise RuntimeError(f"draw categories do not add up to the steps in {where}: no verdict")
    if r["no_eligible_draws"] != r["unfunded_births"] + r["self_replacements_fallback"]:
        raise RuntimeError(f"draws with nobody eligible != unfunded + fallback self-replacements in {where}: "
                           f"no verdict")
    if sum(r[f"funded_births_{n}"] for n in STRATEGY_NAMES) != r["funded_births"]:
        raise RuntimeError(f"funded births per strategy do not add up in {where}: no verdict")
    if sum(r[f"individual_steps_{n}"] for n in STRATEGY_NAMES) != N_SITES * steps:
        raise RuntimeError(f"individual-steps do not add up to N x steps in {where}: no verdict")
    if sum(r[f"gives_{n}"] for n in STRATEGY_NAMES) != sum(r[f"received_{n}"] for n in STRATEGY_NAMES):
        raise RuntimeError(f"gives and receipts differ in {where}: no verdict")
    for name in STRATEGY_NAMES:
        steps_k = r[f"individual_steps_{name}"]
        for prefix, unit, count in (("energy_given", rung7b.COST, "gives"),
                                    ("energy_received", rung7b.BENEFIT, "received")):
            value = r[f"{prefix}_per_individual_step_{name}"]
            if steps_k == 0:
                if value != "" or r[f"{count}_{name}"] != 0:
                    raise RuntimeError(f"{prefix} for absent {name} in {where}: no verdict")
            elif not (_finite(value) and math.isclose(value, unit * r[f"{count}_{name}"] / steps_k, rel_tol=1e-12)
                      and 0.0 <= value <= 3 * unit):
                raise RuntimeError(f"invalid {prefix} for {name} in {where}: no verdict")
    for name in STRATEGY_NAMES:
        steps_k, value = r[f"individual_steps_{name}"], r[f"gives_per_individual_step_{name}"]
        if (steps_k == 0 and value != "") or (steps_k > 0 and not (
                _finite(value) and math.isclose(value, r[f"gives_{name}"] / steps_k, rel_tol=1e-12)
                and 0.0 <= value <= 3.0)):
            raise RuntimeError(f"invalid gives_per_individual_step_{name}={value!r} in {where}: no verdict")
    late_window = min(steps, rung7b.LATE_WINDOW)
    for suffix, draws in (("", steps), ("late_", late_window)):
        for name in (*STRATEGY_NAMES, "all"):
            b, p = r[f"barred_draws_{suffix}{name}"], r[f"present_draws_{suffix}{name}"]
            value = r[f"barred_share_{suffix}{name}"]
            if type(b) is not int or type(p) is not int or not 0 <= b <= p:
                raise RuntimeError(f"invalid barred counts {suffix}{name} ({b!r}, {p!r}) in {where}: no verdict")
            if (p == 0 and value != "") or (p > 0 and not (_unit(value) and math.isclose(value, b / p,
                                                                                            rel_tol=1e-12))):
                raise RuntimeError(f"invalid barred_share_{suffix}{name}={value!r} in {where}: no verdict")
        for kind in ("barred", "present"):
            if sum(r[f"{kind}_draws_{suffix}{n}"] for n in STRATEGY_NAMES) != r[f"{kind}_draws_{suffix}all"]:
                raise RuntimeError(f"{kind} draws {suffix}per strategy do not add up in {where}: no verdict")
        if r[f"present_draws_{suffix}all"] != N_SITES * draws:
            raise RuntimeError(f"present draws {suffix}!= N x draws in {where}: no verdict")


def validate_starvation(r: dict[str, Any], where: str, steps: int) -> None:
    for field in STARVATION_COUNT_FIELDS:
        if type(r[field]) is not int or r[field] < 0:
            raise RuntimeError(f"invalid count {field}={r[field]!r} in {where}: no verdict")
    total = r["starved_total"]
    if sum(r[f"starved_{n}"] for n in STRATEGY_NAMES) != total:
        raise RuntimeError(f"starvations per strategy do not add up in {where}: no verdict")
    if r["refills_funded"] + r["refills_unfunded"] != total or r["refill_births"] != total:
        raise RuntimeError(f"refills differ from the starvation deaths in {where}: no verdict")
    if sum(r[f"refills_parent_{n}"] for n in STRATEGY_NAMES) != total:
        raise RuntimeError(f"refills per parent strategy do not add up in {where}: no verdict")
    if r["starvation_steps"] > min(total, steps) or r["final_step_starvations"] > total \
            or (total > 0) != (r["starvation_steps"] > 0):
        raise RuntimeError(f"invalid starvation step counts in {where}: no verdict")
    if r["starved_negative_balance"] > total or r["starved_gave"] > total:
        raise RuntimeError(f"more starvations with a negative balance or a give than starvations in {where}: "
                           f"no verdict")
    if r["refill_mutations"] > total or r["usual_mutations"] > steps:
        raise RuntimeError(f"more mutations than draws in {where}: no verdict")
    age, young = r["starved_mean_age"], r["starved_young_share"]
    if total == 0:
        if age != "" or young != "":
            raise RuntimeError(f"starvation ages present without a starvation in {where}: no verdict")
    elif not (_finite(age) and 0.0 <= age <= steps and _unit(young)):
        raise RuntimeError(f"invalid starvation ages in {where}: no verdict")
    if not math.isclose(r["starvation_death_share"], total / (steps + total), rel_tol=0.0, abs_tol=1e-12):
        raise RuntimeError(f"starvation_death_share contradicts the counts in {where}: no verdict")
    if not math.isclose(r["realized_turnovers"], (steps + total) / r["n_sites"], rel_tol=1e-12):
        raise RuntimeError(f"realized_turnovers contradicts the counts in {where}: no verdict")
    for name in STRATEGY_NAMES:
        steps_k, value = r[f"individual_steps_{name}"], r[f"starved_per_individual_step_{name}"]
        if (steps_k == 0 and value != "") or (steps_k > 0 and not (
                _finite(value) and math.isclose(value, r[f"starved_{name}"] / steps_k * r["n_sites"], rel_tol=1e-12))):
            raise RuntimeError(f"invalid starved_per_individual_step_{name}={value!r} in {where}: no verdict")
    if r["starvation_line"] is None and any(r[f] != 0 for f in STARVATION_COUNT_FIELDS if f != "usual_mutations"):
        raise RuntimeError(f"starvation counters in a margin-only arm in {where}: no verdict")


def verdict(rows: list[dict[str, Any]]) -> tuple[bool, dict[str, int]]:
    validate(rows)
    counts = {arm: sum(r["final_threshold_success"] for r in rows if r["arm"] == arm) for arm in ARMS}
    return counts["test"] >= TEST_PASS_MIN and counts["shuffled"] <= CONTROL_PASS_MAX, counts


def registered_tasks() -> list[tuple[str, int]]:
    """Every (arm, seed) once; the slow arms first, so the pool ends with short tasks."""
    order = ("shuffled", "margin_only_shuffled", "unconditional", "test", "margin_only_test", "p0")
    return [(arm, seed) for arm in order for seed in SEEDS]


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
    partial = out_dir / "rung9a_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            print(f"[rung9a] {len(rows):3d}/{len(tasks)} {row['arm']:20s} seed {row['seed']} "
                  f"met {row['final_threshold_success']} starved {row['starved_total']} ({row['wall_seconds']:.0f} s; "
                  f"elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, counts = verdict(rows)  # raises before any output is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    _write_row_log_atomically(rows, commit, out_dir / "rung9a_row_log.jsonl")
    rung6b._write_csv_atomically([{k: v for k, v in r.items() if k not in LOG_KEYS} for r in rows], commit,
                                 out_dir / "rung9a_replicates.csv")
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

    print(f"[rung9a] commit {commit}")
    print(f"[rung9a] wrote {OUT_DIR / 'rung9a_replicates.csv'} and {OUT_DIR / 'rung9a_row_log.jsonl'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows if r[k] != "") / n  # noqa: E731
        print(
            f"[rung9a] {arm:20s} met {counts[arm]:3d}/{n}  coop {mean('final_mean_cooperation_rate'):.3f}"
            f"  recip {mean('final_reciprocal_strategy_frequency'):.3f}  ALLD {mean('final_ALLD_frequency'):.3f}"
            f"  ALLC {mean('final_ALLC_frequency'):.3f}  TFT {mean('final_TFT_frequency'):.3f}"
            f"  GTFT {mean('final_GTFT_frequency'):.3f}  WSLS {mean('final_WSLS_frequency'):.3f}"
            f"  barred {mean('barred_share_all'):.3f} (late {mean('barred_share_late_all'):.3f})"
            f"  starved/step {mean('starved_total') / STEPS:.3f}"
        )
    print(f"[rung9a] verdict: {'MET' if met else 'NOT MET'} "
          f"(test {counts['test']} >= {TEST_PASS_MIN}, shuffled {counts['shuffled']} <= {CONTROL_PASS_MAX}; "
          + "; ".join(f"{arm} reported: {counts[arm]}" for arm in ARMS[2:]) + ")")


if __name__ == "__main__":
    main()
