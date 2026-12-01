#!/usr/bin/env python3
"""Rung 4 theory screen: failed help in the alternating donation game.

Rung 3's recursion (../rung3_alternating/theory.py on top of ../rung1_shuffled/theory.py), plus one change:
an intended give fails with probability E_FAIL = 0.05 and becomes D (C -> D only; an intended D is never
turned into C). The recipient gets nothing and the donor pays nothing. Every record stores the executed act,
so a failed give looks like a defection to the partner and to the donor's own WSLS record.

- Test and p0 arms: the alternating pair table with each donor's give probability multiplied by (1 - E_FAIL).
- Shuffled arm: rung 1's fixed point with executed give probabilities. Naive individuals give with
  probability 1 - E_FAIL (ALLC and reciprocators), experienced ones with (1 - E_FAIL) x their rule's probability.

It replaces the payoffs, the pair table and the shuffled fixed point on the shared rung-1 module for the rest of
the interpreter, so run it as its own process (the command below).

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung4_failed_help.theory
"""

from __future__ import annotations

import numpy as np

from ..rung1_shuffled import theory as screen

B, COST = 1.5, 0.5
TURNS = 6
E_FAIL = 0.05
C, D = screen.C, screen.D


def executed_give(strat: str, own: int, other: int) -> float:
    return (1.0 - E_FAIL) * screen.p_coop_given_record(strat, own, other)


def alternating_step_table_with_failures(si: str, sj: str):
    """Per start state (a_i, a_j): list of (end state, probability, payoff_i, executed gives by i)."""
    table = {}
    for start in screen.STATES:
        frontier = []
        for i_first in (True, False):
            state = [(start, 0.5, 0.0, 0)]
            for turn in range(TURNS):
                i_donor = (turn % 2 == 0) == i_first
                nxt = []
                for (ai, aj), pr, pay, coop in state:
                    if i_donor:
                        q = executed_give(si, ai, aj)
                        for act, w in ((C, q), (D, 1 - q)):
                            if pr * w > 0:
                                nxt.append(((act, aj), pr * w, pay - COST * act, coop + act))
                    else:
                        q = executed_give(sj, aj, ai)
                        for act, w in ((C, q), (D, 1 - q)):
                            if pr * w > 0:
                                nxt.append(((ai, act), pr * w, pay + B * act, coop))
                state = nxt
            frontier.extend(state)
        table[start] = frontier
    return table


def shuffled_coop_rates_with_failures(x: np.ndarray, nu: float):
    """Rung 1's fixed point with executed (not intended) gives in the records."""
    keep = 1.0 - E_FAIL
    c_mean = np.array([keep, 0.0, 0.9, 0.9, 0.9])
    c_nai = np.array([keep, 0.0, keep, keep, keep])
    c_exp = np.zeros(5)
    for _ in range(1000):
        rho = float(x @ c_mean)
        for k, s in enumerate(screen.STRATS):
            if s in ("TFT", "GTFT"):
                c_exp[k] = rho * executed_give(s, C, C) + (1 - rho) * executed_give(s, C, D)
            elif s == "WSLS":
                own = c_mean[k]
                c_exp[k] = sum(
                    po * pr * executed_give(s, a, b)
                    for a, po in ((C, own), (D, 1 - own))
                    for b, pr in ((C, rho), (D, 1 - rho))
                )
            else:
                c_exp[k] = executed_give(s, C, C)
        new_mean = nu * c_nai + (1 - nu) * c_exp
        if np.max(np.abs(new_mean - c_mean)) < 1e-13:
            c_mean = new_mean
            break
        c_mean = new_mean
    return c_nai, c_exp.copy(), c_mean


def tft_pair_lock_in() -> None:
    """How fast a TFT-TFT pair locks into mutual D, and how other pairs recover."""
    table = alternating_step_table_with_failures
    for si, sj in (("TFT", "TFT"), ("GTFT", "GTFT"), ("WSLS", "WSLS"), ("TFT", "WSLS"), ("TFT", "GTFT")):
        t = table(si, sj)
        idx = {s: k for k, s in enumerate(screen.STATES)}
        trans = np.zeros((4, 4))
        for st, outs in t.items():
            for end, w, _, _ in outs:
                trans[idx[st], idx[end]] += w
        v = np.zeros(4)
        v[idx[(C, C)]] = 1.0
        line = []
        for step in range(1, 21):
            v = v @ trans
            if step in (1, 5, 10, 20):
                line.append(f"step {step}: P(CC) {v[idx[(C, C)]]:.3f} P(DD) {v[idx[(D, D)]]:.3f}")
        m = screen.pair_moments(si, sj, screen.TEST_KEEP)
        print(f"  {si:4s}-{sj:4s} test-arm payoff per step {m[1]:.3f}; from CC: " + "; ".join(line))


def main() -> None:
    screen.T, screen.R, screen.P, screen.S = B, B - COST, 0.0, -COST
    screen.pair_step_table = alternating_step_table_with_failures
    screen.shuffled_coop_rates = shuffled_coop_rates_with_failures
    print(f"Alternating donation game b = {B}, c = {COST}, {TURNS} turns, failed help e = {E_FAIL} (C -> D)")
    print("Pair records over steps (pair kept, nobody replaced) and test-arm payoffs:")
    tft_pair_lock_in()
    screen.main()


if __name__ == "__main__":
    main()
