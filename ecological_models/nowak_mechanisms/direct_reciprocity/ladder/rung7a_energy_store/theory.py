#!/usr/bin/env python3
"""Rung 7a theory screen: an energy store (calculation only, no simulation).

Rung 6b's recursion (N = 2,000, 50,000 steps = 25 turnovers; alternating donation game b = 1.5, c = 0.5, 6 turns
per step, failed help e = 0.05, mutation mu = 0.01; bounded memory M = 5 enters only through the re-meeting rate
r, as in ../rung6b_bounded_memory/theory.py). The change: each individual has an energy store S,

    S <- (1 - delta) S + y + pi,

with y the baseline income per step (y = 1, rung 6b's base_fitness) and pi the step's gift balance (-c per own
executed give, +b per gift received). Reproduction weight exp(delta S / T), T = 1. delta S is an exponentially
weighted average of recent income y + pi with weight delta on the latest step; with delta = 1 it is y + pi, which
is rung 6b's fitness, so delta = 1 is rung 6b exactly. A new individual (a replacement that changes the
individual) starts with S = y / delta, the store of an individual whose gift balance has been zero.

Approximations, in addition to rung 6b's (../rung1_shuffled/THEORY_SCREEN_RUNG1.md):
1. delta = 1: rung 6b's screen, weights E[exp(y + pi)] over pair states and partner types.
2. delta < 1 ("current-mix, age-averaged approximation"): an individual's income is taken as its type's mean
   income against the *current* mix, without fluctuation and without lag (as if the mix had been the current one
   throughout its life). An individual that has completed a store updates before this step has, after this step's
   update (stores are updated before the parent draw), delta S = y + pi_bar (1 - (1 - delta)^(a + 1)). Weight:
   the average of exp(delta S) over a, with the population's age distribution for every type: death is uniform,
   so P(a) = (1/N)(1 - 1/N)^a, and at step t the founders have a = t. This drops the variance of income (Jensen's
   bonus, which the delta = 1 weights include), the lag behind past mixes, the correlation between a store and the
   current partners, the type-specific age structure under selection and mutation, and the identity rule's
   exception (an unmutated self-replacement keeps its age). The model at a given delta is not necessarily between
   the two calculations.
3. Shuffled arm: pi_bar per type = 3 (b * mean partner give rate - c * own give rate) from rung 4's fixed point.

It patches globals on the shared modules, so run it as its own process.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung7a_energy_store.theory
"""

from __future__ import annotations

import numpy as np

from ..rung1_shuffled import theory as screen
from ..rung4_failed_help import theory as rung4
from ..rung5_mutation import theory as rung5
from ..rung6a_large_population import theory as rung6a
from ..rung6b_bounded_memory import theory as rung6b

N = rung6a.N_LARGE
MU = rung6a.MU
Y = 1.0
M_MEMORY = 5
DELTAS = (1.0, 0.1, 0.01, 0.001)
DELTA_REGISTERED = 0.01


class AgeWeights:
    """E_a[exp(m (1 - (1 - delta)^(a + 1)))] at step t (a completed updates before the step), for a vector of mean gift balances m (y cancels in the ratio)."""

    def __init__(self, delta: float, steps: int):
        self.delta = delta
        cut = int(np.ceil(np.log(1e-12) / np.log(1 - delta))) if delta < 1 else 1
        self.ages = np.arange(min(cut, steps) + 1)
        self.fill = 1.0 - (1.0 - delta) ** (self.ages + 1)  # share of the adjustment y -> y + pi_bar after a + 1 updates
        self.p_age = (1 / N) * (1 - 1 / N) ** self.ages

    def __call__(self, m: np.ndarray, t: int) -> np.ndarray:
        a_max = len(self.ages) - 1
        if t <= a_max:  # ages 0..t-1 from births, founders at age t
            p = self.p_age[:t].copy()
            fill = self.fill[: t + 1]
            p = np.append(p, (1 - 1 / N) ** t)
            return np.exp(np.outer(m, fill)) @ p
        # ages beyond the cut have reached the mean income (fill = 1 within 1e-12)
        p_tail = (1 - 1 / N) ** (a_max + 1)
        return np.exp(np.outer(m, self.fill)) @ self.p_age + p_tail * np.exp(m)


def run_test_store(keep: float, delta: float, steps: int):
    table = screen.test_arm_tables(keep)
    q = rung5.mutation_matrix(MU)
    weights = AgeWeights(delta, steps)
    n = np.array([screen.START[s] * N for s in screen.STRATS])
    traj = {}
    for step in range(steps + 1):
        mom = rung5.type_moments(n, table)
        if step in rung5.REPORT_STEPS:
            traj[step] = (n / N, float(n @ mom[:, 2]) / (N * screen.ROUNDS))
        if step == steps:
            break
        a = weights(mom[:, 1], step)
        parent = n * a / float(n @ a)
        n = n + q @ parent - n / N
    return traj


def run_shuffled_store(delta: float, steps: int):
    q = rung5.mutation_matrix(MU)
    weights = AgeWeights(delta, steps)
    n = np.array([screen.START[s] * N for s in screen.STRATS])
    nu = 1.0
    traj = {}
    for step in range(steps + 1):
        x = n / N
        _, _, c_mean = screen.shuffled_coop_rates(x, nu)
        if step in rung5.REPORT_STEPS:
            traj[step] = (x.copy(), float(x @ c_mean))
        if step == steps:
            break
        pi_bar = np.zeros(5)
        for k in range(5):
            w = screen.partner_weights(n, k)
            w = w / float(w.sum())
            pi_bar[k] = 3 * (rung4.B * float(w @ c_mean) - rung4.COST * c_mean[k])
        a = weights(pi_bar, step)
        parent = n * a / float(n @ a)
        n = n + q @ parent - n / N
        nu = screen.P_KEEP * nu * (1 - 1 / N) + 1 / N
    return traj


def main() -> None:
    screen.T, screen.R, screen.P, screen.S = rung4.B, rung4.B - rung4.COST, 0.0, -rung4.COST
    screen.pair_step_table = rung4.alternating_step_table_with_failures
    screen.shuffled_coop_rates = rung4.shuffled_coop_rates_with_failures
    steps = rung6a.set_population(N)
    p = screen.P_KEEP
    r_test = rung6b.immediate_repair_probability(p) + (M_MEMORY - 1) / (N - 1)
    r_p0 = 1 / (N - 1) + (M_MEMORY - 1) / (N - 1)
    keep_test = screen.TEST_KEEP + (1 - screen.TEST_KEEP) * r_test
    print(f"Rung 6b settings (N = {N}, {steps} steps, b = {rung4.B}, c = {rung4.COST}, {rung4.TURNS} turns, "
          f"e = {rung4.E_FAIL}, mu = {MU}, M = {M_MEMORY}: r test {r_test:.4f}, p0 {r_p0:.4f}); y = {Y}")
    for delta in DELTAS:
        if delta < 1:
            w = AgeWeights(delta, steps)
            share_young = float(w.p_age[w.fill < 0.9].sum())
            print(f"\ndelta = {delta}: store averages over about {1 / delta:.0f} steps; share of individuals whose "
                  f"store has completed less than 90% of the adjustment from y to y + pi_bar at a parent draw "
                  f"(stationary ages): {share_young:.4f}")
    for delta in DELTAS:
        print(f"\n######## delta = {delta}{' (rung 6b exactly)' if delta == 1 else ' (current-mix, age-averaged approximation)'} ########")
        if delta == 1:
            rung5.report("test arm", rung5.run_test(keep_test, MU, steps, rung5.REPORT_STEPS), steps)
            rung5.report("p0 arm", rung5.run_test(r_p0, MU, steps, rung5.REPORT_STEPS), steps)
            rung5.report("shuffled-memory control", rung5.run_shuffled(MU), steps)
        else:
            rung5.report("test arm", run_test_store(keep_test, delta, steps), steps)
            rung5.report("p0 arm", run_test_store(r_p0, delta, steps), steps)
            rung5.report("shuffled-memory control", run_shuffled_store(delta, steps), steps)

    # Mean incomes at rung 6b's predicted test-arm end mix, to show what the store averages.
    table = screen.test_arm_tables(keep_test)
    end = rung5.run_test(keep_test, MU, steps, rung5.REPORT_STEPS)[steps][0]
    mom = rung5.type_moments(end * N, table)
    print("\nTest arm at rung 6b's predicted end mix: per type mean gift balance pi_bar, E[exp(y + pi)] "
          "(delta = 1 weight) and exp(y + pi_bar) (mean-income weight):")
    for k, s in enumerate(screen.STRATS):
        print(f"  {s:5s} share {end[k]:.3f}  pi_bar {mom[k, 1]:6.3f}  E[exp] {np.e * mom[k, 0]:8.3f}  "
              f"exp(mean) {np.exp(Y + mom[k, 1]):8.3f}")


if __name__ == "__main__":
    main()
