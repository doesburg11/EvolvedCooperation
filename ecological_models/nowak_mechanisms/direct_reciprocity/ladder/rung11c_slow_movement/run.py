#!/usr/bin/env python3
"""Rung 11c of the direct-reciprocity ladder (side rung): rung 11b's 2 x 2 at movement 0.05.

Pre-registration: ../README.md, section "Rung 11c" (agreed 2026-12-06). Rung 11b's model, classes and frozen
configuration with `move_probability` = 0.05 instead of 0.2, seeds 1600-1699, four registered arms:

- grid_test:      `GridTest`, random births;
- grid_shuffled:  `GridShuffled`, random births;
- local_test:     `LocalTest`, parent-cell births;
- local_shuffled: `LocalShuffled`, parent-cell births.

Endpoints from history entry 50,000 (rung 11b's): E1 (cooperation >= 0.60, reciprocal >= 0.50, ALLD <= 0.25) and
E2 (cooperation >= 0.60). Met if both test arms meet E1 in >= 80/100 runs and both shuffled arms meet E1 in
<= 20/100 and E2 in <= 20/100. The run stops before simulating if any arm's effective configuration or class
differs, or if rung 11b's own setup check fails.

Outputs: `data/rung11c_replicates.csv` and `data/rung11c_row_log.jsonl`, written only for a complete, valid set;
`data/rung11c_partial.jsonl` is provisional.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11c_slow_movement.run
"""

from __future__ import annotations

import json
import os
import subprocess
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

from ..rung6b_bounded_memory import run as rung6b
from ..rung11a_grid import run as rung11a
from ..rung11b_local_births import run as rung11b

STEPS = 50_000
N_START = 2000
MOVE_PROBABILITY = 0.05
SEEDS = list(range(1600, 1700))
TEST_PASS_MIN = rung11b.TEST_PASS_MIN
CONTROL_PASS_MAX = rung11b.CONTROL_PASS_MAX
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
ARMS = ("grid_test", "grid_shuffled", "local_test", "local_shuffled")
TEST_ARMS = rung11b.TEST_ARMS
SHUFFLED_ARMS = rung11b.SHUFFLED_ARMS
PLACEMENT = {arm: rung11b.PLACEMENT[arm] for arm in ARMS}
ARM_CLASS = {arm: rung11b.ARM_CLASS[arm] for arm in ARMS}
REGISTERED_CLASS = {arm: rung11b.REGISTERED_CLASS[arm] for arm in ARMS}
LOG_KEYS = rung11b.LOG_KEYS
STABILITY_FROM = 10_000  # share-history entries from this step on are counted (reported, no bar)

fingerprint = rung6b.fingerprint
scientific = rung6b.scientific
meets_e2 = rung11b.meets_e2
_int = rung11a._int

# Rung 11b's frozen literals with the movement probability lowered.
FROZEN = {arm: {**rung11b.FROZEN[arm], "move_probability": MOVE_PROBABILITY} for arm in ARMS}
# Pinned independently of rung 11b's current code (computed 2026-12-06 from rung 11b's literal at its run commit
# 3d052da): a later edit to an earlier rung's literal makes check_setup stop.
PINNED_FINGERPRINT = {"grid_test": "2110bbd4416df892", "grid_shuffled": "2110bbd4416df892",
                      "local_test": "3e695cc0fbcd021d", "local_shuffled": "3e695cc0fbcd021d"}
# Rung 11b's own pinned fingerprints, repeated here so that this runner notices if they are moved.
RUNG11B_PINNED = {"grid_test": "d18be875c4a7bb37", "grid_shuffled": "d18be875c4a7bb37",
                  "local_test": "6d91305dec13e633", "local_shuffled": "6d91305dec13e633"}

REGISTERED = {
    arm: {**{k: v for k, v in rung11b.REGISTERED[arm].items() if k != "config_fingerprint"},
          "move_probability": MOVE_PROBABILITY,
          "config_fingerprint": PINNED_FINGERPRINT[arm]}
    for arm in ARMS
}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    cfg = rung11b.model_config(arm, seed, steps, n_sites)
    cfg["move_probability"] = MOVE_PROBABILITY
    return cfg


def check_setup() -> None:
    """Stop before any simulation if rung 11b's checks fail or an arm differs from rung 11b in anything but the
    movement probability."""
    rung11b.check_setup()
    if MOVE_PROBABILITY != 0.05 or (rung11b.STEPS, rung11b.N_START) != (STEPS, N_START) or rung11b.COOP_MIN != 0.60:
        raise RuntimeError("movement, horizon, start size or E2 threshold differ from the registration: no run")
    if SEEDS != list(range(1600, 1700)) or (STEPS, N_START, TEST_PASS_MIN, CONTROL_PASS_MAX) != (50_000, 2000, 80, 20) \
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
        if ARM_CLASS[arm] is not rung11b.ARM_CLASS[arm] or ARM_CLASS[arm].__name__ != REGISTERED_CLASS[arm]:
            raise RuntimeError(f"{arm}: model class is not rung 11b's {REGISTERED_CLASS[arm]}: no run")
        if ARM_CLASS[arm].birth_placement != PLACEMENT[arm]:
            raise RuntimeError(f"{arm}: class placement differs from the registered {PLACEMENT[arm]}: no run")
        effective = scientific(model_config(arm, SEEDS[0]))
        if effective != FROZEN[arm]:
            diff = sorted(k for k in effective.keys() | FROZEN[arm].keys() if effective.get(k) != FROZEN[arm].get(k))
            raise RuntimeError(f"{arm}: effective configuration differs from the frozen one in {diff}: no run")
        old = scientific(rung11b.model_config(arm, SEEDS[0]))
        if {k for k in effective.keys() | old.keys() if effective.get(k) != old.get(k)} != {"move_probability"}:
            raise RuntimeError(f"{arm}: differs from rung 11b in more than the movement probability: no run")


def stable_entries(share_history: list, extinct: bool) -> tuple[int, int]:
    """Share-history entries from step 10,000 on with reciprocal >= 0.50 and ALLD <= 0.25, and their number.
    Reported, no bar: these shares are recorded after births and deaths and carry no cooperation rate, so the
    count is not E1 over time."""
    names = rung11b.STRATEGY_NAMES
    alld = names.index("ALLD")
    recip = [i for i, n in enumerate(names) if n not in ("ALLC", "ALLD")]
    entries = [e for e in share_history if e[0] >= STABILITY_FROM]
    ok = sum(1 for e in entries if sum(e[1][i] for i in recip) >= rung6b.RECIP_MIN and e[1][alld] <= rung6b.ALLD_MAX)
    return ok, len(entries)


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_START) -> dict[str, Any]:
    """Rung 11b's row from rung 11b's model at this rung's configuration, plus the stability count."""
    cfg = model_config(arm, seed, steps, n_sites)
    if type(seed) is not int or cfg["random_seed"] != seed:
        raise RuntimeError(f"{arm}: the configuration's random seed {cfg['random_seed']!r} is not the row's seed "
                           f"{seed!r}: no run")
    model = ARM_CLASS[arm](cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()
        if model.extinct_step is not None:
            break
    row = rung11a.build_row(model, rung11b.RUNG11A_ARM[arm], seed, cfg)
    row["arm"] = arm
    row["birth_placement"] = str(cfg["birth_placement"])
    extinct = row["extinct_step"] != ""
    row["final_e2_success"] = int((not extinct) and meets_e2(float(row["final_mean_cooperation_rate"])))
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
    rung11a.validate_row_body({**r, "arm": rung11b.RUNG11A_ARM[arm]}, where, steps)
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


def decide(e1: dict[str, int], e2: dict[str, int]) -> tuple[bool, str]:
    """The registered pass rule and the outcome-table reading at m = 0.05, from the E1 and E2 counts per arm.
    E1 implies E2, so a shuffled arm exceeds the control limit exactly when its E2 count is 21 or more."""
    counts = ", ".join(f"{a} E1 {e1[a]} E2 {e2[a]}" for a in SHUFFLED_ARMS)
    tests_ok = {arm: e1[arm] >= TEST_PASS_MIN for arm in TEST_ARMS}
    below = {arm: e1[arm] <= CONTROL_PASS_MAX and e2[arm] <= CONTROL_PASS_MAX for arm in SHUFFLED_ARMS}
    if not all(tests_ok.values()):
        failed = [PLACEMENT[a] for a in TEST_ARMS if not tests_ok[a]]
        return False, f"not met; the test arm failed under {' and '.join(failed)} births (shuffled: {counts})"
    r_ok, l_ok = below["grid_shuffled"], below["local_shuffled"]
    if r_ok and l_ok:
        return True, "met: consistent with direct reciprocity under both birth rules at m = 0.05 as well"
    if r_ok:
        return False, ("not met: at m = 0.05 with parent-cell births, more shuffled runs than the control allows "
                       f"end cooperative ({counts}); this test cannot attribute the maintenance specifically to "
                       "intact partner-indexed memory; mechanism unresolved")
    if l_ok:
        return False, ("not met: more shuffled runs than the control allows end cooperative under random births "
                       f"at m = 0.05 ({counts}); an unexpected result to investigate")
    return False, ("not met: more shuffled runs than the control allows end cooperative under both birth rules "
                   f"at m = 0.05 ({counts})")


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
    partial = out_dir / "rung11c_partial.jsonl"  # provisional evidence only; never used for a verdict
    rows: list[dict[str, Any]] = []
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            rows.append(row)
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            r = row["fam_r_pair_steps_late"]
            print(f"[rung11c] {len(rows):3d}/{len(tasks)} {row['arm']:14s} seed {row['seed']} "
                  f"E1 {row['final_threshold_success']} E2 {row['final_e2_success']} N {row['n_after_final']} "
                  f"r {r if r == '' else round(r, 3)} stable {row['stable_share_entries']}/"
                  f"{row['share_entries_counted']} ({row['wall_seconds']:.0f} s; "
                  f"elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    met, reading, e1, e2 = verdict(rows)  # raises before any output is written if a run is invalid
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    _write_row_log_atomically(rows, commit, out_dir / "rung11c_row_log.jsonl")
    rung6b._write_csv_atomically([{k: v for k, v in r.items() if k not in LOG_KEYS} for r in rows], commit,
                                 out_dir / "rung11c_replicates.csv")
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
    print(f"[rung11c] commit {commit}")
    print(f"[rung11c] wrote {OUT_DIR / 'rung11c_replicates.csv'} and {OUT_DIR / 'rung11c_row_log.jsonl'}")
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        n = len(arm_rows)
        mean = lambda k: sum(float(r[k]) for r in arm_rows if r[k] != "") / max(1, sum(r[k] != "" for r in arm_rows))  # noqa: E731
        print(f"[rung11c] {arm:14s} E1 {e1[arm]:3d}/{n}  E2 {e2[arm]:3d}/{n}"
              f"  coop {mean('final_mean_cooperation_rate'):.3f}  recip {mean('final_reciprocal_strategy_frequency'):.3f}"
              f"  ALLD {mean('final_ALLD_frequency'):.3f}  ALLC {mean('final_ALLC_frequency'):.3f}"
              f"  N late {mean('n_after_mean_late'):.0f}  r late {mean('fam_r_pair_steps_late'):.3f}"
              f"  po {mean('fam_po_share'):.3f}  unpaired {mean('unpaired_share'):.3f}"
              f"  stable {mean('stable_share_entries'):.1f}/{mean('share_entries_counted'):.0f}")
    print(f"[rung11c] verdict: {'MET' if met else 'NOT MET'}: {reading}")


if __name__ == "__main__":
    main()
