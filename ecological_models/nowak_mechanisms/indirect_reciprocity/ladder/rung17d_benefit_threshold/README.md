# Rung 17d: how much must help be worth?

**Status: FINISHED 2026-12-23. Both registered claims SUPPORTED.** Approved by the user (2026-12-23, "run the full
design"); it reopened the closed indirect-reciprocity ladder for this one test. Details in [`RESULTS.md`](RESULTS.md).

**Result (100 runs per setting, no run died out):** from no helping at all, helping became established within 600,000
states in 39 of 100 runs at b / c = 2.5 and 5 of 100 at 2 (shuffled reputations: 0 of 100 at both); C1 supported.
Established helping, with the benefit cut from 3, lasted 200,000 states in 99 of 100 runs at 3, 87 at 2.5, 37 at 2 and
0 at 1.5 and 1.25; C2 supported. A dilemma was present at every value. The value modelled for predator-prey-grass
(about 1.2-1.33) lies below 1.5 and 2 and around 1.25 (only 1.25 tested inside that range, and only for lasting): consistent with a too-small benefit being enough to
explain why reputation did not work there, but not showing it (the worlds differ in much more).

**Question.** In the grid model where helping by reputation reached level 1 (help worth 3 times its cost, assumed), how
far can the benefit fall before helping (1) no longer arises from none and (2) no longer lasts once established? The
predator-prey-grass sharing screen modelled about 1.2-1.33 (rung 18b). The answer would explain, or fail to explain,
why reputation did not work there.

**Pilot (disclosed, 10 runs per setting, not a result):** from no helping at all, helping became established within
160,000 states in 6 of 10 runs at b / c = 3 and in 0 of 10 at 2.5, 2, 1.5 and 1.25. Established helping held over
100,000 states in 10 of 10 runs at 3, 3 of 10 at 2 and none at 1.5 or 1.25. A world of helpers held 320 individuals at
3, 230 at 2, 112 at 1.5 and 98 at 1.25, against 97 for a world of defectors.

**Design in short:** Part 1, rung 17c's run from no helping at b / c = 2.5 and 2 (100 runs per arm, 600,000 states);
Part 2, rung 17c's established end states continued at 3, 2.5, 2, 1.5 and 1.25 (100 runs each, 200,000 states); Part B,
the dilemma at each value. Claims to register: at 2, helping does not become established from none (C1); after a cut from 3 to 1.5 or 1.25,
established helping does not last (C2). Both are about the tested values only. Details in
[`PREREGISTRATION.md`](PREREGISTRATION.md).

**Files:**
- `PREREGISTRATION.md`: the registration. `RESULTS.md`: results.
- `threshold.py`, `run_threshold.py`, `run_all.sh`, `tests/`: the code.
- `pilot_threshold.py`, `pilot2_threshold.py`, `pilot3_same_seeds_b3.py`: the disclosed pilots; output in `data/`.
