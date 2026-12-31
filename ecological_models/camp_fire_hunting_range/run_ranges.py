"""The registered step, stage by stage (PREREG.md). From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_hunting_range.run_ranges <stage>

Stages, in this order: fixed, evolve, judge. A stage refuses to start if the code is not the registered code, before the
earlier stages are complete, or if it was started before (one run only, also after an interruption: the marker
<stage>.started is made once and stays). Output goes to data/ here. The registered run is started with run_all.sh,
which runs the tests first.
"""

import hashlib
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.camp_fire_hunting_range import world as range_world
from ecological_models.camp_fire_hunting_range.world import simulate
from ecological_models.camp_fire_screen import world as screen_world
from ecological_models.camp_fire_screen.world import G0, OWN, PLACES, RANDOM_CAMP, hamilton

STAGES = ("fixed", "evolve", "judge")
DATA = Path(__file__).parent / "data"
REGISTERED = Path(__file__).with_name("registered_hash.txt")   # the hash of the code as registered (PREREG.md)
RANGES = (3, 2, 1, 0)                          # hunting range in camps; 3 is the reference (the screen's world)
REFERENCE, TESTED = 3, (2, 1)                  # range 0 is reported and is not part of the verdict
LOOK_RANGE = 3                                 # how far a predator looks for a warmer camp: as in every earlier run
COST = 1.4 * 1.5 ** (3 / 4)                    # 1.8976 times the warmth a helper gives itself: the level test's cost
ARMS = {"own": (OWN, OWN), "random fire": (RANDOM_CAMP, OWN), "random birth": (OWN, RANDOM_CAMP),
        "own, no following": (OWN, OWN), "random birth, no following": (OWN, RANDOM_CAMP)}
JUDGED = ("own", "random fire", "random birth")
STARTS = (0.0, 1.0)
SEEDS, REPORTED_SEEDS = 20, 10                 # runs per arm and start: judged arms, and the two reported arms
STEPS, EVERY = 200_000, 5_000
KEPT, LOST, NEED = 0.25, 0.15, 18              # the screen's bars; 18 of 20 runs is the screen's share of 9 in 10
RATIO = 1.5                                    # the screen's bar for r x b over c while helping is rare (reported)
KINDS = ("none", "all", "mixed")               # fixed types: nobody helps, everybody helps, 4 of 7 founders help
HELPERS_AT_START = {"none": 0.0, "all": 1.0, "mixed": 4 / 7}
FIXED_TYPES = {"none": (0.0, False, OWN), "all": (0.5, False, OWN),       # fuel, mixed founders, where newborns start
               "mixed": (0.5, True, RANDOM_CAMP)}
FIXED_STEPS, FIXED_EVERY, FIXED_SEEDS, FIXED_NEED = 20_000, 1_000, 10, 9
EVOLVED_BASE, FIXED_BASE = 1_700_000, 1_800_000    # seed blocks of the registered runs (the tests' dry run has its own)
WORKERS = 30
RARE_FIELDS = ("rb", "b", "c", "r", "r_c", "camp_mates", "predators")
OWN_FIELDS = ("ratio", "r", "r_c", "camp_mates", "sorting", "warmth", "move", "never", "predators")


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def experiment_hash():
    """One hash over what decides the result: both worlds, this file and the launcher."""
    files = (screen_world.__file__, range_world.__file__, __file__, Path(__file__).with_name("run_all.sh"))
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
    simulate(0, G0, 3, 3, PLACES, OWN, OWN, 0.0, False, True, True, 1000, 1000)     # compile before the workers start
    cpu = 0.0
    with Pool(WORKERS) as pool, (DATA / f"{stage}.jsonl").open("x") as file:
        for row in pool.imap_unordered(work, jobs):
            cpu += row["cpu seconds"]
            file.write(json.dumps(strict(row), allow_nan=False) + "\n")
            file.flush()
    return cpu / 3600


def seed_of_evolved(hunt, arm, start_fuel, s):
    return EVOLVED_BASE + 10_000 * RANGES.index(hunt) + 1_000 * list(ARMS).index(arm) + 100 * int(start_fuel) + s


def seed_of_fixed(hunt, kind, s):
    return FIXED_BASE + 10_000 * RANGES.index(hunt) + 1_000 * KINDS.index(kind) + s


def evolved_jobs():
    return [(h, arm, st, s) for s in range(SEEDS) for h in RANGES for arm in ARMS for st in STARTS
            if arm in JUDGED or s < REPORTED_SEEDS]


def fixed_jobs():
    return [(h, kind, s) for s in range(FIXED_SEEDS) for h in RANGES for kind in KINDS]


def evolved_run(job):
    """One run in which fuel and (unless the arm says no following) following evolve; measures over its second half.
    Died out: the number of predators fell below two at some step of the run, the last one included."""
    hunt, arm, start_fuel, s = job
    began, seed = time.process_time(), seed_of_evolved(hunt, arm, start_fuel, s)
    follow = "no following" not in arm
    rows = simulate(seed, COST * G0, hunt, LOOK_RANGE, PLACES, *ARMS[arm], start_fuel, False, True, follow,
                    STEPS, EVERY)
    return {"hunt": hunt, "arm": arm, "start": start_fuel, "s": s, "seed": seed,
            "died out": bool(np.isnan(rows[-1, 0])), "fuel over time": np.round(rows[:, 1], 3).tolist(),
            **hamilton(rows[len(rows) // 2:]), "cpu seconds": time.process_time() - began}


def fixed_run(job):
    """One run with fixed types, nobody following, no mutation (the screen's): measures over rows 6 to 20."""
    hunt, kind, s = job
    began, seed = time.process_time(), seed_of_fixed(hunt, kind, s)
    fuel, mixed, birth = FIXED_TYPES[kind]
    rows = simulate(seed, COST * G0, hunt, LOOK_RANGE, PLACES, OWN, birth, fuel, mixed, False, False,
                    FIXED_STEPS, FIXED_EVERY)
    return {"hunt": hunt, "kind": kind, "s": s, "seed": seed, "died out": bool(np.isnan(rows[-1, 0])),
            "helpers at start": HELPERS_AT_START[kind], "helpers at end": 1 - rows[-1, 3], **hamilton(rows[5:]),
            "cpu seconds": time.process_time() - began}


def fixed():
    code, began = start("fixed"), time.strftime("%F %T")
    jobs = fixed_jobs()
    finish("fixed", code, began, {"runs": len(jobs), "cpu hours": spread("fixed", fixed_run, jobs)})


def evolve():
    code, began = start("evolve"), time.strftime("%F %T")
    jobs = evolved_jobs()
    finish("evolve", code, began, {"runs": len(jobs), "cpu hours": spread("evolve", evolved_run, jobs)})


def check_runs(ev, fx):
    """The runs on file must be exactly the registered ones: every run once, with its own seed."""
    seen = sorted((r["hunt"], r["arm"], r["start"], r["s"], r["seed"]) for r in ev)
    need(seen == sorted((*job, seed_of_evolved(*job)) for job in evolved_jobs()),
         "the evolving runs on file are not the registered ones")
    seen = sorted((r["hunt"], r["kind"], r["s"], r["seed"]) for r in fx)
    need(seen == sorted((*job, seed_of_fixed(*job)) for job in fixed_jobs()),
         "the runs with fixed types on file are not the registered ones")


def mean_of(values):
    """Mean of the values that have one; nan if none has."""
    values = [v for v in values if math.isfinite(v)]
    return float(np.mean(values)) if values else float("nan")


def over(top, bottom):
    """top / bottom, or nan where that has no value: a reported measure must not stop the verdict."""
    return top / bottom if math.isfinite(top) and math.isfinite(bottom) and bottom != 0 else float("nan")


def room(camp_mates, r, r_c):
    """The largest net cost, in units of the warmth a helper gives one camp-mate, that kinship by place can repay."""
    return over(camp_mates * (r - r_c), 1 - r_c)


def table_of(hunt, ev, fx):
    """The checks and the reported measures at one hunting range, from that range's evolved and fixed runs."""
    runs = {(arm, st): [r for r in ev if (r["arm"], r["start"]) == (arm, st)] for arm in ARMS for st in STARTS}
    types = {kind: [r for r in fx if r["kind"] == kind] for kind in KINDS}
    need(all(len(runs[arm, st]) == (SEEDS if arm in JUDGED else REPORTED_SEEDS) for arm, st in runs)
         and all(len(types[kind]) == FIXED_SEEDS for kind in KINDS), f"runs are missing at hunting range {hunt}")
    kept = [sum(not r["died out"] and r["fuel"] >= KEPT for r in runs["own", st]) for st in STARTS]
    lost = {arm: [sum(not r["died out"] and r["fuel"] <= LOST for r in runs[arm, st]) for st in STARTS]
            for arm in JUDGED[1:]}
    checks = {"1 arises": kept[0] >= NEED, "2 kept": kept[1] >= NEED,
              "3 lost, random fire": min(lost["random fire"]) >= NEED,
              "4 lost, random birth": min(lost["random birth"]) >= NEED}
    rare = {k: mean_of([r[k] for r in types["none"]]) for k in RARE_FIELDS}
    alive = not any(r["died out"] for kind in ("none", "all") for r in types[kind])
    ratio = over(rare["rb"] - rare["r_c"] * rare["b"], rare["c"] * (1 - rare["r_c"]))
    fall = sum(not r["died out"] and r["helpers at end"] < r["helpers at start"] for r in types["mixed"])
    group = over(mean_of([r["predators"] for r in types["all"]]), rare["predators"])
    reported = {"r x b over c when rare": ratio,
                "r x b over c at least 1.5": bool(alive and rare["c"] > 0 and ratio >= RATIO),
                "room when rare": room(rare["camp_mates"], rare["r"], rare["r_c"]), "rare": rare,
                "no run with nobody or everybody helping died out": alive,
                "mixed runs in which helpers fall": fall, "predators, all help / none": group,
                "dilemma": bool(alive and fall >= FIXED_NEED and group > 1)}
    return {"hunting range": hunt, "holds": all(checks.values()), "checks": checks,
            "own arm keeps helping": checks["1 arises"] and checks["2 kept"],
            "kept runs from 0 and 1": kept, "lost runs from 0 and 1": lost,
            "died out": {f"{arm}, from {int(st)}": sum(r["died out"] for r in runs[arm, st]) for arm, st in runs},
            "reported": reported,
            "own arm, from 0": {k: mean_of([r[k] for r in runs["own", 0.0]]) for k in OWN_FIELDS},
            "sorting": {arm: mean_of([r["sorting"] for st in STARTS for r in runs[arm, st]]) for arm in ARMS},
            "mean fuel": {f"{arm}, from {int(st)}": mean_of([r["fuel"] for r in runs[arm, st]]) for arm, st in runs}}


def verdict_of(tables):
    """PASSED: the four checks hold at both tested ranges. No verdict if they do not hold at the reference range."""
    holds = {t["hunting range"]: t["holds"] for t in tables}
    if not holds[REFERENCE]:
        return "INVALID: the checks do not hold at the reference range"
    return "PASSED" if all(holds[h] for h in TESTED) else "NOT PASSED"


def judge():
    code, began = start("judge"), time.strftime("%F %T")
    ev, fx = rows_of("evolve"), rows_of("fixed")
    check_runs(ev, fx)
    tables = [table_of(h, [r for r in ev if r["hunt"] == h], [r for r in fx if r["hunt"] == h]) for h in RANGES]
    verdict = verdict_of(tables)
    cpu = summary("fixed")["cpu hours"] + summary("evolve")["cpu hours"]
    finish("judge", code, began, {"verdict": verdict, "cost": COST, "looking range": LOOK_RANGE, "ranges": tables,
                                  "cpu hours": cpu})
    print(verdict)
    for t in tables:
        print(f"range {t['hunting range']}", "holds" if t["holds"] else "does not hold", t["kept runs from 0 and 1"],
              t["lost runs from 0 and 1"], f"room {t['reported']['room when rare']:.2f}",
              f"ratio {t['reported']['r x b over c when rare']:.2f}",
              f"fall {t['reported']['mixed runs in which helpers fall']}",
              f"group {t['reported']['predators, all help / none']:.2f}",
              {k: round(v, 3) for k, v in t["mean fuel"].items()})


if __name__ == "__main__":
    need(len(sys.argv) == 2 and sys.argv[1] in STAGES, f"name one stage: {', '.join(STAGES)}")
    {"fixed": fixed, "evolve": evolve, "judge": judge}[sys.argv[1]]()
