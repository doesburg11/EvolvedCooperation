"""Short evolving trials before registration (entry check 6): is helping left after both traits evolve, and lost in the controls?

    python -m ecological_models.camp_fire_screen.pilot

Trial 1 (data/pilot1.json) had no limit on camp size and costs 1.25, 2, 3, 5: helping wore down and camps grew to 150-240.
Trial 2, below, has PLACES places per camp. Its rule was written before it ran (README.md).
"""

import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.camp_fire_screen.world import G0, OWN, PLACES, RANDOM_CAMP, hamilton, simulate

COSTS = (1.1, 1.5, 2.0, 3.0)            # k as a multiple of G0
ARMS = {"own": (OWN, OWN), "random fire": (RANDOM_CAMP, OWN), "random birth": (OWN, RANDOM_CAMP)}
STARTS, SEEDS, STEPS, EVERY, HUNT, WORKERS = (0.0, 1.0), (910, 911), 200_000, 5_000, 3, 4
OUT = Path(__file__).parent / "data" / "pilot2.json"


def one(job):
    cost, arm, start, seed = job
    rows = simulate(seed, cost * G0, HUNT, PLACES, *ARMS[arm], start, False, True, True, STEPS, EVERY)
    late = hamilton(rows[len(rows) // 2:])
    return {"cost": cost, "arm": arm, "start": start, "seed": seed, "fuel over time": np.round(rows[::4, 1], 3).tolist(), **late}


if __name__ == "__main__":
    simulate(0, G0, HUNT, PLACES, 0, 0, 0.0, False, True, True, 1000, 1000)
    jobs = [(c, a, s, e) for c in COSTS for a in ARMS for s in STARTS for e in SEEDS]
    with Pool(WORKERS) as pool:
        rows = pool.map(one, jobs, chunksize=1)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r["cost"], f"{r['arm']:13}", r["start"], r["seed"], *(f"{k} {r[k]:.3f}" for k in ("fuel", "move", "never", "camp_mates", "r", "r_c", "warmth", "predators", "ratio")))
