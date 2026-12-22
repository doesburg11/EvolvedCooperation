# Indirect reciprocity: does helping last? Results

**Verdict (2026-12-22): PASSED. Level 2 ("lasts") at 320 cells, against unconditional defectors (D0) and half-helpers
(Dhalf).** In the intact world (T) neither invader fixed even once (D0: 0 against 46 neutral-marker fixations; Dhalf: 0
against 42) and their lineages stayed far smaller than neutral markers' (lineage size at state 200: 0 and 0.0001 times the
markers'). With reputations shuffled (X), both spread: D0 fixed 8,415 times against 20 marker fixations and its lineages held 95 times
as many individuals as the markers' at state 200, Dhalf 5,515 against 34 and 100 times as many. Unconditional cooperators (ALLC) were also selected against in
the intact world (0 against 43 fixations; growth 0.47 of the markers'): a **partial test** (no control can separate it,
as registered), outside the label. Pre-registration, model and code: [`README.md`](README.md). One attempt, as registered.

## Run

- Code: EvolvedCooperation commit `328ff63` (pre-registration and code, pushed before any registered run); experiment
  hash `2ba6eed774b4d1a9`, checked at every stage. `run_all.sh` (pytest, then the stages in order) was written after that
  commit and committed with these results; it calls only the registered stages.
- Tests: 40 passed (pytest exit code 0) before the run.
- Command: `systemd-run --user --unit ir-lasts ... run_all.sh` (from the repo root), which runs
  `./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level2_lasts.run_lasts <stage>`
  for `burnin`, `0`, `2a`, `interim`, `2b`, `analyse`. Stage `firstlook` was run by hand while stage 2a was running
  (it reports only once its pre-fixed set of jobs has finished).
- Timing: started 14:25 CET, finished 16:30 CET on 2026-12-22 (2 h 5 min wall time, 30 workers). About 57 CPU-hours
  in all (burn-ins, references and Stage 0: 9.8; Part 2: 46.8), below the 250 CPU-hour budget and the expected 100-150.
- Raw output: `~/simulation_results/ir_lasts/` (burn-in states, Stage 0 and Part 2 job files, `run.log`).
  Summaries committed in `ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level2_lasts/data/`:
  `burnin_summary.json`, `stage0_summary.json`, `plan.json`, `first_look.json`, `interim.json`, `analysis.json`.

## Gates

| Gate | Registered rule | Outcome |
|---|---|---|
| Burn-in (5 seeds, 7100-7104) | mean g ≥ 0.8 and discriminator share ≥ 0.8 on the last 1,000 states | passed in 5/5: mean g 0.997-1.000, b 0.0001-0.009, discriminator share 1.0, 320 individuals (grid full), refusals 11.3-11.9% of help decisions |
| Stationarity reference | every 1,000-state window of mean g ≥ start − 0.05 over 100,000 states | passed in 5/5 (lowest window 0.9998) |
| Stage 0, T | ≥ 40 fixations, ≤ 1% censored, ≥ 10 fixations | 6,000 trials, 51 fixations, 0 censored, 0 extinct; ρ_M per founder 0.00425 [0.0032, 0.0056]; K = 12,700 |
| Stage 0, X | same | 9,000 trials, 58 fixations, 0 censored, 0 extinct; ρ_M 0.0032 [0.0024, 0.0042]; K = 16,400 |
| Block-position check | two-sided exact binomial p ≥ 0.05 | T: 25 against 26 (p = 1.0); X: 26 against 32 (p = 0.51); growth by block 1.06 and 1.02 |
| Budget at plan | projected ≤ 250 CPU-hours | 53.4 projected; no scaling (factor 1.0) |

For comparison only: 1/N = 0.0031 at 320 individuals; the population stayed at the grid's 320 cells, so it is close to,
but not strictly, a fixed-size population of interchangeable individuals. The registered baseline is the neutral marker.

## Interim (after stage 2a, half of each combination's trials)

| Combination | invader / marker fixations | R at state 200 | futility rule (T: f_I ≥ f_M and R ≥ 1) |
|---|---|---|---|
| T, D0 | 0 / 25 | 0.0 | not met, continue |
| T, Dhalf | 0 / 20 | 0.0 | not met, continue |
| T, ALLC | 0 / 22 | 0.46 | not met, continue |
| X, D0 | 4,167 / 13 | 93.8 | (applies to T only) |
| X, Dhalf | 2,759 / 21 | 96.8 | |
| X, ALLC | 26 / 30 | 1.16 | |

Projected total 56.8 CPU-hours, no budget stop; stage 2b ran.

**First look at about 10%** (registered, informs the user only; looked at, 15:05 CET, before the interim). Pooled over
the first 10% of jobs in the registered launch order: T D0 0/5 fixations (1,100 trials), T Dhalf 0/2 (800), T ALLC 0/8
(1,400); X D0 1,085/5 (2,100), X Dhalf 640/7 (1,800), X ALLC 2/4 (1,600). New predictions reported to the user then:
label ~92% (registered 60%), ALLC partial test ~65% (registered 30%); advice: continue. No test, bar or setting was
changed after it.

## Results per combination (all trials)

Growth R = Σ invader-lineage individuals / Σ marker-lineage individuals at state 200, over all trials, 95% bootstrap
interval (10,000 resamples). Fixation: exact binomial on f_I out of f_I + f_M against 1/2, one-sided (T: f_I < f_M; X:
f_I > f_M). No trial was censored and none died out, so the censoring bounds coincide with the counts.

| Combination | trials | f_I | f_M | lost both | R at 200 [95% CI] | R at 50 / 100 / 400 | p (fixation) |
|---|---|---|---|---|---|---|---|
| T, D0 | 12,700 | 0 | 46 | 12,654 | 0.0 [0.0, 0.0] | 0.010 / 0.0002 / 0.0 | 1.4 × 10⁻¹⁴ |
| T, Dhalf | 12,700 | 0 | 42 | 12,658 | 0.0001 [0.0, 0.0003] | 0.13 / 0.016 / 0.0 | 2.3 × 10⁻¹³ |
| T, ALLC | 12,700 | 0 | 43 | 12,657 | 0.47 [0.39, 0.56] | 0.80 / 0.67 / 0.24 | 1.1 × 10⁻¹³ |
| X, D0 | 16,400 | 8,415 | 20 | 7,965 | 95.3 [84.6, 108.7] | 17.7 / 65.4 / 115.0 | < 10⁻³⁰⁰ |
| X, Dhalf | 16,400 | 5,515 | 34 | 10,851 | 100.3 [90.1, 112.3] | 5.8 / 29.1 / 109.0 | < 10⁻³⁰⁰ |
| X, ALLC (descriptive) | 16,400 | 46 | 52 | 16,302 | 1.13 [0.996, 1.29] | 1.03 / 1.08 / 1.12 | 0.76 |

(The p values below 10⁻³⁰⁰ are reported by the code as 0.0.)

## Figure (2026-12-22, after the verdict)

![Indirect reciprocity lasts test at 320 cells](lasts_figure.png)

Drawn from the raw output of the registered run (`~/simulation_results/ir_lasts/part2/`) and the committed summary of
rung 17a2 by [`plot_lasts.py`](../nowak_mechanisms/indirect_reciprocity/ladder/level2_lasts/plot_lasts.py). It only
reads; no simulation was run for it, and the script is outside the experiment hash. A and B: mean lineage size of the
invader (D0, Dhalf) and of its neutral marker at states 0, 50, 100, 200 and 400, all trials, reputations intact (T) and
shuffled (X). C: fixations, invader against marker. D: the dilemma measure behind the mark, from rung 17a2 (grid of 2,000
cells, not this test): share descended from the discriminator founders in states 3,001-4,000, 100 runs per arm. ALLC (a
partial test) is not drawn. The script prints the figures it draws; they match the table above (R at state 200: 0.0,
0.0001, 95.3 and 100.3; fixations 0/46, 0/42, 8,415/20 and 5,515/34) and rung 17a2's RESULTS.md (mean inherited help tendency g 0.9995 and
0.091). The same image is Display 8 on the site's indirect reciprocity progress page.

## Verdict against each registered criterion

| Invader | (a) T growth: upper bound of R_T < 1 | (b) T fixation: f_I < f_M, p < 0.05, ≥ 10 marker fixations | (c1) X growth: lower bound of R_X > 1 | (c2) X fixation: f_I > f_M, p < 0.05 | Verdict |
|---|---|---|---|---|---|
| D0 | passed (0.0) | passed (0 vs 46) | passed (84.6) | passed (8,415 vs 20) | **passed** |
| Dhalf | passed (0.0003) | passed (0 vs 42) | passed (90.1) | passed (5,515 vs 34) | **passed** |
| ALLC | passed (0.56) | passed (0 vs 43) | not applicable | not applicable | **passed, partial test** |

No inconclusive condition applied (no budget stop, both arms resolved in Stage 0, residents stationary, no extinctions),
and the futility rule did not stop any combination. **Label: level 2 at 320 cells, against D0 and Dhalf.** Dilemma mark:
yes (unchanged, from rung 17a2's shuffled arm; re-grade of 2026-12-19). As a further, descriptive dilemma measure, a single
D0 in a resident population whose helping no longer tracks reputation (X) fixed in 51% of trials, 420 times as often as
a neutral marker.

## Prediction against outcome

| Item | Registered forecast | First look (10%) | Outcome |
|---|---|---|---|
| Burn-in gate | 95% | | passed |
| Stationary | 95% | | passed |
| Stage 0 resolves | 95% | | passed (both arms) |
| Block check | 90% | | passed |
| D0 (a) / (b) / (c1) / (c2) | 97 / 95 / 90 / 85% | | all passed |
| Dhalf (a) / (b) / (c1) / (c2) | 90 / 85 / 75 / 70% | | all passed |
| Label (lasts against D0 and Dhalf) | ~60% | ~92% | passed |
| ALLC (a) / (b), partial test | 35 / 30% | ~65% | passed |
| Chance that this moves the project's target (level 1 among predators in PredPreyGrass) | 3-5% | | not judged by this test |
| Compute | 100-150 CPU-hours | | about 57 |

The registered forecasts were too cautious here, most of all for ALLC. One plausible explanation, not measured here:
unconditional cooperators also pay for help to those in bad standing, and in this world that may cost them more than
the bad standing that refusals sometimes earn discriminators.
The compute estimate was about twice the outcome.

## What this does and does not show

- **Shown:** in rung 17a2's model at 320 cells, once discriminating helpers are common, single unconditional defectors
  and half-helpers, introduced rare in 12,700 trials each, never fixed and their lineages stayed far smaller than
  neutral markers'; with the information reputations carry removed (each consulting individual reads a random other's
  view), the same invaders spread from one founder in a third to a half of trials. This is the comparison the framework
  requires for "lasts", and it is consistent with the reputation mechanism being what keeps them out.
- **Not shown:**
  - **Level 1.** Arises passed at 2,000 cells (2026-12-21, `level3_arises`), lasts at 320 cells; different sizes, and no
    run with defectors arising by mutation in this setting. Level 1 needs arises at 320 cells and a run with invaders
    arising, a new proposal and the user's approval.
  - **Other invaders.** Only D0 and Dhalf are in the label. ALLC was selected against in the intact world, but with
    no control (partial test). Whether ALLC lets defectors back in by drift when mutation continues is not tested here.
    There are no fake signals or tags in this model.
  - **The benefit.** Help is worth 3 times its cost by assumption; as a plain transfer, cooperation collapsed (rung 16b).
    Entry checks 2 and 3 stay missing.
  - **Other sizes.** Every verdict is for 320 cells.
  - **PredPreyGrass.** This is an ecological model outside PredPreyGrass; the PPG port of indirect reciprocity was
    stopped at its screen (2026-12-02).
- **The control changes the residents' behaviour, not only the invaders' fate.** In X residents keep their genes but
  help by a random view, so helping no longer tracks reputation; the X result is invasion while helping no longer
  protects itself (as in the Kanwal & Gardner lasts test), not invasion of a population that has already lost helping.
- **Pilot disclosure.** Before registration a pilot with neutral markers only (no invader) chose the size and horizon
  (README, "Pilot before registration").

## Status

Line at its hard stop (one attempt). The indirect-reciprocity ladder stays closed otherwise; a level-1 test at 320 cells
needs a new proposal and the user's approval.
