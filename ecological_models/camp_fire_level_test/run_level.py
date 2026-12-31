"""The registered test, stage by stage (PREREG.md). From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_level_test.run_level <stage>

Stages, in this order: residents, calibration, trials_a, interim, trials_b, dilemma, long_runs, judge.
A stage refuses to start before the stages it follows are complete, if the code changed, or if it was started before
(one run only, also after an interruption). Summaries go to data/ here, raw output to
~/simulation_results/camp_fire_level_test/.
"""

import hashlib
import json
import sys
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.camp_fire_level_test import analysis, level
from ecological_models.camp_fire_level_test import world as test_world
from ecological_models.camp_fire_level_test.level import HALF, HELPER, MARKER, NEVER, RAW
from ecological_models.camp_fire_level_test.world import EXTINCT, FIXED_1, FIXED_2, LOST, RUNNING
from ecological_models.camp_fire_screen import world as screen_world
from ecological_models.camp_fire_screen.world import OWN, PLACES, simulate

STAGES = ("residents", "calibration", "trials_a", "interim", "trials_b", "dilemma", "long_runs", "judge")
DATA = Path(__file__).parent / "data"
WORKERS, PER_JOB = 30, 100
OWN_TRIALS, CONTROL_TRIALS, CALIBRATION_TRIALS = 100_000, 20_000, 20_000
COMBOS = (                                     # residents, arm, founder of lineage 1, trials; the place in this list is the number
    ("helping", "own", NEVER, OWN_TRIALS), ("helping", "own", HALF, OWN_TRIALS),
    ("helping", "random fire", NEVER, CONTROL_TRIALS), ("helping", "random fire", HALF, CONTROL_TRIALS),
    ("helping", "random birth", NEVER, CONTROL_TRIALS), ("helping", "random birth", HALF, CONTROL_TRIALS),
    ("following", "own", HELPER, OWN_TRIALS), ("following", "random fire", HELPER, CONTROL_TRIALS),
    ("following", "random birth", HELPER, CONTROL_TRIALS),
    ("staying", "own", HELPER, OWN_TRIALS), ("staying", "random fire", HELPER, CONTROL_TRIALS),
    ("staying", "random birth", HELPER, CONTROL_TRIALS))
CONTROLS = ("random fire", "random birth")
LONG_STEPS, LONG_RUNS, IMM_EVERY, NEED = 1_000_000, 100, 2_000, 90
STARTS = ("following", "staying")              # residents that the helper founders and the long runs start among
DILEMMA_STEPS, MIXED_RUNS, GROUP_RUNS, HELPERS_AT_START = 20_000, 20, 10, 4 / 7
BUDGET, SPOILED = 150.0, 0.01                  # CPU-hours; share of censored plus died-out trials that spoils a combination
LONG_RUN_CPU, DILEMMA_CPU = 120.0, 5.0         # CPU-seconds per run assumed at the budget check (upper bounds)


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def experiment_hash():
    """One hash over what decides the result: both worlds, the trials, the measures, this file and the launcher."""
    files = (screen_world.__file__, test_world.__file__, level.__file__, analysis.__file__, __file__,
             Path(__file__).with_name("run_all.sh"))
    return hashlib.sha256(b"".join(Path(f).read_bytes() for f in files)).hexdigest()[:16]


def summary(stage):
    return json.loads((DATA / f"{stage}.json").read_text())


def start(stage):
    """Checks the order of the stages and the hash, and marks the stage as started; returns the hash."""
    code = experiment_hash()
    need(not (DATA / f"{stage}.json").exists(), f"{stage} has run: one run only")
    for earlier in STAGES[:STAGES.index(stage)]:
        need((DATA / f"{earlier}.json").exists(), f"{earlier} must run before {stage}")
        need(summary(earlier)["hash"] == code, f"the code changed after {earlier}")
    if stage != "residents":
        need(summary("residents")["gate"], "stopped at the gate: a resident population did not keep helping or died out")
    if stage not in ("residents", "calibration"):
        need(summary("calibration")["ok"], "stopped at the calibration: neutral trials do not finish or the founders are not alike")
    RAW.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(exist_ok=True)
    try:
        (RAW / f"{stage}.started").open("x").close()
    except FileExistsError:
        raise RuntimeError(f"{stage} was started before and did not finish: one run only") from None
    return code


def finish(stage, code, began, cpu, content):
    content = {"hash": code, "stage": stage, "wall seconds": time.time() - began, "cpu hours": cpu / 3600, **content}
    (DATA / f"{stage}.json").write_text(json.dumps(content, indent=1))
    print(stage, "done:", round(content["wall seconds"]), "s,", round(content["cpu hours"], 2), "CPU-hours")


def spread(work, jobs, raw=None):
    """Runs the jobs on WORKERS processes; each result is a dict with its CPU-seconds. Results also go to a raw file."""
    simulate(0, level.K, level.HUNT, PLACES, OWN, OWN, 0.0, False, True, True, 1000, 1000)      # compile before the fork
    state = test_world.empty()
    n = test_world.fresh(0, 0.0, False, *state)
    test_world.advance(-1, level.K, level.HUNT, PLACES, OWN, OWN, True, True, *state[:5], n, state[5], 1000, 0,
                       level.NO_ROWS, True, level.MARKS, np.zeros((len(level.MARKS), 2), np.int64), 0)
    results = []
    file = (RAW / raw).open("x") if raw else None
    with Pool(WORKERS) as pool:
        for result in pool.imap_unordered(work, jobs, chunksize=1):
            results.append(result)
            if file:
                file.write(json.dumps(result) + "\n")
                file.flush()
    if file:
        file.close()
    return results, sum(r["cpu"] for r in results)


# ---------------------------------------------------------------- residents

def _resident(job):
    kind, number = job
    began = time.process_time()
    n, state, rows = level.burn_in(kind, number)
    (RAW / "residents").mkdir(exist_ok=True)
    late = rows[len(rows) // 2:]
    mean = lambda column: float(np.nanmean(late[:, column]))
    out = {"kind": kind, "number": number, "died out": bool(np.isnan(rows[-1, 0])), "predators at the end": int(n),
           "predators": mean(0), "fuel": mean(1), "move": mean(2), "never": mean(3), "camp mates": mean(4), "r": mean(5),
           "births per predator-step": mean(12)}
    if n:
        out["fuel at the end, 10%, 50%, 90%"] = np.round(np.quantile(state[2][:n], (0.1, 0.5, 0.9)), 3).tolist()
        out["move at the end, 10%, 50%, 90%"] = np.round(np.quantile(state[3][:n], (0.1, 0.5, 0.9)), 3).tolist()
        out["fuel at the end"] = float(state[2][:n].mean())
        if kind == "helping":                                       # as evolved, for the record; the trials use the evened one
            level.save(RAW / "residents" / f"helping_as_evolved_{number}.npz", n, state)
            out["fuel of every resident in the trials"] = level.even_out(n, state)
        level.save(RAW / "residents" / f"{kind}_{number}.npz", n, state)
    out["cpu"] = time.process_time() - began
    return out


def residents():
    code, began = start("residents"), time.time()
    made, cpu = spread(_resident, [(kind, i) for kind in level.RESIDENTS for i in range(level.BURN_INS)])
    made.sort(key=lambda m: (level.RESIDENTS.index(m["kind"]), m["number"]))
    gate = all(not m["died out"] and (m["kind"] != "helping" or min(m["fuel"], m["fuel at the end"]) >= analysis.FLOOR) for m in made)
    finish("residents", code, began, cpu, {"gate": gate, "residents": made})


_saved = {}


def resident(kind, number):
    if (kind, number) not in _saved:
        _saved[kind, number] = level.load(RAW / "residents" / f"{kind}_{number}.npz")
    return _saved[kind, number]


# ---------------------------------------------------------------- trials

def _trials(job):
    """PER_JOB trials of one combination (or of the calibration, where both founders are markers)."""
    combo, first = job
    began = time.process_time()
    if isinstance(combo, str):                                      # calibration: the kind of residents
        kind, arm, founder = combo, "own", MARKER
        base = 5_000_000 + 1_000_000 * level.RESIDENTS.index(kind)
    else:
        kind, arm, founder, _ = COMBOS[combo]
        base = 10_000_000 + 1_000_000 * combo
    out = []
    for i in range(first, first + PER_JOB):
        ended, last, sizes = level.trial(base + i, arm, founder, *resident(kind, i % level.BURN_INS))
        out.append([int(ended), int(last), *sizes[:, 0].tolist(), *sizes[:, 1].tolist()])
    return {"combo": combo, "first": first, "trials": out, "cpu": time.process_time() - began}


def tally(results, seed=None):
    """Counts and growth of one combination, trials in the order of their seeds. With a seed: R with its resampled values."""
    results = sorted(results, key=lambda r: r["first"])
    rows = np.array([t for r in results for t in r["trials"]], dtype=np.int64).reshape(-1, 2 + 2 * len(level.MARKS))
    ended, m = rows[:, 0], len(level.MARKS)
    first, second = rows[:, 2:2 + m], rows[:, 2 + m:]
    fixed = np.isin(ended, (FIXED_1, FIXED_2))
    out = {"trials": len(rows), "both lost": int((ended == LOST).sum()), "tagged fixed": int((ended == FIXED_1).sum()),
           "marker fixed": int((ended == FIXED_2).sum()), "censored": int((ended == RUNNING).sum()),
           "died out": int((ended == EXTINCT).sum()), "cpu hours": sum(r["cpu"] for r in results) / 3600,
           "R at the marks": [float(analysis.ratio(first[:, j].sum(), second[:, j].sum())) for j in range(m)],
           "steps to a fixation, median": float(np.median(rows[fixed, 1])) if fixed.any() else None}
    out["unresolved"] = out["censored"] + out["died out"]
    out["R"] = out["R at the marks"][level.JUDGED]
    values = None
    if seed is not None and len(rows):
        out["R"], values = analysis.growth(first[:, level.JUDGED], second[:, level.JUDGED], seed)
        out["lower"], out["upper"] = analysis.lower(values), analysis.upper(values)
    return out, values


def calibration():
    code, began = start("calibration"), time.time()
    jobs = [(kind, first) for kind in level.RESIDENTS for first in range(0, CALIBRATION_TRIALS, PER_JOB)]
    results, cpu = spread(_trials, jobs, "calibration.jsonl")
    kinds, ok = {}, True
    for i, kind in enumerate(level.RESIDENTS):
        t, values = tally([r for r in results if r["combo"] == kind], seed=50 + i)
        t["lower 99%"], t["upper 99%"] = analysis.lower(values, 0.01), analysis.upper(values, 0.01)
        t["p, fixations of founder 1 against founder 2"] = analysis.two_sided(t["tagged fixed"], t["marker fixed"])
        t["ok"] = bool(t["unresolved"] <= SPOILED * t["trials"] and t["tagged fixed"] + t["marker fixed"] >= 10
                       and t["p, fixations of founder 1 against founder 2"] >= 0.01 and t["lower 99%"] <= 1 <= t["upper 99%"])
        kinds[kind], ok = t, ok and t["ok"]
    finish("calibration", code, began, cpu, {"ok": ok, "kinds": kinds})


def plan():
    """The jobs of the two halves: all jobs in one random order; a combination's first half of jobs in that order is stage a."""
    jobs = [(c, first) for c, combo in enumerate(COMBOS) for first in range(0, combo[3], PER_JOB)]
    half, taken, a, b = {c: combo[3] // PER_JOB // 2 for c, combo in enumerate(COMBOS)}, Counter(), [], []
    for j in np.random.default_rng(1).permutation(len(jobs)):
        c = jobs[j][0]
        (a if taken[c] < half[c] else b).append(jobs[j])
        taken[c] += 1
    return a, b


def trials_a():
    code, began = start("trials_a"), time.time()
    results, cpu = spread(_trials, plan()[0], "trials_a.jsonl")
    finish("trials_a", code, began, cpu, {"jobs": len(results)})


def read(name):
    return [json.loads(line) for line in (RAW / name).open()]


def interim():
    """The kill rule and the budget check, on the first half."""
    code, began = start("interim"), time.time()
    results = read("trials_a.jsonl")
    table, stopped = [], []
    for c, (kind, arm, founder, planned) in enumerate(COMBOS):
        t, _ = tally([r for r in results if r["combo"] == c])
        if arm == "own":
            ahead = t["tagged fixed"] > t["marker fixed"] and t["R"] > 1
            behind = t["tagged fixed"] <= t["marker fixed"] and t["R"] <= 1
            if (founder in (NEVER, HALF) and ahead) or (founder == HELPER and behind):
                stopped.append(c)
        table.append({"combo": c, "residents": kind, "arm": arm, "founder": founder, **t})
    spent = sum(summary(s)["cpu hours"] for s in STAGES[:STAGES.index("interim")])
    ahead_of_us = (sum(t["cpu hours"] for t in table if t["combo"] not in stopped) + len(STARTS) * 3 * LONG_RUNS * LONG_RUN_CPU / 3600
                   + (MIXED_RUNS + 4 * GROUP_RUNS) * DILEMMA_CPU / 3600)
    finish("interim", code, began, 0.0, {"stopped for futility": stopped, "cpu hours spent": spent, "cpu hours projected": spent + ahead_of_us,
                                         "over budget": bool(spent + ahead_of_us > BUDGET), "combinations": table})


def trials_b():
    code, began = start("trials_b"), time.time()
    check = summary("interim")
    jobs = [] if check["over budget"] else [j for j in plan()[1] if j[0] not in check["stopped for futility"]]
    results, cpu = spread(_trials, jobs, "trials_b.jsonl")
    finish("trials_b", code, began, cpu, {"jobs": len(results)})


# ---------------------------------------------------------------- dilemma, long runs

def _dilemma(job):
    what, arm, s = job
    began = time.process_time()
    fuel, mixed = {"mixed": (level.HELPER_FUEL, True), "all": (level.HELPER_FUEL, False), "none": (0.0, False)}[what]
    seed = 500_000 + 1000 * ("mixed", "all", "none").index(what) + 100 * list(level.ARMS).index(arm) + s
    rows = simulate(seed, level.K, level.HUNT, PLACES, *level.ARMS[arm], fuel, mixed, False, False, DILEMMA_STEPS, 1000)
    died = bool(np.isnan(rows[-1, 0]))
    return {"what": what, "arm": arm, "s": s, "seed": seed, "died out": died, "helpers at the end": None if died else float(1 - rows[-1, 3]),
            "predators": float(np.nan_to_num(rows[5:, 0], nan=0.0).mean()), "cpu": time.process_time() - began}


def dilemma():
    code, began = start("dilemma"), time.time()
    jobs = [("mixed", "random birth", s) for s in range(MIXED_RUNS)]
    jobs += [(what, arm, s) for what in ("all", "none") for arm in ("random birth", "own") for s in range(GROUP_RUNS)]
    runs, cpu = spread(_dilemma, jobs)
    runs.sort(key=lambda r: (r["what"], r["arm"], r["s"]))
    finish("dilemma", code, began, cpu, {"runs": runs})


def _long(job):
    kind, arm, r = job
    began = time.process_time()
    seed = 600_000 + 10_000 * level.RESIDENTS.index(kind) + 1_000 * list(level.ARMS).index(arm) + r
    rows, ended = level.long_run(seed, arm, *resident(kind, r % level.BURN_INS), LONG_STEPS, IMM_EVERY)
    column = lambda c, digits: np.round(rows[:, c], digits).tolist()
    return {"start": kind, "arm": arm, "r": r, "seed": seed, "died out": bool(ended == EXTINCT), "fuel": rows[:, 1].tolist(),
            "predators": column(0, 0), "move": column(2, 3), "never": column(3, 3), "relatedness": column(5, 3),
            "descendants of never-helper immigrants": column(14, 0), "descendants of half-helper immigrants": column(15, 0),
            "cpu": time.process_time() - began}


def long_runs():
    code, began = start("long_runs"), time.time()
    runs, cpu = spread(_long, [(kind, arm, r) for kind in STARTS for arm in level.ARMS for r in range(LONG_RUNS)], "long_runs.jsonl")
    finish("long_runs", code, began, cpu, {"runs": len(runs)})


# ---------------------------------------------------------------- verdict

def decide(criteria, spoiled, stopped):
    """Order of the verdicts (PREREG.md): spoiled data, stopped for futility, a missed criterion, an undecided one, passed."""
    if spoiled:
        return "inconclusive: " + "; ".join(spoiled)
    if stopped:
        return "failed (stopped for futility)"
    if "fail" in criteria.values():
        return "failed"
    if "inconclusive" in criteria.values():
        return "inconclusive"
    return "passed"


def mark(ok):
    return "pass" if ok else "fail"


def per_run(run):
    """What is reported of one long run, beside the verdict."""
    fuel, people = np.array(run["fuel"], float), np.array(run["predators"], float)
    after = analysis.RISEN_BY // analysis.EVERY
    share = lambda key: float(np.nanmax(np.array(run[key], float) / people)) if not np.isnan(people).all() else None
    return {"r": run["r"], "died out": run["died out"], "rises and holds": analysis.rises_and_holds(fuel, run["died out"]),
            "loses helping": analysis.lost(fuel, run["died out"]),
            "lowest moving average after the latest rise": float(np.nanmin(analysis.moving(fuel)[after - analysis.WINDOW // analysis.EVERY:])),
            "lowest row after the latest rise": float(np.nanmin(fuel[after - 1:])),
            "mean fuel over the last stretch": float(np.nanmean(fuel[-(analysis.LAST // analysis.EVERY):])),
            "largest share of never-helper immigrants' descendants": share("descendants of never-helper immigrants"),
            "largest share of half-helper immigrants' descendants": share("descendants of half-helper immigrants")}


def judge():
    code, began = start("judge"), time.time()
    check, results = summary("interim"), read("trials_a.jsonl") + read("trials_b.jsonl")
    combos, values = [], []
    for c, (kind, arm, founder, planned) in enumerate(COMBOS):
        t, v = tally([r for r in results if r["combo"] == c], seed=c)
        t.update({"combo": c, "residents": kind, "arm": arm, "founder": founder, "planned": planned,
                  "stopped for futility": c in check["stopped for futility"]})
        t["spoiled"] = [text for bad, text in ((t["trials"] < planned and not t["stopped for futility"], "not all trials ran (budget)"),
                                               (t["unresolved"] > SPOILED * t["trials"], "more than 1% of trials censored or died out")) if bad]
        combos.append(t)
        values.append(v)
    find = lambda kind, arm, founder: next(t for t in combos if (t["residents"], t["arm"], t["founder"]) == (kind, arm, founder))

    lasts = {}
    for invader in (NEVER, HALF):
        own = find("helping", "own", invader)
        criteria = {"a, grows slower than markers": mark(own["upper"] < 1),
                    "b, fixes less often than markers": analysis.fewer(own["tagged fixed"], own["marker fixed"], own["censored"])[0]}
        spoiled = [f"own: {s}" for s in own["spoiled"]]
        for arm in CONTROLS:
            x = find("helping", arm, invader)
            criteria[f"c1, grows faster than markers, {arm}"] = mark(x["lower"] > 1)
            criteria[f"c2, fixes more often than markers, {arm}"] = analysis.more(x["tagged fixed"], x["marker fixed"], x["censored"])[0]
            spoiled += [f"{arm}: {s}" for s in x["spoiled"]]
        lasts[invader] = {"verdict": decide(criteria, spoiled, own["stopped for futility"]), "criteria": criteria}
    lasts_passed = all(v["verdict"] == "passed" for v in lasts.values())

    arises = {}
    for kind in STARTS:
        own = find(kind, "own", HELPER)
        rate = analysis.exact_interval(own["tagged fixed"], own["trials"])
        invaders = {i: analysis.exact_interval(find("helping", "own", i)["tagged fixed"] + find("helping", "own", i)["censored"],
                                               find("helping", "own", i)["trials"]) for i in (NEVER, HALF)}
        invaders_spoiled = any(find("helping", "own", i)["spoiled"] for i in (NEVER, HALF))
        criteria = {"a, grows faster than markers": mark(own["lower"] > 1),
                    "b, fixes more often than markers": analysis.more(own["tagged fixed"], own["marker fixed"], own["censored"])[0],
                    "b2, fixes more often than the invaders": "inconclusive" if invaders_spoiled
                    else mark(all(rate[0] > high for _, high in invaders.values()))}
        spoiled = [f"own: {s}" for s in own["spoiled"]]
        for arm in CONTROLS:
            x, c = find(kind, arm, HELPER), find(kind, arm, HELPER)["combo"]
            criteria[f"c1, slower than or like markers, {arm}"] = mark(x["upper"] <= 1)
            both = analysis.ratio(np.nan_to_num(values[own["combo"]], nan=0.0, posinf=np.inf), np.nan_to_num(values[c], nan=np.inf, posinf=np.inf))
            x["lower bound of R own / R here"] = analysis.lower(both)
            criteria[f"c2, faster than in the control, {arm}"] = mark(x["lower bound of R own / R here"] > 1)
            spoiled += [f"{arm}: {s}" for s in x["spoiled"]]
        arises[kind] = {"verdict": decide(criteria, spoiled, own["stopped for futility"]), "criteria": criteria,
                        "fixation rate of a helper, 95%": rate, "fixation rates of the invaders, 95%": invaders}

    runs, long = read("long_runs.jsonl"), {}
    for kind in STARTS:
        table = {arm: sorted((per_run(r) for r in runs if (r["start"], r["arm"]) == (kind, arm)), key=lambda x: x["r"]) for arm in level.ARMS}
        held = {arm: sum(x["rises and holds"] for x in table[arm]) for arm in level.ARMS}
        gone = {arm: sum(x["loses helping"] for x in table[arm]) for arm in CONTROLS}
        p = {arm: analysis.more_often(held["own"], len(table["own"]), held[arm], len(table[arm])) for arm in CONTROLS}
        criteria = {"L1, rises and holds, own": mark(held["own"] >= NEED)}
        for arm in CONTROLS:
            criteria[f"L2, lost, {arm}"] = mark(gone[arm] >= NEED)
            criteria[f"L3, own holds more often than {arm}"] = mark(p[arm] < 0.01)
        long[kind] = {"verdict": decide(criteria, [], False), "criteria": criteria, "runs that rise and hold": held, "runs that lose helping": gone,
                      "p, own against control": p, "died out": {arm: sum(x["died out"] for x in table[arm]) for arm in level.ARMS},
                      "mean fuel over the last stretch": {arm: float(np.nanmean([x["mean fuel over the last stretch"] for x in table[arm]])) for arm in level.ARMS},
                      "runs": table}

    d = summary("dilemma")["runs"]
    of = lambda what, arm: [r for r in d if (r["what"], r["arm"]) == (what, arm)]
    rng = np.random.default_rng(7)
    share = np.array([1.0 if r["died out"] else r["helpers at the end"] for r in of("mixed", "random birth")])
    share_high = float(np.quantile(rng.choice(share, (analysis.RESAMPLES, len(share))).mean(axis=1), 0.975, method="higher"))
    group = {}
    for arm in ("random birth", "own"):
        helpers, none = (np.array([r["predators"] for r in of(what, arm)]) for what in ("all", "none"))
        diff = rng.choice(helpers, (analysis.RESAMPLES, len(helpers))).mean(axis=1) - rng.choice(none, (analysis.RESAMPLES, len(none))).mean(axis=1)
        group[arm] = {"all help": float(helpers.mean()), "nobody helps": float(none.mean()), "lower 95% bound of the difference": float(np.quantile(diff, 0.025, method="lower"))}
    dilemma_yes = bool(share_high < HELPERS_AT_START and group["random birth"]["lower 95% bound of the difference"] > 0)

    level_1 = lasts_passed and arises["following"]["verdict"] == "passed" and long["following"]["verdict"] == "passed"
    label = "level 1" if level_1 else "level 2" if lasts_passed else "level 3" if arises["following"]["verdict"] == "passed" else "no level"
    verdict = {"label": label, "dilemma": "yes" if dilemma_yes else "not shown", "cost": level.COST,
               "lasts": lasts, "arises": arises, "long run": long,
               "dilemma measures": {"helpers' share at the end of mixed runs, mean": float(share.mean()), "upper 95% bound": share_high,
                                    "share at the start": HELPERS_AT_START, "predators": group},
               "combinations": combos}
    (DATA / "verdict.json").write_text(json.dumps(verdict, indent=1))
    finish("judge", code, began, 0.0, {"label": label, "dilemma": verdict["dilemma"]})
    print("LABEL:", label, "| dilemma:", verdict["dilemma"])
    for name, part in (("lasts", lasts), ("arises", arises), ("long run", long)):
        for key, value in part.items():
            print(f"{name}, {key}: {value['verdict']}", value["criteria"])
    for t in combos:
        print(t["combo"], t["residents"], t["arm"], t["founder"], "trials", t["trials"], "fixed", t["tagged fixed"], "marker fixed", t["marker fixed"],
              "censored", t["censored"], "died out", t["died out"], "R", round(t["R"], 3), "interval", round(t["lower"], 3), round(t["upper"], 3))


if __name__ == "__main__":
    {"residents": residents, "calibration": calibration, "trials_a": trials_a, "interim": interim, "trials_b": trials_b,
     "dilemma": dilemma, "long_runs": long_runs, "judge": judge}[sys.argv[1]]()
