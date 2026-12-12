# Restrained grazing: step 4 pre-registration, a world where restraint stays costly

**Status: registered 2026-12-12; nothing run except the timing pilot described below.** Approved by the user on
2026-12-12 ("go ahead with step 4") after step 3 found that in the step-2 world (patch width 4, gap 5) a forager
that switches to over-grazing ends its life with fewer offspring (RESULTS.md section 3): restraint paid the
restrainer, closer to the easy case. Revised before the run after a Codex review (gpt-6.1-sol, medium): unresolved
introductions count against each claim; every focal forager and patch-mate must be followed to its death; the
breeding-offspring reading needs all three parts of the dilemma; 1/N is averaged over burn-ins.

## Goal, how, chance, where

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 (once restraint is common, rare over-grazers are selected
  out) and level 1 (restraint starting rare spreads and persists while over-grazers keep arising), this time where
  restraint costs the individual: a dilemma.
- **How:** in the step-2 world each patch held about four foragers, so an over-grazer bore much of the damage it did.
  With more foragers per patch the damage falls more on others. Step 3's wide patches (width 8) had a cost to
  restraint but over-grazers took over. The question is whether any setting in between has both: over-grazing pays
  the individual, and over-grazers are still selected out.
- **Chance (estimate record):**
  - At least one mapped setting poses a dilemma (defined below): ~90% (wide patches probably do).
  - At least one candidate (dilemma, and restraint kept under mutation): ~40%. For: step 1 found restraint fixing in
    patches of width 5-7 with wide gaps, and the sign of the individual payoff changes between widths 4 and 8.
    Against: the two boundaries may coincide.
  - If there is a candidate, level 2 with a dilemma confirmed: ~55% (overall ~22%). Level 1 with a dilemma: ~15%
    (overall ~6%), because a lone restrainer must spread although restraint costs it.
  - Batch valid: ~80%.
- **Where:** `EvolvedCooperation/ecological_models/restrained_grazing/` (new `costly.py`; model unchanged).

## Model

Unchanged (PREREG.md R1-R9; mutation as in step 2). Restrained foragers take 50% of a plant, over-grazers 99%.
A setting is (patch width w, gap g, metabolic cost m, offspring placement). Lower m means each forager needs less,
so more foragers live on the same grass. It also lowers the harvest below which a forager leaves a plant and lengthens
life without food, so a difference between m = 2 and m = 1 is not evidence about density alone.

## Stage A: map (exploratory; picks candidates, gives no level verdict)

- **Settings:** w in {4, 5, 6, 7, 8} × g in {4, 6, 8, 10} × m in {2 (as published), 1} × placement {next to the parent,
  random} = 80. Wide-patch controls: w = 10 with the same g, m and placement (16).
- **Lifetime payoff:** per setting and resident type, 20 burn-ins (20,000 steps, one type, μ = 0) × 20 trials. A trial
  switches one random forager to the other type and compares it with the same state and seed without the switch. A
  run stops when all foragers alive at the switch and all their direct offspring are dead (cap 50,000 steps).
  - **self:** own births, switched minus unswitched.
  - **relative:** own births minus the mean of the foragers on its patch at the switch (same run).
  - **harm:** those patch-mates' mean births, switched run minus unswitched run.
  - **The same three in breeding offspring (reported):** counting only offspring that themselves gave birth.
- **Maintenance:** μ = 0.01, 100,000 steps, 10 runs each from a common start (36 restrained, 4 over-grazers) and a rare start
  (4, 36); controls from the common start. "Keeps over-grazers down" and "takeover" are step 2's definitions.
- **Dilemma** = self interval above 0, relative interval above 0 and harm interval below 0 (restrained residents; 95%
  bootstrap over burn-ins), with no focal forager or patch-mate still alive at the cap. It is a cost in remaining
  lifetime births for a rare over-grazer at the sampled states, not a fitness cost at every frequency.
- **Candidate** = dilemma; at least 18 of 20 burn-ins alive for each type alone (so over-grazers do not vanish
  merely because they cannot live); common start keeps over-grazers down in at least 8 of 10; the control shows
  takeover in at least 8 of 10.
- **Selection:** candidates sorted by runs kept down, then by larger self payoff (larger cost of restraint); the
  first three go to stage B. No candidate: stage B is not run, and the step ends as **NO CANDIDATE**.

## Stage B: confirmation (fresh seeds; gives the verdicts)

For each of the k candidates:

| Arm | Content | Size |
| --- | --- | --- |
| L_D, L_N, L_R | lifetime: over-grazer into restrainers; neutral label; restrainer into over-grazers | 40 burn-ins × 50 trials |
| D_P, D_N | one over-grazer / one neutral label into restrainers | 60 × 100, horizon 400,000 |
| D_W, D_NW | the same in the w = 10 control | 60 × 100 |
| R_P, R_N | one restrainer / one neutral label into over-grazers | 60 × 100 |
| M_common, M_rare, M_W | maintenance: common start, rare start, control | 20 runs each |

Tests: burn-in permutation tests as in step 2 at p < 0.01 / k; intervals at 1 − 0.05 / k. In
every comparison of ρ, unresolved trials count as fixed in the arm the claim says is lower and as not fixed in the
other.

- **Dilemma YES:** as in stage A, in L_D.
- **Level 2 MET:** ρ(D_P) < ρ(D_N); M_common keeps over-grazers down in ≥ 15 of 20; and the control: ρ(D_W) > ρ(D_NW)
  and M_W takeover in ≥ 15 of 20.
- **Level 1 MET:** ρ(R_P) > ρ(R_N) and > the mean of 1/N over burn-ins; ρ(R_P) > ρ(D_P); M_rare keeps over-grazers down in ≥ 15 of 20; and the
  control.
- **LEVEL 2 WITH A DILEMMA** (primary outcome) = level 2 MET, dilemma YES, and over-grazers live alone (≥ 36 of 40
  L_R burn-ins alive), in at least one candidate.
- **LEVEL 1 WITH A DILEMMA** = the above, level 1 MET, and restraint costs the rare restrainer too (L_R self
  interval below 0). If restraint pays the rare restrainer, level 1 is reported as the easy case in that direction.
- Reported next to the verdict: whether all three parts also hold in breeding offspring, with the intervals. If they
  do not, the claim is worded as a dilemma in births only, without stating why.

**Validity per candidate** (a failure makes the verdicts that use it INVALID): ≥ 45 of 60 burn-ins alive and ≤ 5%
unresolved per introduction arm; ≤ 5% of trials ending with everyone dead; neutral ρ between 0.25/N and 4/N; ≤ 5 of 20
control runs extinct; neutral self difference exactly 0 and neutral relative interval including 0; ≥ 30 of 40
lifetime burn-ins alive and no focal forager or patch-mate alive at the cap.

## Scope

A MET holds for the named invader (an unconditional over-grazer taking 99%), the candidate setting and these horizons.
Wider patches also mean fewer patches (16 at w = 6, 9 at w = 8), so width changes both group size and group number.
The w = 10 control removes the effect by changing the geometry, not one isolated cause. Agents follow fixed rules;
nothing is learned.

## Reported, not judged

The whole map (self payoff, relative, harm, population, runs kept down), in particular whether settings where
over-grazing pays the individual are the ones where over-grazers take over.

## Timing pilot (disclosed)

Four settings, both resident types, one burn-in × 6 trials each on excluded seeds (4.1e9). Only viability, population,
censoring, patch-mates and run time were printed; payoffs were not.

## Budget and stops

Stage A about 30 minutes, stage B at most about 2 hours; each stops unjudged after 8 hours. Stage A is the interim futility
check: without a candidate, stage B does not run. One batch per stage, no
retuning of settings, bars or seeds. **Hard stop** after stage B, or after stage A if there is no candidate: more needs
the user.

## Run

```
.conda/bin/python -m ecological_models.restrained_grazing.costly map --out ecological_models/restrained_grazing/data/step4/map
.conda/bin/python -m ecological_models.restrained_grazing.costly confirm --map ecological_models/restrained_grazing/data/step4/map --out ecological_models/restrained_grazing/data/step4/confirm
```
