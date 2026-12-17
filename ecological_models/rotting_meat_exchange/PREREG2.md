# The screen again, with true never-givers, and a test of entry check 6: pre-registration

**Status: run the same day: NOT PASSED at level 1 and 2, and the rule did not hold up ([RESULTS.md](RESULTS.md), section 2).** The text below is unchanged since registration (`d88f1bb`). Registered 2026-12-17, before any of the runs below. Approved by the user the same day, past the hard stop of [PREREG.md](PREREG.md). Hard stop again after it, whatever comes out.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 (once giving is common, rare cheaters are selected out) and level 1 (giving that starts rare spreads and persists while cheaters
  keep arising), both with a dilemma; and an entry check (section 3, check 6) that has been tested.
- **Why:** in the first screen the type registered as "never-giver" paid back gifts ([RESULTS.md](RESULTS.md), correction), so the registered question was not answered. And after that screen
  a sentence was added to check 6: *before registering, follow small steps in each trait from the starting type until they stop paying, and see whether cooperation is left there.* Nobody has tested it.
  Used before the corrected screen, it has to foresee an outcome that nobody knows yet.
- **Where:** `EvolvedCooperation/ecological_models/rotting_meat_exchange`, the same module, because it is the same screen. New: `steps.py`.

## The repair

In `world.py` a forager with limit 0 now never gives. Nothing else in the world changed. Two new tests fail on the old code.

Codex compared the whole of `world.py` with PREREG.md and confirmed the repair. It named two details that PREREG.md leaves out; both stay as they were, so that this is the same screen: a newborn can first die of "other deaths" on the day after its birth (as in the
calculation the food supply was set with), and `screen.py` rounds its series to four decimals before judging. If a criterion in any ecology hangs on that rounding, it is reported.

## The runs, in this order

Each starts only if the one before finished without an error. All three run whatever the earlier ones say.

### 1. What does entry check 6 say? (`steps.py rule`)

**One step.** Everybody has one type; for each trait the types one level up and one level down each get 2% of the newborns. Their births in a lifetime are compared with those of the residents: 12 runs of 1,000,000 days.
A step **pays** if its mean advantage is above 1 / (number of foragers), about 0.4%: below that, chance outweighs selection in so small a population. The mean has a standard error of about 0.13%, so a step that brings nothing
passes in about 1 of 1,000 comparisons (up to six per type), and one worth exactly the threshold in half of them.

**A path.** The whole population moves to the step that pays most, and so on until none pays, or until the path is back at an earlier type: then it ends in that circle.

**Cooperation is left** if a population of the end type takes at least half of the chances to give that the *start* type takes and, on paths from givers, is not a cheater type (never gives, or keeps at least six
tenths of a carcass): the values of criterion 1 of the screen. In a circle every type must qualify.

**Advice, per level.** Paths with all three traits free, in all 24 ecologies, from the *start* type (level 2) and from never-givers (level 1), each followed twice with independent runs. **Stop:** cooperation is left in fewer than 5 ecologies both times.
**Go on:** in 5 or more both times. **Unclear:** otherwise.

Reported only: paths on which one trait may change (the simplest way to read "in each trait"); the 8 ecologies with the best prospects (half-life 1, carcass 20 or 40); per ecology, giving at the end of the path next to giving in the screen.

### 2. The corrected screen (`screen.py`, unchanged)

Everything as in [PREREG.md](PREREG.md): world (apart from the repair), arms, seeds, 24 ecologies, criteria, bars, verdict. The verdict of this run replaces the one of the first screen.

### 3. Was the rule right, and does cheating still pay? (`steps.py newcomers`)

**The rule was right at a level** if it said *stop* and giving lasted (criterion 1) in fewer than 5 ecologies of the corrected screen, or *go on* and it lasted in 5 or more; *unclear* counts as undecided. **The rule holds up** if it was right at both levels.
If it does not, I propose other wording.

**Cheaters in the evolved populations (described, no bar):** the registered newcomer trials in the 20 final populations of the memory runs, in all 24 ecologies, also where the screen itself no longer needs them. Reported: in how many ecologies criteria 3, 4 and 5 of level 2
are met (never-giver selected out; half-hearted giver selected out; both gain without memory: the dilemma). With 24 ecologies one or so could meet a comparison by chance. Where residents already keep 8 tenths, a
half-hearted giver differs little from them.

## Seen before registering

- The first screen with its fault, completely.
- `data/limit0_check.txt`, fixed types in the repaired world: true never-givers have 0.86 to 0.96 times the births of residents with limit 2 in the 8 best ecologies and 0.96 to 1.28 in the other 16; rare givers among true never-givers 0.67 to 0.98.
  **So from never-givers the rule will almost surely say stop.**
- `data/scope.json`, steps from the *start* type (fault present, but hardly relevant for them): one tenth more kept gives 0.99 to 1.00 times the births in the 8 best ecologies and 1.01 to 1.08 in the other 16. **So from givers the 8 decide,** and their steps lie close to the
  threshold. The threshold was set by the argument above, knowing these values.
- Timing runs of the first step in 4 ecologies (speed and noise only). Nothing has evolved in the repaired world.

## Predictions

| | Chance |
| --- | --- |
| Level 2 passes | ~7% |
| Level 1 passes | ~2% |
| The rule says stop for level 2 / level 1 | ~60% / ~97% |
| The rule is right at both levels | ~60% |
| Cheating pays without memory (criterion 5) in at least 12 of 24 ecologies | ~50% |
| True never-givers are selected out with memory in at least 6 of the 8 best ecologies | ~60% |

Most likely course: givers become stingy again; the control now loses giving in more ecologies.

## What it cannot show

- **It is a weak test of the rule.** The screen is expected to fail, so a rule that always says *stop* would also be right. Whether the rule lets a working design pass needs a model in which cooperation lasted.
- Whether small steps or large jumps make givers stingy: half of the mutations are of each kind.
- The limits named in PREREG.md (no space, no choice of partner, no hiding of food, a fixed supply of carcasses) hold here too.

## Run

```
./.conda/bin/python -m ecological_models.rotting_meat_exchange.steps rule --out ecological_models/rotting_meat_exchange/data/rule
./.conda/bin/python -m ecological_models.rotting_meat_exchange.screen --out ecological_models/rotting_meat_exchange/data/screen_corrected
./.conda/bin/python -m ecological_models.rotting_meat_exchange.steps newcomers --screen ecological_models/rotting_meat_exchange/data/screen_corrected \
    --rule ecological_models/rotting_meat_exchange/data/rule --out ecological_models/rotting_meat_exchange/data/newcomers
```

28 cores, 2 to 4 hours in all, one `systemd-run` unit with `RuntimeMaxSec=28800`: what has not finished after 8 hours gives no result. No interim look changes anything.
