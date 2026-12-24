# Camp fire gate: pre-registration of the short evolving trial

**Status: run the same day: STOP ([RESULTS.md](RESULTS.md)). The text below is as registered, before the run.** Registered 2026-12-24. Approved by the user on 2026-12-24 ("run the camp fire gate trial").
One trial, hard stop after it: if the go rule is not met, the line ends; if it is met, a registered screen is only
*proposed*, for the user to decide.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 with a dilemma, then level 1, outside PredPreyGrass first. This
  trial is entry check 6 for that design (a short evolving trial before any registration); it is not a test of a level.
- **Question:** in the camp fire world, does a gate by standing (camps refuse or expel predators seen to bring too little
  fuel) keep helping where the camp fire without a gate lost it, while a gate without the information does not?
- **Design source:** PredPreyGrass `research_notes/gain_with_reputation_design/README.md` (commit `c1377b33`, pushed before
  any code existed); the go rule below is that note's sketch, unchanged except where marked.
- **Where:** this module, cloned from `ecological_models/camp_fire_screen` (its `world.py` is imported unedited).

## The world

`world.py`: the camp fire (144 camps of 14 places, PredPreyGrass upkeep, birth threshold and child energy; a full fire saves
30% of upkeep; fire and birth in the own camp; fuel and following warm camps evolve, mutation 1% per trait and birth), with:
- **standing:** each predator at a fire is seen with chance 0.8 per step; its seen fuel is then its fuel trait. Newborns
  are unseen until first seen (unseen counts as admitted);
- **strictness** s, a third inherited trait (same mutation), starting at 0.5 in every arm (not set in the note; chosen
  here: half way, so that it can move either way);
- **gate:** a predator that tries to join a camp (a follower, or an outcast coming back) is judged by one member of that
  camp's fire drawn at random; the judge refuses if its own fuel is at least its own s and the newcomer's seen fuel is below
  s; otherwise, or if no member is found, the newcomer is admitted;
- **expulsion:** with chance 1/75 per step a predator at a fire is judged by a random camp-mate in the same way; if refused
  it becomes an **outcast** (no warmth, brings and pays no fuel, keeps hunting from its camp) and with chance 1/75 per step
  applies to its own camp or one next to it, through that camp's gate;
- **crowding:** warmth per head times 7 / n in a camp with n > 7 predators at its fire (set by hand, as the warmth per unit
  of fuel is).

With the gate off and no crowding the world is the camp fire exactly (same random numbers; a test checks this).

## Arms (all evolving: fuel, move and, where a gate exists, strictness)

| Arm | Gate | Crowding |
|---|---|---|
| gate | real standing | yes |
| shuffled gate | the judge looks at the seen fuel of a random predator | yes |
| random refusal | refuses with the gate arm's pooled refusal rates at that cost (joins and expulsions separately), whatever the standing | yes |
| no gate | none | yes |
| camp fire | none | no (reference: the camp fire as it was) |

Costs k = 1.7, 2.3, 2.9 and 3.5 times the warmth a helper gives itself; two starts (fuel 0 and fuel 1); **3 seeds** per arm,
cost and start (seeds 300,000 + 1,000 cost index + 100 arm index + 50 start + seed, new); 200,000 steps, recorded every
5,000; the second half is judged. Phase 1 runs gate, shuffled gate, no gate and camp fire; phase 2 runs random refusal with
the rates measured in phase 1. 120 runs, a few minutes on 24 workers.

## Measures and go rule (from the note; fixed now)

Measures: mean fuel and mean strictness over the second half of each run, averaged over the three seeds and both starts (6
runs per arm and cost); a run that died out counts as 0.

**GO** to proposing a registered screen only if, at **both** costs 2.9 and 3.5 (where the camp fire without a gate lost
helping in its registered screen: fuel at most 0.07), all hold:
- (i) gate: mean fuel **at least 0.25** and mean strictness **at least 0.3**;
- (ii) no gate (with crowding): mean fuel **at most 0.15**;
- (iii) shuffled gate and random refusal: each mean fuel **at most 0.15**;
- valid: at most 1 of the 6 runs per arm and cost died out (added here; the note did not say).

Otherwise **STOP**: the line ends (hard stop). Reported, not judged: all costs; move, never-helpers, predators, outcasts,
size of the fire a predator sits at, refusal and expulsion rates, and the camp fire reference. As the note asks, fuel is read
together with camp size and outcasts, so that emptier camps are not mistaken for helping.

**What a GO would and would not mean.** It would mean the gate adds to this crowding variant in a few runs, consistent with
standing doing work there; not a level, and not established by a trial of three seeds and two starts. A STOP closes the idea.

## Seen before registering (disclosed)

While timing the code (2026-12-24, after the go rule was fixed in the note): one run per arm, seed 7, cost 2.9, start fuel 1,
**20,000 steps only**: mean fuel over the run 0.62 with the gate, 0.15 shuffled gate, 0.16 random refusal (rate set by hand
at 0.3 / 0.01, not the phase-1 rates), 0.11 no gate with crowding. Strictness 0.45 with the gate. These are early, single runs;
the bars above were not changed after seeing them.

## Prediction

- From the note (before any run): go rule met ~25%.
- After the disclosed smoke run: **~45%** (the gate held fuel early in the one run; the main doubt stays whether strictness
  holds over 200,000 steps, and whether helping comes back from fuel 0).
- If GO, a registered screen passes ~35%; level 2 with a dilemma in this world from there ~30%; level 1 for predators in
  PredPreyGrass ~1% overall (the note's chain).

## Entry checks (PredPreyGrass/CLAUDE.md section 3, point 2)

As in the note, section 4: met 3 and 7; partly or likely 2, 4 and 6; weak or a risk 5 and 8. This trial measures 5 indirectly
(does strictness stay?) and 8 (do the controls lose helping?).

## Review before the run

Codex (gpt-reserve, medium, 2026-12-24) reviewed this registration and the code. Confirmed: the camp fire is reproduced with
the gate off; the arms, seeds, phase split, judged costs and bars are as registered. Four material defects, fixed before the
run: a gate run without recorded rows gave NaN refusal rates, which would have made the random-refusal control refuse nobody
(now counts of 0); the judged predator could be drawn as its own judge (now excluded); a drawn judge that had died, moved or
been expelled since the start of the step cancelled the decision (now the judge is drawn among those still at the fire);
the phase-2 rates were pooled from per-run means (now from summed counts). Targeted re-review: all four fixed, no new
defects. Tests: 13 for this module plus the camp fire's 11, pytest exit code 0.
