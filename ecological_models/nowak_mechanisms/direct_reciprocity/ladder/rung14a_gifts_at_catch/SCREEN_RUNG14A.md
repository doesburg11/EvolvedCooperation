# Rung 14a pilot screen: gifts only at a catch (stated 2026-12-08, before the run; unregistered)

**Why this rung.** The ladder was closed on 2026-12-08 and the goal row (the PredPreyGrass implementation) was then
tried as one port into an existing PredPreyGrass world; it stopped at its encounter screen (`README.md`, "Closing
decision", addendum). That port changed many things at once. At the user's request (2026-12-08) the ladder goes on
from rung 13d **one ingredient at a time** until its own model is a PredPreyGrass world: gifts only at a catch
(this rung), then predators that search, prey that flee, and one individual per cell with an energy cap. Each is
drafted with a pilot, agreed, and registered like rungs 13a to 13d; at most two attempts per rung.

**The one change.** In rungs 3 to 13d every pair near each other exchanges 6 donor turns every step, whether or not
anyone has eaten. Here a donor turn takes place only if the donor **caught a prey in the latest food phase** (the
food phase of the previous step; within a step the pair games come before the food). When the gate is closed the
turn has no act: no decision, no random draw, no record written, no payoff. Pairs are formed and kept as before. So
a predator shares part of a catch it has just made, with the partner it is paired with, and a record of a partner
changes only when that partner has caught something. The gift still creates energy (benefit three times the cost):
this rung does not touch rung 9b.

**What the pilot chooses: the size of a gift.** With the gate, donor turns fall from about 2.5 per predator per step
to roughly a tenth of that, so the same gift moves much less energy per step than in rung 13d. Three sizes are
piloted, all with benefit = 3 × cost, and with the strategies' decision rules unchanged (WSLS compares
benefit × partner's act − cost × own act with benefit − cost, which does not depend on the scale):

| Variant | Cost of a give | Worth to the recipient | Most a catch of 20 can cost its catcher (3 turns) |
| --- | --- | --- | --- |
| ×1 | 0.5 | 1.5 | 1.5 |
| ×2 | 1.0 | 3.0 | 3.0 |
| ×4 | 2.0 | 6.0 | 6.0 |

Everything else is rung 13d's registered model: its four arms (memory intact or shuffled × newborns on a random
cell or on the parent's cell), 50,000 steps, endpoints E1 (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25 at
history entry 50,000) and E2 (cooperation ≥ 0.60). Cooperation is the share of the donor acts that take place
which give. Seeds 16990 to 16992 (outside every registered range), 3 variants × 4 arms × 3 seeds = 36 runs.

**Check before the run:** with the gate off and scale 1 the pilot's loop reproduces rung 13d's registered model
exactly over 300 steps in all four arms.

**Rule written before the run.** The pilot points to a registered rung 14a only if at least one size gives E1 in
3 of 3 runs in both test arms and neither E1 nor E2 in any run of both shuffled arms. If several do, the smallest
is registered. If none does, rung 14a is recorded as not viable with these sizes, no further size or gate is
piloted without the user, and the ladder's closing stands.

**What three runs per cell can show:** direction, not rates.
