# Results: rebuild of Cohen et al. (2021)

## 2027-01-02: passed, all five checks

Registration e1e6445 ([`PREREG.md`](PREREG.md)). Run 2027-01-01 23:45 to 2027-01-02 00:14, 28 processes, 11.3 CPU-hours; forecast ten minutes, it took 29.
Forecast that the rebuild passes: 90%.

| Check | Bar | Outcome | |
| --- | --- | --- | --- |
| R1 which type wins (Result 3.1) | no setting wrong in 100,000 | 0 wrong with the completed rule; the rule as printed is wrong in 1,230, all in the one case it leaves out | passed |
| R2 copying one's partner less is favoured (Result 3.4) | no setting wrong in 5,000 | 0 wrong; in all 200 followed cases it rose and cooperation fell, on average from 0.43 to 0.07, and below 0.001 in 137 | passed |
| R3 the heat maps (Fig. 4a, 4b, S2) | 95% of cells within 0.25; switch within one grid step in 90% of columns | every cell of the 3 × 546 within 0.22; switch within one step in 25 of 26, 15 of 15 and 26 of 26 columns | passed |
| R4 lasting mixture (Fig. 4c) | 40 of 50 runs | 50 of 50 still mixed after 10,000 generations | passed |
| R5 one generation against the authors' script | below 4 standard errors | largest 2.7 in 24 comparisons | passed |

- **The maps agree closely.** Where both have a switch, the cost at which cooperation gives way differs by less than 0.006. The one column that counts as a miss is T = 0 in Fig. 4a: nobody copies, and at cost 0
  chance alone decides. Our 50 runs ended at 0.36 on average (11 won by cooperators, 23 by defectors, 16 undecided), the value read from the figure is 0.50; below one half there is no switch to compare. It is
  the second largest gap in that map (0.14), after one cell on the boundary (0.22).
- **The paper's values were read from the colours in the authors' figure files**, so they carry a small reading error.

## Two remarks on the paper

- **Result 3.1 leaves out one case.** If defection is copied more easily (T_A < T_B) and vertical transmission is weak (v < v̂), the text gives a lasting mixture for every cost below γ1. If the cost is also above γ2
  (which can be negative there), cooperation takes over completely. The authors' own figure notebook names the case and calls it irrelevant for the figure's settings. Codex derived it independently.
- **Threshold a1 is right as printed** (1 + b − c). One of the authors' notebooks has 1 + b + c, which does not make a rare defector neutral.

## Lattice against the formula

The paper compares its lattice with the formula for an unstructured population at α = 1/8 (the chance that the neighbour copied is the one just played with). In Fig. 4a cooperation lasts on the lattice up to a cost 0.002-0.025
above the formula. With local births (Fig. S2) it is between 0.019 above and 0.025 below; above it at low copying rates and below it at high ones. So the formula is a fair guide, not an exact one.

## What it means for the goal

No level is claimed: this is a replication, the lattice starts with half cooperators, and everybody copies at the same fixed rate. The mechanism works only if individuals go on copying the one they
interact with, and the paper itself finds that this link is selected away where both types live side by side. The next test makes the willingness to copy inherited:
[`evolving_willingness_to_copy`](../evolving_willingness_to_copy/PREREG.md).

## Files

`data/equations.json` (R1, R2, a1), `data/lattice.npz` (final share and length of every run), `data/fig4c.json`, `data/authors_script.json` (R5), `data/authors_maps.json` (read from the figures), `data/verdict.json`.
