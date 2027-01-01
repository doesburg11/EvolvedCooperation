# Results: from which share do low-fuel predators grow among helpers?

**2027-01-01: GROWS AT THE HIGHER TESTED SHARES (35% and 50%), closed.** Registration: [PREREG.md](PREREG.md) (hash
`4b6afebc7a4f9fb4`). One attempt, hard stop. No framework level.

- **Verdict.** In a settled world of helpers, with newborns in a random camp and everybody able to move to a warmer camp, a
  low-fuel kind grew when it held 35% or 50% of the predators. At 5% and 10% it shrank; at 2% and 20% the interval held 0
  within the margin. All four of those changes were small.
- **When nobody could move, low fuel grew at every share**, and fastest relative to its share when rare (+1.50 at 2%).
  With newborns near their mother it shrank at every share (-0.376 to -0.475).
- **Both checks passed.** The label neither grew nor shrank (-0.007 over all shares, 95% interval -0.019 to +0.005,
  where 0.05 either side was allowed; within the margin at each share), and with a random fire low fuel grew at every share.

## Run

`run_all.sh` under `systemd-run --user`, 2027-01-01 19:32:29 to 19:47:18, 30 workers, 7.3 CPU-hours, 78,000 runs of 4,000
steps; every run passed the checks and none died out. Data: `data/evolve.jsonl`, `data/judge.json`. A recount script that
uses no code of the module agrees on growth, standard error and outcome in all 30 cells.

## Growth over 2,000 steps (registered)

Change of the share divided by p (1 - p); 0 for a kind that differs by a label only. Intervals: 95% over the six shares of a
setting together. Only the first row is judged.

| Setting | 2% | 5% | 10% | 20% | 35% | 50% |
|---|---|---|---|---|---|---|
| random birth | -0.038 (-0.082 to +0.006) WITHIN THE MARGIN | -0.038 (-0.067 to -0.009) SHRINKS | -0.023 (-0.045 to -0.002) SHRINKS | +0.016 (-0.001 to +0.034) WITHIN THE MARGIN | +0.083 (+0.068 to +0.098) GROWS | +0.151 (+0.137 to +0.166) GROWS |
| newborns near their mother | -0.376 (-0.425 to -0.328) SHRINKS | -0.388 (-0.420 to -0.356) SHRINKS | -0.424 (-0.448 to -0.401) SHRINKS | -0.454 (-0.472 to -0.435) SHRINKS | -0.475 (-0.494 to -0.456) SHRINKS | -0.452 (-0.474 to -0.429) SHRINKS |
| random birth, nobody can move | +1.501 (+1.350 to +1.652) GROWS | +1.493 (+1.398 to +1.587) GROWS | +1.403 (+1.341 to +1.465) GROWS | +1.239 (+1.200 to +1.278) GROWS | +1.034 (+1.008 to +1.061) GROWS | +0.888 (+0.867 to +0.909) GROWS |
| random fire | +0.989 (+0.870 to +1.109) GROWS | +0.882 (+0.810 to +0.954) GROWS | +0.891 (+0.841 to +0.942) GROWS | +0.806 (+0.773 to +0.840) GROWS | +0.688 (+0.664 to +0.712) GROWS | +0.623 (+0.603 to +0.644) GROWS |
| random birth, a label only | -0.027 (-0.097 to +0.042) WITHIN THE MARGIN | -0.005 (-0.051 to +0.040) WITHIN THE MARGIN | -0.003 (-0.036 to +0.030) WITHIN THE MARGIN | -0.004 (-0.029 to +0.021) WITHIN THE MARGIN | -0.002 (-0.022 to +0.018) WITHIN THE MARGIN | +0.000 (-0.019 to +0.019) WITHIN THE MARGIN |

## The judged setting over time (reported)

| Share | After 500 | 1,000 | 2,000 steps | Share at the end | Predators at the switch | at the end |
|---|---|---|---|---|---|---|
| 2% | +0.022 | +0.000 | -0.038 | 1.9% | 1,400 | 1,406 |
| 5% | +0.031 | +0.001 | -0.038 | 4.8% | 1,400 | 1,399 |
| 10% | +0.033 | +0.011 | -0.023 | 9.8% | 1,400 | 1,388 |
| 20% | +0.034 | +0.027 | +0.016 | 20.3% | 1,399 | 1,360 |
| 35% | +0.057 | +0.067 | +0.083 | 36.9% | 1,401 | 1,314 |
| 50% | +0.070 | +0.099 | +0.151 | 53.8% | 1,400 | 1,266 |

At the first reading, 500 steps after the switch, low fuel had grown a little at every share; later it turned down at 2% to 10%, and its growth slowed at
20%. The switched start with their neighbours and energy unchanged, so the first steps are not a settled state.

## Energy per predator-step, low less helper (reported, and a rough sum)

In thousandths of an energy unit. Warmth, food and departures were counted. The fuel saved was not: it is worked out from the
middle of the two fuel ranges (0.5 and 0.075), and is the same everywhere for that reason.

| Setting | Share | Fuel saved | Warmth | Food | Sum | Left by a camp-mate, per 1,000 steps (low / helper) | Growth |
|---|---|---|---|---|---|---|---|
| random birth | 2% | +5.18 | -4.18 | -1.14 | -0.14 | 33.9 / 24.7 | -0.038 |
| random birth | 5% | +5.18 | -4.27 | -1.03 | -0.12 | 33.9 / 25.1 | -0.038 |
| random birth | 10% | +5.18 | -4.40 | -0.88 | -0.10 | 33.8 / 25.4 | -0.023 |
| random birth | 20% | +5.18 | -4.54 | -0.64 | +0.01 | 33.6 / 25.5 | +0.016 |
| random birth | 35% | +5.18 | -4.55 | -0.43 | +0.20 | 33.2 / 25.1 | +0.083 |
| random birth | 50% | +5.18 | -4.45 | -0.30 | +0.44 | 33.0 / 24.2 | +0.151 |
| newborns near their mother | 2% | +5.18 | -6.53 | -0.33 | -1.68 | 30.9 / 17.5 | -0.376 |
| newborns near their mother | 50% | +5.18 | -8.43 | +1.39 | -1.86 | 29.7 / 18.7 | -0.452 |
| random birth, nobody can move | 2% | +5.18 | -3.34 | +1.62 | +3.47 | 0.0 / 0.0 | +1.501 |
| random birth, nobody can move | 50% | +5.18 | -3.13 | +1.56 | +3.61 | 0.0 / 0.0 | +0.888 |
| random fire | 2% | +5.18 | -2.85 | +0.23 | +2.57 | 54.4 / 54.4 | +0.989 |
| random fire | 50% | +5.18 | -2.93 | +0.27 | +2.52 | 51.9 / 51.9 | +0.623 |

- The sum has the sign of the growth in every row shown (at 20% the sum is +0.01 and the interval of the growth holds 0).
- When nobody can move, a low-fuel predator loses less in warmth than it saves in fuel, and gets more food. With moves and
  newborns in a random camp it loses more warmth and gets less food, and at small shares the sum is about 0.
- With the fire of the own camp, camp-mates left low-fuel predators more often than helpers (about 1.3 to 1.4 times as often
  with newborns in a random camp); with a random fire, where leaving cannot follow a mate's fuel, equally often. How
  much those departures contribute to the growth was not measured; no run stopped only that.

## What it means

Moves hold low fuel back while it is rare, in this set-up: with them its growth at 2% to 20% was within 0.04 of 0, without
them 1.2 to 1.5. (Taking moves away changes more than who is left by whom: also how full camps are.) At the two
higher shares low fuel grew also with moves, though less than without them (as at every tested share). The shape between the
tested shares is open. So low fuel was close to neutral at the small shares, where its share can wander by chance, and grew
at the larger ones. That fits falls that keep coming in the evolving runs, fewer of them when fewer mutants arise,
and lines that are old when a fall comes (`../camp_fire_fall_trace`). It is a reading across two experiments, not a test of
what started those falls.

It does not fit one figure reported there: 1.27 times the descendants for low-fuel newborns of helpers at a low share of 10%
to 20%. Here low fuel did not grow at 10% and not clearly at 20%. The two measures and worlds differ; which difference
matters was not looked at.

## Prediction against outcome

| Registered forecast | Chance | Outcome |
|---|---|---|
| Grows at the higher tested shares | 35% | **this** |
| At no tested share / at all / undecided / at the lower / no simple pattern / invalid | 25 / 18 / 9 / 7 / 5 / 1% | no |
| Nobody can move: grows at every share | 85% | yes |
| Newborns near the mother: grows at no share | 80% | yes |

## What this does not show

- What happens between the tested shares.
- Whether the share or the mean fuel of the world does it: both change together.
- How helping comes back after a fall. At 50% low fuel still grew, and higher shares were not run.
- Anything where fuel mutates, where the spread of helpers' fuel evolves, or where following can evolve (held fixed by hand).
- A setting with helpers of identical fuel behaves differently (PREREG section 6): there a tiny shortfall is enough to shrink.

## Decision

Closed at the registered hard stop. The camp fire follow-ups end here (user's decision, 2027-01-01, with a closing summary
on the site and in PredPreyGrass `research_notes/camp_fire_in_predpreygrass`).

## Review of the write-up

Codex (gpt-6.2-sol, medium effort), one full review of this file, the summary in the PredPreyGrass note and the site text
(it did not open the data). It confirmed the verdict. Taken: wording that turned six tested shares into a threshold; the
departures told as a mechanism; an earlier "no excess found" told as "no gain"; the summary of the earlier tests made more
exact (which rule for moves, which rate, the missed control); an old sentence on the site that overlooked the eighth
follow-up; points of wording. We do not differ on any point.
