#!/usr/bin/env python3
"""Rung 5 theory screen: mutation among the five strategies, on top of rung 4 (failed help).

Rung 4's recursion (../rung4_failed_help/theory.py: alternating donation game b = 1.5, c = 0.5, 6 turns per
step, failed help e = 0.05, C -> D only), plus one change: an offspring takes a uniformly random *other*
strategy with probability MU (the base model's rule: offset 1-4 added to the parent's strategy index).

Count update per step: n' = n + Q @ P - n / N, with P the parent-type probabilities of rung 1's screen and
Q[k, j] = 1 - MU if k == j else MU / 4. Everything else is unchanged.

Also computed:
- expected numbers of mutants per run (5,000 births);
- ALLC against GTFT: payoffs at the test arm's predicted end mix, so the screen can say whether ALLC drifts
  neutrally, is selected against, or is favoured;
- the "door": the ALLC share (taken out of GTFT) at which ALLD's E[exp(payoff)] exceeds the population mean;
- the test arm over 100,000 steps (20x the registered horizon), to see where mutation leads in the long run.

Like rung 4's screen it replaces globals on the shared rung-1 module, so run it as its own process.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung5_mutation.theory
"""

from __future__ import annotations

import numpy as np

from ..rung1_shuffled import theory as screen
from ..rung4_failed_help import theory as rung4

MUS = (0.001, 0.01)
N, STEPS = screen.N, screen.STEPS
STRATS = screen.STRATS
REPORT_STEPS = (0, 500, 1000, 2000, 3000, 5000)


def mutation_matrix(mu: float) -> np.ndarray:
    q = np.full((5, 5), mu / 4.0)
    np.fill_diagonal(q, 1.0 - mu)
    return q


def type_moments(n: np.ndarray, table) -> np.ndarray:
    """Per type: E[exp(payoff)], E[payoff], E[executed gives] per step against the current mix."""
    out = np.zeros((5, 3))
    for k, si in enumerate(STRATS):
        w = screen.partner_weights(n, k)
        out[k] = sum(w[l] * table[(si, sj)] for l, sj in enumerate(STRATS))
    return out


def run_test(keep: float, mu: float, steps: int = STEPS, report_steps=REPORT_STEPS):
    table = screen.test_arm_tables(keep)
    q = mutation_matrix(mu)
    n = np.array([screen.START[s] * N for s in STRATS])
    traj = {"arrivals": np.zeros(5)}
    for step in range(steps + 1):
        mom = type_moments(n, table)
        coop_rate = float(n @ mom[:, 2]) / (N * screen.ROUNDS)
        if step in report_steps:
            traj[step] = (n / N, coop_rate)
        if step == steps:
            break
        parent = n * mom[:, 0] / float(n @ mom[:, 0])
        traj["arrivals"] += mu / 4.0 * (1.0 - parent)  # a mutant never keeps its parent's strategy
        n = n + q @ parent - n / N
    return traj


def run_shuffled(mu: float):
    q = mutation_matrix(mu)
    n = np.array([screen.START[s] * N for s in STRATS])
    nu = 1.0
    traj = {}
    for step in range(STEPS + 1):
        x = n / N
        c_nai, c_exp, c_mean = screen.shuffled_coop_rates(x, nu)
        a = screen.shuffled_selection_weights(n, nu, c_nai, c_exp)
        if step in REPORT_STEPS:
            traj[step] = (x.copy(), float(x @ c_mean))
        if step == STEPS:
            break
        parent = n * a / float((n * a).sum())
        n = n + q @ parent - n / N
        nu = screen.P_KEEP * nu * (1 - 1 / N) + 1 / N
    return traj


def report(name: str, traj, steps: int = STEPS) -> None:
    print(f"\n== {name} ==")
    print("  step    ALLC    ALLD    TFT   GTFT   WSLS   recip   coop")
    for step, (x, coop) in ((k, v) for k, v in traj.items() if k != "arrivals"):
        recip = x[2] + x[3] + x[4]
        print(f"  {step:5d}  {x[0]:.4f}  {x[1]:.4f} {x[2]:.4f} {x[3]:.4f} {x[4]:.4f}  {recip:.4f} {coop:.4f}")
    x, coop = traj[steps]
    recip = x[2] + x[3] + x[4]
    e = screen.ENDPOINTS
    met = coop >= e["coop"] and recip >= e["recip"] and x[1] <= e["alld"]
    print(f"  endpoints at step {steps}: {'met' if met else 'not met'}")


def allc_and_door(end_mix: np.ndarray) -> None:
    """ALLC vs GTFT at the predicted end mix, and the ALLC share at which ALLD out-earns the mean."""
    table = screen.test_arm_tables(screen.TEST_KEEP)
    print("\nTest arm, ALLC against the reciprocators at the predicted end mix (mu = 0):")
    print("  mix: " + ", ".join(f"{s} {v:.3f}" for s, v in zip(STRATS, end_mix)))
    probe = end_mix.copy()
    probe[0] += 1.0 / N  # one ALLC
    probe[3] -= 1.0 / N
    mom = type_moments(probe * N, table)
    for k, s in enumerate(STRATS):
        print(f"  {s:5s} payoff {mom[k, 1]:.3f}  E[exp] {mom[k, 0]:.3f}")
    print("  ALLD against one partner type (payoff per step): " + ", ".join(
        f"{sj} {table[('ALLD', sj)][1]:.3f}" for sj in STRATS))

    print("\nThe door: ALLC share a, ALLD at 1/N (one mutant), the reciprocators scaled down in their end-mix")
    print("proportions (TFT : GTFT : WSLS fixed):")
    print("     a    E[exp] ALLD  mean E[exp]  ratio   ALLC E[exp]  GTFT E[exp]")
    def door_mix(a: float) -> np.ndarray:
        x = end_mix.copy()
        x[1] = 1.0 / N
        x[0] = a
        x[2:] = (1.0 - x[0] - x[1]) * end_mix[2:] / end_mix[2:].sum()
        return x

    def alld_ratio(a: float):
        x = door_mix(a)
        mom = type_moments(x * N, table)
        mean = float(x @ mom[:, 0])
        return mom[1, 0] / mean, mom, mean

    for a in (0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 0.7, 0.9):
        ratio, mom, mean = alld_ratio(a)
        print(f"  {a:.2f}   {mom[1, 0]:8.3f}    {mean:8.3f}    {ratio:.3f}   {mom[0, 0]:8.3f}    {mom[3, 0]:8.3f}")
    lo, hi = 0.0, 0.9
    if alld_ratio(hi)[0] <= 1.0:
        print("  ALLD never out-earns the mean up to ALLC share 0.9")
        return
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if alld_ratio(mid)[0] <= 1.0 else (lo, mid)
    print(f"  ALLD out-earns the mean above ALLC share {hi:.4f} (bisection; this end mix only)")


def main() -> None:
    screen.T, screen.R, screen.P, screen.S = rung4.B, rung4.B - rung4.COST, 0.0, -rung4.COST
    screen.pair_step_table = rung4.alternating_step_table_with_failures
    screen.shuffled_coop_rates = rung4.shuffled_coop_rates_with_failures
    print(f"Rung 4 settings (b = {rung4.B}, c = {rung4.COST}, {rung4.TURNS} turns, e = {rung4.E_FAIL}) plus mutation")
    for mu in MUS:
        print(f"\nmu = {mu}: expected mutants per run {mu * STEPS:.1f} (5,000 births)")
    end_mix = None
    for mu in MUS:
        print(f"\n######## mu = {mu} ########")
        test = run_test(screen.TEST_KEEP, mu)
        report(f"test arm, mu = {mu}", test)
        print("  expected arrivals by mutation over the run (target strategy; depends on the parent mix): "
              + ", ".join(f"{s} {a:.2f}" for s, a in zip(STRATS, test["arrivals"])))
        report(f"p0 arm (r = {screen.P0_KEEP:.4f}), mu = {mu}", run_test(screen.P0_KEEP, mu))
        report(f"p0 arm (r = 0), mu = {mu}", run_test(0.0, mu))
        report(f"shuffled-memory control, mu = {mu}", run_shuffled(mu))
        if end_mix is None:
            end_mix = run_test(screen.TEST_KEEP, 0.0)[STEPS][0]
    allc_and_door(end_mix)
    long_steps = 20 * STEPS
    long_report = (5000, 10000, 20000, 40000, 60000, 80000, 100000)
    for mu in MUS:
        report(f"test arm beyond the registered horizon (not registered), mu = {mu}",
               run_test(screen.TEST_KEEP, mu, long_steps, long_report), long_steps)


if __name__ == "__main__":
    main()
