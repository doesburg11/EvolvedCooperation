# Level 3 ("arises") by the full test: results (run 2026-12-20)

Pre-registration: `README.md` (revision R1, agreed with the user 2026-12-20; amendment A1, code fixes after the Codex
review, before any registered run). Code at commit d5511d0 (`main`). Both parts ran on the user's machine as systemd
user units, one after the other, each walking through its registered stages in order:

| Part | Unit | Start - end (CET, 2026-12-20) | CPU time (sum of run times) | Raw output |
| --- | --- | --- | --- | --- |
| A: Kanwal & Gardner | `kg-level3` | 21:00 - 21:44 | burn-in about 0.6 h, Stage 0 4.2 h, Stage 1 8.5 h, dilemma under 0.1 h | `~/simulation_results/kg_level3/` |
| B: IR rung 17b | `ir-level3` | 21:44 - 21:55 | 4.4 h (300 runs) | `~/simulation_results/ir_level3/` |

Commands: `./.conda/bin/python -m ecological_models.density_dependent_dispersal.run_lineage_test <stage>` (stages
`burnin 0 1a interim 1b dilemma analyse`) and
`./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level3_markers.run <stage>`
(`0 1a interim 1b analyse`). Summaries (committed): `density_dependent_dispersal/data/level3/*.json` and
`nowak_mechanisms/indirect_reciprocity/ladder/level3_markers/data/*.json`. No partial result was looked at while the
runs were going; the interim decisions were made by the runners' registered rules.

## Verdicts

| Part | Arises | Lasts | Level-1 run | Dilemma | Label |
| --- | --- | --- | --- | --- | --- |
| A: Kanwal & Gardner (help to patch-mates) | **passed** (both cells) | not tested | not tested | **yes** (both cells) | **level 3, dilemma** |
| B: indirect reciprocity, rung 17b's model | **passed** | not established (partial tests, from earlier rungs) | not tested | not shown in this test | **level 3** (see Part B, dilemma) |

These are the first entries of the project that reach a level by the framework's full test. Both are models outside
PredPreyGrass, so the core test of PredPreyGrass CLAUDE.md section 6 is not touched.

## Part A: Kanwal & Gardner, rare helper lineages against neutral markers

**Disclosure (repeated from the README).** Before registration, a reviewer's pilot (fixed dispersal, seeds 1-16, F =
250) showed helper outcomes for this part: about 5-10 at n = 2 and about 1.00 at n = 5 at generation 100. The
registered design then changed the dispersal genes (burn-in) but kept the cells, helper values, seeds, founder rule,
horizon and bars.

**Burn-in (no helping, dispersal genes evolving under the authors' rule, 5,000 generations).** Density dependence was
active in both cells: mean b1 / b2 over the last 500 generations 0.45 / 1.18 at n = 2 and 0.26 / 1.06 at n = 5 (first
500 of the last 1,000: 0.44 / 1.14 and 0.25 / 0.96, so b2 was still drifting up slowly). Dispersal attempts per
survivor 0.264 (n = 2) and 0.099 (n = 5), close to the Stage M T arm (0.26 and 0.10). No empty-patch refills.

**Stage 0 (two marker groups, both arms, 30 seeds).** Half-widths of the 95% interval of ln(group 1 / group 2) at
generation 100:

| F | n = 2, T | n = 2, X | n = 5, T | n = 5, X |
| --- | --- | --- | --- | --- |
| 100 | 0.195 | 2.40 | 0.217 | 0.901 |
| 250 | 0.130 | 1.73 | 0.157 | 0.502 |
| 500 | 0.101 | 1.15 | 0.126 | 0.386 |

No candidate met the 0.20 bar in all four combinations (X drifts far more than T, as the review expected), so the
registered fallback **F = 500** was used. Every interval contained 0 (reported only). Runs with an empty marker group
at generation 100 in X: 23, 11 and 7 of 30 (n = 2) and 12, 2, 0 (n = 5) for F = 100, 250, 500.

**Interim (seeds 300-314, T, primary helper value).** Pooled helpers / markers at generation 100: 65.8 (n = 2) and
7.85 (n = 5), both above 1.0: both cells continued.

**Stage 1 (30 seeds per cell and arm; generation 100; R = Σ helper breeders / Σ marker breeders, run-bootstrap 95%
intervals).** Helper values: 0.384 (n = 2) and 0.306 (n = 5; the runner's three-decimal value of the Stage M mean,
written 0.307 in the README's rounded text).

| Cell, z_h | R_T [95%] | R_X [95%] | lower bound R_T / R_X | (a) | (b) | (c) | Cell |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **n = 2, 0.384** | **64.0** [57.9, 71.5] | 1.81 [0.58, 6.26] | 10.2 | met | met | met | **passes** |
| **n = 5, 0.306** | **7.72** [7.04, 8.50] | 1.25 [0.90, 1.74] | 4.41 | met | met | met | **passes** |
| n = 2, 0.1 (secondary) | 5.80 [5.27, 6.42] | 2.08 [1.02, 3.86] | 1.49 | met | not met | met | does not pass |
| n = 5, 0.1 (secondary) | 3.09 [2.79, 3.41] | 0.84 [0.54, 1.30] | 2.35 | met | met | met | passes |

Validity: runs with no marker breeders at generation 100 in X: 4 of 30 (n = 2, primary; limit 5), 3 (n = 2,
secondary), 0 at n = 5; none in T. No bootstrap resample was dropped. Empty-patch refills: 3 in the n = 2 T arm (primary
helper value), none elsewhere. **Verdict: arises passed (both cells).**

Reported, not tested: R_T at generations 25 / 50 / 100 / 200 was 2.8 / 7.9 / 64 / 2,528 (n = 2) and 1.4 / 2.4 / 7.7 /
70 (n = 5); R_X 1.0 / 1.2 / 1.8 / 0.7 and 1.0 / 1.0 / 1.2 / 1.6. The secondary cell n = 2, z_h = 0.1 failed only (b):
X's lower bound was 1.02, just above 1; (c) held.

**Dilemma (X arm, helpers starting at half of all breeders, 10 runs per cell, generation 100).** The helper share fell
to 0.085 (upper 95% bound 0.114) at n = 2 and 0.116 (0.122) at n = 5, both below 0.5: with relatedness removed and
helpers common, helpers lose. The group benefit follows from the survival rule (a patch of helpers survives at
0.5 + 0.5(1 − z)z > 0.5). **Dilemma: yes in both cells.**

**Reading (hedged).** Single helper founders, each alone in its patch, left many more breeders than neutral markers
placed the same way, and far more than in the arm where juveniles are shuffled across patches; in the shuffled arm
with helpers common, helping was lost. This is consistent with kin selection among patch-mates (non-offspring
relatives) promoting costly help from rare. It does not isolate relatedness: the shuffle also removes the helper's
cost when helpers are scattered (cost scales with the patch's mean help), changes kin competition and drift, and so
(b) was close to automatic; (c) carries the control. Fixed number of breeders, no energy, no movement.

**Predictions vs outcome.** R1 forecasts were made after the disclosed pilot.

| Forecast | Predicted | Outcome |
| --- | --- | --- |
| Burn-in leaves b1 ≠ b2 | 90% | yes |
| Stage 0 picks F = 500 | 60% | yes (fallback) |
| (a) at n = 2 / n = 5 | 85% / 35% | met / met |
| (c) given (a) | 80% | met in both |
| Arises passed in both cells / at least one | 25% / 70% | both |
| Dilemma yes in both cells | 85% | yes |

The miss is n = 5: the pilot with fixed dispersal showed R ≈ 1.0 there, while with evolved density-dependent dispersal
R_T was 7.7. One plausible explanation is the dispersal rule itself (the only intended difference), but the pilot also
used other seeds, F = 250 and fewer runs, so this is not established.

## Part B: indirect reciprocity, discriminators from 2% against neutral markers

**Stage 0 (calibration: both tagged groups defectors, 100 runs).** D > M in 6 runs, D < M in 3, ties 91 (two-sided sign
test p = 0.51): no block-position bias detected, Part B continued. Note the ties: 40 neutral defectors among 2,000
usually died out by state 1,000.

**Interim (seeds 5800-5849).** D > M in 28 of 50 test runs (bar 25): continued.

**Stage 1 (100 runs per arm, state 1,000; ties excluded from the tests).**

| | D > M | D < M | ties | one-sided sign test (D > M) |
| --- | --- | --- | --- | --- |
| A: reputations intact | **62** | 2 | 36 | p = 1.1 × 10⁻¹⁶ |
| S: reputations shuffled | 0 | 3 | 97 | p = 1.0 |

- (a) A: 62 ≥ 60 and p < 0.01: **met**.
- (b) S: p ≥ 0.05: **met**.
- (c) Fisher test on wins and losses (ties excluded), A against S: p = 0.0002 < 0.01: **met**.

**Verdict: arises passed.** Reported: discriminators took over (rung 17b's rule on the last 100 states) in 62 A runs
and 0 S runs; the 62 takeover runs are exactly the 62 with D > M (checked per run in the raw output). At states 100 / 300: A 62 / 5 / 33 and 62 / 5 / 33
(D > M / D < M / ties); S 7 / 14 / 79 and 0 / 4 / 96. Mean population over the last 100 states: 2,000 in A takeover
runs, 601 in S.

**Dilemma: not shown in this test.** The registered measure needs markers to out-grow discriminators in S (sign test
p < 0.05); that happened in 3 runs against 0 (p = 0.125), because both groups usually vanished. The group comparison
(measured with the mechanism on) held: 2,000 against 601. So this test's own dilemma measure was inconclusive at a 2%
start. Earlier records of the same model (rung 17a2) showed defectors taking over from a cooperative start with shuffled
reputations (0/100 kept), which is the basis of the re-grade's "dilemma: yes" for the ladder entry; that mark is
unchanged by this test, and this test adds nothing to it.

**Reading (hedged).** From 40 discriminators placed at random among 1,920 defectors, discriminators took over in 62 of
100 runs; with reputations shuffled (the only difference) in none. Against the neutral baseline the result is weaker
than the numbers suggest: neutral markers were alive at state 1,000 in only 2 of 100 test runs and 3 of 100 shuffled
runs (calibration: 3 marker groups and 6 DISC-labelled defector groups of 100 alive, 91 runs with both lost; no run went
extinct), so "D > M" mostly measures whether discriminators survived and spread, with markers almost always lost to
drift. It passed the registered comparison; it is growth from a scattered 2%
group of interacting discriminators, not from single lineages, with b / c = 3 assumed. Consistent with reputation-based
discrimination letting rare discriminators spread; it does not isolate the accuracy of reputations from other effects
of the shuffle.

**Predictions vs outcome.**

| Forecast | Predicted | Outcome |
| --- | --- | --- |
| Calibration passes | 85% | yes |
| (a) / (b) | 85% / 90% | met / met |
| Arises passed | 75% | passed |
| Dilemma yes | 85% | not shown |

The dilemma forecast was too optimistic: it did not foresee that markers would die out by drift in S as well, leaving
almost only ties.

## What follows

Grades and the re-grade addendum: PredPreyGrass `REGRADE_2026-12-19.md` (addendum of 2026-12-21). The site's
Experiment Map changes only after the user agrees with this reading. Lasts and level 1 for either model, or a port to
PredPreyGrass, need a new proposal and the user's approval.
