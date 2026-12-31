"""Seen before registering (PREREG.md): the one arm of this check that was never run before, a random fire with
nobody following. It must lose helping for the check to be able to pass. Two runs per hunting range and start, at full
length, with their own seeds. From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_following_check.pilot
"""

import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.camp_fire_following_check.run_following import (COST, EVERY, LOOK_RANGE, RANGES, STARTS, STEPS,
                                                                       WORLDS)
from ecological_models.camp_fire_hunting_range.world import simulate
from ecological_models.camp_fire_screen.world import G0, OWN, PLACES, hamilton

SEEDS = 2
OUT = Path(__file__).parent / "data" / "pilot.json"


def run(job):
    hunt, start_fuel, s = job
    began, seed = time.process_time(), 950_000 + 1_000 * RANGES.index(hunt) + 100 * int(start_fuel) + s
    rows = simulate(seed, COST * G0, hunt, LOOK_RANGE, PLACES, *WORLDS["random fire"], start_fuel, False, True, False,
                    STEPS, EVERY)
    return {"hunt": hunt, "start": start_fuel, "seed": seed, "died out": bool(np.isnan(rows[-1, 0])),
            "fuel over time": np.round(rows[:, 1], 3).tolist(), **hamilton(rows[len(rows) // 2:]),
            "cpu seconds": time.process_time() - began}


if __name__ == "__main__":
    assert not OUT.exists(), f"{OUT} exists: one run only"
    simulate(0, G0, 3, 3, PLACES, OWN, OWN, 0.0, False, True, True, 1000, 1000)
    with Pool(12) as pool:
        runs = pool.map(run, [(h, st, s) for h in RANGES for st in STARTS for s in range(SEEDS)])
    for r in runs:
        print(r["hunt"], r["start"], r["seed"], r["died out"], round(r["fuel"], 3), round(r["move"], 3),
              round(r["cpu seconds"], 1))
    OUT.write_text(json.dumps(runs, indent=1))
