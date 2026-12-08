#!/usr/bin/env python3
"""Rung 13d of the direct-reciprocity ladder: prey that eat grass and starve, in place of rung 13c's crowding limit.

Pre-registration: ../README.md, section "Rung 13d" (agreed 2026-12-08). Rung 13c's configuration (rung 11b's,
movement 0.2, `prey_birth_rate` = 0.3, `prey_immigrants` = 5, `prey_start` = 100, `prey_move_probability` = 0.2)
with `food_source` = "prey_grass", `grass_cap` = 20, `prey_store_cap` = 20 and `prey_need_cells` = 1 (a need of
one cell's regrowth per step); seeds 2100-2199, four registered arms:

- grid_test:      `PreyGrassGridTest`, random births;
- grid_shuffled:  `PreyGrassGridShuffled`, random births;
- local_test:     `PreyGrassLocalTest`, parent-cell births;
- local_shuffled: `PreyGrassLocalShuffled`, parent-cell births.

Endpoints from history entry 50,000 (rung 11b's): E1 (cooperation >= 0.60, reciprocal >= 0.50, ALLD <= 0.25) and
E2 (cooperation >= 0.60). Met if both test arms meet E1 in >= 80/100 runs and both shuffled arms meet E1 in
<= 20/100 and E2 in <= 20/100. A run in which the predators die out meets neither endpoint and stays among the 100
runs of its arm; such runs are counted separately in the report. The run stops before simulating if any arm's
effective configuration or class differs, or if the setup check of rung 13c, 13b, 13a or 11b fails.

Outputs: `data/rung13d_replicates.csv` and `data/rung13d_row_log.jsonl`, written only for a complete, valid set;
`data/rung13d_partial.jsonl` is provisional.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung13d_prey_grass.run
"""

from __future__ import annotations

import contextlib
import json
import math
import os
import subprocess
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

from ..rung6b_bounded_memory import run as rung6b
from ..rung11a_grid import run as rung11a
from ..rung11b_local_births import run as rung11b
from ..rung11c_slow_movement.run import stable_entries
from ..rung13a_prey import run as rung13a
from ..rung13b_prey_births import run as rung13b
from ..rung13c_prey_move import run as rung13c
from . import model as m13
from .model import PreyGrassGridShuffled, PreyGrassGridTest, PreyGrassLocalShuffled, PreyGrassLocalTest

STEPS = 50_000
N_START = 2000
FOOD_SOURCE = "prey_grass"
PREY_BIRTH_RATE = 0.3
PREY_IMMIGRANTS = 5
PREY_START = 100
PREY_VALUE = 20
PREY_MOVE_PROBABILITY = 0.2
GRASS_CAP = 20.0
PREY_STORE_CAP = 20.0
PREY_NEED_CELLS = 1
PREY_KEYS = {"food_source": FOOD_SOURCE, "prey_birth_rate": PREY_BIRTH_RATE, "prey_immigrants": PREY_IMMIGRANTS,
             "prey_start": PREY_START, "prey_move_probability": PREY_MOVE_PROBABILITY, "grass_cap": GRASS_CAP,
             "prey_store_cap": PREY_STORE_CAP, "prey_need_cells": PREY_NEED_CELLS}
SEEDS = list(range(2100, 2200))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("grid_test", "grid_shuffled", "local_test", "local_shuffled")
TEST_ARMS = ("grid_test", "local_test")
SHUFFLED_ARMS = ("grid_shuffled", "local_shuffled")
PLACEMENT = {arm: rung11b.PLACEMENT[arm] for arm in ARMS}
ARM_CLASS = {"grid_test": PreyGrassGridTest, "grid_shuffled": PreyGrassGridShuffled,
             "local_test": PreyGrassLocalTest, "local_shuffled": PreyGrassLocalShuffled}
REGISTERED_CLASS = {"grid_test": "PreyGrassGridTest", "grid_shuffled": "PreyGrassGridShuffled",
                    "local_test": "PreyGrassLocalTest", "local_shuffled": "PreyGrassLocalShuffled"}
LOG_KEYS = rung11b.LOG_KEYS
STRATEGY_NAMES = rung11b.STRATEGY_NAMES
NEW_KEYS = {"food_source", "grass_cap", "prey_store_cap", "prey_need_cells"}  # the differences from rung 13c

fingerprint = rung6b.fingerprint
scientific = rung6b.scientific
meets_e2 = rung11b.meets_e2
_int = rung11a._int

# Rung 13a's frozen literals (rung 11b's plus its food rule) with this rung's prey rule (rung 13c's keys plus the
# grass and the prey stores).
FROZEN = {arm: {**rung13a.FROZEN[arm], **PREY_KEYS} for arm in ARMS}
# Pinned independently of the earlier rungs' current code (computed 2026-12-08): a later edit to an earlier rung's
# literal makes check_setup stop.
PINNED_FINGERPRINT = {"grid_test": "18d7d55846f63d2c", "grid_shuffled": "18d7d55846f63d2c",
                      "local_test": "ee0db5d88f9a16b1", "local_shuffled": "ee0db5d88f9a16b1"}
# The earlier rungs' own pinned fingerprints, repeated here so that this runner notices if they are moved.
RUNG13C_PINNED = {"grid_test": "8b462bb0194dd001", "grid_shuffled": "8b462bb0194dd001",
                  "local_test": "485450bafe5a89fd", "local_shuffled": "485450bafe5a89fd"}
RUNG13B_PINNED = {"grid_test": "138ef204ba09838c", "grid_shuffled": "138ef204ba09838c",
                  "local_test": "ee0f4cebc63a7f41", "local_shuffled": "ee0f4cebc63a7f41"}
RUNG13A_PINNED = {"grid_test": "d54f2f7f37fd55c5", "grid_shuffled": "d54f2f7f37fd55c5",
                  "local_test": "ad3bd1bfa5e2b905", "local_shuffled": "ad3bd1bfa5e2b905"}
RUNG11B_PINNED = {"grid_test": "d18be875c4a7bb37", "grid_shuffled": "d18be875c4a7bb37",
                  "local_test": "6d91305dec13e633", "local_shuffled": "6d91305dec13e633"}

REGISTERED = {
    arm: {**{k: v for k, v in rung11b.REGISTERED[arm].items() if k not in ("model_class", "config_fingerprint")},
          **PREY_KEYS,
          "model_class": REGISTERED_CLASS[arm],
          "config_fingerprint": PINNED_FINGERPRINT[arm]}
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    cfg = rung11b.model_config(arm, seed, steps, n_sites)
    cfg.update(PREY_KEYS)
    return cfg


def check_setup() -> None:
    """Stop before any simulation if the checks of rung 13c, 13b, 13a or 11b fail or an arm differs from rung 13c
    in anything but the grass and the prey stores."""
    rung13c.check_setup()  # includes rung 13b's, rung 13a's and rung 11b's
    registered_objects = {"PreyGrassGridTest": PreyGrassGridTest, "PreyGrassGridShuffled": PreyGrassGridShuffled,
                          "PreyGrassLocalTest": PreyGrassLocalTest,
                          "PreyGrassLocalShuffled": PreyGrassLocalShuffled}
    literal = {"food_source": "prey_grass", "prey_birth_rate": 0.3, "prey_immigrants": 5, "prey_start": 100,
               "prey_move_probability": 0.2, "grass_cap": 20.0, "prey_store_cap": 20.0, "prey_need_cells": 1}
    constants = (FOOD_SOURCE, m13.FOOD_SOURCE, PREY_BIRTH_RATE, PREY_IMMIGRANTS, PREY_START, PREY_VALUE,
                 PREY_MOVE_PROBABILITY, GRASS_CAP, PREY_STORE_CAP, PREY_NEED_CELLS)
    expected = ("prey_grass", "prey_grass", 0.3, 5, 100, 20, 0.2, 20.0, 20.0, 1)
    if constants != expected or [type(v) for v in constants] != [type(v) for v in expected] \
            or PREY_KEYS != literal or [type(PREY_KEYS[k]) for k in literal] != [type(v) for v in literal.values()] \
            or PREY_KEYS != {**rung13c.PREY_KEYS, "food_source": FOOD_SOURCE, "grass_cap": GRASS_CAP,
                             "prey_store_cap": PREY_STORE_CAP, "prey_need_cells": PREY_NEED_CELLS} \
            or (m13.PREY_ENERGY_BOUND, m13.PREY_BOUND, m13.ENERGY_BOUND, m13.N_BOUND) \
            != (162_900.0, 81_450, 325_810_000.0, 13_032_400) \
            or (m13.STARVE_TOL, m13.BALANCE_TOL) != (1e-9, 1e-6) \
            or rung11b.COOP_MIN != 0.60 \
            or (rung11b.STEPS, rung11b.N_START) != (STEPS, N_START):
        raise RuntimeError("prey rule, bounds, tolerances, horizon, start size or E2 threshold differ from the "
                           "registration: no run")
    if SEEDS != list(range(2100, 2200)) or (STEPS, N_START, TEST_PASS_MIN, CONTROL_PASS_MAX) != (50_000, 2000, 80, 20) \
            or ARMS != ("grid_test", "grid_shuffled", "local_test", "local_shuffled") \
            or TEST_ARMS != ("grid_test", "local_test") or SHUFFLED_ARMS != ("grid_shuffled", "local_shuffled"):
        raise RuntimeError("seeds, arms, horizon or pass counts differ from the registration: no run")
    for arm in ARMS:
        for seed in SEEDS:
            if model_config(arm, seed)["random_seed"] != seed:
                raise RuntimeError(f"{arm}: the configuration's random seed is not the registered seed {seed}: no run")
    for arm in ARMS:
        if rung11b.PINNED_FINGERPRINT[arm] != RUNG11B_PINNED[arm] \
                or rung13a.PINNED_FINGERPRINT[arm] != RUNG13A_PINNED[arm] \
                or rung13b.PINNED_FINGERPRINT[arm] != RUNG13B_PINNED[arm] \
                or rung13c.PINNED_FINGERPRINT[arm] != RUNG13C_PINNED[arm]:
            raise RuntimeError(f"{arm}: an earlier rung's pinned fingerprint was moved: no run")
        if fingerprint(FROZEN[arm]) != PINNED_FINGERPRINT[arm]:
            raise RuntimeError(f"{arm}: frozen configuration differs from the pinned one: no run")
        if (FROZEN[arm]["catch_size"], FROZEN[arm]["grid_side"], FROZEN[arm]["food_per_step"]) \
                != (PREY_VALUE, 30, 2000):
            raise RuntimeError(f"{arm}: prey value, grid side or grass regrowth differ from the registration: no run")
        cls = ARM_CLASS[arm]
        if cls is not registered_objects[REGISTERED_CLASS[arm]] or cls.__name__ != REGISTERED_CLASS[arm] \
                or cls.__mro__[1] is not m13.PreyGrassMixin or cls.__mro__[2] is not rung11b.ARM_CLASS[arm]:
            raise RuntimeError(f"{arm}: model class is not the registered {REGISTERED_CLASS[arm]} (the prey rule "
                               f"on rung 11b's {rung11b.REGISTERED_CLASS[arm]}): no run")
        if cls.birth_placement != PLACEMENT[arm]:
            raise RuntimeError(f"{arm}: class placement differs from the registered {PLACEMENT[arm]}: no run")
        effective = scientific(model_config(arm, SEEDS[0]))
        if effective != FROZEN[arm]:
            diff = sorted(k for k in effective.keys() | FROZEN[arm].keys() if effective.get(k) != FROZEN[arm].get(k))
            raise RuntimeError(f"{arm}: effective configuration differs from the frozen one in {diff}: no run")
        old = scientific(rung13c.model_config(arm, SEEDS[0]))
        if {k for k in effective.keys() | old.keys() if effective.get(k) != old.get(k)} != NEW_KEYS:
            raise RuntimeError(f"{arm}: differs from rung 13c in more than the grass and the prey stores: no run")


# --- prey and grass diagnostics -------------------------------------------------------------------------------------

# Counters of the model with a whole-run and a late total: row field stem -> model counter.
INT_PAIRS = {"prey_born": "born", "prey_caught": "caught", "prey_starved": "starved",
             "prey_moves": "moves", "prey_caught_after_move": "caught_after_move", "prey_grazers": "grazers",
             "prey_grazers_sharing": "grazers_sharing"}
FLOAT_PAIRS = {"grass_eaten": "grass_eaten", "grass_kept": "grass_kept", "grass_lost": "grass_lost",
               "prey_caught_store": "caught_store", "prey_starved_store": "starved_store",
               "prey_need_paid": "need_paid", "prey_correction": "correction", "grass_floor": "grass_floor"}
PREY_INT_FIELDS = ("prey_start", "prey_immigrants", "prey_value", "prey_cells", "prey_need_cells", "prey_food_steps",
                   "prey_late_steps", "prey_appeared_total", "prey_immigrated_total", "prey_standing_final",
                   "prey_standing_sum", "prey_standing_sum_late", "prey_standing_min", "prey_standing_max",
                   "prey_zero_steps", "prey_predator_weighted", "fed_individual_steps", "prey_move_steps",
                   "prey_move_steps_late", "grass_potential_total",
                   *(f"{stem}_{w}" for stem in INT_PAIRS for w in ("total", "late")))
PREY_FLOAT_FIELDS = ("grass_standing_final", "grass_standing_sum", "grass_standing_sum_late", "prey_store_final",
                     "prey_store_sum", "prey_store_sum_late", "prey_store_sum_max", "grass_residual_max",
                     "prey_store_residual_max", "prey_birth_residual_max",
                     *(f"{stem}_{w}" for stem in FLOAT_PAIRS for w in ("total", "late")))
# Reported ratios: field -> (numerator field, denominator field); "" when the denominator is 0.
RATIOS = {}
for _w, _steps, _sum in (("", "prey_food_steps", "prey_standing_sum"), ("_late", "prey_late_steps",
                                                                         "prey_standing_sum_late")):
    _t = "_late" if _w else "_total"
    RATIOS.update({
        f"prey_born_per_step{_w}": (f"prey_born{_t}", _steps),
        f"prey_caught_per_step{_w}": (f"prey_caught{_t}", _steps),
        f"prey_starved_per_step{_w}": (f"prey_starved{_t}", _steps),
        f"prey_standing_mean{_w}": (_sum, _steps),
        f"grass_standing_mean{_w}": (f"grass_standing_sum{_w}", _steps),
        f"grass_eaten_per_step{_w}": (f"grass_eaten{_t}", _steps),
        f"grass_lost_per_step{_w}": (f"grass_lost{_t}", _steps),
        f"prey_store_mean{_w}": (f"prey_store_sum{_w}", _sum),
        f"prey_caught_store_mean{_w}": (f"prey_caught_store{_t}", f"prey_caught{_t}"),
        f"prey_starved_store_mean{_w}": (f"prey_starved_store{_t}", f"prey_starved{_t}"),
        f"prey_grazers_sharing_share{_w}": (f"prey_grazers_sharing{_t}", f"prey_grazers{_t}"),
        f"prey_move_share{_w}": (f"prey_moves{_t}", f"prey_move_steps{_w}"),
        f"prey_caught_after_move_share{_w}": (f"prey_caught_after_move{_t}", f"prey_caught{_t}"),
    })
RATIOS.update({"fed_share": ("fed_individual_steps", "individual_steps_total"),
               "predators_per_prey_caught": ("prey_predator_weighted", "prey_caught_total")})


def prey_diagnostics(model, row: dict[str, Any]) -> dict[str, Any]:
    c, late = model.count, model.count_late
    first_zero = model.prey_first_zero_step
    out = {
        "prey_birth_rate": float(model.prey_birth_rate),
        "prey_move_probability": float(model.prey_move_probability),
        "prey_immigrants": int(model.prey_immigrants),
        "prey_start": int(model.prey_start),
        "grass_cap": float(model.grass_cap),
        "prey_store_cap": float(model.prey_store_cap),
        "prey_need_cells": int(model.prey_need_cells),
        "prey_need": float(model.prey_need),
        "grass_regrowth_per_cell": float(model.regrowth),
        "grass_potential_total": int(model.potential_per_step) * int(c["steps"]),
        "prey_value": int(model.prey_value),
        "prey_cells": int(model.cells),
        "prey_food_steps": int(c["steps"]),
        "prey_late_steps": int(late["steps"]),
        "prey_appeared_total": int(model.prey_appeared),
        "prey_immigrated_total": int(model.prey_immigrated),
        "prey_standing_final": int(len(model.prey_cell)),
        "prey_standing_sum": int(c["standing"]),
        "prey_standing_sum_late": int(late["standing"]),
        "prey_standing_min": int(model.prey_standing_min),
        "prey_standing_max": int(model.prey_standing_max),
        "prey_standing_max_step": int(model.prey_standing_max_step),
        "prey_first_zero_step": "" if first_zero is None else int(first_zero),
        "prey_zero_steps": int(model.prey_zero_steps),
        "prey_move_steps": int(c["move_steps"]),
        "prey_move_steps_late": int(late["move_steps"]),
        "prey_predator_weighted": int(model.prey_predator_weighted),
        "fed_individual_steps": int(model.fed_individual_steps),
        "grass_standing_final": float(model.grass.sum()),
        "grass_standing_sum": float(c["grass_standing"]),
        "grass_standing_sum_late": float(late["grass_standing"]),
        "prey_store_final": float(model.prey_store.sum()),
        "prey_store_sum": float(c["store"]),
        "prey_store_sum_late": float(late["store"]),
        "prey_store_sum_max": float(model.prey_store_sum_max),
        "grass_residual_max": float(model.grass_residual_max),
        "prey_store_residual_max": float(model.store_residual_max),
        "prey_birth_residual_max": float(model.birth_residual_max),
        "store_total_max": float(model.store_total_max),
    }
    for stem, key in INT_PAIRS.items():
        out[f"{stem}_total"], out[f"{stem}_late"] = int(c[key]), int(late[key])
    for stem, key in FLOAT_PAIRS.items():
        out[f"{stem}_total"], out[f"{stem}_late"] = float(c[key]), float(late[key])
    steps, n_late = out["prey_food_steps"], out["prey_late_steps"]
    out["units_caught_per_step"] = out["prey_value"] * out["prey_caught_total"] / steps if steps else ""
    out["units_caught_per_step_late"] = out["prey_value"] * out["prey_caught_late"] / n_late if n_late else ""
    both = {**row, **out}
    for name, (num, den) in RATIOS.items():
        out[name] = both[num] / both[den] if both[den] else ""
    return out


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    """Rung 11b's row from this rung's model (its whole-unit food fields count the units caught), plus the prey
    and grass fields and rung 11c's stability count."""
    cfg = model_config(arm, seed, steps, n_sites)
    if type(seed) is not int or cfg["random_seed"] != seed:
        raise RuntimeError(f"{arm}: the configuration's random seed {cfg['random_seed']!r} is not the row's seed "
                           f"{seed!r}: no run")
    model = ARM_CLASS[arm](cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()
        if model.extinct_step is not None:
            break
    if int(model.food_by_strategy.sum()) != int(model.prey_value) * int(model.count["caught"]):
        raise RuntimeError(f"{arm} seed {seed}: the food counters differ from the prey caught: no verdict")
    cfg_row = {**cfg}
    row = rung11a.build_row(model, rung11b.RUNG11A_ARM[arm], seed, cfg_row)
    row["arm"] = arm
    row["birth_placement"] = str(cfg["birth_placement"])
    row["food_source"] = str(cfg["food_source"])
    extinct = row["extinct_step"] != ""
    row["final_e2_success"] = int((not extinct) and meets_e2(float(row["final_mean_cooperation_rate"])))
    row.update(prey_diagnostics(model, row))
    row.update(rung11b.family_diagnostics(model))
    if arm in SHUFFLED_ARMS:
        row.update(rung11b.source_diagnostics(model))
    else:
        row.update({k: "" for k in rung11b.SOURCE_FIELDS})
    row["family_log"] = list(model.family_log)
    row["stable_share_entries"], row["share_entries_counted"] = stable_entries(row["share_history"], extinct)
    return row


def _run(task: tuple[str, int]) -> dict[str, Any]:
    started = time.time()
    row = run_arm(*task)
    row["wall_seconds"] = round(time.time() - started, 1)
    return row


# --- validation -----------------------------------------------------------------------------------------------------

def _ratio_ok(value: Any, num: float, den: float) -> bool:
    return (value == "" and den == 0) or (den > 0 and isinstance(value, float)
                                          and math.isclose(value, num / den, rel_tol=1e-12, abs_tol=1e-15))


def _balance_ok(terms: list[float], total: float) -> bool:
    """Signed terms that should add up to `total`. The terms are sums of up to 50,000 floats, so the tolerance
    scales with what passed through the balance."""
    return abs(sum(terms) - total) <= 1e-9 * (sum(abs(t) for t in terms) + abs(total)) + 1e-6


@contextlib.contextmanager
def _rung_bounds():
    """Rung 11a's validators read the bounds on N and on the total store from its module constants (rung 10's
    8,000 and 200,000, which assume a fixed inflow). This rung's bounds are put in their place for the duration of
    a validation call and restored afterwards."""
    old = (rung11a.REGISTERED_N_MAX, rung11a.REGISTERED_ENERGY_MAX)
    rung11a.REGISTERED_N_MAX, rung11a.REGISTERED_ENERGY_MAX = m13.N_BOUND, m13.ENERGY_BOUND
    try:
        yield
    finally:
        rung11a.REGISTERED_N_MAX, rung11a.REGISTERED_ENERGY_MAX = old


def validate_prey(r: dict[str, Any], where: str) -> None:
    """The balances of the prey, their stores and the grass over the run, in place of rung 11a's "food is 2,000
    units per step"."""
    steps = r["history_length"]
    eps = 1e-6
    for f in PREY_INT_FIELDS:
        if not (_int(r[f]) and r[f] >= 0):
            raise RuntimeError(f"invalid {f}={r[f]!r} in {where}: no verdict")
    # Sums of non-negative amounts and absolute residuals are non-negative. A step's regrowth kept is a difference
    # of two sums and the regrowth lost is F minus it, so those totals may come out below 0 by rounding.
    rounding = {f"{stem}_{w}" for stem in ("grass_kept", "grass_lost") for w in ("total", "late")}
    for f in (*PREY_FLOAT_FIELDS, "prey_need", "grass_regrowth_per_cell", "grass_cap", "prey_store_cap"):
        if not (isinstance(r[f], float) and math.isfinite(r[f]) and r[f] >= (-eps if f in rounding else 0.0)):
            raise RuntimeError(f"invalid {f}={r[f]!r} in {where}: no verdict")
    value, late, cells, start = r["prey_value"], r["prey_late_steps"], r["prey_cells"], r["prey_start"]
    early = steps - late
    born, born_late, immigrated = r["prey_born_total"], r["prey_born_late"], r["prey_immigrated_total"]
    caught, caught_late = r["prey_caught_total"], r["prey_caught_late"]
    starved, starved_late, standing = r["prey_starved_total"], r["prey_starved_late"], r["prey_standing_final"]
    s_sum, s_late, s_min, s_max = (r["prey_standing_sum"], r["prey_standing_sum_late"], r["prey_standing_min"],
                                   r["prey_standing_max"])
    cap, store_cap, need, g = r["grass_cap"], r["prey_store_cap"], r["prey_need"], r["grass_regrowth_per_cell"]
    potential = r["grass_potential_total"]
    if not (value == PREY_VALUE == r["catch_size"] and cells == r["grid_side"] * r["grid_side"]
            and r["prey_food_steps"] == steps and late == r["late_steps"]
            and immigrated == r["prey_immigrants"] * steps
            and r["prey_appeared_total"] == start + born + immigrated
            and potential == r["food_per_step"] * steps
            and math.isclose(g, r["food_per_step"] / cells, rel_tol=1e-12)
            and math.isclose(need, r["prey_need_cells"] * g, rel_tol=1e-12) and need > 0.0):
        raise RuntimeError(f"prey steps, cells, value, need or arrivals are inconsistent in {where}: no verdict")
    if not (_int(r["food_units_total"]) and all(_int(r[f"food_units_{n}"]) and r[f"food_units_{n}"] >= 0
                                                for n in STRATEGY_NAMES)
            and r["prey_appeared_total"] == caught + starved + standing
            and r["food_units_total"] == value * caught
            and sum(r[f"food_units_{n}"] for n in STRATEGY_NAMES) == r["food_units_total"]
            and all(r[f"food_units_{n}"] % value == 0 for n in STRATEGY_NAMES)):
        raise RuntimeError(f"prey balance does not close in {where}: no verdict")
    # Any number of prey may share a cell, so the standing prey are limited only by the rung's bound. Births of a
    # step are at most the prey standing before it (the start, then each step's standing prey except the last).
    # What leaves in a window (caught or starved) is at most what arrived in it plus what stood before it.
    first_zero = r["prey_first_zero_step"]
    top_step = r["prey_standing_max_step"]
    if not (s_min <= min(start, standing) and max(start, standing) <= s_max <= m13.PREY_BOUND
            and (steps == 0 or s_min * steps <= s_sum <= s_max * steps)
            and (late == 0 or s_min * late <= s_late <= s_max * late)
            and s_late <= s_sum and s_sum - s_late <= s_max * early
            and _int(top_step) and -1 <= top_step < max(steps, 1) and (top_step == -1) == (s_max == start)
            and born <= start + s_sum - (standing if steps else 0)
            and born_late <= born and caught_late <= caught and starved_late <= starved
            and born - born_late <= start + (s_sum - s_late)
            and caught_late + starved_late <= born_late + r["prey_immigrants"] * late + s_max
            and r["prey_zero_steps"] <= steps
            and ((first_zero == "" and r["prey_zero_steps"] == 0 and (s_min > 0 or steps == 0))
                 or (_int(first_zero) and 0 <= first_zero < steps and s_min == 0
                     # the steps from the first zero on, less the last one if prey stand at the end
                     and 1 <= r["prey_zero_steps"] <= steps - first_zero - (standing > 0)))
            and s_sum <= s_max * (steps - r["prey_zero_steps"])
            and r["fed_individual_steps"] <= min(caught, r["individual_steps_total"])
            and (r["fed_individual_steps"] > 0) == (caught > 0)
            # an individual-step has one strategy, so every strategy with food has at least one fed step
            and r["fed_individual_steps"] >= sum(r[f"food_units_{n}"] > 0 for n in STRATEGY_NAMES)
            and all(r[f"food_units_{n}"] == 0 or r[f"individual_steps_{n}"] > 0 for n in STRATEGY_NAMES)
            and r["prey_predator_weighted"] >= caught
            and (caught == 0 or r["prey_predator_weighted"] <= caught * r["n_before_max"])):
        raise RuntimeError(f"prey quantities out of range in {where}: no verdict")
    # Movement. The prey standing before a step's movement are those standing after the previous step (the start
    # for the first), so the prey-steps follow from the standing sums.
    p_steps, p_late = r["prey_move_steps"], r["prey_move_steps_late"]
    moves, moves_late = r["prey_moves_total"], r["prey_moves_late"]
    cam, cam_late = r["prey_caught_after_move_total"], r["prey_caught_after_move_late"]
    if not (p_steps == (start + s_sum - standing if steps else 0)
            and p_late <= p_steps and p_late <= s_max * late and p_steps - p_late <= s_max * early
            and (late == 0 or late == steps or s_late - standing <= p_late <= s_late - standing + s_max)
            and moves <= p_steps and moves_late <= p_late and moves_late <= moves
            and moves - moves_late <= p_steps - p_late
            and cam <= min(moves, caught) and cam_late <= min(moves_late, caught_late) and cam_late <= cam
            and cam - cam_late <= min(moves - moves_late, caught - caught_late)):
        raise RuntimeError(f"prey movement counts are inconsistent in {where}: no verdict")
    # Grazing. The prey that graze in a step are those left after capture: the step's starved and its survivors.
    # A prey shares a cell only with another one, so the sharing count of a step is 0 or at least 2.
    grazers, grazers_late = r["prey_grazers_total"], r["prey_grazers_late"]
    sharing, sharing_late = r["prey_grazers_sharing_total"], r["prey_grazers_sharing_late"]
    if not (grazers == starved + s_sum and grazers_late == starved_late + s_late
            and sharing <= grazers and sharing_late <= grazers_late and sharing_late <= sharing
            and sharing - sharing_late <= grazers - grazers_late and sharing != 1 and sharing_late != 1):
        raise RuntimeError(f"grazing counts are inconsistent in {where}: no verdict")
    # Grass: regrowth kept + lost at the cap = F per step; kept (+ what the floor at 0 added) = eaten + standing.
    kept, lost, eaten, floor = (r["grass_kept_total"], r["grass_lost_total"], r["grass_eaten_total"],
                                r["grass_floor_total"])
    if not (_balance_ok([kept, lost], float(potential))
            and _balance_ok([kept, floor, -eaten], r["grass_standing_final"])
            and (cap, store_cap) == (GRASS_CAP, PREY_STORE_CAP)
            and r["grass_standing_final"] <= cap * cells + eps
            and r["grass_standing_sum"] <= cap * cells * steps + eps
            and r["grass_standing_sum_late"] <= min(r["grass_standing_sum"], cap * cells * late) + eps
            and floor <= m13.BALANCE_TOL * steps and r["grass_floor_late"] <= floor + eps
            and r["grass_residual_max"] <= m13.BALANCE_TOL
            and kept <= potential + eps and lost <= potential + eps and eaten <= kept + floor + eps
            and r["grass_kept_late"] <= kept + eps and r["grass_lost_late"] <= lost + eps
            and r["grass_eaten_late"] <= eaten + eps
            and _balance_ok([r["grass_kept_late"], r["grass_lost_late"]], float(r["food_per_step"] * late))
            and r["grass_eaten_late"] <= r["food_per_step"] * late + cap * cells + eps
            and eaten <= store_cap * grazers + eps and r["grass_eaten_late"] <= store_cap * grazers_late + eps):
        raise RuntimeError(f"grass balance does not close in {where}: no verdict")
    # Prey stores: start + immigrants + eaten - caught - starved (after grazing, before the need) - need paid by
    # the survivors + correction = stores at the end. A starved prey held less than the need after grazing.
    c_store, s_store, paid, corr = (r["prey_caught_store_total"], r["prey_starved_store_total"],
                                    r["prey_need_paid_total"], r["prey_correction_total"])
    if not (_balance_ok([store_cap * start, store_cap * immigrated, eaten, -c_store, -s_store, -paid, corr],
                        r["prey_store_final"])
            and math.isclose(paid, need * s_sum, rel_tol=1e-9, abs_tol=eps)
            and math.isclose(r["prey_need_paid_late"], need * s_late, rel_tol=1e-9, abs_tol=eps)
            and r["prey_store_final"] <= store_cap * standing + eps
            and r["prey_store_sum"] <= store_cap * s_sum + eps
            and r["prey_store_sum_late"] <= min(r["prey_store_sum"], store_cap * s_late) + eps
            and max(store_cap * start, r["prey_store_final"]) - eps <= r["prey_store_sum_max"]
            <= min(m13.PREY_ENERGY_BOUND, store_cap * s_max) * (1 + 1e-9)
            and c_store <= store_cap * caught + eps and r["prey_caught_store_late"] <= min(
                c_store, store_cap * caught_late) + eps
            and s_store <= need * starved + eps and r["prey_starved_store_late"] <= min(
                s_store, need * starved_late) + eps
            and corr <= m13.STARVE_TOL * max(s_sum, 1) and r["prey_correction_late"] <= corr + eps
            and r["prey_store_residual_max"] <= m13.BALANCE_TOL
            and r["prey_birth_residual_max"] <= m13.BALANCE_TOL):
        raise RuntimeError(f"prey stores do not balance in {where}: no verdict")
    pairs = [(f"{stem}_total", f"{stem}_late") for stem in (*INT_PAIRS, *FLOAT_PAIRS)] + [
        ("prey_standing_sum", "prey_standing_sum_late"), ("prey_move_steps", "prey_move_steps_late"),
        ("grass_standing_sum", "grass_standing_sum_late"), ("prey_store_sum", "prey_store_sum_late")]
    if late == steps and any(r[a] != r[b] for a, b in pairs):
        raise RuntimeError(f"late prey or grass totals differ from the whole run in {where}: no verdict")
    if late == 0 and any(r[b] != 0 for _, b in pairs):
        raise RuntimeError(f"late prey or grass totals without late steps in {where}: no verdict")
    top = r["store_total_max"]
    if not (isinstance(top, float) and math.isfinite(top)
            and r["n_start"] * 100.0 - 1e-6 <= top <= m13.ENERGY_BOUND * (1 + 1e-9)):
        raise RuntimeError(f"the highest total store is out of range in {where}: no verdict")
    if not (_ratio_ok(r["units_caught_per_step"], value * caught, steps)
            and _ratio_ok(r["units_caught_per_step_late"], value * caught_late, late)
            and all(_ratio_ok(r[name], r[num], r[den]) for name, (num, den) in RATIOS.items())
            and all(_ratio_ok(r[f"food_per_individual_step_{n}"], r[f"food_units_{n}"],
                              r[f"individual_steps_{n}"]) for n in STRATEGY_NAMES)):
        raise RuntimeError(f"a prey or grass rate contradicts its totals in {where}: no verdict")


def validate_row(r: dict[str, Any], steps: int | None = None) -> None:
    steps = STEPS if steps is None else steps
    arm = r["arm"]
    where = f"{arm} seed {r['seed']}"
    if arm not in ARMS:
        raise RuntimeError(f"unregistered arm in {where}: no verdict")
    for key, value in REGISTERED[arm].items():
        expected = steps if key == "simulation_steps" else value
        if r[key] != expected or type(r[key]) is not type(expected):
            raise RuntimeError(f"{key}={r[key]!r} differs from the registered {expected!r} in {where}: no verdict")
    # A run is extinct exactly when no predator is left at the end (the inherited checks do not tie the two).
    if not _int(r["n_after_final"]) or (r["extinct_step"] != "") != (r["n_after_final"] == 0):
        raise RuntimeError(f"extinction status contradicts the final N in {where}: no verdict")
    validate_prey(r, where)
    # Rung 11a's body checks, with its fixed-inflow identity (food units = F x steps, in whole units) given
    # placeholder values: that identity is replaced by `validate_prey` above.
    placeholder = {f"food_units_{n}": 0 for n in STRATEGY_NAMES}
    placeholder["food_units_total"] = placeholder[f"food_units_{STRATEGY_NAMES[0]}"] = \
        r["food_per_step"] * r["history_length"]
    with _rung_bounds():
        rung11a.validate_row_body({**r, **placeholder, "arm": rung11b.RUNG11A_ARM[arm]}, where, steps)
        rung11b.validate_family(r, where)
    expected = stable_entries(r["share_history"], r["extinct_step"] != "")
    got = (r["stable_share_entries"], r["share_entries_counted"])
    if not all(_int(x) for x in got) or got != expected or not 0 <= got[0] <= got[1]:
        raise RuntimeError(f"stability count contradicts the share history in {where}: no verdict")


def validate(rows: list[dict[str, Any]], steps: int | None = None) -> None:
    if any(type(r["seed"]) is not int for r in rows):
        raise RuntimeError("non-integer seed: no verdict")
    if sorted((r["arm"], r["seed"]) for r in rows) != sorted((a, s) for a in ARMS for s in SEEDS):
        raise RuntimeError("runs missing or duplicated: no verdict")
    for r in rows:
        validate_row(r, steps)


# --- verdict --------------------------------------------------------------------------------------------------------


def decide(e1: dict[str, int], e2: dict[str, int]) -> tuple[bool, str]:
    """The registered pass rule and the outcome-table reading with prey that breed, move, eat grass and starve, from the E1 and E2 counts per
    arm. E1 implies E2, so a shuffled arm exceeds the control limit exactly when its E2 count is 21 or more."""
    counts = ", ".join(f"{a} E1 {e1[a]} E2 {e2[a]}" for a in SHUFFLED_ARMS)
    tests_ok = {arm: e1[arm] >= TEST_PASS_MIN for arm in TEST_ARMS}
    below = {arm: e1[arm] <= CONTROL_PASS_MAX and e2[arm] <= CONTROL_PASS_MAX for arm in SHUFFLED_ARMS}
    if not all(tests_ok.values()):
        failed = [PLACEMENT[a] for a in TEST_ARMS if not tests_ok[a]]
        return False, (f"not met; with prey that breed, move, eat grass and starve the test arm failed under {' and '.join(failed)} births "
                       f"(shuffled: {counts})")
    tail = ("this test cannot attribute the cooperation specifically to intact partner-indexed records as opposed "
            "to redirected reads; mechanism unresolved")
    r_ok, l_ok = below["grid_shuffled"], below["local_shuffled"]
    if r_ok and l_ok:
        return True, "met: consistent with direct reciprocity under both birth rules with prey that breed, move, eat grass and starve"
    if r_ok:
        where = "with parent-cell births"
    elif l_ok:
        where = "under random births"
    else:
        where = "under both birth rules"
    return False, (f"not met: with prey that breed, move, eat grass and starve, more shuffled runs than the control allows end cooperative "
                   f"{where} ({counts}); {tail}")


def verdict(rows: list[dict[str, Any]]) -> tuple[bool, str, dict[str, int], dict[str, int]]:
    validate(rows)
    e1 = {arm: sum(r["final_threshold_success"] for r in rows if r["arm"] == arm) for arm in ARMS}
    e2 = {arm: sum(r["final_e2_success"] for r in rows if r["arm"] == arm) for arm in ARMS}
    met, reading = decide(e1, e2)
    return met, reading, e1, e2


def registered_tasks() -> list[tuple[str, int]]:
    """Every (arm, seed) once; the slow (large-N) arms first, so the pool ends with short tasks."""
    order = ("grid_test", "local_test", "local_shuffled", "grid_shuffled")
    return [(arm, seed) for arm in order for seed in SEEDS]


def _write_row_log_atomically(rows: list[dict[str, Any]], commit: str, out: Path) -> None:
    tmp = out.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({"commit": commit, "arm": r["arm"], "seed": r["seed"],
                                **{k: r[k] for k in LOG_KEYS}}) + "\n")
    os.replace(tmp, out)


def run_all(imap, commit: str, out_dir: Path):
    """Pre-run check, all registered tasks, each finished row appended to a provisional JSON-lines file, then the
    verdict, the final CSV and the per-row log (only for a complete, valid set)."""
    check_setup()
    tasks = registered_tasks()
    out_dir.mkdir(parents=True, exist_ok=True)
    partial = out_dir / "rung13d_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            r = row["fam_r_pair_steps_late"]
            print(f"[rung13d] {len(rows):3d}/{len(tasks)} {row['arm']:14s} seed {row['seed']} "
                  f"E1 {row['final_threshold_success']} E2 {row['final_e2_success']} N {row['n_after_final']} "
                  f"prey {row['prey_standing_final']} caught {row['prey_caught_per_step_late'] or 0:.1f} "
                  f"starved {row['prey_starved_per_step_late'] or 0:.1f} r {r if r == '' else round(r, 3)} "
                  f"stable {row['stable_share_entries']}/{row['share_entries_counted']} "
                  f"({row['wall_seconds']:.0f} s; elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, reading, e1, e2 = verdict(rows)  # raises before any output is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    _write_row_log_atomically(rows, commit, out_dir / "rung13d_row_log.jsonl")
    rung6b._write_csv_atomically([{k: v for k, v in r.items() if k not in LOG_KEYS} for r in rows], commit,
                                 out_dir / "rung13d_replicates.csv")
    return met, reading, e1, e2, rows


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
        met, reading, e1, e2, rows = run_all(lambda f, t: pool.imap_unordered(f, t, chunksize=1), commit, OUT_DIR)
    print(f"[rung13d] commit {commit}")
    print(f"[rung13d] wrote {OUT_DIR / 'rung13d_replicates.csv'} and {OUT_DIR / 'rung13d_row_log.jsonl'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows if r[k] != "") / max(1, sum(r[k] != "" for r in arm_rows))  # noqa: E731
        print(f"[rung13d] {arm:14s} E1 {e1[arm]:3d}/{n}  E2 {e2[arm]:3d}/{n}"
              f"  coop {mean('final_mean_cooperation_rate'):.3f}  recip {mean('final_reciprocal_strategy_frequency'):.3f}"
              f"  ALLD {mean('final_ALLD_frequency'):.3f}  ALLC {mean('final_ALLC_frequency'):.3f}"
              f"  N late {mean('n_after_mean_late'):.0f}  prey late {mean('prey_standing_mean_late'):.0f}"
              f"  caught late {mean('prey_caught_per_step_late'):.1f}"
              f"  starved late {mean('prey_starved_per_step_late'):.1f}"
              f"  grass late {mean('grass_standing_mean_late'):.0f}"
              f"  r late {mean('fam_r_pair_steps_late'):.3f}  po {mean('fam_po_share'):.3f}"
              f"  unpaired {mean('unpaired_share'):.3f}"
              f"  stable {mean('stable_share_entries'):.1f}/{mean('share_entries_counted'):.0f}"
              f"  predators died out {sum(r['extinct_step'] != '' for r in arm_rows)}"
              f"  runs with no prey at some step {sum(r['prey_zero_steps'] > 0 for r in arm_rows)}")
    print(f"[rung13d] verdict: {'MET' if met else 'NOT MET'}: {reading}")


if __name__ == "__main__":
    main()
