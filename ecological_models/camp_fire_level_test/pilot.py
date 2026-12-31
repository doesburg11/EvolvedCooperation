"""Pilot before registration: neutral markers only. No helper or invader was placed, so no tested outcome was seen.

    python -m ecological_models.camp_fire_level_test.pilot

Two resident populations per kind (own seeds, not the registered ones), then trials in which both tagged founders are
neutral markers, in the own-camp arm. It answers: do neutral lineages resolve in time, how long does a trial take, and
does the place of a founder in the code (lineage 1 or 2) matter?
"""

import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.camp_fire_level_test import level
from ecological_models.camp_fire_level_test.world import FIXED_1, FIXED_2, LOST, RUNNING

TRIALS = {"helping": 12_000, "following": 6_000}
PER_JOB, WORKERS = 100, 30
OUT = Path(__file__).parent / "data" / "pilot.json"


def resident(job):
    kind, number = job
    n, state, rows = level.burn_in(kind, 90 + number)          # seeds 300,090 and up: not the registered burn-ins
    late = rows[len(rows) // 2:]
    return kind, number, n, state, {"kind": kind, "number": number, "predators": float(np.nanmean(late[:, 0])),
                                    "fuel": float(np.nanmean(late[:, 1])), "move": float(np.nanmean(late[:, 2])),
                                    "never": float(np.nanmean(late[:, 3])), "r": float(np.nanmean(late[:, 5])),
                                    "births per predator-step": float(np.nanmean(late[:, 12])),
                                    "move at the end": np.round(np.quantile(state[3][:n], (0.1, 0.5, 0.9)), 2).tolist()}


def job(args):
    kind, first = args
    start, out = time.process_time(), []
    for i in range(first, first + PER_JOB):
        n, state = RESIDENT[kind][i % 2]
        ended, last, sizes = level.trial(90_000_000 + 1_000_000 * level.RESIDENTS.index(kind) + i, "own", level.MARKER, n, state)
        out.append((int(ended), int(last), sizes.ravel().tolist()))
    return kind, out, time.process_time() - start


if __name__ == "__main__":
    with Pool(4) as pool:
        made = pool.map(resident, [(k, i) for k in TRIALS for i in range(2)])
    RESIDENT = {k: [(n, s) for kind, _, n, s, _ in made if kind == k] for k in TRIALS}
    report = {"residents": [m[4] for m in made], "trials": {}}
    with Pool(WORKERS) as pool:
        done = pool.map(job, [(k, f) for k in TRIALS for f in range(0, TRIALS[k], PER_JOB)], chunksize=1)
    for k in TRIALS:
        rows = [r for kind, out, _ in done if kind == k for r in out]
        ended, last = np.array([r[0] for r in rows]), np.array([r[1] for r in rows])
        sizes = np.array([r[2] for r in rows]).reshape(len(rows), len(level.MARKS), 2)
        fixed = np.isin(ended, (FIXED_1, FIXED_2))
        report["trials"][k] = {
            "trials": len(rows), "both lost": int((ended == LOST).sum()), "lineage 1 fixed": int((ended == FIXED_1).sum()),
            "lineage 2 fixed": int((ended == FIXED_2).sum()), "censored": int((ended == RUNNING).sum()),
            "steps of a trial: median, 90%, 99%, longest": [int(x) for x in np.quantile(last, (0.5, 0.9, 0.99, 1.0))],
            "steps to a fixation": sorted(int(x) for x in last[fixed]),
            "sum of sizes at the marks, lineage 1 and 2": sizes.sum(axis=0).tolist(),
            "CPU-seconds per trial": sum(c for kind, _, c in done if kind == k) / len(rows)}
    OUT.write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
