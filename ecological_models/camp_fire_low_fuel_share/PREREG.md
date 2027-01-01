# Registration: from which share do low-fuel predators grow among helpers?

Registered 2027-01-01, before the run. Code hash `4b6afebc7a4f9fb4` (`registered_hash.txt`). Approved by the user on 2027-01-01
("do step 1. and 2."). One attempt, hard stop after it. This test gives no framework level.

## 1. Why, and for which part of the goal

In the camp fire model with hunting on the own ground, newcomers that keep hunting at home and following held fixed
at its highest rate, helping neither lasts nor is lost when newborns start in a random camp: it keeps falling and
coming back (`camp_fire_random_birth_length`, `camp_fire_random_birth_cause`). The record of descent
(`camp_fire_fall_trace`) found no excess of descendants for low-fuel newborns of helpers while at most 5% of predators
brought low fuel. Born when 10% to 20% brought low fuel they had 1.27 times the descendants of their twins, one class
of births among several and no test. So it is open what carries low fuel from rare to common.

- **Goal:** explaining why cooperation does not last (level 2 means: once cooperation is common, defectors do not
  spread). It is no step towards a level, because following is held fixed by hand.
- **How:** the share of low-fuel predators is set by hand in a settled world and its growth is measured. In the earlier
  runs the share went together with everything else that had happened in the run; here it is set.

## 2. The world

`world.py`: the rules of `camp_fire_random_birth_cause` for the settings above, fuel cost 1.8976 times the warmth a
helper gives itself, 144 camps of 14 places. A test runs both worlds
with two fixed fuels for the same seeds (each fire, each place of birth, with and without moves) and finds the same
number of predators and the same mean fuel after 3,000 steps. Differences, all in the set-up:

- every founder draws its fuel between 0.25 and 0.75 (the *helpers*; 0.25 is the screen's bar for kept); fuel does
  not mutate, a newborn has its mother's fuel;
- after 2,000 steps a drawn part of the predators alive is *switched*: each draws a new fuel between 0 and 0.15 (the
  screen's bar for lost). Shares: 2%, 5%, 10%, 20%, 35%, 50%;
- the share of the switched kind is read 500, 1,000 and 2,000 steps later (2,000 steps are about 15 lifetimes).

| Arm | Fire warms | Newborns start | Moves | The switched | Runs per share |
|---|---|---|---|---|---|
| random birth (judged) | own camp | random camp | yes | low fuel | 5,000 |
| newborns near their mother | own camp | the mother's camp, or 1 in 10 next to it (further off if full) | yes | low fuel | 2,000 |
| random birth, nobody can move | own camp | random camp | no | low fuel | 2,000 |
| random fire | a camp drawn per predator and step; each also warms itself with its own fuel | the mother's camp, or 1 in 10 next to it (further off if full) | yes | low fuel | 2,000 |
| random birth, a label only | own camp | random camp | yes | keep their fuel | 2,000 |

78,000 runs of 4,000 steps, seeds 7,500,000 + 100,000 x arm + 10,000 x share + run.

## 3. The measure and the outcome per share

Growth of a run: (share after 2,000 steps - share right after the switch) / (p (1 - p)), with p the share right after
the switch. For a kind that differs by a label only it is 0 on average, at every share. Mean over the runs, with an
interval of 2.638 standard errors either side (95% for the six shares together, by Bonferroni).

- **GROWS**: interval above 0. **SHRINKS**: below 0. **WITHIN THE MARGIN**: it holds 0 and lies within 0.10 of 0
  (the direction is then open).
  **UNCLEAR**: otherwise.

## 4. The verdict (judged arm)

- **GROWS AT THE HIGHER TESTED SHARES**: GROWS at one or more of the highest shares in a row, and at no lower one.
- **GROWS AT ALL TESTED SHARES**; **GROWS AT NO TESTED SHARE** (no growth was detected; a growth inside the margin stays
  possible where the outcome is WITHIN THE MARGIN).
- **GROWS AT THE LOWER TESTED SHARES**: GROWS at one or more of the lowest shares in a row, and at no higher one.
- **NO SIMPLE PATTERN**: GROWS at some shares in another order.
- **UNDECIDED**: an UNCLEAR at any share.
- **INVALID**: a check fails. The checks: every run has a growth (it ends with two predators or more at
  every mark, and has both kinds right after the switch); the growth of the label, pooled over the shares, lies with its
  95% interval within 0.05 of 0 (the label's outcome per share is reported); with a random fire the outcome is GROWS at every share (helping was lost there in
  every earlier run).

The shares at which low fuel grows are named with the verdict. A verdict names a pattern at the six tested shares in this
set-up; it does not locate a threshold between them and does not say why.

## 5. Reported beside the verdict

The same pattern for the other arms (no verdict); growth at 500 and 1,000 steps; per kind, per predator-step: births,
deaths, food, warmth, camp-mates, own moves, how often a camp-mate left and how often a predator joined by a move. The
last two say whether departures of camp-mates differ between the kinds (section 6 says why that is asked). They are counts
that go together with growth and leave the mechanism open.

## 6. What was seen before registering

- The judged arm was not run in this set-up, nor were newborns near the mother and nobody moving.
- Pilots on other seeds: the label (growth 0.000 over the shares, 400 runs each) and the random fire (+0.61 to +1.10).
- A first version had helpers that all brought 0.5. A switched kind with a billionth less fuel then shrank (-0.36 to
  -0.58 over 2,000 steps), and did not when nobody could move; with exactly the same fuel it was neutral (700 runs at
  20%). With identical helpers, camps with the same number of members are equally warm, and a tiny shortfall decides who
  leaves. That is a property of identical helpers, so helpers now differ in fuel. It is also why the label is the neutral
  control and why leaving is counted.

## 7. Forecast

GROWS AT THE HIGHER TESTED SHARES 35%, AT NO TESTED SHARE 25%, AT ALL 18%, UNDECIDED 9%, AT THE LOWER 7%, NO SIMPLE PATTERN 5%,
INVALID 1%. Based on the fall trace (no excess when rare, 1.27 at 10% to 20%, 1.15 with an interval that holds 1 at 20%
to 50%) and on the pilot with identical helpers (shrinks at a tiny shortfall, which here competes with a saving of fuel).
Beside the verdict: nobody can move, GROWS at every share 85%; newborns near the mother, GROWS at no share 80%.
That the result leads to a level: about 2%.

## 8. What this cannot show

Why low fuel grows or not; what happens in a world where fuel mutates and the spread of helpers' fuel evolves; anything
where following can evolve. The switched are drawn from everybody, wherever they are; a real low line grows from one predator. The
share is changed together with the mean fuel of the world, which falls as the share rises: the two are not separated.
How helping comes back after a fall is not looked at. All bars and ranges are set by hand.

## 9. Checks on the runs

Every registered run once with its own seed; every camp adds up right after the switch and at every
mark; the number switched is the share asked
for; births less deaths of each kind are its change in number. The verdict stage refuses runs that fail. Prediction
against outcome goes into RESULTS.md.

## 10. Second opinion

Codex (gpt-6.2-sol, medium effort), one full review of this file and the code. It confirmed that the growth is neutral
for a label. Two high findings (a run that dies out, or has no switched predator, could crash the stage that judges
instead of giving INVALID) and four medium ones (names that claimed a threshold, the pooled label check, a recount right
after the switch, a fuller description of the rules) were all taken.
