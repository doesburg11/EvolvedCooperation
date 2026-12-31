"""The registered check, stage by stage (PREREG.md). From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_following_check.run_following <stage>

Stages, in this order: fixed, evolve, judge. A stage refuses to start if the code is not the registered code, before the
earlier stages are complete, or if it was started before (one run only, also after an interruption: the marker
<stage>.started is made once and stays). Output goes to data/ here. The registered run is started with run_all.sh,
which runs the tests first.

The world is that of camp_fire_hunting_range, unchanged: this check only chooses its settings. Every arm is run twice,
with following (the trait `move` evolves from 0) and without (`move` stays 0, so nobody moves to a warmer camp).
"""

import hashlib
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu, norm

from ecological_models.camp_fire_hunting_range import world as range_world
from ecological_models.camp_fire_hunting_range.world import simulate
from ecological_models.camp_fire_screen import world as screen_world
from ecological_models.camp_fire_screen.world import G0, OWN, PLACES, RANDOM_CAMP, hamilton

STAGES = ("fixed", "evolve", "judge")
DATA = Path(__file__).parent / "data"
REGISTERED = Path(__file__).with_name("registered_hash.txt")   # the hash of the code as registered (PREREG.md)
RANGES = (3, 1, 0)                             # hunting range in camps: 49 grounds, 9 grounds, the own ground only
REFERENCE, LOCAL = 3, (1, 0)                   # 3 is the screen's world; 1 and 0 are the tested ranges
LOOK_RANGE = 3                                 # how far a predator looks for a warmer camp: as in every earlier run
COST = 1.4 * 1.5 ** (3 / 4)                    # 1.8976 times the warmth a helper gives itself: the level test's cost
WORLDS = {"own": (OWN, OWN), "random fire": (RANDOM_CAMP, OWN), "random birth": (OWN, RANDOM_CAMP)}   # fire, birth
NO = ", no following"
ARMS = (*WORLDS, *(world + NO for world in WORLDS))     # each world with following, then each without
STARTS = (0.0, 1.0)
SEEDS = 20                                     # runs per range, arm and start
STEPS, EVERY = 200_000, 5_000
KEPT, LOST, NEED = 0.25, 0.15, 18              # the screen's bars; 18 of 20 runs is the screen's share of 9 in 10
P_BAR, GAP = 0.01, 0.10                        # a difference in fuel counts if p < 0.01 and it is at least 0.10
RATIO = 1.5                                    # the screen's bar for r x b over c while helping is rare (reported)
KINDS = ("none", "all", "mixed")               # fixed types: nobody helps, everybody helps, 4 of 7 founders help
HELPERS_AT_START = {"none": 0.0, "all": 1.0, "mixed": 4 / 7}
FIXED_TYPES = {"none": (0.0, False, OWN), "all": (0.5, False, OWN),       # fuel, mixed founders, where newborns start
               "mixed": (0.5, True, RANDOM_CAMP)}
FIXED_STEPS, FIXED_EVERY, FIXED_SEEDS, FIXED_NEED = 20_000, 1_000, 10, 9
EVOLVED_BASE, FIXED_BASE = 2_700_000, 2_800_000    # seed blocks of the registered runs (the tests' dry run has its own)
WORKERS = 30
RARE_FIELDS = ("rb", "b", "c", "r", "r_c", "camp_mates", "predators")
ARM_FIELDS = ("fuel", "move", "never", "camp_mates", "r", "r_c", "sorting", "warmth", "below_ceiling", "predators")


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
    return EVOLVED_BASE + 10_000 * RANGES.index(hunt) + 1_000 * ARMS.index(arm) + 100 * int(start_fuel) + s


def seed_of_fixed(hunt, kind, s):
    return FIXED_BASE + 10_000 * RANGES.index(hunt) + 1_000 * KINDS.index(kind) + s


def evolved_jobs():
    return [(h, arm, st, s) for s in range(SEEDS) for h in RANGES for arm in ARMS for st in STARTS]


def fixed_jobs():
    return [(h, kind, s) for s in range(FIXED_SEEDS) for h in RANGES for kind in KINDS]


def moves_of(rows):
    """How many rows have a value (a run that died out stops filling them), and the highest mean of `move` in those
    rows; that is nan only if the run has no row with a value."""
    moves = rows[:, 2][~np.isnan(rows[:, 2])]
    return {"rows": len(moves), "highest move": float(moves.max()) if len(moves) else float("nan")}


def evolved_run(job):
    """One run in which fuel and (unless the arm says no following) following evolve; measures over its second half.
    Died out: the number of predators fell below two at some step of the run, the last one included."""
    hunt, arm, start_fuel, s = job
    began, seed = time.process_time(), seed_of_evolved(hunt, arm, start_fuel, s)
    follow = not arm.endswith(NO)
    rows = simulate(seed, COST * G0, hunt, LOOK_RANGE, PLACES, *WORLDS[arm.removesuffix(NO)], start_fuel, False, True,
                    follow, STEPS, EVERY)
    return {"hunt": hunt, "arm": arm, "start": start_fuel, "s": s, "seed": seed,
            "died out": bool(np.isnan(rows[-1, 0])), "fuel over time": np.round(rows[:, 1], 3).tolist(),
            "move over time": np.round(rows[:, 2], 3).tolist(),
            **moves_of(rows),
            **hamilton(rows[len(rows) // 2:]), "cpu seconds": time.process_time() - began}


def fixed_run(job):
    """One run with fixed types, nobody following, no mutation (the screen's): measures over rows 6 to 20."""
    hunt, kind, s = job
    began, seed = time.process_time(), seed_of_fixed(hunt, kind, s)
    fuel, mixed, birth = FIXED_TYPES[kind]
    rows = simulate(seed, COST * G0, hunt, LOOK_RANGE, PLACES, OWN, birth, fuel, mixed, False, False,
                    FIXED_STEPS, FIXED_EVERY)
    return {"hunt": hunt, "kind": kind, "s": s, "seed": seed, "died out": bool(np.isnan(rows[-1, 0])),
            "helpers at start": HELPERS_AT_START[kind], "helpers at end": 1 - rows[-1, 3],
            **moves_of(rows), **hamilton(rows[5:]), "cpu seconds": time.process_time() - began}


def fixed():
    code, began = start("fixed"), time.strftime("%F %T")
    jobs = fixed_jobs()
    finish("fixed", code, began, {"runs": len(jobs), "cpu hours": spread("fixed", fixed_run, jobs)})


def evolve():
    code, began = start("evolve"), time.strftime("%F %T")
    jobs = evolved_jobs()
    finish("evolve", code, began, {"runs": len(jobs), "cpu hours": spread("evolve", evolved_run, jobs)})


def check_runs(ev, fx):
    """The runs on file must be exactly the registered ones: every run once, with its own seed. A run that did not
    die out must have a value in every row, and an evolving one its fuel. In a run without following (an arm without
    it, and every run with fixed types) nobody may follow: the mean of `move` is 0 in every row that has a value."""
    seen = sorted((r["hunt"], r["arm"], r["start"], r["s"], r["seed"]) for r in ev)
    need(seen == sorted((*job, seed_of_evolved(*job)) for job in evolved_jobs()),
         "the evolving runs on file are not the registered ones")
    seen = sorted((r["hunt"], r["kind"], r["s"], r["seed"]) for r in fx)
    need(seen == sorted((*job, seed_of_fixed(*job)) for job in fixed_jobs()),
         "the runs with fixed types on file are not the registered ones")
    need(all(r["died out"] or r["rows"] == STEPS // EVERY for r in ev)
         and all(r["died out"] or r["rows"] == FIXED_STEPS // FIXED_EVERY for r in fx),
         "a run that did not die out lacks rows")
    need(all(r["died out"] or math.isfinite(r["fuel"]) for r in ev), "a run that did not die out has no fuel")
    still = [r for r in ev if r["arm"].endswith(NO)] + list(fx)
    need(all(r["highest move"] == 0 if r["rows"] else math.isnan(r["highest move"]) for r in still),
         "predators follow in a run without following")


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


def fuels(runs):
    """The fuel of the runs that did not die out (the verdict stage has checked that each of those has a value)."""
    return [r["fuel"] for r in runs if not r["died out"] and math.isfinite(r["fuel"])]


def checks_of(runs, suffix):
    """The screen's four checks on the three arms with following (suffix "") or without (suffix NO)."""
    kept = [sum(not r["died out"] and r["fuel"] >= KEPT for r in runs["own" + suffix, st]) for st in STARTS]
    lost = {arm: [sum(not r["died out"] and r["fuel"] <= LOST for r in runs[arm + suffix, st]) for st in STARTS]
            for arm in ("random fire", "random birth")}
    checks = {"1 arises": kept[0] >= NEED, "2 kept": kept[1] >= NEED,
              "3 lost, random fire": min(lost["random fire"]) >= NEED,
              "4 lost, random birth": min(lost["random birth"]) >= NEED}
    return {"holds": all(checks.values()), "checks": checks,
            "own arm keeps helping": checks["1 arises"] and checks["2 kept"],
            "kept runs from 0 and 1": kept, "lost runs from 0 and 1": lost}


def lower(following, without):
    """Is fuel lower with following than without? One-sided Mann-Whitney test (normal approximation with correction
    for ties and continuity) on the runs that did not die out. Shown: p below P_BAR and the means at least GAP apart.
    With fewer than NEED runs on a side the comparison is not made and counts as not shown."""
    a, b = fuels(following), fuels(without)
    out = {"runs": [len(a), len(b)], "mean with following": mean_of(a), "mean without": mean_of(b),
           "drop": float("nan"), "p": float("nan"), "shown": False}
    if min(len(a), len(b)) < NEED:
        return out
    out["drop"] = out["mean without"] - out["mean with following"]
    out["p"] = float(mannwhitneyu(a, b, alternative="less", method="asymptotic").pvalue)
    out["shown"] = bool(out["p"] < P_BAR and out["drop"] >= GAP)
    return out


def more_than(local, reference):
    """Does following lower fuel more at a local range than at the reference range? `local` and `reference` are each
    (runs with following, runs without), both starts together. The extra drop is the drop in mean fuel at the local
    range less that at the reference range; its standard error adds the four variances of a mean (normal
    approximation, one-sided). Shown: p below P_BAR and an extra drop of at least GAP. With fewer than 2 NEED runs
    in a cell, or a standard error of at most 1e-12 (no spread between runs), there is no p: not shown."""
    cells = [fuels(runs) for runs in (*local, *reference)]
    out = {"runs": [len(c) for c in cells], "extra drop": float("nan"), "standard error": float("nan"),
           "p": float("nan"), "shown": False}
    if min(len(c) for c in cells) < 2 * NEED:
        return out
    m = [float(np.mean(c)) for c in cells]
    out["extra drop"] = (m[1] - m[0]) - (m[3] - m[2])
    out["standard error"] = math.sqrt(sum(float(np.var(c, ddof=1)) / len(c) for c in cells))
    if out["standard error"] > 1e-12:
        out["p"] = float(norm.sf(out["extra drop"] / out["standard error"]))
    out["shown"] = bool(out["p"] < P_BAR and out["extra drop"] >= GAP)
    return out


def both_starts(runs, arm):
    return [r for st in STARTS for r in runs[arm, st]]


def arms_of(ev):
    return {(arm, st): [r for r in ev if (r["arm"], r["start"]) == (arm, st)] for arm in ARMS for st in STARTS}


def table_of(hunt, ev, fx):
    """The checks with and without following, the comparison of the two own arms, and the reported measures at one
    hunting range, from that range's evolved and fixed runs."""
    runs = arms_of(ev)
    types = {kind: [r for r in fx if r["kind"] == kind] for kind in KINDS}
    need(all(len(runs[key]) == SEEDS for key in runs) and all(len(types[kind]) == FIXED_SEEDS for kind in KINDS),
         f"runs are missing at hunting range {hunt}")
    lowered = {f"from {int(st)}": lower(runs["own", st], runs["own" + NO, st]) for st in STARTS}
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
    evolved = {arm: {k: mean_of([r[k] for r in both_starts(runs, arm)]) for k in ARM_FIELDS} for arm in ARMS}
    for measures in evolved.values():
        measures["room"] = room(measures["camp_mates"], measures["r"], measures["r_c"])
    return {"hunting range": hunt, "with following": checks_of(runs, ""), "without following": checks_of(runs, NO),
            "fuel lower with following": lowered, "following lowers fuel": all(v["shown"] for v in lowered.values()),
            "died out": {f"{arm}, from {int(st)}": sum(r["died out"] for r in runs[arm, st]) for arm, st in runs},
            "reported": reported, "evolved, both starts": evolved,
            "mean fuel": {f"{arm}, from {int(st)}": mean_of([r["fuel"] for r in runs[arm, st]]) for arm, st in runs}}


def verdict_of(tables):
    """PASSED: at both local ranges the four checks hold without following and fuel is lower with following, from each
    start. No verdict if, with following, the checks do not hold at the reference range."""
    by_range = {t["hunting range"]: t for t in tables}
    if not by_range[REFERENCE]["with following"]["holds"]:
        return "INVALID: with following the checks do not hold at the reference range"
    shown = all(by_range[h]["without following"]["holds"] and by_range[h]["following lowers fuel"] for h in LOCAL)
    return "PASSED" if shown else "NOT PASSED"


def judge():
    code, began = start("judge"), time.strftime("%F %T")
    ev, fx = rows_of("evolve"), rows_of("fixed")
    check_runs(ev, fx)
    per_range = {h: ([r for r in ev if r["hunt"] == h], [r for r in fx if r["hunt"] == h]) for h in RANGES}
    tables = [table_of(h, *per_range[h]) for h in RANGES]
    verdict = verdict_of(tables)
    own = {h: tuple(both_starts(arms_of(per_range[h][0]), arm) for arm in ("own", "own" + NO)) for h in RANGES}
    more = {f"range {h} against range {REFERENCE}": more_than(own[h], own[REFERENCE]) for h in LOCAL}
    cpu = summary("fixed")["cpu hours"] + summary("evolve")["cpu hours"]
    finish("judge", code, began, {"verdict": verdict, "cost": COST, "looking range": LOOK_RANGE, "ranges": tables,
                                  "following lowers fuel more than at the reference range": more, "cpu hours": cpu})
    print(verdict)
    for t in tables:
        print(f"range {t['hunting range']}",
              "with following:", "holds" if t["with following"]["holds"] else "does not hold",
              t["with following"]["kept runs from 0 and 1"], t["with following"]["lost runs from 0 and 1"],
              "| without:", "holds" if t["without following"]["holds"] else "does not hold",
              t["without following"]["kept runs from 0 and 1"], t["without following"]["lost runs from 0 and 1"],
              "| lower with following:", {k: (round(v["drop"], 3), f"{v['p']:.2g}", v["shown"])
                                          for k, v in t["fuel lower with following"].items()},
              f"| room {t['reported']['room when rare']:.2f}", f"dilemma {t['reported']['dilemma']}")
    for name, m in more.items():
        print(name, f"extra drop {m['extra drop']:.3f}", f"se {m['standard error']:.3f}", f"p {m['p']:.2g}",
              "shown" if m["shown"] else "not shown")


if __name__ == "__main__":
    need(len(sys.argv) == 2 and sys.argv[1] in STAGES, f"name one stage: {', '.join(STAGES)}")
    {"fixed": fixed, "evolve": evolve, "judge": judge}[sys.argv[1]]()
