#!/usr/bin/env python3
"""Rung 11b of the direct-reciprocity ladder: local births, on top of rung 11a.

Pre-registration: ../README.md, section "Rung 11b" (agreed 2026-12-06). Rung 11a's configuration (frozen at its run
commit 3ade3a5) plus `birth_placement`, seeds 1500-1599, five arms:

- grid_test:      `GridTest`, random births (registered);
- grid_shuffled:  `GridShuffled`, random births (registered);
- local_test:     `LocalTest`, parent-cell births (registered);
- local_shuffled: `LocalShuffled`, parent-cell births (registered);
- local_allc:     `LocalTest`, parent-cell births, starting from 100% ALLC (reported, no bar).

Endpoints from history entry 50,000: E1 (cooperation >= 0.60, reciprocal >= 0.50, ALLD <= 0.25) and E2 (cooperation
>= 0.60 alone). Met if both test arms meet E1 in >= 80/100 runs and both shuffled arms meet E1 in <= 20/100 and E2 in
<= 20/100. The run stops before simulating if any arm's effective configuration or class differs.

Outputs: `data/rung11b_replicates.csv` and `data/rung11b_row_log.jsonl`, written only for a complete, valid set;
`data/rung11b_partial.jsonl` is provisional.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11b_local_births.run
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

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_NAMES,
)

from ..rung6b_bounded_memory import run as rung6b
from ..rung8b_lumpy_food import run as rung8b
from ..rung10_population import model as m10
from ..rung11a_grid import run as rung11a
from . import model as m11b
from .model import GridShuffled, GridTest, LocalShuffled, LocalTest

STEPS = 50_000
N_START = 2000
COOP_MIN = rung11a.COOP_MIN
SEEDS = list(range(1500, 1600))
TEST_PASS_MIN = 80
CONTROL_PASS_MAX = 20
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("grid_test", "grid_shuffled", "local_test", "local_shuffled", "local_allc")
TEST_ARMS = ("grid_test", "local_test")
SHUFFLED_ARMS = ("grid_shuffled", "local_shuffled")
PLACEMENT = {"grid_test": "random", "grid_shuffled": "random", "local_test": "parent_cell",
             "local_shuffled": "parent_cell", "local_allc": "parent_cell"}
RUNG11A_ARM = {"grid_test": "test", "grid_shuffled": "shuffled", "local_test": "test",
               "local_shuffled": "shuffled", "local_allc": "unconditional"}
ARM_CLASS = {"grid_test": GridTest, "grid_shuffled": GridShuffled, "local_test": LocalTest,
             "local_shuffled": LocalShuffled, "local_allc": LocalTest}
REGISTERED_CLASS = {"grid_test": "GridTest", "grid_shuffled": "GridShuffled", "local_test": "LocalTest",
                    "local_shuffled": "LocalShuffled", "local_allc": "LocalTest"}
LOG_KEYS = (*rung11a.LOG_KEYS, "family_log")

# Rung 11a's frozen literals at its run commit 3ade3a5, plus the birth placement.
FROZEN = {arm: {**rung11a.FROZEN[RUNG11A_ARM[arm]], "birth_placement": PLACEMENT[arm]} for arm in ARMS}
# Pinned independently of rung 11a's current code: the fingerprints of FROZEN built from rung 11a's literal at
# 3ade3a5 (computed 2026-12-06). A later edit to rung 11a's literal makes check_setup stop instead of silently
# moving rung 11b's expectations.
PINNED_FINGERPRINT = {"grid_test": "d18be875c4a7bb37", "grid_shuffled": "d18be875c4a7bb37",
                      "local_test": "6d91305dec13e633", "local_shuffled": "6d91305dec13e633",
                      "local_allc": "aa0850e29a8415c6"}

fingerprint = rung6b.fingerprint
scientific = rung6b.scientific
meets_endpoints = rung6b.meets_endpoints
_unit = rung6b._unit
_int = rung11a._int
_unit_or_empty = rung11a._unit_or_empty

REGISTERED = {
    arm: {**{k: v for k, v in rung11a.REGISTERED[RUNG11A_ARM[arm]].items()
             if k not in ("model_class", "config_fingerprint")},
          "birth_placement": PLACEMENT[arm],
          "model_class": REGISTERED_CLASS[arm],
          "config_fingerprint": PINNED_FINGERPRINT[arm]}
    for arm in ARMS
}


def meets_e2(coop: float) -> bool:
    return coop >= COOP_MIN


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    cfg = rung11a.model_config(RUNG11A_ARM[arm], seed, steps, n_sites)
    cfg["birth_placement"] = PLACEMENT[arm]
    return cfg


def check_setup() -> None:
    """Stop before any simulation if an arm's class, effective configuration or rung 11a's checks differ."""
    rung11a.check_setup()
    registered_objects = {"GridTest": GridTest, "GridShuffled": GridShuffled, "LocalTest": LocalTest,
                          "LocalShuffled": LocalShuffled}
    for arm in ARMS:
        if fingerprint(FROZEN[arm]) != PINNED_FINGERPRINT[arm]:
            raise RuntimeError(f"{arm}: frozen configuration differs from the one pinned at 3ade3a5: no run")
        if ARM_CLASS[arm] is not registered_objects[REGISTERED_CLASS[arm]]:
            raise RuntimeError(f"{arm}: model class {ARM_CLASS[arm].__name__} is not the registered "
                               f"{REGISTERED_CLASS[arm]}: no run")
        if ARM_CLASS[arm].birth_placement != PLACEMENT[arm]:
            raise RuntimeError(f"{arm}: class placement differs from the registered {PLACEMENT[arm]}: no run")
        effective = scientific(model_config(arm, SEEDS[0]))
        if effective != FROZEN[arm]:
            diff = sorted(k for k in effective.keys() | FROZEN[arm].keys() if effective.get(k) != FROZEN[arm].get(k))
            raise RuntimeError(f"{arm}: effective configuration differs from the frozen one in {diff}: no run")
    if (rung11a.STEPS, rung11a.N_START) != (STEPS, N_START) or COOP_MIN != 0.60:
        raise RuntimeError("horizon, start size or E2 threshold differ from the registration: no run")


# --- diagnostics ----------------------------------------------------------------------------------------------------


def _r(same: int, count: int, q_sum: float) -> Any:
    """Pooled family-identity assortment (P - Q) / (1 - Q); '' if no pairs or Q = 1."""
    if count == 0:
        return ""
    p, q = same / count, q_sum / count
    return (p - q) / (1.0 - q) if q < 1.0 else ""


def family_diagnostics(model) -> dict[str, Any]:
    f, q = model.fam, model.fam_q
    out: dict[str, Any] = {f"fam_{k}": int(v) for k, v in f.items()}
    out.update({f"fam_q_sum_{k}": float(v) for k, v in q.items()})
    out["fam_r_pair_steps"] = _r(f["same_pair_steps"], f["pair_steps"], q["pair_steps"])
    out["fam_r_pair_steps_late"] = _r(f["same_pair_steps_late"], f["pair_steps_late"], q["pair_steps_late"])
    out["fam_r_new_pairs"] = _r(f["same_new_pairs"], f["new_pairs"], q["new_pairs"])
    out["fam_r_new_pairs_late"] = _r(f["same_new_pairs_late"], f["new_pairs_late"], q["new_pairs_late"])
    out["fam_po_share"] = f["po_pair_steps"] / f["pair_steps"] if f["pair_steps"] else ""
    out["fam_po_share_late"] = f["po_pair_steps_late"] / f["pair_steps_late"] if f["pair_steps_late"] else ""
    out["families_founded_at_birth"] = int(model.families_founded_at_birth)
    out["newborn_position_checks"] = int(model.newborn_position_checks)
    out["families_final"] = model.family_log[-1]["families"] if model.family_log else ""
    for sid, name in enumerate(STRATEGY_NAMES):
        k = int(model.partner_counts[sid].sum())
        out[f"partner_steps_{name}"] = k
        out[f"own_family_partners_{name}"] = int(model.partner_own_family[sid])
        out[f"own_family_partner_share_{name}"] = int(model.partner_own_family[sid]) / k if k else ""
        for c, cls in enumerate(m11b.PARTNER_CLASSES):
            out[f"partner_{cls}_{name}"] = int(model.partner_counts[sid, c])
            out[f"partner_{cls}_share_{name}"] = int(model.partner_counts[sid, c]) / k if k else ""
            out[f"population_{cls}_sum_{name}"] = float(model.partner_baseline[sid, c])
            out[f"population_{cls}_share_{name}"] = float(model.partner_baseline[sid, c]) / k if k else ""
    return out


SOURCE_FIELDS = ("source_reads", "source_same_family", "source_comparable", "source_equal_record",
                 "source_equal_partner_act", "source_same_family_share", "source_equal_record_share",
                 "source_equal_partner_act_share")


def source_diagnostics(model) -> dict[str, Any]:
    s = model.src
    return {"source_reads": s["reads"], "source_same_family": s["same_family"], "source_comparable": s["comparable"],
            "source_equal_record": s["equal_record"], "source_equal_partner_act": s["equal_partner_act"],
            "source_same_family_share": s["same_family"] / s["reads"] if s["reads"] else "",
            "source_equal_record_share": s["equal_record"] / s["comparable"] if s["comparable"] else "",
            "source_equal_partner_act_share": s["equal_partner_act"] / s["comparable"] if s["comparable"] else ""}


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    """Rung 11a's row (built by its `build_row` from this rung's model) plus the rung 11b fields."""
    cfg = model_config(arm, seed, steps, n_sites)
    model = ARM_CLASS[arm](cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()
        if model.extinct_step is not None:
            break
    row = rung11a.build_row(model, RUNG11A_ARM[arm], seed, cfg)
    row["arm"] = arm
    row["birth_placement"] = str(cfg["birth_placement"])
    extinct = row["extinct_step"] != ""
    row["final_e2_success"] = int((not extinct) and meets_e2(float(row["final_mean_cooperation_rate"])))
    row.update(family_diagnostics(model))
    if arm in SHUFFLED_ARMS:
        row.update(source_diagnostics(model))
    else:
        row.update({k: "" for k in SOURCE_FIELDS})
    row["family_log"] = list(model.family_log)
    return row


def _run(task: tuple[str, int]) -> dict[str, Any]:
    started = time.time()
    row = run_arm(*task)
    row["wall_seconds"] = round(time.time() - started, 1)
    return row


# --- validation -----------------------------------------------------------------------------------------------------

FAMILY_COUNT_FIELDS = ("fam_pair_steps", "fam_same_pair_steps", "fam_po_pair_steps", "fam_new_pairs", "fam_same_new_pairs",
                       "fam_pair_steps_late", "fam_same_pair_steps_late", "fam_po_pair_steps_late", "fam_new_pairs_late",
                       "fam_same_new_pairs_late", "families_founded_at_birth", "newborn_position_checks",
                       *(f"{p}_{n}" for p in ("partner_steps", "own_family_partners") for n in STRATEGY_NAMES),
                       *(f"partner_{c}_{n}" for c in m11b.PARTNER_CLASSES for n in STRATEGY_NAMES))


def _ratio_ok(value: Any, num: float, den: float) -> bool:
    return (value == "" and den == 0 and num == 0) or (den > 0 and isinstance(value, float)
                                           and math.isclose(value, num / den, rel_tol=1e-12, abs_tol=1e-15))


def validate_row(r: dict[str, Any], steps: int | None = None) -> None:
    steps = STEPS if steps is None else steps
    arm = r["arm"]
    where = f"{arm} seed {r['seed']}"
    for key, value in REGISTERED[arm].items():
        expected = steps if key == "simulation_steps" else value
        if r[key] != expected or type(r[key]) is not type(expected):
            raise RuntimeError(f"{key}={r[key]!r} differs from the registered {expected!r} in {where}: no verdict")
    rung11a.validate_row_body({**r, "arm": RUNG11A_ARM[arm]}, where, steps)
    validate_family(r, where)


def validate_family(r: dict[str, Any], where: str) -> None:
    """The rung 11b reports: E2, family-identity assortment, parent-offspring, partner and source diagnostics."""
    arm = r["arm"]
    extinct = r["extinct_step"] != ""
    e2 = r["final_e2_success"]
    if type(e2) is not int or e2 not in (0, 1) or e2 != int((not extinct) and meets_e2(
            float(r["final_mean_cooperation_rate"]))) or r["final_threshold_success"] > e2:
        raise RuntimeError(f"E2 flag contradicts the endpoints in {where}: no verdict")
    for f in FAMILY_COUNT_FIELDS:
        if not (_int(r[f]) and r[f] >= 0):
            raise RuntimeError(f"invalid count {f}={r[f]!r} in {where}: no verdict")
    for k in ("fam_pair_steps", "fam_new_pairs"):
        for suffix in ("", "_late"):
            key = k + suffix
            same = "fam_same_" + k[len("fam_"):] + suffix
            if r[same] > r[key] or not (isinstance(r["fam_q_sum_" + key[len("fam_"):]], float)
                                        and 0.0 <= r["fam_q_sum_" + key[len("fam_"):]] <= r[key] * (1 + 1e-12)):
                raise RuntimeError(f"invalid family counts for {key} in {where}: no verdict")
    for k in ("fam_pair_steps", "fam_same_pair_steps", "fam_po_pair_steps", "fam_new_pairs", "fam_same_new_pairs"):
        if r[k + "_late"] > r[k]:
            raise RuntimeError(f"late {k} above the whole run in {where}: no verdict")
    for suffix in ("", "_late"):
        if r["fam_po_pair_steps" + suffix] > r["fam_pair_steps" + suffix] or \
                r["fam_new_pairs" + suffix] > r["fam_pair_steps" + suffix]:
            raise RuntimeError(f"parent-offspring or new pairs above pair-steps{suffix} in {where}: no verdict")
    # Pair-steps are half the paired individual-steps; new pairs are rung 10's new-pair counter.
    if 2 * r["fam_pair_steps"] != r["individual_steps_total"] - r["unpaired_individual_steps"] or \
            r["fam_new_pairs"] != r["new_pairs"] or r["fam_new_pairs_late"] != r["new_pairs_late"]:
        raise RuntimeError(f"pair-steps or new pairs do not match the encounter counters in {where}: no verdict")
    for key, same, count, q in (("fam_r_pair_steps", "fam_same_pair_steps", "fam_pair_steps", "fam_q_sum_pair_steps"),
                                ("fam_r_pair_steps_late", "fam_same_pair_steps_late", "fam_pair_steps_late",
                                 "fam_q_sum_pair_steps_late"),
                                ("fam_r_new_pairs", "fam_same_new_pairs", "fam_new_pairs", "fam_q_sum_new_pairs"),
                                ("fam_r_new_pairs_late", "fam_same_new_pairs_late", "fam_new_pairs_late", "fam_q_sum_new_pairs_late")):
        expected = _r(r[same], r[count], r[q])
        if not (r[key] == expected == "" or (isinstance(r[key], float) and isinstance(expected, float)
                                              and math.isclose(r[key], expected, rel_tol=1e-12, abs_tol=1e-15)
                                              and r[key] <= 1.0 + 1e-12)):
            raise RuntimeError(f"{key}={r[key]!r} contradicts its counts in {where}: no verdict")
    if not (_ratio_ok(r["fam_po_share"], r["fam_po_pair_steps"], r["fam_pair_steps"])
            and _ratio_ok(r["fam_po_share_late"], r["fam_po_pair_steps_late"], r["fam_pair_steps_late"])):
        raise RuntimeError(f"parent-offspring share contradicts its counts in {where}: no verdict")
    if sum(r[f"partner_steps_{n}"] for n in STRATEGY_NAMES) != 2 * r["fam_pair_steps"]:
        raise RuntimeError(f"partner steps are not twice the pair-steps in {where}: no verdict")
    for n in STRATEGY_NAMES:
        k = r[f"partner_steps_{n}"]
        if sum(r[f"partner_{c}_{n}"] for c in m11b.PARTNER_CLASSES) != k or r[f"own_family_partners_{n}"] > k:
            raise RuntimeError(f"partner counts for {n} do not add up in {where}: no verdict")
        if not _ratio_ok(r[f"own_family_partner_share_{n}"], r[f"own_family_partners_{n}"], k):
            raise RuntimeError(f"own-family partner share for {n} contradicts its counts in {where}: no verdict")
        pop = [r[f"population_{c}_share_{n}"] for c in m11b.PARTNER_CLASSES]
        sums = [r[f"population_{c}_sum_{n}"] for c in m11b.PARTNER_CLASSES]
        if not (all(isinstance(x, float) and x >= -1e-9 for x in sums)
                and math.isclose(sum(sums), k, rel_tol=1e-9, abs_tol=1e-9)
                and all(_ratio_ok(x, y, k) for x, y in zip(pop, sums))):
            raise RuntimeError(f"population shares for {n} contradict their saved sums in {where}: no verdict")
        for c in m11b.PARTNER_CLASSES:
            if not _ratio_ok(r[f"partner_{c}_share_{n}"], r[f"partner_{c}_{n}"], k):
                raise RuntimeError(f"partner share {c} for {n} contradicts its counts in {where}: no verdict")
        if not ((k == 0 and all(x == "" for x in pop)) or (k > 0 and all(_unit(x) for x in pop)
                                                            and math.isclose(sum(pop), 1.0, abs_tol=1e-9))):
            raise RuntimeError(f"population shares for {n} are invalid in {where}: no verdict")
    if r["birth_placement"] == "parent_cell":
        if r["newborn_position_checks"] != r["births_total"]:
            raise RuntimeError(f"not every newborn's position was checked in {where}: no verdict")
    elif r["newborn_position_checks"] != 0:
        raise RuntimeError(f"parent-cell checks in a random-birth arm in {where}: no verdict")
    if r["families_founded_at_birth"] != r["birth_mutations"]:
        raise RuntimeError(f"families founded differ from the mutations in {where}: no verdict")
    log = r["family_log"]
    steps_run = r["history_length"]
    if [e["step"] for e in log] != list(range(m11b.FAMILY_EVERY, steps_run + 1, m11b.FAMILY_EVERY)):
        raise RuntimeError(f"family-log steps are not 1,000, 2,000, ... in {where}: no verdict")
    for e in log:
        if not (_int(e["n"]) and 1 <= e["n"] <= rung11a.REGISTERED_N_MAX and _int(e["families"])
                and 1 <= e["families"] <= e["n"] and _int(e["near_pairs"]) and _int(e["near_pairs_same_family"])
                and 0 <= e["near_pairs_same_family"] <= e["near_pairs"] <= e["n"] * (e["n"] - 1) // 2
                and (_unit(e["q"]) or (e["q"] == "" and e["n"] < 2))):
            raise RuntimeError(f"invalid family-log entry in {where}: no verdict")
    if r["families_final"] != (log[-1]["families"] if log else ""):
        raise RuntimeError(f"final family count differs from the log in {where}: no verdict")
    if arm in SHUFFLED_ARMS:
        if not all(_int(r[f]) and r[f] >= 0 for f in SOURCE_FIELDS[:5]):
            raise RuntimeError(f"invalid source counts in {where}: no verdict")
        if r["source_reads"] != r["redirected_reads"] or r["source_same_family"] > r["source_reads"] or \
                r["source_comparable"] > r["source_reads"] or r["source_equal_record"] > \
                r["source_equal_partner_act"] or r["source_equal_partner_act"] > r["source_comparable"]:
            raise RuntimeError(f"source counts do not reconcile with the redirected reads in {where}: no verdict")
        if not (_ratio_ok(r["source_same_family_share"], r["source_same_family"], r["source_reads"])
                and _ratio_ok(r["source_equal_record_share"], r["source_equal_record"], r["source_comparable"])
                and _ratio_ok(r["source_equal_partner_act_share"], r["source_equal_partner_act"],
                              r["source_comparable"])):
            raise RuntimeError(f"a source share contradicts its counts in {where}: no verdict")
    elif any(r[f] != "" for f in SOURCE_FIELDS):
        raise RuntimeError(f"source diagnostics in a non-shuffled arm in {where}: no verdict")


def validate(rows: list[dict[str, Any]], steps: int | None = None) -> None:
    if any(type(r["seed"]) is not int for r in rows):
        raise RuntimeError("non-integer seed: no verdict")
    if sorted((r["arm"], r["seed"]) for r in rows) != sorted((a, s) for a in ARMS for s in SEEDS):
        raise RuntimeError("runs missing or duplicated: no verdict")
    for r in rows:
        validate_row(r, steps)


# --- verdict --------------------------------------------------------------------------------------------------------


def decide(e1: dict[str, int], e2: dict[str, int]) -> tuple[bool, str]:
    """The registered pass rule and the outcome-table reading, from the E1 and E2 counts per arm."""
    tests_ok = {arm: e1[arm] >= TEST_PASS_MIN for arm in TEST_ARMS}
    shuffled_fail = {arm: e1[arm] <= CONTROL_PASS_MAX and e2[arm] <= CONTROL_PASS_MAX for arm in SHUFFLED_ARMS}
    if not all(tests_ok.values()):
        failed = [PLACEMENT[a] for a in TEST_ARMS if not tests_ok[a]]
        return False, ("not met; the test arm failed under " + " and ".join(failed) + " births (shuffled E1/E2: "
                       + ", ".join(f"{a} {e1[a]}/{e2[a]}" for a in SHUFFLED_ARMS) + ")")
    r_ok, l_ok = shuffled_fail["grid_shuffled"], shuffled_fail["local_shuffled"]
    if r_ok and l_ok:
        return True, "met: consistent with direct reciprocity under both birth rules"
    if r_ok:
        return False, ("not met: maintenance enabled by parent-cell births under shuffled memory; mechanism "
                       "unresolved (kin, network or encounter changes)")
    if l_ok:
        return False, ("not met: shuffled maintenance under random births, against rungs 1-11a; an unexpected "
                       "result to investigate")
    return False, "not met: cooperation maintained without intact memory under both birth rules"


def verdict(rows: list[dict[str, Any]]) -> tuple[bool, str, dict[str, int], dict[str, int]]:
    validate(rows)
    e1 = {arm: sum(r["final_threshold_success"] for r in rows if r["arm"] == arm) for arm in ARMS}
    e2 = {arm: sum(r["final_e2_success"] for r in rows if r["arm"] == arm) for arm in ARMS}
    met, reading = decide(e1, e2)
    return met, reading, e1, e2


def registered_tasks() -> list[tuple[str, int]]:
    """Every (arm, seed) once; the slow (large-N) arms first, so the pool ends with short tasks."""
    order = ("grid_test", "local_test", "local_allc", "grid_shuffled", "local_shuffled")
    return [(arm, seed) for arm in order for seed in SEEDS]


def _write_row_log_atomically(rows: list[dict[str, Any]], commit: str, out: Path) -> None:
    tmp = out.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({"commit": commit, "arm": r["arm"], "seed": r["seed"],
                                **{k: r[k] for k in LOG_KEYS}}) + "\n")
    os.replace(tmp, out)


def run_all(imap, commit: str, out_dir: Path):
    """Pre-run check, all registered tasks through `imap(_run, tasks)`, each finished row appended to a
    provisional JSON-lines file, then the verdict, the final CSV and the per-row log (only for a complete, valid
    set)."""
    check_setup()
    tasks = registered_tasks()
    out_dir.mkdir(parents=True, exist_ok=True)
    partial = out_dir / "rung11b_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            print(f"[rung11b] {len(rows):3d}/{len(tasks)} {row['arm']:14s} seed {row['seed']} "
                  f"E1 {row['final_threshold_success']} E2 {row['final_e2_success']} N {row['n_after_final']} "
                  f"r {row['fam_r_pair_steps_late'] if row['fam_r_pair_steps_late'] == '' else round(row['fam_r_pair_steps_late'], 3)}"
                  f" ({row['wall_seconds']:.0f} s; elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, reading, e1, e2 = verdict(rows)  # raises before any output is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    _write_row_log_atomically(rows, commit, out_dir / "rung11b_row_log.jsonl")
    rung6b._write_csv_atomically([{k: v for k, v in r.items() if k not in LOG_KEYS} for r in rows], commit,
                                 out_dir / "rung11b_replicates.csv")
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
    print(f"[rung11b] commit {commit}")
    print(f"[rung11b] wrote {OUT_DIR / 'rung11b_replicates.csv'} and {OUT_DIR / 'rung11b_row_log.jsonl'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows if r[k] != "") / max(1, sum(r[k] != "" for r in arm_rows))  # noqa: E731
        print(f"[rung11b] {arm:14s} E1 {e1[arm]:3d}/{n}  E2 {e2[arm]:3d}/{n}"
              f"  coop {mean('final_mean_cooperation_rate'):.3f}  recip {mean('final_reciprocal_strategy_frequency'):.3f}"
              f"  ALLD {mean('final_ALLD_frequency'):.3f}  ALLC {mean('final_ALLC_frequency'):.3f}"
              f"  N late {mean('n_after_mean_late'):.0f}  r late {mean('fam_r_pair_steps_late'):.3f}"
              f"  po {mean('fam_po_share'):.3f}  unpaired {mean('unpaired_share'):.3f}")
    print(f"[rung11b] verdict: {'MET' if met else 'NOT MET'}: {reading}")


if __name__ == "__main__":
    main()
