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
  sit in two clusters, below 0.1 (about 44%) and above 0.9 (about 56%), with nothing in between; in section 1,
  at generation 4,000, there was one cluster. At γ = 0.8 there is one cluster around 0.85 in every run, as
  the paper describes. The second difference from the paper noted in section 1 is gone.

**Limits.** The amendment came after the first check's data, so this pass is weaker evidence than a pass of
the first check would have been. The paper's runs reached these values within 4,000 generations and ours
needed longer from the low start; the paper's starting values are not stated, and the difference is not
explained here. Agreement on the simple model does not show that the pair-bonding rules are rebuilt
correctly; that is what step 1 tests.
