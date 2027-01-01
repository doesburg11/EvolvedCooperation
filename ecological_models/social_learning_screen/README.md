# Social-learning screen: copy first, try for yourself if it disappoints

**Status (2027-01-01): PASSED, BROAD (16 of 18 settings).** Individuals that copy, and find out for themselves only if
the copied food turns out poor, spread from rare, left the population 1.0-4.6% larger and stayed common. No cooperation
in this model, so no level. Details: [RESULTS.md](RESULTS.md); registered before the run: [PREREG.md](PREREG.md).

## Question

The best food changes now and then. Is it worth copying what others eat, and does a population gain from it?

## Why

PredPreyGrass Trials 8 and 9 let agents copy the local majority but gave them no way to find anything out. Rogers (1988)
showed that plain copying spreads without any gain for the population. This screen adds what was missing: individuals
who can find out for themselves, and who do so when what they copied is poor. It is a building block for later work on
culture, not a test of cooperation.

## Model

- **Part A** rebuilds Rogers' model as a check on the code; it matches his formula.
- **Part B**: about 950 individuals share a fixed flow of food, with an energy store, births and deaths. They learn in
  youth only. Four ways of learning compete:

| Type | In youth |
|---|---|
| I | finds out at once, at a cost |
| G | guesses; finds out if the first meal is poor |
| S | copies a random individual; never finds out |
| C | copies; finds out if the first meal is poor |

- **Control**: the copied food is replaced by a random one; C then behaves as G.

## Run

```bash
.conda/bin/python -m pytest -q ecological_models/social_learning_screen/tests
.conda/bin/python -m ecological_models.social_learning_screen.run
```

The run takes about 5.5 minutes and refuses to start if an attempt is already recorded in `data/`. All numbers are in
`config.py`.

## References

- Rogers, A. R. (1988). Does biology constrain culture? *American Anthropologist*, 90(4), 819-831.
- Enquist, M., Eriksson, K., & Ghirlanda, S. (2007). Critical social learning: a solution to Rogers's paradox of
  nonadaptive culture. *American Anthropologist*, 109(4), 727-734.
