#!/usr/bin/env python3
"""Rung 8b theory screen: lumpy food (drafted 2026-12-03, after rung 8a's result).

Rung 8a's model (N = 2,000, delta = 0.01, kappa = 100, eligibility S >= kappa, F = 2,000 food units per step to
random individuals), with one change: the same F arrives as K = F / L catches of L units each. Each catch goes to a
uniformly random individual (with replacement), so an individual's food per step is L x Binomial(K, 1/N): mean 1,
variance L (1 - 1/N). L = 1 is rung 8a exactly.

What the screen computes, for L = 1 (rung 8a, the calibration), 20 (the candidate) and 50:
1. Food variance per individual-step, the stationary variance it adds to delta S for independent steps
   (delta / (2 - delta) Var(food)), and the common factor exp(Var / 2) that the softmax gives every type for a
   normal delta S (the same for every type, so it cancels without eligibility).
2. Anchor for L: in the cooperative-hunting PPG model (`ecological_models/cooperative_hunting/config/
   cooperative_hunting_config.py`) prey start with about 1.1 energy (the catch yields the current energy), a predator spends 0.053 per step
   and needs 4.8 to reproduce: a catch is about 21 steps of upkeep and a birth about 4.4 catches. Here a catch of
   L = 20 is 20 steps of mean income and a birth (kappa = 100) is 5 catches.
3. Time without food: the chance that an individual gets no catch in a run of t steps, (1 - 1/N)^(K t), and the
   store after t steps without food from S0 = kappa, (1 - delta)^t kappa.
4. A store-only simulation as in rung 8a's screen (point 6), now calibrated on rung 8a's measured end mixes and
   last-step gift balances: Poisson gift counts per type (both moments where feasible, else the mean), the store
   update with L-unit catches, eligibility, the restricted softmax parent draw with fallback, the cost, a uniform
   death and a newborn of the dead individual's type (fixed mix, no mutation; parent = death is an unmutated
   self-replacement). Reported: barred shares and births per individual-step x N per type, for the control, the
   unconditional arm and the test arm (normal gift balances), each at L = 1, 20, 50; with rung 8a's measured
   barred shares (last 10,000 steps) next to the L = 1 line.
   Not represented: partners (gift balances independent across steps), memory, mutation, selection between types.

Run from the repo root (about 10 min):
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8b_lumpy_food.theory
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

from ..rung8a_food.theory import B, C, DELTA, F, KAPPA, N, STRATS, poisson_rates

CATCH_SIZES = (1, 20, 50)
RUNG8A_CSV = Path(__file__).resolve().parent.parent / "rung8a_food" / "data" / "rung8a_replicates.csv"
SIM_STEPS = 30_000
SIM_BURN = 10_000
SIM_SEEDS = (11, 12, 13)


def load_rung8a() -> dict:
    rows = list(csv.DictReader(RUNG8A_CSV.open()))
    out = {}
    for arm in ("test", "shuffled", "p0", "unconditional"):
        arm_rows = [r for r in rows if r["arm"] == arm]

        def mean(col: str) -> float:
            vals = [float(r[col]) for r in arm_rows if r[col] != ""]
            return sum(vals) / len(vals)

        for s in STRATS:
            out[(arm, s)] = {
                "freq": mean(f"final_{s}_frequency"),
                "m": mean(f"end_store_{s}_mean"),
                "v": mean(f"end_store_{s}_var"),
                "pi_m": mean(f"last_payoff_{s}_mean"),
                "pi_v": mean(f"last_payoff_{s}_var"),
                "barred_late": mean(f"barred_share_late_{s}"),
            }
    return out


def store_sim(mix: dict, pi_draw, catch: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    types = np.repeat(np.arange(len(STRATS)), [int(round(mix[s] * N)) for s in STRATS])
    types = np.resize(types, N)
    n = len(types)
    k = F // catch
    store = np.full(n, KAPPA)
    present = np.zeros(len(STRATS))
    barred = np.zeros(len(STRATS))
    births = np.zeros(len(STRATS))
    fallback_draws = 0
    for t in range(SIM_STEPS):
        pi = pi_draw(rng, types)
        income = catch * np.bincount(rng.integers(0, n, size=k), minlength=n).astype(float)
        store = ((1.0 - DELTA) * store + income) + pi
        eligible = store >= KAPPA
        if t >= SIM_BURN:
            present += np.bincount(types, minlength=len(STRATS))
            barred += np.bincount(types[~eligible], minlength=len(STRATS))
        fallback = not bool(eligible.any())
        candidates = np.arange(n) if fallback else np.flatnonzero(eligible)
        fallback_draws += int(fallback)
        w = DELTA * store[candidates]
        p = np.exp(w - w.max())
        parent = int(candidates[rng.choice(len(candidates), p=p / p.sum())])
        death = int(rng.integers(0, n))
        if parent == death:
            continue
        if t >= SIM_BURN:
            births[types[parent]] += 1
        if not fallback:
            store[parent] -= KAPPA
        store[death] = KAPPA
    with np.errstate(invalid="ignore", divide="ignore"):
        return {"barred": barred / present, "birth_rate": births / present * n, "fallback": fallback_draws}


def main() -> None:
    print("1. Food variance and its effect on delta S")
    for L in CATCH_SIZES:
        var_food = L * (F / N) * (1 - 1 / N)
        var_ds = DELTA / (2 - DELTA) * var_food
        print(f"  L = {L:3d}: K = {F // L:4d} catches per step; food variance per individual-step {var_food:.2f};"
              f" added variance of delta S {var_ds:.4f} (sd {math.sqrt(var_ds):.3f} = {math.sqrt(var_ds) / DELTA:.0f}"
              f" store units); common factor exp(Var / 2) {math.exp(var_ds / 2):.3f}")

    print("\n2. PPG anchor: prey energy 1.1, predator upkeep 0.053 per step, birth threshold 4.8:"
          f" a catch = {1.1 / 0.053:.1f} steps of upkeep, a birth = {4.8 / 1.1:.1f} catches;"
          f" here L = 20: a catch = 20 steps of mean income, a birth = {KAPPA / 20:.0f} catches")

    print("\n3. Time without food (P(no catch in t steps); store after t steps without food from kappa)")
    for L in CATCH_SIZES:
        k = F // L
        print(f"  L = {L:3d}: " + "  ".join(
            f"t={t}: P {(1 - 1 / N) ** (k * t):.3f}, S {(1 - DELTA) ** t * KAPPA:.1f}" for t in (5, 20, 50, 100)))

    m8a = load_rung8a()
    print(f"\n4. Store-only simulation ({SIM_STEPS} steps, measured after {SIM_BURN}; seeds {SIM_SEEDS}),"
          " calibrated on rung 8a's end mixes and last-step gift balances")
    for arm, label in (("shuffled", "control"), ("unconditional", "unconditional")):
        mix = {s: m8a[(arm, s)]["freq"] for s in STRATS}
        rates = {s: poisson_rates(m8a[(arm, s)]["pi_m"], m8a[(arm, s)]["pi_v"], s != "ALLD") for s in STRATS}
        r_arr = np.array([rates[s][0] for s in STRATS])
        g_arr = np.array([rates[s][1] for s in STRATS])

        def draw(rng, types, r_arr=r_arr, g_arr=g_arr):
            return B * rng.poisson(r_arr[types]) - C * rng.poisson(g_arr[types])

        print(f"  {label} (rung 8a {arm} end mix " + ", ".join(f"{s} {mix[s]:.3f}" for s in STRATS) + ")")
        print("    gift-balance moments, measured in rung 8a -> achieved by the fit (mean / variance): "
              + ", ".join(f"{s} {m8a[(arm, s)]['pi_m']:+.3f}/{m8a[(arm, s)]['pi_v']:.3f} -> "
                          f"{B * rates[s][0] - C * rates[s][1]:+.3f}/{B * B * rates[s][0] + C * C * rates[s][1]:.3f}"
                          for s in STRATS))
        for L in CATCH_SIZES:
            res = [store_sim(mix, draw, L, seed) for seed in SIM_SEEDS]
            barred = np.nanmean([r["barred"] for r in res], axis=0)
            rate = np.nanmean([r["birth_rate"] for r in res], axis=0)
            print(f"    L = {L:3d}: barred " + "  ".join(f"{s} {b:.3f}" for s, b in zip(STRATS, barred))
                  + " | births/indiv-step x N " + "  ".join(f"{s} {x:.3f}" for s, x in zip(STRATS, rate))
                  + f" | fallback draws {sum(r['fallback'] for r in res)}")
        print("    rung 8a measured (L = 1, last 10,000 steps): barred "
              + "  ".join(f"{s} {m8a[(arm, s)]['barred_late']:.3f}" for s in STRATS))

    mix = {s: m8a[("test", s)]["freq"] for s in STRATS}
    pm = np.array([m8a[("test", s)]["pi_m"] for s in STRATS])
    ps = np.sqrt(np.array([m8a[("test", s)]["pi_v"] for s in STRATS]))

    def draw_test(rng, types):
        return rng.normal(pm[types], ps[types])

    print("  test arm (rung 8a test end mix; normal gift balances with the end means and variances)")
    for L in CATCH_SIZES:
        res = [store_sim(mix, draw_test, L, seed) for seed in SIM_SEEDS]
        barred = np.nanmean([r["barred"] for r in res], axis=0)
        rate = np.nanmean([r["birth_rate"] for r in res], axis=0)
        print(f"    L = {L:3d}: barred " + "  ".join(f"{s} {b:.4f}" for s, b in zip(STRATS, barred))
              + " | births/indiv-step x N " + "  ".join(f"{s} {x:.3f}" for s, x in zip(STRATS, rate))
              + f" | fallback draws {sum(r['fallback'] for r in res)}")
    print("    rung 8a measured (L = 1, last 10,000 steps): barred "
          + "  ".join(f"{s} {m8a[('test', s)]['barred_late']:.4f}" for s in STRATS))


if __name__ == "__main__":
    main()
