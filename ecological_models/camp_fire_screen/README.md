# Camp fire screen: can fuel for a shared fire be costly help that lasts?

A predator pays energy for fuel; everybody resting in its camp then loses less energy. Predators hunt living prey over a wide range around the
camp. Fuel and following warm camps are inherited and evolve. The model is described in [world.py](world.py).

**Status: NOT PASSED, closed 2026-12-22 (confirmed by the owner)** ([PREREG.md](PREREG.md), [RESULTS.md](RESULTS.md)). Helping arose, stayed and was lost in both controls at fuel costs over a factor 1.36; 1.5 was needed.
Predators that follow warm camps went with the narrow range.

**Follow-up (2026-12-31):** the framework's full level test at one cost inside the band (1.90) passed: level 1 with a dilemma, against never-helpers and
half-helpers ([`../camp_fire_level_test/`](../camp_fire_level_test/RESULTS.md)).

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 first, then level 1, with a dilemma, for a benefit that comes from saving energy.
- **Origin:** candidate A of `PredPreyGrass/research_notes/kin_help_that_saves_energy`. Approved by the user on 2026-12-22 as **one screen with a
  hard stop**; the user accepted a fixed rule for warmth per unit of fuel as "produced by the ecology".

## Before registration: short evolving trials (entry check 6)

**Trial 1** (2026-12-22, `data/pilot1.json`; two seeds, 200,000 steps): **helping wore down.** Fuel ended at 0.02 to 0.10, whether it started at 0
or 1. Predators that follow warmth gathered in camps of about 130 to 240, where relatedness was 0.03 to 0.07.

**One repair, before trial 2.** The approved design assumed about six camp-mates, but the world let one fire warm any number. Now a camp has
14 places (twice the seven helpers that a full fire needs). Nothing else changed in the world. There is no further repair.

**Rule, written before trial 2 ran.** Costs k = 1.1, 1.5, 2 and 3 times the warmth a helper gives itself; mean fuel over the second half, averaged over both
starts and both seeds:
- **Go on** to a registered screen if, at two neighbouring costs at least a factor 1.3 apart, fuel is at least 0.25 and at least 0.15 above **both** controls.
- **Stop** otherwise: the screen is not registered, and the line ends here.

**Trial 2** (2026-12-22, `data/pilot2.json`): **go on.** Mean fuel, over both starts and both seeds:

| Cost | Own camp | Random fire | Random birth |
|---|---|---|---|
| 1.1 | 0.56 | 0.29 | 0.48 |
| 1.5 | 0.51 | 0.09 | 0.25 |
| 2 | 0.46 | 0.05 | 0.05 |
| 3 | 0.06 | 0.02 | 0.02 |

The rule was met at 1.5 and 2. The registered screen: [PREREG.md](PREREG.md).
