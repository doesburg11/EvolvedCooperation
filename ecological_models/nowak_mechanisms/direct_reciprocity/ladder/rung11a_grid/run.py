#!/usr/bin/env python3
"""Rung 11a of the direct-reciprocity ladder: a grid with random movement, on top of rung 10.

Pre-registration: ../README.md, section "Rung 11a" (agreed 2026-12-05). Rung 10's configuration (frozen at its run
commit 8f50099) plus `grid_side` = 30 and `move_probability` = 0.2, with the spatial encounter rules of
`model.GridMixin`, seeds 1400-1499, four arms:

- test:          `GridTest`;
- shuffled:      `GridShuffled`;
- rematch:       `GridRematch` (no pair kept; reported, no bar);
- unconditional: `GridTest` starting from 100% ALLC (reported, no bar).

`partner_persistence_probability` stays in the literal (0.9) but is not read. The run stops before simulating if any
arm's effective configuration or class differs.

Outputs: `data/rung11a_replicates.csv` and `data/rung11a_row_log.jsonl`, written only for a complete, valid set;
`data/rung11a_partial.jsonl` is provisional.

Met if the test arm meets all three endpoints in >= 80/100 runs and the shuffled control in <= 20/100.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11a_grid.run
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
from ..rung8b_lumpy_food import run as rung8b
from ..rung9a_starvation import run as rung9a
from ..rung10_population import model as m10
from ..rung10_population import run as rung10
from . import model as m11
from .model import GridRematch, GridShuffled, GridTest

N_START = 2000
STEPS = 50_000
UPKEEP = 3.0
GRID_SIDE = 30
MOVE_PROBABILITY = 0.2
SETUP_CHECK_N = rung9a.SETUP_CHECK_N
COOP_MIN, RECIP_MIN, ALLD_MAX = 0.60, 0.50, 0.25
SEEDS = list(range(1400, 1500))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("test", "shuffled", "rematch", "unconditional")
SHUFFLED_ARMS = ("shuffled",)
ENDPOINT_FIELDS = rung6b.ENDPOINT_FIELDS
SHARE_FIELDS = rung6b.SHARE_FIELDS
ALLC_DOOR = rung8b.ALLC_DOOR
LOG_KEYS = ("gift_store_histogram", "share_history", "n_after_thinned", "death_lifetime_births_histogram",
            "death_age_histogram", "spell_histogram", "assortment")
YOUNG_AGE = rung7a.YOUNG_AGE
N_AFTER_EVERY = 100
REGISTERED_N_MAX = 8_000
REGISTERED_ENERGY_MAX = 200_000.0

ARM_CLASS = {"test": GridTest, "shuffled": GridShuffled, "rematch": GridRematch, "unconditional": GridTest}
REGISTERED_CLASS = {"test": "GridTest", "shuffled": "GridShuffled", "rematch": "GridRematch",
                    "unconditional": "GridTest"}

# Rung 10's frozen test literal at 8f50099, written out, plus the two grid keys (literal values, so that a change of
# the constants above is caught by the pre-run check).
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
    "grid_side": 30,
    "foothold_strategy_frequencies": {"GTFT": 0.33, "TFT": 0.34, "WSLS": 0.33},
    "gtft_forgiveness_probability": 0.25,
    "initial_lineage_count": 18,
    "initial_strategy_frequencies": {"ALLC": 0.0, "ALLD": 0.05, "GTFT": 0.36, "TFT": 0.32, "WSLS": 0.27},
    "initial_strategy_layout": "random",
    "memory_capacity": 5,
    "memory_enabled": True,
    "move_probability": 0.2,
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
    "upkeep": 3.0,
    "wsls_aspiration_payoff": 1.0,
}
FROZEN = {
    "test": _FROZEN_TEST,
    "shuffled": _FROZEN_TEST,
    "rematch": _FROZEN_TEST,
    "unconditional": {**_FROZEN_TEST,
                      "initial_strategy_frequencies": {"ALLC": 1.0, "ALLD": 0.0, "GTFT": 0.0, "TFT": 0.0,
                                                       "WSLS": 0.0}},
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
        "n_start": N_START,
        "memory_capacity": 5,
        "store_leak": 0.01,
        "birth_cost": 100.0,
        "food_per_step": 2000,
        "food_distribution": "random",
        "catch_size": 20,
        "starvation_line": 25.0,
        "eligibility_margin": 25.0,
        "upkeep": 3.0,
        "grid_side": 30,
        "move_probability": 0.2,
        "model_class": REGISTERED_CLASS[arm],
        "config_fingerprint": fingerprint(FROZEN[arm]),
    }
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    """Rung 10's configuration for the arm (the rematch arm uses the test arm's), plus the two grid keys."""
    cfg = rung10.model_config("test" if arm == "rematch" else arm, seed, steps, n_sites)
    cfg["grid_side"] = GRID_SIDE
    cfg["move_probability"] = MOVE_PROBABILITY
    return cfg


def check_setup() -> None:
    """Stop before any simulation if an arm's class, effective configuration, the adjustment age, the guards or the
    endpoints differ from the registration."""
    registered_objects = {"GridTest": GridTest, "GridShuffled": GridShuffled, "GridRematch": GridRematch}
    for arm in ARMS:
        if ARM_CLASS[arm] is not registered_objects[REGISTERED_CLASS[arm]]:
            raise RuntimeError(f"{arm}: model class {ARM_CLASS[arm].__name__} is not the registered "
                               f"{REGISTERED_CLASS[arm]}: no run")
    shared = (proof.FINAL_COOPERATION_SUCCESS_THRESHOLD, proof.FINAL_RECIPROCAL_SUCCESS_THRESHOLD,
              proof.FINAL_ALLD_SUCCESS_THRESHOLD)
    if shared != (COOP_MIN, RECIP_MIN, ALLD_MAX) or (rung6b.COOP_MIN, rung6b.RECIP_MIN, rung6b.ALLD_MAX) != shared:
        raise RuntimeError(f"shared endpoint thresholds {shared} differ from the registered ones: no run")
    if (m10.N_MAX, m10.ENERGY_MAX) != (REGISTERED_N_MAX, REGISTERED_ENERGY_MAX):
        raise RuntimeError("the model's guards differ from the registered N <= 8,000 and E <= 200,000: no run")
    for arm in ARMS:
        effective = scientific(model_config(arm, SEEDS[0]))
        if effective != FROZEN[arm]:
            diff = sorted(k for k in effective.keys() | FROZEN[arm].keys() if effective.get(k) != FROZEN[arm].get(k))
            raise RuntimeError(f"{arm}: effective configuration differs from the frozen one in {diff}: no run")
        model = ARM_CLASS[arm](model_config(arm, SEEDS[0], steps=1, n_sites=SETUP_CHECK_N))
        if model.young_age != YOUNG_AGE:
            raise RuntimeError(f"{arm}: adjustment age {model.young_age} is not the registered {YOUNG_AGE}: no run")


def _per_1000(count: int, steps_k: int) -> Any:
    return 1000.0 * count / steps_k if steps_k else ""


def population_diagnostics(model, steps_run: int) -> dict[str, Any]:
    n_before = np.array([h["n_before"] for h in model.history], dtype=float)
    n_after = np.asarray(model.n_after, dtype=float)
    late_from = model.late_start  # the configured window (steps 40,001-50,000), observed steps only
    deaths = int(model.deaths_total)
    out: dict[str, Any] = {
        "n_before_final": int(n_before[-1]),
        "n_after_final": int(n_after[-1]),
        "n_before_mean_late": float(n_before[late_from:].mean()) if len(n_before) > late_from else "",
        "n_after_mean_late": float(n_after[late_from:].mean()) if len(n_after) > late_from else "",
        "n_after_mean": float(n_after.mean()),
        "n_before_min": int(n_before.min()),
        "n_before_max": int(n_before.max()),
        "n_after_min": int(n_after.min()),
        "n_after_max": int(n_after.max()),
        "individual_steps_total": int(n_before.sum()),
        "births_total": int(model.births_total),
        "deaths_total": deaths,
        "birth_mutations": int(model.birth_mutations),
        "births_per_step": int(model.births_total) / steps_run,
        "deaths_per_step": deaths / steps_run,
        "late_steps": int(model.late_steps),
        **{f"{k}_late": int(v) for k, v in model.remeet_late.items()},
        "turnovers": deaths / float(n_after.mean()) if n_after.mean() > 0 else "",
        "unpaired_individual_steps": int(model.unpaired_steps),
        "death_deletions": int(model.death_deletions),
        "pairs_broken_by_death": int(model.pairs_broken_by_death),
        "pairs_broken_by_death_late": int(model.pairs_broken_by_death_late),
        "memory_occupancy_mean": model.memory_occupancy_sum / steps_run,
        "memory_occupancy_mean_late": (model.memory_occupancy_sum_late / model.late_steps if model.late_steps
                                       else ""),
        "energy_residual_max": float(model.energy_residual_max),
        "final_paired": int(model.last_step_paired),
        "final_donor_acts": int(model.last_step_acts),
        "pooled_cooperation_last_1000": ("" if not model.pooled_steps
                                         else model.pooled_gives / model.pooled_acts if model.pooled_acts else 0.0),
        "pooled_steps": int(model.pooled_steps),
        "pooled_donor_acts_last_1000": int(model.pooled_acts),
        "starved_negative_balance": int(model.starved_negative_balance),
        "starved_gave": int(model.starved_gave),
        "starvation_steps": int(model.starvation_steps),
        "final_step_starvations": int(model.last_step_starvations),
        "starved_young_share": model.starved_young / deaths if deaths else "",
        "death_mean_age": model.starved_age_sum / deaths if deaths else "",
    }
    post = model.final_post_shares
    for sid, name in enumerate(STRATEGY_NAMES):
        steps_k = int(model.individual_steps[sid])
        d = int(model.starved_by_strategy[sid])
        out[f"deaths_{name}"] = d
        out[f"births_parent_{name}"] = int(model.births_by_parent_strategy[sid])
        out[f"newborns_{name}"] = int(model.newborns_by_strategy[sid])
        out[f"mutations_out_{name}"] = int(model.mutation_out[sid])
        out[f"mutations_in_{name}"] = int(model.mutation_in[sid])
        out[f"births_per_1000_individual_steps_{name}"] = _per_1000(int(model.births_by_parent_strategy[sid]),
                                                                    steps_k)
        out[f"deaths_per_1000_individual_steps_{name}"] = _per_1000(d, steps_k)
        present = int(model.present_at_birth_step[sid])
        out[f"above_bar_share_{name}"] = int(model.above_bar[sid]) / present if present else ""
        out[f"death_mean_age_{name}"] = int(model.death_age_sum[sid]) / d if d else ""
        out[f"death_mean_lifetime_births_{name}"] = int(model.death_lifetime_births_sum[sid]) / d if d else ""
        out[f"final_post_{name}_frequency"] = post[sid] if post is not None else ""
    return out


def control_diagnostics(model) -> dict[str, Any]:
    reads = model.redirected_reads + model.default_reads
    late_reads = model.redirected_reads_late + model.default_reads_late
    return {
        "default_reads": int(model.default_reads),
        "redirected_reads": int(model.redirected_reads),
        "default_read_fraction": model.default_reads / reads if reads else "",
        "default_read_fraction_late": model.default_reads_late / late_reads if late_reads else "",
        "redirect_candidates_mean": (model.redirect_candidates_sum / model.redirect_reads
                                     if model.redirect_reads else ""),
        "redirect_candidates_mean_late": (model.redirect_candidates_sum_late / late_reads if late_reads else ""),
    }


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    cfg = model_config(arm, seed, steps, n_sites)
    model = ARM_CLASS[arm](cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()
        if model.extinct_step is not None:
            break
    return build_row(model, arm, seed, cfg)


def build_row(model, arm: str, seed: int, cfg: dict[str, Any]) -> dict[str, Any]:
    """The row of a finished run (split from `run_arm` on 2026-12-06 for rung 11b; behaviour unchanged)."""
    cls = type(model)
    steps_run = len(model.history)

    final = model.history[-1]  # before the step's deaths and births, as the history entries of rungs 0-9a
    extinct = model.extinct_step is not None
    coop = float(final["mean_cooperation_rate"])
    recip = float(final["reciprocal_strategy_frequency"])
    alld = float(final["ALLD_frequency"])
    allc_series = [float(h["ALLC_frequency"]) for h in model.history]
    alld_series = [float(h["ALLD_frequency"]) for h in model.history]
    if not extinct:
        strategy = np.asarray(model.strategy)
        allc_series.append(float(np.mean(strategy == STRATEGY_IDS["ALLC"])))
        alld_series.append(float(np.mean(strategy == STRATEGY_IDS["ALLD"])))

    row: dict[str, Any] = {
        "arm": arm,
        "seed": seed,
        "mutation_rate": float(cfg["mutation_rate"]),
        "failed_help_probability": float(cfg["failed_help_probability"]),
        "partner_persistence_probability": float(cfg["partner_persistence_probability"]),
        "simulation_steps": int(cfg["simulation_steps"]),
        "n_start": int(cfg["n_sites"]),
        "memory_capacity": int(cfg["memory_capacity"]),
        "store_leak": float(cfg["store_leak"]),
        "birth_cost": float(cfg["birth_cost"]),
        "food_per_step": int(cfg["food_per_step"]),
        "food_distribution": str(cfg["food_distribution"]),
        "catch_size": int(cfg["catch_size"]),
        "starvation_line": float(cfg["starvation_line"]),
        "eligibility_margin": float(cfg["eligibility_margin"]),
        "upkeep": float(cfg["upkeep"]),
        "grid_side": int(cfg["grid_side"]),
        "move_probability": float(cfg["move_probability"]),
        "model_class": cls.__name__,
        "config_fingerprint": fingerprint(cfg),
        "history_length": steps_run,
        "extinct_step": model.extinct_step if extinct else "",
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
        "final_threshold_success": int((not extinct) and meets_endpoints(coop, recip, alld)),
        **rung6b.crossing_diagnostics(allc_series, alld_series),
        "realized_failure_rate": model.failed_gives / model.intended_gives if model.intended_gives else float("nan"),
        **{f: int(getattr(model, f)) for f in ("new_pairs", "remeet_both", "remeet_one", "remeet_neither",
                                              "immediate_repairs", "evictions")},
        **population_diagnostics(model, steps_run),
        **grid_diagnostics(model, steps_run),
    }
    if arm in SHUFFLED_ARMS:
        row.update(control_diagnostics(model))
    else:
        row.update({k: "" for k in control_diagnostics_fields()})
    for sid, name in enumerate(STRATEGY_NAMES):
        steps_k = int(model.individual_steps[sid])
        units = int(model.food_by_strategy[sid])
        row[f"individual_steps_{name}"] = steps_k
        row[f"gives_{name}"] = int(model.gives_by_strategy[sid])
        row[f"received_{name}"] = int(model.received_by_strategy[sid])
        row[f"gives_per_individual_step_{name}"] = int(model.gives_by_strategy[sid]) / steps_k if steps_k else ""
        row[f"food_units_{name}"] = units
        row[f"food_per_individual_step_{name}"] = units / steps_k if steps_k else ""
    row["food_units_total"] = int(model.food_by_strategy.sum())
    weight = model.leak * np.asarray(model.store, dtype=float)
    if not extinct:
        row.update(rung7a._group(weight, np.asarray(model.strategy), "end_store"))
        row["end_store_min"] = float(weight.min())
        row["end_store_max"] = float(weight.max())
    row.update(rung7a._group(np.asarray(model.latest_payoff, dtype=float), np.asarray(model.pre_replacement_strategy),
                             "last_payoff"))
    row.update(rung8b.gift_store_diagnostics(model))
    row["gift_store_histogram"] = model.gift_histogram.tolist()
    row["share_history"] = [[step, shares, n] for step, shares, n in model.share_history]
    row["n_after_thinned"] = [int(x) for x in model.n_after[N_AFTER_EVERY - 1::N_AFTER_EVERY]]
    row["death_lifetime_births_histogram"] = model.death_lifetime_births_hist.tolist()
    row["death_age_histogram"] = model.death_age_hist.tolist()
    row["spell_histogram"] = {r: list(model.spell_hist[r]) for r in m11.END_REASONS}
    row["assortment"] = list(model.assortment)
    return row



def grid_diagnostics(model, steps_run: int) -> dict[str, Any]:
    """Retention, unpaired shares, acts per individual-step, contact spells and cell occupancy (registered reports)."""
    censored = model.finish_spells()
    ind_steps = int(sum(int(x) for x in model.individual_steps))
    out: dict[str, Any] = {
        "eligible_pairs": int(model.eligible_pairs),
        "kept_pairs": int(model.kept_pairs),
        "retention": model.kept_pairs / model.eligible_pairs if model.eligible_pairs else "",
        "eligible_pairs_late": int(model.eligible_pairs_late),
        "kept_pairs_late": int(model.kept_pairs_late),
        "retention_late": model.kept_pairs_late / model.eligible_pairs_late if model.eligible_pairs_late else "",
        "unpaired_share": model.unpaired_steps / ind_steps if ind_steps else "",
        "donor_acts_total": int(model.acts_total),
        "gives_total": int(model.gives_total),
        "donor_acts_per_individual_step": model.acts_total / ind_steps if ind_steps else "",
        "gives_per_individual_step": model.gives_total / ind_steps if ind_steps else "",
        "moves_total": int(model.moves_total),
        "step_repairs": int(model.step_repairs),
        "step_repairs_late": int(model.step_repairs_late),
        "spells_censored": int(censored["count"]),
        "spell_mean_length_censored": censored["mean"],
        "cell_max_mean": model.cell_max_sum / steps_run,
        "cell_max": int(model.cell_max),
        "cell_mean": float(np.mean([h["n_before"] for h in model.history])) / model.side ** 2,
    }
    for reason in m11.END_REASONS:
        k = model.spell_count[reason]
        out[f"spells_{reason}"] = int(k)
        out[f"spell_mean_length_{reason}"] = model.spell_length_sum[reason] / k if k else ""
    for sid, name in enumerate(STRATEGY_NAMES):
        steps_k = int(model.individual_steps[sid])
        u = int(model.unpaired_by_strategy[sid])
        out[f"unpaired_{name}"] = u
        out[f"unpaired_share_{name}"] = u / steps_k if steps_k else ""
    return out


GRID_COUNT_FIELDS = ("eligible_pairs", "kept_pairs", "eligible_pairs_late", "kept_pairs_late", "donor_acts_total",
                     "gives_total", "moves_total", "spells_censored", "cell_max", "step_repairs",
                     "step_repairs_late",
                     *(f"spells_{r}" for r in m11.END_REASONS), *(f"unpaired_{n}" for n in STRATEGY_NAMES))


def validate_grid(r: dict[str, Any], where: str, extinct: bool) -> None:
    """The rung 11a reports: types, ranges and identities."""
    for f in GRID_COUNT_FIELDS:
        if not (_int(r[f]) and r[f] >= 0):
            raise RuntimeError(f"invalid count {f}={r[f]!r} in {where}: no verdict")
    if r["kept_pairs"] > r["eligible_pairs"] or r["kept_pairs_late"] > r["kept_pairs"] or \
            r["eligible_pairs_late"] > r["eligible_pairs"] or r["kept_pairs_late"] > r["eligible_pairs_late"]:
        raise RuntimeError(f"retention counts out of range in {where}: no verdict")
    def ratio_ok(value, num, den):
        return (value == "" and den == 0) or (den > 0 and isinstance(value, float)
                                               and math.isclose(value, num / den, rel_tol=1e-12, abs_tol=1e-15))
    ind = r["individual_steps_total"]
    if not (ratio_ok(r["retention"], r["kept_pairs"], r["eligible_pairs"])
            and ratio_ok(r["retention_late"], r["kept_pairs_late"], r["eligible_pairs_late"])
            and ratio_ok(r["unpaired_share"], r["unpaired_individual_steps"], ind)
            and ratio_ok(r["donor_acts_per_individual_step"], r["donor_acts_total"], ind)
            and ratio_ok(r["gives_per_individual_step"], r["gives_total"], ind)
            and all(ratio_ok(r[f"unpaired_share_{n}"], r[f"unpaired_{n}"], r[f"individual_steps_{n}"])
                    for n in STRATEGY_NAMES)):
        raise RuntimeError(f"a reported rate contradicts its counts in {where}: no verdict")
    if r["donor_acts_total"] != 3 * (ind - r["unpaired_individual_steps"]):
        raise RuntimeError(f"donor acts are not 3 per paired individual-step in {where}: no verdict")
    if r["step_repairs_late"] > r["step_repairs"] or r["step_repairs"] > r["new_pairs"] or \
            (r["arm"] != "rematch" and r["step_repairs"] != 0):
        raise RuntimeError(f"invalid same-dyad re-pairing count in {where}: no verdict")
    if r["arm"] == "rematch" and r["kept_pairs"] != 0:
        raise RuntimeError(f"pairs kept in the rematch arm in {where}: no verdict")
    if r["arm"] != "rematch" and r["spells_matching"] != 0:
        raise RuntimeError(f"spells ended by the matching outside the rematch arm in {where}: no verdict")
    for f in ("retention", "retention_late", "unpaired_share", *(f"unpaired_share_{n}" for n in STRATEGY_NAMES)):
        if not _unit_or_empty(r[f]):
            raise RuntimeError(f"invalid {f}={r[f]!r} in {where}: no verdict")
    if sum(r[f"unpaired_{n}"] for n in STRATEGY_NAMES) != r["unpaired_individual_steps"]:
        raise RuntimeError(f"unpaired counts per strategy do not add up in {where}: no verdict")
    if r["gives_total"] > r["donor_acts_total"] or sum(r[f"gives_{n}"] for n in STRATEGY_NAMES) != r["gives_total"]:
        raise RuntimeError(f"gives and donor acts do not reconcile in {where}: no verdict")
    if r["donor_acts_total"] > 3 * r["individual_steps_total"]:
        raise RuntimeError(f"more than 3 donor acts per individual-step in {where}: no verdict")
    for f in ("donor_acts_per_individual_step", "gives_per_individual_step", "cell_max_mean", "cell_mean",
              *(f"spell_mean_length_{x}" for x in m11.END_REASONS), "spell_mean_length_censored"):
        if not (r[f] == "" or (isinstance(r[f], (int, float)) and not isinstance(r[f], bool)
                               and math.isfinite(r[f]) and r[f] >= 0)):
            raise RuntimeError(f"invalid {f}={r[f]!r} in {where}: no verdict")
    for x in m11.END_REASONS:
        if r[f"spells_{x}"] and not r[f"spell_mean_length_{x}"] >= 1:
            raise RuntimeError(f"invalid spell length for {x} in {where}: no verdict")
    hist = r["spell_histogram"]
    if not (isinstance(hist, dict) and set(hist) == set(m11.END_REASONS)
            and all(len(hist[x]) == len(m11.SPELL_BINS) and all(_int(c) and c >= 0 for c in hist[x])
                    and sum(hist[x]) == r[f"spells_{x}"] for x in m11.END_REASONS)):
        raise RuntimeError(f"invalid spell histogram in {where}: no verdict")
    steps_run = r["history_length"]
    entries = r["assortment"]
    expected = list(range(m11.ASSORTMENT_EVERY, steps_run + 1, m11.ASSORTMENT_EVERY))
    if [e["step"] for e in entries] != expected:
        raise RuntimeError(f"assortment steps are not 1,000, 2,000, ... in {where}: no verdict")
    for e in entries:
        if not (_int(e["n"]) and 1 <= e["n"] <= REGISTERED_N_MAX and _unit(e["reciprocal_share"])):
            raise RuntimeError(f"invalid assortment entry in {where}: no verdict")
        for label in ("reciprocal", "ALLD"):
            if not (_int(e[f"{label}_focals"]) and _int(e[f"{label}_isolated"])
                    and 0 <= e[f"{label}_isolated"] <= e[f"{label}_focals"] <= e["n"]
                    and _unit_or_empty(e[f"{label}_neighbour_reciprocal_share"])
                    and _unit_or_empty(e[f"{label}_population_reciprocal_share"])
                    and (e[f"{label}_neighbour_reciprocal_share"] == "")
                    == (e[f"{label}_focals"] == e[f"{label}_isolated"])):
                raise RuntimeError(f"invalid {label} assortment in {where}: no verdict")

def control_diagnostics_fields() -> tuple[str, ...]:
    return ("default_reads", "redirected_reads", "default_read_fraction", "default_read_fraction_late",
            "redirect_candidates_mean", "redirect_candidates_mean_late")


def _run(task: tuple[str, int]) -> dict[str, Any]:
    started = time.time()
    row = run_arm(*task)
    row["wall_seconds"] = round(time.time() - started, 1)
    return row


def _int(v: Any) -> bool:
    return type(v) is int


def validate(rows: list[dict[str, Any]], steps: int | None = None) -> None:
    """The registered checks; else no verdict."""
    if any(type(r["seed"]) is not int for r in rows):
        raise RuntimeError("non-integer seed: no verdict")
    if sorted((r["arm"], r["seed"]) for r in rows) != sorted((a, s) for a in ARMS for s in SEEDS):
        raise RuntimeError("runs missing or duplicated: no verdict")
    for r in rows:
        validate_row(r, steps)


def validate_row(r: dict[str, Any], steps: int | None = None) -> None:
    steps = STEPS if steps is None else steps
    where = f"{r['arm']} seed {r['seed']}"
    for key, value in REGISTERED[r["arm"]].items():
        expected = steps if key == "simulation_steps" else value
        if r[key] != expected or type(r[key]) is not type(expected):
            raise RuntimeError(f"{key}={r[key]!r} differs from the registered {expected!r} in {where}: no verdict")
    validate_row_body(r, where, steps)


def validate_row_body(r: dict[str, Any], where: str, steps: int) -> None:
    """Every check after the registered-key check (split from `validate_row` on 2026-12-06 for rung 11b)."""
    for key, value in r.items():
        if isinstance(value, float) and not math.isfinite(value) and key != "realized_failure_rate":
            raise RuntimeError(f"{key}={value!r} is not finite in {where}: no verdict")
    extinct = r["extinct_step"] != ""
    if extinct:
        # Not reachable under the registered rules (pre-registration); accepted as a failing run if it happened.
        if not (_int(r["extinct_step"]) and r["extinct_step"] == r["history_length"] <= steps):
            raise RuntimeError(f"invalid extinction record in {where}: no verdict")
        if r["final_threshold_success"] != 0:
            raise RuntimeError(f"an extinct run counted as a success in {where}: no verdict")
    elif r["history_length"] != steps or not _int(r["history_length"]):
        raise RuntimeError(f"history has {r['history_length']} entries in {where}: no verdict")
    for field in (*ENDPOINT_FIELDS, "final_ALLC_frequency", *SHARE_FIELDS, "max_ALLC_frequency",
                  "max_ALLD_frequency"):
        if not _unit(r[field]):
            raise RuntimeError(f"invalid {field}={r[field]!r} in {where}: no verdict")
    recip = float(r["final_reciprocal_strategy_frequency"])
    if not math.isclose(sum(float(r[f]) for f in SHARE_FIELDS), recip, abs_tol=1e-9) or not math.isclose(
            float(r["final_ALLC_frequency"]) + float(r["final_ALLD_frequency"]) + recip, 1.0, abs_tol=1e-9):
        raise RuntimeError(f"final shares do not add up in {where}: no verdict")
    flag = r["final_threshold_success"]
    if type(flag) is not int or flag not in (0, 1) or (not extinct and flag != int(
            meets_endpoints(*(float(r[f]) for f in ENDPOINT_FIELDS)))):
        raise RuntimeError(f"success flag contradicts endpoints in {where}: no verdict")

    # Population.
    births, deaths = r["births_total"], r["deaths_total"]
    if not all(_int(r[f]) and r[f] >= 0 for f in ("births_total", "deaths_total", "birth_mutations")):
        raise RuntimeError(f"invalid birth or death totals in {where}: no verdict")
    if r["n_after_final"] != r["n_start"] - deaths + births:
        raise RuntimeError(f"final N != start - deaths + births in {where}: no verdict")
    if not extinct and not (1 <= r["n_after_min"] and r["n_after_max"] <= REGISTERED_N_MAX
                            and 1 <= r["n_before_min"] and r["n_before_max"] <= REGISTERED_N_MAX):
        raise RuntimeError(f"N outside [1, {REGISTERED_N_MAX}] in {where}: no verdict")
    if sum(r[f"deaths_{n}"] for n in STRATEGY_NAMES) != deaths:
        raise RuntimeError(f"deaths per strategy do not add up in {where}: no verdict")
    if sum(r[f"births_parent_{n}"] for n in STRATEGY_NAMES) != births or \
            sum(r[f"newborns_{n}"] for n in STRATEGY_NAMES) != births:
        raise RuntimeError(f"births per strategy do not add up in {where}: no verdict")
    if r["birth_mutations"] > births:
        raise RuntimeError(f"more mutations than births in {where}: no verdict")
    if sum(r[f"individual_steps_{n}"] for n in STRATEGY_NAMES) != r["individual_steps_total"]:
        raise RuntimeError(f"individual-steps do not add up to the sum of N in {where}: no verdict")
    if r["food_units_total"] != r["food_per_step"] * r["history_length"] or \
            sum(r[f"food_units_{n}"] for n in STRATEGY_NAMES) != r["food_units_total"]:
        raise RuntimeError(f"food is not 2,000 units per step in {where}: no verdict")
    if not (0.0 <= r["energy_residual_max"] <= m10.ENERGY_TOL):
        raise RuntimeError(f"energy balance residual {r['energy_residual_max']!r} in {where}: no verdict")
    if not extinct:
        if r["end_store_min"] < 0.01 * r["starvation_line"] - 1e-12:
            raise RuntimeError(f"a store below the line at the end in {where}: no verdict")
        total = sum(r[f"end_store_{n}_count"] * (r[f"end_store_{n}_mean"] or 0.0) for n in STRATEGY_NAMES) / 0.01
        if total > REGISTERED_ENERGY_MAX * (1 + 1e-9):
            raise RuntimeError(f"total store above {REGISTERED_ENERGY_MAX} at the end in {where}: no verdict")
        if sum(r[f"end_store_{n}_count"] for n in STRATEGY_NAMES) != r["n_after_final"]:
            raise RuntimeError(f"end-store counts differ from N in {where}: no verdict")
        post = [r[f"final_post_{n}_frequency"] for n in STRATEGY_NAMES]
        if not all(_unit(x) for x in post) or not math.isclose(sum(post), 1.0, abs_tol=1e-9):
            raise RuntimeError(f"invalid post-step shares in {where}: no verdict")
    if not (_int(r["unpaired_individual_steps"]) and 0 <= r["unpaired_individual_steps"]
            <= r["individual_steps_total"]):
        raise RuntimeError(f"invalid unpaired count in {where}: no verdict")
    if not (_unit(r["pooled_cooperation_last_1000"]) or (extinct and r["pooled_cooperation_last_1000"] == "")):
        raise RuntimeError(f"invalid pooled cooperation in {where}: no verdict")
    rate = r["realized_failure_rate"]
    if not (isinstance(rate, float) and math.isfinite(rate) and 0.0 <= rate <= 1.0):
        raise RuntimeError(f"invalid realized failure rate {rate!r} in {where}: no verdict")
    if r["arm"] in SHUFFLED_ARMS:
        if r["default_reads"] + r["redirected_reads"] <= 0:
            raise RuntimeError(f"no control reads in {where}: no verdict")
    elif any(r[f] != "" for f in control_diagnostics_fields()):
        raise RuntimeError(f"control diagnostics in a non-control arm in {where}: no verdict")
    validate_counts(r, where, extinct)
    rung8b.validate_gift_stores(r, where)
    validate_logs(r, where, extinct)
    validate_grid(r, where, extinct)


COUNT_FIELDS = ("births_total", "deaths_total", "birth_mutations", "individual_steps_total", "food_units_total",
                "unpaired_individual_steps", "death_deletions", "pairs_broken_by_death", "pairs_broken_by_death_late",
                "final_paired", "final_donor_acts", "pooled_donor_acts_last_1000", "pooled_steps", "late_steps",
                "starved_negative_balance", "starved_gave", "starvation_steps", "final_step_starvations",
                "new_pairs", "remeet_both", "remeet_one", "remeet_neither", "immediate_repairs", "evictions",
                "new_pairs_late", "remeet_both_late", "remeet_one_late", "remeet_neither_late",
                "immediate_repairs_late",
                *(f"{p}_{n}" for p in ("deaths", "births_parent", "newborns", "mutations_out", "mutations_in",
                                       "individual_steps", "gives", "received", "food_units")
                  for n in STRATEGY_NAMES))


def _unit_or_empty(v: Any) -> bool:
    return v == "" or _unit(v)


def validate_counts(r: dict[str, Any], where: str, extinct: bool) -> None:
    """Types, signs, ranges and identities of the counters and rates."""
    group_counts = [f"last_payoff_{n}_count" for n in STRATEGY_NAMES]
    if not extinct:
        group_counts += [f"end_store_{n}_count" for n in STRATEGY_NAMES]
    for f in (*COUNT_FIELDS, *group_counts):
        if not (_int(r[f]) and r[f] >= 0):
            raise RuntimeError(f"invalid count {f}={r[f]!r} in {where}: no verdict")
    if sum(r[f"last_payoff_{n}_count"] for n in STRATEGY_NAMES) != r["n_before_final"]:
        raise RuntimeError(f"last-step counts differ from the final N before the step in {where}: no verdict")
    for n in STRATEGY_NAMES:
        if r[f"births_parent_{n}"] - r[f"mutations_out_{n}"] + r[f"mutations_in_{n}"] != r[f"newborns_{n}"]:
            raise RuntimeError(f"mutation flows do not reconcile births and newborns ({n}) in {where}: no verdict")
    if sum(r[f"mutations_out_{n}"] for n in STRATEGY_NAMES) != r["birth_mutations"] or \
            sum(r[f"mutations_in_{n}"] for n in STRATEGY_NAMES) != r["birth_mutations"]:
        raise RuntimeError(f"mutation flows do not add up in {where}: no verdict")
    steps_run = r["history_length"]
    if not (math.isclose(r["births_per_step"], r["births_total"] / steps_run)
            and math.isclose(r["deaths_per_step"], r["deaths_total"] / steps_run)):
        raise RuntimeError(f"per-step rates contradict the totals in {where}: no verdict")
    if r["remeet_both"] + r["remeet_one"] + r["remeet_neither"] != r["new_pairs"] or \
            r["remeet_both_late"] + r["remeet_one_late"] + r["remeet_neither_late"] != r["new_pairs_late"] or \
            any(r[f"{k}_late"] > r[k] for k in ("new_pairs", "remeet_both", "remeet_one", "remeet_neither",
                                                 "immediate_repairs")):
        raise RuntimeError(f"re-meeting counters do not add up in {where}: no verdict")
    if r["pairs_broken_by_death_late"] > r["pairs_broken_by_death"] or r["starvation_steps"] > steps_run \
            or r["final_step_starvations"] > r["deaths_total"] or r["starved_gave"] > r["deaths_total"] \
            or r["starved_negative_balance"] > r["deaths_total"]:
        raise RuntimeError(f"death counters out of range in {where}: no verdict")
    if not extinct and r["late_steps"] != min(steps_run, m10.LATE_WINDOW):
        raise RuntimeError(f"late window has {r['late_steps']} steps in {where}: no verdict")
    for f in ("pooled_cooperation_last_1000", "starved_young_share",
              *(f"above_bar_share_{n}" for n in STRATEGY_NAMES)):
        if not _unit_or_empty(r[f]):
            raise RuntimeError(f"invalid {f}={r[f]!r} in {where}: no verdict")
    for f in ("memory_occupancy_mean", "memory_occupancy_mean_late"):
        if not (r[f] == "" or (isinstance(r[f], float) and 0.0 <= r[f] <= r["memory_capacity"])):
            raise RuntimeError(f"invalid {f}={r[f]!r} in {where}: no verdict")
    for f in ("turnovers", "death_mean_age", "n_after_mean", "n_before_mean_late", "n_after_mean_late",
              *(f"death_mean_age_{n}" for n in STRATEGY_NAMES),
              *(f"death_mean_lifetime_births_{n}" for n in STRATEGY_NAMES),
              *(f"births_per_1000_individual_steps_{n}" for n in STRATEGY_NAMES),
              *(f"deaths_per_1000_individual_steps_{n}" for n in STRATEGY_NAMES)):
        if not (r[f] == "" or (isinstance(r[f], (int, float)) and not isinstance(r[f], bool)
                               and math.isfinite(r[f]) and r[f] >= 0)):
            raise RuntimeError(f"invalid {f}={r[f]!r} in {where}: no verdict")
    if r["arm"] in SHUFFLED_ARMS:
        if not all(_int(r[f]) and r[f] >= 0 for f in ("default_reads", "redirected_reads")):
            raise RuntimeError(f"invalid control read counts in {where}: no verdict")
        reads = r["default_reads"] + r["redirected_reads"]
        if not (_unit(r["default_read_fraction"]) and math.isclose(r["default_read_fraction"],
                                                                    r["default_reads"] / reads)):
            raise RuntimeError(f"invalid default_read_fraction in {where}: no verdict")
        if not _unit_or_empty(r["default_read_fraction_late"]):
            raise RuntimeError(f"invalid default_read_fraction_late in {where}: no verdict")
        for f in ("redirect_candidates_mean", "redirect_candidates_mean_late"):
            if not (r[f] == "" or (isinstance(r[f], float) and 0.0 <= r[f] <= r["memory_capacity"])):
                raise RuntimeError(f"invalid {f}={r[f]!r} in {where}: no verdict")


def validate_logs(r: dict[str, Any], where: str, extinct: bool) -> None:
    """The per-row log entries: shapes, types, ranges and their links to the counters."""
    steps_run = r["history_length"]
    hist = r["share_history"]
    expected_steps = list(range(1000, steps_run + 1, 1000))
    if [e[0] for e in hist] != (expected_steps if not extinct else expected_steps[:len(hist)]):
        raise RuntimeError(f"share-history steps are not 1,000, 2,000, ... in {where}: no verdict")
    for step, shares, n in hist:
        if not (_int(step) and _int(n) and 1 <= n <= REGISTERED_N_MAX and len(shares) == len(STRATEGY_NAMES)
                and all(_unit(x) for x in shares) and math.isclose(sum(shares), 1.0, abs_tol=1e-9)):
            raise RuntimeError(f"invalid share-history entry in {where}: no verdict")
    thinned = r["n_after_thinned"]
    if len(thinned) != steps_run // N_AFTER_EVERY or not all(
            _int(x) and (1 <= x <= REGISTERED_N_MAX or extinct) for x in thinned):
        raise RuntimeError(f"invalid thinned N series in {where}: no verdict")
    for key, bins in (("death_lifetime_births_histogram", m10.LIFETIME_BIRTHS_BINS),
                      ("death_age_histogram", m10.AGE_BINS)):
        h = r[key]
        if not (isinstance(h, list) and len(h) == len(STRATEGY_NAMES)
                and all(isinstance(row, list) and len(row) == bins and all(_int(c) and c >= 0 for c in row)
                        for row in h)):
            raise RuntimeError(f"{key} is not a {len(STRATEGY_NAMES)} x {bins} table of counts in {where}")
        if [sum(row) for row in h] != [r[f"deaths_{n}"] for n in STRATEGY_NAMES]:
            raise RuntimeError(f"{key} rows do not add up to the deaths in {where}: no verdict")


def verdict(rows: list[dict[str, Any]]) -> tuple[bool, dict[str, int]]:
    validate(rows)
    counts = {arm: sum(r["final_threshold_success"] for r in rows if r["arm"] == arm) for arm in ARMS}
    return counts["test"] >= TEST_PASS_MIN and counts["shuffled"] <= CONTROL_PASS_MAX, counts


def registered_tasks() -> list[tuple[str, int]]:
    """Every (arm, seed) once; the slow (large-N) arms first, so the pool ends with short tasks."""
    order = ("test", "rematch", "unconditional", "shuffled")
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
    partial = out_dir / "rung11a_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            print(f"[rung11a] {len(rows):3d}/{len(tasks)} {row['arm']:13s} seed {row['seed']} "
                  f"met {row['final_threshold_success']} N {row['n_after_final']} ({row['wall_seconds']:.0f} s; "
                  f"elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, counts = verdict(rows)  # raises before any output is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    _write_row_log_atomically(rows, commit, out_dir / "rung11a_row_log.jsonl")
    rung6b._write_csv_atomically([{k: v for k, v in r.items() if k not in LOG_KEYS} for r in rows], commit,
                                 out_dir / "rung11a_replicates.csv")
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

    print(f"[rung11a] commit {commit}")
    print(f"[rung11a] wrote {OUT_DIR / 'rung11a_replicates.csv'} and {OUT_DIR / 'rung11a_row_log.jsonl'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows if r[k] != "") / n  # noqa: E731
        print(
            f"[rung11a] {arm:13s} met {counts[arm]:3d}/{n}  coop {mean('final_mean_cooperation_rate'):.3f}"
            f"  recip {mean('final_reciprocal_strategy_frequency'):.3f}  ALLD {mean('final_ALLD_frequency'):.3f}"
            f"  ALLC {mean('final_ALLC_frequency'):.3f}  TFT {mean('final_TFT_frequency'):.3f}"
            f"  GTFT {mean('final_GTFT_frequency'):.3f}  WSLS {mean('final_WSLS_frequency'):.3f}"
            f"  N late {mean('n_after_mean_late'):.0f}  turnovers {mean('turnovers'):.0f}"
            f"  kept {mean('retention'):.3f}  unpaired {mean('unpaired_share'):.3f}"
        )
    print(f"[rung11a] verdict: {'MET' if met else 'NOT MET'} "
          f"(test {counts['test']} >= {TEST_PASS_MIN}, shuffled {counts['shuffled']} <= {CONTROL_PASS_MAX}; "
          + "; ".join(f"{arm} reported: {counts[arm]}" for arm in ARMS[2:]) + ")")


if __name__ == "__main__":
    main()
