# Rung 18a: prey as agents, screen results (2026-12-02; screens only, nothing registered)

Proposal agreed with the user 2026-12-02 (route: 18a prey agents, 18b ecological benefit, 18c PPG port; each
step screened first; kill rule: if no prey setting coexists, 18a stops). Model: rung 17a2's registered model with the catches
of 8 that fell on random cells replaced by prey agents on the same 50 × 40 grid (at most one prey per cell; grass
implicit as that one-per-cell limit). Each step prey die with probability δ, reproduce into a random empty Moore neighbour cell
with probability β, move to a random empty Moore neighbour cell; a predator on a prey's cell eats it (8 units).
Start: 17a2's main start (10/80/10, grid full), prey on half the cells. Code `probe_prey.py` (patched copies of 17a2's
`generation_sp`, `run_sp` and, for the diagnostic, `spatial_step`); outputs `probe_output.txt`,
`probe_global_output.txt`. Commits 3938a5d, 8af8ca4. 2,000 steps, seeds 0-1, both arms.

## Results

**Certain catches** (60-step test, β 0.6, δ 0.02): predators ate 1,243 prey in step 0, no prey were left by step 10, and the predators were extinct at step 26.
With the grid full, every prey sits under a predator. Agreed change: a catch succeeds with probability p_catch
(otherwise the prey escapes and stays).

**Screen 1** (δ 0.02; p_catch × β):

| p_catch, β | Test arm | Shuffled arm |
| --- | --- | --- |
| 0.1, 0.3 | both runs extinct (steps 27, 39) | 2 runs extinct (steps 420, 1,569) |
| 0.3, 0.3 | 1 run extinct, 1 run ~914 predators | both runs extinct (steps 154, 180) |
| 0.1, 0.9 | full grid, ~181 prey eaten per step; mean g 1.0; all unconditional | full grid; mean g 0.88-1.0; all unconditional |
| 0.3, 0.9 | full grid, ~345 prey eaten per step; all unconditional | ~1,270 predators; mean g 0.47; unconditional ~0.48, defectors ~0.52 |

Persistent coexistence occurred in the β = 0.9 settings and in one β = 0.3, p_catch = 0.3 test run (late mean
about 914 predators). In every coexisting test run the late discriminator share was zero and unconditional helpers
dominated; among surviving shuffled runs helping did not collapse (rung 17a2: shuffled 0/100).

**Diagnostic screen** (hard stop agreed): the two coexisting settings with every offspring placed on a uniformly random empty cell, to check
whether local relatedness explains the result.

| p_catch, β 0.9 | Test arm | Shuffled arm |
| --- | --- | --- |
| 0.1 | both runs extinct (steps 17, 20) | both runs extinct (step 20) |
| 0.3 | full grid, mean g 1.0, all unconditional | both runs extinct (steps 48, 54) |

## Reading (hedged)

In these screens coexistence needed escape and was common only with fast prey births (one slower-birth test run
also survived). In every coexisting test run, with local or global birth placement, late discriminators were absent and
unconditional helpers dominated. Global placement did not restore discriminators in the surviving test condition, so
these screens do not support local relatedness as a sufficient explanation. With global birth placement all shuffled
runs went extinct early, before a late strategy composition could be measured. One possible
explanation, not tested: if nearly everyone is seen as good, help to those seen as bad (b) is rarely expressed and
can drift, or helping everyone pays for itself under limited food. Two seeds per cell; these screens cannot estimate rates.

## Outcome

**Stopped at the screen (hard stop).** No registered run. In this model, living prey did not preserve the discriminator-versus-shuffled
contrast the ladder tests. Rungs 18b and 18c are not started; the PPG port needs a new decision by the user.
