# Indirect reciprocity: level 1 at 320 cells, results

**Verdict (2026-12-22): PASSED. Level 1 at 320 cells, against unconditional defectors (D0) and half-helpers
(Dhalf), dilemma: yes**, under the reading of "starting rare" the user chose before the run: helping that has risen
from a rare start holds while defectors keep arising. Rare starts usually failed: of 200 runs from 6 scattered
discriminators, helping rose in 30 (15%), and all 30 held for 100,000 states. With reputations shuffled none held.
All three parts passed:
- **Arises (Part A):** the 6-discriminator groups took over in 413 of 2,500 trials, against 36 for the 6-marker
  groups. Their numbers at state 200 were 40 times the markers'. With reputations shuffled they never took over and
  were gone by state 200.
- **Dilemma (Part B):** with reputations shuffled, discriminators lost everything inside mixed groups, while a world
  of discriminators held 320 individuals against 97 for a world of defectors.
- **The run with invaders arising (Part C):** the 30 runs that rose all held, with mutation on and 499 exact D0 and
  Dhalf immigrants per run; none of the 200 shuffled runs held.

Together with lasts at 320 cells ([`../level2_lasts_ir/`](../level2_lasts_ir/RESULTS.md), passed the same day), this
gives the label. Pre-registration: [`README.md`](README.md). One attempt.

## Run

- Code: EvolvedCooperation commit `1d69f92` (pre-registration and code, pushed before the run); experiment hash
  `06c919103f196149`, checked on every output file.
- Tests: 25 passed (pytest exit code 0) at the start of the run.
- Command: `systemd-run --user --unit ir-level1 ... ladder/level1/run_all.sh`. It ran the stages 0, a1, interim, a2, B,
  C and analyse. The run started at 17:51 CET and the simulations finished at 18:39 CET on 2026-12-22 (48 minutes on
  30 workers). Compute was about 21 CPU-hours, almost all of it Part C (20.4), against a budget threshold of 100 and an
  expected 10-50.
- **Deviation (reporting only).** The registered `analyse` stage stopped at 18:39 while writing its summary: `json`
  cannot serialise a numpy bool. This happened after every simulation stage had finished. Editing `run_level1.py`
  would have changed the experiment hash and invalidated the saved outputs. The analysis was therefore rerun through
  `ladder/level1/analyse_wrapper.py`, which calls the registered `run_level1.main("analyse")` unchanged and replaces
  only the JSON writer (numpy scalars are converted to Python types). No measure, criterion or verdict was changed.
- Raw output: `~/simulation_results/ir_level1/` (Stage 0 and Part A job files, Part C runs as `.npz`) and
  `~/simulation_results/ir_level1_run.log`.
- Summaries committed in `ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level1/data/`:
  `stage0_summary.json`, `plan.json`, `interim.json`, `partB.json`, `analysis.json`.

## Stage 0 and the interim check

| Arm | trials | DISC-block / ALLC-block fixations (both neutral) | block check p | K | censored / extinct |
|---|---|---|---|---|---|
| T | 3,000 | 58 / 60 | 0.93 | 2,500 | 0 / 0 |
| X | 3,000 | 59 / 53 | 0.64 | 2,600 | 0 / 0 |

Both arms resolved, and no bias by block was detected.

**Interim check, after half of Part A.** With reputations intact (T), the discriminator group fixed 223 times
against 12 for the marker group; growth R = 63. With reputations shuffled (X), the counts were 0 against 21, R = 0.
The futility rule did not apply. The projected total was 45 CPU-hours, so there was no budget stop. Stage a2 ran.

## Part A: arises at 320 cells

R is the summed size of the discriminator group divided by the summed size of the marker group at state 200, over
all trials. The bootstrap uses 10,000 resamples. Fixation is tested one-sided, with censored trials counted as marker
fixations; no trial was censored.

| Arm | trials | discriminator group fixed | marker group fixed | both lost | R at 200 [95% CI] | R at 50 / 100 / 400 / 1,000 |
|---|---|---|---|---|---|---|
| T | 2,500 | 413 | 36 | 2,051 | 39.5 [29.4, 56.9] | 36.2 / 44.8 / 41.8 / 41.8 |
| X | 2,600 | 0 | 43 | 2,557 | 0.0 [0.0, 0.0] | 0.43 / 0.12 / 0.0 / 0.0 |

| Criterion | Outcome |
|---|---|
| (a) T: lower bound of R_T > 1 | passed (29.4) |
| (b) T: f_C > f_M, p < 0.05 | passed (413 vs 36, p = 1.4 × 10⁻⁸²) |
| (b2) T: per-founder rate above rho_D of D0 and Dhalf | passed (lower bound 0.025 against 2.9 × 10⁻⁴ for each) |
| (c1) X: lower bound of R_X ≤ 1 | passed (0.0) |
| (c2) lower bound of R_T / R_X > 1 | passed (R_X was 0 in every resample, so the ratio was +∞) |

**Arises: passed.** In 82% of T trials both groups were lost, mostly in the crash at the start. The discriminators'
advantage comes from the trials in which they survived it and spread. Neutral markers fixed in 36 T trials (1.4%), a
rate close to Stage 0's (60 of 3,000, 2.0%).

## Part B: dilemma at 320 cells (reputations shuffled)

- **Within-group disadvantage:** 20 runs started with half discriminators. At state 200 the discriminators' share
  was 0.0 in all 20 runs (upper bound 0.0), in populations of about 80-100 individuals. No run died out. Passed.
- **Group benefit:** all-discriminator worlds held a mean of 320 individuals over states 501-1,000 (the grid was
  full) in 10 of 10 runs. All-defector worlds held 96-97. The lower bound of the difference was 223. Passed.
- **Dilemma: yes** at 320 cells.

## Part C: the run with invaders arising

There were 200 runs per arm. Each lasted 100,000 states with mutation on (0.001 per offspring, steps of 0.05). Every
200 states an exact D0 or Dhalf immigrant arrived, alternating, 499 per run. No run died out in either arm.

| | T (reputations intact) | X (shuffled) |
|---|---|---|
| Runs that rose (w ≥ 0.5 by state 5,000) | 30 of 200 | |
| Risen runs that held to state 100,000 | 30 of 30 | |
| Runs that held | 30 | 0 |
| Mean g over the last 5,000 states below 0.5 | | 200 of 200 (highest 0.41) |

| Criterion | Outcome |
|---|---|
| (L1) at least 10 risen and at least 90% of them hold | passed (30 risen, 30 hold) |
| (L2) X below the floor in at least 90% of runs | passed (200 of 200) |
| (L3) T holds more often than X, Fisher p < 0.01 | passed (30 vs 0, p = 2.9 × 10⁻¹⁰) |

**Part C: passed.**

**Strict reading (reported, not a criterion):** 15% of all T runs rose and held. This is close to Part A's takeover
rate (413 of 2,500, 17%). Most rare starts did not get going, and the label does not say that they usually do.

**Details of the 30 holding runs.** Everything below was read after the verdict and is descriptive.
- Every run that rose did so by state 1,000, the first state at which w is defined.
- After state 5,000, the lowest smoothed mean g in any of these runs was 0.976 (median of the run minima 0.992), with
  no dip below the floor. Mean g over the last 5,000 states was at least 0.995.
- The grid stayed full (320 individuals). At the 100-state checkpoints after state 5,000, discriminators made up at
  least 90% of the population. Defectors made up at most 2.2%; the rest were individuals between the classes.
- Unconditional cooperators (g and b both at least 0.5) were never recorded at a checkpoint. Mean b reached at most
  0.22, so unconditional helping did not spread by mutation.
- Exposure check, in these 30 runs: a D0 immigrant lineage never held more than 2 individuals at a 100-state
  checkpoint. Dhalf lineages held at most 31 (median of the run maxima 3.5).

The recovery check (entry check 7) is not informative for these 30 runs: none dipped below the floor after state
5,000.

**Unregistered finding: helping also rose later, by mutation, from populations of defectors (looked at after the
verdict; exploratory).** Checking the dips showed something the registration did not anticipate. In 63 of the 170 T
runs that had not risen by state 5,000, smoothed mean g crossed 0.5 later, between states 14,000 and 96,000. This
happened in none of the 200 X runs.
- In the run inspected (seed 1001), mean g first drifted up by small mutation steps to about 0.2, in a population of
  about 80-120 individuals whose g values were all below 0.5. It then rose quickly to about 1.
- 37 of these late risers reached w ≥ 0.9; 26 stayed between about 0.5 and 0.8 at their highest and ended between
  0.01 and 0.8.
- **No T run that reached w ≥ 0.9, early or late, fell below 0.5 again.**
- By the end, mean g over the last 5,000 states was at least 0.5 in 85 of 200 T runs and at least 0.9 in 67 of 200,
  against 0 of 200 in X (highest 0.41).

This resembles emergence from zero (the ladder's rung 17c, not run at the time; registered and passed on 2026-12-23). It was not a registered test: no neutral
markers were placed for it, and the registered criteria do not use it. It suggests that the strict share (15%)
understates how often helping by reputation ends up established in these runs when mutation continues. A registered
test of emergence from defection would be needed before it counts.

## Figure (2026-12-22, after the verdict)

![Indirect reciprocity level-1 test at 320 cells](level1_figure.png)

Drawn by [`plot_level1.py`](../nowak_mechanisms/indirect_reciprocity/ladder/level1/plot_level1.py), read-only, from
the raw output (`~/simulation_results/ir_level1/`) and the committed `partB.json`; outside the experiment hash. A: mean
discriminator-group and marker-group sizes at states 0-1,000, all Part A trials. B: Part B, discriminators' share at
state 200 in the 20 mixed runs and mean population of the 10 + 10 pure worlds. C: w(s) of all 200 + 200 Part C runs,
with the floor 0.5. D: the first 5,000 states of C. The script recomputes R at state 200 and Part C's risen and held
counts and stops if they differ from `data/analysis.json` (they match: R 39.5 and 0; 30 risen, 30 held in T, 0 in X).
The legend gives both readings: 30 of 30 risen runs held (the user's reading), 15% of all T runs (strict). The later
rises in C are the unregistered emergence described above. The same image is Display 9 on the site's indirect
reciprocity progress page.

## Animation of one run (2026-12-22, after the verdict)

[`grid_animation.gif`](grid_animation.gif) (still at state 25: [`grid_animation_still.png`](grid_animation_still.png))
shows Part C's run with seed 1005 over states 0 to 50, one frame per state. Left: the 20 × 16 grid with reputations
intact. Right: the same seed with reputations shuffled. Below: mean g and the population of both arms. Only 50 states
are shown (the user's choice, 2026-12-22): a first version of 700 states showed no visible change after about state
60, and no immigrant arrives before state 200.
- **Colours:** each individual is coloured by its help gene g; empty cells are grey.
- **How it was made:** `ladder/level1/animate_level1.py` replays the run one state at a time with Part C's procedure,
  checks the replayed mean g against the registered run's saved output, and stops if they differ (they match). It
  runs no new experiment and is outside the experiment hash.
- **Not a typical run:** seed 1005 is one of the 30 of 200 runs in which helping rose from the rare start. In most
  runs the 6 discriminators were lost.
- **What it shows:** with no stored food, the population fell from 320 to 46 by state 2 in the arm with reputations
  intact. Discriminators then spread: mean g rose from 0.02 to 0.92 by state 50, and the population to 318. With
  reputations shuffled, helping did not start (mean g at most 0.02), and the population stayed near 100.

**A typical failed start:** [`grid_animation_failed.gif`](grid_animation_failed.gif) (still at state 0:
[`grid_animation_failed_still.png`](grid_animation_failed_still.png)), the same view for seed 1123, states 0 to 50.
It was made by the same script, with `--seed 1123 --name grid_animation_failed --still 0`, and its replay also matches
the saved output.
- **Why this seed:** helping never rose here in 100,000 states, as in 107 of the 200 runs.
- **What happened:** with no stored food, the population crashed in the first state, and all 6 discriminators were
  among those that died. At state 2, 45 defectors remained with reputations intact and 38 with them shuffled; the
  population then settled near 100. Mean g was 0 at state 1 and stayed below 0.002 (rare mutants only).
- **How typical:** among the 107 runs that never rose, mean g first reached 0 at state 1 in 65, by state 4 in 99, and
  at the latest at state 36.
- **What it says:** in most failed runs the discriminators were gone within the first few states, during the crash,
  before reputations had much chance to act. This is timing, not a tested cause. With reputations intact and shuffled,
  this run looks the same.

## Prediction against outcome

| Item | Registered forecast | Outcome |
|---|---|---|
| Stage 0 resolves, block check | 90% | passed |
| (a) / (b) / (b2) / (c1) / (c2) | 65 / 65 / 60 / 90 / 65% | all passed |
| Arises | ~55% | passed |
| Dilemma at 320 cells | 80% | yes |
| (L1): at least 10 risen | 75% | passed (30) |
| (L1): 90% of risen hold | 65% | passed (30 of 30) |
| (L2) / (L3) | 90 / 85% | passed |
| **Level-1 label** | **~25%** | **passed** |
| Compute | 10-50 CPU-hours | about 21 |

One passed test does not show whether the forecasts were well calibrated. What was observed: once helping by
reputation had risen in this model, it held more firmly than forecast, against these defectors and under mutation.

## What this does and does not show

- **Shown.** In rung 17a2's model at 320 cells, the following held, each against neutral markers or the
  shuffled-reputation control as registered:
  - discriminators starting rare (6 scattered among 314 defectors) took over far more often than neutral markers;
  - with mutation continuing and exact D0 and Dhalf immigrants arriving, helping held in every run where it rose
    from the rare start by state 5,000 (the registered deadline; of the runs in which it rose later, some lost it again);
  - with reputations shuffled, none of this happened, and defectors did better inside mixed groups, while a group of
    discriminators did better than a group of defectors.

  Together with lasts, this meets the framework's level 1 against D0 and Dhalf, under the reading the user chose.
  It is consistent with reputation-based helping being what lets discriminators start and keep helping here.
- **Not shown.**
  - **That rare starts usually succeed.** Only 15% of runs rose from the 6-founder start (more rose later by
    mutation; unregistered, above). The level rests on the user's reading (L1: holds once risen). The Kanwal & Gardner
    level 1 required 18 of 20 runs to rise and hold.
  - **Rare as single lineages.** The 6 founders interact. This is growth from a few scattered individuals, through a
    population crash at the start (the grid fell to about 50 individuals), not invasion of an established population.
  - **Other invaders.** Only D0 and Dhalf were tested. Unconditional cooperators could arise by mutation of b, but none was
    recorded at a checkpoint of the holding runs, so whether they let defectors back in was not tested. Fake signals do not exist in
    this model.
  - **A benefit produced by the ecology.** Help is worth 3 times its cost by assumption (entry checks 2 and 3
    missing). As a plain transfer of energy, cooperation collapsed (rung 16b).
  - **Other sizes.** Every verdict is for 320 cells. At 2,000 cells only arises was tested.
  - **PredPreyGrass.** This is an ecological model outside PredPreyGrass; the PredPreyGrass port of indirect
    reciprocity was stopped at its screen.
- **Pilot disclosure.** Before registration, 600 neutral calibration trials and a Part C speed benchmark were run; no
  discriminator outcome was seen (README, "Pilot before registration").

## Status

Done; hard stop (one attempt). The indirect-reciprocity ladder stays closed otherwise.
