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

## Result (2026-12-08): STOP, no size held the pattern

Run at `274a802` (8 minutes on 16 processes; all 36 runs reached step 50,000). Output: `screen_output.txt`,
`screen_output.jsonl`.

| Size | Random births, test | Random births, shuffled | Parent cell, test | Parent cell, shuffled |
| --- | --- | --- | --- | --- |
| ×1 (0.5 / 1.5) | E1 0/3; coop 0.06-0.16; ALLD 0.83-0.85 | 0/3; coop 0.07-0.14; ALLD 0.84-0.90 | **E1 1/3**; coop 0.32-0.60; ALLD 0.23-0.48 | 0/3; coop 0.11-0.26; ALLD 0.68-0.83 |
| ×2 (1 / 3) | 0/3; coop 0.00-0.07; ALLD 0.93-0.96 | 0/3; coop 0.02-0.13; ALLD 0.87-0.94 | 0/3; coop 0.07-0.54; ALLD 0.20-0.87 | 0/3; coop 0.06-0.14; ALLD 0.83-0.96 |
| ×4 (2 / 6) | 0/3; coop 0.00-0.04; ALLD 0.95-0.98 | 0/3; coop 0.02-0.06; ALLD 0.95-0.96 | 0/3; coop 0.00-0.02; ALLD 0.95-0.98 | 0/3; coop 0.02-0.05; ALLD 0.95-0.96 |

Final values at history entry 50,000, ranges over the three seeds. E2 counts equal E1 counts in every cell.

- **With random births, defectors took over at every size** (ALLD 0.83 to 0.98 in the test arms), and the test
  arms looked like the shuffled arms. This is the cell that isolates memory of the partner, and it failed.
- **With births on the parent's cell, the test arms kept more cooperation at the two smaller sizes** (one run of
  three met E1 at ×1; cooperation up to 0.60 at ×1 and 0.54 at ×2) while the shuffled arms did not (at most 0.26).
  *(Added 2026-12-18: per run this holds at ×1 in all three runs and at ×2 in two of three; the third ×2 test run
  ended at cooperation 0.07 with ALLD 0.87, inside the shuffled range.)*
  Three runs per cell do not establish a difference, and no cell met the rule.
- **Larger gifts did worse, not better.** At ×4 every arm ended with ALLD at 0.95 or more.
- **Ecology:** every arm sat near rung 13d's collapsed controls: 398 to 428 predators, 318 to 356 prey standing,
  about 80 to 84 prey caught per step. Donor turns were 0.41 to 0.46 per predator per step, against about 2.5 in
  rung 13d's collapsed arms (the rung 9b pilot's ungated cell on the same model), so about one sixth.

**What it shows, and what not.** In rung 13d's model, with a donor turn tied to the donor's own latest catch,
cooperation was not maintained with random births, at any of the three gift sizes (three runs per cell). Why was not tested. Two candidates,
neither measured: a refusal can be answered only when the wronged partner next catches something while the pair is
still together; and whether a predator may give now depends on its own luck, so the two partners' turns no longer
alternate. Three runs per cell show direction, not rates.

**Decision (the rule written before the run):** rung 14a is recorded as not viable with these sizes; no further
size or gate is piloted without the user.

**Codex review of the pilot code (2026-12-08, gpt-6.1-sol, medium), during the run:** no verdict-changing defect;
the gate, the timing of "latest food phase", the matching of catchers across births and deaths, the endpoints and
the rule are as stated.

## Second attempt: a looser tie between a gift and a catch (stated 2026-12-08, before the run; unregistered)

The user chose to go on (2026-12-08). This is rung 14a's **second and last attempt** (the ladder allows two): a
smaller step towards the same ingredient. The first attempt allowed a donor turn only in the step after the donor's
own catch. Here the predator may give while it still has food from a catch, or while it has food at all:

| Variant | A donor turn takes place only if | Why this value |
| --- | --- | --- |
| W3 | the donor caught a prey in one of the last 3 food phases | a short window |
| W7 | the donor caught a prey in one of the last 7 food phases | a catch of 20 covers the upkeep of 3 per step for about 7 steps |
| S50 | the donor's store at the start of the step is at least 50 | twice the starvation line of 25; no tie to a catch, only to having food |

A window of 1 is the first attempt. Gift size ×1 only (cost 0.5, worth 1.5, as in every met rung; the first attempt
did worse with larger gifts). A closed gate means no act, as before. Everything else is rung 13d's registered model
and its four arms; 50,000 steps; seeds 17990 to 17992; 3 variants × 4 arms × 3 seeds = 36 runs. `screen2.py`.

**Checks before the run:** with a window of 1 the loop reproduces the first attempt's model exactly over 300 steps
in all four arms, and with the gate off it reproduces rung 13d's.

**Rule written before the run.** The pilot points to a registered rung 14a only if at least one variant gives E1 in
3 of 3 runs in both test arms and neither E1 nor E2 in any run of both shuffled arms. If several do, the one with
the tightest tie to a catch is registered (W3 before W7 before S50), and the registration says plainly how far its
gate is from "only at a catch". If none does, rung 14a has had its two attempts: hard stop, and the user decides.

**What a pass would and would not mean.** S50 is open most of the time (in rung 13d's collapsed arms about four in
five predators are above 50), so a pass there alone would show little beyond rung 13d. W3 and W7 keep a real tie to
hunting success.

### Result of the second attempt (2026-12-08): GO, the 7-phase window held

Run at `3193fb8` (13 minutes on 16 processes; all 36 runs reached step 50,000). Output: `screen2_output.txt`,
`screen2_output.jsonl`.

| Variant | Random births, test | Random births, shuffled | Parent cell, test | Parent cell, shuffled | Gate open |
| --- | --- | --- | --- | --- | --- |
| W3 | E1 0/3; coop 0.04-0.09; ALLD 0.84-0.94 | 0/3; coop 0.02-0.04; ALLD 0.94-0.96 | E1 2/3; coop 0.57-0.75; ALLD 0.06-0.23 | 0/3; coop 0.03-0.05; ALLD 0.93-0.95 | 0.37-0.44 |
| **W7** | **E1 3/3**; coop 0.77-0.78; ALLD 0.02-0.03 | **0/3**; coop 0.01-0.02; ALLD 0.96-0.98 | **E1 3/3**; coop 0.77-0.83; ALLD 0.01-0.04 | **0/3**; coop 0.01-0.04; ALLD 0.92-0.97 | 0.58 (test), 0.70-0.71 (shuffled) |
| S50 | E1 3/3; coop 0.80-0.87; ALLD 0.00-0.01 | 0/3; coop 0.01-0.06; ALLD 0.91-0.97 | E1 3/3; coop 0.85-0.87; ALLD 0.00-0.01 | 0/3; coop 0.04-0.08; ALLD 0.87-0.92 | 0.76-0.79 |

Final values at history entry 50,000, ranges over the three seeds; E2 counts equal E1 counts in every cell. "Gate
open" is the share of predator-steps in which the predator may give (late part of the run).

- **W7 held the pattern in every arm, and so did S50; W3 did not.** By the rule written before the run, **W7 is
  the variant to register** (the tightest tie to a catch that held).
- **W3 repeats the first attempt's picture in a milder form:** with random births defectors took over (ALLD 0.84
  to 0.94), with births on the parent's cell two of three test runs met E1 and the shuffled runs did not.
- **Ecology under W7:** test arms 469 to 477 predators, about 250 prey standing, 68 to 69 prey caught per step,
  1.52 donor turns per predator per step; shuffled arms about 400 predators, 346 to 356 prey, 84 caught, 1.79
  donor turns. Rung 13d's test arms had about 555 predators and 2.5 donor turns.

**What it shows, and what not.** Across the two attempts the direction is the same under both birth rules: the
shorter the time after a catch in which a predator may give, the less cooperation was kept, and with random births
it was lost at windows of 1 and 3 food phases and kept at 7. Under W7 a predator may give in about 58% of its
steps in the test arms, so this is "gifts while a recent catch lasts", not "gifts only at a catch". Three runs per
cell show direction, not rates; why the short windows fail was not tested.

**Next (as planned at the time):** the registered run of rung 14a with W7, on fresh seeds, 100 runs per arm
(`README.md`, "Rung 14a"). **Decision 2026-12-08: drafted, not run.** A pass was predictable from this pilot and
would not have brought the goal closer; rung 14a stands as piloted only and the ladder ends here.

**Codex review of the second attempt's code (2026-12-08, gpt-6.1-sol, medium), during the run:** no
verdict-changing defect (the window's bounds, the forgetting of dead predators, the store gate and the rule's
order are as stated).

