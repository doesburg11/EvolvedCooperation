"""Which loosening lets slackers in? Memory runs of the screen with demand and/or forgiveness frozen (DIAGNOSTIC.md).

    .conda/bin/python -m ecological_models.joint_harvest_reciprocity.diagnose --out <dir> [--workers 28]
"""
from __future__ import annotations

import argparse
import itertools
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit

from ecological_models.joint_harvest_reciprocity import screen as s

ARMS = {"free": (), "demand": (1,), "forgiveness": (4,), "both": (1, 4)}  # frozen traits
KERNELS = ("step", "any")
GENERATIONS, SEEDS, BEFORE = 20_000, 10, 50
HELP, HELP_LOW = 0.50, 0.25
SEED = 20_261_214
FORGIVE_START = 1  # level: 1 in 3


def resident(e):
    return np.array([e, e, 1, 1, FORGIVE_START])


def holds_at_start(eco) -> bool:
    k, h, c, rounds, error = eco
    pay, stay = s.pair_payoffs(k, h, s.COST[c]), 1 - 1 / rounds
    e = s.best_effort(pay)
    types, counts = resident(e)[None, :], np.array([s.N])
    income, effort = s.with_memory(types, counts, pay, stay, error, s.FORGIVE)
    gain = s.slackers_lose(types, counts, income, effort, pay, stay, error, s.FORGIVE, s.TRAITS, s.SLACK)[1]
    return bool(gain == 0 and effort[0] >= s.KEPT * e)


@njit(cache=True)
def evolve(pop, pay, stay, error, any_level, frozen, generations, keep, before, seed, traits, forgive, mu, floor):
    """The screen's memory run (base 0) with frozen traits. Returns the share of the last half with effort >= keep; the first
    generation below keep (-1: never); the first with a loosened majority (-1: never); demand and forgiveness `before`
    generations before the collapse (nan if it came earlier or never); mean effort over the last half."""
    np.random.seed(seed)
    n = pop.shape[0]
    d0, f0 = pop[0, 1], pop[0, 4]
    pop = pop.copy()
    dem, forg = np.zeros(generations), np.zeros(generations)
    steady, total, fall, loose = 0, 0.0, -1, -1
    for g in range(generations):
        types, counts, _ = s.group(pop)
        income, effort = s.with_memory(types, counts, pay, stay, error, forgive)
        mean = (effort * counts).sum() / n
        if g >= generations // 2:
            steady += mean >= keep
            total += mean
        lax = 0
        for a in range(types.shape[0]):
            dem[g] += types[a, 1] * counts[a] / n
            forg[g] += forgive[types[a, 4]] * counts[a] / n
            lax += counts[a] * (types[a, 1] < d0 or types[a, 4] > f0)
        if fall < 0 and mean < keep:
            fall = g
        if loose < 0 and 2 * lax > n:
            loose = g
        fit = np.empty(types.shape[0])
        for a in range(types.shape[0]):
            fit[a] = counts[a] * max(floor, income[a])
        cum = np.cumsum(fit)
        new = np.empty_like(pop)
        for i in range(n):
            a = min(np.searchsorted(cum, np.random.random() * cum[-1], side="right"), types.shape[0] - 1)
            new[i] = types[a]
            if np.random.random() < mu:
                q = np.random.randint(0, traits.shape[0])
                if any_level or traits[q] == 2:
                    v = np.random.randint(0, traits[q] - 1)
                    v += v >= new[i, q]
                else:
                    v = new[i, q] + (1 if np.random.random() < 0.5 else -1)
                    if v < 0 or v >= traits[q]:
                        v = 1 if v < 0 else traits[q] - 2
                if not frozen[q]:
                    new[i, q] = v
        pop = new
    at = fall - before
    half = generations - generations // 2
    return pop, steady / half, fall, loose, dem[at] if at >= 0 else np.nan, forg[at] if at >= 0 else np.nan, total / half


def run_one(task) -> dict:
    eco, kernel, arm, b = task
    k, h, c, rounds, error = eco
    pay = s.pair_payoffs(k, h, s.COST[c])
    e = s.best_effort(pay)
    frozen = np.zeros(5, np.bool_)
    frozen[list(ARMS[arm])] = True
    key = [SEED, s.STEEP.index(k), s.NEED.index(h), c, s.ROUNDS.index(rounds), s.ERROR.index(error), KERNELS.index(kernel),
           list(ARMS).index(arm), b]
    seed = int(np.random.SeedSequence(key).generate_state(1)[0])
    o = evolve(np.tile(resident(e), (s.N, 1)), pay, 1 - 1 / rounds, error, kernel == "any", frozen, GENERATIONS, s.KEPT * e, BEFORE, seed,
               s.TRAITS, s.FORGIVE, s.MU, s.FLOOR)
    return {"eco": list(eco), "kernel": kernel, "arm": arm, "b": b, "steady": o[1], "fall": o[2], "loose": o[3], "demand": o[4] / e,
            "forgive": o[5], "effort": o[6] / e}


def summary(results, n_boot=10_000) -> dict:
    groups = sorted({tuple(r["eco"][:3]) for r in results})
    of = {g: i for i, g in enumerate(groups)}
    held, runs = np.zeros((len(groups), len(ARMS))), np.zeros((len(groups), len(ARMS)))
    for r in results:
        i, j = of[tuple(r["eco"][:3])], list(ARMS).index(r["arm"])
        held[i, j] += r["steady"] >= s.STEADY
        runs[i, j] += 1
    pick = np.random.default_rng(0).integers(0, len(groups), (n_boot, len(groups)))
    share, boot = held.sum(0) / runs.sum(0), held[pick].sum(1) / runs[pick].sum(1)
    out, helps = {"share_held": dict(zip(ARMS, share.tolist(), strict=True))}, {}
    for j, arm in enumerate(ARMS):
        if j:
            gain, low, high = share[j] - share[0], *np.quantile(boot[:, j] - boot[:, 0], [0.025, 0.975])
            helps[arm] = bool(gain >= HELP and low > HELP_LOW)
            out[f"gain_{arm}"] = [float(gain), float(low), float(high)]
    d, f, both = (helps[a] for a in ("demand", "forgiveness", "both"))
    out["reading"] = ("either" if d and f else "demand" if d else "forgiveness" if f else "only both" if both else "bar not met")
    x = [r for r in results if r["arm"] == "free" and r["fall"] >= 0]
    out["free_arm"] = {"collapsed": len(x), "loosened_first": sum(0 <= r["loose"] < r["fall"] for r in x),
                       "median_collapse": float(np.median([r["fall"] for r in x])) if x else None,
                       "collapsed_before_50": sum(r["fall"] < BEFORE for r in x),
                       "demand_before": float(np.nanmean([r["demand"] for r in x])) if x else None,
                       "forgive_before": float(np.nanmean([r["forgive"] for r in x])) if x else None}
    cells = itertools.product(s.ROUNDS, s.ERROR, KERNELS)
    out["by_cell"] = {f"{r}_{e}_{k}": {a: float(np.mean([q["steady"] >= s.STEADY for q in results
                                                          if q["eco"][3:] == [r, e] and q["kernel"] == k and q["arm"] == a] or [np.nan]))
                                        for a in ARMS} for r, e, k in cells}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=28)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    todo = list(itertools.product([e for e in s.ecologies() if holds_at_start(e)], KERNELS, ARMS, range(SEEDS)))
    np.random.default_rng(1).shuffle(order := np.arange(len(todo)))
    t0, results = time.time(), []
    with ProcessPoolExecutor(a.workers) as pool, (a.out / "results.jsonl").open("w") as f:
        for n, r in enumerate(pool.map(run_one, [todo[i] for i in order], chunksize=8), 1):
            results.append(r)
            f.write(json.dumps(r) + "\n")
            if n % 1000 == 0:
                print(f"{n}/{len(todo)} runs, {(time.time() - t0) / 60:.1f} min", flush=True)
    out = summary(results)
    (a.out / "summary.json").write_text(json.dumps(out, indent=1))
    print("done", out["reading"])


if __name__ == "__main__":
    main()
