# Rung 13d pilot screen: prey that eat grass and starve (2026-12-08, unregistered)

`screen.py` runs rung 13c's rule (rung 11b's classes and configuration, predator movement 0.2, prey caught by a
predator on the same cell, 20 units per prey, prey births at rate 0.3, 5 immigrant prey per step, prey movement
0.2) with one rule replaced: the crowding limit (at most one prey on a predator-free cell) is gone, and prey are
limited by food instead. Outputs: `screen_output_smoke.txt` (3,000 steps, seed 14990) and
`screen_output_full.txt` (50,000 steps, seeds 14990-14992). Exploratory: three runs per arm, no bars.

**The piloted rule.** Every cell holds grass (rung 12's values: 0 at the start, regrowth g = 2000 / 900 units per
step, cap 20). Every prey carries an energy store between 0 and 20. Prey are individuals, kept in order of
appearance. A step's food phase:
0. Movement: as rung 13c (each prey moves with probability 0.2 one cell in a random direction).
1. Births and immigrants: each prey bears an offspring with probability 0.3; the parent's store is halved and
   the offspring gets the other half, on a uniformly random cell. Then 5 immigrants arrive with a full store
   (20) on uniformly random cells.
2. Capture: as rung 13a (every prey on a cell with a predator is caught; 20 units to a random predator on the
   cell, whatever the prey's store).
3. Grazing: every cell regrows g up to the cap; on a cell with prey its grass is split equally among them, and
   each eats its share up to the room in its store; what is not eaten stays on the cell.
4. Need and starvation: every prey pays its need; a prey whose store is then below −10⁻⁹ dies (a store from
   −10⁻⁹ up to 0 is set to 0).

Start: 100 prey with full stores on distinct cells. Predators do not eat grass. The pilot ran with rung 10's
bounds lifted (10⁹ and 10⁷) and with only the count balance of prey checked (appeared = caught + starved +
standing); the registered rung would add the grass and store balances. Variants: a need of 1, 2 and 4 times g per
step (one cell's regrowth feeds one, a half and a quarter prey; the grass alone can then maintain at most 900,
450 and 225 prey, a little more with the stores the immigrants bring; this is a maintenance budget, not a
ceiling).

**Expectation (rough; written down with these notes, after the smoke run, so not a prior prediction).** Halving the store at a birth makes breeding cost the parent, so prey
that breed faster than they eat thin out and starve; a higher need should mean fewer prey and fewer predators.
At a need of g the grass can maintain about as many prey as rung 13c's crowding limit allowed (900), so numbers of the same
order as rung 13c were expected; no expectation on the endpoints.

**Full pilot (50,000 steps, three seeds; rung 13c's registered means in the first rows for comparison, other
seeds):**

| Need | Arm | E1 | E2 | Final cooperation | Final ALLD | Final ALLC | Final reciprocal share | N, last 10,000 steps | Prey standing | Prey caught per step | Prey starved per step (13c: lost to crowding) | Family assortment r | Turnovers | Entries of 41 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rung 13c | Test, random births | 100/100 | 100/100 | 0.845 | 0.002 | 0.067 | 0.931 | 430 | 145 | 37.3 | 11.4 | 0.00 | 377 | 41 |
| rung 13c | Shuffled, random births | 0/100 | 0/100 | 0.015 | 0.966 | 0.004 | 0.030 | 234 | 321 | 48.9 | 52.6 | 0.00 | 1,018 | 0 |
| rung 13c | Test, parent-cell births | 100/100 | 100/100 | 0.855 | 0.002 | 0.149 | 0.849 | 437 | 143 | 36.9 | 11.1 | 0.063 | 363 | 41 |
| rung 13c | Shuffled, parent-cell births | 0/100 | 0/100 | 0.100 | 0.760 | 0.006 | 0.234 | 247 | 319 | 48.7 | 51.9 | 0.223 | 943 | 0 |
| 1 g | Test, random births | 3/3 | 3/3 | 0.83-0.84 | 0.004 | 0.02-0.07 | 0.93-0.97 | 553-556 | 144-145 | 45.2-45.5 | 3.1 | 0.00 | 367-369 | 41 |
| 1 g | Shuffled, random births | 0/3 | 0/3 | 0.01-0.02 | 0.93-0.97 | 0.00-0.01 | 0.03-0.06 | 399-400 | 346 | 83.8 | 24.9-25.0 | 0.00 | 1,073-1,075 | 0 |
| 1 g | Test, parent-cell births | 3/3 | 3/3 | 0.84-0.87 | 0.002 | 0.09-0.11 | 0.89-0.91 | 556-557 | 142-144 | 44.7-45.2 | 3.0-3.1 | 0.055-0.057 | 363-365 | 41 |
| 1 g | Shuffled, parent-cell births | 0/3 | 0/3 | 0.02-0.03 | 0.93-0.97 | 0.01-0.02 | 0.02-0.06 | 404-405 | 353-354 | 84.0-84.1 | 27.0-27.1 | 0.166-0.170 | 1,060-1,064 | 0 |
| 2 g | Test, random births | 3/3 | 3/3 | 0.84-0.86 | 0.000-0.003 | 0.03-0.14 | 0.86-0.97 | 321-322 | 149-150 | 30.0 | 19.6-19.8 | 0.00 | 413-418 | 41 |
| 2 g | Shuffled, random births | 0/3 | 0/3 | 0.00-0.05 | 0.91-0.95 | 0.00-0.04 | 0.01-0.06 | 82-84 | 296-297 | 17.1-17.5 | 76.3-77.2 | −0.01 | 1,002-1,004 | 0 |
| 2 g | Test, parent-cell births | 3/3 | 3/3 | 0.85-0.88 | 0.000-0.003 | 0.01-0.27 | 0.73-0.99 | 335-336 | 145 | 29.6-29.7 | 18.9-19.0 | 0.084-0.087 | 387-388 | 39-41 |
| 2 g | Shuffled, parent-cell births | 0/3 | 0/3 | **0.48-0.51** | **0.10-0.23** | 0.00-0.03 | **0.76-0.87** | 186-195 | 234-238 | 27.4-28.1 | 46.9-49.1 | 0.277-0.281 | 701-711 | **36-39** |
| 4 g | all four arms | predators died out in 12 of 12 runs, at step 124-191 | | | | | | | | | | | | |

(N, prey standing, prey caught and prey starved: means over the last 10,000 steps. "Entries of 41": the
share-history entries from step 10,000 with reciprocal ≥ 0.50 and ALLD ≤ 0.25. At 1 g and 2 g no predator
population died out; in all 24 of these runs the prey stood at zero at some step within the first 24 steps and
returned through immigration. Lowest N of a run 117-181 at 1 g and 47-138 at 2 g. Retention 0.880-0.886.)

Other figures at 1 g and 2 g (last 10,000 steps):

| Need | Arm | Grass standing (of at most 18,000) | Grass eaten per step (of at most 2,000 regrown) | Mean prey store | Mean store of prey caught | Grazing prey that share their cell with another | Highest prey standing in a run (step) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 g | Test (both birth rules) | 14,300-14,400 | 630-640 | 12.1-12.2 | 9.1-9.2 | 0.28 | 866-1,175 (84-91) |
| 1 g | Shuffled (both) | 9,600-9,700 | 1,265-1,280 | 8.7-8.9 | 6.5-6.7 | 0.46-0.47 | 889-1,023 (84-88) |
| 2 g | Test (both) | 12,900-13,100 | 835-860 | 10.3 | 7.8-7.9 | 0.21-0.22 | 323-422 (88-89) |
| 2 g | Shuffled, random | 7,700 | 1,540-1,550 | 8.2 | 6.2 | 0.33 | 379-392 (87; 7,373; 39,500) |
| 2 g | Shuffled, parent-cell | 9,800-10,000 | 1,265-1,290 | 9.0 | 6.8 | 0.29 | 364-416 (82-90) |

What it suggests (three runs per arm, these seeds):
- **At a need of 1 g the pilot repeats rung 13c's pattern in 3/3 runs of every arm**, with wide margins (the
  shuffled arms end at 0.01-0.03 cooperation and 0.93-0.97 ALLD under both birth rules). Predators are more
  numerous than in rung 13c's runs (about 555 against 430-437 in the test arms, 400-405 against 234-247 in the
  shuffled arms; other seeds), with about the same prey standing in the test arms (145).
- **At 1 g starvation is rare where predators are many.** In the test arms about 3 prey starve per step against
  45 caught; in the shuffled arms about 25-27 against 84. Grass limits the prey mainly where predation is light.
  The prey reach their highest number of a run, about 900-1,200, at step 84-91, after the starting predators
  have crashed.
- **At 2 g the control with parent-cell births nearly stops failing.** The shuffled arm with parent-cell births
  ended at 0.48-0.51 cooperation (the endpoint asks 0.60), a reciprocal share of 0.76-0.87 and ALLD of
  0.10-0.23, and 36-39 of its 41 entries from step 10,000 had reciprocal ≥ 0.50 and ALLD ≤ 0.25. It missed E1
  and E2 on cooperation alone. Family assortment there was 0.28. With random births the shuffled arm collapsed
  as before (ALLD 0.91-0.95) at only 82-84 predators. Populations are small at 2 g (about 320-335 in the test
  arms, 186-195 and 82-84 in the shuffled arms). As in side rung 11c, the pilot does not say whether relatives,
  clusters, small numbers or a weaker shuffle are behind it.
- **At 4 g the predators died out** within 200 steps in all 12 runs, from this start. Whether the prey could
  keep themselves at 4 g without predators was not run.

("Grazing prey that share their cell": of the prey left after capture in a step, the share on a cell with at
least one other such prey. The first version of the script divided by the prey left after starvation; it was
corrected after a Codex review and the pilot re-run, with otherwise identical output.)

Not measured: what the store split at a birth adds (no variant without it), and what happens between 1 g and
2 g.
