"""Seen before registering (PREREG.md): the world with nobody helping or following, at each hunting range.

No helper is placed and nothing evolves, so this shows nothing about whether helping holds. It gives what the paper
prediction needs (camp-mates, their relatedness, the relatedness of competitors), whether the predators persist, and how
long a run takes. From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_hunting_range.pilot
"""

import json
import time
from pathlib import Path

import numpy as np

from ecological_models.camp_fire_hunting_range.run_ranges import (COST, FIXED_EVERY, FIXED_STEPS, LOOK_RANGE, RANGES,
                                                                  room)
from ecological_models.camp_fire_hunting_range.world import simulate
from ecological_models.camp_fire_screen.world import G0, OWN, PLACES, hamilton

SEEDS = 4
OUT = Path(__file__).parent / "data" / "pilot.json"

if __name__ == "__main__":
    assert not OUT.exists(), f"{OUT} exists: one run only"
    simulate(0, G0, 3, 3, PLACES, OWN, OWN, 0.0, False, True, True, 1000, 1000)
    result = []
    for hunt in RANGES:
        runs = []
        for s in range(SEEDS):
            began, seed = time.process_time(), 900_000 + 100 * RANGES.index(hunt) + s
            rows = simulate(seed, COST * G0, hunt, LOOK_RANGE, PLACES, OWN, OWN, 0.0, False, False, False,
                            FIXED_STEPS, FIXED_EVERY)
            runs.append({"seed": seed, "died out": bool(np.isnan(rows[-1, 0])), **hamilton(rows[5:]),
                         "cpu seconds": time.process_time() - began})
        mean = {k: float(np.mean([r[k] for r in runs]))
                for k in ("predators", "camp_mates", "r", "r_c", "births", "cpu seconds")}
        mean["room"] = room(mean["camp_mates"], mean["r"], mean["r_c"])
        mean["room over net cost"] = mean["room"] / (COST - 1)
        result.append({"hunting range": hunt, "died out": sum(r["died out"] for r in runs), "mean": mean, "runs": runs})
        print(hunt, result[-1]["died out"], {k: round(v, 3) for k, v in mean.items()})
    OUT.write_text(json.dumps(result, indent=1))
