#!/usr/bin/env python3
"""Rung 10 theory screen: population size follows food (drafted 2026-12-04, after rung 9a and the 9b screen).

The planned change (ladder plan, rung 10): starvation deaths are no longer refilled and births are limited only by
energy; the total food inflow is fixed (F = 2,000 units per step in catches of 20, whatever N is), with a
maintenance cost per step, so the carrying capacity is finite.

Candidate rules screened here (store-only, no partners or strategies):
- Store update: S <- (1 - delta) S + food - u + pi (rung 9a's update minus an upkeep u per individual-step).
- Starvation: every individual with S < sigma = 25 after the update dies; it is not refilled.
- Births at a threshold: then every individual with S >= R = kappa + 25 = 125 gives birth once, pays kappa = 100,
  and the newborn starts at kappa (not eligible in its first step). No softmax draw.
- Optional background death: each individual dies with probability d per step (d = 0, or 1 / 2,000, the per-capita
  death rate of the Moran replacement at N = 2,000).
- Gift balances pi per individual-step: "cooperative" normal with rung 9a's test-arm last-step mean and variance
  (2.5, 0.95; gifts create energy, b > c); "full cooperation" the most a population can gain (every pair gives at
  all 6 turns, 5% fail: mean 3 x 0.95 x (b - c) = 2.85, variance 0.356); "defecting" 0 (rung 9a's control: about
  0). No partners: the balance is drawn independently each step.
- Mixed check: 95% "reciprocators" (balance as "cooperative") and 5% ALLD (rung 9a's test-arm ALLD balance, mean
  1.346, variance 1.283), fixed types inherited by newborns, no mutation; the ALLD share after 40,000 steps, at
  u = 3.0 and 3.5, d = 0. Balances do not respond to the mix (ALLD's would fall as reciprocators learn, and
  reciprocators' would fall as ALLD spreads).

The point: gifts still create energy (b > c). Without an upkeep, a cooperative population's income per individual
does not fall to zero as N grows (2.5 per step from gifts alone, against a leak of 0.25 at the line), so it can grow
without bound. The upkeep u must exceed the gift surplus for N to be finite. Reported for each u and d: whether N
stays below the cap of 20,000; N, mean store, births, starvations and background deaths per step, and turnovers in
50,000 steps (deaths / mean N), averaged over the last 20,000 of 40,000 steps, 3 seeds, starting from N = 2,000 at
store kappa.

Run from the repo root (a few minutes):
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung10_population.theory
"""

from __future__ import annotations

from multiprocessing import Pool

import numpy as np

DELTA = 0.01
KAPPA = 100.0
SIGMA = 25.0
BAR = KAPPA + 25.0
F = 2000
CATCH = 20
K = F // CATCH
CAP = 20_000
STEPS = 40_000
MEASURE = 20_000
SEEDS = (31, 32, 33)
N0 = 2000
GIFT = {"cooperative": (2.5, 0.95), "full cooperation": (2.85, 0.356), "defecting": (0.0, 0.0)}
# Mixed check: fixed types, newborns take the parent's type (no mutation); rung 9a test-arm last-step balances.
MIXED = {"reciprocators": (2.5, 0.95, 0.95), "ALLD": (1.346, 1.283, 0.05)}  # mean, variance, start share
MIXED_UPKEEPS = (3.0, 3.5)
UPKEEPS = (0.0, 1.0, 2.0, 2.5, 3.0, 3.5, 4.0)
BACKGROUND = (0.0, 1.0 / 2000)


def sim(task):
    scenario, u, d, seed = task
    rng = np.random.default_rng(seed)
    gm, gv = GIFT[scenario]
    store = np.full(N0, KAPPA)
    totals = {"n": 0.0, "store": 0.0, "births": 0, "starved": 0, "background": 0}
    measured = 0
    for t in range(STEPS):
        n = len(store)
        if n == 0:
            return {"task": task, "extinct_at": t}
        if n > CAP:
            return {"task": task, "over_cap_at": t}
        food = CATCH * np.bincount(rng.integers(0, n, size=K), minlength=n).astype(float)
        pi = rng.normal(gm, np.sqrt(gv), size=n) if gv > 0 else np.full(n, gm)
        store = (1.0 - DELTA) * store + food - u + pi
        alive = store >= SIGMA
        starved = int(n - alive.sum())
        background = 0
        if d > 0:
            killed = alive & (rng.random(n) < d)
            background = int(killed.sum())
            alive &= ~killed
        store = store[alive]
        parents = store >= BAR
        store[parents] -= KAPPA
        births = int(parents.sum())
        store = np.concatenate([store, np.full(births, KAPPA)])
        if t >= STEPS - MEASURE:
            measured += 1
            totals["n"] += len(store)
            totals["store"] += float(store.mean()) if len(store) else 0.0
            totals["births"] += births
            totals["starved"] += starved
            totals["background"] += background
    mean_n = totals["n"] / measured
    deaths = (totals["starved"] + totals["background"]) / measured
    return {"task": task, "n": mean_n, "store": totals["store"] / measured, "births": totals["births"] / measured,
            "starved": totals["starved"] / measured, "background": totals["background"] / measured,
            "turnovers_50k": deaths * 50_000 / mean_n if mean_n else float("nan")}


def mixed(task):
    u, seed = task
    rng = np.random.default_rng(seed)
    names = list(MIXED)
    types = rng.choice(len(names), size=N0, p=[MIXED[k][2] for k in names])
    gm = np.array([MIXED[k][0] for k in names])
    gs = np.sqrt(np.array([MIXED[k][1] for k in names]))
    store = np.full(N0, KAPPA)
    share_at = {}
    for t in range(STEPS):
        n = len(store)
        if n == 0 or n > CAP:
            return {"task": task, "stopped_at": t, "n": n}
        food = CATCH * np.bincount(rng.integers(0, n, size=K), minlength=n).astype(float)
        store = (1.0 - DELTA) * store + food - u + rng.normal(gm[types], gs[types])
        alive = store >= SIGMA
        store, types = store[alive], types[alive]
        parents = store >= BAR
        store[parents] -= KAPPA
        store = np.concatenate([store, np.full(int(parents.sum()), KAPPA)])
        types = np.concatenate([types, types[parents]])
        if (t + 1) in (1_000, 5_000, 10_000, 20_000, 40_000):
            share_at[t + 1] = float(np.mean(types == names.index("ALLD")))
    return {"task": task, "alld_share": share_at, "n": len(store)}


def main():
    with Pool(6) as pool:
        mixed_results = pool.map(mixed, [(u, seed) for u in MIXED_UPKEEPS for seed in SEEDS])
    tasks = [(s, u, d, seed) for s in GIFT for u in UPKEEPS for d in BACKGROUND for seed in SEEDS]
    with Pool(16) as pool:
        results = pool.map(sim, tasks)
    print("Store-only screen, variable N (threshold births at S >= 125, starvation below 25 not refilled, F = 2,000 in"
          f" catches of 20); {STEPS:,} steps from N = {N0:,}, measured over the last {MEASURE:,}; seeds {SEEDS}")
    for s in GIFT:
        print(f"\n{s} (gift balance mean {GIFT[s][0]}, variance {GIFT[s][1]})")
        for u in UPKEEPS:
            for d in BACKGROUND:
                res = [r for r in results if r["task"][:3] == (s, u, d)]
                bad = [r for r in res if "n" not in r]
                label = f"  u = {u:3.1f}, d = {d:.4f}: "
                if bad:
                    print(label + "; ".join(f"seed {r['task'][3]}: " + (f"over the cap of {CAP:,} at step {r['over_cap_at']:,}"
                                                                  if "over_cap_at" in r else f"extinct at step {r['extinct_at']:,}")
                                             for r in bad)
                          + (f" ({len(res) - len(bad)} other seeds finite)" if len(bad) < len(res) else ""))
                    continue

                def m(k):
                    return np.mean([r[k] for r in res])
                print(label + f"N {m('n'):8.0f} (seeds {min(r['n'] for r in res):.0f}-{max(r['n'] for r in res):.0f}),"
                      f" mean store {m('store'):6.1f}, births/step {m('births'):6.2f}, starved/step {m('starved'):6.2f},"
                      f" background/step {m('background'):5.2f}, turnovers per 50,000 steps {m('turnovers_50k'):6.1f}")
    print("\nMixed check: 95% reciprocators (balance mean 2.5) and 5% ALLD (balance mean 1.346), fixed types, d = 0;"
          " ALLD share at steps 1,000 / 5,000 / 10,000 / 20,000 / 40,000")
    for r in mixed_results:
        u, seed = r["task"]
        if "stopped_at" in r:
            print(f"  u = {u}, seed {seed}: stopped at step {r['stopped_at']} with N = {r['n']}")
        else:
            print(f"  u = {u}, seed {seed}: " + " / ".join(f"{v:.3f}" for v in r["alld_share"].values())
                  + f"; final N {r['n']}")


if __name__ == "__main__":
    main()
