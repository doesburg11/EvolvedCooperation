#!/usr/bin/env python3
"""Rung 13a of the direct-reciprocity ladder: prey as food, on top of rung 11b.

Pre-registration: ../README.md, section "Rung 13a" (agreed 2026-12-07). Rung 11b's configuration (movement 0.2) plus
`food_source` = "prey", seeds 1800-1899, four registered arms:

- grid_test:      `PreyGridTest`, random births;
- grid_shuffled:  `PreyGridShuffled`, random births;
- local_test:     `PreyLocalTest`, parent-cell births;
- local_shuffled: `PreyLocalShuffled`, parent-cell births.

Endpoints from history entry 50,000 (rung 11b's): E1 (cooperation >= 0.60, reciprocal >= 0.50, ALLD <= 0.25) and
E2 (cooperation >= 0.60). Met if both test arms meet E1 in >= 80/100 runs and both shuffled arms meet E1 in
<= 20/100 and E2 in <= 20/100. The run stops before simulating if any arm's effective configuration or class
differs, or if rung 11b's own setup check fails.

Outputs: `data/rung13a_replicates.csv` and `data/rung13a_row_log.jsonl`, written only for a complete, valid set;
`data/rung13a_partial.jsonl` is provisional.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung13a_prey.run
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
from . import model as m13
from .model import PreyGridShuffled, PreyGridTest, PreyLocalShuffled, PreyLocalTest

STEPS = 50_000
N_START = 2000
FOOD_SOURCE = "prey"
PREY_PER_STEP = 100
PREY_VALUE = 20
SEEDS = list(range(1800, 1900))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("grid_test", "grid_shuffled", "local_test", "local_shuffled")
TEST_ARMS = ("grid_test", "local_test")
SHUFFLED_ARMS = ("grid_shuffled", "local_shuffled")
PLACEMENT = {arm: rung11b.PLACEMENT[arm] for arm in ARMS}
ARM_CLASS = {"grid_test": PreyGridTest, "grid_shuffled": PreyGridShuffled, "local_test": PreyLocalTest,
             "local_shuffled": PreyLocalShuffled}
REGISTERED_CLASS = {"grid_test": "PreyGridTest", "grid_shuffled": "PreyGridShuffled",
                    "local_test": "PreyLocalTest", "local_shuffled": "PreyLocalShuffled"}
LOG_KEYS = rung11b.LOG_KEYS
STRATEGY_NAMES = rung11b.STRATEGY_NAMES
NEW_KEYS = {"food_source"}

fingerprint = rung6b.fingerprint
scientific = rung6b.scientific
meets_e2 = rung11b.meets_e2
_int = rung11a._int

# Rung 11b's frozen literals plus the prey rule.
FROZEN = {arm: {**rung11b.FROZEN[arm], "food_source": FOOD_SOURCE} for arm in ARMS}
# Pinned independently of rung 11b's current code (computed 2026-12-07 from rung 11b's literal at its run commit
# 3d052da): a later edit to an earlier rung's literal makes check_setup stop.
PINNED_FINGERPRINT = {"grid_test": "d54f2f7f37fd55c5", "grid_shuffled": "d54f2f7f37fd55c5",
                      "local_test": "ad3bd1bfa5e2b905", "local_shuffled": "ad3bd1bfa5e2b905"}
# Rung 11b's own pinned fingerprints, repeated here so that this runner notices if they are moved.
RUNG11B_PINNED = {"grid_test": "d18be875c4a7bb37", "grid_shuffled": "d18be875c4a7bb37",
                  "local_test": "6d91305dec13e633", "local_shuffled": "6d91305dec13e633"}

REGISTERED = {
    arm: {**{k: v for k, v in rung11b.REGISTERED[arm].items() if k not in ("model_class", "config_fingerprint")},
          "food_source": FOOD_SOURCE,
          "model_class": REGISTERED_CLASS[arm],
          "config_fingerprint": PINNED_FINGERPRINT[arm]}
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    cfg = rung11b.model_config(arm, seed, steps, n_sites)
    cfg["food_source"] = FOOD_SOURCE
    return cfg


def check_setup() -> None:
    """Stop before any simulation if rung 11b's checks fail or an arm differs from rung 11b in anything but the
    food rule."""
    rung11b.check_setup()
    registered_objects = {"PreyGridTest": PreyGridTest, "PreyGridShuffled": PreyGridShuffled,
                          "PreyLocalTest": PreyLocalTest, "PreyLocalShuffled": PreyLocalShuffled}
    if (FOOD_SOURCE, m13.FOOD_SOURCE, PREY_PER_STEP, PREY_VALUE) != ("prey", "prey", 100, 20) \
            or rung11b.COOP_MIN != 0.60 \
            or (rung11b.STEPS, rung11b.N_START) != (STEPS, N_START):
        raise RuntimeError("food rule, horizon, start size or E2 threshold differ from the registration: no run")
    if SEEDS != list(range(1800, 1900)) or (STEPS, N_START, TEST_PASS_MIN, CONTROL_PASS_MAX) != (50_000, 2000, 80, 20) \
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
        if (FROZEN[arm]["food_per_step"], FROZEN[arm]["catch_size"], FROZEN[arm]["grid_side"]) \
                != (PREY_PER_STEP * PREY_VALUE, PREY_VALUE, 30):
            raise RuntimeError(f"{arm}: prey per step, prey value or grid side differ from the registration: no run")
        cls = ARM_CLASS[arm]
        if cls is not registered_objects[REGISTERED_CLASS[arm]] or cls.__name__ != REGISTERED_CLASS[arm] \
                or cls.__mro__[1] is not m13.PreyMixin or cls.__mro__[2] is not rung11b.ARM_CLASS[arm]:
            raise RuntimeError(f"{arm}: model class is not the registered {REGISTERED_CLASS[arm]} (the prey rule "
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


# --- prey diagnostics -----------------------------------------------------------------------------------------------

PREY_INT_FIELDS = ("prey_appeared_total", "prey_caught_total", "prey_caught_late", "prey_standing_final",
                   "prey_standing_sum", "prey_standing_sum_late", "prey_predator_weighted", "fed_individual_steps",
                   "prey_food_steps", "prey_late_steps", "prey_cells", "prey_per_step", "prey_value")


def prey_diagnostics(model, row: dict[str, Any]) -> dict[str, Any]:
    steps = int(model.prey_food_steps)
    late = int(model.prey_late_steps)
    caught = int(model.prey_caught)
    value = int(model.prey_value)
    ind = int(row["individual_steps_total"])
    return {
        "prey_per_step": int(model.prey_per_step),
        "prey_value": value,
        "prey_cells": int(model.cells),
        "prey_food_steps": steps,
        "prey_late_steps": late,
        "prey_appeared_total": int(model.prey_appeared),
        "prey_caught_total": caught,
        "prey_caught_late": int(model.prey_caught_late),
        "prey_standing_final": int(model.prey.sum()),
        "prey_standing_sum": int(model.prey_standing_sum),
        "prey_standing_sum_late": int(model.prey_standing_sum_late),
        "units_caught_per_step": value * caught / steps if steps else "",
        "units_caught_per_step_late": value * int(model.prey_caught_late) / late if late else "",
        "prey_standing_mean": int(model.prey_standing_sum) / steps if steps else "",
        "prey_standing_mean_late": int(model.prey_standing_sum_late) / late if late else "",
        "fed_individual_steps": int(model.fed_individual_steps),
        "fed_share": int(model.fed_individual_steps) / ind if ind else "",
        "prey_predator_weighted": int(model.prey_predator_weighted),
        "predators_per_prey_caught": int(model.prey_predator_weighted) / caught if caught else "",
    }


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    """Rung 11b's row from this rung's model (its whole-unit food fields now count the units caught), plus the prey
    fields and rung 11c's stability count."""
    cfg = model_config(arm, seed, steps, n_sites)
    if type(seed) is not int or cfg["random_seed"] != seed:
        raise RuntimeError(f"{arm}: the configuration's random seed {cfg['random_seed']!r} is not the row's seed "
                           f"{seed!r}: no run")
    model = ARM_CLASS[arm](cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()
        if model.extinct_step is not None:
            break
    if int(model.food_by_strategy.sum()) != int(model.prey_value) * int(model.prey_caught):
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


def min_standing_sum(final: int, per_step: int, terms: int) -> int:
    """The smallest possible sum of the standing prey over the last `terms` food phases of a run that ends with
    `final` standing: the stock grows by at most `per_step` per step, so j steps before the end it was at least
    final - per_step x j."""
    m = min(terms, -(-final // per_step))  # the terms with a positive lower bound
    return m * final - per_step * m * (m - 1) // 2


def validate_prey(r: dict[str, Any], where: str) -> None:
    """The prey balance over the run, in place of rung 11a's "food is 2,000 units per step"."""
    steps = r["history_length"]
    for f in PREY_INT_FIELDS:
        if not (_int(r[f]) and r[f] >= 0):
            raise RuntimeError(f"invalid {f}={r[f]!r} in {where}: no verdict")
    k, value, late = r["prey_per_step"], r["prey_value"], r["prey_late_steps"]
    caught, caught_late, standing = r["prey_caught_total"], r["prey_caught_late"], r["prey_standing_final"]
    if not ((k, value) == (PREY_PER_STEP, PREY_VALUE) and k * value == r["food_per_step"]
            and value == r["catch_size"] and r["prey_cells"] == r["grid_side"] * r["grid_side"]
            and r["prey_food_steps"] == steps and late == r["late_steps"]
            and r["prey_appeared_total"] == k * steps):
        raise RuntimeError(f"prey steps, cells, value or arrivals are inconsistent in {where}: no verdict")
    if not (_int(r["food_units_total"]) and all(_int(r[f"food_units_{n}"]) and r[f"food_units_{n}"] >= 0
                                                for n in STRATEGY_NAMES)
            and r["prey_appeared_total"] == caught + standing
            and r["food_units_total"] == value * caught
            and sum(r[f"food_units_{n}"] for n in STRATEGY_NAMES) == r["food_units_total"]
            and all(r[f"food_units_{n}"] % value == 0 for n in STRATEGY_NAMES)):
        raise RuntimeError(f"prey balance does not close in {where}: no verdict")
    # Prey standing after a food phase are at most the arrivals so far; the late window's catches are at most its
    # arrivals plus what stood before it; an individual-step with a catch needs a prey and an individual.
    early = steps - late
    if not (caught_late <= caught and caught - caught_late <= k * early
            and caught_late <= k * late + (k * early - (caught - caught_late))
            and min_standing_sum(standing, k, steps) <= r["prey_standing_sum"] <= k * steps * (steps + 1) // 2
            and min_standing_sum(standing, k, late) <= r["prey_standing_sum_late"] <= r["prey_standing_sum"]
            and r["prey_standing_sum"] - r["prey_standing_sum_late"] <= k * early * (early + 1) // 2
            and r["fed_individual_steps"] <= min(caught, r["individual_steps_total"])
            and (r["fed_individual_steps"] > 0) == (caught > 0)
            # an individual-step has one strategy, so every strategy with food has at least one fed step
            and r["fed_individual_steps"] >= sum(r[f"food_units_{n}"] > 0 for n in STRATEGY_NAMES)
            and all(r[f"food_units_{n}"] == 0 or r[f"individual_steps_{n}"] > 0 for n in STRATEGY_NAMES)
            and r["prey_predator_weighted"] >= caught
            and (caught == 0 or r["prey_predator_weighted"] <= caught * r["n_before_max"])):
        raise RuntimeError(f"prey quantities out of range in {where}: no verdict")
    if late == steps and not (caught_late == caught and r["prey_standing_sum_late"] == r["prey_standing_sum"]):
        raise RuntimeError(f"late prey totals differ from the whole run in {where}: no verdict")
    if late == 0 and (caught_late != 0 or r["prey_standing_sum_late"] != 0):
        raise RuntimeError(f"late prey totals without late steps in {where}: no verdict")
    if not (_ratio_ok(r["units_caught_per_step"], value * caught, steps)
            and _ratio_ok(r["units_caught_per_step_late"], value * caught_late, late)
            and _ratio_ok(r["prey_standing_mean"], r["prey_standing_sum"], steps)
            and _ratio_ok(r["prey_standing_mean_late"], r["prey_standing_sum_late"], late)
            and _ratio_ok(r["fed_share"], r["fed_individual_steps"], r["individual_steps_total"])
            and _ratio_ok(r["predators_per_prey_caught"], r["prey_predator_weighted"], caught)
            and all(_ratio_ok(r[f"food_per_individual_step_{n}"], r[f"food_units_{n}"],
                              r[f"individual_steps_{n}"]) for n in STRATEGY_NAMES)):
        raise RuntimeError(f"a prey rate contradicts its totals in {where}: no verdict")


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
    validate_prey(r, where)
    # Rung 11a's body checks, with its fixed-inflow identity (food units = F x steps, in whole units) given
    # placeholder values: that identity is replaced by `validate_prey` above.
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
    """The registered pass rule and the outcome-table reading with prey as food, from the E1 and E2 counts per
    arm. E1 implies E2, so a shuffled arm exceeds the control limit exactly when its E2 count is 21 or more."""
    counts = ", ".join(f"{a} E1 {e1[a]} E2 {e2[a]}" for a in SHUFFLED_ARMS)
    tests_ok = {arm: e1[arm] >= TEST_PASS_MIN for arm in TEST_ARMS}
    below = {arm: e1[arm] <= CONTROL_PASS_MAX and e2[arm] <= CONTROL_PASS_MAX for arm in SHUFFLED_ARMS}
    if not all(tests_ok.values()):
        failed = [PLACEMENT[a] for a in TEST_ARMS if not tests_ok[a]]
        return False, (f"not met; with prey as food the test arm failed under {' and '.join(failed)} births "
                       f"(shuffled: {counts})")
    tail = ("this test cannot attribute the cooperation specifically to intact partner-indexed records as opposed "
            "to redirected reads; mechanism unresolved")
    r_ok, l_ok = below["grid_shuffled"], below["local_shuffled"]
    if r_ok and l_ok:
        return True, "met: consistent with direct reciprocity under both birth rules with prey as food"
    if r_ok:
        where = "with parent-cell births"
    elif l_ok:
        where = "under random births"
    else:
        where = "under both birth rules"
    return False, (f"not met: with prey as food, more shuffled runs than the control allows end cooperative "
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
    partial = out_dir / "rung13a_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            r = row["fam_r_pair_steps_late"]
            print(f"[rung13a] {len(rows):3d}/{len(tasks)} {row['arm']:14s} seed {row['seed']} "
                  f"E1 {row['final_threshold_success']} E2 {row['final_e2_success']} N {row['n_after_final']} "
                  f"caught {row['units_caught_per_step_late']:.0f} r {r if r == '' else round(r, 3)} "
                  f"stable {row['stable_share_entries']}/{row['share_entries_counted']} "
                  f"({row['wall_seconds']:.0f} s; elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, reading, e1, e2 = verdict(rows)  # raises before any output is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    _write_row_log_atomically(rows, commit, out_dir / "rung13a_row_log.jsonl")
    rung6b._write_csv_atomically([{k: v for k, v in r.items() if k not in LOG_KEYS} for r in rows], commit,
                                 out_dir / "rung13a_replicates.csv")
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
    print(f"[rung13a] commit {commit}")
    print(f"[rung13a] wrote {OUT_DIR / 'rung13a_replicates.csv'} and {OUT_DIR / 'rung13a_row_log.jsonl'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows if r[k] != "") / max(1, sum(r[k] != "" for r in arm_rows))  # noqa: E731
        print(f"[rung13a] {arm:14s} E1 {e1[arm]:3d}/{n}  E2 {e2[arm]:3d}/{n}"
              f"  coop {mean('final_mean_cooperation_rate'):.3f}  recip {mean('final_reciprocal_strategy_frequency'):.3f}"
              f"  ALLD {mean('final_ALLD_frequency'):.3f}  ALLC {mean('final_ALLC_frequency'):.3f}"
              f"  N late {mean('n_after_mean_late'):.0f}  caught late {mean('units_caught_per_step_late'):.0f}"
              f"  r late {mean('fam_r_pair_steps_late'):.3f}  po {mean('fam_po_share'):.3f}"
              f"  unpaired {mean('unpaired_share'):.3f}"
              f"  stable {mean('stable_share_entries'):.1f}/{mean('share_entries_counted'):.0f}")
    print(f"[rung13a] verdict: {'MET' if met else 'NOT MET'}: {reading}")


if __name__ == "__main__":
    main()
