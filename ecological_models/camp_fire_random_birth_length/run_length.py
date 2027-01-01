"""The registered test, stage by stage (PREREG.md). From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_random_birth_length.run_length <stage>

Stages, in this order: evolve, judge. A stage refuses to start if the code is not the registered code, before the
earlier stage is complete, or if it was started before (one run only, also after an interruption: the marker
<stage>.started is made once and stays). Output goes to data/ here. The registered run is started with run_all.sh,
which runs the tests first.

No rule is new and no world is new: the runs are those of camp_fire_fixed_following (its world.py, unchanged), five
times as long. Three of its arms are run again, each from nobody helping and from everybody helping: the tested
setting (hunting on the own ground, newcomers keep hunting at home, following held fixed at 1 for every predator) and
its two control worlds (the fire's warmth goes to a random camp; newborns start in a random camp). The question is
what becomes of helping in the control with newborns in a random camp, where it was neither kept nor lost at the bar
in runs of 200,000 steps: is it lost in runs of 1,000,000 steps, or does it hold its level?
"""

import hashlib
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu, wilcoxon

from ecological_models.camp_fire_fixed_following import world as fixed_world
from ecological_models.camp_fire_fixed_following.world import (CAMP_SUMS, CLASSES, HERE, SELF, STATES, SUMS,
                                                                simulate)
from ecological_models.camp_fire_food_at_home import world as home_world
from ecological_models.camp_fire_random_moves import world as moves_world
from ecological_models.camp_fire_random_moves.world import COLUMNS, EXTRA
from ecological_models.camp_fire_screen import world as screen_world
from ecological_models.camp_fire_screen.world import CAMPS, G0, OWN, PLACES, RANDOM_CAMP, UPKEEP, hamilton
from ecological_models.camp_fire_warmth_at_home import world as warmth_world

STAGES = ("evolve", "judge")
DATA = Path(__file__).parent / "data"
REGISTERED = Path(__file__).with_name("registered_hash.txt")   # the hash of the code as registered (PREREG.md)
LOOK_RANGE = 3                                 # how far a predator looks for a camp: as in every earlier run
COST = 1.4 * 1.5 ** (3 / 4)                    # 1.8976 times the warmth a helper gives itself: the level test's cost
PRICE = COST * G0                              # the same in energy per step, for a fuel trait of 1
TESTED = "following held fixed at 1, newcomers hunt at home"
FIRE, BIRTH = TESTED + ", random fire", TESTED + ", random birth"      # its two control worlds
ARMS = {TESTED: (SELF, OWN, OWN, False, 1.0),  # home, fire, birth, following can evolve, the trait for following at
        FIRE: (SELF, RANDOM_CAMP, OWN, False, 1.0),                    # the start
        BIRTH: (SELF, OWN, RANDOM_CAMP, False, 1.0)}
STARTS = (0.0, 1.0)
SEEDS = 20                                     # runs per arm and start
STEPS, EVERY = 1_000_000, 5_000                # five times the 200,000 steps of the test before; 200 rows
FIFTHS = 5                                     # a run is also read fifth by fifth
KEPT, LOST, NEED = 0.25, 0.15, 18              # the screen's bars; 18 of 20 runs is the screen's share of 9 in 10
P_BAR, GAP = 0.01, 0.10                        # a difference in fuel between arms counts if p < 0.01 and it is at
#                                                least 0.10
STEP = 0.05                                    # a change of fuel within the runs of an arm counts from 0.05 on
MIN_STEPS, MIN_SPREAD = 1_000_000, 1e-6        # a slope needs this many predator-steps and this variance of fuel
#                                                (the variance within a step, averaged over the predator-steps)
BASE = 7_100_000                               # seed block of the registered runs (the tests' dry run has its own)
WORKERS = 30
ARM_FIELDS = ("fuel", "fuel early", "fuel last fifth", "move", "never", "camp_mates", "r", "sorting", "warmth",
              "below_ceiling", "predators", "births", *EXTRA)
NEEDED = ("predators", "fuel", "move", "moves", "turned_away", "warmer", "open_warmer", "closed", "largest",
          "born_away")
WINDOWS = {"early": "fuel early", "second half": "fuel", "last fifth": "fuel last fifth"}      # a window: the key
#                                                of a run's mean fuel over it
ROUNDING = 0.000501                            # three decimals move a value by at most 0.0005
MARGIN = 1e-6                                  # two sums of the same numbers, added in another order (see `close`)
HELD = 1e-9                                    # following held fixed: the mean of a row may be this far from the value
#                                                (a mean of up to 2,016 equal numbers is off by at most 3 parts in
#                                                10^13), and the trait may go with fuel by this share of the sum of
#                                                fuel (rounding: at most 7 parts in 10^13; see `following_agrees`)
SLOPES = {"food": "hunt", "food as caught": "food", "warmth": "saved", "members": "members", "hunters": "hunters",
          "guest": "guest", "births": "births", "deaths": "deaths", "arrivals": "arrivals",
          "following": "move"}                 # the name of a slope: the measure of world.py it is of
FLOATS = ("fuel", "hunt", "saved", "fire")     # in both tallies: sums of numbers that are not whole
COUNTS = ("steps", "food", "members", "births", "deaths", "hunters", "guest", "heir", "outsider",
          "born_outsider")                     # in both: whole numbers
REFERENCE = "with random birth helping is again not lost at the bar over rows 21 to 40"
TEST_L = "L: what becomes of helping at the longer length, over the second half of the runs"
STAYS = "in the tested setting helping is kept"
FIRE_LOST, BIRTH_LOST = "with a random fire helping is lost", "with random birth helping is lost"
ABOVE = "with random birth fuel is above the bar for lost in 18 of 20 runs from each start"
NO_FALL = "with random birth fuel over the last fifth is less than 0.05 below that over rows 21 to 40"
HIGHER = "fuel higher with random birth than with a random fire"
BIRTH_HOLDS = "with random birth helping holds"
LOWER = "fuel lower with random birth than in the tested setting"
KEPT_RUNS, LOST_RUNS, ABOVE_RUNS = "kept runs from 0 and 1", "lost runs from 0 and 1", "runs above the bar for lost"
CHANGE = "change of fuel from rows 21 to 40 to the last fifth"
RATES = "rate of moves from 0 and 1"


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def settings_of(arm):
    """What becomes of a mover's ground, the fire, where newborns start, whether following can evolve, and the trait
    for following at the start."""
    return ARMS[arm]


def experiment_hash():
    """One hash over what decides the result: the five worlds, this file and the launcher."""
    files = (screen_world.__file__, moves_world.__file__, home_world.__file__, warmth_world.__file__,
             fixed_world.__file__, __file__, Path(__file__).with_name("run_all.sh"))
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
    simulate(0, G0, 0, 3, PLACES, PLACES, 0.001, True, OWN, OWN, 0.0, False, True, True, SELF, HERE, 0.5, 1000, 1000)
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


def lowest(values):
    """The lowest of the values that have one; nan if none has."""
    values = values[~np.isnan(values)]
    return float(values.min()) if len(values) else float("nan")


def windows_of(total):
    """The windows of a run of `total` rows (a multiple of 10), each as its first row and the row after its last,
    counted from 0. Of 200 rows: `early` is rows 21 to 40, the rows that the test before read (the second half of a
    run of 200,000 steps); `second half` is rows 101 to 200; `last fifth` is rows 161 to 200. Besides: the five
    fifths of the run, in order."""
    need(total > 0 and total % 10 == 0, "the rows of a run do not divide into tenths")
    named = {"early": (total // 10, total // 5), "second half": (total // 2, total),
             "last fifth": (total - total // 5, total)}
    return named, [(i * total // FIFTHS, (i + 1) * total // FIFTHS) for i in range(FIFTHS)]


def fuel_over(fuel):
    """A run's mean fuel over each window and over each fifth, from its fuel row by row (rows without a value, after
    the predators died out, are left out; nan for a window without any value)."""
    named, fifths = windows_of(len(fuel))
    values = [float(v) for v in fuel]
    return {**{WINDOWS[name]: mean_of(values[first:last]) for name, (first, last) in named.items()},
            "fuel per fifth": [mean_of(values[first:last]) for first, last in fifths]}


def filled_rows(rows):
    """How many rows, from the first on, have a value in every NEEDED column; and how many of the rows after those
    have any value at all (none should: the world fills a row whole, and stops filling when the predators die out)."""
    whole = np.isfinite(rows[:, [COLUMNS.index(name) for name in NEEDED]]).all(axis=1)
    filled = len(rows) if whole.all() else int(np.argmin(whole))
    return filled, int((~np.isnan(rows[filled:])).any(axis=1).sum())


def one_run(job):
    """One run in which fuel evolves and following is held fixed; measures over its second half, its fuel over the
    windows and the fifths, and the two tallies over all of it.
    Died out: the number of predators fell below two at some step of the run, the last one included; the world then
    stops filling rows. Rows: the rows from the first on that have a value in every NEEDED column.
    Sums: per state the sums of SUMS; camp sums: per state and class of camp the sums of CAMP_SUMS. Faults: what the
    world's own recount found wrong (it must be 0)."""
    arm, start_fuel, s = job
    began, seed = time.process_time(), seed_of(arm, start_fuel, s)
    home, fire, birth, follow, start_move = settings_of(arm)
    rows, sums, camp_sums, faults = simulate(seed, PRICE, 0, LOOK_RANGE, PLACES, PLACES, 0.0, False, fire, birth,
                                             start_fuel, False, True, follow, home, HERE, start_move, STEPS, EVERY)
    filled, after = filled_rows(rows)
    late = rows[len(rows) // 2:]
    extra = {name: mean_of(late[:, COLUMNS.index(name)].tolist()) for name in EXTRA}
    return {"arm": arm, "start": start_fuel, "s": s, "seed": seed,
            "died out": filled < len(rows), "rows": filled, "values after the last row": after, "faults": int(faults),
            "fuel over time": np.round(rows[:, 1], 3).tolist(), "move over time": np.round(rows[:, 2], 3).tolist(),
            "moves over time": rows[:, COLUMNS.index("moves")].tolist(),
            "highest move": highest(rows[:, 2]), "lowest move": lowest(rows[:, 2]),
            "most moves": highest(rows[:, COLUMNS.index("moves")]),
            "most turned away": highest(rows[:, COLUMNS.index("turned_away")]),
            "largest camp ever": highest(rows[:, COLUMNS.index("largest")]),
            **hamilton(late), **extra, **fuel_over(rows[:, 1]),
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
    length, with values in exactly the rows counted; the most moves, the highest and the lowest `move`, the moves
    (the mean over the second half) and the fuel over every window and every fifth are those of the series (fuel and
    `move` over time are written rounded to three decimals, which moves a value by at most 0.0005)."""
    total = STEPS // EVERY
    series = [np.array(r[key], dtype=float) for key in ("moves over time", "fuel over time", "move over time")]
    if not 0 <= r["rows"] <= total or any(len(x) != total for x in series):
        return False
    if any(np.isnan(x[:r["rows"]]).any() or not np.isnan(x[r["rows"]:]).all() for x in series):
        return False
    moves, fuel, move = series
    found = fuel_over(fuel)
    fifths = r["fuel per fifth"]
    return (agrees(r["most moves"], highest(moves), 1e-12) and agrees(r["highest move"], highest(move), ROUNDING)
            and agrees(r["lowest move"], lowest(move), ROUNDING)
            and all(agrees(r[key], found[key], ROUNDING) for key in WINDOWS.values())
            and isinstance(fifths, list) and len(fifths) == FIFTHS
            and all(agrees(v, w, ROUNDING) for v, w in zip(fifths, found["fuel per fifth"]))
            and agrees(r["moves"], mean_of(moves[total // 2:].tolist()), 1e-12))


def close(a, b):
    """Two sums of the same numbers, added up in another order. Adding n numbers of one sign one by one is off by at
    most n u / (1 - n u) of their sum (u = 2^-53); a run has at most 144 x 14 x 1,000,000 predator-steps, which gives
    at most 4.5 parts in 10 million between two tallies. The margin is 1 part in a million (of 1 for a sum below
    1)."""
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= MARGIN * max(1.0, abs(a), abs(b))


def tallies_agree(r):
    """Do the two tallies of a run agree with each other and with the run? Every sum has a value. In every state:
    the sums that both tallies hold are the same (whole numbers to the last digit, the others to the margin of
    `close`) and the whole numbers are whole; the moves are those that left and those that came; there are no more
    guests or outsiders than predator-steps, no more born guests than guests and no more born outsiders than
    outsiders; the sum of the trait for following is not below 0 and not above the predator-steps (a sum of numbers
    of at most 1 each, added one by one, cannot come out above their number); the spread of fuel (a sum of squares
    about the step means) is not below 0 and not above the sum of the squares of fuel, to the margin of `close`
    taken of that sum (each step's spread is a difference of two sums and can come out a little below 0 when fuel
    hardly varies; rounding moves it by less than 2 parts in 10 billion of the sum of squares); the members of the
    camps, counted per camp and per step, are the predators that took a turn (every predator at the start of a step
    takes its turn in that step); every camp is counted once per step, so the camps counted are CAMPS times a whole
    number of steps; and the predator-steps are at least 2 and at most PLACES x CAMPS per step counted (the world
    stops below 2 predators and has no more places; this bounds the average over the steps of a state, not every
    step). Over the states together the steps are those of the run: STEPS for a run that did not die out; for one
    that died out, a step after its last row and no later than the row after it (the world counts the camps of the
    step in which it stops, and writes no row in that step)."""
    if set(r["sums"]) != set(STATES) or any(set(r["camp sums"].get(state, ())) != set(CLASSES) for state in STATES):
        return False
    camps = 0.0
    for state in STATES:
        one, two = r["sums"][state], [r["camp sums"][state][kind] for kind in CLASSES]
        if len(one) != len(SUMS) or any(len(x) != len(CAMP_SUMS) for x in two):
            return False
        if not all(math.isfinite(v) for v in one) or not all(math.isfinite(v) for x in two for v in x):
            return False
        one = dict(zip(SUMS, one))
        two = {name: sum(x[CAMP_SUMS.index(name)] for x in two) for name in CAMP_SUMS}
        if not all(close(one[name], two[name]) for name in FLOATS) or any(one[name] != two[name] for name in COUNTS):
            return False
        if not (one["moves"] == two["left"] == two["came"]) or min(one["steps"], one["moves"]) < 0:
            return False
        if not 0 <= one["heir"] <= one["guest"] <= one["steps"]:
            return False
        if not 0 <= one["born_outsider"] <= one["outsider"] <= one["steps"]:
            return False
        if not 0 <= one["move"] <= one["steps"]:                # a trait between 0 and 1 per predator-step
            return False
        slack = MARGIN * max(1.0, one["fuel2"])                # a sum of squares about a mean: within rounding,
        if one["spread"] < -slack or one["spread"] > one["fuel2"] + slack:     # at least 0 and at most the squares
            return False
        if not all(float(one[name]).is_integer() for name in (*COUNTS, "moves")):
            return False
        if two["camp_members"] != one["steps"] or two["camps"] % CAMPS != 0:
            return False
        if not 2 * two["camps"] / CAMPS <= one["steps"] <= PLACES * two["camps"]:
            return False
        camps += two["camps"]
    ran = camps / CAMPS                                        # the steps the run was run for
    if r["died out"]:
        return 1 <= ran <= STEPS and r["rows"] == (ran - 1) // EVERY
    return ran == STEPS


def statuses_agree(r):
    """Are a run's guests and outsiders those its arm allows? In every state (the sums and how each goes with fuel,
    exactly). No arm lets offspring keep the ground, so no guest was born one. In every arm the fire warms whoever
    is there: nobody is an outsider and every predator is saved what the fire of its camp gives. (Every arm lets a
    newcomer keep hunting at home, so any share of guests is allowed.)"""
    for state in STATES:
        s = dict(zip(SUMS, r["sums"][state]))
        if any(s[name] != 0 for name in ("heir", "with_heir", "outsider", "with_outsider", "born_outsider",
                                         "with_born_outsider")):
            return False
        if s["fire"] != s["saved"] or s["with_fire"] != s["with_saved"]:
            return False
    return True


def following_agrees(r):
    """Is the trait for following what the arm allows? In every arm it is held fixed and has its starting value
    throughout: the highest and the lowest mean of a row (as computed, to the margin HELD: a mean of equal numbers
    can be off in its last digits), every row on file (as rounded to three decimals), and in every state the sum of
    the trait is the starting value times the predator-steps (to the margin of `close`) and the trait does not go
    with fuel (the sum of its covariance with fuel within a step is 0 to HELD times the sum of fuel, of 1 for a sum
    below 1: each step's covariance is a difference of two sums over at most 2,016 predators and is off by at most
    (3 x 2,016 + 4) u times the fuel of the step, 7 parts in 10^13, whatever the length of the run)."""
    follow, start_move = settings_of(r["arm"])[3:]
    if follow:
        return False                                           # no arm of this test lets following evolve
    if r["rows"]:
        fixed = (max(abs(r["highest move"] - start_move), abs(r["lowest move"] - start_move)) <= HELD
                 and all(v == round(start_move, 3) for v in r["move over time"][:r["rows"]]))
    else:
        fixed = math.isnan(r["highest move"]) and math.isnan(r["lowest move"])
    sums = [dict(zip(SUMS, r["sums"][state])) for state in STATES]
    return fixed and all(close(s["move"], start_move * s["steps"])
                         and abs(s["with_move"]) <= HELD * max(1.0, s["fuel"]) for s in sums)


def check_run(r):
    """One run on file: it died out if and only if it lacks rows, and has no values after its last row; its summary
    agrees with its rows over time (series_agree), its two tallies with each other (tallies_agree), its guests and
    outsiders with its arm (statuses_agree) and its trait for following with its arm (following_agrees); the
    world's own recount found nothing wrong; a run that did not die out has its fuel over every window; and no camp
    had more than 14 members at any moment."""
    need(r["died out"] == (r["rows"] < STEPS // EVERY), "rows and dying out do not agree in a run")
    need(r["values after the last row"] == 0, "a run has values after a row without them")
    need(series_agree(r), "a run's summary does not agree with its rows over time")
    need(tallies_agree(r), "a run's tallies do not agree")
    need(r["faults"] == 0, "a run's members, hunters or hearths do not add up")
    need(statuses_agree(r), "a run has guests or outsiders that its arm does not allow")
    need(r["died out"] or all(math.isfinite(v) for v in (*(r[key] for key in WINDOWS.values()),
                                                         *r["fuel per fifth"])),
         "a run that did not die out has no fuel")
    need(following_agrees(r), "a run has following that its arm does not allow")
    need(not r["rows"] or r["largest camp ever"] <= PLACES, "a camp grew beyond its places")


def check_runs(ev):
    """The runs on file must be exactly the registered ones: every run once, with its own seed; and every run must
    pass check_run."""
    seen = sorted((r["arm"], r["start"], r["s"], r["seed"]) for r in ev)
    need(seen == sorted((*job, seed_of(*job)) for job in jobs_of()), "the runs on file are not the registered ones")
    for r in ev:
        check_run(r)


def values_of(runs, key):
    """The values of the runs that did not die out and have one."""
    return [r[key] for r in runs if not r["died out"] and math.isfinite(r[key])]


def kept_of(runs, arm, key="fuel"):
    """Per start, the runs of an arm that did not die out and have fuel of at least KEPT over a window (`key`: by
    default the second half of the run)."""
    return [sum(not r["died out"] and r[key] >= KEPT for r in runs[arm, st]) for st in STARTS]


def lost_of(runs, arm, key="fuel"):
    """Per start, the runs of an arm that did not die out and have fuel of at most LOST over a window."""
    return [sum(not r["died out"] and r[key] <= LOST for r in runs[arm, st]) for st in STARTS]


def above_of(runs, arm, key="fuel"):
    """Per start, the runs of an arm that did not die out and have fuel above LOST over a window: helping is not
    lost there by the bar."""
    return [sum(not r["died out"] and r[key] > LOST for r in runs[arm, st]) for st in STARTS]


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


def change_of(runs):
    """How the fuel of the same runs changed from the early window (rows 21 to 40) to the last fifth, over the runs
    that did not die out: the two means, their difference (`change`: the mean over the runs of the last fifth less
    the early window), and a paired test each way (Wilcoxon signed-rank test on the differences per run, one-sided,
    normal approximation with correction for ties and continuity; runs without a difference are left out of it, and
    it is made only if at least NEED runs have a difference). A fall is shown with p below P_BAR and a mean fall of
    at least STEP; a rise likewise. `holds`: the mean fuel fell by less than STEP (or rose); the mean is over every
    run that did not die out, those without a difference included. With fewer than NEED runs that did not die out
    nothing is tested and nothing holds."""
    pairs = [(r["fuel early"], r["fuel last fifth"]) for r in runs
             if not r["died out"] and math.isfinite(r["fuel early"]) and math.isfinite(r["fuel last fifth"])]
    d = [late - early for early, late in pairs]
    out = {"runs": len(d), "mean early": mean_of([early for early, _ in pairs]),
           "mean last fifth": mean_of([late for _, late in pairs]), "change": mean_of(d), "p of a fall": float("nan"),
           "p of a rise": float("nan"), "fall shown": False, "rise shown": False, "holds": False}
    if len(d) < NEED:
        return out
    out["holds"] = bool(out["change"] > -STEP)
    if sum(v != 0 for v in d) >= NEED:
        for way, word in (("less", "fall"), ("greater", "rise")):
            out[f"p of a {word}"] = float(wilcoxon(d, alternative=way, method="asymptotic", correction=True).pvalue)
        out["fall shown"] = bool(out["p of a fall"] < P_BAR and out["change"] <= -STEP)
        out["rise shown"] = bool(out["p of a rise"] < P_BAR and out["change"] >= STEP)
    return out


def arms_of(ev):
    """The runs per arm and start, in the order of their number: what is computed from them does not depend on the
    order in which the workers wrote them to file."""
    return {(arm, st): sorted((r for r in ev if (r["arm"], r["start"]) == (arm, st)), key=lambda r: r["s"])
            for arm in ARMS for st in STARTS}


def both_starts(runs, arm):
    return [r for st in STARTS for r in runs[arm, st]]


def from_each_start(runs, low, high):
    """`lower` on fuel over the second half from each start, between two arms, and whether both starts show it."""
    out = {f"from {int(st)}": lower(runs[low, st], runs[high, st]) for st in STARTS}
    return {**out, "shown": all(v["shown"] for v in out.values())}


def rates_of(runs, arm, key="moves"):
    """Per start: the mean, over the runs that did not die out, of a run's moves per predator-step (itself the mean
    over the rows of the run's second half), or of another measure of the run."""
    return [mean_of(values_of(runs[arm, st], key)) for st in STARTS]


def fifths_of(runs):
    """Fifth by fifth, over the runs that did not die out: the mean of the runs' fuel over that fifth, and the runs
    in which helping is kept (fuel of at least KEPT over the fifth), lost (at most LOST) and in between."""
    lasting = [r["fuel per fifth"] for r in runs if not r["died out"]]
    out = {"mean fuel": [], "kept": [], "lost": [], "in between": []}
    for i in range(FIFTHS):
        values = [v[i] for v in lasting]
        out["mean fuel"].append(mean_of(values))
        out["kept"].append(sum(v >= KEPT for v in values))
        out["lost"].append(sum(v <= LOST for v in values))
        out["in between"].append(sum(LOST < v < KEPT for v in values))
    return out


def slopes_of(sums):
    """What goes together with a predator's own fuel, from the sums of one state (in the order of SUMS). Each slope
    is the change per unit of fuel trait among predators that take a turn in the same step (world.py): `food` in the
    energy per step that a predator can expect from its hunt, `food as caught` in the energy per step it caught,
    `warmth` in the energy per step that it is saved, `members` in the members of its camp, `hunters` in the
    predators that hunt on its ground, `guest` in the chance that it hunts on another ground than its camp's,
    `births` and `deaths` per step, `arrivals` in the predators that moved into its camp in the step before less
    those that moved out (itself not counted), `following` in its trait for following. `food and warmth` adds the
    first and the third; `net` is that less the fuel's cost. Every slope in energy is also given as a multiple of
    the fuel's cost (`... / cost`). `spread` is the variance of fuel within a step, averaged over the
    predator-steps. No slope with fewer than MIN_STEPS predator-steps or with a spread below MIN_SPREAD. Besides, as
    plain averages over the predator-steps: the members of a predator's camp, the hunters on its ground, the share
    of guests, the warmth and the trait for following."""
    s = dict(zip(SUMS, sums))
    n, nan = s["steps"], float("nan")
    out = {"steps": n, "fuel": over(s["fuel"], n), "spread": over(s["spread"], n),
           "members around a predator": over(s["members"], n), "hunters on its ground": over(s["hunters"], n),
           "share of guests": over(s["guest"], n), "warmth per step": over(s["saved"], n),
           "trait for following": over(s["move"], n),
           **{name: nan for name in SLOPES}, "food and warmth": nan, "net": nan}
    if n >= MIN_STEPS and out["spread"] >= MIN_SPREAD:
        out.update({name: s["with_" + measure] / s["spread"] for name, measure in SLOPES.items()})
        out["food and warmth"] = out["food"] + out["warmth"]
        out["net"] = out["food and warmth"] - PRICE
    for name in ("food", "food as caught", "warmth", "food and warmth", "net"):
        out[name + " / cost"] = out[name] / PRICE
    return out


def pooled(runs, state):
    """The sums of a state added up over the runs that did not die out."""
    lasting = [r["sums"][state] for r in runs if not r["died out"]]
    return np.sum(lasting, axis=0).tolist() if lasting else [0.0] * len(SUMS)


def camps_of(runs, state):
    """Warmer against colder camps in one state, over the runs that did not die out. Per class: its share of the
    predator-steps; members per camp (an average over camps and steps) and as a predator finds them (an average over
    predator-steps); the hunters on a predator's ground and the share of guests (over predator-steps); prey on the
    camp's own ground; per predator-step the food caught, the food to expect from the hunt, the warmth, the fuel's
    cost and the balance (hunt less upkeep, plus warmth, less fuel); births and deaths per 1,000 predator-steps; and
    the predators that moved in less those that moved out, per camp per 1,000 steps."""
    lasting = [r["camp sums"][state] for r in runs if not r["died out"]]
    sums = {kind: dict(zip(CAMP_SUMS, np.sum([x[kind] for x in lasting], axis=0).tolist() if lasting
                           else [0.0] * len(CAMP_SUMS))) for kind in CLASSES}
    everybody = sum(sums[kind]["steps"] for kind in CLASSES)
    out = {}
    for kind, s in sums.items():
        n = s["steps"]
        per = {name: over(s[name], n) for name in ("food", "hunt", "saved", "fuel", "members", "hunters", "guest")}
        out[kind] = {"share of the predator-steps": over(n, everybody),
                     "members per camp": over(s["camp_members"], s["camps"]),
                     "members around a predator": per["members"], "hunters on its ground": per["hunters"],
                     "share of guests": per["guest"],
                     "prey on the ground": over(s["camp_prey"], s["camps"]), "food caught": per["food"],
                     "food from the hunt": per["hunt"], "warmth": per["saved"], "fuel trait": per["fuel"],
                     "fuel's cost": PRICE * per["fuel"],
                     "balance": per["hunt"] - UPKEEP + per["saved"] - PRICE * per["fuel"],
                     "births per 1000": 1000 * over(s["births"], n), "deaths per 1000": 1000 * over(s["deaths"], n),
                     "net arrivals per camp per 1000 steps": 1000 * over(s["came"] - s["left"], s["camps"])}
    return out


def table_of(ev):
    """Everything the verdict and the report need, from the runs. Counts of runs are given per window: `early` (rows
    21 to 40), `second half` (rows 101 to 200) and `last fifth` (rows 161 to 200). The slopes and the camps are over
    all steps of the runs."""
    runs = arms_of(ev)
    need(all(len(runs[key]) == SEEDS for key in runs), "runs are missing")
    groups = {"both starts": lambda arm: both_starts(runs, arm),
              **{f"from {int(st)}": (lambda arm, st=st: runs[arm, st]) for st in STARTS}}
    return {KEPT_RUNS: {window: {arm: kept_of(runs, arm, key) for arm in ARMS} for window, key in WINDOWS.items()},
            LOST_RUNS: {window: {arm: lost_of(runs, arm, key) for arm in ARMS} for window, key in WINDOWS.items()},
            ABOVE_RUNS: {window: {arm: above_of(runs, arm, key) for arm in ARMS} for window, key in WINDOWS.items()},
            CHANGE: {arm: {f"from {int(st)}": change_of(runs[arm, st]) for st in STARTS} for arm in ARMS},
            HIGHER: from_each_start(runs, FIRE, BIRTH),
            LOWER: from_each_start(runs, BIRTH, TESTED),
            RATES: {arm: rates_of(runs, arm) for arm in ARMS},
            "fifth by fifth": {f"{arm}, from {int(st)}": fifths_of(runs[arm, st]) for arm, st in runs},
            "slopes, runs pooled": {arm: {name: {state: slopes_of(pooled(group(arm), state)) for state in STATES}
                                          for name, group in groups.items()} for arm in ARMS},
            "camps, runs pooled": {arm: {state: camps_of(both_starts(runs, arm), state) for state in STATES}
                                   for arm in ARMS},
            "died out": {f"{arm}, from {int(st)}": sum(r["died out"] for r in runs[arm, st]) for arm, st in runs},
            "measures": {arm: {name: {k: mean_of(values_of(group(arm), k)) for k in ARM_FIELDS}
                               for name, group in groups.items()} for arm in ARMS},
            "mean fuel": {window: {f"{arm}, from {int(st)}": mean_of(values_of(runs[arm, st], key))
                                   for arm, st in runs} for window, key in WINDOWS.items()}}


def tests_of(table):
    """The registered tests, from the table. The reference reads rows 21 to 40: with newborns in a random camp
    helping is again not lost at the bar (lost in fewer than NEED runs from at least one start), as in the test
    before. Test L reads the second half of the runs (rows 101 to 200), its part on a fall also the early window and
    the last fifth. Helping holds with random birth if all three of these hold: fuel is above the bar for lost in at
    least NEED runs from each start; from each start the mean fuel over the last fifth is less than STEP below that
    over rows 21 to 40 of the same runs; and from each start fuel is higher than with a random fire."""
    kept, lost = table[KEPT_RUNS]["second half"], table[LOST_RUNS]["second half"]
    above, change = table[ABOVE_RUNS]["second half"][BIRTH], table[CHANGE][BIRTH]
    early = table[LOST_RUNS]["early"][BIRTH]
    reference = {REFERENCE: min(early) < NEED}
    parts = {STAYS: min(kept[TESTED]) >= NEED, FIRE_LOST: min(lost[FIRE]) >= NEED,
             BIRTH_LOST: min(lost[BIRTH]) >= NEED, ABOVE: min(above) >= NEED,
             NO_FALL: all(change[f"from {int(st)}"]["holds"] for st in STARTS), HIGHER: table[HIGHER]["shown"]}
    parts[BIRTH_HOLDS] = parts[ABOVE] and parts[NO_FALL] and parts[HIGHER]
    return {"reference": {**reference, "holds": all(reference.values()),
                          "lost runs with random birth over rows 21 to 40, from 0 and 1": early},
            TEST_L: {**parts, "kept runs in the tested setting, from 0 and 1": kept[TESTED],
                     "lost runs with a random fire, from 0 and 1": lost[FIRE],
                     "lost runs with random birth, from 0 and 1": lost[BIRTH],
                     "runs above the bar for lost with random birth, from 0 and 1": above,
                     "change of fuel with random birth, from 0 and 1": [change[f"from {int(st)}"]["change"]
                                                                        for st in STARTS]}}


def verdict_of(tests):
    """FALLS: in the tested setting helping is kept, with a random fire it is lost, and with random birth it is lost.
    HOLDS: the first two, and with random birth helping holds. UNDECIDED: neither. INVALID if the reference fails."""
    if not tests["reference"]["holds"]:
        return "INVALID: the reference does not hold"
    found = tests[TEST_L]
    if found[STAYS] and found[FIRE_LOST] and found[BIRTH_LOST]:
        return "FALLS"
    if found[STAYS] and found[FIRE_LOST] and found[BIRTH_HOLDS]:
        return "HOLDS"
    return "UNDECIDED"


def net_of(table, arm):
    """Does more own fuel go with a lower balance of energy in an arm? For its runs from both starts together: the
    slope of food and warmth on own fuel, less the fuel's cost, is below 0 in every state that has a slope, and at
    least one state has one."""
    slopes = {state: table["slopes, runs pooled"][arm]["both starts"][state]["net / cost"] for state in STATES}
    valued = [v for v in slopes.values() if math.isfinite(v)]
    return {"holds": bool(valued) and all(v < 0 for v in valued), "net slope in fuel's costs": slopes}


def seconds_of(table):
    """The registered tests outside the verdict."""
    kept, lost, change = table[KEPT_RUNS], table[LOST_RUNS], table[CHANGE]

    def changed(arm, way):
        found = [change[arm][f"from {int(st)}"] for st in STARTS]
        return {"holds": all(x[f"{way} shown"] for x in found), "change from 0 and 1": [x["change"] for x in found],
                f"p of a {way} from 0 and 1": [x[f"p of a {way}"] for x in found]}

    lower_than = table[LOWER]
    return {"rows 21 to 40: in the tested setting helping arises and stays":
                {"holds": min(kept["early"][TESTED]) >= NEED, KEPT_RUNS: kept["early"][TESTED]},
            "rows 21 to 40: with a random fire helping is lost":
                {"holds": min(lost["early"][FIRE]) >= NEED, LOST_RUNS: lost["early"][FIRE]},
            "with random birth a fall of fuel is shown": changed(BIRTH, "fall"),
            "with random birth a rise of fuel is shown": changed(BIRTH, "rise"),
            "with random birth helping is kept at the bar over the second half":
                {"holds": min(kept["second half"][BIRTH]) >= NEED, KEPT_RUNS: kept["second half"][BIRTH]},
            "in the tested setting a fall of fuel is shown": changed(TESTED, "fall"),
            LOWER: {"holds": lower_than["shown"],
                    **{f"{key}: {part}": lower_than[key][part] for key in ("from 0", "from 1")
                       for part in ("gap", "p", "shown")}},
            "with random birth more own fuel goes with a lower balance of energy": net_of(table, BIRTH)}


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
                                  "table": table, "cpu hours": summary("evolve")["cpu hours"]})
    print(verdict)
    print(json.dumps(strict(tests), indent=1))
    print(json.dumps(strict(seconds), indent=1))
    for arm in ARMS:
        m = table["measures"][arm]["both starts"]
        print(f"{arm}: second half: kept", table[KEPT_RUNS]["second half"][arm], "lost",
              table[LOST_RUNS]["second half"][arm], f"fuel {m['fuel']:.3f}",
              f"moves per 1000 {1000 * m['moves']:.3f}", f"predators {m['predators']:.0f}", f"r {m['r']:.4f}")
        for st in STARTS:
            f = table["fifth by fifth"][f"{arm}, from {int(st)}"]
            c = table[CHANGE][arm][f"from {int(st)}"]
            print(f"   from {int(st)}: fuel per fifth", [round(v, 3) for v in f["mean fuel"]], "kept", f["kept"],
                  "lost", f["lost"], f"rows 21-40 {c['mean early']:.3f} last fifth {c['mean last fifth']:.3f}",
                  f"change {c['change']:.3f}")
            s = table["slopes, runs pooled"][arm][f"from {int(st)}"]
            print("      net slope in fuel's costs, rare / between / common:",
                  [round(s[state]["net / cost"], 3) for state in STATES])


if __name__ == "__main__":
    need(len(sys.argv) == 2 and sys.argv[1] in STAGES, f"name one stage: {', '.join(STAGES)}")
    {"evolve": evolve, "judge": judge}[sys.argv[1]]()
