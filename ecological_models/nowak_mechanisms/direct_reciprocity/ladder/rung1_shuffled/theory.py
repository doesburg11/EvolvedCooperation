#!/usr/bin/env python3
"""Rung 1 theory screen: deterministic recursion, no simulation.

Predicts the strategy composition over 5,000 async Moran steps for three arms of rung 1
(see ../README.md, "Rung 1"):

- test:     rung-0 model unchanged (pair memory read for the current partner);
- shuffled: each reciprocal read is redirected to the actor's own record of a random
            other partner it has met; with no such partner, the optimistic default;
- p0:       test arm with partner_persistence_probability = 0 (reported arm).

Approximations (stated in THEORY_SCREEN_RUNG1.md):
1. Partner types are drawn from current population frequencies (n_k - [k == s]) / (N - 1).
2. Test arm: a pair's history continues each step with probability p * (1 - 1/N)^2 (pair kept,
   neither member replaced); history lengths are geometric; a new pair starts from the default
   state (both records C, WSLS payoff at aspiration, equivalent to a CC record). Re-meeting a
   former partner is ignored, which can only understate the reciprocators' advantage.
   p0 arm: a new partner each step, but records of former partners are kept until replacement.
   A meeting continues a remembered history with probability r = s q / (1 - s (1 - q)), q = 1/(N - 1),
   s = (1 - 1/N)^2 (the chance the two met before and neither was replaced since; stationary
   value used from step 0, which overstates memory early on). Reported with r = 0 as well.
3. Shuffled arm: each read is a fresh draw, so actions are treated as independent across
   rounds and of the current partner (ignores that an individual with a single eligible record
   reads the same frozen record all step). A record's partner action is C at the
   population-average rate; a WSLS record's own and partner actions are treated as independent
   (the joint action-payoff record is not tracked). Rates are solved as a fixed point each step,
   so records adjust instantly (the model's records lag). The partner is fixed for the 3 rounds:
   moments are computed per partner class (type, naive or not) and then averaged.
   "Naive" individuals have met no one but the current partner and use the default (C); their
   share follows nu' = p * nu * (1 - 1/N) + 1/N (newborns have met no one, whether or not their
   pair is kept), starting at 1.
4. Selection: P(parent in type k) = n_k * E[exp(f_k)] / sum_j n_j * E[exp(f_j)], with the
   expectation over partner type and pair state: a ratio of expectations, not the expected
   softmax of the realized population. The dead individual is uniform. Counts are continuous
   (no drift): n_k' = n_k + P_k - n_k / N.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung1_shuffled.theory
"""

from __future__ import annotations

import itertools
import math

import numpy as np

# Rung-0 settings (moran_models/.../well_mixed: proof_stability_vs_invasion.py and configs).
N = 200
STEPS = 5000
ROUNDS = 3
P_KEEP = 0.9
TEMPERATURE = 1.0
T, R, P, S = 1.7, 1.0, 0.0, -0.5
GTFT_FORGIVE = 0.25
ASPIRATION = 1.0
START = {"ALLC": 0.0, "ALLD": 0.05, "TFT": 0.32, "GTFT": 0.36, "WSLS": 0.27}
STRATS = ("ALLC", "ALLD", "TFT", "GTFT", "WSLS")
RECIPROCAL = ("TFT", "GTFT", "WSLS")
C, D = 1, 0
ENDPOINTS = {"coop": 0.60, "recip": 0.50, "alld": 0.25}
REPORT_STEPS = (0, 10, 50, 100, 250, 500, 1000, 2000, 3000, 5000)
TEST_KEEP = P_KEEP * (1 - 1 / N) ** 2


def remembered_meeting_probability() -> float:
    """p0 arm: chance a random new partner was met before and neither was replaced since."""
    # Sum over the most recent meeting k steps ago: q (1 - q)^(k - 1), both survived since: s^k.
    q = 1 / (N - 1)
    s = (1 - 1 / N) ** 2
    return s * q / (1 - s * (1 - q))


P0_KEEP = remembered_meeting_probability()
NU_STATIONARY = (1 / N) / (1 - P_KEEP * (1 - 1 / N))


def payoff(a: int, b: int) -> float:
    if a == C and b == C:
        return R
    if a == C and b == D:
        return S
    if a == D and b == C:
        return T
    return P


def p_coop_given_record(strat: str, own: int, other: int) -> float:
    """Probability of C given the record (own last action, partner's last action toward me)."""
    if strat == "ALLC":
        return 1.0
    if strat == "ALLD":
        return 0.0
    if strat == "TFT":
        return 1.0 if other == C else 0.0
    if strat == "GTFT":
        return 1.0 if other == C else GTFT_FORGIVE
    if strat == "WSLS":
        stay = payoff(own, other) >= ASPIRATION
        return float(own) if stay else float(1 - own)
    raise ValueError(strat)


STATES = list(itertools.product((C, D), (C, D)))  # (a_i last toward j, a_j last toward i)


def pair_step_table(si: str, sj: str):
    """For a start-of-step state, the distribution of (end state, payoff_i, coop_i) over 3 rounds."""
    table = {}
    for start in STATES:
        frontier = [(start, 1.0, 0.0, 0)]
        for _ in range(ROUNDS):
            nxt = []
            for (ai, aj), pr, pay, coop in frontier:
                qi = p_coop_given_record(si, ai, aj)
                qj = p_coop_given_record(sj, aj, ai)
                for bi, pi in ((C, qi), (D, 1 - qi)):
                    for bj, pj in ((C, qj), (D, 1 - qj)):
                        w = pr * pi * pj
                        if w > 0:
                            nxt.append(((bi, bj), w, pay + payoff(bi, bj), coop + bi))
            frontier = nxt
        table[start] = frontier
    return table


def pair_moments(si: str, sj: str, keep: float):
    """E[exp(payoff_i/TEMP)], E[payoff_i], E[coop actions of i] per step for an i of type si paired with sj,
    averaged over the stationary geometric pair-age distribution starting from the CC default."""
    table = pair_step_table(si, sj)
    idx = {s: k for k, s in enumerate(STATES)}
    trans = np.zeros((4, 4))
    per_state = np.zeros((4, 3))
    for st, outs in table.items():
        for end, w, pay, coop in outs:
            trans[idx[st], idx[end]] += w
            per_state[idx[st]] += w * np.array([math.exp(pay / TEMPERATURE), pay, coop])
    v = np.zeros(4)
    v[idx[(C, C)]] = 1.0
    total = np.zeros(3)
    weight = 1.0 - keep if keep > 0 else 1.0
    age = 0
    while True:
        total += weight * (v @ per_state)
        if keep == 0:
            break
        weight *= keep
        v = v @ trans
        age += 1
        if weight < 1e-14:
            break
    return total


def test_arm_tables(keep: float):
    return {(si, sj): pair_moments(si, sj, keep) for si in STRATS for sj in STRATS}


def partner_weights(n: np.ndarray, k: int) -> np.ndarray:
    w = n.copy()
    w[k] -= 1.0
    w = np.clip(w, 0.0, None)
    return w / (N - 1)


def run_test(keep: float):
    table = test_arm_tables(keep)
    n = np.array([START[s] * N for s in STRATS])
    traj = {}
    for step in range(STEPS + 1):
        A = np.zeros(5)
        coop = 0.0
        for k, si in enumerate(STRATS):
            w = partner_weights(n, k)
            mom = sum(w[l] * table[(si, sj)] for l, sj in enumerate(STRATS))
            A[k] = mom[0]
            coop += n[k] * mom[2]
        coop_rate = coop / (N * ROUNDS)
        if step in REPORT_STEPS:
            traj[step] = (n / N, coop_rate)
        if step == STEPS:
            break
        parent = n * A / float((n * A).sum())
        n = n + parent - n / N
    return traj


def shuffled_coop_rates(x: np.ndarray, nu: float):
    """Fixed point of per-type cooperation probabilities under shuffled reads.

    Returns (c_naive, c_expert, c_mean) per type; c_mean is the type average used for records.
    """
    c_mean = np.array([1.0, 0.0, 0.9, 0.9, 0.9])
    for _ in range(500):
        rho = float(x @ c_mean)  # chance a record's partner action is C
        c_exp = np.zeros(5)
        for k, s in enumerate(STRATS):
            if s in ("TFT", "GTFT"):
                c_exp[k] = rho * 1.0 + (1 - rho) * p_coop_given_record(s, C, D)
            elif s == "WSLS":
                own = c_mean[k]
                c_exp[k] = sum(
                    po * pr * p_coop_given_record(s, a, b)
                    for a, po in ((C, own), (D, 1 - own))
                    for b, pr in ((C, rho), (D, 1 - rho))
                )
            else:
                c_exp[k] = p_coop_given_record(s, C, C)
        c_nai = np.array([1.0, 0.0, 1.0, 1.0, 1.0])
        new_mean = nu * c_nai + (1 - nu) * c_exp
        if np.max(np.abs(new_mean - c_mean)) < 1e-13:
            c_mean = new_mean
            break
        c_mean = new_mean
    return c_nai, c_exp, c_mean


def shuffled_selection_weights(n, nu, c_nai, c_exp) -> np.ndarray:
    """E[exp(payoff)] per type: own class (naive or not) and partner class fixed for the 3 rounds."""
    A = np.zeros(5)
    for k in range(5):
        w = partner_weights(n, k)
        w = w / float(w.sum())
        acc = 0.0
        for own_share, ck in ((nu, c_nai[k]), (1 - nu, c_exp[k])):
            for l in range(5):
                for partner_share, cl in ((nu, c_nai[l]), (1 - nu, c_exp[l])):
                    one = sum(
                        pa * pb * math.exp(payoff(a, b) / TEMPERATURE)
                        for a, pa in ((C, ck), (D, 1 - ck))
                        for b, pb in ((C, cl), (D, 1 - cl))
                    )
                    acc += own_share * w[l] * partner_share * one**ROUNDS
        A[k] = acc
    return A


def run_shuffled():
    n = np.array([START[s] * N for s in STRATS])
    nu = 1.0
    traj = {}
    for step in range(STEPS + 1):
        x = n / N
        c_nai, c_exp, c_mean = shuffled_coop_rates(x, nu)
        A = shuffled_selection_weights(n, nu, c_nai, c_exp)
        coop_rate = float(x @ c_mean)
        if step in REPORT_STEPS:
            traj[step] = (x.copy(), coop_rate)
        if step == STEPS:
            break
        parent = n * A / float((n * A).sum())
        n = n + parent - n / N
        nu = P_KEEP * nu * (1 - 1 / N) + 1 / N
    return traj


def report(name: str, traj) -> None:
    print(f"\n== {name} ==")
    print("  step    ALLD    TFT   GTFT   WSLS   recip   coop")
    for step, (x, coop) in traj.items():
        recip = sum(x[STRATS.index(s)] for s in RECIPROCAL)
        print(
            f"  {step:5d}  {x[1]:.4f} {x[2]:.4f} {x[3]:.4f} {x[4]:.4f}  {recip:.4f} {coop:.4f}"
        )
    x, coop = traj[STEPS]
    recip = sum(x[STRATS.index(s)] for s in RECIPROCAL)
    met = coop >= ENDPOINTS["coop"] and recip >= ENDPOINTS["recip"] and x[1] <= ENDPOINTS["alld"]
    print(f"  endpoints at step {STEPS}: {'met' if met else 'not met'}")


def initial_payoffs() -> None:
    """Expected per-step payoff (3 rounds) at the start mix, stationary pair ages (test) / nu = stationary (shuffled)."""
    n = np.array([START[s] * N for s in STRATS])
    for arm, keep in (
        ("test arm, stationary pair ages", TEST_KEEP),
        (f"p0 arm, remembered meetings r = {P0_KEEP:.4f}", P0_KEEP),
        ("p0 arm, sensitivity r = 0", 0.0),
    ):
        table = test_arm_tables(keep)
        print(f"\nExpected payoff per step at the starting mix ({arm}):")
        for k, si in enumerate(STRATS):
            if n[k] == 0:
                continue
            w = partner_weights(n, k)
            mom = sum(w[l] * table[(si, sj)] for l, sj in enumerate(STRATS))
            print(f"  {si:5s} payoff {mom[1]:.3f}  E[exp] {mom[0]:.2f}")
        print("  ALLD payoff per step against: " + ", ".join(
            f"{sj} {table[('ALLD', sj)][1]:.3f}" for sj in STRATS))
    nu_stat = NU_STATIONARY
    c_nai, c_exp, c_mean = shuffled_coop_rates(n / N, nu_stat)
    print(f"Shuffled arm at the starting mix (nu = {nu_stat:.4f}): P(C) experienced reciprocators:")
    for k, s in enumerate(STRATS):
        if n[k] and s in RECIPROCAL:
            print(f"  {s:5s} {c_exp[k]:.4f}")
    A = shuffled_selection_weights(n, nu_stat, c_nai, c_exp)
    for k, si in enumerate(STRATS):
        if n[k] == 0:
            continue
        w = partner_weights(n, k)
        q = float(w @ c_mean) / float(w.sum())
        ck = c_mean[k]
        pay = ROUNDS * (ck * (q * R + (1 - q) * S) + (1 - ck) * (q * T + (1 - q) * P))
        print(f"  {si:5s} mean payoff {pay:.3f}  E[exp] {A[k]:.2f}")
    x_tft = np.array([0.0, 0.05, 0.95, 0.0, 0.0])
    for nu in (0.0, nu_stat):
        _, c_exp_tft, c_mean_tft = shuffled_coop_rates(x_tft, nu)
        print(f"Pure TFT + 5% ALLD, nu = {nu:.4f}: experienced TFT P(C) {c_exp_tft[2]:.4f}, "
              f"population cooperation {float(x_tft @ c_mean_tft):.4f}")


def main() -> None:
    initial_payoffs()
    report(f"test arm (pair history continues with prob {TEST_KEEP:.4f} per step)", run_test(TEST_KEEP))
    report(f"p0 arm (remembered meetings, r = {P0_KEEP:.4f})", run_test(P0_KEEP))
    report("p0 arm, sensitivity (former partners forgotten, r = 0)", run_test(0.0))
    report("shuffled-memory control", run_shuffled())


if __name__ == "__main__":
    main()
