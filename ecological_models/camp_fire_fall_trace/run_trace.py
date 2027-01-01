"""The registered measurement, stage by stage (PREREG.md). From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_fall_trace.run_trace <stage>

Stages, in this order: evolve, judge. A stage refuses to start if the code is not the registered code, before the
earlier stage is complete, or if it was started before (one run only, also after an interruption: the marker
<stage>.started is made once and stays). Output goes to data/ here. The registered run is started with run_all.sh,
which runs the tests first.

No rule of the world is new. Two settings of camp_fire_random_birth_cause are run again, with a record of descent
added that only watches (world.py here): newborns in a random camp at the usual rate of fuel mutations, and the same
with a tenth of the fuel mutations from the start. In both, the fuel brought kept falling from the bar for kept to
the bar for lost and rising again, less often with a tenth. The question: what is a fall made of, and do low-fuel
mutants of helpers leave more descendants than newborns whose fuel did not change? Two settings are run beside them
for the second question only: newborns near their mother (where helping was kept), and a fire that warms a random
camp (there the fire a predator's fuel makes warms a camp drawn at random and the predator keeps only the warmth it
gives itself, about half of what the fuel costs it; a low-fuel mutant is expected to gain: the check of the method).
"""

import hashlib
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.camp_fire_fall_trace import world as trace_world
from ecological_models.camp_fire_fall_trace.world import HERE, LOW, SELF, SUMS, simulate
from ecological_models.camp_fire_fixed_following import world as fixed_world
from ecological_models.camp_fire_food_at_home import world as home_world
from ecological_models.camp_fire_random_moves import world as moves_world
from ecological_models.camp_fire_screen import world as screen_world
from ecological_models.camp_fire_screen.world import G0, MUTATION, OWN, PLACES, RANDOM_CAMP
from ecological_models.camp_fire_warmth_at_home import world as warmth_world

STAGES = ("evolve", "judge")
DATA = Path(__file__).parent / "data"
REGISTERED = Path(__file__).with_name("registered_hash.txt")   # the hash of the code as registered (PREREG.md)
LOOK_RANGE = 3                                 # how far a predator looks for a camp: as in every earlier run
COST = 1.4 * 1.5 ** (3 / 4)                    # 1.8976 times the warmth a helper gives itself: the level test's cost
PRICE = COST * G0                              # the same in energy per step, for a fuel trait of 1
EVERY = 5_000                                  # a row every 5,000 steps, as in camp_fire_random_birth_cause
LONG, FROM = 1_000_000, 200_000                # the long runs (200 rows), read after step 200,000 (as that module)
TESTED = "following held fixed at 1, newcomers hunt at home"
USUAL = TESTED + ", random birth"
TENTH = USUAL + ", a tenth of the fuel mutations from the start"
FIRE = TESTED + ", random fire, everybody starts with fuel 0.5"
# An arm: the fire, where newborns start, the factor on the chance of a fuel mutation (from step 1), the fuel of
# everybody at the start (one value per kind of run), the runs per start, the steps of a run, and the step after
# which it is read.
ARMS = {USUAL: (OWN, RANDOM_CAMP, 1.0, (0.0, 1.0), 40, LONG, FROM),
        TENTH: (OWN, RANDOM_CAMP, 0.1, (0.0, 1.0), 100, LONG, FROM),       # a tenth has fewer falls per run
        TESTED: (OWN, OWN, 1.0, (0.0, 1.0), 20, LONG, FROM),               # beside test B: newborns near their mother
        FIRE: (RANDOM_CAMP, OWN, 1.0, (0.5,), 400, 20_000, 0)}             # the check of the method: short runs
JUDGED = (USUAL, TENTH)                        # the arms of the verdict
HIGH = 0.25                                    # the screen's bar for kept; LOW (0.15, world.py) is its bar for lost
HORIZONS = (1_000, 2_000, 5_000, 10_000, 20_000)       # descendants are counted this many steps after a line starts
READ = 5_000                                   # the horizon of the registered test (one row; about 38 lifetimes)
BIG = 20                                       # a line counts as large from this many living descendants (reported)
CLASSES = ("low from a helper", "low from between", "low from low", "helper from low",
           "lower helper from a helper", "higher helper from a helper", "other")
MEANS = ("at most 0.15", "between", "0.25 to 0.35", "0.35 to 0.45", "0.45 or more")    # mean fuel of all predators
MEAN_EDGES = (0.35, 0.45)                      # the edges above HIGH
SHARE_EDGES = (0.02, 0.05, 0.10, 0.20, 0.50)   # the share of predators that bring at most LOW: at most each, or more
UP = (2, 3, 4)                                 # the classes of mean fuel at HIGH or more: helping is up
RARE = 0.05                                    # low fuel is rare: at most this share of predators brings at most LOW
CELL = ("pairs", "descendants of the lines", "descendants of the twins", "lines alive", "twins alive",
        "lines large", "twins large")
MIN_FALLS, MIN_PAIRS = 30, 1_000               # an arm needs this many falls and pairs for a reading
MOST, FEW = 0.75, 0.25                         # test A: the share of falls made of new lines that counts as most, few
DOUBLE = 2.0                                   # test B: "the same" is an interval around 1 within a half and double
DRAWS, CHANCE_SEED = 10_000, 20_270_101        # the resamples of the runs for an interval, and their seed
LATE = 0.10                                    # at most this share of the runs of an arm and start may die out
CAP, SNAP_CAP = 200_000, 600_000               # room for fuel lines and twins, and for who is there at the rows
BASE = 7_300_000                               # seed block of the registered runs (the tests have their own)
WORKERS = 30
SIGMAS, SLACK = 6, 3                           # the fuel mutations drawn may differ from the number to expect by this
#                                                many binomial standard errors, and 3 (see `drawn_agrees`)
TIGHT = 1e-9                                   # the mean fuel of a row and that of its fuel lines: the same numbers,
#                                                added in another order (at most 2,016 of them)


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


need(READ in HORIZONS and all(a[5] % EVERY == 0 and a[6] % EVERY == 0 for a in ARMS.values()),
     "the windows do not fit the rows")


def settings_of(arm):
    """The fire, where newborns start, the factor on the chance of a fuel mutation, the fuel of everybody at the
    start per kind of run, the runs per start, the steps of a run and the step after which it is read."""
    return ARMS[arm]


def experiment_hash():
    """One hash over what decides the result: the six worlds, this file and the launcher."""
    files = (screen_world.__file__, moves_world.__file__, home_world.__file__, warmth_world.__file__,
             fixed_world.__file__, trace_world.__file__, __file__, Path(__file__).with_name("run_all.sh"))
    return hashlib.sha256(b"".join(Path(f).read_bytes() for f in files)).hexdigest()[:16]


def strict(x):
    """The same content with every number that has no value (nan, infinity) as null: the files are then plain JSON."""
    if isinstance(x, dict):
        return {k: strict(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [strict(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return float(x) if math.isfinite(x) else None
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


def summary(stage):
    return json.loads((DATA / f"{stage}.json").read_text())


def rows_of(stage):
    with (DATA / f"{stage}.jsonl").open() as file:
        return [json.loads(line) for line in file]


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


def run_world(seed, fire, birth, start_fuel, factor, steps, every, horizons, cap, snap_cap, ped_cap):
    """One run of the world of this module: hunting on the own ground, newcomers hunt at home, following held fixed
    at 1 for every predator, fuel evolving with MUTATION times `factor`; the fire and where newborns start as given."""
    return simulate(seed, PRICE, 0, LOOK_RANGE, PLACES, PLACES, 0.0, False, fire, birth, start_fuel, True, False,
                    SELF, HERE, 1.0, steps, every, 0, factor, np.array(horizons, np.int64), cap, snap_cap, ped_cap)


def spread(stage, work, jobs):
    """Runs the jobs on the workers, one line of output per job; returns the CPU-hours of the jobs."""
    run_world(0, OWN, RANDOM_CAMP, 0.5, 5.0, 1000, 500, (100, 200), 1000, 10000, 0)    # compile before the workers
    cpu = 0.0
    with Pool(WORKERS) as pool, (DATA / f"{stage}.jsonl").open("x") as file:
        for row in pool.imap_unordered(work, jobs):
            cpu += row["cpu seconds"]
            file.write(json.dumps(strict(row), allow_nan=False) + "\n")
            file.flush()
    return cpu / 3600


def seed_of(arm, start_fuel, s):
    return BASE + 10_000 * list(ARMS).index(arm) + 1_000 * settings_of(arm)[3].index(start_fuel) + s


def jobs_of():
    return [(arm, st, s) for arm in ARMS for s in range(settings_of(arm)[4]) for st in settings_of(arm)[3]]


def class_of(own, mother):
    """The class of a fuel line by its own fuel and its mother's (arrays): the index in CLASSES."""
    own, mother = np.asarray(own, float), np.asarray(mother, float)
    out = np.full(own.shape, 6)
    low, high = own <= LOW, own >= HIGH
    out[low & (mother >= HIGH)] = 0
    out[low & (mother > LOW) & (mother < HIGH)] = 1
    out[low & (mother <= LOW)] = 2
    out[high & (mother <= LOW)] = 3
    out[high & (mother >= HIGH) & (own < mother)] = 4
    out[high & (mother >= HIGH) & (own > mother)] = 5
    return out


def mean_class(mean):
    """The class of the mean fuel of all predators (arrays): the index in MEANS."""
    mean = np.asarray(mean, float)
    out = np.full(mean.shape, 1)
    out[mean <= LOW] = 0
    out[mean >= HIGH] = 2
    for edge in MEAN_EDGES:
        out[mean >= edge] += 1
    return out


def share_class(share):
    """The class of the share of predators that bring at most LOW (arrays): how many of SHARE_EDGES it is above."""
    share = np.asarray(share, float)
    out = np.zeros(share.shape, int)
    for edge in SHARE_EDGES:
        out[share > edge] += 1
    return out


def falls_of(fuel):
    """The falls in a run's fuel row by row. Helping is up from the first row at HIGH or more until the first row at
    LOW or less, and down from there until the next row at HIGH or more. A fall: `low`, the row at LOW or less that
    ends a time up; `high`, the last row at HIGH or more before it; `up`, the first row of that time up, or -1 when
    no row at LOW or less came before it (helping was then up from the start of the run). Rows count from 0; a row
    without a value ends the reading."""
    falls, state, up, high, seen_low = [], None, None, None, False
    for i, v in enumerate(fuel):
        if v is None or not math.isfinite(v):
            break
        if v >= HIGH:
            if state != "up":
                state, up = "up", (i if seen_low else -1)
            high = i
        elif v <= LOW:
            if state == "up":
                falls.append({"up": up, "high": high, "low": i})
            state, seen_low = "down", True
    return falls


def up_step_of(fall, every):
    """The step at which the time up of a fall began: the step of its first row, or 0 when helping was up from the
    start of the run."""
    return 0 if fall["up"] < 0 else (fall["up"] + 1) * every


def filled_rows(rows):
    """How many rows, from the first on, have a value for the predators and the fuel; and how many of the rows after
    those have any value at all (none should: the world fills a row whole, and stops when the predators die out)."""
    whole = np.isfinite(rows[:, :2]).all(axis=1)
    filled = len(rows) if whole.all() else int(np.argmin(whole))
    return filled, int((~np.isnan(rows[filled:])).any(axis=1).sum())


def record_of(out, steps, every, read_from, horizons):
    """What is kept of a run (see one_run). `out` is what the world returns."""
    rows, sums, _, faults, mutated, lines, twins, there, overflow, _, ended = out
    born, parent, fuel, mother, kind, mean, low, size = lines
    t_born, _, t_pair, t_size = twins
    first, ids, numbers = there
    total = steps // every
    filled, after = filled_rows(rows)
    fuel_rows = [round(float(v), 6) for v in rows[:filled, 1]] + [None] * (total - filled)
    predators, low_share, high_share, spread_rows, alive_lines, gap = [], [], [], [], [], 0.0
    for r in range(filled):
        f, k = fuel[ids[first[r]:first[r + 1]]], numbers[first[r]:first[r + 1]]
        n = int(k.sum())
        here = float((f * k).sum() / n)
        gap = max(gap, abs(here - float(rows[r, 1])), abs(n - float(rows[r, 0])))
        predators.append(n)
        low_share.append(round(float(k[f <= LOW].sum() / n), 6))
        high_share.append(round(float(k[f >= HIGH].sum() / n), 6))
        spread_rows.append(round(math.sqrt(float(((f - here) ** 2 * k).sum() / n)), 6))
        alive_lines.append(len(k))

    def entry_of(c):
        """The line at which the descent of line c came to low fuel: the first of the unbroken run of low lines
        that ends with c (line 0, if that run goes back to the start of the run)."""
        while parent[c] >= 0 and fuel[parent[c]] <= LOW:
            c = parent[c]
        return int(c)

    def low_lines(r):
        """Per entry: the predators of row r that bring at most LOW and descend from it without leaving low fuel."""
        found = {}
        for c, k in zip(ids[first[r]:first[r + 1]], numbers[first[r]:first[r + 1]]):
            if fuel[c] <= LOW:
                a = entry_of(c)
                found[a] = found.get(a, 0) + int(k)
        return found

    kinds = class_of(fuel, mother)                 # line 0 has no mother: it is "other", and is never counted
    falls = []
    for fall in falls_of(fuel_rows):
        at_low, at_high = low_lines(fall["low"]), low_lines(fall["high"])
        during = (born > up_step_of(fall, every)) & (born <= (fall["low"] + 1) * every)
        during[0] = False
        falls.append({**fall,
                      "predators": predators[fall["low"]], "low predators": sum(at_low.values()),
                      "predators at the last high row": predators[fall["high"]],
                      "low predators at the last high row": sum(at_high.values()),
                      "lines": [[int(born[a]), int(kind[a]), None if a == 0 else float(mother[a]),
                                 float(fuel[a]), k, at_high.get(a, 0)]         # the fuels as they are, not rounded
                                for a, k in sorted(at_low.items(), key=lambda x: (-x[1], x[0]))],
                      "fuel lines started while up": int(during.sum()),
                      "low mutants of helpers while up": int((during & (kinds == 0)).sum())})
    twin_of = np.full(len(born), -1)
    twin_of[t_pair[1:]] = np.arange(1, len(t_born))
    c = np.arange(1, len(born))
    read = born[c] > read_from
    cells = (kinds[c], mean_class(mean[c]), share_class(low[c]))
    shape = (len(CLASSES), len(MEANS), len(SHARE_EDGES) + 1)
    started = np.zeros(shape, int)
    np.add.at(started, tuple(x[read] for x in cells), 1)
    fates = np.zeros((*shape, len(horizons), len(CELL)), int)
    paired = twin_of[c] >= 0
    for j in range(len(horizons)):
        ok = read & paired
        ok[ok] = (size[c[ok], j] >= 0) & (t_size[twin_of[c[ok]], j] >= 0)
        mine, theirs = size[c[ok], j], t_size[twin_of[c[ok]], j]
        where = tuple(x[ok] for x in cells)
        for i, values in enumerate((np.ones(len(mine), int), mine, theirs, mine > 0, theirs > 0, mine >= BIG,
                                    theirs >= BIG)):
            np.add.at(fates[..., j, i], where, values.astype(int))
    late = t_born[1:] - born[t_pair[1:]]
    return {"died out": filled < total, "rows": filled, "values after the last row": after,
            "last step": int(ended[0]), "predators at the end": int(ended[1]), "faults": int(faults),
            "overflow": int(overflow), "fuel over time": fuel_rows, "predators over time": predators,
            "low share over time": low_share, "high share over time": high_share,
            "spread of fuel over time": spread_rows, "fuel lines alive over time": alive_lines,
            "largest gap between the rows and the fuel lines": gap,
            "fuel lines": len(born) - 1, "twins": len(t_born) - 1,
            "longest wait for a twin": int(late.max()) if len(late) else 0,
            "births": float(mutated[:, 0].sum()), "fuel mutations": float(mutated[:, 1].sum()),
            "births in the sums": float(sums[:, SUMS.index("births")].sum()),
            "falls": falls,
            "started": [[*(int(v) for v in at), int(started[at])] for at in zip(*np.nonzero(started))],
            "fates": [[*(int(v) for v in at), *(int(v) for v in fates[at])]
                      for at in zip(*np.nonzero(fates[..., 0]))]}


def one_run(job):
    """One run with the record of descent. On file: whether it died out (it lacks rows), its rows, the last step
    the world ran and the predators left then (the world's own count: it stops early only with fewer than two);
    per row the fuel (six decimals), the predators, the shares that bring at most LOW and at least HIGH,
    the spread of fuel (a standard deviation) and the fuel lines alive; its falls (falls_of), each with the
    predators and the low predators at its row `low` and at its row `high`, the fuel lines started during its time
    up (after the step it began, up to the step of its row `low`), how many of those are low mutants of helpers,
    and its lines: per entry into low fuel that has low predators at the row `low`, the step of the entry, the kind
    of mutation (0: low from the start of the run), the mother's fuel and the fuel at the entry (both as they are,
    not rounded), the low predators at the row `low` and those at the row `high`; `started`: per class of line, of
    mean fuel and of low share at its start, the fuel lines started after the step from which the arm is read;
    `fates`: per those classes and
    horizon, over those fuel lines that have a twin and whose descendants and whose twin's were counted then:
    the pairs, the descendants of the lines and of the twins, the lines and the twins with a descendant alive, and
    those with at least BIG."""
    arm, start_fuel, s = job
    began, seed = time.process_time(), seed_of(arm, start_fuel, s)
    fire, birth, factor, _, _, steps, read_from = settings_of(arm)
    out = run_world(seed, fire, birth, start_fuel, factor, steps, EVERY, HORIZONS, CAP, SNAP_CAP, 0)
    return {"arm": arm, "start": start_fuel, "s": s, "seed": seed, **record_of(out, steps, EVERY, read_from, HORIZONS),
            "cpu seconds": time.process_time() - began}


def evolve():
    code, began = start("evolve"), time.strftime("%F %T")
    jobs = jobs_of()
    finish("evolve", code, began, {"runs": len(jobs), "cpu hours": spread("evolve", one_run, jobs)})


def drawn_agrees(drawn, births, chance):
    """Is a number of fuel mutations what `births` births with this chance each allow? At least 0 and at most the
    births, and no further from the number to expect than SIGMAS binomial standard errors and SLACK. A check against
    a gross error (the one registered chance cannot pass for the other), not a measurement of the rate."""
    return 0 <= drawn <= births and abs(drawn - chance * births) <= SIGMAS * math.sqrt(
        births * chance * (1 - chance)) + SLACK


def new_share_of(fall):
    """The share of a fall's low predators (at its row `low`) whose descent came to low fuel after the fall's time
    up began: the lines of that fall with an entry after that step."""
    began = up_step_of(fall, EVERY)
    return sum(line[4] for line in fall["lines"] if line[0] > began) / fall["low predators"]


def check_run(r):
    """One run on file: it died out if and only if it lacks rows, and if and only if the world counted fewer than
    two predators at its end; its rows are those of the last step the world ran (all of them, or those before the
    step at which it stopped); it has no values after its last row; the world's own recount found nothing wrong
    and everything fitted in the tables; its series have one entry per row, with values in exactly the rows
    counted; the mean fuel and the number of predators of every row are those of its fuel lines; its falls are
    those of its fuel on file, and each fall has low predators, no more than predators, as many as its lines hold
    together and as many as the low share of its row says (also at its last high row), each line with at least
    one, an entry no later than the fall's row and a fuel of at most LOW, and a mother above LOW unless the line is
    low from the start of the run; its births are those of the sums and its fuel mutations what the births and the
    arm's chance allow; no more fuel lines than mutations, and at most 10 lines without a twin (the last of the
    run); every cell of `started` and of `fates` is there once, with whole numbers only, classes and a horizon
    that exist and no number below 0; the cells of `fates` hold pairs of lines started after the step from which
    the arm is read, no more than `started` has in that cell and no more than the same cell has at the horizon
    before, with no more lines alive than pairs or than descendants, no more large than alive, and BIG descendants
    for every large
    one."""
    steps = settings_of(r["arm"])[5]
    total = steps // EVERY
    need(r["died out"] == (r["rows"] < total) == (r["predators at the end"] < 2),
         "rows, dying out and the predators at the end do not agree in a run")
    need(1 <= r["last step"] <= steps and r["rows"] == (r["last step"] - r["died out"]) // EVERY
         and (r["died out"] or r["last step"] == steps), "a run's rows are not those of its last step")
    need(r["values after the last row"] == 0, "a run has values after a row without them")
    need(r["faults"] == 0, "a run's members, hunters, hearths or fuel lines do not add up")
    need(r["overflow"] == 0, "a run's record of descent did not fit")
    fuel = r["fuel over time"]
    need(len(fuel) == total and all(v is not None and math.isfinite(v) for v in fuel[:r["rows"]])
         and all(v is None for v in fuel[r["rows"]:]), "a run's fuel over time does not agree with its rows")
    for key in ("predators over time", "low share over time", "high share over time", "spread of fuel over time",
                "fuel lines alive over time"):
        need(len(r[key]) == r["rows"], "a run's series do not agree with its rows")
    need(r["largest gap between the rows and the fuel lines"] <= TIGHT, "a run's rows and fuel lines do not agree")
    need([(f["up"], f["high"], f["low"]) for f in r["falls"]]
         == [(f["up"], f["high"], f["low"]) for f in falls_of(fuel)], "a run's falls are not those of its fuel")
    for f in r["falls"]:
        need(0 < f["low predators"] <= f["predators"] == r["predators over time"][f["low"]],
             "a fall's low predators do not fit its row")
        need(f["low predators"] == sum(line[4] for line in f["lines"]), "a fall's lines do not add up")
        need(f["low predators"] == round(r["low share over time"][f["low"]] * f["predators"]),
             "a fall's low predators are not the low share of its row")
        need(f["predators at the last high row"] == r["predators over time"][f["high"]]
             and f["low predators at the last high row"] == round(r["low share over time"][f["high"]]
                                                                 * f["predators at the last high row"]),
             "a fall's low predators at the last high row are not the low share of that row")
        need(f["low predators at the last high row"] >= sum(line[5] for line in f["lines"]),
             "a fall's lines have more predators at the last high row than there were")
        need(0 <= f["low mutants of helpers while up"] <= f["fuel lines started while up"],
             "a fall's mutants do not add up")
        for step, kind, mother, own, at_low, at_high in f["lines"]:
            need(at_low >= 1 and at_high >= 0 and 0 <= step <= (f["low"] + 1) * EVERY and own <= LOW,
                 "a line of a fall is not a low line of its row")
            need((kind == 0 and step == 0 and mother is None) or (kind in (1, 2) and step >= 1 and mother > LOW),
                 "a line of a fall has no entry into low fuel")
    need(r["births"] == r["births in the sums"], "a run's births do not agree")
    need(drawn_agrees(r["fuel mutations"], r["births"], MUTATION * settings_of(r["arm"])[2]),
         "a run's fuel mutations are not what its arm allows")
    need(0 <= r["fuel lines"] - r["twins"] <= 10 and r["fuel lines"] <= r["fuel mutations"],
         "a run's fuel lines and twins do not add up")
    shape = (len(CLASSES), len(MEANS), len(SHARE_EDGES) + 1, len(HORIZONS))
    for x in r["started"]:
        need(len(x) == 4 and all(type(v) is int for v in x)
             and all(0 <= v < top for v, top in zip(x[:3], shape)) and x[3] > 0,
             "a cell of the lines started is not a cell")
    started = {tuple(x[:3]): x[3] for x in r["started"]}
    need(len(started) == len(r["started"]), "a cell of the lines started is there twice")
    need(sum(started.values()) <= r["fuel lines"], "a run has more lines started than lines")
    pairs = {}
    for x in r["fates"]:
        need(len(x) == 4 + len(CELL) and all(type(v) is int for v in x)
             and all(0 <= v < top for v, top in zip(x[:4], shape)) and min(x[4:]) >= 0,
             "a cell of fates is not a cell")
        need(tuple(x[:4]) not in pairs, "a cell of fates is there twice")
        cell = dict(zip(CELL, x[4:]))
        pairs[tuple(x[:4])] = cell["pairs"]
        need(0 < cell["pairs"] <= started.get(tuple(x[:3]), 0), "a cell of fates has pairs that were not started")
        need(cell["lines large"] <= cell["lines alive"] <= cell["pairs"]
             and cell["twins large"] <= cell["twins alive"] <= cell["pairs"]
             and cell["lines alive"] <= cell["descendants of the lines"]
             and cell["twins alive"] <= cell["descendants of the twins"]
             and BIG * cell["lines large"] <= cell["descendants of the lines"]
             and BIG * cell["twins large"] <= cell["descendants of the twins"], "a cell of fates does not add up")
    for (*at, j), k in pairs.items():              # a pair counted at a horizon was counted at every shorter one
        need(j == 0 or k <= pairs.get((*at, j - 1), 0), "a cell of fates has more pairs than at the horizon before")


def check_runs(ev):
    """The runs on file must be exactly the registered ones: every run once, with its own seed; and every run must
    pass check_run."""
    seen = sorted((r["arm"], r["start"], r["s"], r["seed"]) for r in ev)
    need(seen == sorted((*job, seed_of(*job)) for job in jobs_of()), "the runs on file are not the registered ones")
    for r in ev:
        check_run(r)


def runs_of(ev, arm):
    """The runs of an arm that did not die out, in a fixed order: by start, then by number."""
    return sorted((r for r in ev if r["arm"] == arm and not r["died out"]), key=lambda r: (r["start"], r["s"]))


def interval(tops, bottoms, starts, seed):
    """A 95% interval for sum(tops) / sum(bottoms) over runs, by resampling the runs of each start with replacement
    (DRAWS times, with a fixed seed): the 2.5th and the 97.5th percentile of the resampled ratios. A resample whose
    bottom is 0 has no ratio; with any such resample there is no interval (nan, nan)."""
    tops, bottoms, starts = np.asarray(tops, float), np.asarray(bottoms, float), np.asarray(starts)
    rng = np.random.default_rng(seed)
    top, bottom = np.zeros(DRAWS), np.zeros(DRAWS)
    for st in sorted(set(starts.tolist())):
        at = np.nonzero(starts == st)[0]
        drawn = at[rng.integers(0, len(at), (DRAWS, len(at)))]
        top += tops[drawn].sum(axis=1)
        bottom += bottoms[drawn].sum(axis=1)
    if (bottom <= 0).any():
        return [float("nan"), float("nan")]
    return [float(v) for v in np.percentile(top / bottom, [2.5, 97.5])]


def read_falls(r):
    """The falls of a run that are read: those whose row `low` is after the step from which its arm is read."""
    return [f for f in r["falls"] if (f["low"] + 1) * EVERY > settings_of(r["arm"])[6]]


def test_a(runs):
    """Test A for the runs of an arm: what is a fall made of? Per fall, the share of its low predators whose descent
    came to low fuel after the fall's time up began (new lines). NEW: at least MOST of the falls have more than
    half of their low predators in new lines, and the interval of that share of falls is above a half. OLD: at most
    FEW, and the interval is below a half. BOTH: the interval lies between FEW and MOST (the ends included). They
    are tried in this order (a share of exactly MOST with an interval that ends there is NEW). Otherwise UNCLEAR.
    With fewer than MIN_FALLS falls, or without an interval: TOO FEW."""
    falls = [len(read_falls(r)) for r in runs]
    new = [sum(new_share_of(f) > 0.5 for f in read_falls(r)) for r in runs]
    out = {"falls": sum(falls), "falls made of new lines": sum(new), "share": float("nan"),
           "interval": [float("nan"), float("nan")], "outcome": "TOO FEW"}
    if out["falls"] < MIN_FALLS:
        return out
    out["share"] = out["falls made of new lines"] / out["falls"]
    out["interval"] = interval(new, falls, [r["start"] for r in runs], CHANCE_SEED)
    low, high = out["interval"]
    if not math.isfinite(low):
        return out
    if out["share"] >= MOST and low > 0.5:
        out["outcome"] = "NEW"
    elif out["share"] <= FEW and high < 0.5:
        out["outcome"] = "OLD"
    elif FEW <= low and high <= MOST:
        out["outcome"] = "BOTH"
    else:
        out["outcome"] = "UNCLEAR"
    return out


def cell_of(r, kinds, means, shares, horizon):
    """A run's fates summed over the cells named: the classes of line, of mean fuel and of low share (indexes), at
    one horizon (steps)."""
    total = np.zeros(len(CELL), int)
    j = HORIZONS.index(horizon)
    for x in r["fates"]:
        if x[0] in kinds and x[1] in means and x[2] in shares and x[3] == j:
            total += np.array(x[4:])
    return dict(zip(CELL, (int(v) for v in total)))


def ratio_of(runs, kinds, means, shares, horizon):
    """Over the runs: the descendants of the lines of the cells named, per descendant of their twins, with its
    interval; and the numbers behind it. Without a pair, or with twins that left no descendant in some resample,
    there is no ratio or no interval."""
    cells = [cell_of(r, kinds, means, shares, horizon) for r in runs]
    total = {name: sum(c[name] for c in cells) for name in CELL}
    out = {**total, "ratio": float("nan"), "interval": [float("nan"), float("nan")]}
    if total["descendants of the twins"] > 0:
        out["ratio"] = total["descendants of the lines"] / total["descendants of the twins"]
        out["interval"] = interval([c["descendants of the lines"] for c in cells],
                                   [c["descendants of the twins"] for c in cells], [r["start"] for r in runs],
                                   CHANCE_SEED + 1)
    return out


def rare_shares():
    """The classes of low share at most RARE (indexes)."""
    return tuple(i for i, edge in enumerate(SHARE_EDGES) if edge <= RARE)


def test_b(runs):
    """Test B for the runs of an arm: do low mutants of helpers leave more descendants than their twins (newborns
    whose fuel did not change)? Over the fuel lines started after the step from which the arm is read, with fuel of
    at most LOW from a mother with at least HIGH, at a step when the mean fuel of all predators was at least HIGH
    and at most RARE of them brought at most LOW: their descendants alive READ steps later, per descendant of their
    twins. MORE: the interval of that ratio is above 1. FEWER: it is below 1. SAME: the interval holds
    1 and lies within a half and double (1 over DOUBLE, and DOUBLE). Otherwise (an interval that holds 1 and is
    wider) NOT SHOWN. With fewer than MIN_PAIRS pairs, or without an interval: TOO FEW. The test counts descendants
    at one moment; it does not say when in those READ steps a difference arose."""
    out = ratio_of(runs, (0,), UP, rare_shares(), READ)
    low, high = out["interval"]
    if out["pairs"] < MIN_PAIRS or not math.isfinite(low):
        out["outcome"] = "TOO FEW"
    elif low > 1:
        out["outcome"] = "MORE"
    elif high < 1:
        out["outcome"] = "FEWER"
    elif low >= 1 / DOUBLE and high <= DOUBLE:
        out["outcome"] = "SAME"
    else:
        out["outcome"] = "NOT SHOWN"
    return out


def reading_of(a, b):
    """The reading of one arm from the outcomes of its two tests. NEW AND MORE: low mutants of helpers left more
    descendants than their twins, and most falls are made of new lines (two findings side by side: the tests do not
    say that those mutants are the lines the falls are made of). NO EXCESS FOUND: no excess of descendants was
    found for those mutants (the interval of the ratio holds 1 within a half and double, or lies below 1), whatever
    falls are made of. Otherwise UNDECIDED (more descendants, but falls are not made of new lines; or test B shows
    nothing)."""
    if b == "MORE":
        return "NEW AND MORE" if a == "NEW" else "UNDECIDED"
    return "NO EXCESS FOUND" if b in ("SAME", "FEWER") else "UNDECIDED"


def check_of(b):
    """The check of the method, from test B where the fire warms a random camp: there the fire a predator's fuel
    makes warms a camp drawn at random and the predator keeps only the warmth it gives itself (about half of the
    fuel's cost), and helping was lost in every earlier run. The check asks that low mutants of helpers leave more
    descendants than their twins there, by more than the margin of "the same": the interval of the ratio lies above
    DOUBLE. It shows that the method can see a large excess, not a small one."""
    return bool(b["outcome"] == "MORE" and b["interval"][0] > DOUBLE)


def overall(readings, check):
    """The verdict from the readings of the two judged arms and the check of the method (check_of): the reading the
    arms share; READINGS DIFFER where both have a reading and the readings differ; UNDECIDED where an arm has none,
    or the check failed."""
    if not check or "UNDECIDED" in readings:
        return "UNDECIDED"
    return readings[0] if len(set(readings)) == 1 else "READINGS DIFFER"


def apart(low, high):
    """Does the interval of test B's ratio of one arm (`high`) lie above that of another (`low`), without overlap?
    False where either has no interval."""
    a, b = high["interval"][0], low["interval"][1]
    return bool(math.isfinite(a) and math.isfinite(b) and a > b)


def median_of(values):
    return float(np.median(values)) if len(values) else float("nan")


def falls_table(runs):
    """What the falls read of an arm look like (reported): per start and together the number, the rows from the
    last high row to the low row, the lines that together hold nine tenths of the low predators, the share held by
    the largest line, that line's age at the last high row (steps since its entry; below 0: it started after that
    row), the share of falls whose largest line is a new value drawn for the child of a helper, the low share at
    the last high row, the rows of the time up before the fall (from the row at which it began, or from the first
    row of the run where no row at LOW or less came before, to the row before the low row), the fuel lines and the
    low mutants of helpers started during the time up (to the step of the low row), and the falls per 1,000 such
    mutants (the falls read over the mutants of their times up)."""
    out = {}
    starts = sorted({r["start"] for r in runs})
    for name, chosen in (*((f"from {st:g}", [r for r in runs if r["start"] == st]) for st in starts),
                         ("together", runs)):
        falls = [f for r in chosen for f in read_falls(r)]
        nine, largest, age, drawn, share, new = [], [], [], [], [], []
        for f in falls:
            held, lines = 0, 0
            for line in f["lines"]:
                held, lines = held + line[4], lines + 1
                if held >= 0.9 * f["low predators"]:
                    break
            top = f["lines"][0]
            nine.append(lines)
            largest.append(top[4] / f["low predators"])
            age.append((f["high"] + 1) * EVERY - top[0])
            drawn.append(top[1] == 1 and top[2] is not None and top[2] >= HIGH)
            share.append(f["low predators at the last high row"] / f["predators at the last high row"])
            new.append(new_share_of(f))
        mutants = sum(f["low mutants of helpers while up"] for f in falls)
        out[name] = {"falls": len(falls), "runs": len(chosen), "runs with a fall": sum(bool(read_falls(r))
                                                                                     for r in chosen),
                     "rows from the last high row to the low row": median_of([f["low"] - f["high"] for f in falls]),
                     "lines holding nine tenths": median_of(nine),
                     "share of the largest line": median_of(largest),
                     "age of the largest line at the last high row": median_of(age),
                     "largest line started after the last high row": float(np.mean([a < 0 for a in age]))
                     if age else float("nan"),
                     "largest line a new value from a helper": float(np.mean(drawn)) if drawn else float("nan"),
                     "low share at the last high row": median_of(share),
                     "share in new lines": median_of(new),
                     "rows up before the fall, falls of new lines": median_of(
                         [f["low"] - max(f["up"], 0) for f, v in zip(falls, new) if v > 0.5]),
                     "rows up before the fall, other falls": median_of(
                         [f["low"] - max(f["up"], 0) for f, v in zip(falls, new) if v <= 0.5]),
                     "fuel lines started while up": median_of([f["fuel lines started while up"] for f in falls]),
                     "low mutants of helpers while up": median_of([f["low mutants of helpers while up"]
                                                                 for f in falls]),
                     "falls per 1,000 low mutants of helpers": 1000 * len(falls) / mutants if mutants else float("nan")}
    return out


def times_of(runs):
    """How the rows that are read divide (reported): the rows up (from a row at HIGH or more until the next row at
    LOW or less), the rows down and the rows before either; the falls per 100 rows up; and the mean over those rows
    of the fuel, the low share and the spread of fuel, for the rows up and the rows down. (Rows before the first
    row at HIGH or more or at LOW or less are "before either" here; a fall's time up is taken from the start of the
    run when no row at LOW or less came before it, see falls_of.)"""
    rows = {"up": 0, "down": 0, "neither": 0}
    sums = {state: np.zeros(3) for state in ("up", "down")}
    for r in runs:
        state, first = "neither", settings_of(r["arm"])[6] // EVERY
        for i, v in enumerate(r["fuel over time"][:r["rows"]]):
            state = "up" if v >= HIGH else ("down" if v <= LOW else state)
            if i >= first:
                rows[state] += 1
                if state != "neither":
                    sums[state] += (v, r["low share over time"][i], r["spread of fuel over time"][i])
    falls = sum(len(read_falls(r)) for r in runs)
    out = {"rows up": rows["up"], "rows down": rows["down"], "rows before either": rows["neither"], "falls": falls,
           "falls per 100 rows up": 100 * falls / rows["up"] if rows["up"] else float("nan")}
    for state in ("up", "down"):
        for name, v in zip(("fuel", "low share", "spread of fuel"), sums[state]):
            out[f"{name}, rows {state}"] = float(v / rows[state]) if rows[state] else float("nan")
    return out


def fates_table(runs):
    """The fates beside the registered test (reported). Per horizon: the ratio of test B's cells. At READ steps: the
    ratio for low mutants of helpers per class of mean fuel (low fuel rare), per class of low share (helping up),
    and with helping up whatever the low share; for low lines from between and for lower and higher helpers from
    helpers (helping up, low fuel rare); and for helpers from low while helping is down (mean fuel at most LOW),
    whatever the low share."""
    everything, rare = tuple(range(len(SHARE_EDGES) + 1)), rare_shares()
    out = {"per horizon": {str(h): ratio_of(runs, (0,), UP, rare, h) for h in HORIZONS},
           "per mean fuel": {MEANS[m]: ratio_of(runs, (0,), (m,), rare, READ) for m in range(len(MEANS))},
           "per low share": {str(i): ratio_of(runs, (0,), UP, (i,), READ) for i in everything},
           "up, any low share": ratio_of(runs, (0,), UP, everything, READ),
           "low from between": ratio_of(runs, (1,), UP, rare, READ),
           "lower helper from a helper": ratio_of(runs, (4,), UP, rare, READ),
           "higher helper from a helper": ratio_of(runs, (5,), UP, rare, READ),
           "helper from low, helping down": ratio_of(runs, (3,), (0,), everything, READ),
           "helper from low, helping down, per horizon": {str(h): ratio_of(runs, (3,), (0,), everything, h)
                                                          for h in HORIZONS}}
    return out


def table_of(ev):
    """Per arm: the runs, those that died out, the two tests, the reading, and what is reported beside them."""
    table = {}
    for arm in ARMS:
        runs, starts = runs_of(ev, arm), settings_of(arm)[3]
        died = {str(st): sum(r["died out"] for r in ev if r["arm"] == arm and r["start"] == st) for st in starts}
        a, b = test_a(runs), test_b(runs)
        table[arm] = {"runs": len(runs), "died out": died, "test A": a, "test B": b,
                      "reading": reading_of(a["outcome"], b["outcome"]),
                      "test A per start": {str(st): test_a([r for r in runs if r["start"] == st]) for st in starts},
                      "test B per start": {str(st): test_b([r for r in runs if r["start"] == st]) for st in starts},
                      "falls": falls_table(runs), "times": times_of(runs), "fates": fates_table(runs),
                      "fuel lines per run": float(np.mean([r["fuel lines"] for r in runs])) if runs else float("nan"),
                      "longest wait for a twin": max((r["longest wait for a twin"] for r in runs), default=0)}
    return table


def judge():
    code, began = start("judge"), time.strftime("%F %T")
    ev = rows_of("evolve")
    check_runs(ev)
    table = table_of(ev)
    too_many = [arm for arm in ARMS for st in settings_of(arm)[3]
                if table[arm]["died out"][str(st)] > LATE * settings_of(arm)[4]]
    check = check_of(table[FIRE]["test B"])
    verdict = "INVALID" if too_many else overall([table[arm]["reading"] for arm in JUDGED], check)
    beside = {"random birth above newborns near their mother": apart(table[TESTED]["test B"], table[USUAL]["test B"]),
              "random birth with a tenth above newborns near their mother": apart(table[TESTED]["test B"],
                                                                                  table[TENTH]["test B"]),
              "random fire above random birth": apart(table[USUAL]["test B"], table[FIRE]["test B"]),
              "random fire above random birth with a tenth": apart(table[TENTH]["test B"], table[FIRE]["test B"])}
    finish("judge", code, began, {"verdict": verdict, "check of the method": check, "beside the verdict": beside,
                                  "arms where too many runs died out": too_many, "table": table})
    print("verdict:", verdict, "; check of the method:", check, "; beside the verdict:", beside)
    for arm in ARMS:
        t = table[arm]
        print(f"  {arm}: {t['reading'] if arm in JUDGED else 'beside the verdict'}; A {t['test A']['outcome']} "
              f"({t['test A']['falls made of new lines']} of {t['test A']['falls']} falls), B "
              f"{t['test B']['outcome']} (ratio {t['test B']['ratio']:.3f}, {t['test B']['pairs']} pairs)")


if __name__ == "__main__":
    need(len(sys.argv) == 2 and sys.argv[1] in STAGES, f"give one stage: {', '.join(STAGES)}")
    {"evolve": evolve, "judge": judge}[sys.argv[1]]()
