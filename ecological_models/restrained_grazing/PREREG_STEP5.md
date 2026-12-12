# Restrained grazing: step 5 pre-registration, what keeps costly restraint, and against whom?

**Status: registered 2026-12-12; nothing run except the pilot described below.** Approved by the user on 2026-12-12
("go ahead with step 5") after step 4 found one setting (patch width 5, gap 6, offspring next to the parent) where
over-grazing pays the individual over its life and harms its patch-mates, yet rare over-grazers are selected out
(RESULTS.md section 4). Revised before the run after a Codex review (gpt-6.1-sol, medium): the claim is narrowed to
offspring staying in their parent's patch; the swap must remove assortment, not halve it; realised swaps are counted
in the selection arms too; a placement bug was fixed. Two things stayed open: what maintains restraint there, and whether it also holds against
milder over-grazers than the one tested (99% of a plant).

## Goal, how, chance, where

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 (once restraint is common, rare over-grazers are selected out)
  with a dilemma, now with a mechanism-off control that targets one mechanism (kinship), and with a wider invader set.
- **How:** (K) keep births where they are but exchange the newborns between patches, so patch-mates are no longer
  relatives; (I) introduce over-grazers that take 60, 70, 80 or 90%.
- **Chance (estimate record):**
  - Part K valid ~80%. NEEDED ~65%, NOT NEEDED ~10%, UNRESOLVED ~25% (if valid).
  - Part I valid ~85%. Level 2 met against all four milder over-grazers ~30%; against 90% ~80%, against 60% ~35%.
- **Where:** `EvolvedCooperation/ecological_models/restrained_grazing/` (new `cause.py`; its simulator reproduces
  `model.py` exactly when no swap is used, tested).

## World

Step 4's candidate 1: w = 5, g = 6, metabolic cost 2, restrained rate 50%; control for part I: w = 10, g = 6. All else
as in PREREG.md. A forager's patch is the one whose centre is nearest (foragers in a gap included).

## Part K: is it needed that offspring stay in their parent's patch (with kin)?

Four placements of newborns:

| Placement | Where a newborn goes | Patch-mates related? |
| --- | --- | --- |
| near | next to its parent (as in step 4) | yes |
| swap_out | to a recent birth site in **another** patch; its parent's site then waits for a later newborn | no |
| swap_in | the same exchange **within** the patch (control for the exchange itself) | yes |
| rand | a random free cell | no |

In swap_out 20 birth sites wait at any time and the newborn gets a random one in another patch, so a birth site still
receives about one newborn, about 50 steps later on average, from another family. The newborn takes the waiting cell,
or the nearest free one if it is occupied. If no site in another patch waits, it stays at home. swap_in keeps one
waiting site per patch, so its waiting times differ from swap_out's.

- **Manipulation check:** patch-mate assortment of a neutral label (both labels 50%, μ = 0.01, 100,000 steps, 20 runs,
  sampled every 100 steps): the regression slope of patch-mates' mean label on one's own, both taken as
  deviations from the population mean at that sample, pooled over the samples of a run; then the mean over runs, runs
  bootstrapped.
- **Introductions:** one over-grazer (99%) or one neutral label into restrained residents, 100 burn-ins × 100 trials,
  horizon 400,000. Burn-ins use the same placement.
- **Maintenance:** μ = 0.01, 100,000 steps, 36 restrained and 4 over-grazers to start, 20 runs.
- **Lifetime (reported):** step 4's self, relative and harm measures, 40 burn-ins × 50 trials.

**Reading of an arm**, with p from burn-in permutation tests (unresolved trials count against each claim) and step 2's
definitions of kept down and takeover:

- RESISTS: over-grazer fixes less often than neutral (p < 0.01) and is kept down in ≥ 15 of 20 runs.
- TAKES OVER: fixes more often than neutral (p < 0.01) and takes over in ≥ 15 of 20.
- INVADES: fixes more often than neutral without that takeover. MIXED: anything else.

**Verdict K:**

- **NEEDED:** swap_out TAKES OVER and swap_in RESISTS. Breaking up families between patches removes the maintenance,
  while the same exchange within patches does not.
- **NOT NEEDED:** swap_out RESISTS.
- **UNRESOLVED:** anything else.
- **INVALID** unless: near RESISTS (replication); near's assortment interval starts at 0.05 or more, swap_out's ends at
  0.02 or less, and swap_in's starts at half of near's upper bound or more; at most 10% of newborns land on the wrong
  side (in the parent's patch for swap_out, outside it for swap_in) in every swap arm, with and without over-grazers;
  the introduction arms pass the trial checks below.

The swap also changes who competes with whom: an over-grazer's own offspring no longer feed on the patch it depletes.
It also moves recruits between patches, so an emptied patch can be refilled from outside. So NEEDED says that
offspring staying in their parent's patch is needed; it does not separate relatedness itself from these local effects
of the damage. The lifetime measures show whether over-grazing's private gain changes as well; if it does, that is reported as a
second possible reason.

## Part I: milder over-grazers

For each rate u in {60, 70, 80, 90%}, offspring near the parent: introductions (100 × 100) against the shared neutral
arm, maintenance (20 runs), lifetime measures (40 × 50), and the wide-patch control (introductions and maintenance).
Tests at p < 0.01 / 4; lifetime intervals at 1 − 0.05 / 4.

- **Level 2 against u:** RESISTS in the world and TAKES OVER in the control.
- **Verdict I: MET** if all four are met; otherwise NOT MET, listing which. An invader that RESISTS but does not take
  over in the control is listed separately: it is selected out, but not shown to be because of the patches.
- **Dilemma against u (reported next to it):** self > 0, relative > 0, harm < 0. Where it is NO, level 2 against u is
  the easy case or no test of cooperation.

**Trial checks (both parts):** ≥ 75 of 100 burn-ins alive, ≤ 5% unresolved, ≤ 5% ending with everyone dead, neutral ρ
between 0.25/N and 4/N; a failure makes the verdict that uses the arm INVALID. Lifetime arms need ≥ 30 of 40
burn-ins alive and no focal forager or patch-mate alive at the cap; a failure makes only that dilemma reading INVALID,
not verdicts K or I. Seeds: `seed_of` in `cause.py` (4.0e9 + 1e6 × arm index + 1,000 × burn-in), frozen by this commit.

## Part E (reported, not judged): which harvest rate evolves?

The rate as a continuous inherited trait (a mutation, 5 in 100 births, adds a normal step of 0.05; bounds 0.05-0.99),
300,000 steps, 10 runs each from 50% and from 90%, in the world, in the world with swap_out, and in the wide control.
Reported: mean rate over the middle and last thirds. This shows whether 50% is special or any lower rate does as well.

## Scope

One setting from a narrow band, fixed rules, no learning. Nothing here tests level 1 (restraint spreading from rare).

## Pilot (disclosed)

One run per placement on excluded seeds (base 4.1e9), neutral labels only: population 137-142 in all four placements,
births 0.40-0.49 per step, assortment 0.18 (near), −0.01 (swap_out), 0.18 (swap_in), 0.00 (rand), newborns staying at
home 0.1% (before the waiting-cell fix; the same within noise after it). No over-grazer was run under a swap or at a milder rate. Step 4's map, already public in RESULTS.md, had 10
random-placement runs in this setting: restraint kept in 0, over-grazers took over in 9.

## Budget and stops

One batch, about 1-2 hours on 16-30 workers; stops unjudged after 8 hours. There is no interim check: the run is
short, and each part's outcome is informative either way. **Hard stop** afterwards: no retuning, more needs the user.

## Run

```
.conda/bin/python -m ecological_models.restrained_grazing.cause --out ecological_models/restrained_grazing/data/step5
```
