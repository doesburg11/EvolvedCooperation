# Food calls

**Status (2026-12-13): screen not passed, line closed.** Calling lasted only as a small minority (average calling
rate about 6%) in the one setting tested further; when everybody called, never-callers and half-callers spread, so
level 2 (once calling is common, rare cheaters are selected out) is not met. One of four patterns from
the paper was found in too few settings (2 of 8, 6 needed), and one control lost calling in too few seeds (13 of 20, 15 needed). Details: [RESULTS.md](RESULTS.md);
registration: [PREREG.md](PREREG.md).

## Question

When a forager that finds short-lived rich food calls others to it, does calling last, although a listener that
never calls pays no cost? Does cheating pay, and is calling lost in a control?

The question serves the goal in `PredPreyGrass/CLAUDE.md` section 1: cooperation that lasts although cheating is
tempting. Earlier food-gift lines moved food from one forager to another. A call can add food that would otherwise
be missed.

## Model

Rebuilt after the reduced model of Torney, Berdahl & Couzin (2011), *Signalling and the evolution of cooperative
foraging in dynamic environments*, PLoS Comput Biol 7(9): e1002194. It is **not a replication**: the paper's text
does not give the forager speed, the hearing range, the turning noise or the population size of its reduced model,
and its evolution runs use a turbulent food field that is not rebuilt here.

- A square with wrap-around holds one round food patch. It jumps to a random place every T time units. Food is
  not used up.
- 512 foragers move at constant speed and cannot stop.
- Each forager has a calling rate q. Each time it enters the patch it decides once, with probability q, to call
  during that visit.
- A forager outside the patch that hears a call (within three patch radii) heads for the callers. Everybody
  responds alike.
- While calling, a forager takes up 5% or 10% less food.
- Generations do not overlap. Offspring pick a parent in proportion to the food it took up; newborns start at
  random places (as in the paper) or, in a variant, where their parent ended.
- Control: a call points to a random place instead of to the callers.

The rules are R1 to R10 in [PREREG.md](PREREG.md); the code is [model.py](model.py). The layout of the module
follows `ecological_models/restrained_grazing/`; the model itself is new.

## Pre-registration

[PREREG.md](PREREG.md), registered 2026-12-13 before any run, rewritten after a Codex review of its first draft.

- **Part A, the paper's patterns:** callers ahead only above a threshold number; the lead shrinks with many
  callers; a stable mixture with a fixed number of callers; calling lost outside the range the paper describes.
- **Part B, the project's tests**, in the setting from Part A that keeps most callers: a calling rate that evolves
  by degrees with never-callers and half-callers arising by mutation; a control; single-mutant trials against a
  neutral line; the gain from not calling; food taken up; newborns at random and at the parent's place.
- Level 1 (a rare caller takes over more often than a neutral mutant, and more often than cheaters take over) is
  not tested.

## Run

```
./.conda/bin/python -m pytest ecological_models/food_calls
./.conda/bin/python -m ecological_models.food_calls.run
```

The second command runs everything registered (about one to two hours on 10 cores) and writes
`data/results.jsonl.gz`, `data/verdict_a.json` and `data/verdict.json`. It refuses to overwrite results.
