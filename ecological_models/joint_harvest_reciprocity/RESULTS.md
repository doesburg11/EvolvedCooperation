# Results: joint harvest with work that depends on the partner's last act

## 1. Verdict (2026-12-13): NOT PASSED, closed

**None of the 414 ecologies was robust (83 needed), and none was GOOD even in a single variant.** Work was not kept in any of the 16,560 memory runs.
Level 2 on paper (once cooperation is common, rare slackers are selected out) is not met. Level 1 on paper (cooperation spreads from rare and lasts while
slackers keep arising) is not met either: 0 of 414, and work was kept in none of the 16,560 runs from rare.

Registered in [PREREG.md](PREREG.md) (commit 7b1b874). Run 2026-12-13, 12:42 to 14:10, 28 workers, no interim look:

```
.conda/bin/python -m ecological_models.joint_harvest_reciprocity.screen --out ecological_models/joint_harvest_reciprocity/data/screen
```

Raw output: `data/screen/` (`results.jsonl.gz`, `rows.json`, `verdict.json`). The numbers below that are not in `verdict.json` come from `explore.py`,
written after the verdict; it also recomputes the verdict from the saved runs, with the same outcome.

### Against the registered criteria

| Criterion | Result |
| --- | --- |
| Mean effort at least 0.75 e\* in 90% of generations | 0 of 16,560 memory runs; the best run managed 44% of generations, the median run none |
| Every slacker would lose, at 90% of 25 moments | 978 runs |
| Idling tempts at the effort people show, at 90% of the moments | 0 runs; the best managed 60% |
| All three in one run (work kept) | 0 runs |
| Work lost with shuffled memory, at least 8 of 10 runs | in all four variants in 366 of 414 ecologies |
| Robust ecologies | 0 (83 needed) |

The bar on steadiness does not explain the miss: averaged over the judged half, effort never exceeded 0.715 e\* in any memory run.

### What happened instead (reported, not judged)

Mean effort as a share of e\*, the best effort for a pair:

| Rounds together | Errors | Memory | Shuffled memory | From rare |
| --- | --- | --- | --- | --- |
| 2 | 2% | 0.115 | 0.083 | 0.102 |
| 2 | 10% | 0.091 | 0.077 | 0.087 |
| 5 | 2% | 0.153 | 0.082 | 0.133 |
| 5 | 10% | 0.110 | 0.076 | 0.099 |
| 20 | 2% | 0.191 | 0.082 | 0.171 |
| 20 | 10% | 0.123 | 0.076 | 0.112 |

- **Work collapsed early.** All populations started at e\*; over the first tenth of the run mean effort was already 0.21 e\*, at the end 0.13.
- **Memory of the partner went with more work, but far too little.** Effort was more than 0.1 e\* above the shuffled control in 60 of 414 ecologies, and more
  than 0.25 e\* above it in 32; mostly with long partnerships and few errors.
- **Where memory did keep some work, the dilemma was mostly gone.** In 711 runs (59 ecologies) effort stayed at 0.5 e\* or more with memory and was lost when shuffled. There
  effort averaged 0.58 e\*, and at that level the registered dilemma condition held at only 0.5% of the moments checked.
- **Forgiveness** averaged 0.41 over all memory runs and 0.80 in those 711, against 0.33 at the start; **demand** averaged 0.66 e\*, against 1 at the
  start. This fits the registered expectation that the conditions people set loosen while others work, but the order of events within a run was not recorded, so
  it is not shown.

**Small deviation in the dilemma check** (found by Codex after the run): the code rounds the mean effort to the nearest of the 11 levels, while PREREG.md
reads as the exact mean. The shares of moments with a dilemma are therefore approximate. The verdict cannot change: no run met the effort criterion.

### Why the scoping looked better

The scoping (joint_harvest_partner_choice, RESULTS.md section 2) asked whether fixed residents who demand full work hold off slackers; they did in 47 to 49
of 53 settings. Here the residents' own demand and forgiveness could change, and idling had to pay clearly. The two differ in more than one
way, so this does not isolate which difference matters.

### Prediction against outcome

| | Predicted | Outcome |
| --- | --- | --- |
| PASSED | ~20% (told to the user first: ~40%) | not passed, 0 of 83 needed |
| Level 1 on paper | ~8% | not met |

Too optimistic again: the scoping with fixed residents was given too much weight.

### Decision (as registered)

Joint harvest with this mechanism is closed. No retuning of the grid or the bars, and no step towards PredPreyGrass. Reopening needs the user's approval.

### Limits

Random pairs, no space, kin, energy stores or starvation; memory of one round; population 200 with mutation 0.01 per child. Other population sizes, mutation rates or
richer strategies were not tried, so this says nothing about reciprocity in general.

## 2. Why it collapsed: the diagnostic (2026-12-13)

**Why this round:** fixed residents held off slackers, evolving ones did not, and section 1 could not say why. Approved by the user ("Do both"), fixed beforehand in
[DIAGNOSTIC.md](DIAGNOSTIC.md). It explains the failure; the verdict of section 1 stands.

**Reading: only both.** Only freezing both demand (how much work a partner must do) and forgiveness met the bar. 241 settings in which the starting
population keeps out every slacker, two kinds of mutation, 10 seeds: 4,820 runs per arm.

| What was frozen | Runs in which work lasted | Gain over nothing frozen (95% interval) |
| --- | --- | --- |
| nothing | 0% | |
| demand | 0.2% | 0.2 points (0.1 to 0.4) |
| forgiveness | 0% | 0 |
| both | 63% | 63 points (58 to 68) |

- **Either one evolving was enough to lose work**, in nearly every run. That is what "only both" means: each is a separate way to fail.
- **It went fast:** with nothing frozen, effort first fell below 0.75 e\* after a median of 226 generations, and in every run.
- **Order of events:** 1,176 of the 4,820 runs collapsed within 50 generations, nearly all (1,169) before half of the population had loosened. Of the 3,644 later collapses, 2,952
  (81%) came after it had. So a loosened majority usually came first, but was not needed. Fifty generations before these later collapses demand averaged 0.86 e\* and forgiveness 0.50,
  against 1 and 0.33 at the start.
- **Freezing both was not always enough:** work lasted in 80 to 94% of runs with few errors and partnerships of 5 or 20 rounds, about half with 2 rounds, and 0 to 5% with 20 rounds
  and 10% errors, although the starting population kept out every slacker there too.

**What it shows and what not.** The arms differ only in which traits can evolve, so within this model the evolution of the conditions people set is what removes lasting work in most of these settings.
They do not show who invades. A likely reading: while nearly everybody works, strict and lenient partners earn almost the same, and lenient ones lose less after a failed
round, so strictness is not kept up by selection; that was not tested.

**Meaning for the goal.** In these settings, chosen because the start keeps out every slacker, that was not enough once demand or forgiveness could evolve. This is consistent with
conditional work needing something that keeps partners strict; neither that remedy nor level 2 (once cooperation is common, rare defectors are selected out) was tested here.

Run 15:41 to 15:48, `data/diagnostic/` (`summary.json`, `results.jsonl.gz`):

```
.conda/bin/python -m ecological_models.joint_harvest_reciprocity.diagnose --out ecological_models/joint_harvest_reciprocity/data/diagnostic
```

| Prediction | Chance | Outcome |
| --- | --- | --- |
| One clear cause (demand or forgiveness alone) | ~50% (the user was told ~65%) | no: both matter |

## 3. How large was the benefit? (2026-12-13, calculated afterwards)

At e\*, working instead of idling next to a worker is worth 1.5 to 27 times its cost to the partner (median 4.4), and at least 3 times in 48 of the 69 settings (`explore.py`). So work was
lost although the benefit at e\* was mostly as large as the threefold benefit assumed on the reciprocity ladders. The ratio at the lower efforts that populations reached was not calculated; there the
dilemma itself was mostly gone (section 1). Used in the comparison on the site
([evidence so far](https://github.com/doesburg11/human-cooperation-site/blob/main/docs/evidence-so-far.md), "What wore the protection away").
