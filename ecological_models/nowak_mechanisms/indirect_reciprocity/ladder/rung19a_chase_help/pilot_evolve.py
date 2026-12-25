"""Rung 19a, pilot before registration (entry check 6; disclosed in PREREGISTRATION.md): from no helping (rung 17c's start,
all defectors, mutation and arriving defectors as rung 17c), let the genes evolve for 150,000 states in a few chase
settings, 6 runs with standing intact (T) and 3 shuffled (X) per setting, and record whether helping is left there.
Seeds 9800 + 10 x setting + i, not used by any registered run. Output: data/pilot.json.
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import chase_run as CR

K = 10
SETTINGS = [(0.1, 0.8, 0.5), (0.2, 1.0, 0.7), (0.1, 0.8, 1.0)]
STATES = 150_000
OUT = Path(__file__).resolve().parent / "data" / "pilot.json"


def ch_of(p1, p2, be):
    return (p1, p2, be / (K * p1))


def job(a):
    si, arm, i = a
    seed = 9800 + 10 * si + i
    t0 = time.process_time()
    run = CR.new_run(STATES)
    run["mv"] = np.zeros(CR.M.NMV)
    while run["next_block"] * CR.BLOCK < STATES and run["extinct_at"] < 0:
        run = CR.run_block(arm, seed, run, ch_of(*SETTINGS[si]), states=STATES)
    g = np.asarray(run["mean_g"][:STATES])
    rows = np.asarray(run["rows"])
    w = np.convolve(np.nan_to_num(g), np.ones(1000) / 1000, mode="valid")
    est = np.flatnonzero(w >= 0.9)
    return dict(setting=list(SETTINGS[si]), arm=arm, seed=seed, extinct_at=int(run["extinct_at"]),
                first_established=int(est[0] + 1000) if len(est) else None,
                g_last5000=float(np.nanmean(g[-5000:])), bg_last5000=float(rows[rows[:, 0] > STATES - 5000, 2].mean()),
                n_last5000=float(rows[rows[:, 0] > STATES - 5000, 9].mean()), cpu_s=time.process_time() - t0)


def main():
    jobs = [(si, arm, i) for si in range(len(SETTINGS)) for arm, nn in (("T", 6), ("X", 3)) for i in range(nn)]
    with ProcessPoolExecutor(max_workers=30) as ex:
        res = list(ex.map(job, jobs))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(dict(runs=res, cpu_s=sum(r["cpu_s"] for r in res), states=STATES), indent=1))
    for r in res:
        print(r["setting"], r["arm"], r["seed"], "est", r["first_established"], "G", round(r["g_last5000"], 2),
              "Bg", round(r["bg_last5000"], 3), "n", round(r["n_last5000"]), "cpu", round(r["cpu_s"]))


if __name__ == "__main__":
    main()
