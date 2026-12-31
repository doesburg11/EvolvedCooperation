"""The registered test, stage by stage (PREREG.md). From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_join_limit.run_limits <stage>

Stages, in this order: evolve, judge. A stage refuses to start if the code is not the registered code, before the
earlier stage is complete, or if it was started before (one run only, also after an interruption: the marker
<stage>.started is made once and stays). Output goes to data/ here. The registered run is started with run_all.sh,
which runs the tests first.

Every arm with following is run with four limits on joining a camp: none, 14 (as in every earlier run), 10 and 7. One
more arm, the own world without following, measures what a first follower would find.
"""

import hashlib
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu

from ecological_models.camp_fire_join_limit import world as limit_world
from ecological_models.camp_fire_join_limit.world import COLUMNS, simulate
from ecological_models.camp_fire_screen import world as screen_world
from ecological_models.camp_fire_screen.world import G0, OWN, PLACES, RANDOM_CAMP, SPACE, hamilton

STAGES = ("evolve", "judge")
DATA = Path(__file__).parent / "data"
REGISTERED = Path(__file__).with_name("registered_hash.txt")   # the hash of the code as registered (PREREG.md)
RANGES = (3, 1, 0)                             # hunting range in camps: 49 grounds, 9 grounds, the own ground only
REFERENCE, LOCAL = 3, (1, 0)                   # 3 is the screen's world; 1 and 0 are the local ranges
LOOK_RANGE = 3                                 # how far a predator looks for a warmer camp: as in every earlier run
COST = 1.4 * 1.5 ** (3 / 4)                    # 1.8976 times the warmth a helper gives itself: the level test's cost
LIMITS = ("none", 14, 10, 7)                   # a camp takes a newcomer only while it has fewer members than this
USUAL, TIGHT, NONE = 14, 7, "none"             # 14: as in every earlier run; 7: the helpers that a full fire needs
WORLDS = {"own": (OWN, OWN), "random fire": (RANDOM_CAMP, OWN), "random birth": (OWN, RANDOM_CAMP)}   # fire, birth
STILL = "own, no following"                    # the own world in which nobody can follow (the limit is then idle)
ARMS = (*(f"{world}, limit {limit}" for limit in LIMITS for world in WORLDS), STILL)
STARTS = (0.0, 1.0)
SEEDS = 20                                     # runs per range, arm and start
STEPS, EVERY = 200_000, 5_000
KEPT, LOST, NEED = 0.25, 0.15, 18              # the screen's bars; 18 of 20 runs is the screen's share of 9 in 10
P_BAR, GAP = 0.01, 0.10                        # a difference counts if p < 0.01 and it is at least 0.10
BASE = 3_700_000                               # seed block of the registered runs (the tests' dry run has its own)
WORKERS = 30
ARM_FIELDS = ("fuel", "move", "never", "camp_mates", "r", "r_c", "sorting", "warmth", "below_ceiling", "predators",
              "moves", "turned_away", "warmer", "open_warmer", "closed", "largest")
NEEDED = ("predators", "fuel", "move", "moves", "turned_away", "warmer", "open_warmer", "closed", "largest")
COMPARED = {"none below 14": (NONE, USUAL), "14 below 10": (USUAL, 10), "14 below 7": (USUAL, TIGHT)}


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def arm_of(world, limit):
    return f"{world}, limit {limit}"


def settings_of(arm):
    """fire, birth, the limit on joining as the world takes it, and whether predators can follow."""
    if arm == STILL:
        return (*WORLDS["own"], USUAL, False)
    world, limit = arm.split(", limit ")
    return (*WORLDS[world], SPACE if limit == NONE else int(limit), True)


def experiment_hash():
    """One hash over what decides the result: both worlds, this file and the launcher."""
    files = (screen_world.__file__, limit_world.__file__, __file__, Path(__file__).with_name("run_all.sh"))
    return hashlib.sha256(b"".join(Path(f).read_bytes() for f in files)).hexdigest()[:16]


def strict(x):
    """The same content with every number that has no value (nan, infinity) as null: the files are then plain JSON."""
    if isinstance(x, dict):
        return {k: strict(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [strict(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return float(x) if math.isfinite(x) else None
    return x


def summary(stage):
    return json.loads((DATA / f"{stage}.json").read_text())


def rows_of(stage):
    """The runs of a stage as written; a measure without a value comes back as nan."""
    with (DATA / f"{stage}.jsonl").open() as file:
        return [{k: float("nan") if v is None else v for k, v in json.loads(line).items()} for line in file]


def start(stage):
    """Checks the registered hash and the order of the stages, and marks the stage as started; returns the hash.
    The marker stays for good, so a stage starts once, whatever happens to it afterwards."""
    code = experiment_hash()
    need(REGISTERED.exists() and REGISTERED.read_text().strip() == code, "the code is not the registered code")
    for earlier in STAGES[:STAGES.index(stage)]:
        need((DATA / f"{earlier}.json").exists(), f"{earlier} must run before {stage}")
        need(summary(earlier)["hash"] == code, f"the code changed after {earlier}")
    DATA.mkdir(exist_ok=True)
    try:
        with (DATA / f"{stage}.started").open("x") as marker:      # "x": only one process can make the marker
            marker.write(code)
    except FileExistsError:
        raise RuntimeError(f"{stage} was started before: one run only") from None
    return code


def finish(stage, code, began, content):
    content = {"stage": stage, "hash": code, "began": began, "ended": time.strftime("%F %T"), **content}
    with (DATA / f"{stage}.json").open("x") as file:
        file.write(json.dumps(strict(content), indent=1, allow_nan=False))


def spread(stage, work, jobs):
    """Runs the jobs on the workers, one line of output per job; returns the CPU-hours of the jobs."""
    simulate(0, G0, 3, 3, PLACES, PLACES, OWN, OWN, 0.0, False, True, True, 1000, 1000)    # compile before the workers
    cpu = 0.0
    with Pool(WORKERS) as pool, (DATA / f"{stage}.jsonl").open("x") as file:
        for row in pool.imap_unordered(work, jobs):
            cpu += row["cpu seconds"]
            file.write(json.dumps(strict(row), allow_nan=False) + "\n")
            file.flush()
    return cpu / 3600


def seed_of(hunt, arm, start_fuel, s):
    return BASE + 20_000 * RANGES.index(hunt) + 1_000 * ARMS.index(arm) + 100 * int(start_fuel) + s


def jobs_of():
    return [(h, arm, st, s) for s in range(SEEDS) for h in RANGES for arm in ARMS for st in STARTS]


def mean_of(values):
    """Mean of the values that have one; nan if none has."""
    values = [v for v in values if math.isfinite(v)]
    return float(np.mean(values)) if values else float("nan")


def over(top, bottom):
    """top / bottom, or nan where that has no value: a reported measure must not stop the verdict."""
    return top / bottom if math.isfinite(top) and math.isfinite(bottom) and bottom != 0 else float("nan")


def highest(values):
    """The highest of the values that have one; nan if none has."""
    values = values[~np.isnan(values)]
    return float(values.max()) if len(values) else float("nan")


def filled_rows(rows):
    """How many rows, from the first on, have a value in every NEEDED column; and how many of the rows after those
    have any value at all (none should: the world fills a row whole, and stops filling when the predators die out)."""
    whole = np.isfinite(rows[:, [COLUMNS.index(name) for name in NEEDED]]).all(axis=1)
    filled = len(rows) if whole.all() else int(np.argmin(whole))
    return filled, int((~np.isnan(rows[filled:])).any(axis=1).sum())


def one_run(job):
    """One run in which fuel and (unless the arm is the one without following) following evolve; measures over its
    second half. Died out: the number of predators fell below two at some step of the run, the last one included; the
    world then stops filling rows. Rows: the rows from the first on that have a value in every NEEDED column.
    Kept out: of the camps where a predator would be warmer, the share that take no newcomer (from the two means).
    Turned away: of the looks at a warmer camp, the share that found it closed (from the two means, in which every
    row weighs the same)."""
    hunt, arm, start_fuel, s = job
    began, seed = time.process_time(), seed_of(hunt, arm, start_fuel, s)
    fire, birth, join, follow = settings_of(arm)
    rows = simulate(seed, COST * G0, hunt, LOOK_RANGE, PLACES, join, fire, birth, start_fuel, False, True, follow,
                    STEPS, EVERY)
    filled, after = filled_rows(rows)
    late = rows[len(rows) // 2:]
    extra = {name: mean_of(late[:, COLUMNS.index(name)].tolist())
             for name in ("moves", "turned_away", "warmer", "open_warmer", "closed", "largest")}
    return {"hunt": hunt, "arm": arm, "start": start_fuel, "s": s, "seed": seed,
            "died out": filled < len(rows), "rows": filled, "values after the last row": after,
            "fuel over time": np.round(rows[:, 1], 3).tolist(), "move over time": np.round(rows[:, 2], 3).tolist(),
            "moves over time": np.round(rows[:, COLUMNS.index("moves")], 6).tolist(),
            "highest move": highest(rows[:, 2]), "most moves": highest(rows[:, COLUMNS.index("moves")]),
            "most turned away": highest(rows[:, COLUMNS.index("turned_away")]),
            "largest camp ever": highest(rows[:, COLUMNS.index("largest")]),
            **hamilton(late), **extra, "kept out": 1 - over(extra["open_warmer"], extra["warmer"]),
            "turned away": over(extra["turned_away"], extra["turned_away"] + extra["moves"]),
            "cpu seconds": time.process_time() - began}


def evolve():
    code, began = start("evolve"), time.strftime("%F %T")
    jobs = jobs_of()
    finish("evolve", code, began, {"runs": len(jobs), "cpu hours": spread("evolve", one_run, jobs)})


def check_runs(ev):
    """The runs on file must be exactly the registered ones: every run once, with its own seed. A run died out if
    and only if it lacks rows, and no run has values after its last row. A run that did not die out must have its
    fuel. In a run without following nobody may follow, move or be turned away. And with a limit on joining of 14 or
    less no camp may have had more than 14 members at any moment up to the run's last row."""
    seen = sorted((r["hunt"], r["arm"], r["start"], r["s"], r["seed"]) for r in ev)
    need(seen == sorted((*job, seed_of(*job)) for job in jobs_of()), "the runs on file are not the registered ones")
    need(all(r["died out"] == (r["rows"] < STEPS // EVERY) for r in ev), "rows and dying out do not agree in a run")
    need(all(r["values after the last row"] == 0 for r in ev), "a run has values after a row without them")
    need(all(r["died out"] or math.isfinite(r["fuel"]) for r in ev), "a run that did not die out has no fuel")
    still = [r for r in ev if r["arm"] == STILL]
    idle = ("highest move", "most moves", "most turned away")
    need(all(all(r[k] == 0 for k in idle) if r["rows"] else all(math.isnan(r[k]) for k in idle) for r in still),
         "predators follow in a run without following")
    need(all(r["largest camp ever"] <= PLACES for r in ev if r["rows"] and not r["arm"].endswith(f"limit {NONE}")),
         "a camp grew beyond its places although joining was limited")


def values_of(runs, key):
    """The values of the runs that did not die out and have one."""
    return [r[key] for r in runs if not r["died out"] and math.isfinite(r[key])]


def checks_of(runs, limit):
    """The screen's four checks on the three arms with one limit on joining."""
    own, fire, birth = (arm_of(world, limit) for world in WORLDS)
    kept = [sum(not r["died out"] and r["fuel"] >= KEPT for r in runs[own, st]) for st in STARTS]
    lost = {name: [sum(not r["died out"] and r["fuel"] <= LOST for r in runs[arm, st]) for st in STARTS]
            for name, arm in (("random fire", fire), ("random birth", birth))}
    checks = {"1 arises": kept[0] >= NEED, "2 kept": kept[1] >= NEED,
              "3 lost, random fire": min(lost["random fire"]) >= NEED,
              "4 lost, random birth": min(lost["random birth"]) >= NEED}
    return {"holds": all(checks.values()), "checks": checks,
            "own arm keeps helping": checks["1 arises"] and checks["2 kept"],
            "kept runs from 0 and 1": kept, "lost runs from 0 and 1": lost}


def lower(low, high, key="fuel"):
    """Is `key` lower in the runs `low` than in the runs `high`? One-sided Mann-Whitney test (normal approximation
    with correction for ties and continuity) on the runs that did not die out. Shown: p below P_BAR and the means at
    least GAP apart. With fewer than NEED runs on a side the comparison is not made and counts as not shown."""
    a, b = values_of(low, key), values_of(high, key)
    out = {"runs": [len(a), len(b)], "mean low": mean_of(a), "mean high": mean_of(b), "gap": float("nan"),
           "p": float("nan"), "shown": False}
    if min(len(a), len(b)) < NEED:
        return out
    out["gap"] = out["mean high"] - out["mean low"]
    out["p"] = float(mannwhitneyu(a, b, alternative="less", method="asymptotic").pvalue)
    out["shown"] = bool(out["p"] < P_BAR and out["gap"] >= GAP)
    return out


def arms_of(ev):
    return {(arm, st): [r for r in ev if (r["arm"], r["start"]) == (arm, st)] for arm in ARMS for st in STARTS}


def both_starts(runs, arm):
    return [r for st in STARTS for r in runs[arm, st]]


def from_each_start(low_arm, high_arm, key="fuel"):
    """`lower` from each start, and whether both starts show it. The arms are given as (runs by arm and start, arm)."""
    (low_runs, low), (high_runs, high) = low_arm, high_arm
    out = {f"from {int(st)}": lower(low_runs[low, st], high_runs[high, st], key) for st in STARTS}
    return {**out, "shown": all(v["shown"] for v in out.values())}


def table_of(hunt, ev):
    """At one hunting range: the four checks at every limit, the own world's fuel compared between limits, and the
    reported measures, from that range's runs."""
    runs = arms_of(ev)
    need(all(len(runs[key]) == SEEDS for key in runs), f"runs are missing at hunting range {hunt}")
    compared = {name: from_each_start((runs, arm_of("own", low)), (runs, arm_of("own", high)))
                for name, (low, high) in COMPARED.items()}
    measures = {arm: {k: mean_of(values_of(both_starts(runs, arm), k))     # of the runs that did not die out
                      for k in ARM_FIELDS + ("kept out", "turned away")} for arm in ARMS}
    for m in measures.values():
        m["room"] = over(m["camp_mates"] * (m["r"] - m["r_c"]), 1 - m["r_c"])
    return {"hunting range": hunt, "checks": {str(limit): checks_of(runs, limit) for limit in LIMITS},
            "own world, fuel compared": compared,
            "died out": {f"{arm}, from {int(st)}": sum(r["died out"] for r in runs[arm, st]) for arm, st in runs},
            "measures, both starts": measures,
            "mean fuel": {f"{arm}, from {int(st)}": mean_of(values_of(runs[arm, st], "fuel")) for arm, st in runs}}


def tests_of(tables):
    """The registered tests, from the tables of the three ranges."""
    by_range = {t["hunting range"]: t for t in tables}
    wide = by_range[REFERENCE]["own world, fuel compared"]["none below 14"]["shown"]
    local = {h: {"the four checks hold at limit 7": by_range[h]["checks"][str(TIGHT)]["holds"],
                 "fuel higher at limit 7 than at 14": by_range[h]["own world, fuel compared"]["14 below 7"]["shown"]}
             for h in LOCAL}
    return {"reference: the four checks hold at range 3, limit 14": by_range[REFERENCE]["checks"][str(USUAL)]["holds"],
            "W: at range 3 fuel is lower without a limit than with 14": wide,
            "L": {f"range {h}": {**parts, "holds": all(parts.values())} for h, parts in local.items()}}


def verdict_of(tests):
    """PASSED: test W holds and test L holds at both local ranges. No verdict if the reference fails."""
    if not tests["reference: the four checks hold at range 3, limit 14"]:
        return "INVALID: the checks do not hold at the reference range with the limit of 14"
    shown = tests["W: at range 3 fuel is lower without a limit than with 14"] and all(
        part["holds"] for part in tests["L"].values())
    return "PASSED" if shown else "NOT PASSED"


def doors_of(per_range):
    """The second registered test, outside the verdict: in the own world without following, is the share of warmer
    camps that take no newcomer lower at a local range than at range 3?"""
    still = {h: arms_of(per_range[h]) for h in RANGES}
    return {f"range {h} against range {REFERENCE}": from_each_start((still[h], STILL), (still[REFERENCE], STILL),
                                                                     "kept out") for h in LOCAL}


def judge():
    code, began = start("judge"), time.strftime("%F %T")
    ev = rows_of("evolve")
    check_runs(ev)
    per_range = {h: [r for r in ev if r["hunt"] == h] for h in RANGES}
    tables = [table_of(h, per_range[h]) for h in RANGES]
    tests = tests_of(tables)
    verdict = verdict_of(tests)
    doors = doors_of(per_range)
    finish("judge", code, began, {"verdict": verdict, "tests": tests, "cost": COST, "looking range": LOOK_RANGE,
                                  "kept out less often than at the reference range, without following": doors,
                                  "ranges": tables, "cpu hours": summary("evolve")["cpu hours"]})
    print(verdict)
    print(json.dumps(strict(tests), indent=1))
    for t in tables:
        for limit in LIMITS:
            c = t["checks"][str(limit)]
            own = t["measures, both starts"][arm_of("own", limit)]
            print(f"range {t['hunting range']} limit {limit}:", "holds" if c["holds"] else "does not hold",
                  c["kept runs from 0 and 1"], c["lost runs from 0 and 1"], f"fuel {own['fuel']:.3f}",
                  f"moves per 1000 {1000 * own['moves']:.2f}", f"turned away {own['turned away']:.2f}",
                  f"kept out {own['kept out']:.2f}", f"largest {own['largest']:.1f}")
        still = t["measures, both starts"][STILL]
        print(f"range {t['hunting range']} without following: fuel {still['fuel']:.3f}",
              f"kept out {still['kept out']:.3f}", f"closed {still['closed']:.3f}")
    for name, d in doors.items():
        print(name, {k: (round(v["gap"], 3), f"{v['p']:.2g}", v["shown"]) for k, v in d.items() if k != "shown"},
              "shown" if d["shown"] else "not shown")


if __name__ == "__main__":
    need(len(sys.argv) == 2 and sys.argv[1] in STAGES, f"name one stage: {', '.join(STAGES)}")
    {"evolve": evolve, "judge": judge}[sys.argv[1]]()
