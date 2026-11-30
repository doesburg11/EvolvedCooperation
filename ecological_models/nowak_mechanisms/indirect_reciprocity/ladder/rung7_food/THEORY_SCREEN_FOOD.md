# Rung 7 theory screen: food from the environment (2026-11-30)

**Proposal (not agreed).** Until now all energy comes from the social game (help received minus help given). Rung 7
adds a limited food supply: each generation a fixed total of F = f × N food units is shared among the individuals,
strategy-blind, and added to their energy (E = payoff + food + λ × carried energy, rung 6c). The population size is
still fixed, so the total limit only bites from the "births into free space" rung on.

**Mean field** (`theory.py`, output `theory_output.txt`; rung 6c's closure, λ 0.5; only the mean f enters, the
rung 6d2 birth budget is not represented):

| Food per individual f | Cooperators at μ 0.001 (window) | Cooperators at μ 0.004 (window) | Shuffled late |
| --- | --- | --- | --- |
| 0 (rung 6c/6d2) | 0.991 | 0.936 | 0.011 |
| 0.5 | 0.990 | 0.930 | 0.012 |
| 1 | 0.990 | 0.923 | 0.012 |
| 2 | 0.988 | 0.907 | 0.014 |
| 4 | 0.986 | 0.462 (cliff) | 0.017 |
| 8 | 0.980 | 0.092 (cliff) | 0.022 |

**Reading.** Food that is the same for everyone dilutes selection: weights 1 + s × E move closer together, so the
mutation cliff moves down (μ 0.004 is lost from about f = 4). At the ladder's μ 0.001 the margin barely changes up to
f = 8. Not represented: food also lets more individuals pay for births (fewer barred defectors in rung 6d2's rule),
and random food shares add strategy-blind noise. Neither has a deterministic prediction; the margins have not
predicted simulated pass rates.
