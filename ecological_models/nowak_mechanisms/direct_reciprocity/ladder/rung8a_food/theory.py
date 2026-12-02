#!/usr/bin/env python3
"""Rung 8a theory screen: food from the environment (calculation only, no simulation).

Rung 7b's model (N = 2,000, delta = 0.01, birth cost kappa = 100, eligibility S >= kappa), with one change: the
fixed baseline income y = 1 per individual per step is replaced by food. Each step F = N y = 2,000 units, each worth
1, go one at a time to uniformly random individuals, so an individual's food per step is Binomial(F, 1/N): mean 1,
variance (1 - 1/N), independent across individuals (apart from the fixed total) and across steps.

What the screen computes:
1. The mean income of every type is unchanged, so rung 7b's current-mix, age-averaged approximation (which uses
   mean incomes only) gives rung 7b's prediction exactly (rung7b_birth_cost/theory_output.txt).
2. A stationary, food-only benchmark of the variance food adds to delta S, the exponentially weighted average of
   income: for independent steps and a store that has run for a long time, Var = delta / (2 - delta) Var(food). At
   age a (store updates since birth, starting from a fixed newborn store) it is that times 1 - (1 - delta)^(2a).
   Birth resets, the eligibility rule and parent costs couple food to later store changes; they are not
   represented. Compared with the within-type spread of delta S measured at the end of rung 7a's runs
   (rung7a_energy_store/data/rung7a_replicates.csv, mean over runs of the per-run variance).
3. Its effect on selection between types without eligibility: for a normal delta S the unrestricted weight
   E[exp(delta S)] gains a factor exp(Var / 2), the same for every type, which cancels in the parent draw.
4. With eligibility (delta S >= 1 = delta kappa, rung 7b's rule) it does not cancel: for X = delta S normal with
   mean m and variance v the eligible weight is E[exp(X) 1(X >= 1)] = exp(m + v / 2) Phi((m + v - 1) / sqrt(v)),
   whose change with v depends on how close m is to 1. Computed per arm and type with rung 7a's measured means and
   variances (no birth cost, so an illustration, not a rung-8a prediction), before and after adding the benchmark
   variance: the eligible share and the eligible-weight multiplier.

Run from the repo root (seconds):
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8a_food.theory
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

N = 2000
F = 2000
DELTA = 0.01
STRATS = ("ALLC", "ALLD", "TFT", "GTFT", "WSLS")
RUNG7A_CSV = Path(__file__).resolve().parent.parent / "rung7a_energy_store" / "data" / "rung7a_replicates.csv"


def phi(z: float) -> float:
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def main() -> None:
    var_food = F * (1 / N) * (1 - 1 / N)
    var_store = DELTA / (2 - DELTA) * var_food
    print(f"Food per individual-step: mean {F / N:.3f}, variance {var_food:.4f}")
    print(f"Added variance of delta S (independent steps): {var_store:.5f} (sd {math.sqrt(var_store):.4f})")
    print(f"Common weight factor exp(Var / 2): {math.exp(var_store / 2):.5f} (the same for every type)")

    rows = list(csv.DictReader(RUNG7A_CSV.open()))
    print("\nWithin-type variance of delta S at the end of rung 7a (mean over runs where present) and with food added:")
    measured = {}
    for arm in ("test", "shuffled", "p0"):
        arm_rows = [r for r in rows if r["arm"] == arm]
        parts = []
        for s in STRATS:
            mean = [float(r[f"end_store_{s}_mean"]) for r in arm_rows if r[f"end_store_{s}_mean"] != ""]
            var = [float(r[f"end_store_{s}_var"]) for r in arm_rows if r[f"end_store_{s}_var"] != ""]
            m, v = sum(mean) / len(mean), sum(var) / len(var)
            measured[(arm, s)] = (m, v)
            parts.append(f"{s} {v:.4f} -> {v + var_store:.4f}")
        print(f"  {arm:8s} " + "  ".join(parts))

    print("\nAge factor of the benchmark variance, 1 - (1 - delta)^(2a):",
          "  ".join(f"a={a}: {1 - (1 - DELTA) ** (2 * a):.3f}" for a in (10, 50, 100, 230, 500)))

    def eligible_weight(m: float, v: float) -> float:
        return math.exp(m + v / 2) * phi((m + v - 1) / math.sqrt(v))

    print("\nIllustration with eligibility (normal approximation, rung 7a's means and variances; rung 7a has no"
          " birth cost, so this is not a rung-8a prediction). Per type: eligible share before -> after adding the"
          " benchmark variance; eligible-weight multiplier after / before:")
    for arm in ("test", "shuffled", "p0"):
        parts = []
        for s in STRATS:
            m, v = measured[(arm, s)]
            share_before = 1 - phi((1 - m) / math.sqrt(v))
            share_after = 1 - phi((1 - m) / math.sqrt(v + var_store))
            factor = eligible_weight(m, v + var_store) / eligible_weight(m, v)
            parts.append(f"{s} {share_before:.3f}->{share_after:.3f} x{factor:.4f}")
        print(f"  {arm:8s} " + "  ".join(parts))


if __name__ == "__main__":
    main()
