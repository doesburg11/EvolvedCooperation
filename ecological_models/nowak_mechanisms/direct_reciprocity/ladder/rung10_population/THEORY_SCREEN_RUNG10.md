# Rung 10 theory screen: population size follows food (2026-12-04)

Script: `theory.py` in this folder; output: `theory_output.txt`. Run from the repo root with
`./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung10_population.theory`
(about 1 min on 16 processes).

**The planned change** (ladder plan, rung 10): starvation deaths are no longer refilled; births are limited only by
energy; the total food inflow is fixed (F = 2,000 units per step in catches of 20, whatever N is), with a
maintenance cost per step so that the carrying capacity is finite. Rung 9b (conserved transfer) was deferred on
2026-12-04 (`../rung9b_conserved_transfer/THEORY_SCREEN_RUNG9B.md`), so rung 10 is built on rung 9a, where gifts
still create energy (b = 1.5, c = 0.5).

**Candidate rules** (store-only simulation; no partners, memory or strategies): store update
S ← (1 − δ) S + food − u + π (rung 9a's update minus an upkeep u per individual-step); every individual with
S < σ = 25 after the update dies and is not refilled; then every individual with S ≥ R = κ + 25 = 125 gives birth
once, pays κ = 100, and the newborn starts at κ. No softmax draw and no random death (a background death rate
d = 1 / 2,000 was also screened). Gift balances π per individual-step drawn independently: "cooperative" (rung 9a's
test-arm last-step mean 2.5, variance 0.95), "full cooperation" (every pair gives at all six turns with 5% failure:
mean 2.85, variance 0.36, the most a population can gain), "defecting" (0). 40,000 steps from N = 2,000 at store κ,
measured over the last 20,000; 3 seeds.

## Points

1. **Without an upkeep, gifts that create energy make the population explode.** A cooperative individual's income
   does not fall to zero as N grows: the gift surplus alone (2.5-2.85 per step) is more than the leak at the line
   (0.25). With u = 0 or 1 the cooperative populations pass the cap of 20,000 within 76-223 steps; with u = 2.0
   they pass it in 3 of 3 seeds at full cooperation and, without background deaths, at the test-arm surplus too.
   These finite runs show growth past the cap, not that growth is unbounded. A sufficient condition follows from
   the rules: each individual gives at most 3 times per step, so gifts create at most 3 (b − c) = 3 units per
   individual-step; an upkeep u ≥ 3 cancels that, and the total store then stays at or below 200,000, so
   N ≤ 8,000 (the pre-registration gives the argument). 2.85 is only the expected surplus at full cooperation.
2. **Population size and turnover at the candidate upkeeps** (d = 0; N and turnovers over the measured window):

   | u | Cooperative (2.5) | Full cooperation (2.85) | Defecting (0) |
   | --- | --- | --- | --- |
   | 2.5 | N 2,713, 91 turnovers per 50,000 steps | N 9,943, 1.5 turnovers | N 549, 832 turnovers |
   | 3.0 | N 1,489, 245 turnovers | N 2,192, 126 turnovers | N 478, 940 turnovers |
   | 3.5 | N 1,037, 401 turnovers | N 1,318, 287 turnovers | N 421, 1,086 turnovers |
   | 4.0 | N 798, 553 turnovers | N 951, 443 turnovers | N 379, 1,170 turnovers |

   Seeds differ by at most 13 in N. At u = 2.5, below the full-cooperation surplus of 2.85, the full-cooperation
   population sat at about 10,000 with almost no turnover over the 40,000 steps (whether it would stay finite is
   not shown). A background death rate of 1 / 2,000 changes N by at most about 5% at u ≥ 3 (more at u = 2.5) and
   adds a few turnovers.
3. **Births at a threshold select strongly on energy.** In a 95/5 mix of "reciprocators" (balance as "cooperative")
   and ALLD (rung 9a's test-arm ALLD balance: mean 1.35, variance 1.28), with types inherited and no mutation, ALLD
   is gone by step 1,000 in 6 of 6 runs (u = 3.0 and 3.5; by step 87-173, from exact counts). This is selection
   conditional on fixed income distributions: it shows that an income difference of that size is selected
   strongly under these rules, not that reciprocity produces it in the model, nor whether ALLD is removed mainly by
   starvation or by fewer births. The screen runs no matched softmax comparison. In the model, ALLD's balance falls
   as reciprocators learn and reciprocators' falls as ALLD spreads.
4. **Mean stores** settle at 67-75 in every finite case except full cooperation at u = 2.5 (55): births take every store that reaches 125 back to 25, and
   starvation removes those that fall below 25. Every death is a starvation death when d = 0.

## What it means for the rung

- **Upkeep u = 3.0**: equal to the largest possible gift creation per individual-step (3 gives × (b − c)), which
  makes the population bounded for any strategy mix. A cooperative reference population then settles near
  1,500-2,200, a defecting one near 480, so the population size itself reports how much energy the gifts create. u = 3.5 would leave more room above the surplus at the price of smaller populations (about
  1,000-1,300 cooperative, 420 defecting).
- **No background death (d = 0)**: the Moran replacement's random death goes together with its birth draw;
  every death is then a starvation death, as in PPG. The screen shows d = 1 / 2,000 would change little.
- **Turnover is much faster than before**: about 125-245 turnovers per 50,000 steps in a cooperative population and
  about 940 in a defecting one, against 25 from the usual replacement in rungs 6a-9a. The mutation probability per
  birth stays 0.01, so the mutation input per step is several times higher.
- **Selection on a fixed income difference is strong** (point 3). Qualitative hypothesis: the test arm keeps
  reciprocity and the control fails. The 480 is the no-gift reference, not a prediction: the screen holds the
  balances fixed, so it does not predict the shares or the population sizes in the model.
- **What the screen does not show:** partners, memory, the shuffled control, mutation and how the gift balances
  respond to the mix; small-population drift in a control that falls to a few hundred individuals. Extinction
  cannot occur under the rules (an individual that gets a catch always survives the update), and none occurred.
