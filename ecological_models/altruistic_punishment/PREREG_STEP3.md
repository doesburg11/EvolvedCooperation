# Altruistic punishment, step 3: births at an energy threshold, pre-registration (2026-12-11)

**Status: written 2026-12-11 after the user's go-ahead ("go ahead with step 3, births at energy threshold"),
before any step-3 code or run. Revised once the same night after a Codex review (gpt-6.1-sol, medium),
before any step-3 run, registered or not: the calibration is now described as a heuristic, the mutation
input as not matched, V1 as a sanity check that also covers the last 200 periods; no parameter, arm or bar
changed.** Steps 1-2: [PREREG.md](PREREG.md), [RESULTS.md](RESULTS.md) section 1 (step 1
replicated; step 2 level 2 not met, 9/20 seeds against 15). Changes after the first registered run only as
disclosed bug fixes, never as parameter changes.

## Why

Step 2 passed types on by imitation of higher payoffs (cultural). PredPreyGrass passes traits on by births.
Step 3 replaces imitation with births at an energy threshold and changes nothing else, to ask whether
punishment with group conflict still holds defectors down when types are inherited. Boyd et al. (2003)
expect their process to work for cultural but not for genetic transmission at realistic migration rates.

## The one new ingredient

Everything as step 2 (grass commons, restraint a_C = 0.25 against over-grazing a_D = 0.45, r = 0.5, errors
e = 0.02, punishment p = 0.8 and k = 0.2 per group size, conflicts at rate ε = 0.015 won with probability
½(1 + G_i − G_j), N = 128 groups of constant size n, 2,000 periods), **except that imitation and
spontaneous mutation are removed and replaced by:**

- Each individual has an energy store E, start uniform on [0, B).
- Each period, after grazing and punishment, E increases by the period's payoff W (the step-2 payoff:
  W0 + 2·a·G − punishment received − punishment paid; W0 = 1 as before, read as income from other food).
  W is positive at all parameters used (asserted), so there is no starvation in this step.
- **Birth:** an individual with E ≥ B gives birth and pays B. The offspring has the parent's type, except
  that with probability μ_b it is one of the two other types (equally likely), and starts with E = 0.
- **Local competition keeps group size constant:** the offspring replaces a uniformly chosen *other* member
  of the parent's group; with probability m = 0.01 it instead disperses and replaces a uniformly chosen
  member of a uniformly chosen other group. All births of a period are decided from the state before any
  replacement and applied in random order (a parent can be replaced by another's offspring in the same
  period; if two offspring draw the same place, the later one keeps it).
- **Conflict:** the losing group becomes a copy of the winner (types and energy stores); grass stays with
  the territory, as in step 2.
- Order per period: grazing and errors, punishment, payoffs, grass update, energy, births, conflict.

### Calibration (fixed in advance from step 2, not tuned; a heuristic, not a demonstrated match)

- **B = 2.5.** Under imitation the defector share x in a group changes per period by about
  x(1 − x)(W_D − W_C)/(W_D + W_C); under births it changes by x(1 − x)(W_D − W_C)/B. With step-2 payoffs
  W_D + W_C is about 2.5-2.7 without punishment (less for a punished defector), so B = 2.5 puts
  within-group selection strength and turnover (about half the group per period) in step 2's range. This
  is a rough guide only: an individual that is replaced loses its stored energy, and two offspring can
  draw the same place, so realised reproduction is not exactly W/B. No other value of B is run.
- **μ_b = 0.02 per birth.** Step 2 had mutation 0.01 per individual per period; at about one birth per two
  periods, 0.02 per birth gives a similar number of mutant births per period. The input into the surviving
  population is lower than step 2's (roughly 0.008 against 0.01 per individual per period, since offspring
  can overwrite each other, and mutation here comes before conflict), and it depends on each type's birth
  rate. So step 3 changes mutation pressure somewhat along with the mode of transmission; a difference
  from step 2 cannot be put down to inheritance alone.
- m = 0.01 is kept so that only the mode of transmission changes. Boyd et al. consider this too low for
  genes between neighbouring human groups; a descriptive arm at m = 0.05 is included.

What is not matched: under imitation a learner in a poor group copied members of richer groups more
readily (payoff-biased spread between groups); under births a disperser replaces a random member whatever
the payoffs. That difference is part of the ingredient.

## Arms (as step 2)

- **P3:** punishment on. **X3 (mechanism off):** p = k = 0.
- **Z3 (descriptive):** punishment on, conflicts decided by a fair coin.
- **N3 (neutral reference, same batch):** a_D = a_C, p = k = 0, coin conflicts: all payoffs equal.

Starts: **common** (all P), **foothold** (group 0 all P, others all D), **allD** (descriptive).

## Grid

- Primary, n = 32: {P3, X3, N3} × {common, foothold}.
- Descriptive: Z3 × {common, foothold} at n = 32; {P3, X3} × allD at n = 32; {P3, X3} × {common, foothold}
  at n = 8 and n = 64; {P3, X3} × common at n = 32 with m = 0.05.
- 20 cells × 20 seeds = 400 runs. Each cell uses its own random streams (seed s of cell number c is
  1000·c + s), so that cells are independent replicates (in step 2, control runs sharing a seed coalesced).

## Outcomes and tests (identical to step 2's, registered before step 2 ran)

Per run: frequencies of C, P, D averaged over periods 1,001-2,000 ("long-run") and over 1,801-2,000 ("end").
D_ref(start) = mean long-run D over the 20 N3 seeds. A run **keeps defectors out** if D ≤ D_ref − 0.1 both
long-run and at the end; it **keeps punishment** if P ≥ 0.25 both long-run and at the end. At n = 8 and 64
and at m = 0.05 the n = 32, m = 0.01 reference is used (descriptive cells).

- **Level 2 (primary), start common, n = 32:** (a) P3: ≥ 15/20 seeds keep defectors out and keep punishment
  (the same seeds); (c) X3 keeps defectors out in ≤ 5/20. **MET** if both. If (a) holds and (c) fails:
  NOT MET under this screen, reported with the difference in mean D, P3 − X3 (unpaired, since cells are
  independent here), its bootstrap 95% interval, and no causal reading from the miss.
- **Level 1 from a foothold (secondary):** P3 keeps defectors out in ≥ 15/20 and X3 in ≤ 5/20. Reported as
  spread from one cooperative group against a neutral reference, not as the fixation criterion of level 1.

**The bar is deliberately unchanged.** Step 2's write-up noted that the bar (0.1 below neutral) may sit
close to the floor set by mutation. Moving it now would be tuning to a seen result, so it stays; a pass is
correspondingly hard, and a second narrow miss will be reported as a miss.

Also reported: the difference in mean D between P3 and X3 with a bootstrap interval (always), mean grass,
realised births per individual per period in every cell, and step 3 next to step 2 cell by cell.

## Validity checks (registered)

- **V1 (sanity check on the neutral reference):** the mean over the 20 N3 seeds of D is within 0.30-0.37
  for both starts, both long-run and over the last 200 periods. If not, the step is **INVALID** (inspected
  once for a bug, fix disclosed, rerun; if still failing, reported as invalid). Passing V1 shows the
  reference is near the three-type balance on average; it is not a proof of stationarity.
- **V2:** realised births per individual per period in P3 common are within 0.35-0.65 (the calibration to
  step 2's turnover holds). Outside that range the verdict stands but is reported as on a different time
  scale from step 2.

## Compute, kill rule, hard stop

Expected about one minute on 30 cores; kill rule as before (projected > 4 h after 32 runs: NO VERDICT
(compute)). No interim check (too short). The runner starts step 3 only if step 1's verdict is REPLICATED.
**Step 3 runs once.** Whatever the outcome, any further step (starvation and variable group size, a
PredPreyGrass port, other parameters) needs a new agreement with the user.

## Predictions (before running)

- Level 2 MET: ~20% (within-group selection is calibrated to step 2, which missed narrowly; random
  dispersal may spread defectors between groups less than payoff-biased copying did, or punishers less).
- Level 1 from a foothold MET: ~12%.
- If level 2 is met here, level 2 in PredPreyGrass after a port: ~8%.

## Known limits

- Constant group size and no starvation: the birth of one individual is the death of another in the same
  group (or, for dispersers, in another). Population regulation by starvation is not in this step.
- W0 = 1 is income that does not depend on grass; grass affects births only through the 2·a·G term.
- Asexual inheritance of a discrete type; no learning.
- Group conflict copies whole groups, as in Boyd et al.; nothing like it exists in PredPreyGrass yet.
