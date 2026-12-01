#!/usr/bin/env python3
"""Rung 2 theory screen: rung 1's deterministic recursion with donation-game payoffs.

Donation game: T = b, R = b - c, P = 0, S = -c with b = 1.5, c = 0.5, so R = 1.0 and S = -0.5 stay as
in rungs 0-1 and only T changes (1.7 -> 1.5). Everything else, including every approximation, is the
rung-1 screen (../rung1_shuffled/theory.py and THEORY_SCREEN_RUNG1.md); this script only sets the
payoffs and adds the TFT benchmark.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung2_donation.theory
"""

from __future__ import annotations

from ..rung1_shuffled import theory as screen

B, COST = 1.5, 0.5


def main() -> None:
    screen.T, screen.R, screen.P, screen.S = B, B - COST, 0.0, -COST
    print(f"Donation game b = {B}, c = {COST}: T/R/P/S = {screen.T}/{screen.R}/{screen.P}/{screen.S}")
    print(f"TFT benchmark (infinitely repeated, no errors): TFT resists ALLD if w > c/b = {COST / B:.3f}")
    print(f"  per-step pair continuation in the test arm: {screen.TEST_KEEP:.3f}; "
          f"rounds within a step add continuation 1 between rounds 1-2 and 2-3")
    screen.main()


if __name__ == "__main__":
    main()
