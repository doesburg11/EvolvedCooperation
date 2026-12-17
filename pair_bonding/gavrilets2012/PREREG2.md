# Step 2: can one of two open choices explain why the rebuild is slower than the paper?

Registered 2026-12-17, before any of these runs, with the user's approval (step 1 ended at a hard stop). This is
housekeeping on a rebuild: it can tell the site why the rebuild differs from the paper. It does not test cooperation.

**What was known when this was written.** All results of steps 0 and 1 and the comparison with the paper's figures
([RESULTS.md](RESULTS.md) sections 1 to 4): traits rise more slowly here than in the paper, and arm D (groups of 16,
shift) was missed because of it. The two choices below were picked after seeing that. Of the changed model only unit
tests with very small settings and a timing of 1,000 generations were run; no trait values were looked at.

## The two choices, changed one at a time

| Variant | The paper | The rebuild so far | The change |
| --- | --- | --- | --- |
| `sum` | "two unlinked additive autosomal loci", mutation effects uniform on [−0.05, 0.05] | a trait is the mean of its two gene copies, so a mutation moves the trait by at most 0.025 | a trait is the sum of the two copies, each between 0 and 0.5, so a mutation moves it by at most 0.05. This is the same model as the mean with mutation effects on [−0.10, 0.10], and is run that way |
| `group` | "Male offspring stayed in the native group", "Selection was hard" | each group keeps N of its own sons, whatever the number of sons it produced | the 400 places for groups of sons go to the old groups in proportion to their numbers of sons (a group with 1.3 times the average gets one place or two); the N sons in a place come from one group. So a productive group can split in two and an unproductive one can disappear, and a group with two places draws from all its sons for each of them |

Why `sum` is worth testing: in the paper's Figure S3 the population splits into males at 0, 0.5 and 1. That fits copies
between 0 and 0.5 that are added, and equally copies between 0 and 1 that are averaged, so the figure does not decide it.
Why `group` is worth testing: "hard" selection usually means that groups contribute in proportion to what they produce.
It can also mean only that numbers of offspring are absolute, which the rebuild already does. The paper does not say more.
The rule used here is one way to let groups compete, with splitting and disappearing groups that the paper does not mention. Everything else stays as in step 1.

## Runs

- **Figure 1, arms A to D** as in step 1 (same settings, numbers of generations and seeds 200 to 209), for `sum` and `group`:
  80 runs. The comparison is with the saved runs of step 1.
- **Engine check, Figure S3** (4,000 generations, as in the paper) for `sum`, `group` and the unchanged rebuild (`base`):
  both settings (γ = 0.8 and 0.6), starts at 0.1 and 0.9 (read from the paper's figure; step 0 used 0.2 and 0.8), seeds 100 to
  109, one record per 10 generations: 120 runs.

Run command: `./.conda/bin/python -m pair_bonding.gavrilets2012.variants`. Expected: about 35 minutes for everything, with 20
processes. Too short for an interim check.

## Tests and bars

A variant **meets the repair criteria** if all three are met:

1. **Engine, end state.** In both settings at least 16 of 20 runs have mean p at generation 4,000 inside step 0's bands (0.78 to
   0.90 for γ = 0.8; 0.45 to 0.70 for γ = 0.6).
2. **Figure 1.** Step 1's test R1, unchanged: each of the arms A, B, C and D has at least 8 of 10 seeds that count.
3. **Speed.** For at least 4 of these 6 times, the paper's value lies within the range of the 10 seeds (a run that never gets
   there counts as later than any time), with at least one of the two in each setting (engine, arm B, arm D). In the engine
   check p is not the recorded mean but is worked out from average fertility, for the paper and for the runs alike, because the
   paper's figure shows fertility; it is a little higher than the true mean when males differ.

| Time | Paper | Step 1 and the first engine check |
| --- | --- | --- |
| Engine, γ = 0.8, low start: p above 0.5 | 850 | 2,000 to 3,000 (from 0.2) |
| the same: p above 0.8 | 1,470 | 3,500 to 5,000 (from 0.2) |
| Arm B: f above 0.25 | 20,500 | 24,000 to 40,500 |
| Arm B: f above 0.65 | 31,500 | 35,500 to 56,000 |
| Arm D: f above 0.25 | 26,500 | 54,500 to never |
| Arm D: f above 0.65 | 54,000 | 119,000 to never |

The unchanged rebuild has 0 of 6. The bar is 4 and not 6 because the paper shows one run per setting: if the models were
identical, its value would still fall outside the range of 10 seeds in roughly 2 of 11 cases per time. This is a screen on a few
numbers, not a measured level of agreement: the two times of a setting go together, and a variant with widely spread runs passes more easily.

Reported, not tested: all end values, each time's median divided by the paper's value (below 1 means faster than the paper), and
the three tests for `base`.

## What the outcomes will mean

- **One variant meets all three:** with that choice the rebuild agrees with the paper's figures on these criteria. The choice is then a
  plausible reading of the paper, not shown to be what the paper did, and full agreement is not shown. The registered verdict of
  step 1 (replication not met in full) stays; the site may say that a repair made afterwards met these criteria.
- **Both meet all three:** two different choices can do it, and this check cannot say which one the paper used.
- **Neither:** the cause stays unknown, also if a variant closes part of the gap or overshoots; the numbers are reported.

**Hard stop after this round.** No combination of the two, no other values, no further choices without the user.

## Predictions

`sum` meets all three: about 35%. `group`: about 7%. At least one: about 40%. Basis: the engine check needs a speed-up of about 3 to 4
times, which twice the mutation effect could give, but arm B needs only about 1.5 times, so one change may overshoot there. Hard
selection should matter little, because a group's sons differ in number by only a few percent unless traits differ much between
groups. Chance that the result brings level 1 (cooperation spreading from rare) or level 2 (common cooperation resisting
cheaters) closer: about 0%; it checks a rebuild.

## Review

Codex (gpt-6.1-sol, medium) reviewed this text and the code before any run. No fault in the model code or in the claim that `sum`
equals twice the mutation width. Taken over before the runs: the judge uses values that are not rounded; the engine's p is named as worked
out from fertility; the splitting and disappearing of groups is stated; what a pass means is narrower; and the speed test needs at
least one time in each setting.
