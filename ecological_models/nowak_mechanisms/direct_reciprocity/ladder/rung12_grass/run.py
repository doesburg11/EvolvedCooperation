#!/usr/bin/env python3
"""Rung 12 of the direct-reciprocity ladder: food from local renewable grass, on top of rung 11b.

Pre-registration: ../README.md, section "Rung 12" (agreed 2026-12-07). Rung 11b's configuration (movement 0.2) plus
`food_source` = "grass" and `grass_cap` = 20.0, seeds 1700-1799, four registered arms:

- grid_test:      `GrassGridTest`, random births;
- grid_shuffled:  `GrassGridShuffled`, random births;
- local_test:     `GrassLocalTest`, parent-cell births;
- local_shuffled: `GrassLocalShuffled`, parent-cell births.

Endpoints from history entry 50,000 (rung 11b's): E1 (cooperation >= 0.60, reciprocal >= 0.50, ALLD <= 0.25) and
E2 (cooperation >= 0.60). Met if both test arms meet E1 in >= 80/100 runs and both shuffled arms meet E1 in
<= 20/100 and E2 in <= 20/100. The run stops before simulating if any arm's effective configuration or class
differs, or if rung 11b's own setup check fails.

Outputs: `data/rung12_replicates.csv` and `data/rung12_row_log.jsonl`, written only for a complete, valid set;
`data/rung12_partial.jsonl` is provisional.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung12_grass.run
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

from ..rung6b_bounded_memory import run as rung6b
from ..rung11a_grid import run as rung11a
from ..rung11b_local_births import run as rung11b
from ..rung11c_slow_movement.run import stable_entries
from . import model as m12
from .model import GrassGridShuffled, GrassGridTest, GrassLocalShuffled, GrassLocalTest

STEPS = 50_000
N_START = 2000
FOOD_SOURCE = "grass"
GRASS_CAP = 20.0
SEEDS = list(range(1700, 1800))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("grid_test", "grid_shuffled", "local_test", "local_shuffled")
TEST_ARMS = ("grid_test", "local_test")
SHUFFLED_ARMS = ("grid_shuffled", "local_shuffled")
PLACEMENT = {arm: rung11b.PLACEMENT[arm] for arm in ARMS}
ARM_CLASS = {"grid_test": GrassGridTest, "grid_shuffled": GrassGridShuffled, "local_test": GrassLocalTest,
             "local_shuffled": GrassLocalShuffled}
REGISTERED_CLASS = {"grid_test": "GrassGridTest", "grid_shuffled": "GrassGridShuffled",
                    "local_test": "GrassLocalTest", "local_shuffled": "GrassLocalShuffled"}
LOG_KEYS = rung11b.LOG_KEYS
STRATEGY_NAMES = rung11b.STRATEGY_NAMES
NEW_KEYS = {"food_source", "grass_cap"}

fingerprint = rung6b.fingerprint
scientific = rung6b.scientific
meets_e2 = rung11b.meets_e2
_int = rung11a._int

# Rung 11b's frozen literals plus the grass rule.
FROZEN = {arm: {**rung11b.FROZEN[arm], "food_source": FOOD_SOURCE, "grass_cap": GRASS_CAP} for arm in ARMS}
# Pinned independently of rung 11b's current code (computed 2026-12-07 from rung 11b's literal at its run commit
# 3d052da): a later edit to an earlier rung's literal makes check_setup stop.
PINNED_FINGERPRINT = {"grid_test": "8543389aa8bafc39", "grid_shuffled": "8543389aa8bafc39",
                      "local_test": "02d4b3eeefc05230", "local_shuffled": "02d4b3eeefc05230"}
# Rung 11b's own pinned fingerprints, repeated here so that this runner notices if they are moved.
RUNG11B_PINNED = {"grid_test": "d18be875c4a7bb37", "grid_shuffled": "d18be875c4a7bb37",
                  "local_test": "6d91305dec13e633", "local_shuffled": "6d91305dec13e633"}

REGISTERED = {
    arm: {**{k: v for k, v in rung11b.REGISTERED[arm].items() if k not in ("model_class", "config_fingerprint")},
          "food_source": FOOD_SOURCE,
          "grass_cap": GRASS_CAP,
          "model_class": REGISTERED_CLASS[arm],
          "config_fingerprint": PINNED_FINGERPRINT[arm]}
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    cfg = rung11b.model_config(arm, seed, steps, n_sites)
    cfg["food_source"] = FOOD_SOURCE
    cfg["grass_cap"] = GRASS_CAP
    return cfg


def check_setup() -> None:
    """Stop before any simulation if rung 11b's checks fail or an arm differs from rung 11b in anything but the
    food rule."""
    rung11b.check_setup()
    registered_objects = {"GrassGridTest": GrassGridTest, "GrassGridShuffled": GrassGridShuffled,
                          "GrassLocalTest": GrassLocalTest, "GrassLocalShuffled": GrassLocalShuffled}
    if (FOOD_SOURCE, GRASS_CAP, m12.FOOD_SOURCE) != ("grass", 20.0, "grass") or rung11b.COOP_MIN != 0.60 \
            or (rung11b.STEPS, rung11b.N_START) != (STEPS, N_START):
        raise RuntimeError("food rule, horizon, start size or E2 threshold differ from the registration: no run")
    if SEEDS != list(range(1700, 1800)) or (STEPS, N_START, TEST_PASS_MIN, CONTROL_PASS_MAX) != (50_000, 2000, 80, 20) \
            or ARMS != ("grid_test", "grid_shuffled", "local_test", "local_shuffled") \
            or TEST_ARMS != ("grid_test", "local_test") or SHUFFLED_ARMS != ("grid_shuffled", "local_shuffled"):
        raise RuntimeError("seeds, arms, horizon or pass counts differ from the registration: no run")
    for arm in ARMS:
        for seed in SEEDS:
            if model_config(arm, seed)["random_seed"] != seed:
                raise RuntimeError(f"{arm}: the configuration's random seed is not the registered seed {seed}: no run")
    for arm in ARMS:
        if rung11b.PINNED_FINGERPRINT[arm] != RUNG11B_PINNED[arm]:
            raise RuntimeError(f"{arm}: rung 11b's pinned fingerprint was moved: no run")
        if fingerprint(FROZEN[arm]) != PINNED_FINGERPRINT[arm]:
            raise RuntimeError(f"{arm}: frozen configuration differs from the pinned one: no run")
        cls = ARM_CLASS[arm]
        if cls is not registered_objects[REGISTERED_CLASS[arm]] or cls.__name__ != REGISTERED_CLASS[arm] \
                or cls.__mro__[1] is not m12.GrassMixin or cls.__mro__[2] is not rung11b.ARM_CLASS[arm]:
            raise RuntimeError(f"{arm}: model class is not the registered {REGISTERED_CLASS[arm]} (the grass rule "
                               f"on rung 11b's {rung11b.REGISTERED_CLASS[arm]}): no run")
        if cls.birth_placement != PLACEMENT[arm]:
            raise RuntimeError(f"{arm}: class placement differs from the registered {PLACEMENT[arm]}: no run")
        effective = scientific(model_config(arm, SEEDS[0]))
        if effective != FROZEN[arm]:
            diff = sorted(k for k in effective.keys() | FROZEN[arm].keys() if effective.get(k) != FROZEN[arm].get(k))
            raise RuntimeError(f"{arm}: effective configuration differs from the frozen one in {diff}: no run")
        old = scientific(rung11b.model_config(arm, SEEDS[0]))
        if {k for k in effective.keys() | old.keys() if effective.get(k) != old.get(k)} != NEW_KEYS:
            raise RuntimeError(f"{arm}: differs from rung 11b in more than the food rule: no run")


# --- grass diagnostics ----------------------------------------------------------------------------------------------


def grass_diagnostics(model, row: dict[str, Any]) -> dict[str, Any]:
    steps = int(model.grass_food_steps)
    late = int(model.grass_late_steps)
    eaten = float(model.grass_eaten)
    ind = int(row["individual_steps_total"])
    out: dict[str, Any] = {
        "grass_regrowth_per_cell": float(model.regrowth),
        "grass_cells": int(model.cells),
        "grass_food_steps": steps,
        "grass_late_steps": late,
        "grass_potential_total": int(model.potential_per_step) * steps,
        "grass_grown_total": float(model.grass_grown),
        "grass_lost_total": float(model.grass_lost),
        "grass_eaten_total": eaten,
        "grass_eaten_late": float(model.grass_eaten_late),
        "grass_standing_final": float(model.grass.sum()),
        "grass_standing_sum": float(model.grass_standing_sum),
        "grass_standing_sum_late": float(model.grass_standing_sum_late),
        "grass_eaten_per_step": eaten / steps if steps else "",
        "grass_eaten_per_step_late": float(model.grass_eaten_late) / late if late else "",
        "grass_standing_mean": float(model.grass_standing_sum) / steps if steps else "",
        "grass_standing_mean_late": float(model.grass_standing_sum_late) / late if late else "",
        "fed_individual_steps": int(model.fed_individual_steps),
        "fed_share": int(model.fed_individual_steps) / ind if ind else "",
        "grass_occupant_weighted": float(model.grass_occupant_weighted),
        "occupants_per_unit_eaten": float(model.grass_occupant_weighted) / eaten if eaten > 0 else "",
        "grass_residual_max": float(model.grass_residual_max),
    }
    for sid, name in enumerate(STRATEGY_NAMES):
        units = float(model.grass_eaten_by_strategy[sid])
        steps_k = int(row[f"individual_steps_{name}"])
        out[f"grass_eaten_{name}"] = units
        out[f"food_per_individual_step_{name}"] = units / steps_k if steps_k else ""
    return out


INHERITED_FOOD_FIELDS = ("food_units_total", *(f"food_units_{n}" for n in STRATEGY_NAMES))


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    """Rung 11b's row from this rung's model, with the integer food fields replaced by the grass fields, plus
    rung 11c's stability count."""
    cfg = model_config(arm, seed, steps, n_sites)
    if type(seed) is not int or cfg["random_seed"] != seed:
        raise RuntimeError(f"{arm}: the configuration's random seed {cfg['random_seed']!r} is not the row's seed "
                           f"{seed!r}: no run")
    model = ARM_CLASS[arm](cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()
        if model.extinct_step is not None:
            break
    if int(model.food_by_strategy.sum()) != 0 or int(model.food_squared_sum) != 0:
        raise RuntimeError(f"{arm} seed {seed}: the inherited catch counters were used: no verdict")
    cfg_row = {**cfg}
    row = rung11a.build_row(model, rung11b.RUNG11A_ARM[arm], seed, cfg_row)
    for key in INHERITED_FOOD_FIELDS:
        del row[key]
    row["arm"] = arm
    row["birth_placement"] = str(cfg["birth_placement"])
    row["food_source"] = str(cfg["food_source"])
    row["grass_cap"] = float(cfg["grass_cap"])
    extinct = row["extinct_step"] != ""
    row["final_e2_success"] = int((not extinct) and meets_e2(float(row["final_mean_cooperation_rate"])))
    row.update(grass_diagnostics(model, row))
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

GRASS_FLOAT_FIELDS = ("grass_grown_total", "grass_lost_total", "grass_eaten_total", "grass_eaten_late",
                      "grass_standing_final", "grass_standing_sum", "grass_standing_sum_late",
                      "grass_occupant_weighted", "grass_residual_max",
                      *(f"grass_eaten_{n}" for n in STRATEGY_NAMES))


def _close(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-6)


def _ratio_ok(value: Any, num: float, den: float) -> bool:
    return (value == "" and den == 0) or (den > 0 and isinstance(value, float)
                                          and math.isclose(value, num / den, rel_tol=1e-12, abs_tol=1e-15))


def validate_grass(r: dict[str, Any], where: str) -> None:
    """The grass balance over the run, in place of rung 11a's "food is 2,000 units per step"."""
    if any(k in r for k in INHERITED_FOOD_FIELDS):
        raise RuntimeError(f"inherited catch fields in {where}: no verdict")
    steps = r["history_length"]
    cells = r["grid_side"] * r["grid_side"]
    for f in GRASS_FLOAT_FIELDS:
        if not (isinstance(r[f], float) and math.isfinite(r[f]) and r[f] >= -1e-6):
            raise RuntimeError(f"invalid {f}={r[f]!r} in {where}: no verdict")
    if not (_int(r["grass_food_steps"]) and r["grass_food_steps"] == steps and r["grass_cells"] == cells
            and _int(r["grass_late_steps"]) and r["grass_late_steps"] == r["late_steps"]
            and _int(r["grass_potential_total"]) and r["grass_potential_total"] == r["food_per_step"] * steps
            and isinstance(r["grass_regrowth_per_cell"], float)
            and math.isclose(r["grass_regrowth_per_cell"], r["food_per_step"] / cells, rel_tol=1e-12)):
        raise RuntimeError(f"grass steps, cells or possible regrowth are inconsistent in {where}: no verdict")
    if not (_close(r["grass_grown_total"] + r["grass_lost_total"], float(r["grass_potential_total"]))
            and _close(r["grass_grown_total"], r["grass_eaten_total"] + r["grass_standing_final"])
            and _close(sum(r[f"grass_eaten_{n}"] for n in STRATEGY_NAMES), r["grass_eaten_total"])):
        raise RuntimeError(f"grass balance does not close in {where}: no verdict")
    if not (r["grass_standing_final"] <= r["grass_cap"] * cells + 1e-6
            and r["grass_eaten_late"] <= r["grass_eaten_total"] + 1e-6
            and r["grass_standing_sum_late"] <= r["grass_standing_sum"] + 1e-6
            and r["grass_standing_sum"] <= r["grass_cap"] * cells * steps + 1e-6
            and r["grass_residual_max"] <= m12.GRASS_TOL
            and r["grass_occupant_weighted"] >= r["grass_eaten_total"] - 1e-6):
        raise RuntimeError(f"grass quantities out of range in {where}: no verdict")
    # With positive regrowth every living individual eats in every food phase, and at least one occupied cell
    # yields at least one step of regrowth.
    g = r["grass_regrowth_per_cell"]
    if not (_int(r["fed_individual_steps"]) and r["fed_individual_steps"] == r["individual_steps_total"]):
        raise RuntimeError(f"not every individual-step was fed in {where}: no verdict")
    if not (r["grass_eaten_total"] >= g * steps - 1e-6 and r["grass_eaten_late"] >= g * r["grass_late_steps"] - 1e-6
            and r["grass_eaten_total"] - r["grass_eaten_late"] >= g * (steps - r["grass_late_steps"]) - 1e-6
            and r["grass_eaten_total"] <= r["grass_potential_total"] + 1e-6
            and r["grass_eaten_late"] <= r["food_per_step"] * r["grass_late_steps"]
            + r["grass_cap"] * cells + 1e-6):
        raise RuntimeError(f"grass eaten is outside its possible range in {where}: no verdict")
    if r["grass_late_steps"] == steps and not (r["grass_eaten_late"] == r["grass_eaten_total"]
                                               and r["grass_standing_sum_late"] == r["grass_standing_sum"]):
        raise RuntimeError(f"late grass totals differ from the whole run in {where}: no verdict")
    if r["grass_late_steps"] == 0 and (r["grass_eaten_late"] != 0.0 or r["grass_standing_sum_late"] != 0.0):
        raise RuntimeError(f"late grass totals without late steps in {where}: no verdict")
    if not (_ratio_ok(r["grass_eaten_per_step"], r["grass_eaten_total"], steps)
            and _ratio_ok(r["grass_eaten_per_step_late"], r["grass_eaten_late"], r["grass_late_steps"])
            and _ratio_ok(r["grass_standing_mean"], r["grass_standing_sum"], steps)
            and _ratio_ok(r["grass_standing_mean_late"], r["grass_standing_sum_late"], r["grass_late_steps"])
            and _ratio_ok(r["fed_share"], r["fed_individual_steps"], r["individual_steps_total"])
            and (_ratio_ok(r["occupants_per_unit_eaten"], r["grass_occupant_weighted"], r["grass_eaten_total"])
                 or (r["occupants_per_unit_eaten"] == "" and r["grass_eaten_total"] <= 0.0))
            and all(_ratio_ok(r[f"food_per_individual_step_{n}"], r[f"grass_eaten_{n}"],
                              r[f"individual_steps_{n}"]) for n in STRATEGY_NAMES)):
        raise RuntimeError(f"a grass rate contradicts its totals in {where}: no verdict")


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
    validate_grass(r, where)
    # Rung 11a's body checks, with its fixed-inflow identity (food units = F x steps, in whole units) given
    # placeholder values: that identity is replaced by `validate_grass` above.
    placeholder = {f"food_units_{n}": 0 for n in STRATEGY_NAMES}
    placeholder["food_units_total"] = placeholder[f"food_units_{STRATEGY_NAMES[0]}"] = \
        r["food_per_step"] * r["history_length"]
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
    """The registered pass rule and the outcome-table reading with food from grass, from the E1 and E2 counts per
    arm. E1 implies E2, so a shuffled arm exceeds the control limit exactly when its E2 count is 21 or more."""
    counts = ", ".join(f"{a} E1 {e1[a]} E2 {e2[a]}" for a in SHUFFLED_ARMS)
    tests_ok = {arm: e1[arm] >= TEST_PASS_MIN for arm in TEST_ARMS}
    below = {arm: e1[arm] <= CONTROL_PASS_MAX and e2[arm] <= CONTROL_PASS_MAX for arm in SHUFFLED_ARMS}
    if not all(tests_ok.values()):
        failed = [PLACEMENT[a] for a in TEST_ARMS if not tests_ok[a]]
        return False, (f"not met; with food from grass the test arm failed under {' and '.join(failed)} births "
                       f"(shuffled: {counts})")
    tail = ("this test cannot attribute the cooperation specifically to intact partner-indexed records as opposed "
            "to redirected reads; mechanism unresolved")
    r_ok, l_ok = below["grid_shuffled"], below["local_shuffled"]
    if r_ok and l_ok:
        return True, "met: consistent with direct reciprocity under both birth rules with food from grass"
    if r_ok:
        where = "with parent-cell births"
    elif l_ok:
        where = "under random births"
    else:
        where = "under both birth rules"
    return False, (f"not met: with food from grass, more shuffled runs than the control allows end cooperative "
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
    partial = out_dir / "rung12_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            r = row["fam_r_pair_steps_late"]
            print(f"[rung12] {len(rows):3d}/{len(tasks)} {row['arm']:14s} seed {row['seed']} "
                  f"E1 {row['final_threshold_success']} E2 {row['final_e2_success']} N {row['n_after_final']} "
                  f"eaten {row['grass_eaten_per_step_late']:.0f} r {r if r == '' else round(r, 3)} "
                  f"stable {row['stable_share_entries']}/{row['share_entries_counted']} "
                  f"({row['wall_seconds']:.0f} s; elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, reading, e1, e2 = verdict(rows)  # raises before any output is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    _write_row_log_atomically(rows, commit, out_dir / "rung12_row_log.jsonl")
    rung6b._write_csv_atomically([{k: v for k, v in r.items() if k not in LOG_KEYS} for r in rows], commit,
                                 out_dir / "rung12_replicates.csv")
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
    print(f"[rung12] commit {commit}")
    print(f"[rung12] wrote {OUT_DIR / 'rung12_replicates.csv'} and {OUT_DIR / 'rung12_row_log.jsonl'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows if r[k] != "") / max(1, sum(r[k] != "" for r in arm_rows))  # noqa: E731
        print(f"[rung12] {arm:14s} E1 {e1[arm]:3d}/{n}  E2 {e2[arm]:3d}/{n}"
              f"  coop {mean('final_mean_cooperation_rate'):.3f}  recip {mean('final_reciprocal_strategy_frequency'):.3f}"
              f"  ALLD {mean('final_ALLD_frequency'):.3f}  ALLC {mean('final_ALLC_frequency'):.3f}"
              f"  N late {mean('n_after_mean_late'):.0f}  eaten late {mean('grass_eaten_per_step_late'):.0f}"
              f"  r late {mean('fam_r_pair_steps_late'):.3f}  po {mean('fam_po_share'):.3f}"
              f"  unpaired {mean('unpaired_share'):.3f}"
              f"  stable {mean('stable_share_entries'):.1f}/{mean('share_entries_counted'):.0f}")
    print(f"[rung12] verdict: {'MET' if met else 'NOT MET'}: {reading}")


if __name__ == "__main__":
    main()
