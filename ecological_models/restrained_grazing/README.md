# Restrained grazing (Pepper & Smuts 2000)

**Status (2026-12-12): step 1 REPLICATED; step 2 (goal test) needs the user's approval.** Details:
[RESULTS.md](RESULTS.md); pre-registration: [PREREG.md](PREREG.md).

## Question

Foragers graze plants that regrow logistically. Restrained foragers take half a plant, unrestrained ones 99%. Inside
a patch the unrestrained eat more and out-reproduce the restrained, a commons dilemma. Pepper & Smuts (2000) report
that when food comes in small, well-separated patches, restraint spreads to fixation anyway, through selection
between patches: over-grazed patches are exhausted and abandoned, restrained patches keep producing. It also spread
when offspring were placed at random, so without kin staying together. The mechanism needs only movement, energy,
starvation and births, which PredPreyGrass has; no group conflict and no assumed benefit-to-cost ratio.

## Model

A torus grid of plants (logistic growth, r = 0.2, maximum 10) in square patches of width w separated by gaps g.
40 foragers (20 of each type) move to the largest adjacent plant if their harvest there covers the metabolic cost
of 2, otherwise to a random free neighbour; they eat, pay the cost, give birth above 100 energy (50 to the
offspring, placed in the nearest free cell or, in the random-placement arm, anywhere) and die at 0. Rules the
source leaves open are fixed in PREREG.md (R1-R9). Sources: Pepper's workshop summary
(https://web.pdx.edu/~jeff/group_sel_workshop/pepper.pdf) of Pepper & Smuts (2000) in Kohler & Gumerman (eds.),
*Dynamics in Human and Primate Societies*; Pepper & Smuts (2002), *Am. Nat.* 160:205-213.

## Results (short)

- Step 1 (replication, 10 seeds per cell): the paper's Tables 2 and 3 were reproduced: restraint fixed in 23 of the
  paper's 23 fixed cells with offspring next to the parent and in 16 of 16 with offspring placed at random, and was
  lost in 59 of 61 and 67 of 68 of the paper's lost cells. In a uniform world restraint was lost in every run that
  did not go extinct.
- In most cells where restraint fixed, over-grazers on their own also died out. In 5 cells (offspring next to the
  parent) and 9 cells (placed at random) restraint fixed while pure over-grazer populations persisted; those are
  the candidate cells for a goal test. Step 1 reproduces frequency patterns only; the between-patch selection the
  paper reports (its Price decomposition) was not measured.

## Run

```bash
.conda/bin/python -m pytest -q ecological_models/restrained_grazing/tests
.conda/bin/python -m ecological_models.restrained_grazing.run step1 --out <new dir>
```

About half a minute on 30 cores.
