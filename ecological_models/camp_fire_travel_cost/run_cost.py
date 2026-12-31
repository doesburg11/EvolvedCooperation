"""The registered test, stage by stage (PREREG.md). From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_travel_cost.run_cost <stage>

Stages, in this order: evolve, judge. A stage refuses to start if the code is not the registered code, before the
earlier stage is complete, or if it was started before (one run only, also after an interruption: the marker
<stage>.started is made once and stays). Output goes to data/ here. The registered run is started with run_all.sh,
which runs the tests first.

Everything is run with hunting on the camp's own ground only. The three worlds (own, random fire, random birth) are
run with no moves, with free moves to warmer camps (the screen's following) and with moves that cost the upkeep of 1,
2, 4, 8 or 16 steps. The own world is also run with choosy followers, whose bar for the warmth gained evolves, with
free moves and at the five prices.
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

from ecological_models.camp_fire_screen import world as screen_world
from ecological_models.camp_fire_screen.world import G0, OWN, PLACES, RANDOM_CAMP, UPKEEP, hamilton
from ecological_models.camp_fire_travel_cost import world as cost_world
from ecological_models.camp_fire_travel_cost.world import COLUMNS, EXTRA, simulate

STAGES = ("evolve", "judge")
DATA = Path(__file__).parent / "data"
REGISTERED = Path(__file__).with_name("registered_hash.txt")   # the hash of the code as registered (PREREG.md)
HUNT = 0                                       # every run: a predator hunts on its own camp's ground only
LOOK_RANGE = 3                                 # how far a predator looks for a camp: as in every earlier run
FUEL_COST = 1.4 * 1.5 ** (3 / 4)               # 1.8976 times the warmth a helper gives itself: the level test's cost
STEPS_PAID = (1, 2, 4, 8, 16)                  # a move costs the upkeep of this many steps
LABELS = tuple(str(n) for n in STEPS_PAID)
PRICES = {label: n * UPKEEP for label, n in zip(LABELS, STEPS_PAID)}        # in energy: 0.15 to 2.4
WORLDS = {"own": (OWN, OWN), "random fire": (RANDOM_CAMP, OWN), "random birth": (OWN, RANDOM_CAMP)}   # fire, birth
NONE, FREE, PAID, CHOOSY = "no moves", "free moves", "moves cost ", "choosy, "
MOVING = (FREE, *(PAID + label for label in LABELS))           # the kinds of moving to warmer camps
ARMS = (*(f"{world}, {NONE}" for world in WORLDS), *(f"{world}, {kind}" for kind in MOVING for world in WORLDS),
        *(f"own, {CHOOSY}{kind}" for kind in MOVING))
STARTS = (0.0, 1.0)
SEEDS = 20                                     # runs per arm and start
STEPS, EVERY = 200_000, 5_000
KEPT, LOST, NEED = 0.25, 0.15, 18              # the screen's bars; 18 of 20 runs is the screen's share of 9 in 10
P_BAR, GAP = 0.01, 0.10                        # a difference counts if p < 0.01 and it is at least 0.10
BASE = 5_700_000                               # seed block of the registered runs (the tests' dry run has its own)
WORKERS = 30
ARM_FIELDS = ("fuel", "move", "never", "camp_mates", "r", "r_c", "sorting", "warmth", "below_ceiling", "predators",
              "births", *EXTRA)
NEEDED = ("predators", "fuel", "move", "moves", "turned_away", "warmer", "open_warmer", "closed", "largest",
          "born_away", "poor", "pick")
SERIES = ("moves over time", "fuel over time", "move over time", "pick over time")
ROUNDING = 0.000501                            # three decimals move a value by at most 0.0005
TEST_T = "T: at some price helping arises and stays while predators still move"


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def arm_of(world, kind):
    return f"{world}, {kind}"


def settings_of(arm):
    """fire, birth, the price of a move in energy, whether followers are choosy, whether predators can follow."""
    world, kind = arm.split(", ", 1)
    choosy = kind.startswith(CHOOSY)
    kind = kind[len(CHOOSY):] if choosy else kind
    price = PRICES[kind[len(PAID):]] if kind.startswith(PAID) else 0.0
    return (*WORLDS[world], price, choosy, kind != NONE)


def experiment_hash():
    """One hash over what decides the result: both worlds, this file and the launcher."""
    files = (screen_world.__file__, cost_world.__file__, __file__, Path(__file__).with_name("run_all.sh"))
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
    """The runs of a stage as written; a measure without a value comes back as nan (also inside a list)."""
    def back(v):
        return float("nan") if v is None else [back(x) for x in v] if isinstance(v, list) else v
    with (DATA / f"{stage}.jsonl").open() as file:
        return [{k: back(v) for k, v in json.loads(line).items()} for line in file]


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
    # compile before the workers start
    simulate(0, G0, HUNT, 3, PLACES, PLACES, 0.3, True, 0.0, OWN, OWN, 0.0, False, True, True, 1000, 1000)
    cpu = 0.0
    with Pool(WORKERS) as pool, (DATA / f"{stage}.jsonl").open("x") as file:
        for row in pool.imap_unordered(work, jobs):
            cpu += row["cpu seconds"]
            file.write(json.dumps(strict(row), allow_nan=False) + "\n")
            file.flush()
    return cpu / 3600


def seed_of(arm, start_fuel, s):
    return BASE + 1_000 * ARMS.index(arm) + 100 * int(start_fuel) + s


def jobs_of():
    return [(arm, st, s) for s in range(SEEDS) for arm in ARMS for st in STARTS]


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
    """One run in which fuel evolves, and following (and the bar for the gain) where the arm has it; measures over
    its second half. Died out: the number of predators fell below two at some step of the run, the last one included;
    the world then stops filling rows. Rows: the rows from the first on that have a value in every NEEDED column.
    Moves over time: moves to another camp per predator-step in each row, as counted (not rounded). Turned away and
    could not pay: of the looks that found a camp warm enough for the looker (turned away, too poor or moved), the
    share that found it full and the share by a predator that could not pay."""
    arm, start_fuel, s = job
    began, seed = time.process_time(), seed_of(arm, start_fuel, s)
    fire, birth, price, choosy, follow = settings_of(arm)
    rows = simulate(seed, FUEL_COST * G0, HUNT, LOOK_RANGE, PLACES, PLACES, price, choosy, 0.0, fire, birth,
                    start_fuel, False, True, follow, STEPS, EVERY)
    filled, after = filled_rows(rows)
    late = rows[len(rows) // 2:]
    extra = {name: mean_of(late[:, COLUMNS.index(name)].tolist()) for name in EXTRA}
    found = extra["turned_away"] + extra["poor"] + extra["moves"]  # looks that found a camp warm enough for the looker
    return {"arm": arm, "start": start_fuel, "s": s, "seed": seed,
            "died out": filled < len(rows), "rows": filled, "values after the last row": after,
            "fuel over time": np.round(rows[:, 1], 3).tolist(), "move over time": np.round(rows[:, 2], 3).tolist(),
            "pick over time": np.round(rows[:, COLUMNS.index("pick")], 3).tolist(),
            "moves over time": rows[:, COLUMNS.index("moves")].tolist(),
            "highest move": highest(rows[:, 2]), "most moves": highest(rows[:, COLUMNS.index("moves")]),
            "highest pick": highest(rows[:, COLUMNS.index("pick")]),
            "most turned away": highest(rows[:, COLUMNS.index("turned_away")]),
            "most too poor": highest(rows[:, COLUMNS.index("poor")]),
            "largest camp ever": highest(rows[:, COLUMNS.index("largest")]),
            **hamilton(late), **extra, "turned away": over(extra["turned_away"], found),
            "could not pay": over(extra["poor"], found), "cpu seconds": time.process_time() - began}


def evolve():
    code, began = start("evolve"), time.strftime("%F %T")
    jobs = jobs_of()
    finish("evolve", code, began, {"runs": len(jobs), "cpu hours": spread("evolve", one_run, jobs)})


def agrees(value, expected, margin):
    """Both without a value, or both with one and no further apart than the margin."""
    if math.isfinite(value) and math.isfinite(expected):
        return abs(value - expected) <= margin
    return math.isnan(value) and math.isnan(expected)


def series_agree(r):
    """Does a run's summary agree with its rows over time? The four series have one entry per row of the run's
    length, with values in exactly the rows counted; the most moves, the highest `move`, the highest `pick` and the
    means over the second half of fuel, `move`, `pick` and the moves are those of the series (fuel, `move` and `pick`
    over time are written rounded to three decimals, which moves a value by at most 0.0005)."""
    total = STEPS // EVERY
    series = [np.array(r[key], dtype=float) for key in SERIES]
    if not 0 <= r["rows"] <= total or any(len(x) != total for x in series):
        return False
    if any(np.isnan(x[:r["rows"]]).any() or not np.isnan(x[r["rows"]:]).all() for x in series):
        return False
    moves, fuel, move, pick = series
    late = {key: mean_of(x[total // 2:].tolist()) for key, x in zip(("moves", "fuel", "move", "pick"), series)}
    return (agrees(r["most moves"], highest(moves), 1e-12) and agrees(r["highest move"], highest(move), ROUNDING)
            and agrees(r["highest pick"], highest(pick), ROUNDING) and agrees(r["moves"], late["moves"], 1e-12)
            and all(agrees(r[key], late[key], ROUNDING) for key in ("fuel", "move", "pick")))


def check_runs(ev):
    """The runs on file must be exactly the registered ones: every run once, with its own seed. A run died out if
    and only if it lacks rows, and no run has values after its last row. A run's summary must agree with its rows
    over time (series_agree). A run that did not die out must have its fuel. With no moves the trait for following
    must be 0 throughout and nobody may move, be turned away or be too poor; where a move is free nobody may be too
    poor; where followers are not choosy the bar for the gain must be 0 throughout. No camp may have had more than
    14 members at any moment."""
    seen = sorted((r["arm"], r["start"], r["s"], r["seed"]) for r in ev)
    need(seen == sorted((*job, seed_of(*job)) for job in jobs_of()), "the runs on file are not the registered ones")
    need(all(r["died out"] == (r["rows"] < STEPS // EVERY) for r in ev), "rows and dying out do not agree in a run")
    need(all(r["values after the last row"] == 0 for r in ev), "a run has values after a row without them")
    need(all(series_agree(r) for r in ev), "a run's summary does not agree with its rows over time")
    need(all(r["died out"] or math.isfinite(r["fuel"]) for r in ev), "a run that did not die out has no fuel")
    for r in ev:
        _, _, price, choosy, follow = settings_of(r["arm"])
        idle = ((() if follow else ("highest move", "most moves", "most turned away"))
                + (("most too poor",) if price == 0 else ()) + (() if choosy else ("highest pick",)))
        flat = (() if follow else ("move over time", "moves over time")) + (() if choosy else ("pick over time",))
        need((all(r[k] == 0 for k in idle) if r["rows"] else all(math.isnan(r[k]) for k in idle))
             and all(v == 0 for k in flat for v in r[k][:r["rows"]]),
             "a run has following, moves, a bar or a price that its arm does not allow")
        need(not r["rows"] or r["largest camp ever"] <= PLACES, "a camp grew beyond its places")


def values_of(runs, key):
    """The values of the runs that did not die out and have one."""
    return [r[key] for r in runs if not r["died out"] and math.isfinite(r[key])]


def count_of(runs, arm, key, test):
    """Per start, the runs of an arm that did not die out and whose `key` passes the test."""
    return [sum(not r["died out"] and test(r[key]) for r in runs[arm, st]) for st in STARTS]


def kept_of(runs, arm):
    """Per start, the runs with fuel of at least KEPT."""
    return count_of(runs, arm, "fuel", lambda v: v >= KEPT)


def lost_of(runs, arm):
    """Per start, the runs with fuel of at most LOST."""
    return count_of(runs, arm, "fuel", lambda v: v <= LOST)


def checks_of(runs, kind):
    """The screen's four checks on the three arms with one kind of moving."""
    own, fire, birth = (arm_of(world, kind) for world in WORLDS)
    kept = kept_of(runs, own)
    lost = {"random fire": lost_of(runs, fire), "random birth": lost_of(runs, birth)}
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


def from_each_start(runs, low, high):
    """`lower` on fuel from each start, between two arms, and whether both starts show it."""
    out = {f"from {int(st)}": lower(runs[low, st], runs[high, st]) for st in STARTS}
    return {**out, "shown": all(v["shown"] for v in out.values())}


def moving_of(runs, arm):
    """How often predators moved in an arm, per predator-step. Second half, per start (what the tests use): the mean,
    over that start's runs that did not die out, of the run's moves over its second half, the rows its fuel is taken
    from. Reported as well, over every row that has a value (the first half and runs that died out included): the
    mean per start and over both starts, and the peak (per start and row the mean over that start's runs; the highest
    of those)."""
    table = {st: np.array([r["moves over time"] for r in runs[arm, st]], dtype=float) for st in STARTS}
    everything = np.concatenate([t.ravel() for t in table.values()])
    per_row = np.concatenate([[mean_of(column.tolist()) for column in t.T] for t in table.values()])
    return {"second half, from 0 and 1": [mean_of(values_of(runs[arm, st], "moves")) for st in STARTS],
            "mean": mean_of(everything.tolist()), "peak": highest(per_row),
            "from 0 and 1": [mean_of(table[st].ravel().tolist()) for st in STARTS]}


def rows_share(runs, arm, test):
    """Of the rows of the second half, over the runs of an arm that did not die out, the share whose fuel passes
    (the fuel over time as written, rounded to three decimals)."""
    rows = [v for r in both_starts(runs, arm) if not r["died out"] for v in r["fuel over time"][STEPS // EVERY // 2:]]
    return over(float(sum(test(v) for v in rows)), float(len(rows)))


def at_price(runs, arm, moving, free_rate):
    """An own-world arm in which a move has a price, against free moves (the screen's followers): does helping arise
    and stay (checks 1 and 2), is its fuel higher than with free moves, and do predators still move: from each
    start, over the second half, some moves made and at least as many as with free moves from that start?"""
    kept = kept_of(runs, arm)
    rate = moving[arm]["second half, from 0 and 1"]
    parts = {"helping arises and stays": min(kept) >= NEED,
             "fuel higher than with free moves": from_each_start(runs, arm_of("own", FREE), arm)["shown"],
             "predators still move": all(math.isfinite(a) and math.isfinite(b) and a > 0 and a >= b
                                         for a, b in zip(rate, free_rate))}
    back = parts["helping arises and stays"] and parts["fuel higher than with free moves"]
    return {**parts, "helping is back": back, "holds": back and parts["predators still move"],
            "kept runs from 0 and 1": kept, "moves made from 0 and 1": rate,
            "moves made as a share of the free rate": [over(a, b) for a, b in zip(rate, free_rate)]}


def first_where(prices, key):
    """The lowest price at which `key` is so; None if at none."""
    return next((label for label in LABELS if prices[label][key]), None)


def table_of(ev):
    """Everything the verdict and the report need, from the runs."""
    runs = arms_of(ev)
    need(all(len(runs[key]) == SEEDS for key in runs), "runs are missing")
    own = [arm for arm in ARMS if arm.startswith("own, ")]
    moving = {arm: moving_of(runs, arm) for arm in own}
    free_rate = moving[arm_of("own", FREE)]["second half, from 0 and 1"]
    prices = {label: at_price(runs, arm_of("own", PAID + label), moving, free_rate) for label in LABELS}
    choosy = {label: at_price(runs, arm_of("own", CHOOSY + PAID + label), moving, free_rate) for label in LABELS}
    measures = {arm: {k: mean_of(values_of(both_starts(runs, arm), k))     # of the runs that did not die out
                      for k in ARM_FIELDS + ("turned away", "could not pay")} for arm in ARMS}
    for arm in own:
        measures[arm]["rows of the second half with fuel at most 0.15"] = rows_share(runs, arm, lambda v: v <= LOST)
        measures[arm]["rows of the second half with fuel at least 0.25"] = rows_share(runs, arm, lambda v: v >= KEPT)
    return {"checks": {kind: checks_of(runs, kind) for kind in (NONE, *MOVING)},
            "kept runs from 0 and 1": {arm: kept_of(runs, arm) for arm in own},
            "lost runs from 0 and 1": {arm: lost_of(runs, arm) for arm in own},
            "following kept, runs from 0 and 1": {arm: count_of(runs, arm, "move", lambda v: v >= KEPT) for arm in own},
            "moving": moving,
            "fuel lower with free moves than with no moves":
                from_each_start(runs, arm_of("own", FREE), arm_of("own", NONE)),
            "at each price": prices, "at each price, choosy followers": choosy,
            "price that brings helping back": first_where(prices, "helping is back"),
            "fuel lower than with no moves": {arm: from_each_start(runs, arm, arm_of("own", NONE))
                                              for arm in own if arm != arm_of("own", NONE)},
            "died out": {f"{arm}, from {int(st)}": sum(r["died out"] for r in runs[arm, st]) for arm, st in runs},
            "measures, both starts": measures,
            "mean fuel": {f"{arm}, from {int(st)}": mean_of(values_of(runs[arm, st], "fuel")) for arm, st in runs}}


def tests_of(table):
    """The registered tests, from the table."""
    free = arm_of("own", FREE)
    reference = {"without moves helping arises and stays": table["checks"][NONE]["own arm keeps helping"],
                 "with free moves helping is lost": min(table["lost runs from 0 and 1"][free]) >= NEED,
                 "fuel lower with free moves than with no moves":
                     table["fuel lower with free moves than with no moves"]["shown"]}
    prices = table["at each price"]
    return {"reference": {**reference, "holds": all(reference.values())},
            TEST_T: {"holds": any(prices[label]["holds"] for label in LABELS),
                     "prices at which it holds": [label for label in LABELS if prices[label]["holds"]]}}


def verdict_of(tests):
    """PASSED: the reference and test T hold. No verdict if the reference fails."""
    if not tests["reference"]["holds"]:
        return "INVALID: the reference does not hold"
    return "PASSED" if tests[TEST_T]["holds"] else "NOT PASSED"


def seconds_of(table):
    """The registered tests outside the verdict. One that cannot be made has the outcome None: the tests at "the
    price that brings helping back" if no price does, and the tests with choosy followers if helping is not lost
    with choosy followers and free moves (the price is then not what is tested)."""
    back = table["price that brings helping back"]
    choosy, free = table["at each price, choosy followers"], arm_of("own", CHOOSY + FREE)
    readable = min(table["lost runs from 0 and 1"][free]) >= NEED
    followed = table["following kept, runs from 0 and 1"]
    return {"1 a price brings helping back, whatever moving is left": {"price": back, "holds": back is not None},
            "2 choosy followers": {
                "with free moves helping is lost": readable,
                "helping is back at the price that brings it back with the screen's followers":
                    choosy[back]["helping is back"] if readable and back else None,
                "lowest price that brings helping back": first_where(choosy, "helping is back") if readable else None,
                "at some price helping arises and stays while predators still move":
                    any(choosy[label]["holds"] for label in LABELS) if readable else None},
            "3 following is kept at the price that brings helping back":
                {"price": back, "holds": min(followed[arm_of("own", PAID + back)]) >= NEED if back else None}}


def judge():
    code, began = start("judge"), time.strftime("%F %T")
    ev = rows_of("evolve")
    check_runs(ev)
    table = table_of(ev)
    tests = tests_of(table)
    verdict = verdict_of(tests)
    seconds = seconds_of(table)
    finish("judge", code, began, {"verdict": verdict, "tests": tests, "tests outside the verdict": seconds,
                                  "fuel cost": FUEL_COST, "prices": PRICES, "hunting range": HUNT,
                                  "looking range": LOOK_RANGE, "table": table,
                                  "cpu hours": summary("evolve")["cpu hours"]})
    print(verdict)
    print(json.dumps(strict(tests), indent=1))
    print(json.dumps(strict(seconds), indent=1))
    for arm, moving in table["moving"].items():
        m = table["measures, both starts"][arm]
        print(f"{arm}: kept", table["kept runs from 0 and 1"][arm], "lost", table["lost runs from 0 and 1"][arm],
              f"fuel {m['fuel']:.3f}", f"move {m['move']:.3f}", f"pick {m['pick']:.3f}",
              "moves per 1000, second half", [round(1000 * v, 3) for v in moving["second half, from 0 and 1"]],
              f"whole run {1000 * moving['mean']:.3f} peak {1000 * moving['peak']:.3f}",
              f"too poor {1000 * m['poor']:.3f}", f"gain {m['gain']:.3f}", f"r {m['r']:.3f}",
              f"predators {m['predators']:.0f}")
    for kind, c in table["checks"].items():
        print(f"{kind}: four checks", "hold" if c["holds"] else "do not hold", c["kept runs from 0 and 1"],
              c["lost runs from 0 and 1"])


if __name__ == "__main__":
    need(len(sys.argv) == 2 and sys.argv[1] in STAGES, f"name one stage: {', '.join(STAGES)}")
    {"evolve": evolve, "judge": judge}[sys.argv[1]]()
