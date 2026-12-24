# Camp fire gate: can camps that refuse freeloaders keep the camp fire's helping?

The camp fire world ([`../camp_fire_screen`](../camp_fire_screen)), in which a predator pays energy for fuel and everybody
resting in its camp loses less energy, with one new ingredient: a camp **refuses or expels** predators seen to bring too
little fuel, by an evolving strictness. Design: PredPreyGrass `research_notes/gain_with_reputation_design/README.md`.

**Status: STOP, closed 2026-12-24** ([RESULTS.md](RESULTS.md); registration [PREREG.md](PREREG.md), approved by the user).
One short evolving trial, hard stop after it. The go rule was not met: at cost 2.9 the gate kept mean fuel at 0.23 (0.25
needed), at 3.5 helping was lost. Within the crowding variant the gate worked and its information mattered (shuffled gate and
matched random refusal lost helping like no gate), but crowding alone took most of the camp fire's helping, and the gate kept
helping only up to the same cost (2.3) as the camp fire without either.

Files: `world.py` (the gate world; with the gate off and no crowding it is the camp fire exactly), `trial.py` (the trial and
its go rule), `tests/`.
