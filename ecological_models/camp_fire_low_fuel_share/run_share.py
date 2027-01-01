"""The registered test, stage by stage (PREREG.md). From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_low_fuel_share.run_share <stage>

Stages, in this order: evolve, judge. A stage refuses to start if the code is not the registered code, before the
earlier stage is complete, or if it was started before (one run only). Output goes to data/ here. The registered run
is started with run_all.sh, which runs the tests first.

The question: in the camp fire world with newborns in a random camp, does a low-fuel kind grow among helpers, and
from which share of the predators on? The share is set by hand in a settled world (world.py); fuel does not mutate.
"""

import hashlib
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.camp_fire_food_at_home import world as home_world
from ecological_models.camp_fire_low_fuel_share import world as share_world
from ecological_models.camp_fire_low_fuel_share.world import COUNTS, LABEL, simulate
from ecological_models.camp_fire_screen import world as screen_world
from ecological_models.camp_fire_screen.world import G0, OWN, PLACES, RANDOM_CAMP

STAGES = ("evolve", "judge")
DATA = Path(__file__).parent / "data"
REGISTERED = Path(__file__).with_name("registered_hash.txt")
PRICE = 1.4 * 1.5 ** (3 / 4) * G0              # energy per step for a fuel of 1: the cost of the level test
LOOK_RANGE = 3                                 # how far a predator looks for a camp; 0: it sees its own camp only
SETTLE = 2_000                                 # steps before the switch
MARKS = (500, 1_000, 2_000)                    # the share is read this many steps after the switch; the last is judged
SHARES = (0.02, 0.05, 0.10, 0.20, 0.35, 0.50)  # the share of the predators that is switched
HELPERS, LOW = (0.25, 0.75), (0.0, 0.15)       # the fuels drawn: from the bar for kept up, mean a half; and up to the
#                                                bar for lost
# An arm: the fire, where newborns start, how far a predator looks, the fuel of the switched, the runs per share.
JUDGED = "random birth"
NEAR, STILL = "newborns near their mother", "random birth, nobody can move"
FIRE, NEUTRAL = "random fire", "random birth, a label only"
ARMS = {JUDGED: (OWN, RANDOM_CAMP, LOOK_RANGE, LOW, 5_000),
        NEAR: (OWN, OWN, LOOK_RANGE, LOW, 2_000),
        STILL: (OWN, RANDOM_CAMP, 0, LOW, 2_000),
        FIRE: (RANDOM_CAMP, OWN, LOOK_RANGE, LOW, 2_000),
        NEUTRAL: (OWN, RANDOM_CAMP, LOOK_RANGE, (LABEL, LABEL), 2_000)}
Z = 2.638257                                   # two-sided 95% over the six shares together (Bonferroni: 0.05 / 6)
SMALL = 0.10                                   # a growth within this of 0, with its whole interval, counts as no change
NEUTRAL_SMALL = 0.05                           # the label's growth over all shares must lie within this of 0
BASE = 7_500_000                               # seed block of the registered runs (the tests have their own)
WORKERS = 30


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def experiment_hash():
    """One hash over what decides the result: the three worlds, this file and the launcher."""
    files = (screen_world.__file__, home_world.__file__, share_world.__file__, __file__,
             Path(__file__).with_name("run_all.sh"))
    return hashlib.sha256(b"".join(Path(f).read_bytes() for f in files)).hexdigest()[:16]


def start(stage):
    """Checks the registered hash and the order of the stages and marks the stage as started; returns the hash."""
    code = experiment_hash()
    need(REGISTERED.exists() and REGISTERED.read_text().strip() == code, "the code is not the registered code")
    for earlier in STAGES[:STAGES.index(stage)]:
        need((DATA / f"{earlier}.json").exists(), f"{earlier} must run before {stage}")
        need(json.loads((DATA / f"{earlier}.json").read_text())["hash"] == code, f"the code changed after {earlier}")
    DATA.mkdir(exist_ok=True)
    try:
        with (DATA / f"{stage}.started").open("x") as marker:
            marker.write(code)
    except FileExistsError:
        raise RuntimeError(f"{stage} was started before: one run only") from None
    return code


def finish(stage, code, began, content):
    content = {"stage": stage, "hash": code, "began": began, "ended": time.strftime("%F %T"), **content}
    with (DATA / f"{stage}.json").open("x") as file:
        file.write(json.dumps(content, indent=1, allow_nan=False))


def seed_of(arm, share, s):
    return BASE + 100_000 * list(ARMS).index(arm) + 10_000 * SHARES.index(share) + s


def one_run(job, seed=None):
    """One run: [arm, share, number, seed, `seen` line by line, `counts` kind by kind, faults, CPU-seconds]."""
    arm, share, s = job
    fire, birth, look, low, _ = ARMS[arm]
    seed, began = seed_of(*job) if seed is None else seed, time.process_time()
    seen, counts, faults = simulate(seed, PRICE, look, PLACES, fire, birth, np.array(HELPERS), np.array(low), False,
                                    SETTLE, share, np.array(MARKS))
    return [arm, share, s, seed, seen.tolist(), counts.round(6).tolist(), int(faults), time.process_time() - began]


def jobs_of():
    return [(arm, p, s) for arm in ARMS for p in SHARES for s in range(ARMS[arm][4])]


def evolve():
    code, began = start("evolve"), time.strftime("%F %T")
    jobs, cpu = jobs_of(), 0.0
    simulate(0, PRICE, 3, PLACES, OWN, OWN, np.array(HELPERS), np.array(LOW), False, 10, 0.1, np.array([10]))
    with Pool(WORKERS) as pool, (DATA / "evolve.jsonl").open("x") as file:
        for row in pool.imap_unordered(one_run, jobs, chunksize=20):
            cpu += row[-1]
            file.write(json.dumps(row, allow_nan=False) + "\n")
    finish("evolve", code, began, {"runs": len(jobs), "cpu hours": cpu / 3600})


def unreadable(run):
    """A run that stopped (fewer than two predators left) or that has only one kind right after the switch: its
    growth has no value. Any such run makes the verdict INVALID."""
    seen = run[4]
    return any(n < 2 for n, _ in seen) or not 0 < seen[0][1] < seen[0][0]


def check_runs(runs):
    """The runs on file are the registered ones, each once with its own seed. In each run every camp added up at
    every mark, the number switched is the share asked for, and the counts fit: what the two kinds gained in births
    less deaths is what they gained in number. A run without a readable growth is no fault of the files (unreadable)."""
    need(sorted((r[0], r[1], r[2], r[3]) for r in runs) == sorted((*j, seed_of(*j)) for j in jobs_of()),
         "the runs on file are not the registered ones")
    for arm, share, _, _, seen, counts, faults, _ in runs:
        need(faults == 0, "a run's camps do not add up")
        need(len(seen) == len(MARKS) + 1, "a run lacks a mark")
        if seen[0][0] >= 0:
            need(seen[0][1] == int(round(share * seen[0][0])), "a run did not switch the share asked for")
        if any(n < 2 for n, _ in seen):
            continue
        need(all(0 <= low <= n for n, low in seen), "a run has more switched predators than predators")
        for kind, (first, last) in enumerate(((seen[0][0] - seen[0][1], seen[-1][0] - seen[-1][1]),
                                              (seen[0][1], seen[-1][1]))):
            need(last - first == counts[kind][1] - counts[kind][2], "a run's births and deaths do not add up")


def growth(seen, m):
    """The growth of the switched kind in every run up to mark `m`: the change of its share divided by p (1 - p),
    with p its share right after the switch. It is 0 on average for a kind that differs by its label only, and near
    the difference in growth between the two kinds over those steps while the share changes little."""
    share = seen[:, :, 1] / seen[:, :, 0]
    return (share[:, m + 1] - share[:, 0]) / (share[:, 0] * (1 - share[:, 0]))


def outcome(mean, error):
    """GROWS: the interval (mean and Z standard errors) lies above 0. SHRINKS: below 0. WITHIN THE MARGIN: it holds 0
    and lies within SMALL of 0 (the direction is then open). Otherwise UNCLEAR."""
    low, high = mean - Z * error, mean + Z * error
    if low > 0:
        return "GROWS"
    if high < 0:
        return "SHRINKS"
    return "WITHIN THE MARGIN" if low >= -SMALL and high <= SMALL else "UNCLEAR"


def verdict_of(outcomes):
    """The verdict from the outcomes of the judged arm, from the smallest share to the largest."""
    if "UNCLEAR" in outcomes:
        return "UNDECIDED"
    grows = [o == "GROWS" for o in outcomes]
    if all(grows):
        return "GROWS AT ALL TESTED SHARES"
    if not any(grows):
        return "GROWS AT NO TESTED SHARE"
    first = grows.index(True)
    if first > 0 and all(grows[first:]):
        return "GROWS AT THE HIGHER TESTED SHARES"
    if grows[0] and not any(grows[grows.index(False):]):
        return "GROWS AT THE LOWER TESTED SHARES"
    return "NO SIMPLE PATTERN"


def table_of(runs):
    """Per arm and share: the runs, the growth at every mark with its standard error, the
    outcome at the last mark; and beside it, per kind, the rates per predator-step of COUNTS and the predators."""
    table = {}
    for arm in ARMS:
        table[arm] = {}
        for p in SHARES:
            mine = sorted((r for r in runs if r[0] == arm and r[1] == p), key=lambda r: r[2])
            seen, counts = np.array([r[4] for r in mine], float), sum(np.array(r[5]) for r in mine)
            values = [growth(seen, m) for m in range(len(MARKS))]
            means = [float(v.mean()) for v in values]
            errors = [float(v.std(ddof=1) / math.sqrt(len(v))) for v in values]
            table[arm][str(p)] = {
                "runs": len(mine), "growth": means, "standard error": errors,
                "interval": [means[-1] - Z * errors[-1], means[-1] + Z * errors[-1]],
                "outcome": outcome(means[-1], errors[-1]),
                "share at the marks": (seen[:, :, 1] / seen[:, :, 0]).mean(axis=0).tolist(),
                "predators at the marks": seen[:, :, 0].mean(axis=0).tolist(),
                "rates": {name: dict(zip(COUNTS[1:], (counts[k, 1:] / counts[k, 0]).tolist()))
                          for k, name in enumerate(("not switched", "switched"))}}
    return table


def judge():
    code, began = start("judge"), time.strftime("%F %T")
    with (DATA / "evolve.jsonl").open() as file:
        runs = [json.loads(line) for line in file]
    check_runs(runs)
    lost = [r[:4] for r in runs if unreadable(r)]
    if lost:
        finish("judge", code, began, {"verdict": "INVALID", "runs without a growth": lost})
        print("verdict: INVALID; runs without a growth:", len(lost))
        return
    table = table_of(runs)
    label = [table[NEUTRAL][str(p)] for p in SHARES]          # equal runs per share: a plain mean over the shares
    mean = sum(x["growth"][-1] for x in label) / len(SHARES)
    error = math.sqrt(sum(x["standard error"][-1] ** 2 for x in label)) / len(SHARES)
    checks = {"growth of the label, all shares pooled, within its margin": abs(mean) + 1.96 * error <= NEUTRAL_SMALL,
              "low fuel grows from every share with a random fire":
                  all(table[FIRE][str(p)]["outcome"] == "GROWS" for p in SHARES)}
    outcomes = {arm: [table[arm][str(p)]["outcome"] for p in SHARES] for arm in ARMS}
    verdict = verdict_of(outcomes[JUDGED]) if all(checks.values()) else "INVALID"
    finish("judge", code, began, {"verdict": verdict,
                                  "shares at which low fuel grows": [p for p, o in zip(SHARES, outcomes[JUDGED])
                                                                     if o == "GROWS"], "checks": checks, "growth of the label": [mean, error],
                                  "pattern per arm": {a: verdict_of(o) for a, o in outcomes.items()}, "table": table})
    print("verdict:", verdict, "| checks:", checks, "| label:", round(mean, 4), round(error, 4))
    for arm in ARMS:
        print(f"  {arm}: " + "; ".join(f"{p:g} {x['outcome']} {x['growth'][-1]:+.3f} [{x['interval'][0]:+.3f}, "
                                       f"{x['interval'][1]:+.3f}]" for p in SHARES for x in [table[arm][str(p)]]))


if __name__ == "__main__":
    need(len(sys.argv) == 2 and sys.argv[1] in STAGES, f"give one stage: {', '.join(STAGES)}")
    {"evolve": evolve, "judge": judge}[sys.argv[1]]()
