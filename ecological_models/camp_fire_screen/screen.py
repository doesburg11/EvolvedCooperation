"""The registered screen (PREREG.md). Parts can run one after another; judge needs all of them.

    python -m ecological_models.camp_fire_screen.screen evolve     (about 60 minutes on 4 cores)
    python -m ecological_models.camp_fire_screen.screen fixed      (about 5 minutes)
    python -m ecological_models.camp_fire_screen.screen judge
"""

import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.camp_fire_screen.world import G0, OWN, PLACES, RANDOM_CAMP, hamilton, simulate

COSTS = tuple(1.4 * 1.5 ** (i / 4) for i in range(10))     # five neighbouring costs span a factor 1.5
ARMS = {"own": (OWN, OWN), "random fire": (RANDOM_CAMP, OWN), "random birth": (OWN, RANDOM_CAMP),
        "own, no following": (OWN, OWN), "random birth, no following": (OWN, RANDOM_CAMP)}
REPORTED = 5                                               # seeds of the last two arms, which are not judged
SEEDS, STEPS, EVERY, HUNT, WORKERS = 10, 200_000, 5_000, 3, 4
KEPT, LOST, NEED, RATIO, RANGE = 0.25, 0.15, 9, 1.5, 1.5
FIXED_FUEL, FIXED_STEPS = 0.5, 20_000
DATA = Path(__file__).parent / "data"


def evolve(job):
    i, arm, start, s = job
    seed = 100_000 + 1000 * i + 100 * list(ARMS).index(arm) + 50 * int(start) + s
    rows = simulate(seed, COSTS[i] * G0, HUNT, PLACES, *ARMS[arm], start, False, True, "no following" not in arm, STEPS, EVERY)
    return {"cost": i, "arm": arm, "start": start, "s": s, "seed": seed, "died out": bool(np.isnan(rows[-1, 0])),
            "fuel over time": np.round(rows[:, 1], 3).tolist(), **hamilton(rows[len(rows) // 2:])}


def fixed(job):
    i, kind, s = job
    fuel, mixed, birth = {"none": (0.0, False, OWN), "all": (FIXED_FUEL, False, OWN), "mixed": (FIXED_FUEL, True, RANDOM_CAMP)}[kind]
    seed = 200_000 + 1000 * i + 100 * ("none", "all", "mixed").index(kind) + s
    rows = simulate(seed, COSTS[i] * G0, HUNT, PLACES, OWN, birth, fuel, mixed, False, False, FIXED_STEPS, 1000)
    return {"cost": i, "kind": kind, "s": s, "seed": seed, "died out": bool(np.isnan(rows[-1, 0])), "helpers at start": 4 / 7, "helpers at end": 1 - rows[-1, 3], **hamilton(rows[5:])}


def widest(passed):
    """Highest over lowest cost of the longest run of neighbouring passing costs (0 if none passes)."""
    best, start = 0.0, None
    for i, ok in enumerate(passed):
        start = (i if start is None else start) if ok else None
        if ok:
            best = max(best, COSTS[i] / COSTS[start])
    return best


def judge():
    ev = [json.loads(x) for x in (DATA / "evolve.jsonl").open()]
    fx = [json.loads(x) for x in (DATA / "fixed.jsonl").open()]
    assert len(ev) == (60 + 4 * REPORTED) * len(COSTS) and len(fx) == 30 * len(COSTS)
    table = []
    for i, cost in enumerate(COSTS):
        e = lambda arm, start: [r for r in ev if (r["cost"], r["arm"], r["start"]) == (i, arm, start)]
        f = lambda kind: [r for r in fx if (r["cost"], r["kind"]) == (i, kind)]
        kept = [sum(not r["died out"] and r["fuel"] >= KEPT for r in e("own", st)) for st in (0.0, 1.0)]
        lost = {a: [sum(not r["died out"] and r["fuel"] <= LOST for r in e(a, st)) for st in (0.0, 1.0)] for a in ("random fire", "random birth")}
        rare = {k: float(np.mean([r[k] for r in f("none")])) for k in ("rb", "b", "c", "r", "r_c", "camp_mates", "predators")}
        alive = not any(r["died out"] for kind in ("none", "all") for r in f(kind))
        ratio = (rare["rb"] - rare["r_c"] * rare["b"]) / (rare["c"] * (1 - rare["r_c"]))
        fall = sum(not r["died out"] and r["helpers at end"] < r["helpers at start"] for r in f("mixed"))
        group = float(np.mean([r["predators"] for r in f("all")])) / rare["predators"]
        checks = {"1 arises": kept[0] >= NEED, "2 kept": kept[1] >= NEED, "3 lost, random fire": min(lost["random fire"]) >= NEED,
                  "4 lost, random birth": min(lost["random birth"]) >= NEED, "5 r x b": alive and rare["c"] > 0 and ratio >= RATIO,
                  "6 dilemma": alive and fall >= NEED and group > 1}
        table.append({"cost": cost, "passes": all(checks.values()), "checks": checks, "kept runs from 0 and 1": kept, "lost runs from 0 and 1": lost,
                      "ratio when rare": ratio, "rare": rare, "mixed runs in which helpers fall": fall, "predators, all help / none": group,
                      "own arm, from 0": {k: float(np.nanmean([r[k] for r in e("own", 0.0)])) for k in ("ratio", "r", "r_c", "camp_mates", "sorting", "warmth", "move", "never", "predators")},
                      "sorting": {a: float(np.nanmean([r["sorting"] for st in (0.0, 1.0) for r in e(a, st)])) for a in ARMS},
                      "mean fuel": {f"{a}, from {int(st)}": float(np.mean([r["fuel"] for r in e(a, st)])) for a in ARMS for st in (0.0, 1.0)}})
    span = widest([t["passes"] for t in table])
    verdict = {"PASSED": bool(span >= RANGE - 1e-9), "range of costs that pass": span, "needed": RANGE, "costs": table}
    (DATA / "verdict.json").write_text(json.dumps(verdict, indent=1))
    print("PASSED" if verdict["PASSED"] else "NOT PASSED", "range", round(span, 3))
    for t in table:
        print(f"{t['cost']:.2f}", "pass" if t["passes"] else "fail", t["kept runs from 0 and 1"], t["lost runs from 0 and 1"], f"ratio {t['ratio when rare']:.2f}",
              f"fall {t['mixed runs in which helpers fall']}", f"group {t['predators, all help / none']:.2f}", {k: round(v, 3) for k, v in t["mean fuel"].items()})


if __name__ == "__main__":
    part = sys.argv[1]
    if part == "judge":
        judge()
        sys.exit()
    if part == "evolve":
        work, jobs = evolve, [(i, a, st, s) for s in range(SEEDS) for i in range(len(COSTS)) for a in ARMS for st in (0.0, 1.0)
                             if s < REPORTED or "no following" not in a]
    else:
        work, jobs = fixed, [(i, k, s) for s in range(SEEDS) for i in range(len(COSTS)) for k in ("none", "all", "mixed")]
    out = DATA / f"{part}.jsonl"
    assert not out.exists(), f"{out} exists: one run only"
    simulate(0, G0, HUNT, PLACES, OWN, OWN, 0.0, False, True, True, 1000, 1000)
    with Pool(WORKERS) as pool, out.open("w") as file:
        for row in pool.imap_unordered(work, jobs):
            file.write(json.dumps(row) + "\n")
            file.flush()
