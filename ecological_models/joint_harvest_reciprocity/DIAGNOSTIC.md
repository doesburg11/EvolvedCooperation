# Why did conditional work collapse? A diagnostic, fixed before its run

**Status: fixed 2026-12-13, before any run.** Approved by the user on 2026-12-13 ("Do both"). The screen's verdict (NOT PASSED, [RESULTS.md](RESULTS.md) section 1)
stands whatever comes out: this explains a failure, it is not a new attempt.

- **Goal:** the second half of the project's question: if cooperation does not emerge, why not? Not level 2 (once cooperation is common, rare defectors are selected out).
- **Why:** residents with fixed traits held off slackers in the scoping; evolving ones did not in the screen. Demand (how much work a partner must do) and
  forgiveness both loosened on average, but whether that let slackers in was not shown.
- **Chance:** one clear cause (outcome 1 or 2 below) ~50% (the user was told ~65%); that it leads to level 2 ~5%.

## Design

- **Settings:** the ecologies of the screen in which the starting population (everybody works e\*, demands e\*, works first and after work, forgives 1 in 3) keeps out
  every slacker: none of the 1,936 types realizing at most 0.75 of its effort earns at least as much. These are 241 of 414, found by calculation without evolution.
- **Arms (2 × 2):** demand can mutate or is frozen at e\*; forgiveness can mutate or is frozen at 1 in 3. A mutation that hits a frozen trait does nothing, so the
  other traits mutate at the same rate in all arms. All else as in the screen's memory runs.
- **Runs:** both kinds of mutation (step, any), no income from elsewhere (base 0), 10 seeds, 20,000 generations.
- **Held:** mean realized effort at least 0.75 e\* in at least 90% of the last 10,000 generations.
- **Measure:** the share of runs held, per arm, over all settings. Intervals (95%) by resampling the (k, h, c) settings.

## Reading, fixed in advance

"Helps" means: the share held is at least 50 percentage points above the arm with everything free (lower end of the interval above 25 points).

1. **Demand:** freezing demand alone helps, forgiveness alone does not.
2. **Forgiveness:** the reverse.
3. **Either:** each alone helps.
4. **Only both:** neither alone helps, both together do.
5. **Bar not met:** not even both help by this much. That does not show another cause; the measured gains are reported as they are.

The arms show what restricting a trait's evolution does to work. They do not measure who invades, and a frozen trait is also frozen in would-be slackers, so
"demand" means: work lasts when demand cannot evolve.


**Order of events**, in the arm with everything free: in each run that collapses (effort below 0.75 e\* for the first time), had more than half of the population loosened (demand
below e\* or forgiveness above 1 in 3) at some earlier generation? Reported with the mean demand and forgiveness 50 generations before the collapse (runs that collapse
before generation 50 are counted apart and left out of these means). Order alone does not show a cause; the arms do.

```
.conda/bin/python -m ecological_models.joint_harvest_reciprocity.diagnose --out ecological_models/joint_harvest_reciprocity/data/diagnostic
```
