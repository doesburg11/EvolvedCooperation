# Altruistic punishment: results

## 1. Steps 1-2 (2026-12-11)

Pre-registration: [PREREG.md](PREREG.md) (written after the user's go-ahead, revised once after a Codex review
before any registered run). Code, tests and run output: commit `87d1364`. Run on 30 cores, Python 3.11.13 /
NumPy 2.3.3 (versions in `data/*/meta.json`).

```bash
.conda/bin/python -m ecological_models.altruistic_punishment.run step1 --out ecological_models/altruistic_punishment/data/step1
.conda/bin/python -m ecological_models.altruistic_punishment.run step2 --out ecological_models/altruistic_punishment/data/step2 \
    --step1-verdict ecological_models/altruistic_punishment/data/step1/verdict.json
```

Step 1: 260 runs in 33 s (23:26-23:27 CET). Step 2: 360 runs in about 20 s (23:27-23:28 CET). Raw output:
`data/step1/`, `data/step2/` (`runs.csv` per run, `series.npz` every 10 periods, `verdict.json`).
Before the Codex review, three single-seed timing runs were made (step 1 n = 32 and 128, step 2 n = 32
common). No parameter was changed after them. The Codex re-review's one remaining point (the kill rule's
runtime projection can underestimate by up to about 2× because fast runs finish first) was not fixed:
every run took at most 8 s, so a 4-hour limit could not bind.

### Step 1: Boyd et al. (2003) replication: **REPLICATED**

Long-run cooperation (C + P frequency, periods 1,001-2,000), mean of 20 seeds:

| n | NOPUN | PUN |
| --- | --- | --- |
| 4 | 0.61 | 0.82 |
| 8 | 0.36 | 0.82 |
| 16 | 0.14 | 0.79 |
| 32 | 0.10 | 0.69 |
| 64 | 0.09 | 0.51 |
| 128 | 0.09 | 0.30 |

- **R1 met:** without punishment, cooperation at n = 4 (0.61) exceeds n = 32 (0.10) by more than 0.1, and
  stays ≤ 0.3 at n = 32, 64 and 128 (0.10, 0.09, 0.09).
- **R2 met:** with punishment, 0.69 at n = 32 (+0.59 over NOPUN) and 0.51 at n = 64 (+0.42). The n = 64
  value clears the 0.5 bar by only 0.01.
- Descriptive, FIX (punishers pay a fixed cost) at n = 32: 0.09, as low as no punishment, in line with the
  paper's Fig. 4: punishment helps only because its cost falls as defectors become rare.

The curves match the paper's qualitative claims (Fig. 1). The paper gives no table; W0 = 1 is a reconstruction
choice. The levels are lower than in the paper's figure at the stated conflict rate, see the check below.

**Check against the printed Figure 1 (2026-12-17, not registered).** The six curves of the paper's Figure 1 were
read from the printed figure and compared with new runs (seeds 100-109, 10 per cell), at the same conflict rate
and at twice that rate:

```bash
OMP_NUM_THREADS=1 .conda/bin/python -m ecological_models.altruistic_punishment.check_paper_fig1
```

| Punishment | Conflict rate in the paper | Source | n = 4 | 8 | 16 | 32 | 64 | 128 | 256 | Mean difference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no | 0.015 | paper | 0.76 | 0.57 | 0.20 | 0.10 | 0.08 | | | |
| | | same rate | 0.61 | 0.35 | 0.14 | 0.10 | 0.09 | | | 0.089 |
| | | twice the rate | 0.76 | 0.57 | 0.19 | 0.10 | 0.09 | | | 0.006 |
| yes | 0.015 | paper | 0.87 | 0.88 | 0.86 | 0.83 | 0.80 | 0.64 | 0.55 | |
| | | same rate | 0.82 | 0.83 | 0.78 | 0.70 | 0.48 | 0.17 | 0.08 | 0.223 |
| | | twice the rate | 0.88 | 0.89 | 0.87 | 0.84 | 0.73 | 0.61 | 0.48 | 0.029 |

- At the stated rate the rebuild has the right pattern but too little cooperation: mean differences of 0.06 to
  0.22 over the six curves (conflict rates 0.0075, 0.015 and 0.03, with and without punishment).
- At **twice** the stated rate it follows all six curves, with mean differences of 0.006 to 0.040.
- One plausible explanation is that the paper's program had about twice as many conflicts per group as a reading of
  its text gives (for example, each group drawn once as attacker and once as opponent). That is not established; the
  original program was not available.
- Another rebuild at the stated rate also falls short of the printed figure (added 2027-01-01, from reading, no new run):
  Guzmán, Rodríguez-Sickert & Rowthorn (2007), whose model without conformism corresponds to Boyd's with births and deaths
  added. Read by eye, its curve with punishment lies closer to ours (mean difference 0.07 over n = 4-256) than to Boyd's figure
  (0.18). Consistent with more conflicts in the original program than its text states, not proof of it. See
  [the paper note](https://github.com/doesburg11/PredPreyGrass/blob/main/research_notes/conformity_and_cooperation/README.md).
- The registered verdict stands: R1 and R2 asked for the pattern, not the levels. Steps 2 and 3 were judged against
  their own same-batch controls at the stated rate. Whether more conflicts would change them was not tested, and the
  line stays closed.

### Step 2: grass commons: level 2 **NOT MET**, level 1 from a foothold **NOT MET**

Neutral reference (N2, same batch, n = 32): long-run defector share D_ref = 0.334 (common start) and 0.333
(foothold), as expected from drift with three types. Bar for "keeps defectors out": D ≤ D_ref − 0.1
(about 0.234) both long-run and over the last 200 periods.

| Cell (n = 32) | Seeds keeping D out | Keeps P ≥ 0.25 | Mean D | Mean P | Mean C | Mean grass |
| --- | --- | --- | --- | --- | --- | --- |
| P2 common | 9 (jointly with P) | 20 | 0.230 | 0.432 | 0.338 | 0.40 |
| X2 common | 0 | 0 | 0.702 | 0.149 | 0.149 | 0.22 |
| P2 foothold | 11 | 20 | 0.227 | 0.439 | 0.334 | 0.40 |
| X2 foothold | 0 | 0 | 0.702 | 0.149 | 0.149 | 0.22 |
| N2 common / foothold | - | 20 / 20 | 0.334 / 0.333 | 0.333 | 0.333 | 0.50 |
| Z2 common (no group selection) | 0 | 20 | 0.287 | 0.392 | 0.321 | 0.38 |
| P2 allD start | 11 | 20 | 0.230 | 0.435 | 0.336 | 0.40 |

- **Level 2:** (a) P2 keeps defectors out *and* keeps punishment in 9/20 seeds (15 needed): **fails**.
  (c) X2 keeps defectors out in 0/20 (≤ 5 needed): holds. Verdict **NOT MET**.
- **Level 1 from a foothold:** P2 11/20 (15 needed), X2 0/20. Verdict **NOT MET**.

What the numbers show, descriptively:

- **The miss is narrow.** Every one of the 20 P2 seeds holds defectors below the neutral reference (D
  0.20-0.26 against 0.334) and keeps punishers at about 0.43 against a bar of 0.25. The registered margin
  (0.1 below neutral) is met by 12/20 seeds long-run and 11/20 over the last 200 periods, 9/20 in both.
- **Large difference from the mechanism-off control:** mean D, P2 minus X2 (common start, paired by seed):
  −0.47, bootstrap 95% interval [−0.48, −0.46]. With punishment off, defectors reach 0.70 and grass falls
  to 0.22; with it on, grass stays at 0.40.
- **The start hardly matters with punishment on:** from all-defector groups with mutation only (P2 allD),
  the population reaches the same state as from all-punisher groups (D 0.230 both). Descriptive only; the
  registered level-1 test used the foothold start.
- **Group conflict adds to punishment:** without it (Z2, coin-flip conflicts) D is 0.287, between P2 (0.230)
  and neutral (0.334).
- **Smaller groups pass, larger fail (descriptive):** at n = 8, P2 keeps defectors out in 17/20 (common)
  and 17/20 (foothold); at n = 64 in 0/20 (D 0.30). X2 0/20 at both.
- **One plausible reading of the narrow miss** (not tested): with mutation at 1% per period switching to
  either other type, even the best cells keep a defector share near 0.18-0.20 (step 1 PUN at n = 4 and 8:
  D 0.18; step 2 at n = 8: 0.20). So the bar of 0.1 below the neutral 0.334 (0.234) sat close to that floor.
  Boyd et al.'s own base model in step 1 sits at D = 0.31 at n = 32, which would also miss this bar; the
  commons version did better on this measure (0.23). The bar was set before running and stands.
- **X2 runs sharing a seed coalesce:** X2 from the common, foothold and allD starts reach identical states
  between periods 450 and 1,000 in each seed (shared random numbers and strongly contracting dynamics), so
  their long-run numbers are identical. Not a bug, but the X2 starts are not independent replicates of each
  other.

### Prediction vs outcome

| Prediction (PREREG.md) | Outcome |
| --- | --- |
| Step 1 REPLICATED ~80% | REPLICATED (n = 64 by 0.01) |
| Step 2 level 2 MET ~35% | NOT MET (9/20 vs 15; narrow) |
| Step 2 level 1 from a foothold ~20% | NOT MET (11/20 vs 15) |

### Decision

Steps 1 and 2 have run once each and the registered hard stop is reached. In this model, punishment strongly
lowers defection relative to its mechanism-off control and keeps punishers common, but the registered level-2
bar was not met. Neither a rerun with other parameters (for example a lower mutation rate, which the paper
reports raises cooperation) nor step 3 (energy-threshold births in place of imitation) is run without a new
agreement with the user.

## 2. Step 3: births at an energy threshold (2026-12-11)

Pre-registration: [PREREG_STEP3.md](PREREG_STEP3.md) (after the user's go-ahead; revised once after a Codex
review before any step-3 run; committed and pushed as `13b36de` before the run). One change from step 2:
imitation of higher payoffs and per-period mutation are replaced by births at an energy threshold (B = 2.5,
mutation 0.02 per birth, offspring replaces another group member, 1% disperse). Bar unchanged from step 2.

```bash
.conda/bin/python -m ecological_models.altruistic_punishment.run step3 --out ecological_models/altruistic_punishment/data/step3 \
    --step1-verdict ecological_models/altruistic_punishment/data/step1/verdict.json
```

400 runs in 63 s (23:43-23:44 CET), 30 cores. Raw output: `data/step3/`. No step-3 run of any kind was made
before this one. Codex review: no bug found in the births code; its points on over-stated calibration
wording, V1 and missing tests were taken into the registration and tests before the run (34 tests).

### Validity checks

- **V1 passed:** neutral reference D = 0.339 (common) and 0.335 (foothold) long-run, 0.340 and 0.337 over the
  last 200 periods (allowed 0.30-0.37).
- **V2 failed:** realised births per individual per period in P3 common were **0.31**, outside the registered
  0.35-0.65. As registered, the verdict stands but step 3 ran on a **slower time scale than step 2** (about
  0.3 against about 0.5 replacements per individual per period): an individual that is replaced loses its
  stored energy, which the calibration ignored (Codex had flagged this). In the neutral arm the rate was
  0.50, because there every payoff is exactly B/2 and births synchronise; the neutral arm therefore turns
  over faster than the other arms.

### Verdicts (n = 32, m = 0.01)

Bar for "keeps defectors out": D ≤ D_ref − 0.1 (0.239 common, 0.235 foothold), long-run and over the last 200
periods; "keeps punishment": P ≥ 0.25 in both windows.

| Cell | Seeds keeping D out | Keeps P | Mean D | Mean P | Mean C | Mean grass |
| --- | --- | --- | --- | --- | --- | --- |
| P3 common | 12 (jointly with P) | 20 | 0.193 | 0.555 | 0.252 | 0.42 |
| X3 common | 0 | 0 | 0.759 | 0.122 | 0.119 | 0.19 |
| P3 foothold | 16 | 20 | 0.196 | 0.554 | 0.250 | 0.42 |
| X3 foothold | 0 | 0 | 0.758 | 0.122 | 0.120 | 0.19 |
| N3 common / foothold | - | 20 / 20 | 0.339 / 0.335 | 0.33 | 0.33 | 0.50 |
| Z3 common (no group selection) | 0 | 20 | 0.326 | 0.441 | 0.233 | 0.36 |
| P3 allD start | 19 | 20 | 0.188 | 0.562 | 0.250 | 0.42 |

- **Level 2 (primary): NOT MET.** (a) P3 keeps defectors out and keeps punishment in 12/20 seeds (15
  needed); (c) X3 0/20 (holds).
- **Level 1 from a foothold (secondary): MET.** P3 16/20 (15 needed), X3 0/20. This is spread from one
  all-punisher group among 127 all-defector groups, against a same-batch neutral reference; it is not spread
  from scattered rare mutants and not the fixation criterion (rho_C > 1/N) of level 1.

### Descriptive

- **Where the level-2 test missed:** 18/20 P3 common seeds met the bar long-run (D 0.15-0.25, median 0.19);
  13/20 met it over the last 200 periods (0.13-0.27). All 20 were below the neutral reference in both
  windows; punishers stayed above 0.5 on the long-run average in every seed (lowest value over the last
  200 periods: 0.46).
- **Difference from the mechanism-off control:** mean D, P3 − X3 (common): −0.57, bootstrap 95% interval
  [−0.58, −0.55] (unpaired). Grass 0.42 against 0.19.
- **The three starts end with similar mean defector shares** (mean D at the end: common 0.205, foothold
  0.190, allD 0.181; from all-defector groups the defector share falls from 0.99 to 0.20 by period 1,000).
  Their pass counts differ (12, 16, 19). One possible reading is that these are noisy readings of similar
  states close to the bar; no test of that was registered, and the common start's mean D was still creeping
  up between periods 1,000 and 2,000 (0.18 to 0.21), so it is not established. The registered verdicts
  stand as they are, one met and one not; the pass counts do not show that spreading is easier than
  keeping.
- **Conflicts that the better-grassed group tends to win mattered at these settings:** when conflicts still
  happen but a coin decides the winner (Z3), defectors sit at about the neutral level (0.33) although
  punishers stay common (0.44). In step 2 the same arm was at 0.29. One unreplicated contrast per step.
- **Other cells (same bar, n = 32 reference):** n = 8: 19/20 and 20/20; n = 64: 18/20 and 15/20; dispersal
  m = 0.05: 20/20 (D 0.125). X3 0/20 everywhere. At these settings the cell with
  more dispersal had fewer defectors; this is one unreplicated cell, unexplained, and says nothing general
  about Boyd et al.'s expectation that such a process fails under genetic transmission.
- **Against step 2** (imitation): P common D 0.193 against 0.230, punishers 0.56 against 0.43, pass count 12
  against 9. Not a clean comparison: time scale (V2) and mutation input also differ.

### Prediction vs outcome

| Prediction (PREREG_STEP3.md) | Outcome |
| --- | --- |
| Level 2 MET ~20% | NOT MET (12/20 vs 15) |
| Level 1 from a foothold MET ~12% | MET (16/20; 15 needed) |

### Decision

Step 3 has run once and its hard stop is reached. With births instead of imitation, punishment with group
conflict held defectors at about 0.19 against 0.76 without punishment and 0.34 under neutral drift, and a
single punisher group spread through a defector population in the registered test; the registered level-2
bar was missed for the second time (12/20). Open, and not run without a new agreement with the user:
starvation and variable group size; a PredPreyGrass port (which has no group conflict yet); any rerun.

## 3. Step 4: starvation and variable group size: **STOPPED at the design stage for futility** (2026-12-12)

Requested by the user on 2026-12-11 ("starvation and variable group size"). Nothing was registered or run in
the module; no `model_step4.py`, no pre-registration. The stop was decided by the user on 2026-12-12 after the
design analysis below.

**How the design was done.** Three independent designs, each with allowed computations only (single-type
worlds, type-neutral worlds, mean-field and closed-form estimates; no mixed-type run with punishment), then
three independent critiques. Raw output: [`data/step4_design/`](data/step4_design/)
(`designs_and_critiques.json` holds the six reports; the subfolders hold the scratch code and its output).

Values of M and eps below are design values expected from scratch analysis, not measured or registered.

| Design | Main rules | Predicted level 2 | Predicted foothold |
| --- | --- | --- | --- |
| A, minimal change | step 3 plus income luck, metabolic cost M ≈ 1.27, death at E ≤ 0, birth at E ≥ 2B; conflict rate converted to step 3's conflicts per birth (eps ≈ 0.0035) | ~8% (~45% predicted with the literal eps = 0.015) | ~1-2% |
| B, ecological realism | no baseline income, meals with probability 2aG, M = 0.25, grass floor, conflict decided by numbers, literal eps | ~28% | ~30% |
| C, validity first | step 3's payoff plus M ≈ 1.33 and Gaussian luck, even split at birth, conflict on size-weighted grass, eps ≈ 0.0069, gates on neutral and all-over-grazer worlds | ~8% (3-15%) | ~1% |

**What the analysis found** (estimates from scratch code and closed-form arguments, not from registered runs):

- **Regulation and selection strength appear tied.** Design C estimated selection against a lone
  over-grazer in a persisting group at about 0.75 per generation, against step 3's about 0.18. In C's scan,
  the luck level needed to bring selection near step 3's (SD about 2.4) made isolated groups die out
  (128/128 within 2,000 periods); at C's chosen SD = 1 only a few isolated groups died out. On these
  estimates, step 4 could not change only the ingredient and keep step 3's balance between within-group and
  between-group selection.
- **Cooperative groups were estimated to lose part of their conflict advantage.** In single-type scratch
  runs, all-restrainer groups settle at about 32 members and grass 0.50, all-over-grazer groups at about 25
  and 0.29, so the advantage a restrainer group has in conflict shrinks (in A from 0.70 to 0.61). Over-grazer
  groups become nearly closed to cooperators, so occupied over-grazer territories are won back mainly
  through conflict; empty patches can be recolonised by dispersers.
- **The individual-share outcome would change mechanically.** The registered threshold stays the same, but
  over-grazer groups hold fewer members, so the defector share among individuals falls even when defectors
  hold as many territories. The critics required territory-weighted shares to be reported beside it.
- **The conflict clock is a fork that could swing the verdict.** Births per individual per period fall from
  0.31 to about 0.07-0.14. Keeping step 3's conflicts per generation gives the ~8% above; keeping the literal
  eps = 0.015 per period gives about 4 times more conflicts per generation (~45% predicted in A). The latter
  would not preserve step 3's conflicts-per-birth scale: it strengthens between-group selection relative to
  step 3.
- **Foothold spread was predicted to be very unlikely.** Under C's closed-form assumptions a single punisher
  group is lost early with probability about 0.58, so at most about 42% of seeds can spread; the implied
  binomial chance of 15/20 is about 0.3%.
- **Design B found a different mechanism.** Without baseline income, all-over-grazer groups boom, crash and
  die out (median 100-145 periods in scratch runs) while all-restrainer groups are stable, so emptied patches
  can be recolonised by dispersers from restrainer groups, a route to between-group selection besides
  conflict. All three critics ruled B out as step 4: it changes at least five rules at once, and its effect depends on a grass-floor parameter with no counterpart in steps 1-3. It would be a new
  rung, not step 4.

**Decision.** The designs closest to step 3 (A and C; C ranked first by all three critiques, A second by two
of them) predict level 2 at about 8%, below the ~20% futility line of PredPreyGrass/CLAUDE.md (section 3.7).
Judging that a miss would not change the next decision, the user stopped step 4 here; no registered run
tested the prediction. No prediction was registered, so
there is no prediction-vs-outcome row; the estimates above stay as design-stage estimates only.

**The punishment line is closed** (steps 1-3 run, step 4 stopped at design). Open and not started without the
user: demographic burn-out with recolonisation (design B) as its own rung; a PredPreyGrass port.
