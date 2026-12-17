# Gavrilets (2012) toy check: results

Pre-registration and model: [README.md](README.md).

## 1. Step 0, engine check (2026-12-08): not met as registered; step 1 not run

Pre-registration and code: commit 5cb0642. Run command: `./.conda/bin/python -m pair_bonding.gavrilets2012.run`
(12 runs, under a minute). Raw output: [data/engine/](data/engine/), verdict in
[data/verdict_engine.json](data/verdict_engine.json).

Mean provisioning effort p at generation 4,000 (mate-provisioning model, N = 8, α = 3, β = 1):

| Arm | Paper | Band | Start p = 0.2 (seeds 100, 101, 102) | Start p = 0.8 (seeds 100, 101, 102) | In band | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| S3_gamma08 (γ = 0.8) | 0.84 | 0.78-0.90 | 0.793, 0.834, **0.700** | 0.838, 0.840, 0.851 | 5 of 6 | met |
| S3_gamma06 (γ = 0.6) | 0.57 | 0.45-0.70 | **0.397, 0.313, 0.364** | 0.555, 0.571, 0.556 | 3 of 6 | not met (5 needed) |

**Verdict: step 0 is not met.** By the registered rule step 1 (the pair-bonding model) was not run.

### What the runs show (looked at after the verdict, not registered)

- All six runs that started at p = 0.8 ended within 0.02 of the paper's values (0.84 and 0.57) and of the
  values from the paper's formula (0.85 and 0.57).
- The runs that started at p = 0.2 were still rising at generation 4,000 and had not arrived. Mean p at
  generations 0, 1,000, 2,000, 3,000 and 4,000:
  - γ = 0.6: 0.200, 0.207, 0.247, 0.301, 0.397 (seed 100); 0.200, 0.209, 0.227, 0.262, 0.313 (seed 101);
    0.200, 0.205, 0.249, 0.329, 0.364 (seed 102).
  - γ = 0.8: 0.200, 0.330, 0.528, 0.683, 0.793 (seed 100); 0.200, 0.346, 0.624, 0.741, 0.834 (seed 101);
    0.200, 0.250, 0.366, 0.581, 0.700 (seed 102).
- The paper's formula has a single resting point for these settings (p rises from any low value), so the
  low-start runs are expected to arrive there, given more time. This was not run.
- The split into providers and fighters that the paper reports for γ = 0.6 is not visible in the final
  allele histograms at generation 4,000 (one cluster in each run).

**Reading, with its limits.** The failure fits a run that is too short for our low start, and does not
point to an error in the rules of the model: where the population starts near the paper's value it stays
there, and where it starts far away it moves toward it at a speed set by new mutations (every individual
starts identical here; the paper does not state its starting values, and a varied start would move faster).
This reading was made after seeing the data. It is not a pass. The missing split at γ = 0.6 is a second
difference from the paper that the reading does not explain.

*Corrected 2026-12-17 (section 4): the paper's figure does show its starting values, about 0.1 and 0.9. Its low
start was lower than ours and still arrived by about generation 1,500, so the low start does not explain the
failure. The rebuild is slower than the paper.*

**Open for the user's decision.** No amendment has been made. One option is to register an amended step 0
that gives the low-start runs time to arrive (the same 12 runs to 20,000 generations, the same bands, means
over the last 10% of the run), and to go on to step 1 only if that is met.

### Reviews

Codex (gpt-6.1-sol, medium) reviewed the model, the analysis and the pre-registration before any run. It
found no error in the model code. Four points were taken over before the runs: run files are validated
before a verdict; R2 became an end-state test with a 0.10 gap; the wording of H_choice was narrowed; direct
tests of pair drawing and of independent inheritance were added. A targeted re-review of those changes
found no defect.

## 2. Step 0, amended engine check (2026-12-08): met

Amendment: commit 5e9d159 (written after section 1's data, agreed with the user before the run; Codex's
check of the amendment found no defect). Same run command; 12 runs to 20,000 generations. Raw output:
[data/engine_amended/](data/engine_amended/), verdict in
[data/verdict_engine_amended.json](data/verdict_engine_amended.json).

Mean provisioning effort p over generations 18,500 to 20,000:

| Arm | Paper | Band | Start p = 0.2 (seeds 100, 101, 102) | Start p = 0.8 (seeds 100, 101, 102) | In band | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| S3_gamma08 (γ = 0.8) | 0.84 | 0.78-0.90 | 0.841, 0.844, 0.847 | 0.840, 0.843, 0.842 | 6 of 6 | met |
| S3_gamma06 (γ = 0.6) | 0.57 | 0.45-0.70 | 0.559, 0.561, 0.558 | 0.558, 0.559, 0.560 | 6 of 6 | met |

**Verdict: the amended step 0 is met**, so step 1 runs as registered.

Reported, not tested:

- The low-start runs arrived between generations 4,000 and 12,000 (γ = 0.6, seed 100: 0.397, 0.477, 0.550,
  0.566, 0.571 at generations 4,000, 8,000, 12,000, 16,000 and 20,000).
- **The split into two types at γ = 0.6 appeared in all six runs.** At generation 20,000 the gene values
  sit in two clusters, below 0.1 (about 44%) and above 0.9 (about 56%), with 0 to 2 of 6,400 gene copies in between; in section 1,
  at generation 4,000, there was one cluster. At γ = 0.8 there is one cluster around 0.85 in every run, as
  the paper describes. The second difference from the paper noted in section 1 is gone.

**Limits.** The amendment came after the first check's data, so this pass is weaker evidence than a pass of
the first check would have been. The paper's runs reached these values within 4,000 generations and ours
needed longer from the low start; the paper's text does not state its starting values (its figure shows them, see
section 4), and the difference is not explained here. Agreement on the simple model does not show that the pair-bonding rules are rebuilt
correctly; that is what step 1 tests.

## 3. Step 1, the pair-bonding model (2026-12-08): R1 not met (three of four arms reproduced; arm D unfinished), R2 not met, H_choice met

Pre-registration: commit 5cb0642 (step 1 unchanged by the amendment 5e9d159). Same run command; 50 runs,
about 40 minutes. Raw output: [data/main/](data/main/), verdict in
[data/verdict_main.json](data/verdict_main.json). Means over the last 10% of each run, then over 10 seeds.

| Arm | Setting | Paper (one run): p, f | Here: mean p (range over seeds) | Here: mean f (range) | Seeds that count | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| A | N = 8, ε = 0.05, σ = 0.25 | 0.01, 0.08, no shift | 0.003 (0.002-0.004) | 0.13 (0.08-0.23) | 10 of 10 | met |
| B | N = 8, ε = 0.05, σ = 1 | 0.80, 0.85, shift | 0.78 (0.78-0.79) | 0.85 (0.79-0.88) | 10 of 10 | met |
| C | N = 16, ε = 0.10, σ = 0.25 | 0.01, 0.07, no shift | 0.002 (0.002-0.002) | 0.09 (0.06-0.14) | 10 of 10 | met |
| D | N = 16, ε = 0.10, σ = 1 | 0.65, 0.70, shift | 0.27 (0.05-0.51) | 0.49 (0.20-0.69) | 2 of 10 | **not met** (8 needed) |
| E (ours) | arm B with ω = 0 | not in the paper | 0.34 (0.26-0.38) | 0.06 (0.04-0.10) | f low in 10 of 10 | see H_choice |

- **R1, replication: not met.** Arms A, B and C are met in all 10 seeds; arm D in 2 of 10.
- **R2, rank pattern at the end: not met**, because it needs arm D. In arm B it holds in 10 of 10 seeds: the
  weaker half of the ranks has mean p 0.99, the top rank 0.08 to 0.26.
- **H_choice, our addition: met.** Without the pairing preference faithfulness stays low in 10 of 10 seeds
  (mean 0.06 against 0.85 in arm B), and mean p is 0.44 lower than in arm B (0.34 against 0.78; bar 0.20).

No group ever had to be filled with sons from outside, in any run.

### What the runs show (looked at after the verdict, not registered)

- **Arm D was still moving when it ended.** In all 10 seeds mean p and mean f were rising at generation
  145,000, and the ranks had switched to provisioning from the weakest upward: between 0 and 9 of the 16
  ranks had p above 0.5 at the end, all of them among the ten weakest ranks, though not in strict order
  (in seed 201 the sixth weakest was at 1.0 and the fifth at 0.4). Example, seed 203: mean p 0.03, 0.08,
  0.14, 0.34, 0.54 at generations 29,000, 58,000, 87,000, 116,000 and 145,000; p by rank at the end 1.0 for
  the five weakest, 0.0 for the five strongest. The paper's single run had reached p 0.65 and
  f 0.70 by then. So in arm D the process the paper describes is seen under way, but slower than in the
  paper, and its end state was not reached and not tested.
- **The same slowness was seen in the engine check** (section 1): from a start without any variation our
  populations need more generations than the paper's figures show. The cause is not known; the paper does
  not state its starting values. *(Corrected 2026-12-17: its figures show them. In Figure 1 they are the same
  as ours, about 0; in the engine check its low start was about 0.1 and ours 0.2. See section 4.)*
- **Arm B, order of switching** (reported as registered): the ranks pass p = 0.5 from the weakest upward,
  the first at about generation 30,000 to 45,000 and the sixth at about 70,000 to 90,000; the two strongest
  ranks never do (seeds 200 and 201; in seed 202 the second strongest switched and the third strongest did
  not). At the end the paired male fathers about 0.9 of his female's offspring.
- **Arm E, what "no choice" does:** the three weakest of eight ranks still switch fully to provisioning
  (p about 1.0) and the five stronger ranks stay at 0, where arm B has six ranks providing. Faithfulness
  stays near 0 and the paired male fathers about 0.2 of the offspring. So in this model weak males
  provision even without choice, because fighting gains them almost nothing; the pairing preference is what
  lets faithfulness rise and what carries provisioning up the ranks. *(Corrected 2026-12-17: the two weakest
  ranks switched in all 10 seeds, the third weakest in 7. In seeds 204, 207 and 209 it had mean p 0.07, 0.29
  and 0.13.)*

### Reading, with its limits

The registered verdict stands: the replication (R1) is not met, because the paper's N = 16 shift was not
reached within the paper's number of generations. Three of the four runs in the paper's Figure 1 were
reproduced in every seed, the N = 8 shift to within 0.02 of the paper's values, and the fourth shows the
same direction and the same rank order, unfinished. The arms differ from the paper in speed, consistently.
The open choices were not tuned and arm D was not run longer; that would be a second amendment and is the
user's decision. H_choice is our own test, in a rebuild whose replication was not met in full, and holds for
these settings only (N = 8, one value of each parameter). Nothing here says anything yet about PredPreyGrass.

**Hard stop reached.** No further run without the user.

## 4. Check against the paper's own figures (2026-12-17)

Not registered and no new runs; the verdicts above do not change. The article and its supplement were read again
next to the code, and the curves of Figure 1 and Figure S3a were read from the PDF (they are vector drawings, so
every rank's curve can be followed). The curves end within 0.02 of the values printed above each panel. Commands:
`./.conda/bin/python -m pair_bonding.gavrilets2012.digitise_paper_figures <pdf>`, then
`./.conda/bin/python -m pair_bonding.gavrilets2012.check_against_paper`. Output:
[data/check_against_paper.json](data/check_against_paper.json); curves:
[data/paper_fig1_curves.csv](data/paper_fig1_curves.csv),
[data/paper_figS3a_curve.csv](data/paper_figS3a_curve.csv).

**What agrees.** All equations (paternity, fertility, contest, pairing), the parameter values, the number of groups,
the mutation rule, the number of generations and the printed end values used in the registration are as in the
paper. In arm B the same six of eight ranks end as providers, and in arms A and C faithfulness wanders between 0
and about 0.3 as in the paper. The paper varied the pairing preference between 0.5 and 2 and never set it to 0, so
arm E is an addition, as stated.

**What was wrong in our text.**

1. *"The paper's four published outcomes."* Figure 1 shows four runs, but the supplement shows 162 (three group
   sizes, 54 settings each, one run per setting), and these four are among them. So four of 162 settings were
   tested. Read by eye from the numbers printed above the 162 graphs:

   | Differences in male strength | Runs | Shift to provisioning | In between (p 0.08 to 0.19) | No shift (p at most 0.02) |
   | --- | --- | --- | --- | --- |
   | small (σ = 0.25) | 54 | 14 | 1 | 39 |
   | medium (σ = 0.50) | 54 | 45 | 2 | 7 |
   | large (σ = 1) | 54 | 54 | 0 | 0 |

   "No shift with small differences" (arms A and C) therefore holds at the settings tested here, and not in
   general: in the paper the shift also comes with small differences in some settings where provisioning is more
   effective (α = 2, or γ = 0.75 with α = 1).
2. *"The paper does not state its starting values."* The text does not, the figures show them. In Figure 1 all
   traits start at about 0, as here. In Figure S3 the runs start at about 0.1 and 0.9 (from the average fertility
   at generation 0).
3. *The reason given for the failed first engine check* (our low start needed more time). The paper's low start was
   lower than ours and arrived much sooner, see below.
4. *"Unfinished"* for arm D suggested that the paper's run was finished. It was not: at generation 145,000 nine of its
   16 ranks provided fully, two more were on their way up (0.66 and 0.75) and average fitness was still rising.

**The rebuild is slower in every rise from a low start that could be compared.** First generation at which the level is
passed:

| Setting | Level | Paper (one run) | Here |
| --- | --- | --- | --- |
| Engine check, γ = 0.8, low start | p > 0.5 | 850 | 2,000, 2,000, 3,000 |
| | p > 0.8 | 1,470 | 3,500, 4,500, 5,000 |
| Arm B, N = 8 | f > 0.25 | 20,500 | 24,000 to 40,500 (10 of 10 seeds) |
| | f > 0.65 | 31,500 | 35,500 to 56,000 (10 of 10) |
| Arm D, N = 16 | f > 0.25 | 26,500 | 54,500 to 141,000 (9 of 10; one seed never) |
| | f > 0.65 | 54,000 | 119,000 to 141,500 (5 of 10; five never) |

(Here one record per 500 generations. In the engine check p is worked out from average fertility in both columns.)
In the other engine setting (γ = 0.6) only the values at generation 4,000 were compared: 0.31 to 0.40 here from the low
start, 0.57 in the paper. Speed was not compared for the high starts.
At the last generation arm D had mean p 0.30 (0.06 to 0.54) and mean f 0.53 (0.21 to 0.73), against 0.65 and 0.70.
The engine check is also slower between p = 0.5 and p = 0.8 (1,500 to 2,500 generations against about 620), when
the population already varies, so a start without variation is not enough to explain it either. In arm B most of the
delay comes early: from f = 0.25 to f = 0.65 took 10,000 to 22,500 generations, against 11,000 in the paper. In arms A
and C the paper prints p = 0.01 and the rebuild has 0.002 to 0.004, also a little lower in every seed.

**Reading.** In the two engine settings and in arm B the rebuild ends where the paper ends; its speed differs.
With groups of 16 the end was not reached, so whether it would be the same is not known. The cause is not known. Two of our choices could matter and were not
tested:

- *How the two gene copies make a trait.* Here the trait is their mean, so a mutation of at most 0.05 in one copy
  changes the trait by at most 0.025. The supplement only says "additive". If the paper added the two copies, each
  mutation had twice the effect on the trait, which could change how fast traits evolve.
- *How groups are regulated.* The supplement says "Selection was hard". Here every group keeps N of its own sons,
  which limits competition between groups to the daughters.

Testing either means new runs after the hard stop, with a choice changed after seeing the result. That is the user's
decision, and a match would be a repair made afterwards, not a pass of the registered test.

**Limits.** The paper shows one run per setting, so its speed is one draw; in every row of the second table
it lies outside the range of our runs. The counts in the first table were read by eye from small pictures.

**Review.** Codex (gpt-6.1-sol, medium) checked the code, the numbers and the wording against the paper's text. It found
no error in the code or the numbers and three statements that were too strong or misplaced; all three were changed.

## 5. Step 2: two open choices tested as the reason for the slower pace (2026-12-17): neither meets the criteria

Pre-registration: [PREREG2.md](PREREG2.md), commit bcb91fa. Run command:
`./.conda/bin/python -m pair_bonding.gavrilets2012.variants`; 200 runs in 41 minutes (22:55 to 23:36). Raw output:
[data/variants/](data/variants/), verdict in [data/verdict_variants.json](data/verdict_variants.json). Progress was checked
during the run; no trait value was looked at before the job had ended.

`sum`: the two gene copies are added instead of averaged, so a mutation has twice the effect on the trait. `group`: productive
groups fill more places with their sons. `base`: the rebuild of step 1 (its engine check run again from the paper's starting values,
0.1 and 0.9).

| Test | Bar | `base` | `sum` | `group` |
| --- | --- | --- | --- | --- |
| 1. Engine, γ = 0.8: runs in band at generation 4,000 | 16 of 20 | 11 | **20** | **18** |
| 1. Engine, γ = 0.6: the same | 16 of 20 | 10 | **20** | **16** |
| 2. Arms A, B, C, D: seeds that count | 8 of 10 each | 10, 10, 10, 2 | **10, 10, 10, 10** | 9, 10, 10, 3 |
| 3. Times with the paper's value in the range | 4 of 6, and at least 1 of 2 in each setting | 0 | 4 (engine 2, **arm B 0**, arm D 2) | 0 |
| **Meets the repair criteria** | all three | no | **no** | **no** |

First generation at which a level is passed: range of 10 seeds, and their median divided by the paper's value (below 1: faster than
the paper). In the engine rows p is worked out from average fertility, for the paper and the runs alike, as registered.

| Time | Paper | `base` | `sum` | `group` |
| --- | --- | --- | --- | --- |
| Engine, γ = 0.8, low start: p > 0.5 | 850 | 2,310 to never (3.8) | 780 to 1,330 (1.2) | 1,530 to 2,670 (2.8) |
| the same: p > 0.8 | 1,470 | 3,970 to never | 1,180 to 1,990 (1.2) | 3,300 to never (2.6) |
| Arm B (N = 8): f > 0.25 | 20,500 | 24,000 to 40,500 (1.5) | **8,500 to 14,000 (0.5)** | 24,500 to 40,500 (1.6) |
| the same: f > 0.65 | 31,500 | 35,500 to 56,000 (1.5) | **13,000 to 19,500 (0.5)** | 44,000 to 59,500 (1.5) |
| Arm D (N = 16): f > 0.25 | 26,500 | 54,500 to never (3.4) | 14,500 to 40,500 (0.9) | 40,000 to never (3.3) |
| the same: f > 0.65 | 54,000 | 119,000 to never | 29,500 to 64,000 (0.8) | 102,500 to never |

**Verdict: neither choice meets the criteria.** `sum` fails on one point: in arm B all 10 seeds are about twice as fast as the paper.
`group` hardly changes the pace and misses tests 2 and 3.

**The rule that decides this was added late.** The first draft of the registration asked only for 4 of 6 times, which `sum`
would have met. "At least one in each setting" was added after Codex's review pointed out that a whole setting could stay
unmatched. Both the review and the change came before any run (they are in the registered commit).

What does agree with the paper under `sum`, so that the result is not read as "no effect":

- all four runs of Figure 1 are reproduced in 10 of 10 seeds by step 1's own test R1, arm D with mean p 0.63 and f 0.74 (last 10%
  of the run) against the paper's 0.65 and 0.70;
- the engine check holds at the paper's 4,000 generations from both starts;
- looked at afterwards, not registered: at γ = 0.6 the split into providers and fighters was nearly complete at generation 4,000 in
  16 of 20 runs (less than 5% of the gene copies between 0.1 and 0.9), as in the paper's figure, against 0 of 20 in `base`; and arms B
  and D both show step 1's rank pattern in 10 of 10 seeds.

**Reading.** As registered: neither choice passes, so the cause of the different pace stays unknown. The paper's word "additive" fits
added and averaged copies alike and does not say which was used. With added copies the engine check and groups of 16 agree with the
paper on the registered tests, but groups of 8 are then too fast, where with averaged copies they were too slow. In the paper f passes 0.25 1.3
times later with groups of 16 than with groups of 8; here the medians differ 2.3 times (`sum`), 2.7 (`group`) and 2.8 (`base`). So no
version gives the paper's two speeds together; something else in the rebuild may differ. Also looked at afterwards: in arm D of
`sum` provisioning rises too fast in the later part (mean p passes 0.5 at a median of about 51,000 generations, paper 84,500). The paper
shows one run per setting, so its speed is a single draw.

The verdict of step 1 is unchanged: the replication as registered was not met in full. That `sum` meets R1 is a result found
afterwards, with a choice changed because the first one failed. Arm E (random pairs, our own addition) was not run with `sum`
in this step; it was run later the same day, see section 6.

**Predictions against outcome:** `sum` 35%, `group` 7%, at least one 40%; none met. The registered worry that `sum` would
overshoot in arm B is what happened.

**Hard stop reached again.** No combination, no other values, no further run without the user.

**Review.** Codex (gpt-6.1-sol, medium) checked section 5 against the registration and the runs: verdict, numbers and the note on the
late rule are right. It found "repairs most of the difference" stronger than the registration allows when neither choice passes, and the
engine's p not labelled as worked out from fertility; both were changed.

## 6. Step 3: the test of random pairs repeated with added gene copies (2026-12-17): H_choice met

Pre-registration: [PREREG3.md](PREREG3.md), commit 5ce8ff0. Run command:
`./.conda/bin/python -m pair_bonding.gavrilets2012.variants_choice`; 10 runs in about 5 minutes (23:46 to 23:51). Raw output:
[data/variants/sum/](data/variants/sum/) (files `E_N8_...`), verdict in
[data/verdict_variants_choice.json](data/verdict_variants_choice.json). The results were first looked at after all runs had ended.

Arm E is arm B (N = 8, σ = 1) with pairs formed at random (ω = 0). Means over the last 10% of each run; in brackets the range over 10
seeds. Added copies: this step, with arm B from step 2. Averaged copies: step 1.

| | Bar | Added copies (`sum`) | Averaged copies (step 1) |
| --- | --- | --- | --- |
| Seeds with mean f below 0.25 in arm E | 8 of 10 | **10** | 10 |
| Mean p of arm E below that of arm B | at least 0.20 | **0.40** | 0.44 |
| **H_choice** | both | **met** | met |
| Mean f, arm E against arm B | | 0.07 (0.05-0.09) against 0.85 | 0.06 (0.04-0.10) against 0.85 |
| Mean p, arm E against arm B | | 0.39 (0.38-0.50) against 0.79 | 0.34 (0.26-0.38) against 0.78 |
| Paired male's share of the offspring, arm E against arm B | | 0.25 against 0.91 | 0.22 against 0.91 |
| Ranks with p above 0.5 at the end, arm E | | 3 in nine seeds, 4 in one (seed 209) | 3 in seven seeds, 2 in three |
| the same, arm B | | 6 in all ten | 6 in all ten |
| Highest f in any run of arm E | | 0.29 (seed 209, before generation 18,000) | 0.20 |

The ranks that provide in arm E are always the weakest ones.

**Verdict: H_choice met with added copies.** As registered, this means that both versions pass the bars at this one setting (N = 8, one
value of each parameter). It does not show that the effect has the same size in both versions, or that other settings agree. The verdicts
of steps 1 and 2 are unchanged: the replication is not met in full, and the cause of the different pace is unknown.

**Prediction against outcome:** met, predicted at about 85%.

**Hard stop reached again.** No further run without the user.
