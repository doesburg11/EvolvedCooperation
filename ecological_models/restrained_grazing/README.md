# Restrained grazing (Pepper & Smuts 2000)

**Status (2026-12-12): step 1 REPLICATED; step 2 (over-grazers arising by mutation): level 2 MET and level 1 MET**
in the registered cell, with offspring next to the parent and placed at random. A post-hoc check (not registered)
leaves open whether restraint has a lasting cost to the individual. **Step 3 (dilemma test): SHORT_RUN_TEMPTATION
in both placements**: within-patch selection favours over-grazers over short windows, but switching to over-grazing
lowers the forager's own lifetime offspring (by 0.6-0.8), so on these small patches restraint pays the individual
over its life: closer to the easy case than to a dilemma solved by a mechanism. **Step 4: LEVEL 2 WITH A DILEMMA MET in one setting**
(patch width 5, gap 6, offspring next to the parent): over-grazing pays the individual over its life and costs its
patch-mates, yet rare over-grazers are selected out. Level 1 with a dilemma (costly restraint spreading from rare) not
met: restraint pays a rare restrainer. The band of such settings is narrow. **Step 5 limits this: over-grazers taking 60-90% instead
of 99% invade and take over (20 of 20 runs each), so restraint at 50% is not stable**; left to evolve, the harvest rate
settles at about 86%. What kept the 99% type out needed offspring to stay in their parent's patch. Details:
[RESULTS.md](RESULTS.md); pre-registrations: [PREREG.md](PREREG.md), [PREREG_STEP2.md](PREREG_STEP2.md), [PREREG_STEP3.md](PREREG_STEP3.md),
[PREREG_STEP4.md](PREREG_STEP4.md), [PREREG_STEP5.md](PREREG_STEP5.md).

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

- Step 2 (patch width 4, gap 5; mutation 0.01 per birth): 2,000 single over-grazers introduced into restrained
  populations all died out (a label-only neutral mutant fixed 18 times); with wide patches they fixed 98% of the
  time (the mechanism-off control). A single restrainer introduced among over-grazers fixed 42% of the time
  (neutral 5%); 26% with random placement. Under recurrent mutation over-grazers stayed at about 1% in 20 of 20 runs
  from both starts. Post hoc (not registered): an over-grazer has more offspring than its restrained patch-mates in
  its first few hundred steps; by step 1,000 the edge is smaller or reversed, depending on offspring placement.
  Whether restraint has a lasting individual cost was not measured.
- Step 3 (registered dilemma test, same cell): Price decomposition over 10-step windows: within patches +0.12
  (random placement +0.30) for over-grazers, between patches −0.23 (−0.60). Lifetime: a forager switched to
  over-grazing had 0.60 (0.78) fewer offspring than the same forager unswitched; a forager among over-grazers gained
  about 1.0 by switching to restraint; in wide patches over-grazing paid (+3.2, +4.8). Verdict SHORT_RUN_TEMPTATION.
- Step 4 (map of 80 settings, then confirmation of two on fresh seeds): over-grazing posed a dilemma in 57 settings;
  restraint was kept in 4 of them, and in 2 of those over-grazers could also live alone. Confirmed: at width 5, gap 6,
  a switch to over-grazing brought +0.64 lifetime offspring and cost patch-mates 0.78, yet 0 of 6,000 single
  over-grazers fixed (neutral 39; wide-patch control 98%) and they stayed at about 6% under mutation in 20 of 20 runs.
  The second candidate (random placement) failed: over-grazers persisted as a minority.
- Step 5 (same setting): with newborns swapped between patches the 99% over-grazer fixed 82% of the time, with the same
  swap within patches 0%. Over-grazers taking 60, 70, 80 or 90% fixed 92-95% of the time with offspring near the
  parent, and over-grazing paid them 2.8-4.1 lifetime offspring.

## Run

```bash
.conda/bin/python -m pytest -q ecological_models/restrained_grazing/tests
.conda/bin/python -m ecological_models.restrained_grazing.run step1 --out <new dir>
.conda/bin/python -m ecological_models.restrained_grazing.run step2 --out <new dir>
.conda/bin/python -m ecological_models.restrained_grazing.analysis.within_patch   # post-hoc, reads data/step2
.conda/bin/python -m ecological_models.restrained_grazing.dilemma --out <new dir>     # step 3
.conda/bin/python -m ecological_models.restrained_grazing.costly map --out <new dir>   # step 4, stage A
.conda/bin/python -m ecological_models.restrained_grazing.costly confirm --map <map dir> --out <new dir>   # stage B
.conda/bin/python -m ecological_models.restrained_grazing.cause --out <new dir>   # step 5
```

Steps 1-3 take under five minutes each on 30 cores; step 4 took 45 minutes on 16.
