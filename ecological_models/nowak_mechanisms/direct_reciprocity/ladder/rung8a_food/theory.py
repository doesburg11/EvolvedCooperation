#!/usr/bin/env python3
"""Rung 8a theory screen: food from the environment (revised 2026-12-02 with rung 7b's measured values).

Rung 7b's model (N = 2,000, delta = 0.01, birth cost kappa = 100, eligibility S >= kappa), with one change: the
fixed baseline income y = 1 per individual per step is replaced by food. Each step F = N y = 2,000 units, each worth
1, go one at a time to uniformly random individuals, so an individual's food per step is Binomial(F, 1/N): mean 1,
variance (1 - 1/N), independent across individuals (apart from the fixed total) and across steps.

What the screen computes:
1. The mean income of every type is unchanged, so rung 7b's current-mix, age-averaged approximation (which uses
   mean incomes only) gives rung 7b's prediction exactly (rung7b_birth_cost/theory_output.txt).
2. A stationary, food-only benchmark of the variance food adds to delta S: for independent steps and a store that
   has run for a long time, Var = delta / (2 - delta) Var(food); at age a it is that times 1 - (1 - delta)^(2a).
   Compared with the within-type spread of delta S measured at the end of rung 7b's runs.
3. Without eligibility, in the normal approximation, the expected weight gains a factor exp(Var / 2) common to
   every type, which cancels there (this does not show the process with birth costs and resets is unchanged).
4. With eligibility (delta S >= 1), for a normal delta S with mean m and variance v the eligible weight is
   exp(m + v / 2) Phi((m + v - 1) / sqrt(v)); computed with rung 7b's measured end means and variances. In the
   control this normal approximation is known to be wrong (point 5), so it is shown only for comparison.
5. The knife-edge of rung 7b (exact, floating point): kappa = y / delta is the fixed point of an individual whose
   gift balance is zero. A newborn starts at exactly kappa and, with pi = 0, stays at exactly kappa (eligible). Once
   a give or a payment takes it below kappa it returns towards kappa from below and never reaches it: with a zero
   gift balance it stays barred until a gift lifts it to kappa or above; after a gift from kappa it returns from
   above and stays eligible until a give or a payment takes it below. Away from kappa a single event need not
   change the side. With random food the store fluctuates around kappa and this lasting record of the last event
   that crossed kappa is lost.
6. A store-only simulation (no games, no strategy change): N individuals with the control's end mix of rung 7b, a
   per-step gift balance drawn independently each step (gifts received +b and given -c as Poisson counts with
   per-type rates fitted to rung 7b's end mean and variance of the last-step gift balance; ALLD gives nothing),
   the store update, eligibility, the restricted softmax parent draw (a fallback draw from everyone, unfunded, if
   nobody is eligible), the cost, a uniform death and a newborn of the dead individual's type (so the mix stays
   fixed); parent = death is an unmutated self-replacement (no cost, store kept), as there is no mutation. The
   moments the Poisson fit achieves are printed next to the measured ones (a two-moment fit is often infeasible). Fixed income against random food: barred shares and births per
   individual-step x N per type. A calibration check against rung 7b's measured control (fixed income) comes first.
   The test arm is run the same way with normal gift balances (every type far above the line).
   Not represented: partners (gift balances are independent across steps, while partners persist for about 10
   steps), memory, mutation and selection between types.

Run from the repo root (about 2 min):
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8a_food.theory
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

N = 2000
F = 2000
DELTA = 0.01
Y = 1.0
KAPPA = Y / DELTA
B, C = 1.5, 0.5
STRATS = ("ALLC", "ALLD", "TFT", "GTFT", "WSLS")
RUNG7B_CSV = Path(__file__).resolve().parent.parent / "rung7b_birth_cost" / "data" / "rung7b_replicates.csv"

SIM_STEPS = 30_000
SIM_BURN = 10_000
SIM_SEEDS = (11, 12, 13)


def phi(z: float) -> float:
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def load_rung7b() -> dict:
    rows = list(csv.DictReader(RUNG7B_CSV.open()))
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


def poisson_rates(pi_m: float, pi_v: float, gives: bool) -> tuple[float, float]:
    """Rates (r received, g given) per step with pi = B Pois(r) - C Pois(g): mean B r - C g, variance B^2 r + C^2 g.
    Fitted to both moments; if a rate would be negative it is set to 0 and the other fitted to the mean only.
    ALLD (gives = False) has g = 0 and r fitted to the mean."""
    if not gives:
        return max(pi_m / B, 0.0), 0.0
    r = (pi_v + C * pi_m) / (B * B + B * C)
    g = (B * r - pi_m) / C
    if r < 0:
        return 0.0, max(-pi_m / C, 0.0)
    if g < 0:
        return max(pi_m / B, 0.0), 0.0
    return r, g


def store_sim(mix: dict, pi_draw, food: str, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    types = np.repeat(np.arange(len(STRATS)), [int(round(mix[s] * N)) for s in STRATS])
    types = np.resize(types, N)  # rounding: pad or cut to N
    n = len(types)
    store = np.full(n, KAPPA)
    present = np.zeros(len(STRATS))
    barred = np.zeros(len(STRATS))
    births = np.zeros(len(STRATS))
    fallback_draws = 0
    for t in range(SIM_STEPS):
        pi = pi_draw(rng, types)
        income = rng.multinomial(F, np.full(n, 1.0 / n)).astype(float) if food == "random" else Y
        store = ((1.0 - DELTA) * store + income) + pi
        eligible = store >= KAPPA
        if t >= SIM_BURN:
            present += np.bincount(types, minlength=len(STRATS))
            barred += np.bincount(types[~eligible], minlength=len(STRATS))
        # Rung 7b's draw: restricted softmax over the eligible; if nobody is eligible, a fallback draw from everyone
        # (no cost, an unfunded birth). No mutation here, so parent == death is an unmutated self-replacement: no
        # cost, store kept, not a birth.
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
    var_food = F * (1 / N) * (1 - 1 / N)
    var_store = DELTA / (2 - DELTA) * var_food
    print(f"Food per individual-step: mean {F / N:.3f}, variance {var_food:.4f}")
    print(f"Added variance of delta S (independent steps): {var_store:.5f} (sd {math.sqrt(var_store):.4f};"
          f" {math.sqrt(var_store) / DELTA:.1f} store units)")
    print(f"Common weight factor exp(Var / 2): {math.exp(var_store / 2):.5f} (the same for every type)")
    print("Age factor of the benchmark variance, 1 - (1 - delta)^(2a):",
          "  ".join(f"a={a}: {1 - (1 - DELTA) ** (2 * a):.3f}" for a in (10, 50, 100, 230, 500)))

    m7b = load_rung7b()
    print("\nRung 7b at the end (means over runs): delta S mean / within-type variance; last-step gift balance"
          " mean / variance; barred share over the last 10,000 steps")
    for arm in ("test", "shuffled", "p0", "unconditional"):
        print(f"  {arm}")
        for s in STRATS:
            d = m7b[(arm, s)]
            print(f"    {s:5s} share {d['freq']:.4f}  dS {d['m']:.3f} / {d['v']:.4f} (+food {d['v'] + var_store:.4f})"
                  f"  pi {d['pi_m']:+.3f} / {d['pi_v']:.3f}  barred {d['barred_late']:.3f}")

    def eligible_weight(m: float, v: float) -> float:
        return math.exp(m + v / 2) * phi((m + v - 1) / math.sqrt(v))

    print("\nNormal approximation with eligibility (rung 7b's end means and variances): eligible share before ->"
          " after adding the benchmark variance; eligible-weight multiplier after / before. Compare the 'before'"
          " share with rung 7b's measured eligible share (1 - barred) above:")
    for arm in ("test", "shuffled", "p0", "unconditional"):
        parts = []
        for s in STRATS:
            d = m7b[(arm, s)]
            m, v = d["m"], max(d["v"], 1e-12)
            before = 1 - phi((1 - m) / math.sqrt(v))
            after = 1 - phi((1 - m) / math.sqrt(v + var_store))
            factor = eligible_weight(m, v + var_store) / eligible_weight(m, v) if eligible_weight(m, v) > 0 else float("nan")
            parts.append(f"{s} {before:.3f}->{after:.3f} x{factor:.3f} (7b {1 - d['barred_late']:.3f})")
        print(f"  {arm:13s} " + "  ".join(parts))

    print("\nKnife-edge at kappa = y / delta (exact floating point, delta = 0.01, y = 1, pi = 0):")
    s = KAPPA
    for _ in range(1000):
        s = ((1 - DELTA) * s + Y) + 0.0
    print(f"  from S = 100 after 1,000 updates: S = {s!r}, eligible {s >= KAPPA}")
    for start, label in ((KAPPA - C, "after one give (-0.5)"), (0.0, "after paying kappa"),
                         (KAPPA + B, "after one gift received (+1.5)")):
        s = start
        for _ in range(5000):
            s = ((1 - DELTA) * s + Y) + 0.0
        print(f"  {label}: S after 5,000 updates = {s!r}, eligible {s >= KAPPA}")
    gap = C / (math.sqrt(var_store) / DELTA)
    print(f"  with random food: one give (0.5 store units) is {gap:.3f} sd of the food-driven store spread;"
          f" a gift (1.5) is {B / (math.sqrt(var_store) / DELTA):.3f} sd; after paying kappa the expected store is"
          f" within 1 sd of kappa after {math.ceil(math.log(math.sqrt(var_store)) / math.log(1 - DELTA))} updates")

    print("\nStore-only simulation (Poisson gift counts per step, fitted per type; fixed type mix; "
          f"{SIM_STEPS} steps, measured after {SIM_BURN}; seeds {SIM_SEEDS}).")
    arms = {"shuffled": "control", "unconditional": "unconditional"}
    for arm, label in arms.items():
        mix = {s: m7b[(arm, s)]["freq"] for s in STRATS}
        rates = {s: poisson_rates(m7b[(arm, s)]["pi_m"], m7b[(arm, s)]["pi_v"], s != "ALLD") for s in STRATS}
        r_arr = np.array([rates[s][0] for s in STRATS])
        g_arr = np.array([rates[s][1] for s in STRATS])

        def draw(rng, types, r_arr=r_arr, g_arr=g_arr):
            return B * rng.poisson(r_arr[types]) - C * rng.poisson(g_arr[types])

        print(f"  {label} (rung 7b {arm} end mix; rates r received / g given per step: "
              + ", ".join(f"{s} {rates[s][0]:.4f}/{rates[s][1]:.4f}" for s in STRATS) + ")")
        print("    gift-balance moments, measured in rung 7b -> achieved by the fit (mean / variance): "
              + ", ".join(f"{s} {m7b[(arm, s)]['pi_m']:+.3f}/{m7b[(arm, s)]['pi_v']:.3f} -> "
                          f"{B * rates[s][0] - C * rates[s][1]:+.3f}/{B * B * rates[s][0] + C * C * rates[s][1]:.3f}"
                          for s in STRATS))
        for food in ("fixed", "random"):
            res = [store_sim(mix, draw, food, seed) for seed in SIM_SEEDS]
            barred = np.nanmean([r["barred"] for r in res], axis=0)
            rate = np.nanmean([r["birth_rate"] for r in res], axis=0)
            print(f"    {food:6s} income: barred " + "  ".join(f"{s} {b:.3f}" for s, b in zip(STRATS, barred))
                  + " | births/indiv-step x N " + "  ".join(f"{s} {x:.3f}" for s, x in zip(STRATS, rate))
                  + f" | fallback draws {sum(r['fallback'] for r in res)}")
        print("    rung 7b measured (fixed income, last 10,000 steps): barred "
              + "  ".join(f"{s} {m7b[(arm, s)]['barred_late']:.3f}" for s in STRATS))

    mix = {s: m7b[("test", s)]["freq"] for s in STRATS}
    pm = np.array([m7b[("test", s)]["pi_m"] for s in STRATS])
    ps = np.sqrt(np.array([m7b[("test", s)]["pi_v"] for s in STRATS]))

    def draw_test(rng, types):
        return rng.normal(pm[types], ps[types])

    print("  test arm (rung 7b test end mix; normal gift balances with the end means and variances)")
    for food in ("fixed", "random"):
        res = [store_sim(mix, draw_test, food, seed) for seed in SIM_SEEDS]
        barred = np.nanmean([r["barred"] for r in res], axis=0)
        rate = np.nanmean([r["birth_rate"] for r in res], axis=0)
        print(f"    {food:6s} income: barred " + "  ".join(f"{s} {b:.4f}" for s, b in zip(STRATS, barred))
              + " | births/indiv-step x N " + "  ".join(f"{s} {x:.3f}" for s, x in zip(STRATS, rate))
              + f" | fallback draws {sum(r['fallback'] for r in res)}")


if __name__ == "__main__":
    main()
