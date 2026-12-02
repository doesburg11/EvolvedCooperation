# Rung 18b: benefit from surplus, theory screen (2026-12-02; no runs)

Agreed 2026-12-02 (option 1 after rung 18a): replace the assumed b / c = 3 by a physical benefit on 18a's coexisting
model (p_catch 0.3, β 0.9). Mechanism: help is a 1:1 transfer (b = c), but a predator's store is capped at CAP each
step, so food above CAP spoils; giving from above CAP costs the donor nothing. Step 1: theory screen; step 2 (one
screen) only if step 1 passes. Fail = hard stop for the ladder, then go straight to PPG (option 2).

## Effective benefit-to-cost ratio

With b = c and genes that do not condition on the donor's own store (g and b depend only on the recipient's
reputation), a help act costs the donor c unless the donor is above CAP. Let p = share of help acts made by donors
above CAP. The expected cost is (1 − p) c, so b / c_eff ≈ 1 / (1 − p) (ignoring recipients above CAP, which only lowers it).

- Indirect reciprocity in this ladder needs b / c_eff above about 1.6 (rung 0 threshold at the stack's q, e, o),
  so p > 0.375.
- p ≈ 1 (help only from surplus) makes help free: no dilemma, nothing for reputations to solve.

## Constraint from births

Births need a budget floor(E / κ) ≥ 1 with κ = 4, and starvation is E < θ = 1, so CAP ≥ 4, or no predator can ever
reproduce. With CAP ≥ 4, a donor is above CAP essentially only in a step in which it made a catch (8 units); the
carried part (λ = 0.5 of last step's energy) exceeds 4 only after very recent catches. In 18a's coexisting setting
predators caught 345 prey per step among 2,000 predators, so about 17% of predators are above CAP in a step (with
p_catch 0.1: about 9%).

So p ≈ 0.17-0.25 (allowing generously for carried energy), b / c_eff ≈ 1.2-1.33, below the threshold of about 1.6.
Reaching p = 0.375 would need about 750 catches per step in a full grid of 2,000, roughly twice the coexisting
setting's prey supply, and a further sweep of prey parameters is the tweaking the hard stop rules out.

Making help conditional on the donor's own surplus (help only above CAP) gives p = 1: help is free, so defectors have
no advantage and the shuffled control is expected to keep helping, as in 18a.

## Outcome

**Fails the theory screen (hard stop for the ladder).** In this model the surplus mechanism gives either an effective
b / c of about 1.2-1.3 (below the threshold) or free help (no dilemma). No screen was run. Next, as agreed: option 2,
a fixed-rule sharing screen in the PredPreyGrass repository, which needs its own proposal.
