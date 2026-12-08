# Rung 13c pilot screen: prey that move (2026-12-08, unregistered)

`screen.py` runs rung 13b's rule (rung 11b's classes and configuration, predator movement 0.2, prey caught by a
predator on the same cell, 20 units per prey, prey births at rate 0.3, 5 immigrant prey per step, at most one
prey on a predator-free cell) with one thing added: prey move. It uses the pilot mixin of rung 13b's `screen.py`,
which the registered rung 13b model reproduces. Outputs: `screen_output_smoke.txt` (3,000 steps, seed 14980) and
`screen_output_full.txt` (50,000 steps, seeds 14980-14982). Exploratory: three runs per arm, no bars.

**The piloted rule** (a step's food phase):
0. Movement (new): each prey standing moves with probability μ one cell in one of the four directions, chosen at
   random (the predators' movement rule, on the torus).
1. Births and immigrants, 2. capture, 3. crowding: as rung 13b.

A prey that moves onto a cell with a predator is caught in the same step, and a prey that moves off a cell onto
which a predator has just stepped is not caught there. Prey that meet on a predator-free cell fall under the
crowding limit (one stays). The pilot ran with rung 10's bounds lifted (10⁹ and 10⁷), not the registered rung's
bounds, and without a per-mover distance check. Prey do not flee, eat or starve. Variants: μ = 0.2 (the predators'
rate), 0.5 and 1.0.

**Expectation before the pilot (rough).** A standing prey is safe until a predator steps onto its cell. A prey
that moves steps onto a random neighbouring cell and is caught there if a predator stands on it, so movement adds
a second way of being found and some loss to crowding; it also lets a prey step away from a predator that has
just arrived, so the net effect is not obvious. Expected (a guess): fewer prey standing and with them fewer
predators than in rung 13b, more so at higher μ; no expectation on the endpoints.

**Full pilot (50,000 steps, three seeds; rung 13b's registered means in the first rows for comparison, other
seeds):**

| μ | Arm | E1 | E2 | Final cooperation | Final ALLD | Final ALLC | Final reciprocal share | N, last 10,000 steps | Prey standing | Prey caught per step | Family assortment r | Turnovers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 (rung 13b) | Test, random births | 100/100 | 100/100 | 0.845 | 0.002 | 0.060 | 0.938 | 587 | 180 | 47.7 | 0.00 | 351 |
| 0 (rung 13b) | Shuffled, random births | 0/100 | 0/100 | 0.015 | 0.964 | 0.004 | 0.033 | 343 | 422 | 71.9 | 0.00 | 1,062 |
| 0 (rung 13b) | Test, parent-cell births | 100/100 | 100/100 | 0.853 | 0.001 | 0.123 | 0.876 | 594 | 178 | 47.4 | 0.046 | 338 |
| 0 (rung 13b) | Shuffled, parent-cell births | 0/100 | 0/100 | 0.049 | 0.881 | 0.006 | 0.113 | 352 | 432 | 72.0 | 0.167 | 989 |
| 0.2 | Test, random births | 3/3 | 3/3 | 0.84-0.88 | 0.000-0.002 | 0.04-0.09 | 0.91-0.96 | 429-431 | 145-146 | 37.2-37.3 | 0.00 | 377-380 |
| 0.2 | Shuffled, random births | 0/3 | 0/3 | 0.00-0.03 | 0.97-0.99 | 0.00-0.01 | 0.01-0.03 | 233-234 | 321-322 | 48.8-48.9 | 0.00 | 1,017-1,022 |
| 0.2 | Test, parent-cell births | 3/3 | 3/3 | 0.84-0.89 | 0.002-0.007 | 0.08-0.26 | 0.74-0.92 | 435-438 | 144-145 | 37.1-37.2 | 0.062-0.064 | 362-366 |
| 0.2 | Shuffled, parent-cell births | 0/3 | 0/3 | 0.05-0.15 | 0.69-0.86 | 0.00-0.02 | 0.13-0.30 | 247-254 | 313-319 | 48.7-48.8 | 0.222-0.223 | 934-943 |
| 0.5 | Test, random births | 3/3 | 3/3 | 0.84-0.88 | 0.000-0.003 | 0.02-0.12 | 0.88-0.98 | 327-331 | 116-117 | 30.5 | 0.00 | 406-409 |
| 0.5 | Shuffled, random births | 0/3 | 0/3 | 0.00-0.03 | 0.94-0.98 | 0.00-0.02 | 0.02-0.05 | 185-186 | 244 | 38.7-38.9 | −0.01 to 0.00 | 993-996 |
| 0.5 | Test, parent-cell births | 3/3 | 3/3 | 0.85-0.86 | 0.003 | 0.14-0.29 | 0.71-0.86 | 337-338 | 114 | 29.9-30.2 | 0.084-0.088 | 391-392 |
| 0.5 | Shuffled, parent-cell births | 0/3 | 0/3 | 0.06-0.25 | **0.49-0.86** | 0.00-0.01 | **0.13-0.52** | 201-212 | 225-236 | 38.5-38.6 | 0.263-0.268 | 900-909 |
| 1.0 | Test, random births | 3/3 | 3/3 | 0.83-0.87 | 0.000-0.004 | 0.03-0.08 | 0.92-0.98 | 270-271 | 90 | 26.3 | 0.00 | 435-437 |
| 1.0 | Shuffled, random births | 0/3 | 0/3 | 0.02-0.03 | 0.93-0.97 | 0.00-0.01 | 0.02-0.07 | 179 | 181-182 | 37.3-37.4 | −0.01 to 0.00 | 985-987 |
| 1.0 | Test, parent-cell births | 3/3 | 3/3 | 0.85-0.90 | 0.000-0.004 | **0.19-0.37** | **0.63-0.81** | 274-276 | 86-87 | 25.5-25.9 | 0.112-0.113 | 418-420 |
| 1.0 | Shuffled, parent-cell births | 0/3 | 0/3 | 0.12-0.20 | 0.67-0.75 | 0.00-0.01 | 0.25-0.33 | 194-198 | 168-171 | 36.2-36.6 | 0.288-0.293 | 911-929 |

(N, prey standing and prey caught: means over the last 10,000 steps. No predator population went extinct. In all
36 runs the prey stood at zero at some step within the first 22 steps and returned through immigration. Lowest N
of a run 84-159. Retention 0.882-0.886. Share-history entries from step 10,000 with reciprocal ≥ 0.50 and ALLD ≤
0.25: 41 of 41 in every test run except two parent-cell runs at μ = 1.0 (40 of 41), and 0 of 41 in every shuffled
run.)

What it suggests (three runs per arm, these seeds):
- **Moving prey went with fewer prey and fewer predators** (which of capture after a move, escape and crowding
  accounts for it is not measured). Against rung 13b's registered means (other seeds),
  prey standing in the test arms was about 145 at μ = 0.2, 115 at 0.5 and 90 at 1.0 (180 without movement), and
  predators about 430-435, 330-340 and 270-275 (590). The collapsed controls again held fewer predators, more
  prey and a larger catch than the test arms at every μ.
- **At every μ the pilot repeats rung 13b's pattern** in 3/3 runs of every arm.
- **The margins narrow as μ rises, with parent-cell births.** In the parent-cell test arm the final share of
  unconditional cooperators reached 0.26 (μ = 0.2), 0.29 (0.5) and 0.37 (1.0), and the reciprocal share fell to
  0.74, 0.71 and 0.63 (bar 0.50). In the parent-cell shuffled arm final cooperation reached 0.15, 0.25 and 0.20
  (bar 0.60, so far from E2), and one run at μ = 0.5 ended with a reciprocal share of 0.52 and ALLD 0.49; family
  assortment rose from 0.22 to 0.27 and 0.29 (0.167 in rung 13b). Populations are smaller at higher μ, as at
  ρ = 0.1 in rung 13b's pilot, where the pattern frayed with parent-cell births; the pilot does not say whether
  size, sparseness or something else is behind it.
