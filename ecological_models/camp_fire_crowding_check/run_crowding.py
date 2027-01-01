"""The registered check, stage by stage (PREREG.md). From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_crowding_check.run_crowding <stage>

Stages, in this order: evolve, judge. A stage refuses to start if the code is not the registered code, before the
earlier stage is complete, or if it was started before (one run only, also after an interruption: the marker
<stage>.started is made once and stays). Output goes to data/ here. The registered run is started with run_all.sh,
which runs the tests first.

No rule of the world is new here. Seven settings that were run before are run again, and the world counts, for every
predator in every step, what goes together with its own fuel: the food its hunt brings, the warmth it gets, the
members of its camp and who moved in and out (world.py). The verdict reads three arms with hunting on the camp's own
ground: no moves, moves to warmer camps, and moves to camps drawn at random.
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

from ecological_models.camp_fire_crowding_check import world as crowding_world
from ecological_models.camp_fire_crowding_check.world import CAMP_SUMS, CLASSES, STATES, SUMS, simulate
from ecological_models.camp_fire_random_moves import world as moves_world
from ecological_models.camp_fire_random_moves.world import COLUMNS, EXTRA
from ecological_models.camp_fire_screen import world as screen_world
from ecological_models.camp_fire_screen.world import CAMPS, G0, OWN, PLACES, UPKEEP, hamilton

STAGES = ("evolve", "judge")
DATA = Path(__file__).parent / "data"
REGISTERED = Path(__file__).with_name("registered_hash.txt")   # the hash of the code as registered (PREREG.md)
LOOK_RANGE = 3                                 # how far a predator looks or draws a camp: as in every earlier run
COST = 1.4 * 1.5 ** (3 / 4)                    # 1.8976 times the warmth a helper gives itself: the level test's cost
PRICE = COST * G0                              # the same in energy per step, for a fuel trait of 1
CHANCE = 0.0012                                # of a try to move to a random camp: the rate tested in random_moves
STILL, WARM, WANDER = "own ground, no moves", "own ground, to warmer camps", "own ground, random moves"
MIXED, LIMIT = "own ground, leaves for warmth, lands at random", "own ground, to warmer camps, limit 7"
NEAR, FAR = "9 grounds, to warmer camps", "49 grounds, to warmer camps"
ARMS = {                                       # hunt, join, chance of a random move, lands at random, can follow
    STILL: (0, PLACES, 0.0, False, False), WARM: (0, PLACES, 0.0, False, True),
    WANDER: (0, PLACES, CHANCE, False, False), MIXED: (0, PLACES, 0.0, True, True),
    LIMIT: (0, 7, 0.0, False, True), NEAR: (1, PLACES, 0.0, False, True), FAR: (3, PLACES, 0.0, False, True)}
STARTS = (0.0, 1.0)
SEEDS = 20                                     # runs per arm and start
STEPS, EVERY = 200_000, 5_000
KEPT, LOST, NEED = 0.25, 0.15, 18              # the screen's bars; 18 of 20 runs is the screen's share of 9 in 10
P_BAR, GAP = 0.01, 0.10                        # a difference in fuel counts if p < 0.01 and it is at least 0.10
MIN_STEPS, MIN_SPREAD = 1_000_000, 1e-6        # a slope needs this many predator-steps and this variance of fuel
#                                                (the variance within a step, averaged over the predator-steps)
BASE = 6_700_000                               # seed block of the registered runs (the tests' dry run has its own)
WORKERS = 30
ARM_FIELDS = ("fuel", "move", "never", "camp_mates", "r", "r_c", "sorting", "warmth", "below_ceiling", "predators",
              "births", *EXTRA)
NEEDED = ("predators", "fuel", "move", "moves", "turned_away", "warmer", "open_warmer", "closed", "largest",
          "born_away")
ROUNDING = 0.000501                            # three decimals move a value by at most 0.0005
SLOPES = {"food": "hunt", "food as caught": "food", "warmth": "saved", "members": "members", "births": "births",
          "deaths": "deaths", "arrivals": "arrivals"}          # the name of a slope: the measure of world.py it is of
SAME = ("steps", "fuel", "food", "hunt", "saved", "members", "births", "deaths")    # in both tallies
PARTS = ("more predators moved into its camp, net of those that moved out", "its camp holds more members",
         "its hunt brings less", "the food lost is at least the warmth received")
TEST_C = "C: with moves to warmer camps food falls with own fuel by at least what warmth rises, and not without"


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def settings_of(arm):
    """hunt, join, the chance of a random move, whether a warm move lands at random, whether predators can follow."""
    return ARMS[arm]


def experiment_hash():
    """One hash over what decides the result: the three worlds, this file and the launcher."""
    files = (screen_world.__file__, moves_world.__file__, crowding_world.__file__, __file__,
             Path(__file__).with_name("run_all.sh"))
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
    """The runs of a stage as written; a measure without a value comes back as nan (also inside a list or a dict)."""
    def back(v):
        if isinstance(v, dict):
            return {k: back(x) for k, x in v.items()}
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
    simulate(0, G0, 0, 3, PLACES, PLACES, 0.001, True, OWN, OWN, 0.0, False, True, True, 1000, 1000)
    cpu = 0.0
    with Pool(WORKERS) as pool, (DATA / f"{stage}.jsonl").open("x") as file:
        for row in pool.imap_unordered(work, jobs):
            cpu += row["cpu seconds"]
            file.write(json.dumps(strict(row), allow_nan=False) + "\n")
            file.flush()
    return cpu / 3600


def seed_of(arm, start_fuel, s):
    return BASE + 1_000 * list(ARMS).index(arm) + 100 * int(start_fuel) + s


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
    """One run in which fuel evolves, and following where the arm has it; measures over its second half, and the two
    tallies over all of it.
    Died out: the number of predators fell below two at some step of the run, the last one included; the world then
    stops filling rows. Rows: the rows from the first on that have a value in every NEEDED column.
    Sums: per state the sums of SUMS; camp sums: per state and class of camp the sums of CAMP_SUMS."""
    arm, start_fuel, s = job
    began, seed = time.process_time(), seed_of(arm, start_fuel, s)
    hunt, join, chance, shuffle, follow = settings_of(arm)
    rows, sums, camp_sums = simulate(seed, PRICE, hunt, LOOK_RANGE, PLACES, join, chance, shuffle, OWN, OWN, start_fuel,
                                     False, True, follow, STEPS, EVERY)
    filled, after = filled_rows(rows)
    late = rows[len(rows) // 2:]
    extra = {name: mean_of(late[:, COLUMNS.index(name)].tolist()) for name in EXTRA}
    return {"arm": arm, "start": start_fuel, "s": s, "seed": seed,
            "died out": filled < len(rows), "rows": filled, "values after the last row": after,
            "fuel over time": np.round(rows[:, 1], 3).tolist(), "move over time": np.round(rows[:, 2], 3).tolist(),
            "moves over time": rows[:, COLUMNS.index("moves")].tolist(),
            "highest move": highest(rows[:, 2]), "most moves": highest(rows[:, COLUMNS.index("moves")]),
            "most turned away": highest(rows[:, COLUMNS.index("turned_away")]),
            "largest camp ever": highest(rows[:, COLUMNS.index("largest")]),
            **hamilton(late), **extra,
            "sums": {state: sums[i].tolist() for i, state in enumerate(STATES)},
            "camp sums": {state: {kind: camp_sums[i, j].tolist() for j, kind in enumerate(CLASSES)}
                          for i, state in enumerate(STATES)},
            "cpu seconds": time.process_time() - began}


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
    """Does a run's summary agree with its rows over time? The three series have one entry per row of the run's
    length, with values in exactly the rows counted; the most moves, the highest `move` and the fuel (the mean over
    the second half) are those of the series (fuel and `move` over time are written rounded to three decimals, which
    moves a value by at most 0.0005)."""
    total = STEPS // EVERY
    series = [np.array(r[key], dtype=float) for key in ("moves over time", "fuel over time", "move over time")]
    if not 0 <= r["rows"] <= total or any(len(x) != total for x in series):
        return False
    if any(np.isnan(x[:r["rows"]]).any() or not np.isnan(x[r["rows"]:]).all() for x in series):
        return False
    moves, fuel, move = series
    return (agrees(r["most moves"], highest(moves), 1e-12) and agrees(r["highest move"], highest(move), ROUNDING)
            and agrees(r["fuel"], mean_of(fuel[total // 2:].tolist()), ROUNDING))


def close(a, b):
    """Two sums of the same numbers, added up in another order."""
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))


def tallies_agree(r):
    """Do the two tallies of a run agree with each other and with the run? Every sum has a value; in every state the
    sums that both tallies hold are the same, and the moves are those that left and those that came; a camp is counted
    once per step, so a run that did not die out has CAMPS x STEPS of them, and no run has more; there are
    predator-steps; and the members of the camps, counted per camp and per step, are the predators that took a turn
    (every predator at the start of a step takes its turn in that step)."""
    if set(r["sums"]) != set(STATES) or any(set(r["camp sums"].get(state, ())) != set(CLASSES) for state in STATES):
        return False
    camps, steps, members = 0.0, 0.0, 0.0
    for state in STATES:
        one, two = r["sums"][state], [r["camp sums"][state][kind] for kind in CLASSES]
        if len(one) != len(SUMS) or any(len(x) != len(CAMP_SUMS) for x in two):
            return False
        if not all(math.isfinite(v) for v in one) or not all(math.isfinite(v) for x in two for v in x):
            return False
        one = dict(zip(SUMS, one))
        two = {name: sum(x[CAMP_SUMS.index(name)] for x in two) for name in CAMP_SUMS}
        if not all(close(one[name], two[name]) for name in SAME):
            return False
        if not (one["moves"] == two["left"] == two["came"]) or min(one["steps"], one["moves"]) < 0:
            return False
        if one["spread"] < -1e-6 or one["spread"] > one["fuel2"] + 1e-6:       # a sum of squares about a mean
            return False
        camps, steps, members = camps + two["camps"], steps + one["steps"], members + two["camp_members"]
    whole = CAMPS * STEPS
    return steps > 0 and members == steps and camps <= whole and (r["died out"] or camps == whole)


def check_runs(ev):
    """The runs on file must be exactly the registered ones: every run once, with its own seed. A run died out if
    and only if it lacks rows, and no run has values after its last row. A run's summary must agree with its rows
    over time (series_agree), and its two tallies with each other (tallies_agree). A run that did not die out must
    have its fuel. Where the arm has no following (no moves, random moves) the trait for following must be 0
    throughout, and with no moves nobody may move or be turned away, in the rows and in the tallies. No camp may have
    had more than 14 members at any moment. A run with random moves that has a row must have moves."""
    seen = sorted((r["arm"], r["start"], r["s"], r["seed"]) for r in ev)
    need(seen == sorted((*job, seed_of(*job)) for job in jobs_of()), "the runs on file are not the registered ones")
    need(all(r["died out"] == (r["rows"] < STEPS // EVERY) for r in ev), "rows and dying out do not agree in a run")
    need(all(r["values after the last row"] == 0 for r in ev), "a run has values after a row without them")
    need(all(series_agree(r) for r in ev), "a run's summary does not agree with its rows over time")
    need(all(tallies_agree(r) for r in ev), "a run's tallies do not agree")
    need(all(r["died out"] or math.isfinite(r["fuel"]) for r in ev), "a run that did not die out has no fuel")
    for r in ev:
        follow, still = settings_of(r["arm"])[4], r["arm"] == STILL
        idle = (() if follow else ("highest move",)) + (("most moves", "most turned away") if still else ())
        flat = (() if follow else ("move over time",)) + (("moves over time",) if still else ())
        need((all(r[k] == 0 for k in idle) if r["rows"] else all(math.isnan(r[k]) for k in idle))
             and all(v == 0 for k in flat for v in r[k][:r["rows"]])
             and not (still and any(r["sums"][state][SUMS.index("moves")] for state in STATES)),
             "a run has following or moves that its arm does not allow")
        need(not r["rows"] or r["largest camp ever"] <= PLACES, "a camp grew beyond its places")
    wandering = [r for r in ev if r["arm"] == WANDER and r["rows"]]
    need(all(r["most moves"] > 0 for r in wandering), "a run with random moves has no moves")


def values_of(runs, key):
    """The values of the runs that did not die out and have one."""
    return [r[key] for r in runs if not r["died out"] and math.isfinite(r[key])]


def kept_of(runs, arm):
    """Per start, the runs of an arm that did not die out and have fuel of at least KEPT."""
    return [sum(not r["died out"] and r["fuel"] >= KEPT for r in runs[arm, st]) for st in STARTS]


def lost_of(runs, arm):
    """Per start, the runs of an arm that did not die out and have fuel of at most LOST."""
    return [sum(not r["died out"] and r["fuel"] <= LOST for r in runs[arm, st]) for st in STARTS]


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


def slopes_of(sums):
    """What goes together with a predator's own fuel, from the sums of one state (in the order of SUMS). Each slope
    is the change per unit of fuel trait among predators that take a turn in the same step (world.py): `food` in the
    energy per step that a predator can expect from its hunt, `food as caught` in the energy per step it caught,
    `warmth` in the energy per step that the fire saves it, `members` in the members of its camp, `births` and
    `deaths` per step, `arrivals` in the predators that moved into its camp in the step before less those that moved
    out (itself not counted). `food and warmth` adds the first and the third; `net` is that less the fuel's cost.
    Every slope in energy is also given as a multiple of the fuel's cost (`... / cost`). `spread` is the variance of
    fuel within a step, averaged over the predator-steps. No slope with fewer than MIN_STEPS predator-steps or with
    a spread below MIN_SPREAD."""
    s = dict(zip(SUMS, sums))
    n, nan = s["steps"], float("nan")
    out = {"steps": n, "fuel": over(s["fuel"], n), "spread": over(s["spread"], n), **{name: nan for name in SLOPES},
           "food and warmth": nan, "net": nan}
    if n >= MIN_STEPS and out["spread"] >= MIN_SPREAD:
        out.update({name: s["with_" + measure] / s["spread"] for name, measure in SLOPES.items()})
        out["food and warmth"] = out["food"] + out["warmth"]
        out["net"] = out["food and warmth"] - PRICE
    for name in ("food", "food as caught", "warmth", "food and warmth", "net"):
        out[name + " / cost"] = out[name] / PRICE
    return out


def pattern_of(slopes):
    """The four parts of the crowding pattern for one set of slopes; a slope without a value fails its part."""
    parts = dict(zip(PARTS, (slopes["arrivals"] > 0, slopes["members"] > 0, slopes["food"] < 0,
                             slopes["warmth"] > 0 and slopes["food and warmth"] <= 0)))
    return {**{k: bool(v) for k, v in parts.items()}, "holds": bool(all(parts.values()))}


def pooled(runs, state):
    """The sums of a state added up over the runs that did not die out."""
    lasting = [r["sums"][state] for r in runs if not r["died out"]]
    return np.sum(lasting, axis=0).tolist() if lasting else [0.0] * len(SUMS)


def camps_of(runs, state):
    """Warmer against colder camps in one state, over the runs that did not die out. Per class: its share of the
    predator-steps; members per camp (an average over camps and steps) and as a predator finds them (an average over
    predator-steps); prey on the camp's own ground; per predator-step the food caught, the food to expect from the
    hunt, the warmth, the fuel's cost and the balance (hunt less upkeep, plus warmth, less fuel); births and deaths
    per 1,000 predator-steps; and the predators that moved in less those that moved out, per camp per 1,000 steps."""
    lasting = [r["camp sums"][state] for r in runs if not r["died out"]]
    sums = {kind: dict(zip(CAMP_SUMS, np.sum([x[kind] for x in lasting], axis=0).tolist() if lasting
                           else [0.0] * len(CAMP_SUMS))) for kind in CLASSES}
    everybody = sum(sums[kind]["steps"] for kind in CLASSES)
    out = {}
    for kind, s in sums.items():
        n = s["steps"]
        per = {name: over(s[name], n) for name in ("food", "hunt", "saved", "fuel", "members")}
        out[kind] = {"share of the predator-steps": over(n, everybody),
                     "members per camp": over(s["camp_members"], s["camps"]),
                     "members around a predator": per["members"],
                     "prey on the ground": over(s["camp_prey"], s["camps"]), "food caught": per["food"],
                     "food from the hunt": per["hunt"], "warmth": per["saved"], "fuel trait": per["fuel"],
                     "fuel's cost": PRICE * per["fuel"],
                     "balance": per["hunt"] - UPKEEP + per["saved"] - PRICE * per["fuel"],
                     "births per 1000": 1000 * over(s["births"], n), "deaths per 1000": 1000 * over(s["deaths"], n),
                     "net arrivals per camp per 1000 steps": 1000 * over(s["came"] - s["left"], s["camps"])}
    return out


def pattern_runs(runs, arm, state="rare"):
    """Per start: in how many runs that did not die out each part of the pattern holds, all four together (`holds`),
    and all four together in a run in which helping was lost (`holds, helping lost`)."""
    out = {name: [] for name in (*PARTS, "holds", "holds, helping lost")}
    for st in STARTS:
        lasting = [r for r in runs[arm, st] if not r["died out"]]
        found = [pattern_of(slopes_of(r["sums"][state])) for r in lasting]
        for name in (*PARTS, "holds"):
            out[name].append(sum(p[name] for p in found))
        out["holds, helping lost"].append(sum(p["holds"] and r["fuel"] <= LOST for p, r in zip(found, lasting)))
    return out


def spared_runs(runs, arm, state="rare"):
    """Of the runs of an arm from nobody helping that did not die out: how many have slopes in that state, and in
    how many of those food and warmth together rise with own fuel (food slope + warmth slope > 0)."""
    found = [slopes_of(r["sums"][state])["food and warmth"] for r in runs[arm, 0.0] if not r["died out"]]
    return {"runs with slopes": sum(math.isfinite(v) for v in found), "runs with it": sum(v > 0 for v in found)}


def table_of(ev):
    """Everything the verdict and the report need, from the runs."""
    runs = arms_of(ev)
    need(all(len(runs[key]) == SEEDS for key in runs), "runs are missing")
    measures = {arm: {k: mean_of(values_of(both_starts(runs, arm), k)) for k in ARM_FIELDS} for arm in ARMS}
    return {"kept runs from 0 and 1": {arm: kept_of(runs, arm) for arm in ARMS},
            "lost runs from 0 and 1": {arm: lost_of(runs, arm) for arm in ARMS},
            "fuel lower with moves to warmer camps than with no moves": from_each_start(runs, WARM, STILL),
            "runs with the pattern, helping rare": {arm: pattern_runs(runs, arm) for arm in ARMS},
            "runs from 0 in which food and warmth together rise with fuel, helping rare": {arm: spared_runs(runs, arm)
                                                                              for arm in ARMS},
            "slopes per run, helping rare": {f"{arm}, from {int(st)}": [slopes_of(r["sums"]["rare"])
                                                                         for r in runs[arm, st]]
                                             for arm, st in runs},
            "slopes, runs pooled": {arm: {**{f"from {int(st)}": {state: slopes_of(pooled(runs[arm, st], state))
                                                                  for state in STATES} for st in STARTS},
                                          "both starts": {state: slopes_of(pooled(both_starts(runs, arm), state))
                                                          for state in STATES}} for arm in ARMS},
            "camps, runs pooled": {arm: {state: camps_of(both_starts(runs, arm), state) for state in STATES}
                                   for arm in ARMS},
            "died out": {f"{arm}, from {int(st)}": sum(r["died out"] for r in runs[arm, st]) for arm, st in runs},
            "measures, both starts": measures,
            "mean fuel": {f"{arm}, from {int(st)}": mean_of(values_of(runs[arm, st], "fuel")) for arm, st in runs}}


def rare_from_nothing(table, arm):
    """The pooled slopes of an arm in the steps where helping was rare, over its runs from nobody helping."""
    return table["slopes, runs pooled"][arm]["from 0"]["rare"]


def tests_of(table):
    """The registered tests, from the table."""
    kept, lost = table["kept runs from 0 and 1"], table["lost runs from 0 and 1"]
    reference = {"without moves helping arises and stays": min(kept[STILL]) >= NEED,
                 "with moves to warmer camps helping is lost": min(lost[WARM]) >= NEED,
                 "with random moves helping arises and stays": min(kept[WANDER]) >= NEED,
                 "fuel lower with moves to warmer camps than with no moves":
                     table["fuel lower with moves to warmer camps than with no moves"]["shown"]}
    found = table["runs with the pattern, helping rare"][WARM]
    test = {"with moves to warmer camps the pattern holds, and helping is lost, in enough runs from each start":
                min(found["holds, helping lost"]) >= NEED,
            "without moves food and warmth together rise with own fuel":
                bool(rare_from_nothing(table, STILL)["food and warmth"] > 0),
            "with random moves food and warmth together rise with own fuel":
                bool(rare_from_nothing(table, WANDER)["food and warmth"] > 0)}
    return {"reference": {**reference, "holds": all(reference.values())},
            TEST_C: {**test, "holds": all(test.values()),
                     "runs with the pattern and helping lost, from 0 and 1": found["holds, helping lost"],
                     "runs with the pattern from 0 and 1": found["holds"],
                     "runs with each part from 0 and 1": {name: found[name] for name in PARTS}}}


def verdict_of(tests):
    """PASSED: the reference and test C hold. No verdict if the reference fails."""
    if not tests["reference"]["holds"]:
        return "INVALID: the reference does not hold"
    return "PASSED" if tests[TEST_C]["holds"] else "NOT PASSED"


def seconds_of(table):
    """The registered tests outside the verdict."""
    found, slopes = table["runs with the pattern, helping rare"], table["slopes, runs pooled"]

    def shows(arm):
        return {"holds": min(found[arm]["holds"]) >= NEED, "runs with the pattern from 0 and 1": found[arm]["holds"]}

    def apart(arm):
        s = rare_from_nothing(table, arm)
        return {PARTS[0]: bool(s["arrivals"] > 0),
                "food and warmth together rise with own fuel": bool(s["food and warmth"] > 0),
                "holds": bool(s["arrivals"] > 0 and s["food and warmth"] > 0)}

    warm, still = [slopes[WARM][f"from {int(st)}"]["rare"] for st in STARTS], rare_from_nothing(table, STILL)
    return {"leaving as for warmth, landing at random: the pattern": shows(MIXED),
            "a limit of 7 on joining: the pattern": shows(LIMIT),
            "49 grounds: more predators move into its camp, and food and warmth together rise with fuel": apart(FAR),
            "9 grounds: the same": apart(NEAR),
            "with moves to warmer camps the food as caught says the same":
                {"holds": all(s["food as caught"] + s["warmth"] <= 0 for s in warm)},
            "births less deaths fall with own fuel with moves to warmer camps and rise without moves":
                {"holds": bool(all(s["births"] - s["deaths"] < 0 for s in warm)
                               and still["births"] - still["deaths"] > 0)},
            "without moves helping pays in energy where it is rare": {"holds": bool(still["net"] > 0)}}


def judge():
    code, began = start("judge"), time.strftime("%F %T")
    ev = rows_of("evolve")
    check_runs(ev)
    table = table_of(ev)
    tests = tests_of(table)
    verdict = verdict_of(tests)
    seconds = seconds_of(table)
    finish("judge", code, began, {"verdict": verdict, "tests": tests, "tests outside the verdict": seconds,
                                  "cost": COST, "fuel's cost in energy per step": PRICE, "looking range": LOOK_RANGE,
                                  "chance of a random move": CHANCE, "table": table,
                                  "cpu hours": summary("evolve")["cpu hours"]})
    print(verdict)
    print(json.dumps(strict(tests), indent=1))
    print(json.dumps(strict(seconds), indent=1))
    for arm in ARMS:
        m = table["measures, both starts"][arm]
        print(f"{arm}: kept", table["kept runs from 0 and 1"][arm], "lost", table["lost runs from 0 and 1"][arm],
              f"fuel {m['fuel']:.3f}", f"moves per 1000 {1000 * m['moves']:.3f}", f"predators {m['predators']:.0f}",
              "pattern", table["runs with the pattern, helping rare"][arm]["holds"], "and helping lost",
              table["runs with the pattern, helping rare"][arm]["holds, helping lost"])
        for st in STARTS:
            s = table["slopes, runs pooled"][arm][f"from {int(st)}"]["rare"]
            print(f"   rare, from {int(st)}: steps {s['steps']:.3g}", f"food {s['food / cost']:.2f}",
                  f"warmth {s['warmth / cost']:.2f}", f"net {s['net / cost']:.2f} (in fuel's costs)",
                  f"members {s['members']:.2f}", f"arrivals per 1000 steps {1000 * s['arrivals']:.2f}")


if __name__ == "__main__":
    need(len(sys.argv) == 2 and sys.argv[1] in STAGES, f"name one stage: {', '.join(STAGES)}")
    {"evolve": evolve, "judge": judge}[sys.argv[1]]()
