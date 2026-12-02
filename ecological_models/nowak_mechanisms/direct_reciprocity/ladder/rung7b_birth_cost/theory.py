#!/usr/bin/env python3
"""Rung 7b theory screen: births that need energy (calculation only, no simulation).

Rung 7a's current-mix, age-averaged approximation (../rung7a_energy_store/theory.py; N = 2,000, 50,000 steps,
b = 1.5, c = 0.5, 6 turns, e = 0.05, mu = 0.01, M = 5 through r, y = 1, delta = 0.01). The change: a birth costs
the parent kappa = y / delta (the newborn's starting store, so a funded birth moves that energy from parent to newborn), and only an
individual with S >= kappa can be drawn as parent (an "eligible" individual). If nobody is eligible the birth is
unfunded: drawn from everyone with rung 7a's weights, at no cost.

In delta S units the cost is delta * kappa = y = 1, and eligibility is delta S >= 1.

Approximations, in addition to rung 7a's:
1. Eligibility without a birth: an individual of type k at age a has delta S = y + pi_bar_k fill(a), so it is
   eligible iff pi_bar_k >= 0 (fill > 0). A type with a negative mean gift balance is barred entirely; one with a
   non-negative balance is eligible at every age. Income fluctuations, which make eligibility a matter of degree
   (the rung-7a control had a within-type spread of delta S of about 0.1 around 1.0), are dropped.
2. After a birth: j draws later the parent's delta S is lower by (1 - delta)^j, so its weight is multiplied by
   exp(-(1 - delta)^j), and it is barred while y + pi_bar - (1 - delta)^j < 1. Per birth this removes
   L_k = sum_{j >= 1} [1 - exp(-(1 - delta)^j) * eligible_j] weight-draws (relative to the type's weight without
   the birth), at the type's full adjustment (fill = 1). A young parent (not yet fully adjusted) can be barred
   after paying even when pi_bar >= 1, which this ignores. At pi_bar = 0 exactly a parent never fully recovers and
   the sum is cut at (1 - delta)^j < 1e-12 (2,750 draws).
3. First order in births: an individual of type k is a parent with probability beta_k = w_k / W per draw (W the
   population's total weight), so the type's weight is multiplied by (1 - beta_k L_k); beta and the factor are
   solved together each step by fixed-point iteration. Overlapping costs of several births, the parent's death
   before it recovers, the self-replacement exception (an unmutated offspring on its parent's site is not a birth
   and costs nothing) and births onto the parent's own site by a mutant (the parent dies) are ignored.

It patches globals on the shared modules, so run it as its own process.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung7b_birth_cost.theory
"""

from __future__ import annotations

import numpy as np

from ..rung1_shuffled import theory as screen
from ..rung4_failed_help import theory as rung4
from ..rung5_mutation import theory as rung5
from ..rung6a_large_population import theory as rung6a
from ..rung6b_bounded_memory import theory as rung6b
from ..rung7a_energy_store import theory as rung7a

N = rung6a.N_LARGE
MU = rung6a.MU
Y = 1.0
DELTA = 0.01
M_MEMORY = 5
J = np.arange(1, int(np.ceil(np.log(1e-12) / np.log(1 - DELTA))) + 1)
DECAY = (1 - DELTA) ** J  # the remaining cost (in delta S) j draws after a birth


def loss_per_birth(pi_bar: np.ndarray) -> np.ndarray:
    """L_k: weight-draws lost per birth for a parent at its type's full adjustment."""
    eligible = (Y + pi_bar[:, None] - DECAY[None, :]) >= 1.0
    return np.sum(1.0 - np.exp(-DECAY)[None, :] * eligible, axis=1)


def birth_weights(n: np.ndarray, a: np.ndarray, pi_bar: np.ndarray, beta: np.ndarray):
    """Type weights with eligibility and the birth cost; returns (weights, beta, unfunded flag)."""
    eligible = pi_bar >= 0.0
    if not np.any(eligible & (n > 0)):
        return a, beta, True
    a_eligible = np.where(eligible, a, 0.0)
    loss = loss_per_birth(pi_bar)
    for _ in range(200):
        w = a_eligible * (1.0 - beta * loss)
        if not (np.all(np.isfinite(w)) and np.all(w >= 0.0) and float(n @ w) > 0.0):
            raise RuntimeError(f"first-order birth weights invalid: {w}")
        beta_new = w / float(n @ w)
        if np.allclose(beta_new, beta, rtol=1e-10, atol=0.0):
            return w, beta_new, False
        beta = beta_new
    raise RuntimeError("first-order birth weights did not converge")


def run_test_cost(keep: float, steps: int, with_cost: bool = True):
    table = screen.test_arm_tables(keep)
    q = rung5.mutation_matrix(MU)
    ages = rung7a.AgeWeights(DELTA, steps)
    n = np.array([screen.START[s] * N for s in screen.STRATS])
    beta = np.full(5, 1.0 / N)
    traj, unfunded = {}, 0
    for step in range(steps + 1):
        mom = rung5.type_moments(n, table)
        if step in rung5.REPORT_STEPS:
            traj[step] = (n / N, float(n @ mom[:, 2]) / (N * screen.ROUNDS))
        if step == steps:
            break
        a = ages(mom[:, 1], step)
        if with_cost:
            a, beta, flag = birth_weights(n, a, mom[:, 1], beta)
            unfunded += flag
        parent = n * a / float(n @ a)
        n = n + q @ parent - n / N
        if np.any(n < -1e-9):
            raise RuntimeError("negative count")
    return traj, unfunded, beta, mom[:, 1]


def run_shuffled_cost(steps: int, with_cost: bool = True):
    q = rung5.mutation_matrix(MU)
    ages = rung7a.AgeWeights(DELTA, steps)
    n = np.array([screen.START[s] * N for s in screen.STRATS])
    nu = 1.0
    beta = np.full(5, 1.0 / N)
    traj, unfunded = {}, 0
    pi_bar = np.zeros(5)
    for step in range(steps + 1):
        x = n / N
        _, _, c_mean = screen.shuffled_coop_rates(x, nu)
        if step in rung5.REPORT_STEPS:
            traj[step] = (x.copy(), float(x @ c_mean))
        if step == steps:
            break
        for k in range(5):
            w = screen.partner_weights(n, k)
            w = w / float(w.sum())
            pi_bar[k] = 3 * (rung4.B * float(w @ c_mean) - rung4.COST * c_mean[k])
        a = ages(pi_bar, step)
        if with_cost:
            a, beta, flag = birth_weights(n, a, pi_bar, beta)
            unfunded += flag
        parent = n * a / float(n @ a)
        n = n + q @ parent - n / N
        if np.any(n < -1e-9):
            raise RuntimeError("negative count")
        nu = screen.P_KEEP * nu * (1 - 1 / N) + 1 / N
    return traj, unfunded, beta, pi_bar.copy()


def describe(name, result, steps, with_cost):
    traj, unfunded, beta, pi_bar = result
    rung5.report(name, traj, steps)
    if not with_cost:
        print(f"  at the end: pi_bar {np.round(pi_bar, 3).tolist()} (ALLC ALLD TFT GTFT WSLS)")
        return
    loss = loss_per_birth(pi_bar)
    print(f"  at the end: pi_bar {np.round(pi_bar, 3).tolist()} (ALLC ALLD TFT GTFT WSLS); barred types "
          f"{[s for s, p in zip(screen.STRATS, pi_bar) if p < 0]}; loss per birth L {np.round(loss, 1).tolist()}; "
          f"weight factor of eligible types 1 - beta L {np.round(1 - beta * loss, 4).tolist()} (1.0 shown for barred types, beta = 0); steps with no eligible type {unfunded}")


def main() -> None:
    screen.T, screen.R, screen.P, screen.S = rung4.B, rung4.B - rung4.COST, 0.0, -rung4.COST
    screen.pair_step_table = rung4.alternating_step_table_with_failures
    screen.shuffled_coop_rates = rung4.shuffled_coop_rates_with_failures
    steps = rung6a.set_population(N)
    p = screen.P_KEEP
    r_test = rung6b.immediate_repair_probability(p) + (M_MEMORY - 1) / (N - 1)
    r_p0 = 1 / (N - 1) + (M_MEMORY - 1) / (N - 1)
    keep_test = screen.TEST_KEEP + (1 - screen.TEST_KEEP) * r_test
    print(f"Rung 7a settings (N = {N}, {steps} steps, delta = {DELTA}, y = {Y}, M = {M_MEMORY}); birth cost "
          f"kappa = y / delta = {Y / DELTA:.0f} (delta kappa = {DELTA * Y / DELTA:.0f}), eligibility delta S >= 1")
    print(f"Loss per birth for pi_bar >= 1 (never barred): {loss_per_birth(np.array([1.5]))[0]:.1f} weight-draws")
    for with_cost in (False, True):
        label = "birth cost and eligibility (rung 7b)" if with_cost else "no cost (rung 7a's screen, recomputed)"
        print(f"\n######## {label} ########")
        describe("test arm", run_test_cost(keep_test, steps, with_cost), steps, with_cost)
        describe("p0 arm", run_test_cost(r_p0, steps, with_cost), steps, with_cost)
        describe("shuffled-memory control", run_shuffled_cost(steps, with_cost), steps, with_cost)
        start = dict(screen.START)
        screen.START.update({s: 0.0 for s in screen.STRATS})
        screen.START["ALLC"] = 1.0
        try:
            describe("unconditional-sharing arm (start 100% ALLC, test-arm memory and persistence)",
                     run_test_cost(keep_test, steps, with_cost), steps, with_cost)
        finally:
            screen.START.clear()
            screen.START.update(start)


if __name__ == "__main__":
    main()
