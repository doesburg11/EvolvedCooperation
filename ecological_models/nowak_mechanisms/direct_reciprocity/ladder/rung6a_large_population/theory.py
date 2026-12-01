#!/usr/bin/env python3
"""Rung 6a theory screen: larger population (N = 2,000), same horizon in turnovers (25 = 50,000 steps).

Rung 5's recursion (../rung5_mutation/theory.py: alternating donation game b = 1.5, c = 0.5, 6 turns per step,
failed help e = 0.05, mutation mu = 0.01 per birth) with N = 2,000 instead of 200 and 50,000 steps instead of
5,000. Everything that depends on N is recomputed: the partner weights, the chance a pair continues
(p (1 - 1/N)^2), the p0 arm's remembered-meeting rate r, the shuffled arm's naive share nu, and the starting
counts. Mutation stays 0.01 per birth, so mutants per turnover rise from 2 to 20 while mutants per birth (the
rate the recursion sees) stay the same.

It patches globals on the shared rung-1 and rung-5 modules, so run it as its own process.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung6a_large_population.theory
"""

from __future__ import annotations

from ..rung1_shuffled import theory as screen
from ..rung4_failed_help import theory as rung4
from ..rung5_mutation import theory as rung5

N_SMALL, N_LARGE = 200, 2000
MU = 0.01
TURNOVERS = 25


def set_population(n: int) -> int:
    """Set N and everything derived from it on the shared modules; return the step count for 25 turnovers."""
    steps = TURNOVERS * n
    screen.N = rung5.N = n
    screen.STEPS = rung5.STEPS = steps
    screen.TEST_KEEP = screen.P_KEEP * (1 - 1 / n) ** 2
    screen.P0_KEEP = screen.remembered_meeting_probability()
    screen.NU_STATIONARY = (1 / n) / (1 - screen.P_KEEP * (1 - 1 / n))
    rung5.REPORT_STEPS = tuple(int(f * steps) for f in (0, 0.1, 0.2, 0.4, 0.6, 1.0))
    return steps


def main() -> None:
    screen.T, screen.R, screen.P, screen.S = rung4.B, rung4.B - rung4.COST, 0.0, -rung4.COST
    screen.pair_step_table = rung4.alternating_step_table_with_failures
    screen.shuffled_coop_rates = rung4.shuffled_coop_rates_with_failures
    print(f"Rung 5 settings (b = {rung4.B}, c = {rung4.COST}, {rung4.TURNS} turns, e = {rung4.E_FAIL}, mu = {MU});"
          f" {TURNOVERS} turnovers")
    for n in (N_SMALL, N_LARGE):
        steps = set_population(n)
        print(f"\n######## N = {n}, {steps} steps ########")
        print(f"  pair continues per step {screen.TEST_KEEP:.4f}; p0 remembered meetings r = {screen.P0_KEEP:.4f};"
              f" shuffled stationary naive share nu = {screen.NU_STATIONARY:.4f};"
              f" expected mutants {MU * steps:.0f} ({MU * n:.0f} per turnover)")
        test = rung5.run_test(screen.TEST_KEEP, MU, steps, rung5.REPORT_STEPS)
        rung5.report(f"test arm, N = {n}", test, steps)
        print("  expected arrivals by mutation: "
              + ", ".join(f"{s} {a:.1f}" for s, a in zip(screen.STRATS, test["arrivals"])))
        rung5.report(f"p0 arm (r = {screen.P0_KEEP:.4f}), N = {n}",
                     rung5.run_test(screen.P0_KEEP, MU, steps, rung5.REPORT_STEPS), steps)
        rung5.report(f"p0 arm (r = 0), N = {n}", rung5.run_test(0.0, MU, steps, rung5.REPORT_STEPS), steps)
        rung5.report(f"shuffled-memory control, N = {n}", rung5.run_shuffled(MU), steps)
        if n == N_LARGE:
            end_mix = test[steps][0]
            print(f"\nN = {n}: ALLC probe and door at this screen's test-arm end mix, which already holds "
                  f"mu = {MU} mutants (the '(mu = 0)' in the next header is rung 5's label for its own mix):")
            rung5.allc_and_door(end_mix)


if __name__ == "__main__":
    main()
