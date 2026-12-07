# Rung 12 pilot screen: local food (2026-12-07, unregistered)

`screen.py` runs rung 11b's model (classes, configuration, movement 0.2) with only the food rule replaced, in two
candidate forms, on unregistered seeds 14980-14982, 50,000 steps, three runs per arm. Output:
`screen_output_full.txt`. Exploratory: three runs per arm, no bars.

- **Grass:** every cell regrows 2000 / 900 = 2.22 units per step up to a cap of 20; the individuals on a cell eat
  all of it, split equally. Cells start empty.
- **Packets:** the 100 catches of 20 units per step land on uniformly random cells instead of random individuals
  and stay until eaten; each packet on an occupied cell goes to a random occupant.

| Rule | Arm | E1 | Final cooperation | Final ALLD | N, last 10,000 steps | Eaten per step | Family assortment r |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Grass | Test, random births | 3/3 | 0.84-0.87 | 0.000 | 1,518-1,524 | 1,966 | 0.000 |
| Grass | Shuffled, random births | 0/3 | 0.00-0.02 | 0.93-0.98 | 261-263 | 1,026-1,030 | 0.000 |
| Grass | Test, parent-cell births | 3/3 | 0.84-0.85 | 0.000 | 1,515-1,519 | 1,967 | 0.002 |
| Grass | Shuffled, parent-cell births | 0/3 | 0.05-0.07 | 0.64-0.67 | 284-291 | 1,071-1,090 | 0.09 |
| Packets | Test, random births | 3/3 | 0.83-0.86 | 0.001 | 1,393-1,394 | 2,000 | 0.000 |
| Packets | Shuffled, random births | 0/3 | 0.01-0.02 | 0.96-0.98 | 471 | 2,000 | 0.000 |
| Packets | Test, parent-cell births | 3/3 | 0.83-0.86 | 0.000-0.002 | 1,388-1,397 | 2,000 | 0.021 |
| Packets | Shuffled, parent-cell births | 0/3 | 0.02-0.10 | 0.87-0.96 | 481-484 | 2,000 | 0.23-0.25 |

(No shuffled run met E2. In every test run all 41 share-history entries from step 10,000 had reciprocal ≥ 0.50
and ALLD ≤ 0.25; in every shuffled run none. Retention 0.883-0.886 in all runs, as in rung 11b.)

What it suggests:
- Under both food rules the pilot repeats rung 11b's pattern: both test arms meet E1, both shuffled arms fail E1
  and E2. Partner retention was as in rung 11b (0.883-0.886), unlike rung 11c's 0.970; retention alone does not
  show that mixing or re-meeting is unchanged.
- Grass changes more than where food is: income becomes smooth (every individual eats every step) instead of
  lumpy, and the food supply depends on density (a collapsed population eats about 1,030-1,090 of the 2,000 units,
  because grass stays at the cap on empty cells; N about 262-291 against 480 in rung 11b).
- Packets keep the catches and the inflow: over the last 10,000 steps the units eaten averaged 2,000 per step
  (with a standing stock of about 1,700 units in the test arms and 12,600-13,900 in the shuffled arms), catches stay lumpy (an
  individual is fed in 6.5% of its steps in the test arms), and populations are close to rung 11b's (1,393 against
  1,389; 471-484 against 482-487).
- With packets and parent-cell births the family-identity assortment among partners in the shuffled arm was
  0.23-0.25, about twice rung 11b's 0.109 and about rung 11c's 0.215, and the arm still collapsed in 3/3. The
  pilot does not say why assortment is higher.

Decision (2026-12-07): the first draft pre-registration proposed the packets rule; the user chose grass, as the
ladder plan has it. Rung 12 is registered with the grass rule exactly as piloted here (regrowth 2000 / 900 per
cell, cap 20, cells start empty, equal split).
