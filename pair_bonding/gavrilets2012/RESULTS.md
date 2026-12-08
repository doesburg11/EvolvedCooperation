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
needed longer from the low start; the paper's starting values are not stated, and the difference is not
explained here. Agreement on the simple model does not show that the pair-bonding rules are rebuilt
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
  not state its starting values.
- **Arm B, order of switching** (reported as registered): the ranks pass p = 0.5 from the weakest upward,
  the first at about generation 30,000 to 45,000 and the sixth at about 70,000 to 90,000; the two strongest
  ranks never do (seeds 200 and 201; in seed 202 the second strongest switched and the third strongest did
  not). At the end the paired male fathers about 0.9 of his female's offspring.
- **Arm E, what "no choice" does:** the three weakest of eight ranks still switch fully to provisioning
  (p about 1.0) and the five stronger ranks stay at 0, where arm B has six ranks providing. Faithfulness
  stays near 0 and the paired male fathers about 0.2 of the offspring. So in this model weak males
  provision even without choice, because fighting gains them almost nothing; the pairing preference is what
  lets faithfulness rise and what carries provisioning up the ranks.

### Reading, with its limits

The registered verdict stands: the replication (R1) is not met, because the paper's N = 16 shift was not
reached within the paper's number of generations. Three of the paper's four published outcomes were
reproduced in every seed, the N = 8 shift to within 0.02 of the paper's values, and the fourth shows the
same direction and the same rank order, unfinished. The arms differ from the paper in speed, consistently.
The open choices were not tuned and arm D was not run longer; that would be a second amendment and is the
user's decision. H_choice is our own test, in a rebuild whose replication was not met in full, and holds for
these settings only (N = 8, one value of each parameter). Nothing here says anything yet about PredPreyGrass.

**Hard stop reached.** No further run without the user.
