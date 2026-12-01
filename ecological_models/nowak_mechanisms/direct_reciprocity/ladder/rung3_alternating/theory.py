#!/usr/bin/env python3
"""Rung 3 theory screen: one-way, alternating donor acts.

Rung 2's recursion (../rung1_shuffled/theory.py with donation payoffs b = 1.5, c = 0.5), with the
simultaneous 3-round pair game replaced by an alternating one:

- A step has 6 turns per pair. The first donor is drawn by a fair coin per pair per step; then the two
  alternate, so each is donor 3 times. Only the donor acts: giving costs it c and gives the recipient b.
- A record is (own last act toward the partner, partner's last act toward me). A new pair starts from (C, C),
  the optimistic default.
- TFT gives if the partner's last act toward it was C; GTFT also forgives with probability 0.25. WSLS evaluates
  the latest donor-recipient cycle, b * [partner gave] - c * [I gave], against the aspiration b - c = 1.0:
  it repeats its last act after (C, C) and (D, C) and switches after (C, D) and (D, D). In the PD form this is
  exactly the rung-0 to rung-2 rule, because the donation payoff is additive.
- A donor sees the partner's act from the previous turn.

Test and p0 arms: only the pair step table changes (enumerated exactly over the coin and 6 turns).
Shuffled arm: unchanged from rung 2. With additive donation payoffs, a step's payoff is the sum of 3 own
gives (-c each) and 3 partner gives (+b each), so its exp-moment is the same product as for 3 simultaneous
rounds when acts are treated as independent fresh draws (approximation 3 of the rung-1 screen).

It replaces the payoffs and the pair table on the shared rung-1 module for the rest of the interpreter, so run
it as its own process (the command below), not after another screen in the same interpreter.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung3_alternating.theory
"""

from __future__ import annotations

from ..rung1_shuffled import theory as screen

B, COST = 1.5, 0.5
TURNS = 6
C, D = screen.C, screen.D


def alternating_step_table(si: str, sj: str):
    """Per start state (a_i, a_j): list of (end state, probability, payoff_i, donor acts C by i)."""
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
                        q = screen.p_coop_given_record(si, ai, aj)
                        for act, w in ((C, q), (D, 1 - q)):
                            if pr * w > 0:
                                nxt.append(((act, aj), pr * w, pay - COST * act, coop + act))
                    else:
                        q = screen.p_coop_given_record(sj, aj, ai)
                        for act, w in ((C, q), (D, 1 - q)):
                            if pr * w > 0:
                                nxt.append(((ai, act), pr * w, pay + B * act, coop))
                state = nxt
            frontier.extend(state)
        table[start] = frontier
    return table


def main() -> None:
    screen.T, screen.R, screen.P, screen.S = B, B - COST, 0.0, -COST
    screen.pair_step_table = alternating_step_table
    print(f"Alternating donation game b = {B}, c = {COST}, {TURNS} turns per step (3 as donor each)")
    for sj in ("TFT", "GTFT", "WSLS", "ALLD"):
        for si in ("ALLD", "TFT", "WSLS"):
            m = screen.pair_moments(si, sj, 0.0)
            print(f"  fresh pair, one step: {si:4s} vs {sj:4s} payoff {m[1]:.3f}")
    screen.main()


if __name__ == "__main__":
    main()
