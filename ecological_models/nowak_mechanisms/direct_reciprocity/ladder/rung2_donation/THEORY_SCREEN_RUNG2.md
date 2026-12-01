# Rung 2 theory screen: donation-game payoffs (2026-12-01)

Calculation only, no simulation: `theory.py` in this folder, written and run 2026-12-01, before any rung-2 code
and before the rung-2 pre-registration was agreed. Run from the repo root (about 20 s):

```bash
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung2_donation.theory
```

## What it computes

Rung 1's deterministic recursion (`../rung1_shuffled/theory.py`, approximations listed in
`../rung1_shuffled/THEORY_SCREEN_RUNG1.md`), with the payoffs replaced by the donation game: T = b = 1.5,
R = b − c = 1.0, P = 0, S = −c = −0.5 (b = 1.5, c = 0.5). Only T changes from rung 1 (1.7 → 1.5). WSLS's
aspiration stays at 1.0, so WSLS still "stays" after R and T and "shifts" after P and S. The script sets the four
payoffs on the rung-1 module and calls its `main()`; no other line differs.

## Results

Expected payoff per step at the starting mix, with E[exp(payoff)] in brackets (rung 1 values for comparison):

| Type | Test arm | p0 (r = 0.333) | p0 (r = 0) | Shuffled (stationary ν) |
| --- | --- | --- | --- | --- |
| ALLD, rung 2 | 1.126 (6.67) | 1.713 (10.08) | 2.111 (12.61) | 2.695 (32.35) |
| ALLD, rung 1 | 1.276 (9.56) | 1.941 (14.87) | 2.392 (18.83) | 3.054 (55.65) |
| TFT, rung 2 | 2.847 (19.12) | 2.832 (19.11) | 2.824 (19.11) | 1.758 (14.10) |
| GTFT, rung 2 | 2.828 (19.11) | 2.818 (19.11) | 2.812 (19.10) | 1.612 (12.04) |
| WSLS, rung 2 | 2.811 (19.10) | 2.805 (19.10) | 2.799 (19.09) | 1.889 (16.12) |

At a fixed composition, in the test and p0 calculations, only ALLD's payoff falls: it earns T against
cooperators, while reciprocators earn R among themselves in nearly every round. Under shuffling, reciprocators'
payoffs fall too (TFT 1.896 → 1.758, GTFT 1.715 → 1.612, WSLS 2.057 → 1.889), because they sometimes defect
against cooperators and earn the lower T. Given the composition and the naive share, the shuffled cooperation
probabilities do not depend on the payoffs (WSLS's stay/shift rule is the same here): 0.60 TFT, 0.70 GTFT,
0.51 WSLS at the start. Their trajectories still depend on the payoffs through selection.

Trajectories (ALLD share; cooperation):

| Step | Test ALLD | Test coop | p0 ALLD | p0 (r = 0) ALLD | Shuffled ALLD | Shuffled recip | Shuffled coop |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.050 | 0.915 | 0.050 | 0.050 | 0.050 | 0.950 | 0.950 |
| 50 | 0.043 | 0.927 | 0.045 | 0.046 | 0.074 | 0.926 | 0.562 |
| 500 | 0.010 | 0.983 | 0.016 | 0.022 | 0.338 | 0.662 | 0.282 |
| 1000 | 0.002 | 0.997 | 0.005 | 0.009 | 0.595 | 0.405 | 0.109 |
| 2000 | 0.000 | 1.000 | 0.000 | 0.002 | 0.790 | 0.210 | 0.023 |
| 5000 | 0.000 | 1.000 | 0.000 | 0.000 | 0.916 | 0.084 | 0.005 |

Endpoints at step 5,000: **test met, p0 met (both variants), shuffled not met** (all three missed by wide
margins).

## Reading

- **Direction as in rung 1:** the test arm is maintained and the control collapses. A lower T makes defection
  less profitable everywhere. ALLD's selection weight against reciprocators falls in every arm, so the test arm
  and the p0 arm hold a little more firmly than in rung 1.
- **The control collapses a little more slowly** (ALLD at step 5,000: 0.916 against 0.936 in rung 1), because
  ALLD's selection advantage under shuffling is smaller. For example, ALLD's E[exp] relative to TFT's at the
  start falls from 55.65/18.88 ≈ 2.95 to 32.35/14.10 ≈ 2.29. Cooperation still falls below 0.60 by about step 50
  (0.562 against 0.540 in rung 1). That early fall comes mainly from defection records spreading, which at a
  given composition does not depend on the payoffs. The predicted margins are still wide. Rung 1's simulation
  collapsed further than its screen (ALLD 0.99 against 0.94), but that does not show how far rung 2's will.
- **TFT benchmark:** w > c/b = 1/3. The test arm's per-step pair continuation is 0.89, and the 3 rounds within a
  step follow each other with continuation 1. This benchmark is for TFT against ALLD in an infinitely repeated
  game without errors. It is not an exact condition for this finite, five-strategy model.
- **What the screen cannot show:** as in rung 1 (drift at N = 200, record lag, frozen single records, WSLS joint
  records, the exact softmax). It gives directions, not pass rates.
