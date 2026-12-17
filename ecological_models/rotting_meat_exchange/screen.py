"""The registered screen (PREREG.md): does giving last when how much to give and how strictly to answer both evolve?

    ./.conda/bin/python -m ecological_models.rotting_meat_exchange.screen --out ecological_models/rotting_meat_exchange/data/screen
"""
import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.rotting_meat_exchange import world as w

DAYS, STRETCH, MUTATION, SEEDS, WORKERS = 1_000_000, 10_000, 0.02, 20, 28
#                 start, shuffled, mutation, seeds
ARMS = {"memory": (w.START, False, MUTATION, SEEDS), "shuffled": (w.START, True, MUTATION, SEEDS),
        "rare": (w.NEVER, False, MUTATION, SEEDS), "rare shuffled": (w.NEVER, True, MUTATION, SEEDS),
        "all give": (w.START, False, 0.0, SEEDS), "none give": (w.NEVER, False, 0.0, SEEDS),                      # references, nothing evolves
        "memory, mutation 0.005": (w.START, False, 0.005, 10), "memory, mutation 0.05": (w.START, False, 0.05, 10)}  # reported only
#                          population, newcomer, shuffled
INVASIONS = {2: {"never": ("memory", "never", False), "half-hearted": ("memory", "half-hearted", False), "neutral": ("memory", "neutral", False),
                 "always": ("memory", "always", False),      # reported only
                 "never, shuffled": ("memory", "never", True), "half-hearted, shuffled": ("memory", "half-hearted", True),
                 "neutral, shuffled": ("memory", "neutral", True)},
             1: {"giver": ("none give", "giver", False), "neutral": ("none give", "neutral", False), "never": ("all give", "never", False),
                 "never, shuffled": ("rare", "never", True), "neutral, shuffled": ("rare", "neutral", True)}}
TRIALS, LIMIT_DAYS = 1_000, 100_000                          # per population; then a trial counts as undecided
RARE_DAYS = 200                                              # 5 to 10 lifetimes: do the descendants of one newcomer grow in number?
LASTS, LOST, CHEATERS, MORE, ENOUGH, STRETCHES, ROBUST = 0.5, 0.25, 0.25, 1.05, 16, 45, 5
RESAMPLES = 10_000


def evolve(a):
    eco, arm, seed = a
    start, shuffled, mutation, _ = ARMS[arm]
    number = 1_000_000 + 10_000 * w.ECOLOGIES.index(eco) + 100 * list(ARMS).index(arm) + seed
    pop = w.population(200, start, number)
    n, days, o, _ = w.run(pop, 200, eco, DAYS, number, window=STRETCH, mutation=mutation, shuffled=shuffled)
    z = np.maximum(o[:, 0], 1)
    limited = np.maximum(o[:, 0] - o[:, 9], 1)
    series = dict(taken=o[:, 2] / np.maximum(o[:, 1], 1), N=o[:, 0] / STRETCH, cheaters=o[:, 12] / z, never=o[:, 8] / z, always=o[:, 9] / z,
                  kin=o[:, 14] / np.maximum(o[:, 13], 1), keep=o[:, 7] / z, limit=o[:, 11] / limited, forget=o[:, 10] / z, life=o[:, 0] / np.maximum(o[:, 4], 1))
    return dict(eco=eco, arm=arm, seed=seed, full=days == DAYS, **{k: np.round(v, 4).tolist() for k, v in series.items()}, final=pop[:n].tolist())


def newcomer(pop, i, kind):
    """The forager in row i becomes the newcomer: the same body, food and partner, another type."""
    pop[i, w.TAG] = 1
    if kind == "never":
        pop[i, w.L] = 0
    elif kind == "always":
        pop[i, w.L] = len(w.LIMIT) - 1
    elif kind == "half-hearted":
        pop[i, w.K] = min(pop[i, w.K] + 5, w.KEEP - 1)
    elif kind == "giver":
        pop[i, w.K], pop[i, w.L], pop[i, w.F] = w.START
    else:
        assert kind == "neutral"


def invade(a):
    """Share of trials in which everybody ends up descended from one newcomer, and the mean share of its descendants after RARE_DAYS.
    Every kind starts in the same rows with the same seeds."""
    eco, level, name, seed, final = a
    _, kind, shuffled = INVASIONS[level][name]
    n0 = len(final)
    start = np.zeros((w.MAXN, w.COLUMNS), np.int64)
    start[:n0] = final
    start[:n0, w.TAG] = 0
    r = np.random.default_rng([w.ECOLOGIES.index(eco), level, seed])
    won = undecided = 0
    rare = 0.0
    for _ in range(TRIALS):
        pop = start.copy()
        newcomer(pop, r.integers(n0), kind)
        s1, s2 = (int(x) for x in r.integers(2**31, size=2))
        n, _, _, _ = w.run(pop, n0, eco, RARE_DAYS, s1, shuffled=shuffled, stop=True)
        tagged = int(pop[:n, w.TAG].sum())
        rare += tagged / max(n, 1)
        if 0 < tagged < n:
            n, _, _, _ = w.run(pop, n, eco, LIMIT_DAYS, s2, shuffled=shuffled, stop=True)
            tagged = int(pop[:n, w.TAG].sum())
        won += n > 0 and tagged == n
        undecided += 0 < tagged < n
    return dict(eco=eco, level=level, name=name, seed=seed, won=won / TRIALS, undecided=undecided / TRIALS, rare=rare / TRIALS)


def judged(x):
    return np.asarray(x)[DAYS // STRETCH // 2:]


def lasts(run, full, cheaters=True):
    """full: the share of chances taken where everybody is of the start type."""
    t = judged(run["taken"]) >= LASTS * full
    return bool(run["full"] and t.sum() >= STRETCHES and t[-1] and (not cheaters or judged(run["cheaters"]).mean() <= CHEATERS))


def lost(run, full):
    return bool(run["full"] and judged(run["taken"]).mean() <= LOST * full)


def first_stage(runs, level):
    """The criteria that need no newcomers, for one ecology. runs: arm -> list of runs."""
    main, control = ("memory", "shuffled") if level == 2 else ("rare", "rare shuffled")
    if not all(r["full"] for a in ("all give", "none give") for r in runs[a]):       # no bar without its references
        return {"giving lasts": False, "more foragers": False, "control loses it": False}
    full = np.mean([judged(r["taken"]).mean() for r in runs["all give"]])
    none = np.mean([judged(r["N"]).mean() for r in runs["none give"]])
    return {"giving lasts": sum(lasts(r, full, level == 2) for r in runs[main]) >= ENOUGH,
            "more foragers": bool(np.mean([judged(r["N"]).mean() for r in runs[main]]) >= MORE * none),
            "control loses it": sum(lost(r, full) for r in runs[control]) >= ENOUGH}


def more_often(a, b):
    """Is a above b? 95% interval of the mean difference, resampling populations; a and b are per population, in the same order."""
    d = np.asarray(a) - np.asarray(b)
    m = d[np.random.default_rng(0).integers(len(d), size=(RESAMPLES, len(d)))].mean(1)
    return bool(np.quantile(m, 0.025) > 0)


def second_stage(inv, level):
    """inv: name -> takeovers, undecided trials and descendants while rare, per population. Undecided trials count against the conclusion."""
    low = {k: np.array([x["won"] for x in v]) for k, v in inv.items()}
    high = {k: low[k] + np.array([x["undecided"] for x in v]) for k, v in inv.items()}
    rare = {k: np.array([x["rare"] for x in v]) for k, v in inv.items()}

    def gains(a, b):                                         # more descendants while rare, and more takeovers
        return more_often(rare[a], rare[b]) and more_often(low[a], high[b])

    cheats = ["never, shuffled", "half-hearted, shuffled"] if level == 2 else ["never, shuffled"]
    dilemma = {"cheating pays without memory": all(gains(c, "neutral, shuffled") for c in cheats)}
    if level == 2:
        return {"never-giver selected out": gains("neutral", "never"),
                "half-hearted giver selected out": gains("neutral", "half-hearted"), **dilemma}
    return {"giver spreads": more_often(low["giver"], high["neutral"]), "giver beats never-giver": more_often(low["giver"], high["never"]), **dilemma}


def neighbours(eco):
    """Ecologies that differ in one value, by one step."""
    values = [(10, 20, 40), (1, 2), (0.0, 0.01), w.SEPARATE]
    out = []
    for i, v in enumerate(values):
        for j in (v.index(eco[i]) - 1, v.index(eco[i]) + 1):
            if 0 <= j < len(v):
                out.append((*eco[:i], v[j], *eco[i + 1:]))
    return out


def verdict(met):
    """met: ecology -> all criteria met. Robust: met, and so is at least half of its neighbours."""
    robust = [e for e in met if met[e] and 2 * sum(met[x] for x in neighbours(e)) >= len(neighbours(e))]
    return robust, "PASSED" if len(robust) >= ROBUST else "NOT PASSED"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    out = p.parse_args().out
    out.mkdir(parents=True)                                  # fails if it exists: nothing is overwritten
    w.run(w.population(200, w.START, 1), 200, w.ECOLOGIES[0], 10, 1)
    t = time.time()
    runs = {e: {a: [] for a in ARMS} for e in w.ECOLOGIES}
    with ProcessPoolExecutor(WORKERS) as pool, open(out / "runs.jsonl", "w") as f:
        for r in pool.map(evolve, [(e, a, s) for e in w.ECOLOGIES for a in ARMS for s in range(ARMS[a][3])]):
            runs[r["eco"]][r["arm"]].append(r)
            f.write(json.dumps(r) + "\n")
        print(f"runs done, {time.time() - t:.0f} s", flush=True)
        crit = {level: {e: first_stage(runs[e], level) for e in w.ECOLOGIES} for level in (2, 1)}
        todo = [(e, level, name, s, runs[e][v[0]][s]["final"]) for level in (2, 1) for e in w.ECOLOGIES if all(crit[level][e].values())
                for name, v in INVASIONS[level].items() for s in range(SEEDS)]       # the others can no longer meet that level
        inv = list(pool.map(invade, todo))
    (out / "invasions.json").write_text(json.dumps(inv))
    for level in (2, 1):
        for e in w.ECOLOGIES:
            if all(crit[level][e].values()):
                mine = {name: [x for x in inv if (x["eco"], x["level"], x["name"]) == (e, level, name)] for name in INVASIONS[level]}
                crit[level][e].update(second_stage(mine, level))
    result = {}
    for level in (2, 1):
        met = {e: len(c) == 6 and all(c.values()) for e, c in crit[level].items()}
        robust, word = verdict(met)
        result[f"level {level}"] = dict(verdict=word, met=sum(met.values()), robust=robust, criteria=[dict(eco=e, **c) for e, c in crit[level].items()])
        print(f"level {level}: {word}; met in {sum(met.values())} of {len(met)} ecologies, robust in {len(robust)} ({ROBUST} needed)")
        for e, c in crit[level].items():
            print("  ", e, ", ".join(f"{k}: {'yes' if v else 'no'}" for k, v in c.items()))
    (out / "verdict.json").write_text(json.dumps(result, indent=1))
    print(f"done, {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
