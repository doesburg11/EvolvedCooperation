#!/usr/bin/env python3
"""Rung 9b re-screen on rung 10's ecology (2026-12-05, after rung 10 was met).

Rung 9b (conserved transfer: a gift moves energy one-to-one, b = c) was deferred on 2026-12-04 after its first
screen (`theory.py`, `THEORY_SCREEN_RUNG9B.md`), which estimated V(S), the expected future births of an individual
with store S, in rung 9a's ecology (fixed N, softmax parent draw). The user chose to repeat the screen once births
come at a threshold. This script repeats it in rung 10's ecology.

Rung 10's ecology (store-only, no gifts): delta = 0.01, F = 2,000 food units per step in K = 100 catches of
L = 20 to the living individuals (uniform), store update S <- (1 - delta) S + food - u, starvation below
sigma = 25 (not refilled), then every survivor with S >= R = 125 gives birth once (pays kappa = 100; the newborn
starts at kappa). With b = c a gift creates no energy, but it can still change who starves and who gives birth,
and through that N, the food per individual and the store distribution: the no-gift run is a baseline, not the
distribution a population with conserved gifts would settle at.

Why the upkeep is screened again: in rung 10 the upkeep u = 3 was set to cancel the most energy gifts can create
(3 (b - c) per individual-step). With b = c gifts create nothing, so the energy bound E <= 200,000 (so N <= 8,000)
holds for any u >= 0; rung 10's no-extinction argument (a catch recipient at 25 that gives 1.5 ends at
0.99 x 25 + 20 - u - 1.5 >= 25) holds for u <= 18.25, so for every upkeep screened here (u = 0, 1 and 3).

What it computes, for each u:
1. Population size, store distribution, births and starvations per step, turnover.
2. V(S): expected future births of an individual whose start-of-step store (where the step's gifts are given) is
   S, over the rest of its life; all living individuals sampled every SAMPLE_EVERY steps; V' by local-linear
   regression (Gaussian kernel, bandwidth H_BW); bootstrap over seeds.
3. The effective b / c of a small transfer, E[V'(S_recipient)] / E[V'(S_donor)]:
   a. independent of state (every rung so far: a reciprocator gives on its turn whatever the stores);
   b. the donor got a catch in the previous step, the recipient did not (sharing from a fresh catch);
   b2. the donor got a catch in the previous step, recipient independent of state (the donor sees only its own
       catch);
   c. the recipient's store is below a need line nu (nu = 35, 50, 75), donor independent of state;
   d. the donor in the top tenth of stores, the recipient in the bottom tenth (an upper bound on targeting).
   Compared with 1 (no gain) and with the TFT benchmark at w = 0.9 (b / c > 1.11; a reference value from the
   two-strategy game, not a derived threshold for this model). Ratios are also given at bandwidths 2.5 and 10.
4. How often need occurs: the share of start-of-step stores below nu, and the probability that a given individual
   is below nu in at least one of 10 consecutive steps (a pair's expected duration at w = 0.9 is 10 steps); the
   first screen's pilot found need too rare at nu = 50 (about 1% of stores) for reciprocity to collect the benefit.
Not represented: partners, memory, strategies, mutation, the gifts' own effect on the store distribution, and
transfers large enough that V' changes across them (0.5 per give, at most 1.5 per step).

Run from the repo root (about 10 min on 16 processes):
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9b_conserved_transfer.theory_rung10
"""

from __future__ import annotations

from multiprocessing import Pool

import numpy as np

N_START = 2000
DELTA = 0.01
KAPPA = 100.0
F = 2000
CATCH = 20
K = F // CATCH
SIGMA = 25.0
BAR = KAPPA + 25.0
W = 0.9
UPKEEPS = (0.0, 1.0, 3.0)
NEED_LINES = (35.0, 50.0, 75.0)
WINDOW = 10  # steps: a pair's expected duration at w = 0.9
STEPS = 120_000
BURN = 20_000
TAIL = 10_000  # samples need this many steps after them, so that (almost) every sampled individual has died
SAMPLE_EVERY = 250
SEEDS = tuple(range(41, 57))
H_BW = 5.0
GRID = np.arange(25.0, 225.0 + 1e-9, 2.5)


def sim(task: tuple[float, int]) -> dict:
    u, seed = task
    rng = np.random.default_rng(seed)
    store = np.full(N_START, KAPPA)
    ident = np.arange(N_START)
    births = np.zeros(N_START + 20 * STEPS, dtype=np.int64)  # lifetime births per individual id
    next_id = N_START
    caught = np.zeros(N_START, dtype=bool)  # got a catch in the previous step
    # Need windows: for each sampled individual, whether it is below nu in any of the next WINDOW start-of-step
    # stores (the sampled one included); tracked by id.
    need_any = {nu: np.zeros(N_START + 20 * STEPS, dtype=bool) for nu in NEED_LINES}
    window_ids: list[tuple[int, np.ndarray]] = []  # (end step, ids) of open windows
    window_results = {nu: [] for nu in NEED_LINES}
    samples_s, samples_id, samples_b0, samples_caught = [], [], [], []
    n_sum = 0.0
    births_sum = 0
    deaths_sum = 0
    measured = 0
    store_sum = 0.0
    store_sq = 0.0
    store_count = 0
    below = {nu: 0 for nu in NEED_LINES}

    for t in range(STEPS):
        n = len(store)
        measure = t >= BURN
        if measure:
            measured += 1
            n_sum += n
            store_sum += store.sum()
            store_sq += (store ** 2).sum()
            store_count += n
            for nu in NEED_LINES:
                below[nu] += int(np.sum(store < nu))
        # Need windows (start-of-step stores).
        while window_ids and window_ids[0][0] <= t:
            _, ids = window_ids.pop(0)
            for nu in NEED_LINES:
                window_results[nu].append(need_any[nu][ids].copy())
        if window_ids:
            for nu in NEED_LINES:
                need_any[nu][ident[store < nu]] = True
        if measure and t % SAMPLE_EVERY == 0 and t < STEPS - TAIL:
            samples_s.append(store.copy())
            samples_id.append(ident.copy())
            samples_b0.append(births[ident].copy())
            samples_caught.append(caught.copy())
            if not window_ids:  # one window open at a time keeps the flags separate
                for nu in NEED_LINES:
                    need_any[nu][:] = False
                    need_any[nu][ident[store < nu]] = True
                window_ids.append((t + WINDOW, ident.copy()))
        draws = rng.integers(0, n, size=K)
        food = CATCH * np.bincount(draws, minlength=n).astype(float)
        caught = food > 0
        store = (1.0 - DELTA) * store + food - u
        alive = store >= SIGMA
        if measure:
            deaths_sum += int(n - alive.sum())
        store, ident, caught = store[alive], ident[alive], caught[alive]
        parents = np.flatnonzero(store >= BAR)
        if len(parents):
            store[parents] -= KAPPA
            births[ident[parents]] += 1
            new_ids = np.arange(next_id, next_id + len(parents))
            next_id += len(parents)
            store = np.concatenate([store, np.full(len(parents), KAPPA)])
            ident = np.concatenate([ident, new_ids])
            caught = np.concatenate([caught, np.zeros(len(parents), dtype=bool)])
            if measure:
                births_sum += len(parents)
        if len(store) == 0:
            raise RuntimeError(f"u = {u}, seed {seed}: extinct at step {t}")

    s = np.concatenate(samples_s)
    ids = np.concatenate(samples_id)
    future = births[ids] - np.concatenate(samples_b0)
    mean = store_sum / store_count
    n_mean = n_sum / measured
    return {"u": u, "seed": seed, "s": s, "future": future.astype(float), "caught": np.concatenate(samples_caught),
            "n": n_mean, "births_per_step": births_sum / measured, "deaths_per_step": deaths_sum / measured,
            "turnovers_per_50k": deaths_sum / measured * 50_000 / n_mean, "mean": mean,
            "sd": float(np.sqrt(store_sq / store_count - mean ** 2)),
            "below": {nu: below[nu] / store_count for nu in NEED_LINES},
            "window": {nu: float(np.concatenate(window_results[nu]).mean()) for nu in NEED_LINES}}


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


def interp_slope(slope):
    ok = ~np.isnan(slope)
    return lambda x: np.interp(x, GRID[ok], slope[ok])


def report(u: float, results: list[dict]) -> None:
    print(f"\n=== u = {u} ({len(results)} seeds x {STEPS:,} steps, measured after {BURN:,}) ===")
    for key, label in (("n", "mean N"), ("mean", "mean store"), ("sd", "sd of stores"),
                       ("births_per_step", "births per step"), ("deaths_per_step", "starvations per step"),
                       ("turnovers_per_50k", "turnovers per 50,000 steps")):
        vals = [r[key] for r in results]
        print(f"  {label}: {np.mean(vals):.3f} (seeds {min(vals):.3f}-{max(vals):.3f})")
    s = np.concatenate([r["s"] for r in results])
    future = np.concatenate([r["future"] for r in results])
    caught = np.concatenate([r["caught"] for r in results])
    q = np.quantile(s, [0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99])
    print("  start-of-step store quantiles 1/10/25/50/75/90/99%: " + ", ".join(f"{v:.1f}" for v in q))
    for nu in NEED_LINES:
        b = np.mean([r["below"][nu] for r in results])
        w = np.mean([r["window"][nu] for r in results])
        print(f"  need line {nu:.0f}: share of stores below {b:.4f}; below in at least one of {WINDOW} consecutive"
              f" steps {w:.4f}")

    print(f"  V(S), expected future births ({len(s):,} samples; mean {future.mean():.4f}):")
    val, slope = local_linear(s, future, GRID, H_BW)
    rng = np.random.default_rng(0)
    boot = []
    for _ in range(20):
        pick = rng.integers(0, len(results), size=len(results))
        bs = np.concatenate([results[i]["s"] for i in pick])
        bf = np.concatenate([results[i]["future"] for i in pick])
        boot.append(local_linear(bs, bf, GRID, H_BW)[1])
    boot = np.array(boot)
    for g, v, d, lo, hi in zip(GRID, val, slope, np.nanpercentile(boot, 5, axis=0), np.nanpercentile(boot, 95, axis=0)):
        if g % 12.5 == 0 and not np.isnan(v):
            print(f"    S = {g:6.1f}: V = {v:.4f}, V' x 100 = {100 * d:.4f} (bootstrap 90%: {100 * lo:.4f} to"
                  f" {100 * hi:.4f})")

    vprime = interp_slope(slope)
    lo10, hi10 = np.quantile(s, [0.1, 0.9])
    cases = {"a. independent of state": (s, s),
             "b. donor caught in the previous step, recipient did not": (s[caught], s[~caught]),
             "b2. donor caught in the previous step, recipient independent of state": (s[caught], s)}
    for nu in NEED_LINES:
        cases[f"c. recipient below {nu:.0f}, donor independent of state"] = (s, s[s < nu])
    cases["d. donor in the top tenth, recipient in the bottom tenth"] = (s[s >= hi10], s[s <= lo10])
    print(f"  Effective b / c, E[V'(S_recipient)] / E[V'(S_donor)] (1 = no gain; TFT benchmark at w = {W}:"
          f" > {1 / W:.2f}):")
    other = {bw: interp_slope(local_linear(s, future, GRID, bw)[1]) for bw in (2.5, 10.0)}
    for label, (sd_, sr_) in cases.items():
        ratio = vprime(sr_).mean() / vprime(sd_).mean()
        boots = [interp_slope(b)(sr_).mean() / interp_slope(b)(sd_).mean() for b in boot]
        alt = ", ".join(f"bw {bw}: {f(sr_).mean() / f(sd_).mean():.3f}" for bw, f in other.items())
        print(f"    {label}: {ratio:.3f} (bootstrap 90%: {np.percentile(boots, 5):.3f}-{np.percentile(boots, 95):.3f};"
              f" {alt}); donor mean store {sd_.mean():.1f}, recipient {sr_.mean():.1f}")


def main() -> None:
    print("Donation game in energy with b = c = 0.5: T = 0.5, R = 0, P = 0, S = -0.5 (R = P)")
    tasks = [(u, seed) for u in UPKEEPS for seed in SEEDS]
    with Pool(16) as pool:
        results = pool.map(sim, tasks)
    for u in UPKEEPS:
        report(u, [r for r in results if r["u"] == u])


if __name__ == "__main__":
    main()
