#!/usr/bin/env python3
"""Rung 6b theory screen: bounded memory (each individual keeps records of at most M partners).

Rung 6a's recursion (N = 2,000, 50,000 steps = 25 turnovers; alternating donation game b = 1.5, c = 0.5,
6 turns per step, failed help e = 0.05, mutation mu = 0.01). The recursion has no memory store: a pair's history
continues while the pair lasts, and every new pair starts from the default record. Bounded memory can therefore
enter it only through two numbers, which this screen estimates and then feeds back in:

1. r, the chance that a newly formed pair resumes a remembered history (a re-meeting). The test arm's
   continuation probability becomes keep + (1 - keep) r; the p0 arm's is r (as in rung 1's screen). "Newly
   formed" means drawn from the freed pool, which includes two former partners drawn together again.
   - Full memory (rungs 1-6a): with per-step chance q of starting a pair with a given other j and per-step chance
     s = (1 - 1/N)^2 that neither is replaced, r = s q / (1 - s (1 - q)) (rung 1's formula). q = 1/(N - 1) in the
     p0 arm (everyone re-pairs every step) and q = (1 - p)^2 / ((1 - p) N - 1) in the test arm (both must be
     freed, then j is one of the other freed individuals). This treats meetings and survivals as independent
     hazards; in the model persistent pairs cluster meetings, the freed pool varies in size and one replacement
     cannot remove both members, so it is an approximation, not a benchmark.
   - Bounded memory with least-recently-met eviction: the partner just left is always remembered and is always in
     the freed pool, so it is drawn again with probability a = E[1 / (1 + 2K)], K ~ Binomial(N/2 - 1, 1 - p) the
     number of other freed pairs (a = 1/(N - 1) in the p0 arm). Each of the other M - 1 remembered partners is
     drawn with probability about 1/(N - 1). So r is about a + (M - 1)/(N - 1); an approximation, not a bound.
2. nu, the shuffled arm's share of individuals with no other remembered partner to redirect a read to. With
   M >= 2 the previous partner stays in memory until it is replaced (least-recently-met eviction never removes
   the most recent former partner). nu is then taken as with full memory, neglecting the cases in which all of
   the last M - 1 former partners have been replaced while an older one, already forgotten, would still be
   available; this is an approximation, rougher at M = 2 than at M = 5. With M = 1 only the current partner is
   kept, nu = 1 always, and every reciprocal read in the control intends to give (failed help still applies).

Everything else, and every approximation, is rung 6a's (../rung1_shuffled/THEORY_SCREEN_RUNG1.md). It patches
globals on the shared modules (via rung 6a's set_population), so run it as its own process.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung6b_bounded_memory.theory
"""

from __future__ import annotations

import math

import numpy as np

from ..rung1_shuffled import theory as screen
from ..rung4_failed_help import theory as rung4
from ..rung5_mutation import theory as rung5
from ..rung6a_large_population import theory as rung6a

N = rung6a.N_LARGE
MU = rung6a.MU
M_VALUES = (1, 2, 5, 10, 50)
M_REGISTERED = 5


def immediate_repair_probability(p: float) -> float:
    """Chance that a freed individual is paired again with the partner it just left (test arm)."""
    pairs_other = N // 2 - 1
    total = 0.0
    for k in range(pairs_other + 1):
        log_w = (math.lgamma(pairs_other + 1) - math.lgamma(k + 1) - math.lgamma(pairs_other - k + 1)
                 + k * math.log(1 - p) + (pairs_other - k) * math.log(p))
        total += math.exp(log_w) / (1 + 2 * k)
    return total


def remembered_rate(q: float) -> float:
    s = (1 - 1 / N) ** 2
    return s * q / (1 - s * (1 - q))


def run_shuffled_fixed_nu(mu: float, nu: float, steps: int):
    """Rung 5's shuffled recursion with the naive share held fixed (M = 1: nu = 1)."""
    q = rung5.mutation_matrix(mu)
    n = np.array([screen.START[s] * N for s in screen.STRATS])
    traj = {}
    for step in range(steps + 1):
        x = n / N
        c_nai, c_exp, c_mean = screen.shuffled_coop_rates(x, nu)
        a = screen.shuffled_selection_weights(n, nu, c_nai, c_exp)
        if step in rung5.REPORT_STEPS:
            traj[step] = (x.copy(), float(x @ c_mean))
        if step == steps:
            break
        parent = n * a / float((n * a).sum())
        n = n + q @ parent - n / N
    return traj


def main() -> None:
    screen.T, screen.R, screen.P, screen.S = rung4.B, rung4.B - rung4.COST, 0.0, -rung4.COST
    screen.pair_step_table = rung4.alternating_step_table_with_failures
    screen.shuffled_coop_rates = rung4.shuffled_coop_rates_with_failures
    steps = rung6a.set_population(N)
    p = screen.P_KEEP
    q_test = (1 - p) ** 2 / ((1 - p) * N - 1)
    r_test_full = remembered_rate(q_test)
    r_p0_full = remembered_rate(1 / (N - 1))
    print(f"Rung 6a settings (N = {N}, {steps} steps, b = {rung4.B}, c = {rung4.COST}, {rung4.TURNS} turns, "
          f"e = {rung4.E_FAIL}, mu = {MU})")
    print(f"\nTest arm: pair continues per step keep = {screen.TEST_KEEP:.4f}; new pairs per individual per step "
          f"{1 - screen.TEST_KEEP:.4f}")
    a_test = immediate_repair_probability(p)
    a_p0 = 1 / (N - 1)
    print("Chance a newly formed pair resumes a remembered history, r (approximations):")
    print(f"  full memory: test arm {r_test_full:.4f}, p0 arm {r_p0_full:.4f}")
    print(f"  immediate re-pairing with the partner just left: test arm {a_test:.4f}, p0 arm {a_p0:.4f}")
    for m in M_VALUES:
        print(f"  M = {m:3d}: test arm about {a_test + (m - 1) / (N - 1):.4f}, p0 arm about {a_p0 + (m - 1) / (N - 1):.4f}")

    r_m_test = a_test + (M_REGISTERED - 1) / (N - 1)
    r_m_p0 = a_p0 + (M_REGISTERED - 1) / (N - 1)
    keep = screen.TEST_KEEP
    for label, r in (("r = 0 (no re-meetings; rung 6a's screen)", 0.0),
                     (f"bounded memory M = {M_REGISTERED}, r = {r_m_test:.4f}", r_m_test),
                     (f"full memory, r = {r_test_full:.4f}", r_test_full)):
        k = keep + (1 - keep) * r
        rung5.report(f"test arm, {label}: continuation {k:.4f}", rung5.run_test(k, MU, steps, rung5.REPORT_STEPS),
                     steps)
    for label, r in (("r = 0", 0.0), (f"M = {M_REGISTERED}, r = {r_m_p0:.4f}", r_m_p0),
                     (f"full memory, r = {r_p0_full:.4f} (rung 6a)", r_p0_full)):
        rung5.report(f"p0 arm, {label}", rung5.run_test(r, MU, steps, rung5.REPORT_STEPS), steps)
    rung5.report("shuffled-memory control, M >= 2 (nu as with full memory; rung 6a)", rung5.run_shuffled(MU), steps)
    rung5.report("shuffled-memory control, M = 1 (nu = 1: every reciprocal read intends to give)",
                 run_shuffled_fixed_nu(MU, 1.0, steps), steps)


if __name__ == "__main__":
    main()
