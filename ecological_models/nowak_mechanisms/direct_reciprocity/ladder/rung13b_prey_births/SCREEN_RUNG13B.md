# Rung 13b pilot screen: prey that breed (2026-12-07, unregistered)

`screen.py` runs rung 13a's model (rung 11b's classes and configuration, movement 0.2, prey caught by a predator on
the same cell, 20 units per prey) with one thing replaced: how many prey appear. Outputs: `screen_output_smoke.txt`
(3,000 steps, seed 14970, all six variants) and `screen_output_full.txt` (50,000 steps, seeds 14970-14972, the
three variants with immigration). Exploratory: at most three runs per arm, no bars.

**The piloted rule** (a step's food phase):
1. Births: each prey standing bears one offspring with probability ρ (a binomial draw); in addition m immigrant
   prey arrive. Every offspring and immigrant lands on a uniformly random cell, as arrivals do in rung 13a.
2. Capture as in rung 13a: every prey on a cell with a predator is caught by a random predator on that cell.
3. Crowding: a cell without a predator keeps at most one prey; the excess is lost.

The run starts with 100 prey on distinct random cells. Prey do not move, eat or starve. Variants: ρ = 0.1, 0.3,
1.0, each with m = 0 and m = 5.

**Calculation before the pilot (rough).** In rung 13a a standing prey was caught at a rate of about 0.17 × d per
step (d = predators per cell: 85 prey standing at d = 1.55, 630 at d = 0.52), and an arrival survives its landing
with probability about e^(−d). Prey can hold their numbers only where ρ × e^(−d) × (room) ≥ 0.17 × d. At the start
d = 2.2: a prey is caught at about 0.37 per step and an offspring survives its landing in about 11% of cases, so
prey fall by a quarter or more per step for the roughly 25 steps that the 2,000 starting predators live on their
stores. Expected: without immigration the prey are eaten out at the start; with it, predators settle at the
density where prey births balance captures, lower than rung 13a's, and prey standing is lower under the more
frugal (cooperating) predators.

**Short runs (3,000 steps, one seed).** With m = 0 the prey were gone within 5 to 22 steps and the predators
within 82 to 102 steps, in all 12 runs (three values of ρ, four arms). With m = 5 all 12 runs persisted.

**Full pilot (50,000 steps, three seeds, m = 5):**

| ρ | Arm | E1 | E2 | Final cooperation | Final ALLD | N, last 10,000 steps | Prey standing | Prey caught per step | Family assortment r | Turnovers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.1 | Test, random births | 3/3 | 3/3 | 0.80-0.84 | 0.000-0.012 | 244-246 | 346-350 | 24.6-24.7 | 0.00 | 466-469 |
| 0.1 | Shuffled, random births | 0/3 | 0/3 | 0.00-0.09 | 0.90-0.99 | 88-90 | 669-673 | 18.5-18.9 | −0.02 to −0.01 | 1,109-1,117 |
| 0.1 | Test, parent-cell births | **2/3** | 3/3 | 0.88-0.89 | 0.000-0.010 | 263-265 | 332-337 | 24.3-24.5 | 0.11-0.12 | 393-395 |
| 0.1 | Shuffled, parent-cell births | 0/3 | 0/3 | **0.50-0.57** | 0.04-0.08 | 169-180 | 502-523 | 24.3-24.7 | 0.28-0.29 | 628-650 |
| 0.3 | Test, random births | 3/3 | 3/3 | 0.81-0.87 | 0.000-0.003 | 586-589 | 179-182 | 47.6-48.0 | 0.00 | 350-351 |
| 0.3 | Shuffled, random births | 0/3 | 0/3 | 0.01-0.02 | 0.95-0.98 | 343 | 422-423 | 71.9-72.1 | 0.00 | 1,061-1,064 |
| 0.3 | Test, parent-cell births | 3/3 | 3/3 | 0.83-0.89 | 0.002-0.005 | 593 | 177-178 | 47.2-47.3 | 0.045-0.047 | 338-339 |
| 0.3 | Shuffled, parent-cell births | 0/3 | 0/3 | 0.04-0.06 | 0.85-0.91 | 350-352 | 431-435 | 71.9-72.1 | 0.165-0.169 | 983-996 |
| 1.0 | Test, random births | 3/3 | 3/3 | 0.83-0.86 | 0.001-0.003 | 1,131-1,132 | 86 | 82.8-83.4 | 0.00 | 307-309 |
| 1.0 | Shuffled, random births | 0/3 | 0/3 | 0.01-0.02 | 0.96-0.97 | 834-835 | 220 | 174.4-174.6 | 0.00 | 1,040-1,042 |
| 1.0 | Test, parent-cell births | 3/3 | 3/3 | 0.86-0.87 | 0.000-0.001 | 1,131-1,132 | 86 | 82.9-83.1 | 0.023 | 311-313 |
| 1.0 | Shuffled, parent-cell births | 0/3 | 0/3 | 0.01 | 0.96-0.98 | 842-844 | 224 | 176.4 | 0.082-0.085 | 1,056-1,057 |

(N, prey standing and prey caught: means over the last 10,000 steps. No predator population went extinct. In 32
of the 36 runs the prey stood at zero at some step within the first 31 steps and returned through immigration.
Retention 0.879-0.886.)

What it suggests:
- **Breeding alone was not viable in the runs tried** (one seed, three values of ρ, a start of 100 prey and 2,000
  predators): the starting predators ate the prey out before their own numbers had fallen. A trickle of
  immigrants (5 per step, against 100 per step in rung 13a) carried the prey through the start in every run
  tried; after that births were the main source of prey at every ρ (about 33-224 born per step against 5
  immigrants).
- **Predator food now follows prey numbers.** Predator numbers depend on ρ (about 245, 590 and 1,130 in the test
  arms). The cooperating populations keep the prey lower than the collapsed controls (for example 180 against 425
  standing at ρ = 0.3) and, at ρ = 0.3 and 1.0, catch fewer prey per step (48 against 72; 83 against 175). One
  possible reading, not tested here, is that the larger population holds its prey below the level that would give
  the highest catch. The gap in
  population size between the arms is smaller than in rung 13a (590 against 345 at ρ = 0.3; 1,395 against 471
  there).
- **At ρ = 0.3 and ρ = 1.0 the pilot repeats rung 13a's pattern** in 3/3 runs of every arm, with all 41
  share-history entries from step 10,000 in the test arms and none in the shuffled arms.
- **At ρ = 0.1 the pattern frays with parent-cell births.** Populations are small (about 90-265; 170-265 with parent-cell births). One of three
  test runs missed E1 because the reciprocal share was 0.40 at the end (cooperation 0.89, so mostly unconditional
  cooperators; 34-38 of 41 entries in these runs). The shuffled runs failed E1 and E2 but only just: cooperation
  0.50-0.57 against the bar of 0.60, reciprocal share 0.88-0.92, family assortment 0.28-0.29, and 39-40 of 41
  entries had reciprocal ≥ 0.50 and ALLD ≤ 0.25. As in side rung 11c, with parent-cell births in a sparse
  population the shuffled control keeps much of its cooperation. Three runs per arm; the pilot does not say why.
