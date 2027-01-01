# Results: social-learning screen

## 1. The registered run (2027-01-01): PASSED, BROAD

Registration: [PREREG.md](PREREG.md), commit 995f3d7. Run once, 329 seconds:

```bash
.conda/bin/python -m ecological_models.social_learning_screen.run
```

Raw output: `data/results.json`; every test in every setting: `data/verdict.json`. There is no cooperation in this
model, so it reaches no level.

**In short.** Individuals that copy first, and try for themselves only if the copied food is poor (C), rose from rare,
left the population 1.0-4.6% larger than the better of the two non-copying controls, and stayed the most common type, in 16 of 18
settings, the primary one included (12 needed for BROAD). With copies shuffled, so that they carry no information, they
did not rise detectably above a neutral marker (18 settings, smallest p 0.014).

| Criterion | Bar | Outcome |
|---|---|---|
| Part A, share of copiers against Rogers' formula | within 0.03 at four rates | met: 0.003-0.013 below |
| Part A, mean fitness against individual learners | within 0.05 b | met: 0.002-0.010 b above |
| No run at the size limit or extinct | 0 | met: 0 of 14,760 |
| Primary, 1. rises from rare | 2x marker and shuffled, p < 0.01 | met: 9.6x |
| Primary, 2. population gains | 1% over the better non-copiers, p < 0.01, both starts | met: 2.7% |
| Primary, 3. holds | C at least half in 18 of 20 runs, both starts, above shuffled | met: 20 and 20 |
| Breadth | 12 of 18 settings | met: 16 |

### All settings

T: steps between changes of the best food (a life lasts 50 steps on average). c: cost of finding out. a: what a wrong
food yields. Gain: population of the evolving mix (the lower of the two starts) against the better of I alone and G
alone. Shares are from the runs started from G. Primary setting in bold.

| T | c | a | Rise against the higher control | Gain | Share C | Share S | Runs held (from G, S) | Tests | S with I, against I alone |
|---|---|---|---|---|---|---|---|---|---|
| 100 | 2 | 0.7 | 3.3x | +1.03% | 91% | 1% | 20, 20 | met | -0.1% |
| 100 | 2 | 0.9 | 2.5x | +0.91% | 86% | 5% | 20, 20 | test 2 missed | -0.1% |
| 100 | 4 | 0.7 | 5.7x | +2.18% | 94% | 2% | 20, 20 | met | -0.0% |
| 100 | 4 | 0.9 | 5.6x | +1.69% | 85% | 10% | 20, 20 | met | +0.6% |
| 100 | 6 | 0.7 | 10.5x | +2.84% | 95% | 2% | 20, 20 | met | -0.3% |
| 100 | 6 | 0.9 | 8.0x | +1.61% | 36% | 58% | 4, 1 | test 3 missed | +2.0% |
| 300 | 2 | 0.7 | 3.6x | +1.47% | 91% | 2% | 20, 20 | met | +0.1% |
| 300 | 2 | 0.9 | 3.4x | +1.26% | 87% | 6% | 20, 20 | met | +0.1% |
| **300** | **4** | **0.7** | 9.6x | +2.74% | 94% | 3% | 20, 20 | met | +0.5% |
| 300 | 4 | 0.9 | 9.0x | +2.47% | 87% | 9% | 20, 20 | met | +0.8% |
| 300 | 6 | 0.7 | 19.3x | +3.94% | 95% | 3% | 20, 20 | met | +0.7% |
| 300 | 6 | 0.9 | 16.9x | +3.61% | 83% | 15% | 20, 20 | met | +1.6% |
| 1000 | 2 | 0.7 | 4.3x | +1.83% | 89% | 6% | 20, 20 | met | +0.5% |
| 1000 | 2 | 0.9 | 4.0x | +1.69% | 81% | 13% | 20, 20 | met | +0.8% |
| 1000 | 4 | 0.7 | 11.3x | +3.30% | 91% | 6% | 20, 20 | met | +1.9% |
| 1000 | 4 | 0.9 | 9.7x | +3.06% | 81% | 16% | 20, 20 | met | +1.9% |
| 1000 | 6 | 0.7 | 21.5x | +4.60% | 92% | 6% | 20, 20 | met | +3.2% |
| 1000 | 6 | 0.9 | 20.3x | +4.29% | 77% | 20% | 20, 20 | met | +3.1% |

### The two settings that missed

- **T 100, c 2, a 0.9:** the gain was 0.91%, just under the 1% bar. Copying saves little where finding out is cheap.
- **T 100, c 6, a 0.9:** C rose from rare, but pure copiers (S), who never find out, became the most common (58%, C 36%).
  Here finding out costs much and a wrong food costs little; a population of S alone was as large as one of C alone
  (959 and 957). The mix was smaller (944), still 1.6% above the better non-copiers.

### Outside the verdict

- **A counterpart of Rogers' result, with births.** With I and S only, S rose in most settings, and the population stayed within 1% of I
  alone in 12 of 18. With slow change or costly learning it was up to 3.2% larger, so "no gain for the population" did
  not hold exactly in this world. Why was not studied.
- **Genes in small steps.** With copying and trying as genes, started from G, the copying gene averaged 0.89-0.95,
  against 0.38-0.45 with copies shuffled.
- **The information in the copies.** The evolving mix was 1.0-4.9% larger than the same mix with copies shuffled.

### Prediction against outcome

| | Forecast | Outcome |
|---|---|---|
| Invalid | 3% | no |
| Primary setting passes | 95% (after a pilot that had shown it) | yes |
| Broad | 65% | yes, 16 of 18 |
| Level 3 later (cooperation rises from a rare start, clearly above a control) | 5% | open |

The first proposal, before any pilot, gave the screen about 70%.

### What it does not show

Nothing about cooperation. Learning happens in youth only, copies are free and taken from a random living individual
(not a neighbour or parent), and the costs are set by hand. Theory pointed this way (Enquist, Eriksson and Ghirlanda
2007), so this is a working building block more than a new finding. That it holds in PredPreyGrass is not shown.

### Review

Codex (gpt-6.3-astra) reviewed the registration and code before the run: no high finding, three medium and five low, all
taken. Its targeted re-review found them fixed and named one remaining point, not changed: an exact tie at the Part A
bar could fail by floating-point rounding. Part A was not near its bar. The wording of this file was reviewed by Codex
(gpt-reserve); its points on the comparison and on Rogers' result are taken.
