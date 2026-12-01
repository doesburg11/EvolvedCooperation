# Side check after rung 13: spread from rare (screen only, 2026-12-01)

**Status: screen only, not a registered test.** Agreed with the user 2026-12-01 as a side check on the agreed route to
PPG (it does not block the main line). After the screen the user chose (2026-12-01) not to run a registered 100 + 100
test, because the outcome looked predictable, and to go on to rung 14.

**Setting.** Rung 13's setting (option A: eat first, help paid from the store, inability looks like refusal; local
encounters and observation; located food capped at 4) in the simplified probe of rung 13's screen (not draw-identical
to the registered model), started with ND discriminators and 2,000 − ND defectors (no ALLC), placed at random. 4 seeds
per cell, test and shuffled arms, 1,500 generations. Code `probe_rare.py`, output `probe_output.txt`.

| Starting DISC (of 2,000) | Test arm: runs with cooperators ≥ 0.8 over generations 1,001-1,500 | Shuffled arm |
| --- | --- | --- |
| 20 (1%) | 0/4 | 0/4 |
| 100 (5%) | 0/4 | 0/4 |
| 400 (20%) | 0/4 | 0/4 |
| 1,000 (50%) | 3/4 (cooperators ≥ 0.995, population about 880) | 0/4 |

No run went extinct; non-cooperative runs settled at about 380-400 individuals.

**Reading (hedged).** At random placement, discriminators did not spread from 1%, 5% or 20% in any run; from 50% they
took over in 3 of 4 runs. This is consistent with the bistability known from indirect-reciprocity theory, with a
threshold somewhere between 20% and 50% in this setting; births next to the parent did not let rare discriminators
establish themselves here. With 4 seeds per cell and a simplified probe this is a screen, not a test. Not tested:
clustered starts (a local nucleus of discriminators), other settings.

**Consequence for the route.** A learning population (rung 17 on the agreed route) starts without discriminators, so
it would have to cross this threshold some other way; that is a design problem for that rung.
