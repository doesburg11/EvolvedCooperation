# Rung 16b screen: help as a plain transfer (2026-12-02, not registered)

`probe_transfer.py` (the rung 16a screen probe with catches of 8, background death 0.1; not draw-identical to the
registered model), 4 seeds per arm, 1,500 steps. TR = food moved from the donor's store per help; BC = what the recipient
receives per unit moved (1 = plain transfer; the ladder so far used 3). Raw output: `probe_TR*_BC*.txt`.

| TR | BC | Test: cooperators over steps 1,001-1,500 (4 seeds) | Test population | Shuffled cooperators |
| --- | --- | --- | --- | --- |
| 0.1 | 3 (rung 16a) | 0.999-1.000 | 2,000 | 0.01-0.12 |
| 0.1 | 2.5 | 0.999 | 2,000 | |
| 0.1 | 2 | 0.99-1.00 | about 1,040 | |
| 0.1 | 1.5 | 0.48-0.91 | about 640 | |
| 0.1 | 1.25 | 0.02-0.97 (1 of 4 kept) | about 600 | |
| 0.1 | 1 | 0.02-0.11 | about 600 | 0.01-0.02 |
| 0.5 | 1 | 0.002 | about 600 | 0.001-0.002 |
| 1.0 | 1 | 0.001 | about 600 | 0.001 |

Reading: with a plain transfer (BC = 1) cooperation collapsed in the test arm too, at every transfer size; reputations
did not rescue it. The ecology as built (random catches, a store that halves each step, starvation at 1) does not by
itself make a unit of food worth more to the recipient than to the donor. Cooperation held from about BC 2 and filled
the grid from about 2.5. Shuffled cells were run only at BC 1 and 3. Not run as a registered test: the outcome at
BC = 1 looked predictable.
