# Joint harvest without prey: a payoff screen

Food that takes joint work, shared by everyone at the patch: can a group of workers keep out slackers and loners, when
slacking pays? Exact payoffs over 1,350 ecologies, with every effort level and foraging alone as invaders. No simulation.

**Status: NOT PASSED, closed 2026-12-12** ([PREREG.md](PREREG.md), [RESULTS.md](RESULTS.md)). With kinship 0.2 and half of
competition local, 0 of 1,350 ecologies were robust (68 needed). Joint work held in 513, but in 481 of those without the
registered dilemma, mostly because slacking does not pay. `explore.py` holds the analysis made after the verdict.

```
.conda/bin/python -m ecological_models.joint_harvest_screen.screen --out ecological_models/joint_harvest_screen/data/screen
```
