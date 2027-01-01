"""Pilot before registration: entry check 6 (the learning rule evolves) and timing. Not evidence for any verdict.

    OMP_NUM_THREADS=1 .conda/bin/python -m ecological_models.conformist_punishment.pilot
"""
import json
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.conformist_punishment import model as M


def evolving(task):
    name, n, periods, s = task
    r = M.run_mutation(M.arm(name, n=n), "common", 9_000_000 + s, periods)
    return [name, n, periods, s] + [round(r[k], 3) for k in ("fD", "fD_end", "fP", "fP_end", "special", "special_end")]


def timing(task):
    name, inv, s = task
    prm = M.arm(name)
    t0 = time.time()
    res = (np.full((prm.N, prm.n), M.P, np.int64), np.full(prm.N, 0.5))
    lab, t, _ = M.trial(prm, res, inv, 9_100_000 + s, 200_000, [100])
    return name, inv, lab, t, time.time() - t0


if __name__ == "__main__":
    with Pool(28) as pool:
        ev = pool.map(evolving, [(a, n, T, s) for a in ("ME", "RE") for n, T in ((32, 2000), (64, 2000), (32, 10000))
                                 for s in range(5)], chunksize=1)
        # timing: neutral markers only (a punisher as 'invader' among punishers), all-punisher residents
        tm = pool.map(timing, [(a, M.P, s) for a in ("M", "RX") for s in range(6000)], chunksize=50)
    summary = {}
    for a in ("M", "RX"):
        x = [r for r in tm if r[0] == a]
        fx = [r[3] for r in x if r[2] in "IM"]
        summary[a] = dict(outcomes=Counter(r[2] for r in x), fixation_periods=[int(v) for v in np.percentile(fx, [10, 50, 100])] if fx else None,
                          cpu_s_per_trial=round(float(np.mean([r[4] for r in x])), 4))
    out = dict(columns=["arm", "n", "periods", "seed", "fD", "fD_end", "fP", "fP_end", "special", "special_end"], evolving=ev, timing=summary)
    p = Path(__file__).parent / "data" / "pilot.json"
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(out, indent=1))
    for r in ev:
        print(*r)
    print(json.dumps(summary))
