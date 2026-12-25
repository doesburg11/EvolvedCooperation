"""Rung 20a pilot (exploratory, before registration): arms T, X, NC at dispersal levels and seeds given on the command
line (default: four levels, 4 seeds, 200,000 states; usage: pilot_evolve.py WORKERS STATES PDISP,.. SEED0 NSEEDS OUT),
from all shirkers with mutation and immigrants (team_run.full_run). Per run: w (1,000-state window mean of mean G),
first rise (w >= 0.5), established (w >= 0.9), holds since (w >= 0.5 to the end), mean of mean G over the last
20,000 states, population, kin regressions. Output: data/OUT. Pilot seeds only (20000 and up).
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung20a_team_hunt import team_run as T

HERE = Path(__file__).resolve().parent
STATES = int(sys.argv[2]) if len(sys.argv) > 2 else 200_000
PDISP = tuple(float(v) for v in sys.argv[3].split(",")) if len(sys.argv) > 3 else (0.0, 0.35, 0.5, 1.0)
SEEDS = range(int(sys.argv[4]), int(sys.argv[4]) + int(sys.argv[5])) if len(sys.argv) > 5 else range(20000, 20004)
OUT = sys.argv[6] if len(sys.argv) > 6 else "pilot.json"


def window(x, w=1000):
    x = np.asarray(x, float)
    m = len(x) // w
    return np.nanmean(x[:m * w].reshape(m, w), axis=1)


def one(task):
    arm, pd, seed = task
    run = T.full_run(arm, seed, STATES, pd)
    w = window(run["mean_g"])
    ext = run["extinct_at"] >= 0
    up = np.flatnonzero(w >= 0.5)
    est = np.flatnonzero(w >= 0.9)
    s_E = int((est[0] + 1) * 1000) if len(est) else None
    holds = bool(s_E is not None and not ext and (w[est[0]:] >= 0.5).all())
    r = run["rows"]
    lowG = r[r[:, 1] < 0.1]
    return dict(arm=arm, pdisp=pd, seed=seed, extinct=int(run["extinct_at"]),
                first_rise=int((up[0] + 1) * 1000) if len(up) else None, s_E=s_E, holds=holds,
                last20k=float(np.nanmean(run["mean_g"][-20000:])) if not ext else None,
                n_end=float(r[-50:, 9].mean()), r_cand_lowG=float(np.nanmean(lowG[:, 14])) if len(lowG) else None,
                r_team_lowG=float(np.nanmean(lowG[:, 15])) if len(lowG) else None,
                w=[float(v) for v in w], cpu_s=run["cpu_s"])


if __name__ == "__main__":
    tasks = [(a, pd, s) for pd in PDISP for a in ("T", "X", "NC") for s in SEEDS]
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 12) as p:
        res = p.map(one, tasks)
    (HERE / "data" / OUT).write_text(json.dumps(res))
    for pd in PDISP:
        for a in ("T", "X", "NC"):
            rr = [x for x in res if x["pdisp"] == pd and x["arm"] == a]
            print(f"pdisp {pd} {a}: established {sum(x['s_E'] is not None for x in rr)}/{len(rr)}, holds {sum(x['holds'] for x in rr)}, "
                  f"extinct {sum(x['extinct'] >= 0 for x in rr)}, last20k G {[None if x['last20k'] is None else round(x['last20k'], 2) for x in rr]}, "
                  f"r_cand(lowG) {np.nanmean([x['r_cand_lowG'] or np.nan for x in rr]):.2f}, r_team {np.nanmean([x['r_team_lowG'] or np.nan for x in rr]):.2f}",
                  flush=True)
