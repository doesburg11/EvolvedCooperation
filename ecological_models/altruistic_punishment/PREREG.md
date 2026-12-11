# Altruistic punishment and group selection: steps 1-2, pre-registration (2026-12-11)

**Status: written 2026-12-11 after the user's go-ahead for steps 1 and 2 of the punishment line
("go ahead with the punishment line, steps 1-2"). Revised once the same evening after a Codex review
(gpt-6.1-sol, medium), before any registered run: a same-batch neutral reference arm and a defector bar
relative to it (the old "cooperation ≥ 0.5" bar sat below the 2/3 that neutral drift gives with three
types), persistence in the last 200 periods, joint counting of the level-2 conditions, an R1 margin, step 2
gated on step 1's verdict, neutral wording when the control fails. Before the review, three single-seed
timing runs were made (n = 32 and 128 step 1, n = 32 step 2 common); no parameter was changed after them.**
Changes after the first registered run are allowed only as disclosed bug fixes (section "Bug rule"), never
as parameter changes.

## Why

Goal (PredPreyGrass/CLAUDE.md section 1): cooperation among predators (humans) that persists while
defectors keep arising (level 2), ideally spreading from rare (level 1). Punishment is the main human
mechanism not yet tried anywhere in this project. The ecological group-selection model in this repo
collapses under a within-group public good "without punishment, reputation, or reciprocity"
(`nowak_mechanisms/group_selection/README.md`, Finding 3). The three sharing screens failed because energy
given is worth about as much to giver as to receiver; punishment transfers nothing, it lowers what
defection pays, and it is cheap exactly when defectors are rare (Boyd, Gintis, Bowles & Richerson 2003,
*PNAS* 100:3531, in the HBP Dropbox collection). Its built-in cheater is the second-order free rider (a
contributor who never pays to punish), the "cheater of the mechanism itself" the goal asks for.

## Step 1: replicate Boyd et al. (2003), base model

### Model (`model.py`, numpy, one process per run)

- N = 128 groups of constant size n. Three types: contributor C, defector D, punisher P.
- Each period, in this order (as in the paper):
  1. **Stage 1.** C and P cooperate with probability 1 − e, else defect; D always defects. Cooperating
     costs c.
  2. **Stage 2.** Each P punishes every *other* member of its group who defected in stage 1: each
     punishment lowers the target's payoff by p/n and costs the punisher k/n.
  3. **Payoff** W_i = W0 − c·[i cooperated] − (p/n)·(punishers in group other than i)·[i defected]
     − (k/n)·(defectors in group other than i)·[i is P]. **W0 = 1** (not given in the paper; needed
     because imitation uses W_j/(W_i + W_j); with W0 = 1 all payoffs stay positive at the parameters
     used, which the code asserts).
  4. **Imitation (synchronous).** Each individual i draws a model j: with probability 1 − m a uniformly
     chosen other member of its own group, with probability m a uniform member of a uniformly chosen other
     group. i adopts j's type with probability W_j/(W_i + W_j). All draws use the types before imitation.
  5. **Conflict.** Groups are paired by a uniform random perfect matching. Each pair fights with
     probability ε; group i beats j with probability ½(1 + d_j − d_i), d = frequency of type D in the
     group (after imitation). The loser's members are replaced by a copy of the winner's types.
  6. **Mutation.** Each individual with probability μ switches to one of the two other types (equally
     likely).
- Base parameters (paper): c = k = 0.2, p = 0.8, e = 0.02, m = 0.01, μ = 0.01, ε = 0.015, 2,000
  periods. Start: group 0 all P, groups 1-127 all D.
- **Outcome:** long-run cooperation = mean over periods 1,001-2,000 of the population frequency of C + P
  (the paper's measure: types, not acts). Also recorded: frequencies of C, P, D per period (saved every
  10 periods), long-run mean of each.

### Grid

- Arm PUN (p = 0.8, k = 0.2) and arm NOPUN (p = k = 0; P then behaves exactly as C).
- n ∈ {4, 8, 16, 32, 64, 128}.
- 20 seeds per cell (seeds 0-19). Plus descriptive arm FIX at n = 32 only: punishers pay a fixed cost
  c = 0.2 per period whatever the number of defectors (paper Fig. 4), still impose p/n per punishment.
- 2 × 6 × 20 + 20 = 260 runs.

### Replication criteria (registered; on means over the 20 seeds)

- **R1 (group selection alone works only in small groups):** NOPUN cooperation at n = 4 exceeds NOPUN at
  n = 32 by at least 0.1, and NOPUN cooperation is ≤ 0.3 at each of n = 32, 64, 128.
- **R2 (punishment extends it to larger groups):** PUN cooperation ≥ 0.5 at n = 32 and at n = 64, and at
  each of those n at least 0.3 above NOPUN.
- Descriptive: full curves next to the paper's Fig. 1 (read qualitatively, the paper gives no table);
  FIX at n = 32 next to PUN (paper: fixed costs remove the effect).

**Step-1 verdict:** REPLICATED if R1 and R2 hold. Otherwise NOT REPLICATED after the bug rule; step 2 is
then not run and the line stops at step 1 (reported).

## Step 2: one new ingredient, a grass commons

Everything as in step 1 except that **the cost of cooperating and the outcome of conflicts come from a
regrowing grass patch per group** instead of a fixed c and the defector count. Transmission stays
payoff-biased imitation (cultural). This is the commons the project has never tested with grazing.
Energy-threshold births are **not** in this step (one ingredient per rung); they would be step 3, which
needs the user's approval.

### Model changes

- Each group g has grass G_g ∈ [0, 1] (grass per capita; patch capacity scales with n), start G_g = 1.
- Stage 1 becomes grazing: an individual that cooperates grazes with restraint at rate a_C = 0.25, one
  that defects (D always; C and P with probability e) at a_D = 0.45. Its harvest is h_i = a_i·G_g/n.
- Payoff W_i = W0 + 2n·h_i − punishment terms (stage 2 unchanged, p and k as in step 1, punishing every
  other member that over-grazed). There is no separate c: the cost of restraint is the harvest foregone,
  2(a_D − a_C)·G_g = 0.4·G_g.
- Grass update after grazing: G_g ← clip(G_g + r·G_g·(1 − G_g) − ā_g·G_g, 0, 1), r = 0.5, ā_g the
  group's mean grazing rate this period.
- **Calibration (fixed in advance, not tuned):** a_C = r/2 is the maximum sustainable yield; a_D = 0.9r.
  Equilibrium grass: all-restraint 0.5, all-over-grazing 0.1. The factor 2n makes a lone defector's
  gain in an all-restraint group at equilibrium exactly c = 0.2 (2·0.2·0.5), matching step 1. Per-capita
  payoff from grass: all-restraint group 0.25, all-over-grazing group 0.09. So restraint is a real
  commons dilemma: it raises the group's harvest but within the group over-grazers always earn more
  (by 0.4·G).
- Conflict: group i beats j with probability ½(1 + G_i − G_j) (the group with the better pasture is
  stronger), G after this period's update. The loser's members are replaced by a copy of the winner's
  types; the loser's patch keeps its grass (the territory changes hands, not the grass).
- Imitation, mutation, e, m, μ, ε, N, periods: as in step 1.

### Arms

- **P2:** punishment on (p = 0.8, k = 0.2).
- **X2 (mechanism off):** p = k = 0, everything else identical (same invaders arise).
- **Z2 (descriptive):** punishment on, conflict winner by a fair coin (group selection off).
- **N2 (neutral reference, same batch):** a_D = a_C = 0.25 (over-grazing identical to restraint), p = k = 0,
  conflict by a fair coin. All payoffs are equal, so type frequencies drift under mutation, imitation and
  conflict only. With three types and symmetric mutation, drift alone drives the defector share towards
  1/3 (cooperation towards 2/3), which is why the bars below are set relative to N2, not at 0.5.

### Starts

- **common:** every group all P (level 2: invaders D and C keep arising by mutation and immigration).
- **foothold:** group 0 all P, others all D (Boyd's start; a single cooperative group, 1/128 of the
  population; level 1 *from a foothold*, not from scattered mutants).
- **allD** (descriptive): every group all D.

### Grid

- Primary n = 32. Descriptive n ∈ {8, 64}.
- Primary cells: {P2, X2, N2} × {common, foothold} at n = 32, 20 seeds each.
- Descriptive cells: Z2 at n = 32 × {common, foothold}; allD × {P2, X2} at n = 32; {P2, X2} × {common,
  foothold} at n = 8 and n = 64. 20 seeds each. At n = 8 and 64 the defector bar uses the n = 32 reference.
- 18 cells × 20 seeds = 360 runs.

### Outcomes per run

Long-run cooperation (mean of C + P frequency, periods 1,001-2,000), long-run P, C and D frequency,
long-run mean G; the same over the last 200 periods (1,801-2,000, "end").

**Neutral reference** D_ref(start) = mean over the 20 N2 seeds of long-run D frequency, per start.

A run **keeps defectors out** if its D frequency is ≤ D_ref − 0.1 both long-run and at the end (defectors
below what drift alone gives, so selected against, and not collapsing late in the window). A run **keeps
punishment** if its P frequency is ≥ 0.25 both long-run and at the end.

### Tests (registered, n = 32)

- **Level 2 (primary), start common:**
  - (a) P2: ≥ 15/20 seeds both keep defectors out and keep punishment (the same seeds; second-order free
    riders C may drift up, as the paper expects, but must not let defectors back in);
  - (c) X2 keeps defectors out in ≤ 5/20 seeds (with the mechanism off, the same invaders take over).
  - **MET** if (a) and (c) hold. If (a) holds but (c) fails: **NOT MET under this screen** (the control also
    keeps defectors out in k/20 seeds); the paired difference in mean D frequency, P2 − X2, with a
    bootstrap 95% interval over seeds, is reported, and no causal reading either way is drawn from the miss.
- **Level 1 from a foothold (secondary), start foothold:** P2 keeps defectors out in ≥ 15/20 seeds and X2 in
  ≤ 5/20. Reported as "spread from one cooperative group, against a neutral reference", never as spread from
  rare mutants, and not as the fixation criterion (rho_C > 1/N) of level 1, which this screen does not
  measure.

"Level 2 MET" here means maintenance against continually arising defectors and second-order free riders in
this model; it is not a formal ESS analysis.

## Bug rule

If a step-1 criterion fails, the code is inspected once against the paper's text for a bug. Any fix is
disclosed in RESULTS.md with the failing numbers, and the whole step is rerun. No parameter in this file
changes. Step 2 runs once, and the runner refuses to start it unless step 1's verdict file says REPLICATED.

## Compute and kill rule

Expected under 30 minutes on 32 cores (runs in parallel, one thread each). No interim check: the screen is
too short for one to save compute. Tasks run in a fixed shuffled order (so early runs are representative
of the grid) and each result is saved as it arrives. **Kill rule:** after the first 32 runs, if the
projected wall time for a step exceeds 4 h, stop with NO VERDICT (compute), reported; no grid change without
the user.

## Predictions (recorded before running, per the global estimate-tracking rule)

- Step 1 REPLICATED: ~80% (well-specified model; risk: unstated details such as W0 and the update order).
- Step 2 level 2 MET: ~35% (the within-group defection advantage is the same as step 1 at equilibrium, but
  group conflict is weaker: an all-restraint group beats an all-over-grazing one with probability 0.7, not
  1.0 as in step 1; the bar relative to neutral is stricter than the first draft's).
- Step 2 level 1 from a foothold MET: ~20%.
- If level 2 is met, a later port to births and then to PredPreyGrass reaches level 2 there: ~10% (Boyd et
  al. expect the process to fail under genetic transmission with realistic migration).

## Hard stop

Steps 1 and 2 run once each under this file. Whatever the outcome, step 3 (energy-threshold births instead of
imitation) or any PredPreyGrass port needs a new agreement with the user.

## Known limits

- Transmission is cultural imitation of higher payoffs, as in the paper; PredPreyGrass reproduces by births.
- Grass, payoffs and conflict are abstract per-period quantities, not spatial foraging.
- d in step 1 and G in step 2 are measured after imitation; the paper does not state the moment.
- W0 = 1 is a reconstruction choice. Imitation depends on payoff ratios, so additive shifts matter: the
  step-2 calibration matches step 1's *difference* between defector and restrained payoffs at G = 0.5
  (0.2), not the *ratio* (step 1, no punishment: C copies D with probability 0.556; step 2: 0.537), and
  cross-group imitation now also carries an ecological payoff difference between groups. The 0.5
  equilibrium ignores errors (with e = 0.02 an all-restraint group settles near 0.49). Step 2 therefore
  changes within-group selection strength slightly as well as adding the commons; the write-up says so.
