"""The registered test, stage by stage (PREREG.md). From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_random_birth_cause.run_cause <stage>

Stages, in this order: evolve, judge. A stage refuses to start if the code is not the registered code, before the
earlier stage is complete, or if it was started before (one run only, also after an interruption: the marker
<stage>.started is made once and stays). Output goes to data/ here. The registered run is started with run_all.sh,
which runs the tests first.

One setting is new (world.py here): how often fuel mutates, and from which step. Everything else is the world of
camp_fire_fixed_following. The question: where newborns start in a random camp, helping was neither kept nor lost at
the bar, also in runs of 1,000,000 steps (camp_fire_random_birth_length); what holds it there? Two changes are made
to that setting, one each: a tenth of the fuel mutations (from step 200,001, when the runs from both starts have
settled), and nobody able to move. Each is read against the setting itself at the usual rate, run again in the same
batch, and against the same change made to the setting in which newborns start near their mother.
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
from ecological_models.camp_fire_food_at_home import world as home_world
from ecological_models.camp_fire_random_birth_cause import world as cause_world
from ecological_models.camp_fire_random_birth_cause.world import (CAMP_SUMS, CLASSES, HERE, SELF, STATES, SUMS,
                                                                   simulate)
from ecological_models.camp_fire_random_moves import world as moves_world
from ecological_models.camp_fire_random_moves.world import COLUMNS, EXTRA
from ecological_models.camp_fire_screen import world as screen_world
from ecological_models.camp_fire_screen.world import (CAMPS, G0, MUTATION, OWN, PLACES, RANDOM_CAMP, UPKEEP,
                                                      hamilton)
from ecological_models.camp_fire_warmth_at_home import world as warmth_world

STAGES = ("evolve", "judge")
DATA = Path(__file__).parent / "data"
REGISTERED = Path(__file__).with_name("registered_hash.txt")   # the hash of the code as registered (PREREG.md)
LOOK_RANGE = 3                                 # how far a predator looks for a camp: as in every earlier run
COST = 1.4 * 1.5 ** (3 / 4)                    # 1.8976 times the warmth a helper gives itself: the level test's cost
PRICE = COST * G0                              # the same in energy per step, for a fuel trait of 1
STARTS = (0.0, 1.0)
SEEDS = 20                                     # runs per arm and start
STEPS, EVERY = 1_000_000, 5_000                # as in camp_fire_random_birth_length; 200 rows
SWITCH, TENTH = 200_000, 0.1                   # fewer fuel mutations: a tenth of the chance, after this step (the
#                                                length of the runs of camp_fire_fixed_following; row 40 is its last)
TESTED = "following held fixed at 1, newcomers hunt at home"
FIRE, BIRTH = TESTED + ", random fire", TESTED + ", random birth"      # its two control worlds
FEWER = ", a tenth of the fuel mutations from step 200,001"
BIRTH_FEWER, TESTED_FEWER, FIRE_FEWER = BIRTH + FEWER, TESTED + FEWER, FIRE + FEWER
STILL = "no moves (following held fixed at 0)"
STILL_BIRTH = STILL + ", random birth"
BIRTH_START = BIRTH + ", a tenth of the fuel mutations from the start"
# An arm: what becomes of a mover's ground, the fire, where newborns start, whether following can evolve, the trait
# for following at the start, the step after which the chance of a fuel mutation changes, and the factor it then has.
ARMS = {TESTED: (SELF, OWN, OWN, False, 1.0, SWITCH, 1.0),
        FIRE: (SELF, RANDOM_CAMP, OWN, False, 1.0, SWITCH, 1.0),
        BIRTH: (SELF, OWN, RANDOM_CAMP, False, 1.0, SWITCH, 1.0),
        BIRTH_FEWER: (SELF, OWN, RANDOM_CAMP, False, 1.0, SWITCH, TENTH),
        TESTED_FEWER: (SELF, OWN, OWN, False, 1.0, SWITCH, TENTH),
        FIRE_FEWER: (SELF, RANDOM_CAMP, OWN, False, 1.0, SWITCH, TENTH),
        STILL_BIRTH: (SELF, OWN, RANDOM_CAMP, False, 0.0, SWITCH, 1.0),
        STILL: (SELF, OWN, OWN, False, 0.0, SWITCH, 1.0),
        BIRTH_START: (SELF, OWN, RANDOM_CAMP, False, 1.0, 0, TENTH)}
FIFTHS = 5                                     # a run is also read fifth by fifth
KEPT, LOST, NEED = 0.25, 0.15, 18              # the screen's bars; 18 of 20 runs is the screen's share of 9 in 10
P_BAR, GAP = 0.01, 0.10                        # a difference in fuel between arms counts if p < 0.01 and it is at
#                                                least 0.10
STEP = 0.05                                    # a change of fuel within the runs of an arm counts from 0.05 on, and
#                                                so does a difference between the means of two arms
MIN_STEPS, MIN_SPREAD = 1_000_000, 1e-6        # a slope needs this many predator-steps and this variance of fuel
#                                                (the variance within a step, averaged over the predator-steps)
BASE = 7_200_000                               # seed block of the registered runs (the tests' dry run has its own)
WORKERS = 30
ARM_FIELDS = ("fuel", "fuel early", "fuel third fifth", "fuel last fifth", "move", "never", "camp_mates", "r",
              "sorting", "warmth", "below_ceiling", "predators", "births", *EXTRA)
NEEDED = ("predators", "fuel", "move", "moves", "turned_away", "warmer", "open_warmer", "closed", "largest",
          "born_away")
WINDOWS = {"early": "fuel early", "second half": "fuel", "third fifth": "fuel third fifth",
           "last fifth": "fuel last fifth"}    # a window: the key of a run's mean fuel over it
MUTATED = ("births up to the switch", "fuel mutations up to the switch", "births after the switch",
           "fuel mutations after the switch")  # a run's births and the fuel mutations drawn at them, per phase
SIGMAS, SLACK = 6, 3                           # the fuel mutations drawn may differ from the number to expect by this
#                                                many binomial standard errors, and 3 (see `drawn_agrees`)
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
STAYS = "in the tested setting helping is kept"
FIRE_LOST = "with a random fire helping is lost"
BIRTH_ABOVE = "with random birth fuel is above the bar for lost in 18 of 20 runs from each start"
HIGHER = "fuel higher with random birth than with a random fire"
TEST_A = "A: with random birth, a tenth of the fuel mutations from step 200,001"
A_LOST = "with a tenth of the fuel mutations helping is lost"
A_LOWER = "fuel lower with a tenth of the fuel mutations than at the usual rate, with random birth"
A_CONTRAST = "the tested setting keeps helping with a tenth of the fuel mutations"
A_ABOVE = "with a tenth of the fuel mutations fuel is above the bar for lost in 18 of 20 runs from each start"
A_NEAR = "with a tenth of the fuel mutations mean fuel is less than 0.05 below that at the usual rate"
A_SETTLED = "with a tenth of the fuel mutations fuel over the last fifth is less than 0.05 below the third fifth's"
TEST_B = "B: with random birth, no moves"
B_LOST = "with no moves helping is lost"
B_LOWER = "fuel lower with no moves than with moves, with random birth"
B_CONTRAST = "with no moves and newborns near their mother helping is kept"
B_ABOVE = "with no moves fuel is above the bar for lost in 18 of 20 runs from each start"
B_NEAR = "with no moves mean fuel is less than 0.05 below that with moves"
TESTED_LOWER = "fuel lower with a tenth of the fuel mutations than at the usual rate, in the tested setting"
FEWER_HIGHER = "fuel higher with random birth than with a random fire, both with a tenth of the fuel mutations"
KEPT_RUNS, LOST_RUNS, ABOVE_RUNS = "kept runs from 0 and 1", "lost runs from 0 and 1", "runs above the bar for lost"
FALL = "change of fuel from rows 21 to 40 to the second half"
SETTLE = "change of fuel from the third fifth to the last fifth"
NEAR = "mean fuel against that with random birth at the usual rate"
RATES = "rate of moves from 0 and 1"
VERDICTS = {("LOST", "LOST"): "BOTH", ("LOST", "HOLDS"): "SUPPLY", ("HOLDS", "LOST"): "MOVES",
            ("HOLDS", "HOLDS"): "NEITHER"}     # the outcomes of tests A and B: the verdict


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


need(SWITCH == STEPS // 5 and SWITCH % EVERY == 0, "the switch is not at the end of the early window")


def settings_of(arm):
    """What becomes of a mover's ground, the fire, where newborns start, whether following can evolve, the trait for
    following at the start, the step after which the chance of a fuel mutation changes, and its factor from then."""
    return ARMS[arm]


def experiment_hash():
    """One hash over what decides the result: the six worlds, this file and the launcher."""
    files = (screen_world.__file__, moves_world.__file__, home_world.__file__, warmth_world.__file__,
             fixed_world.__file__, cause_world.__file__, __file__, Path(__file__).with_name("run_all.sh"))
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
    simulate(0, G0, 0, 3, PLACES, PLACES, 0.001, True, OWN, OWN, 0.0, False, True, True, SELF, HERE, 0.5, 1000, 1000,
             500, 0.5)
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
    counted from 0. Of 200 rows: `early` is rows 21 to 40 (the second half of a run of 200,000 steps; the last rows
    before the switch); `second half` is rows 101 to 200; `third fifth` is rows 81 to 120; `last fifth` is rows 161
    to 200. Besides: the five fifths of the run, in order."""
    need(total > 0 and total % 10 == 0, "the rows of a run do not divide into tenths")
    fifths = [(i * total // FIFTHS, (i + 1) * total // FIFTHS) for i in range(FIFTHS)]
    named = {"early": (total // 10, total // 5), "second half": (total // 2, total), "third fifth": fifths[2],
             "last fifth": fifths[-1]}
    return named, fifths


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
    windows and the fifths, the two tallies over all of it, and its births and fuel mutations per phase.
    Died out: the number of predators fell below two at some step of the run, the last one included; the world then
    stops filling rows. Rows: the rows from the first on that have a value in every NEEDED column.
    Sums: per state the sums of SUMS; camp sums: per state and class of camp the sums of CAMP_SUMS. Faults: what the
    world's own recount found wrong (it must be 0)."""
    arm, start_fuel, s = job
    began, seed = time.process_time(), seed_of(arm, start_fuel, s)
    home, fire, birth, follow, start_move, switch, factor = settings_of(arm)
    rows, sums, camp_sums, faults, mutated = simulate(seed, PRICE, 0, LOOK_RANGE, PLACES, PLACES, 0.0, False, fire,
                                                      birth, start_fuel, False, True, follow, home, HERE, start_move,
                                                      STEPS, EVERY, switch, factor)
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
            **dict(zip(MUTATED, mutated.ravel().tolist())),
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
    newcomer keep hunting at home, so any share of guests is allowed where predators move.)"""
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
    follow, start_move = settings_of(r["arm"])[3:5]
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


def still_agrees(r):
    """Where the trait for following is 0, nobody moves: in every state no moves, no guests (a guest is a predator
    that hunts on another ground than its camp's, which takes a move) and the trait sums to 0, exactly; and in no
    row a move or a predator turned away at a full camp (a predator with the trait at 0 never looks). An arm with
    moves passes."""
    if settings_of(r["arm"])[4] != 0:
        return True
    sums = [dict(zip(SUMS, r["sums"][state])) for state in STATES]
    if any(s[name] != 0 for s in sums for name in ("moves", "guest", "with_guest", "move", "with_move")):
        return False
    return not r["rows"] or (r["most moves"] == 0 and r["most turned away"] == 0)


def drawn_agrees(drawn, births, chance):
    """Is a number of fuel mutations what `births` births with this chance each allow? At least 0 and at most the
    births, and no further from the number to expect than SIGMAS binomial standard errors and SLACK. A check against
    a gross error, not a measurement of the rate: at the births of a registered run the one registered chance cannot
    pass for the other (a tenth, or ten times), while a chance a few per cent off would pass; the slack makes it
    unlikely that a phase with few births (a run that died out) is refused by chance."""
    return 0 <= drawn <= births and abs(drawn - chance * births) <= SIGMAS * math.sqrt(
        births * chance * (1 - chance)) + SLACK


def mutations_agree(r):
    """Are a run's births and fuel mutations what its arm allows? The four counts are whole numbers, not below 0; the
    births of the two phases together are the births of the first tally, exactly; an arm whose chance changes from
    the start has no births before the switch; a run that did not die out has births in the phases that its arm has;
    a run that died out before its switch (fewer rows than the switch has) has no births after it; and in each phase
    the fuel mutations drawn are what the births and the chance of that phase allow (drawn_agrees): MUTATION up to
    the switch, MUTATION times the arm's factor after it. What this cannot see: a birth counted in the other phase
    where the run passed its switch (the tests check the step of the switch on short runs)."""
    switch, factor = settings_of(r["arm"])[5:]
    counts = [r.get(key) for key in MUTATED]
    if not all(isinstance(v, (int, float)) and math.isfinite(v) and float(v).is_integer() and v >= 0
               for v in counts):
        return False
    before, drawn_before, after, drawn_after = counts
    if before + after != sum(r["sums"][state][SUMS.index("births")] for state in STATES):
        return False
    if (switch == 0 and before != 0) or (not r["died out"] and (after == 0 or (switch > 0 and before == 0))):
        return False
    if r["died out"] and r["rows"] < switch // EVERY and after != 0:       # it stopped at or before the switch
        return False
    return drawn_agrees(drawn_before, before, MUTATION) and drawn_agrees(drawn_after, after, MUTATION * factor)


def check_run(r):
    """One run on file: it died out if and only if it lacks rows, and has no values after its last row; its summary
    agrees with its rows over time (series_agree), its two tallies with each other (tallies_agree), its guests and
    outsiders with its arm (statuses_agree), its trait for following with its arm (following_agrees, still_agrees)
    and its births and fuel mutations with its arm (mutations_agree); the world's own recount found nothing wrong; a
    run that did not die out has its fuel over every window; and no camp had more than 14 members at any moment."""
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
    need(still_agrees(r), "a run without following has moves or guests")
    need(mutations_agree(r), "a run's births and fuel mutations are not what its arm allows")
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


def near(runs, reference, key="fuel"):
    """Is the mean of `key` over the runs less than STEP below its mean over the runs `reference` (another arm, the
    same start)? Over the runs that did not die out; with fewer than NEED of them on a side nothing holds."""
    a, b = values_of(runs, key), values_of(reference, key)
    out = {"runs": [len(a), len(b)], "mean": mean_of(a), "mean of the reference": mean_of(b),
           "difference": float("nan"), "holds": False}
    if min(len(a), len(b)) < NEED:
        return out
    out["difference"] = out["mean"] - out["mean of the reference"]
    out["holds"] = bool(out["difference"] > -STEP)
    return out


def change_of(runs, before, after):
    """How the fuel of the same runs changed from one window to a later one (`before`, `after`: the keys of a run's
    mean fuel over them), over the runs that did not die out: the two means, their difference (`change`: the mean
    over the runs of the later window less the earlier one), and a paired test each way (Wilcoxon signed-rank test on
    the differences per run, one-sided, normal approximation with correction for ties and continuity; runs without a
    difference are left out of it, and it is made only if at least NEED runs have a difference). A fall is shown
    with p below P_BAR and a mean fall of at least STEP; a rise likewise. `holds`: the mean fuel fell by less than
    STEP (or rose); the mean is over every run that did not die out, those without a difference included. With fewer
    than NEED runs that did not die out nothing is tested and nothing holds."""
    pairs = [(r[before], r[after]) for r in runs
             if not r["died out"] and math.isfinite(r[before]) and math.isfinite(r[after])]
    d = [late - early for early, late in pairs]
    out = {"runs": len(d), "mean before": mean_of([early for early, _ in pairs]),
           "mean after": mean_of([late for _, late in pairs]), "change": mean_of(d), "p of a fall": float("nan"),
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


def near_each_start(runs, arm, reference):
    """`near` on fuel over the second half from each start, an arm against another, and whether both starts hold."""
    out = {f"from {int(st)}": near(runs[arm, st], runs[reference, st]) for st in STARTS}
    return {**out, "holds": all(v["holds"] for v in out.values())}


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


def mutations_of(runs):
    """The births and the fuel mutations drawn at them, per phase, added up over the runs that did not die out, and
    the share of the births with a mutation drawn."""
    lasting = [r for r in runs if not r["died out"]]
    total = {key: float(sum(r[key] for r in lasting)) for key in MUTATED}
    return {**total, "share up to the switch": over(total[MUTATED[1]], total[MUTATED[0]]),
            "share after the switch": over(total[MUTATED[3]], total[MUTATED[2]])}


def slopes_of(sums):
    """What goes together with a predator's own fuel, from the sums of one state (in the order of SUMS). Each slope
    is the change per unit of fuel trait among predators that take a turn in the same step (world.py): `food` in the
    energy per step that a predator can expect from its hunt, `food as caught` in the energy per step it caught,
    `warmth` in the energy per step that it is saved, `members` in the members of its camp, `hunters` in the
    predators that hunt on its ground, `guest` in the chance that it hunts on another ground than its camp's,
    `births` and `deaths` per step, `arrivals` in the predators that moved into its camp in the step before less
    those that moved out (itself not counted), `following` in its trait for following. `food and warmth` adds the
    first and the third; `net` is that less the fuel's cost; `births less deaths` is the slope of births less that
    of deaths. Every slope in energy is also given as a multiple of the fuel's cost (`... / cost`). `spread` is the
    variance of fuel within a step, averaged over the predator-steps. No slope with fewer than MIN_STEPS
    predator-steps or with a spread below MIN_SPREAD. Besides, as plain averages over the predator-steps: the
    members of a predator's camp, the hunters on its ground, the share of guests, the warmth and the trait for
    following."""
    s = dict(zip(SUMS, sums))
    n, nan = s["steps"], float("nan")
    out = {"steps": n, "fuel": over(s["fuel"], n), "spread": over(s["spread"], n),
           "members around a predator": over(s["members"], n), "hunters on its ground": over(s["hunters"], n),
           "share of guests": over(s["guest"], n), "warmth per step": over(s["saved"], n),
           "trait for following": over(s["move"], n),
           **{name: nan for name in SLOPES}, "food and warmth": nan, "net": nan, "births less deaths": nan}
    if n >= MIN_STEPS and out["spread"] >= MIN_SPREAD:
        out.update({name: s["with_" + measure] / s["spread"] for name, measure in SLOPES.items()})
        out["food and warmth"] = out["food"] + out["warmth"]
        out["net"] = out["food and warmth"] - PRICE
        out["births less deaths"] = out["births"] - out["deaths"]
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
    21 to 40), `second half` (rows 101 to 200), `third fifth` (rows 81 to 120) and `last fifth` (rows 161 to 200).
    The slopes and the camps are over all steps of the runs (in an arm whose chance of a fuel mutation changes at
    step 200,001 that takes the steps before and after the change together)."""
    runs = arms_of(ev)
    need(all(len(runs[key]) == SEEDS for key in runs), "runs are missing")
    groups = {"both starts": lambda arm: both_starts(runs, arm),
              **{f"from {int(st)}": (lambda arm, st=st: runs[arm, st]) for st in STARTS}}
    each = {arm: [f"from {int(st)}" for st in STARTS] for arm in ARMS}
    return {KEPT_RUNS: {window: {arm: kept_of(runs, arm, key) for arm in ARMS} for window, key in WINDOWS.items()},
            LOST_RUNS: {window: {arm: lost_of(runs, arm, key) for arm in ARMS} for window, key in WINDOWS.items()},
            ABOVE_RUNS: {window: {arm: above_of(runs, arm, key) for arm in ARMS} for window, key in WINDOWS.items()},
            FALL: {arm: {name: change_of(groups[name](arm), "fuel early", "fuel") for name in each[arm]}
                   for arm in ARMS},
            SETTLE: {arm: {name: change_of(groups[name](arm), "fuel third fifth", "fuel last fifth")
                           for name in each[arm]} for arm in ARMS},
            HIGHER: from_each_start(runs, FIRE, BIRTH),
            A_LOWER: from_each_start(runs, BIRTH_FEWER, BIRTH),
            B_LOWER: from_each_start(runs, STILL_BIRTH, BIRTH),
            TESTED_LOWER: from_each_start(runs, TESTED_FEWER, TESTED),
            FEWER_HIGHER: from_each_start(runs, FIRE_FEWER, BIRTH_FEWER),
            NEAR: {arm: near_each_start(runs, arm, BIRTH) for arm in (BIRTH_FEWER, STILL_BIRTH, BIRTH_START)},
            RATES: {arm: rates_of(runs, arm) for arm in ARMS},
            "fifth by fifth": {f"{arm}, from {int(st)}": fifths_of(runs[arm, st]) for arm, st in runs},
            "births and fuel mutations": {arm: {name: mutations_of(group(arm)) for name, group in groups.items()}
                                          for arm in ARMS},
            "slopes, runs pooled": {arm: {name: {state: slopes_of(pooled(group(arm), state)) for state in STATES}
                                          for name, group in groups.items()} for arm in ARMS},
            "camps, runs pooled": {arm: {state: camps_of(both_starts(runs, arm), state) for state in STATES}
                                   for arm in ARMS},
            "died out": {f"{arm}, from {int(st)}": sum(r["died out"] for r in runs[arm, st]) for arm, st in runs},
            "measures": {arm: {name: {k: mean_of(values_of(group(arm), k)) for k in ARM_FIELDS}
                               for name, group in groups.items()} for arm in ARMS},
            "mean fuel": {window: {f"{arm}, from {int(st)}": mean_of(values_of(runs[arm, st], key))
                                   for arm, st in runs} for window, key in WINDOWS.items()}}


def outcome_of(lost, holds):
    """The outcome of a test from its parts: LOST if every part of `lost` holds, HOLDS if every part of `holds`
    holds, UNDECIDED otherwise (the two cannot both hold: one needs NEED runs of 20 at or below the bar for lost
    from each start, the other NEED runs above it)."""
    return "LOST" if all(lost) else "HOLDS" if all(holds) else "UNDECIDED"


def tests_of(table):
    """The registered tests, from the table; all read the second half of the runs (rows 101 to 200), test A's part
    on a fall still under way also the third and the last fifth.
    Reference, at the usual rate of fuel mutations: in the tested setting helping is kept; with a random fire it is
    lost; with random birth fuel is above the bar for lost in at least NEED runs from each start, and higher than
    with a random fire from each start.
    Test A, a tenth of the fuel mutations with random birth. LOST: helping is lost (at least NEED runs from each
    start), fuel is lower than with random birth at the usual rate from each start, and the tested setting keeps
    helping with a tenth of the fuel mutations. HOLDS: fuel is above the bar for lost in at least NEED runs from
    each start, from each start its mean is less than STEP below that at the usual rate, and from each start its
    mean over the last fifth is less than STEP below that over the third fifth of the same runs.
    Test B, no moves with random birth. LOST: helping is lost, fuel is lower than with random birth and moves from
    each start, and with no moves and newborns near their mother helping is kept. HOLDS: fuel is above the bar for
    lost in at least NEED runs from each start and from each start its mean is less than STEP below that with
    moves."""
    kept, lost, above = (table[name]["second half"] for name in (KEPT_RUNS, LOST_RUNS, ABOVE_RUNS))
    reference = {STAYS: min(kept[TESTED]) >= NEED, FIRE_LOST: min(lost[FIRE]) >= NEED,
                 BIRTH_ABOVE: min(above[BIRTH]) >= NEED, HIGHER: table[HIGHER]["shown"]}
    settle = table[SETTLE][BIRTH_FEWER]
    a = {A_LOST: min(lost[BIRTH_FEWER]) >= NEED, A_LOWER: table[A_LOWER]["shown"],
         A_CONTRAST: min(kept[TESTED_FEWER]) >= NEED, A_ABOVE: min(above[BIRTH_FEWER]) >= NEED,
         A_NEAR: table[NEAR][BIRTH_FEWER]["holds"],
         A_SETTLED: all(settle[f"from {int(st)}"]["holds"] for st in STARTS)}
    b = {B_LOST: min(lost[STILL_BIRTH]) >= NEED, B_LOWER: table[B_LOWER]["shown"],
         B_CONTRAST: min(kept[STILL]) >= NEED, B_ABOVE: min(above[STILL_BIRTH]) >= NEED,
         B_NEAR: table[NEAR][STILL_BIRTH]["holds"]}
    return {"reference": {**reference, "holds": all(reference.values()),
                          "kept runs in the tested setting, from 0 and 1": kept[TESTED],
                          "lost runs with a random fire, from 0 and 1": lost[FIRE],
                          "runs above the bar for lost with random birth, from 0 and 1": above[BIRTH]},
            TEST_A: {**a, "outcome": outcome_of((a[A_LOST], a[A_LOWER], a[A_CONTRAST]),
                                                (a[A_ABOVE], a[A_NEAR], a[A_SETTLED])),
                     "lost runs, from 0 and 1": lost[BIRTH_FEWER],
                     "runs above the bar for lost, from 0 and 1": above[BIRTH_FEWER],
                     "kept runs in the tested setting with a tenth of the fuel mutations, from 0 and 1":
                         kept[TESTED_FEWER],
                     "mean fuel less that at the usual rate, from 0 and 1":
                         [table[NEAR][BIRTH_FEWER][f"from {int(st)}"]["difference"] for st in STARTS],
                     "change of fuel from the third fifth to the last fifth, from 0 and 1":
                         [settle[f"from {int(st)}"]["change"] for st in STARTS]},
            TEST_B: {**b, "outcome": outcome_of((b[B_LOST], b[B_LOWER], b[B_CONTRAST]), (b[B_ABOVE], b[B_NEAR])),
                     "lost runs, from 0 and 1": lost[STILL_BIRTH],
                     "runs above the bar for lost, from 0 and 1": above[STILL_BIRTH],
                     "kept runs with no moves and newborns near their mother, from 0 and 1": kept[STILL],
                     "mean fuel less that with moves, from 0 and 1":
                         [table[NEAR][STILL_BIRTH][f"from {int(st)}"]["difference"] for st in STARTS]}}


def verdict_of(tests):
    """INVALID if the reference fails. Else from the outcomes of tests A and B: BOTH (with a tenth of the fuel
    mutations helping is lost, and with no moves it is lost), SUPPLY (lost with a tenth of the fuel mutations, holds
    with no moves), MOVES (holds with a tenth of the fuel mutations, lost with no moves), NEITHER (holds in both),
    and UNDECIDED if either test is undecided."""
    if not tests["reference"]["holds"]:
        return "INVALID: the reference does not hold"
    return VERDICTS.get((tests[TEST_A]["outcome"], tests[TEST_B]["outcome"]), "UNDECIDED")


def sign_of(table, arm, key):
    """Does more own fuel go with less of `key` in an arm? For its runs from both starts together: the slope of
    `key` on own fuel is below 0 in every state that has a slope, and at least one state has one."""
    slopes = {state: table["slopes, runs pooled"][arm]["both starts"][state][key] for state in STATES}
    valued = [v for v in slopes.values() if math.isfinite(v)]
    return {"holds": bool(valued) and all(v < 0 for v in valued), "slope per state": slopes}


def seconds_of(table):
    """The registered tests outside the verdict."""
    kept, lost = table[KEPT_RUNS]["second half"], table[LOST_RUNS]["second half"]

    def fallen(arm):
        found = [table[FALL][arm][f"from {int(st)}"] for st in STARTS]
        return {"holds": all(x["fall shown"] for x in found), "change from 0 and 1": [x["change"] for x in found],
                "p of a fall from 0 and 1": [x["p of a fall"] for x in found]}

    return {"with a tenth of the fuel mutations the three checks of the test before hold":
                {"holds": min(kept[TESTED_FEWER]) >= NEED and min(lost[FIRE_FEWER]) >= NEED
                          and min(lost[BIRTH_FEWER]) >= NEED,
                 "kept runs in the tested setting, from 0 and 1": kept[TESTED_FEWER],
                 "lost runs with a random fire, from 0 and 1": lost[FIRE_FEWER],
                 "lost runs with random birth, from 0 and 1": lost[BIRTH_FEWER]},
            "with random birth and a tenth of the fuel mutations a fall of fuel is shown": fallen(BIRTH_FEWER),
            "in the tested setting with a tenth of the fuel mutations a fall of fuel is shown": fallen(TESTED_FEWER),
            "with random birth and a tenth of the fuel mutations from the start helping is lost":
                {"holds": min(lost[BIRTH_START]) >= NEED, LOST_RUNS: lost[BIRTH_START],
                 KEPT_RUNS: kept[BIRTH_START]},
            "with random birth more own fuel goes with a lower balance of energy":
                sign_of(table, BIRTH, "net / cost"),
            "with random birth more own fuel goes with fewer births less deaths":
                sign_of(table, BIRTH, "births less deaths")}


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
        drawn = table["births and fuel mutations"][arm]["both starts"]
        print(f"{arm}: second half: kept", table[KEPT_RUNS]["second half"][arm], "lost",
              table[LOST_RUNS]["second half"][arm], f"fuel {m['fuel']:.3f}",
              f"moves per 1000 {1000 * m['moves']:.3f}", f"predators {m['predators']:.0f}", f"r {m['r']:.4f}",
              f"fuel mutations per 1000 births, up to the switch {1000 * drawn['share up to the switch']:.3f}",
              f"after it {1000 * drawn['share after the switch']:.3f}")
        for st in STARTS:
            f = table["fifth by fifth"][f"{arm}, from {int(st)}"]
            c = table[FALL][arm][f"from {int(st)}"]
            print(f"   from {int(st)}: fuel per fifth", [round(v, 3) for v in f["mean fuel"]], "kept", f["kept"],
                  "lost", f["lost"], f"rows 21-40 {c['mean before']:.3f} second half {c['mean after']:.3f}",
                  f"change {c['change']:.3f}")
            s = table["slopes, runs pooled"][arm][f"from {int(st)}"]
            print("      net slope in fuel's costs, rare / between / common:",
                  [round(s[state]["net / cost"], 3) for state in STATES])


if __name__ == "__main__":
    need(len(sys.argv) == 2 and sys.argv[1] in STAGES, f"name one stage: {', '.join(STAGES)}")
    {"evolve": evolve, "judge": judge}[sys.argv[1]]()
