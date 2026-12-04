#!/usr/bin/env python3
"""Rung 9b theory screen: conserved transfer (drafted 2026-12-04, after rung 9a's result and its addendum).

Rung 9b's planned change: a gift moves energy one-to-one (b = c in energy). Any benefit to the recipient must then
come from its state. This screen asks whether that can happen in rung 9a's ecology, before a model is written.

Rung 9a's ecology (N = 2,000, delta = 0.01, kappa = 100, F = 2,000 food units per step in catches of L = 20,
starvation below sigma = 25 with refills, birth bar kappa + 25, parent drawn with the softmax over delta S at
temperature 1 among the eligible, one random death per step). With b = c every gift is a pure transfer, so a
population's total store no longer depends on how much it gives: the screen runs the store dynamics without gifts
(the reference store distribution of any population whose gifts are conserved and balanced on average).

What it computes:
1. The donation game in energy: T = c, R = 0, P = 0, S = -c. R = P, so mutual giving pays no more than mutual
   refusal, and the usual TFT benchmark w > c / b = 1 cannot be met. A gift can pay only if a unit of energy raises
   the recipient's fitness more than it lowers the donor's.
2. The stationary store distribution, starvation and birth rates (store-only simulation, as in rung 9a's screen).
3. V(S): the expected number of future births (usual and refill births) of an individual whose store at the start
   of a step (where gifts are given) is S, over the rest of its life. This is the fitness currency of a fixed
   population with one random death per step: each birth places a newborn with store kappa. Estimated from all
   individuals sampled every SAMPLE_EVERY steps; V' by local-linear regression (Gaussian kernel, bandwidth H_BW).
4. The effective b / c of a small transfer, E[V'(S_recipient)] / E[V'(S_donor)], for four ways of choosing donor
   and recipient:
   a. independent of state (what every rung so far has: a reciprocator gives on its turn whatever its store);
   b. the donor got a catch in the previous step, the recipient did not (sharing from a fresh catch);
   c. the recipient's store is below 50 (giving to the needy), donor independent of state;
   d. the donor in the top tenth of stores, the recipient in the bottom tenth (an upper bound on targeting).
   Each is compared with 1 (no gain) and with the TFT benchmark at the test arm's persistence w = 0.9, b / c > 1.11
   (a benchmark for the two-strategy game, not a threshold of this five-strategy model).
Not represented: partners, memory, strategies, mutation, the gifts' own effect on the store distribution, and
transfers large enough that V' changes across them (the transfer is 0.5 per give, about 1.5 per step).

Run from the repo root (a few minutes on 16 processes):
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9b_conserved_transfer.theory
"""

from __future__ import annotations

from multiprocessing import Pool

import numpy as np

N = 2000
DELTA = 0.01
KAPPA = 100.0
F = 2000
CATCH = 20
K = F // CATCH
SIGMA = 25.0
BAR = KAPPA + 25.0
C = 0.5
W = 0.9
STEPS = 220_000
BURN = 20_000
TAIL = 20_000  # samples need this many steps after them, so that (almost) every sampled individual has died
SAMPLE_EVERY = 500
SEEDS = tuple(range(21, 37))
H_BW = 10.0
GRID = np.arange(0.0, 400.0 + 1e-9, 5.0)


def softmax_choice(rng, store, candidates):
    w = DELTA * store[candidates]
    p = np.exp(w - w.max())
    return int(candidates[rng.choice(len(candidates), p=p / p.sum())])


def sim(seed: int) -> dict:
    rng = np.random.default_rng(seed)
    store = np.full(N, KAPPA)
    ident = np.arange(N)
    births = np.zeros(N + 3 * STEPS, dtype=np.int64)  # lifetime births per individual id
    next_id = N
    caught = np.zeros(N, dtype=bool)  # got a catch in the previous step's food
    samples_s, samples_id, samples_b0, samples_caught = [], [], [], []
    starved = 0
    usual_births = 0
    refills = 0
    barred = 0.0
    measured = 0
    store_sum = 0.0
    store_sq = 0.0

    def newborn(site):
        nonlocal next_id
        ident[site] = next_id
        next_id += 1
        store[site] = KAPPA

    for t in range(STEPS):
        if t >= BURN and t % SAMPLE_EVERY == 0 and t < STEPS - TAIL:
            # The store at the start of the step: where the step's gifts are given.
            samples_s.append(store.copy())
            samples_id.append(ident.copy())
            samples_b0.append(births[ident].copy())
            samples_caught.append(caught.copy())
        draws = rng.integers(0, N, size=K)
        food = CATCH * np.bincount(draws, minlength=N).astype(float)
        caught = food > 0
        store = (1.0 - DELTA) * store + food
        dead = np.flatnonzero(store < SIGMA)
        measure = t >= BURN
        if measure:
            starved += len(dead)
        for site in dead:
            cand = np.flatnonzero(store >= BAR)
            if len(cand):
                parent = softmax_choice(rng, store, cand)
                store[parent] -= KAPPA
            else:
                parent = softmax_choice(rng, store, np.flatnonzero(store >= SIGMA))
            births[ident[parent]] += 1
            refills += int(measure)
            newborn(site)
        eligible = store >= BAR
        if measure:
            measured += 1
            barred += 1.0 - eligible.mean()
            store_sum += store.mean()
            store_sq += (store ** 2).mean()
        cand = np.flatnonzero(eligible)
        parent = softmax_choice(rng, store, cand if len(cand) else np.arange(N))
        death = int(rng.integers(0, N))
        if parent == death:
            continue
        if len(cand):
            store[parent] -= KAPPA
        births[ident[parent]] += 1
        usual_births += int(measure)
        newborn(death)

    s = np.concatenate(samples_s)
    ids = np.concatenate(samples_id)
    future = births[ids] - np.concatenate(samples_b0)
    mean = store_sum / measured
    return {"s": s, "future": future.astype(float), "caught": np.concatenate(samples_caught),
            "starved_per_step": starved / measured, "usual_per_step": usual_births / measured,
            "refills_per_step": refills / measured, "barred": barred / measured, "mean": mean,
            "sd": float(np.sqrt(store_sq / measured - mean ** 2))}


def local_linear(x, y, grid, bw):
    """Local-linear fit of y on x at each grid point (Gaussian kernel): value and slope."""
    values, slopes = [], []
    for g in grid:
        w = np.exp(-0.5 * ((x - g) / bw) ** 2)
        if w.sum() < 50.0:
            values.append(np.nan)
            slopes.append(np.nan)
            continue
        xm = np.average(x, weights=w)
        ym = np.average(y, weights=w)
        sxx = np.average((x - xm) ** 2, weights=w)
        sxy = np.average((x - xm) * (y - ym), weights=w)
        slope = sxy / sxx
        values.append(ym + slope * (g - xm))
        slopes.append(slope)
    return np.array(values), np.array(slopes)


def main() -> None:
    print("1. Donation game in energy with b = c = 0.5: T = 0.5, R = 0, P = 0, S = -0.5 (R = P: mutual giving pays no"
          " more than mutual refusal); TFT benchmark w > c / b = 1 cannot be met")
    with Pool(16) as pool:
        results = pool.map(sim, SEEDS)
    s = np.concatenate([r["s"] for r in results])
    future = np.concatenate([r["future"] for r in results])
    caught = np.concatenate([r["caught"] for r in results])
    print(f"\n2. Store-only simulation without gifts ({len(SEEDS)} seeds x {STEPS:,} steps, measured after {BURN:,})")
    for key, label in (("mean", "mean store"), ("sd", "sd of stores"), ("barred", "barred share (S < 125)"),
                       ("starved_per_step", "starvations per step"), ("usual_per_step", "usual births per step"),
                       ("refills_per_step", "refill births per step")):
        vals = [r[key] for r in results]
        print(f"  {label}: {np.mean(vals):.4f} (seeds {min(vals):.4f}-{max(vals):.4f})")
    q = np.quantile(s, [0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99])
    print("  store quantiles 1/10/25/50/75/90/99%: " + ", ".join(f"{v:.1f}" for v in q))
    print(f"  share of start-of-step stores below 50: {np.mean(s < 50):.4f}; below sigma + 5: {np.mean(s < 30):.5f}")

    print(f"\n3. V(S): expected future lifetime births ({len(s):,} samples; mean {future.mean():.4f})")
    val, slope = local_linear(s, future, GRID, H_BW)
    # Bootstrap over seeds for the slope.
    rng = np.random.default_rng(0)
    boot = []
    for _ in range(20):
        pick = rng.integers(0, len(results), size=len(results))
        bs = np.concatenate([results[i]["s"] for i in pick])
        bf = np.concatenate([results[i]["future"] for i in pick])
        boot.append(local_linear(bs, bf, GRID, H_BW)[1])
    boot = np.array(boot)
    for g, v, d, lo, hi in zip(GRID, val, slope, np.nanpercentile(boot, 5, axis=0), np.nanpercentile(boot, 95, axis=0)):
        if g % 25 == 0 and not np.isnan(v):
            print(f"  S = {g:5.0f}: V = {v:.4f}, V' x 100 = {100 * d:.4f} (bootstrap 90%: {100 * lo:.4f} to {100 * hi:.4f})")

    def vprime(x):
        return np.interp(x, GRID[~np.isnan(slope)], slope[~np.isnan(slope)])

    print("\n4. Effective b / c of a small transfer, E[V'(S_recipient)] / E[V'(S_donor)]"
          f" (1 = no gain; TFT benchmark at w = {W}: > {1 / W:.2f})")
    lo10, hi10 = np.quantile(s, [0.1, 0.9])
    cases = {
        "a. independent of state": (s, s),
        "b. donor caught in the previous step, recipient did not": (s[caught], s[~caught]),
        "c. recipient below 50, donor independent of state": (s, s[s < 50]),
        "d. donor in the top tenth, recipient in the bottom tenth": (s[s >= hi10], s[s <= lo10]),
    }
    for label, (sd_, sr_) in cases.items():
        ratio = vprime(sr_).mean() / vprime(sd_).mean()
        boots = []
        for b in boot:
            ok = ~np.isnan(b)
            vp = lambda x, b=b, ok=ok: np.interp(x, GRID[ok], b[ok])  # noqa: E731
            boots.append(vp(sr_).mean() / vp(sd_).mean())
        print(f"  {label}: {ratio:.3f} (bootstrap 90%: {np.percentile(boots, 5):.3f}-{np.percentile(boots, 95):.3f});"
              f" donor mean store {sd_.mean():.1f}, recipient {sr_.mean():.1f}")


if __name__ == "__main__":
    main()
