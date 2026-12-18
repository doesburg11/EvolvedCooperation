# Rung 18a: prey as agents, screen results (2026-12-02; screens only, nothing registered)

Proposal agreed with the user 2026-12-02 (route: 18a prey agents, 18b ecological benefit, 18c PPG port; each
step screened first; kill rule: if no prey setting coexists, 18a stops). Model: rung 17a2's registered model with the catches
of 8 that fell on random cells replaced by prey agents on the same 50 × 40 grid (at most one prey per cell; grass
implicit as that one-per-cell limit). Each step prey die with probability δ, reproduce into a random empty Moore neighbour cell
with probability β, move to a random empty Moore neighbour cell; a predator on a prey's cell eats it (8 units).
Start: 17a2's main start (10/80/10, grid full), prey on half the cells. Code `probe_prey.py` (patched copies of 17a2's
`generation_sp`, `run_sp` and, for the diagnostic, `spatial_step`); outputs `probe_output.txt`,
`probe_global_output.txt`. Commits 3938a5d, 8af8ca4. 2,000 steps, seeds 0-1, both arms.

## Correction (2026-12-18): two column labels were swapped

The header that `probe_prey.py` printed above the strategy shares read "disc / uncond / defector", but the numbers
under it were the unconditional share, the discriminator share and the defector share, in that order (the model
stores discriminators in column 2 and unconditional helpers in column 3 of its gene statistics, and the probe printed
column 3 first, as rung 17b's probe does under the right header). So this file said "all unconditional" where the
populations were all discriminators. Found in a check of the website's unregistered statements. Checked by running
again the eleven runs that lasted 2,000 steps and classifying the final genes directly: the saved rows were
reproduced, and in all seven runs with real reputations every living predator was a discriminator (mean b at most
0.003; none unconditional, none defector). The numbers in the raw output are unchanged; its header is corrected. The
mean g columns were never affected. The text below is the corrected text.

## Results

**Certain catches** (60-step test, β 0.6, δ 0.02): predators ate 1,243 prey in step 0, no prey were left by step 10, and the predators were extinct at step 26.
With the grid full, every prey sits under a predator. Agreed change: a catch succeeds with probability p_catch
(otherwise the prey escapes and stays).

**Screen 1** (δ 0.02; p_catch × β):

| p_catch, β | Test arm | Shuffled arm |
| --- | --- | --- |
| 0.1, 0.3 | both runs extinct (steps 27, 39) | 2 runs extinct (steps 420, 1,569) |
| 0.3, 0.3 | 1 run extinct, 1 run ~914 predators | both runs extinct (steps 154, 180) |
| 0.1, 0.9 | full grid, ~181 prey eaten per step; mean g 1.0; all discriminators | full grid; mean g 0.88-1.0; all discriminators |
| 0.3, 0.9 | full grid, ~345 prey eaten per step; all discriminators | ~1,270 predators; mean g 0.47; discriminators ~0.48, defectors ~0.52 |

Persistent coexistence occurred in the β = 0.9 settings and in one β = 0.3, p_catch = 0.3 test run (late mean
about 914 predators). In every coexisting test run the late discriminator share was 0.999 to 1.000 and unconditional
helpers had practically disappeared, as in rung 17a2. Among surviving shuffled runs mean g stayed high at
p_catch 0.1 (0.88-1.0, no defectors) and about half of the population were defectors at p_catch 0.3, with about
a third fewer predators (rung 17a2: shuffled 0/100).

**Diagnostic screen** (hard stop agreed): the two coexisting settings with every offspring placed on a uniformly random empty cell, to check
whether local relatedness explains the result.

| p_catch, β 0.9 | Test arm | Shuffled arm |
| --- | --- | --- |
| 0.1 | both runs extinct (steps 17, 20) | both runs extinct (step 20) |
| 0.3 | full grid, mean g 1.0, all discriminators | both runs extinct (steps 48, 54) |

## Reading (hedged)

In these screens coexistence needed escape and was common only with fast prey births (one slower-birth test run
also survived). In every coexisting test run, with local or global birth placement, discriminators made up 99.9 to
100% of the population late in the run. The shuffled control was mixed. At p_catch 0.1 (local births) mean g stayed
high (0.88 and 1.00, against 1.00 in the test arm), with no defectors, so real and shuffled reputations hardly differed there. At
p_catch 0.3 (local births) it ended with about half defectors and about 1,270 predators against 2,000: a difference in
the direction the ladder tests. With global birth placement all shuffled runs went extinct early, before a late
strategy composition could be measured; the test arm filled the grid at p_catch 0.3 and went extinct early at 0.1.
Why mean g stayed high with shuffled reputations at p_catch 0.1 was not tested. (Removed 2026-12-18: a possible explanation for
unconditional helpers dominating, which they did not.) Two seeds per cell; these screens cannot estimate rates.

## Outcome

**Stopped at the screen (hard stop).** No registered run. The reason recorded on 2026-12-02 was that living prey did not
preserve the discriminator-versus-shuffled contrast the ladder tests. With the labels corrected (2026-12-18) that holds
in one of the two coexisting prey settings (p_catch 0.1) and not in the other (p_catch 0.3), so the reason was stated too
broadly. The stop and the closing of the ladder are the user's decisions and are unchanged by this correction. At that stop (2026-12-02): rungs 18b and 18c not started, the PPG port needing a new decision by the user. What followed (18b's calculation, the PPG screens, the closing of the ladder) is in `../RESULTS.md`.
