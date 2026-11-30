# Rung 8 theory screen: starvation (2026-11-30)

**Background.** Up to rung 7 survival is random: each generation half the population survives regardless of energy.
Rung 8 would make survival depend on energy for the first time.

**Design (proposal).** An individual whose energy at reproduction E is below a threshold θ **starves**: it cannot
survive into the next generation. With **θ = κ = 1**, "too poor to survive" is exactly rung 6d2's "too poor to breed"
(budget floor(E) = 0), so starving individuals cannot fund a birth or survive (rung 7's fallback of unfunded births,
drawn from everyone when no budget is left, is kept unchanged). The N / 2 survivors are drawn at random
among the non-starved (counts per strategy, then identities, as in rung 6b but over non-starved individuals only).
If fewer than N / 2 are non-starved, all of them survive and births fill the remaining places (the population size
stays fixed until the free-space rung; the number of births then varies by generation). Decided on the pre-cost
energy, before the survivor and parent draws, so the order of draws stays rung 7's.

**Exploratory probe (not registered, `probe_energy.py`, output `probe_output.txt`):** rung 7's model, N = 500, 4 runs
(seeds 9200-9203), energies at generations 550-1,500 every 50, pooled:

| Strategy | Mean energy (pre-cost) | Share below θ = 0 / 0.5 / 1 / 1.5 |
| --- | --- | --- |
| ALLC | 3.28 | 0.003 / 0.014 / 0.055 / 0.127 |
| DISC | 3.37 | 0.003 / 0.015 / 0.048 / 0.108 |
| ALLD | 2.87 | 0.000 / 0.014 / 0.071 / 0.152 (only 211 values) |

**Reading (a hypothesis).** With food, few individuals are below θ = 1 (about 5% of discriminators, 7% of
defectors), so starvation would remove a small extra share of defectors from the survivors (relative survival
roughly 0.98 of a discriminator's), adding a little selection against them in the cooperative state; far fewer than
half starve, so the shortfall rule should be rare in the test arm. The defector sample is small and the probe says
nothing about the shuffled arm, where energies are lower and the shortfall rule may act. A mean-energy closure cannot
represent who falls below θ, so there is no deterministic prediction.
