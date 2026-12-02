#!/usr/bin/env python3
"""Rung 7b of the direct-reciprocity ladder: births that need energy (kappa = 100) on top of rung 7a.

Pre-registration: ../README.md, section "Rung 7b" (agreed 2026-12-02). Rung 7a's configuration (N = 2,000,
50,000 steps, b = 1.5, c = 0.5, e = 0.05, mu = 0.01, M = 5, y = 1, delta = 0.01) plus `birth_cost` = 100.0,
seeds 900-999, four arms:

- test:          `BirthCostStoreFailedHelpAsyncModel` (model.py);
- shuffled:      `BirthCostStoreShuffledFailedHelpAsyncModel` (model.py);
- p0:            the test arm with partner_persistence_probability = 0 (reported, no bar);
- unconditional: the test arm starting from 100% ALLC (reported, no bar).

The full scientific configuration of each arm is frozen below (`FROZEN`): rung 7a's literal plus the key (and the
unconditional arm's start). The run stops before simulating if any arm's effective configuration or class differs,
and every row records its class and a configuration fingerprint, checked in validation.

Met if the test arm meets all three endpoints in >= 80/100 runs and the shuffled control in <= 20/100.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung7b_birth_cost.run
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
from .model import LATE_WINDOW, BirthCostStoreFailedHelpAsyncModel, BirthCostStoreShuffledFailedHelpAsyncModel

N_SITES = 2000
STEPS = 50_000
MUTATION_RATE = 0.01
MEMORY_CAPACITY = 5
FAILED_HELP_PROBABILITY = 0.05
BASELINE_INCOME = 1.0
STORE_LEAK = 0.01
BIRTH_COST = 100.0
COST, BENEFIT = 0.5, 1.5  # c and b, for the donor-energy rates
ALLC_DOOR = 0.15
COOP_MIN, RECIP_MIN, ALLD_MAX = 0.60, 0.50, 0.25
SEEDS = list(range(900, 1000))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("test", "shuffled", "p0", "unconditional")
ENDPOINT_FIELDS = rung6b.ENDPOINT_FIELDS
SHARE_FIELDS = rung6b.SHARE_FIELDS
UNCONDITIONAL_START = {"ALLC": 1.0, "ALLD": 0.0, "GTFT": 0.0, "TFT": 0.0, "WSLS": 0.0}

ARM_CLASS = {"test": BirthCostStoreFailedHelpAsyncModel, "shuffled": BirthCostStoreShuffledFailedHelpAsyncModel,
             "p0": BirthCostStoreFailedHelpAsyncModel, "unconditional": BirthCostStoreFailedHelpAsyncModel}
REGISTERED_CLASS = {"test": "BirthCostStoreFailedHelpAsyncModel",
                    "shuffled": "BirthCostStoreShuffledFailedHelpAsyncModel",
                    "p0": "BirthCostStoreFailedHelpAsyncModel",
                    "unconditional": "BirthCostStoreFailedHelpAsyncModel"}

# Rung 7a's frozen literal at 7d9919b (its run commit's code), plus the birth cost.
_FROZEN_TEST: dict[str, Any] = {
    "action_error_probability": 0.0,
    "base_fitness": 1.0,
    "baseline_income": BASELINE_INCOME,
    "birth_cost": BIRTH_COST,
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
    "unconditional": {**_FROZEN_TEST, "initial_strategy_frequencies": UNCONDITIONAL_START},
}

scientific = rung6b.scientific
fingerprint = rung6b.fingerprint
meets_endpoints = rung6b.meets_endpoints
crossing_diagnostics = rung6b.crossing_diagnostics
memory_diagnostics = rung6b.memory_diagnostics
store_diagnostics = rung7a.store_diagnostics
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
        "birth_cost": BIRTH_COST,
        "model_class": REGISTERED_CLASS[arm],
        "config_fingerprint": fingerprint(FROZEN[arm]),
    }
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    """Built along rung 7a's path (the unconditional arm on the test arm's), plus the birth cost."""
    cfg = rung7a.model_config("test" if arm == "unconditional" else arm, seed, steps, n_sites)
    cfg["birth_cost"] = BIRTH_COST
    if arm == "unconditional":
        cfg["initial_strategy_frequencies"] = dict(UNCONDITIONAL_START)
    return cfg


def check_setup() -> None:
    """Stop before any simulation if an arm's class, effective configuration, the adjustment age or the endpoints
    differ from the registration."""
    registered_objects = {"BirthCostStoreFailedHelpAsyncModel": BirthCostStoreFailedHelpAsyncModel,
                          "BirthCostStoreShuffledFailedHelpAsyncModel": BirthCostStoreShuffledFailedHelpAsyncModel}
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


def _rate(numerator: int, denominator: int) -> Any:
    return numerator / denominator if denominator else ""


def birth_diagnostics(model) -> dict[str, Any]:
    """Draw categories, funded births per parent strategy, barred shares (run and last 10,000 steps), donor
    energy per strategy."""
    out: dict[str, Any] = {
        "funded_births": int(model.funded_births),
        "unfunded_births": int(model.unfunded_births),
        "self_replacements_eligible": int(model.self_replacements_eligible),
        "self_replacements_fallback": int(model.self_replacements_fallback),
        "no_eligible_draws": int(model.no_eligible_draws),
    }
    for suffix, barred, present in (("", model.barred_draws, model.present_draws),
                                    ("late_", model.barred_draws_late, model.present_draws_late)):
        for name, b, p in ((n, int(barred[i]), int(present[i])) for i, n in enumerate(STRATEGY_NAMES)):
            out[f"barred_draws_{suffix}{name}"] = b
            out[f"present_draws_{suffix}{name}"] = p
            out[f"barred_share_{suffix}{name}"] = _rate(b, p)
        out[f"barred_draws_{suffix}all"] = int(barred.sum())
        out[f"present_draws_{suffix}all"] = int(present.sum())
        out[f"barred_share_{suffix}all"] = _rate(int(barred.sum()), int(present.sum()))
    for sid, name in enumerate(STRATEGY_NAMES):
        steps_k = int(model.individual_steps[sid])
        out[f"funded_births_{name}"] = int(model.funded_by_strategy[sid])
        out[f"individual_steps_{name}"] = steps_k
        out[f"gives_per_individual_step_{name}"] = int(model.gives_by_strategy[sid]) / steps_k if steps_k else ""
        out[f"gives_{name}"] = int(model.gives_by_strategy[sid])
        out[f"received_{name}"] = int(model.received_by_strategy[sid])
        out[f"energy_given_per_individual_step_{name}"] = (
            COST * int(model.gives_by_strategy[sid]) / steps_k if steps_k else "")
        out[f"energy_received_per_individual_step_{name}"] = (
            BENEFIT * int(model.received_by_strategy[sid]) / steps_k if steps_k else "")
    return out


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    cfg = model_config(arm, seed, steps, n_sites)
    cls = ARM_CLASS[arm]
    model = cls(cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()

    final = model.history[-1]  # recorded before the last replacement, as in rungs 0-7a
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
    """Rung 7a's checks with rung 7b's registered values, plus the birth and donor-energy diagnostics; else no
    verdict."""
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
        validate_births(r, where, STEPS)
        flag = r["final_threshold_success"]
        if type(flag) is not int or flag not in (0, 1):
            raise RuntimeError(f"invalid success flag in {where}: no verdict")
        if flag != int(meets_endpoints(*(float(r[f]) for f in ENDPOINT_FIELDS))):
            raise RuntimeError(f"success flag contradicts endpoints in {where}: no verdict")


def validate_births(r: dict[str, Any], where: str, steps: int) -> None:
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
        for prefix, unit, count in (("energy_given", COST, "gives"), ("energy_received", BENEFIT, "received")):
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
    late_window = min(steps, LATE_WINDOW)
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
    for name in STRATEGY_NAMES:
        if r[f"present_draws_{name}"] != r[f"individual_steps_{name}"]:
            raise RuntimeError(f"present draws differ from individual-steps for {name} in {where}: no verdict")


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
    partial = out_dir / "rung7b_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            print(f"[rung7b] {len(rows):3d}/{len(tasks)} {row['arm']:13s} seed {row['seed']} "
                  f"met {row['final_threshold_success']} ({row['wall_seconds']:.0f} s; "
                  f"elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, counts = verdict(rows)  # raises before the CSV is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    rung6b._write_csv_atomically(rows, commit, out_dir / "rung7b_replicates.csv")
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

    print(f"[rung7b] commit {commit}")
    print(f"[rung7b] wrote {OUT_DIR / 'rung7b_replicates.csv'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows if r[k] != "") / n  # noqa: E731
        print(
            f"[rung7b] {arm:13s} met {counts[arm]:3d}/{n}  coop {mean('final_mean_cooperation_rate'):.3f}"
            f"  recip {mean('final_reciprocal_strategy_frequency'):.3f}  ALLD {mean('final_ALLD_frequency'):.3f}"
            f"  ALLC {mean('final_ALLC_frequency'):.3f}  TFT {mean('final_TFT_frequency'):.3f}"
            f"  GTFT {mean('final_GTFT_frequency'):.3f}  WSLS {mean('final_WSLS_frequency'):.3f}"
            f"  barred {mean('barred_share_all'):.3f} (late {mean('barred_share_late_all'):.3f})"
            f"  funded {mean('funded_births'):.0f}  unfunded {mean('unfunded_births'):.1f}"
        )
    print(f"[rung7b] verdict: {'MET' if met else 'NOT MET'} "
          f"(test {counts['test']} >= {TEST_PASS_MIN}, shuffled {counts['shuffled']} <= {CONTROL_PASS_MAX}; "
          f"p0 reported: {counts['p0']}; unconditional reported: {counts['unconditional']})")


if __name__ == "__main__":
    main()
