#!/usr/bin/env python3
"""Rung 9a theory screen: starvation (drafted 2026-12-03, after rung 8b's result).

Rung 8b's model (N = 2,000, delta = 0.01, kappa = 100, eligibility S >= kappa, F = 2,000 food units per step in
catches of L = 20), with one change: an individual whose store falls below a starvation line sigma after the step's
store update dies, and each starvation death is refilled by the usual birth draw (eligible parent, softmax over
delta S, cost kappa), so N stays fixed. The one random death per step of the Moran replacement stays.

What the screen computes, for candidate lines sigma = 25, 50, 64 and 75 (sigma < kappa, so a starving individual is
never an eligible parent):
1. Time without food: the steps t* a newborn (store kappa) takes to fall below sigma with no food and no gifts,
   (1 - delta)^t kappa < sigma, and the chance that it gets no catch in that time, (1 - 1/N)^(K t*).
2. PPG anchor: in `cooperative_hunting` a newborn predator starts with half its parent's energy (at least 2.4 when
   the parent is at the 4.8 threshold) and dies at 0, spending about 0.053 per step plus movement: about 45 steps
   without food. sigma = 64 gives the same time from kappa here (t* = 45).
3. A parent that pays kappa from a store S_p is left with S_p - kappa. With sigma > 0 it is below the line at once
   if S_p < kappa + sigma, and dies at the next store update unless that step's food and gifts lift it.
4. A store-only simulation as in rung 8b's screen, calibrated on rung 8b's measured end mixes and last-step gift
   balances (Poisson gift counts per type for the control and the unconditional arm, normal for the test and p0
   arms), with L = 20 catches, eligibility, the restricted softmax parent draw with fallback, the cost, starvation
   with refill, then the usual parent draw and uniform death. Fixed mix: every newborn takes the type of the
   individual it replaces (no mutation, no selection between types); births are counted by the parent's type.
   Refills follow the proposed rule: in increasing index order, eligibility from the current stores, fallback over
   everyone whose store is at least sigma at that moment (refilled newborns included); weights delta x current store.
   Gift balances are independent across steps (no partner correlation), and the Poisson fit cannot always match
   both measured moments (the achieved moments are printed), so starvation rates near sigma are exploratory.
   Reported per type: starvation deaths and births per individual-step x N, the barred share, the share of
   starvations that hit an individual within 20 steps after it paid for a birth (a timing association, not a cause),
   and per arm the total deaths per step (1 = rung 8b), the fallback draws and the unfunded share of refills, all
   over the measured window. sigma = 0 is shown as rung 8b (no line: a store with S >= 0 cannot
   fall below 0 without gifts given, so starvation at 0 would only hit givers).
   Not represented: partners, memory, mutation, selection between types.
5. The same simulation with eligibility S >= kappa + sigma: a parent must stay at or above the line after paying, so
   a store can fall below sigma only through the store update (leak, food, gifts), not through a birth.

Run from the repo root (about 4 min on 16 processes):
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9a_starvation.theory
"""

from __future__ import annotations

import csv
import math
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ..rung8a_food.theory import B, C, DELTA, F, KAPPA, N, STRATS, poisson_rates

CATCH = 20
K = F // CATCH
SIGMAS = (0.0, 25.0, 50.0, 64.0, 75.0)
RUNG8B_CSV = Path(__file__).resolve().parent.parent / "rung8b_lumpy_food" / "data" / "rung8b_replicates.csv"
SIM_STEPS = 30_000
SIM_BURN = 10_000
SIM_SEEDS = (11, 12, 13)
POST_BIRTH_WINDOW = 20
ARMS = (("test", "test"), ("p0", "p0"), ("shuffled", "control"), ("unconditional", "unconditional"))


def load_rung8b() -> dict:
    rows = list(csv.DictReader(RUNG8B_CSV.open()))
    out = {}
    for arm, _ in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]

        def mean(col: str) -> float:
            vals = [float(r[col]) for r in arm_rows if r[col] != ""]
            return sum(vals) / len(vals)

        for s in STRATS:
            out[(arm, s)] = {"freq": mean(f"final_{s}_frequency"), "pi_m": mean(f"last_payoff_{s}_mean"),
                             "pi_v": mean(f"last_payoff_{s}_var"),
                             "barred_late": mean(f"barred_share_late_{s}")}
    return out


def softmax_choice(rng, store, candidates):
    w = DELTA * store[candidates]
    p = np.exp(w - w.max())
    return int(candidates[rng.choice(len(candidates), p=p / p.sum())])


def store_sim(args) -> dict:
    arm, sigma, seed, m8b, margin = args
    bar = KAPPA + (sigma if margin else 0.0)
    rng = np.random.default_rng(seed)
    mix = {s: m8b[(arm, s)]["freq"] for s in STRATS}
    types = np.resize(np.repeat(np.arange(len(STRATS)), [int(round(mix[s] * N)) for s in STRATS]), N)
    if arm in ("test", "p0"):
        pm = np.array([m8b[(arm, s)]["pi_m"] for s in STRATS])
        ps = np.sqrt(np.array([m8b[(arm, s)]["pi_v"] for s in STRATS]))

        def draw():
            return rng.normal(pm[types], ps[types])
    else:
        rates = [poisson_rates(m8b[(arm, s)]["pi_m"], m8b[(arm, s)]["pi_v"], s != "ALLD") for s in STRATS]
        r_arr = np.array([r[0] for r in rates])
        g_arr = np.array([r[1] for r in rates])

        def draw():
            return B * rng.poisson(r_arr[types]) - C * rng.poisson(g_arr[types])

    ns = len(STRATS)
    store = np.full(N, KAPPA)
    last_paid = np.full(N, -10**9)
    present = np.zeros(ns)
    barred = np.zeros(ns)
    births = np.zeros(ns)
    starved = np.zeros(ns)
    starved_post_birth = 0
    deaths = 0
    fallback = 0
    refills_unfunded = 0
    measured_steps = 0

    def birth_for(dead_site, t, measure):
        # A refill: eligibility from the current stores (recomputed for every refill; the not yet refilled starving
        # individuals have S < sigma < bar); fallback over everyone with S >= sigma now (refilled newborns included).
        nonlocal fallback, refills_unfunded
        candidates = np.flatnonzero(store >= bar)
        if len(candidates) == 0:
            ok = np.flatnonzero(store >= sigma)
            if len(ok) == 0:
                raise RuntimeError("nobody with S >= sigma: the run would stop without a verdict")
            if measure:
                fallback += 1
                refills_unfunded += 1
            parent = softmax_choice(rng, store, ok)
        else:
            parent = softmax_choice(rng, store, candidates)
            store[parent] -= KAPPA
            last_paid[parent] = t
        if measure:
            births[types[parent]] += 1
        store[dead_site] = KAPPA
        last_paid[dead_site] = -10**9

    for t in range(SIM_STEPS):
        measure = t >= SIM_BURN
        income = CATCH * np.bincount(rng.integers(0, N, size=K), minlength=N).astype(float)
        store = ((1.0 - DELTA) * store + income) + draw()
        if sigma > 0.0:
            dead = np.flatnonzero(store < sigma)
            if measure:
                starved += np.bincount(types[dead], minlength=ns)
                starved_post_birth += int(np.sum(t - last_paid[dead] <= POST_BIRTH_WINDOW))
                deaths += len(dead)
            for site in dead:
                birth_for(site, t, measure)
        eligible = store >= bar
        if measure:
            measured_steps += 1
            present += np.bincount(types, minlength=ns)
            barred += np.bincount(types[~eligible], minlength=ns)
        candidates = np.flatnonzero(eligible)
        if len(candidates) == 0:
            fallback += int(measure)
            parent = softmax_choice(rng, store, np.arange(N))
            paid = False
        else:
            parent = softmax_choice(rng, store, candidates)
            paid = True
        death = int(rng.integers(0, N))
        if measure:
            deaths += 1
        if parent == death:
            continue
        if measure:
            births[types[parent]] += 1
        if paid:
            store[parent] -= KAPPA
            last_paid[parent] = t
        store[death] = KAPPA
        last_paid[death] = -10**9
    with np.errstate(invalid="ignore", divide="ignore"):
        return {"arm": arm, "sigma": sigma, "margin": margin, "barred": barred / present, "births": births / present * N,
                "starved": starved / present * N, "post_birth": starved_post_birth / max(starved.sum(), 1),
                "deaths_per_step": deaths / measured_steps, "fallback": fallback,
                "starved_per_step": starved.sum() / measured_steps,
                "refills_unfunded_share": refills_unfunded / max(starved.sum(), 1)}


def main() -> None:
    print("1. Time without food from kappa to sigma, and the chance of no catch in that time (L = 20, K = 100)")
    for sigma in SIGMAS[1:]:
        t_star = math.ceil(math.log(sigma / KAPPA) / math.log(1 - DELTA) - 1e-12)
        print(f"  sigma = {sigma:4.0f}: t* = {t_star:3d} steps; P(no catch in t*) = {(1 - 1 / N) ** (K * t_star):.3f};"
              f" a parent survives paying kappa only from S_p >= kappa + sigma = {KAPPA + sigma:.0f} without food")

    print("\n2. PPG anchor: newborn predator energy >= 2.4 (half the 4.8 threshold), death at 0, upkeep 0.053 per step"
          f" plus movement: about {2.4 / 0.053:.0f} steps without food (upkeep only); sigma = 64 gives t* = 45 here")

    m8b = load_rung8b()
    jobs = [(arm, sigma, seed, m8b, margin) for margin in (False, True) for arm, _ in ARMS for sigma in SIGMAS
            for seed in SIM_SEEDS if not (margin and sigma == 0.0)]
    with Pool(16) as pool:
        results = pool.map(store_sim, jobs)
    for margin in (False, True):
        title = ("5. The same with eligibility S >= kappa + sigma (a parent stays at or above the line after paying)"
                 if margin else "4. Store-only simulation, eligibility S >= kappa as in rung 8b")
        print(f"\n{title} ({SIM_STEPS} steps, measured after {SIM_BURN}; seeds {SIM_SEEDS}; L = {CATCH}),"
              " calibrated on rung 8b's end mixes and last-step gift balances")
        for arm, label in ARMS:
            print(f"  {label} (rung 8b {arm} end mix " + ", ".join(f"{s} {m8b[(arm, s)]['freq']:.3f}" for s in STRATS) + ")")
            if not margin and arm in ("shuffled", "unconditional"):
                rates = {s: poisson_rates(m8b[(arm, s)]["pi_m"], m8b[(arm, s)]["pi_v"], s != "ALLD") for s in STRATS}
                print("    gift-balance moments, measured in rung 8b -> achieved by the Poisson fit (mean / variance): "
                      + ", ".join(f"{s} {m8b[(arm, s)]['pi_m']:+.3f}/{m8b[(arm, s)]['pi_v']:.3f} -> "
                                  f"{B * rates[s][0] - C * rates[s][1]:+.3f}/{B * B * rates[s][0] + C * C * rates[s][1]:.3f}"
                                  for s in STRATS))
            for sigma in (SIGMAS[1:] if margin else SIGMAS):
                res = [r for r in results if r["arm"] == arm and r["sigma"] == sigma and r["margin"] == margin]
                barred = np.nanmean([r["barred"] for r in res], axis=0)
                births = np.nanmean([r["births"] for r in res], axis=0)
                starved = np.nanmean([r["starved"] for r in res], axis=0)
                print(f"    sigma = {sigma:4.0f}: deaths per step {np.mean([r['deaths_per_step'] for r in res]):.3f}"
                      f" (starvation {np.mean([r['starved_per_step'] for r in res]):.3f});"
                      f" starvations within {POST_BIRTH_WINDOW} steps after paying for a birth"
                      f" {np.mean([r['post_birth'] for r in res]):.2f}; fallback draws (measured) {sum(r['fallback'] for r in res)};"
                      f" unfunded share of refills {np.mean([r['refills_unfunded_share'] for r in res]):.3f}")
                print("      starved/indiv-step x N " + "  ".join(f"{s} {x:.3f}" for s, x in zip(STRATS, starved))
                      + " | births/indiv-step x N " + "  ".join(f"{s} {x:.3f}" for s, x in zip(STRATS, births))
                      + " | barred " + "  ".join(f"{s} {x:.3f}" for s, x in zip(STRATS, barred)))
            print("    rung 8b measured (sigma = 0, last 10,000 steps): barred "
                  + "  ".join(f"{s} {m8b[(arm, s)]['barred_late']:.3f}" for s in STRATS))


if __name__ == "__main__":
    main()
