# Rung 9b theory screen: conserved transfer (2026-12-04)

Script: `theory.py` in this folder; output: `theory_output.txt`. Run from the repo root with
`./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9b_conserved_transfer.theory`
(7 min on 16 processes).

**The planned change** (ladder plan, rung 9b): a gift moves energy one-to-one (b = c in energy), so any benefit to
the recipient must come from its state. The plan asks the screen to show that giving is still costly and still a
dilemma. This is also the "shared theory screen" of the risk-pooling note: estimate V(S), the fitness value of a
store, in rung 9a's ecology, and the effective b / c = V′(S_recipient) / V′(S_donor) at the stores where gifts
would happen.

## Points

1. **The game in energy.** With b = c = 0.5: T = 0.5, R = 0, P = 0, S = −0.5. Mutual giving pays exactly what
   mutual refusal pays (R = P), so in energy there is nothing for reciprocity to maintain, and the TFT benchmark
   w > c / b = 1 cannot be met. Giving is still costly to the donor (condition 1 holds); whether it is a dilemma
   depends only on how the value of energy differs between donor and recipient.
2. **The ecology without gifts** (rung 9a's rule: σ = 25, bar κ + 25 = 125, refills, softmax over δS; 16 seeds ×
   220,000 steps). With conserved gifts the total store does not depend on giving, so this is the reference
   distribution. Mean store 94.8, sd 30.2 (quantiles 1/10/50/90/99%: 34, 57, 93, 135, 175). Barred share 0.84
   (S < 125). Starvations 0.41 per step, each refilled, plus 1.0 usual birth per step. 5.8% of start-of-step stores
   are below 50. (In rung 9a the test arm's stores sat near 330, because gifts created energy.)
3. **V(S)**, expected future lifetime births of an individual with start-of-step store S (11.5 million samples;
   mean 1.00; local-linear slope, bandwidth 10; bootstrap over seeds):

   | S | 25 | 50 | 75 | 100 | 125 | 150 | 175 | 200 |
   | --- | --- | --- | --- | --- | --- | --- | --- | --- |
   | V | 0.37 | 0.87 | 0.95 | 1.00 | 1.07 | 1.19 | 1.30 | 1.40 |
   | 100 × V′ | 2.58 | 0.48 | 0.19 | 0.22 | 0.35 | 0.48 | 0.45 | 0.37 |

   V is **S-shaped**: steep and concave just above the starvation line (25-75), flat near the mean store, and
   **convex** from about 75 to 150, where the birth bar and the convex softmax weight make energy worth more to
   the richer individual. The convex part is where most stores are.
4. **Effective b / c of a small transfer**, E[V′(S_recipient)] / E[V′(S_donor)] (1 = no gain; TFT benchmark at
   persistence w = 0.9: above 1.11; bootstrap 90% intervals):

   | Who gives to whom | Donor mean S | Recipient mean S | Effective b / c |
   | --- | --- | --- | --- |
   | a. Independent of state (every rung so far: a reciprocator gives on its turn) | 94.7 | 94.7 | 1.000 |
   | b. Donor caught in the previous step, recipient did not (sharing a fresh catch) | 114.1 | 93.8 | 1.015 (1.010-1.022) |
   | c. Recipient below 50 (giving to a partner in need), donor independent of state | 94.7 | 41.2 | 3.36 (3.31-3.40) |
   | d. Donor in the top tenth, recipient in the bottom tenth (upper bound on targeting) | 152.4 | 46.5 | 1.67 (1.65-1.70) |

## What it means for the rung

- **Rung 9b as planned is predicted to fail.** A reciprocator gives on its turn whatever the stores, so donor and
  recipient stores are drawn from the same distribution and the effective b / c is exactly 1: R = P in fitness as
  well as in energy. Reciprocators could then at best drift against ALLD, which still gains T on every first
  meeting. The screen does not need a run to show this.
- **Sharing a fresh catch is not risk pooling in this ecology** (1.015). A catch of 20 lifts a store from about 94
  to about 114, both in the flat-to-convex middle of V. The risk-pooling idea needs V concave where gifts happen;
  here it is concave only close to the starvation line, which few individuals reach.
- **Giving to a partner in need is worth a lot** (3.36, above the b / c = 3 that every rung so far imposed). The
  benefit comes from the starvation line, not from the catches. Case d (1.67) is lower than c because the richest
  donors sit in the convex part, where their own energy is worth most.
- **So the benefit can come from the ecology, but only if the gift depends on the recipient's state.** That is a
  new ingredient (the donor sees, or the recipient signals, need, as in vampire bats' begging; Carter & Wilkinson
  2013), not part of "conserved transfer".

## Options for the rung (the user decides)

1. **Split rung 9b in two (proposed).**
   - 9b1, gifts on need: a donor's turn produces a gift only when the recipient's store is below a need line
     (candidate 50; the line and what the record holds when no gift is asked for to be set in the screen), with
     b = 1.5 and c = 0.5 kept. One ingredient: when gifts happen.
   - 9b2, conserved transfer: the same with b = c. Any benefit then comes only from the recipient's state, which
     this screen puts at about 3.4 in the no-gift reference.
2. **Run 9b as planned** as a registered negative result (predicted fail, since R = P), then go to option 1. This
   costs a run of several hours to confirm what follows from point 1.
3. **Make sharing a catch worth it** by changing the ecology (a storage cap, spoilage, rarer and larger catches, a
   lower birth bar), each its own registered ingredient, as the risk-pooling note listed. The screen gives no
   candidate yet that makes V concave around the mean store.
4. **Defer conserved transfer**: keep b > c, go to rung 10 (population size follows food), and revisit once births
   come at a threshold instead of from the softmax, whose convex weight works against transfers.

## What the screen does not show

V(S) is estimated without gifts. Need-based gifts would themselves remove low stores and with them part of the
benefit; how much is not estimated. The transfer (0.5 per give, about 1.5 per step at three gives) is treated as
small; V′ changes over about 10 store units near the line, so larger transfers would be worth less per unit.
Partners, memory, strategies and selection between types are not represented: an effective b / c above the TFT
benchmark is necessary for reciprocity to pay, not sufficient. Need is rare (5.8% of stores below 50), so a
need-based rule gives few chances to reciprocate, which the screen also does not model.
