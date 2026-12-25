"""Rung 19b, pilot before any registration (entry check 6): from no helping (rung 17c's start, all defectors, mutation and
arriving defectors as rung 17c), let the genes evolve for 150,000 states under the located chase at settings A (p1 0.4,
p2 0.9, hreq 8, food 1,280) and B (0.4, 0.7, 8, 1,600), 6 runs with standing intact (T) and 3 shuffled (X) per setting,
and record whether helping is left there. Seeds 9500 + 10 x setting + i. Output: data/pilot.json. The chase-off control
is rung 19a's (data/pilot_control.txt there; the off path is the same code, tested).
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19b_chase_located_food import chase_run as CR

K = 10
SETTINGS = [(0.4, 0.9, 8, 1280), (0.4, 0.7, 8, 1600)]
STATES = 150_000
OUT = Path(__file__).resolve().parent / "data" / "pilot.json"


def ch_of(p1, p2, hreq, food):
    return (p1, p2, hreq, food)


def job(a):
    si, arm, i = a
    seed = 9500 + 10 * si + i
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
        print(r["setting"], r["arm"], r["seed"], "est", r["first_established"], "G", r["g_last5000"],
              "Bg", round(r["bg_last5000"], 3), "n", r["n_last5000"], "cpu", round(r["cpu_s"]))


if __name__ == "__main__":
    main()
