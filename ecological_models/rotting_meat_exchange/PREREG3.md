# A short evolving trial with longer lives, so that a life holds many gifts: pre-registration

**Status: run the same day: STOP ([RESULTS.md](RESULTS.md), section 3).** The text below is unchanged since registration (`0b373ab`). Registered 2026-12-17, before the trial. Approved by the user the same day, past the hard stop of [PREREG2.md](PREREG2.md). Hard stop again after it, whatever comes out.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 (once giving is common, rare cheaters are selected out), with a benefit that the ecology produces. This trial cannot show level 2. It decides whether a full screen is worth
  proposing: it is the short evolving trial that entry check 6 (section 3 there) asks for before a screen is registered.
- **Why:** giving wore down in both screens ([RESULTS.md](RESULTS.md)). A life there held only 2 to 4 gifts, named as the weak point before the first screen (entry check 4: the protection acts many times per life) and never tested. The two
  reciprocity models in this project in which cooperation lasted had tens to hundreds of decisions per life.
- **How:** the same world with longer lives. If giving then lasts with memory, and not with shuffled memory, the first model with both halves (benefit from the ecology, protection that holds) is in reach.
- **Where:** `EvolvedCooperation/ecological_models/rotting_meat_exchange`, the same module because it is the same model; new script `long_lives.py`.

## What changes

**Body stores are four times as large:** birth at 48 (was 12), a child starts with 20 (5), the body holds at most 96 (24). What happens per day stays as it was: upkeep, catching, eating at most 2, gifts of 2, rotting, parting, forgetting, errors. `world.py` got one
parameter for this (`size`); with size 1 it reproduced six stored runs of the corrected screen exactly (one of them is now a test).

| Measured with fixed types (`long_lives.py pilot`, output in `data/long_lives_pilot.txt`) | in the screens | here |
| --- | --- | --- |
| Days of life, *start* type | 24 to 33 | 272 to 413 |
| Gifts per life, *start* type | 2.5 to 3.6 | 25 to 43 |
| Days per partnership: parting 1% / 5% a day | 12 to 15 / 8 to 10 | 58 to 66 / 18 |
| Foragers: never-givers / *start* type | 200 / 256 to 260 | 200 to 201 / 251 to 256 |

Sizes 2 and 3 gave 8 to 12 and 16 to 25 gifts. Size 4 was chosen on gifts per life only; nothing has evolved in this world.

**Other deaths** are 0 or 0.1% a day (was 0 or 1%). At 1% hardly anybody would live longer than 100 days. The food supply is the one of the screen; with 0.1% other deaths it was adjusted so that it still feeds 200 never-givers.

## The trial (`long_lives.py trial`)

- **8 ecologies:** those with the best prospects in the screens (half-life 1; carcass 20 or 40; other deaths 0 or 0.1%; parting 1 or 5% a day).
- **Arms, 10 runs each, 10,000,000 days** (24,000 to 37,000 lifetimes, about as many as in the screens): **memory** and **shuffled memory** (control), both starting with the *start* type (keep 1, limit 2, forget 0.02 a day), the same three traits and 880 types, 2% of newborns mutate,
  half of them by one level, half to any other.
- **References,** 1,000,000 days without mutation, 10 runs each: everybody *start*; everybody never-giver.

**Criteria per ecology,** as in [PREREG.md](PREREG.md), level 2, criteria 1, 2 and 6, with stretches of 100,000 days for 10,000, and 6 of 10 runs for 16 of 20: with few runs the stricter share would too often turn down a design that works (a true share of 80% meets 8 of 10 in only 68% of cases, 6 of 10 in 97%). The second half of each run is judged.

1. **Giving lasts** in at least 6 of 10 memory runs: at least half of the giving of the *start* reference in at least 45 of 50 stretches and in the last one, and cheaters (limit 0, or keeping at least six tenths) at most 25% on average.
2. **More foragers:** at least 5% more than never-givers.
3. **Control loses it** in at least 6 of 10 shuffled runs: giving on average at most a quarter of the *start* reference.

**GO ON: all three in at least 4 of the 8 ecologies.** **STOP** otherwise. The four are a choice, not a calculation: a full screen needs 5 robust ecologies of 24, and these 8 had the best prospects.
A false GO ON costs a proposal; a STOP near the bars could also be bad luck, and will be reported as such if it comes to that.

**Decisions.** GO ON: I propose a full screen (more ecologies, starting from rare, single cheaters in the evolved populations, other seeds); it needs the user. STOP: the line closes, and protection by counting gifts between partners is not proposed again in this project. Some
ecologies meeting the criteria, but fewer than 4, is reported as that and changes nothing. No retuning either way.

**Reported, not judged:** per ecology giving, cheaters, never-givers, keep, limit, forgetting, gifts per life and close kin, next to the corrected screen; which criterion is missed.

## Predictions

| | Chance |
| --- | --- |
| GO ON | ~17% (the user was told ~15%; the bar for runs was lowered after the Codex review) |
| Giving lasts (criterion 1) in at least one ecology | ~35% |
| Giving with memory is higher than in the corrected screen in at least 6 of the 8 | ~75% |
| The control loses giving in at least 6 of the 8 | ~70% |
| If GO ON: a full screen reaches level 2 in this model | ~40% |

Basis: with more gifts per partner a stingy one is noticed sooner, and in a later test inside the first reciprocity model helping depended on how often behaviour was seen. Against it: in joint harvest many rounds together were not enough, and the limit showed no clear selection for strictness here.

Most likely course: more giving and fewer never-givers than before, but stingy givers stay the majority.

## What it cannot show

- **Why,** if giving lasts: longer lives also mean more gifts per partnership, and larger stores average out luck, so that the same difference in food weighs more against chance. These come together here and are not separated.
- **Whether the gifts per life are enough.** They are spread over several partners: with parting at 5% a day a partnership holds about two gifts each way.
- Level 1 (giving that starts rare spreads and persists while cheaters keep arising): no runs from rare.
- The limits of PREREG.md (no space, no choice of partner, no hiding of food, a fixed supply of carcasses) hold here too.

## Run

```
./.conda/bin/python -m ecological_models.rotting_meat_exchange.long_lives trial --out ecological_models/rotting_meat_exchange/data/long_lives
```

28 cores, about 20 minutes, one `systemd-run` unit with `RuntimeMaxSec=7200`: not finished after 2 hours means no result. No interim look. Seeds from 50,000,000 (the pilot used 970000 and 970001).
