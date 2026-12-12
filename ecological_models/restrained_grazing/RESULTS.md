# Restrained grazing: results

## 1. Step 1: Pepper & Smuts (2000) replication: **REPLICATED** (2026-12-12)

Registered in [PREREG.md](PREREG.md) (commit 92d568b, before the run; revised after a Codex review). Run at commit
92d568b, `.conda/bin/python -m ecological_models.restrained_grazing.run step1 --out
ecological_models/restrained_grazing/data/step1`, 4,060 runs on 30 workers in 0.4 minutes. Raw output:
[data/step1/](data/step1/) (`runs.csv`, `series.npz` for T2, T3 and the uniform mixed arm, `verdict.json`,
`tables.txt`).

**Scope (as registered):** a qualitative reproduction of the workshop paper's frequency patterns (Tables 2 and 3,
Figures 1 and 2) under the reconstruction R1-R9. The paper's Price decomposition (between-patch selection
outweighing within-patch selection) was not measured, and the book chapter was not available.

### Verdict against each criterion

| Criterion | Bar | Result | Met |
| --- | --- | --- | --- |
| C1 uniform world, mixed: restraint lost | low in ≥ 90% of non-extinct runs and ≥ 15 of 20 | low in 16 of 16 non-extinct runs (4 total extinctions) | yes |
| C2 uniform world, pure restrained persist | ≥ 18 of 20 survive | 20 of 20 | yes |
| C3 Table 2, source-fixed cells | ≥ 16 of 23 fixed | 23 of 23 | yes |
| C4 Table 2, source-lost cells | ≥ 49 of 61 lost | 59 of 61 | yes |
| C5 Table 3, source-fixed cells | ≥ 11 of 16 fixed | 16 of 16 | yes |
| C6 Table 3, source-lost cells | ≥ 55 of 68 lost | 67 of 68 | yes |
| C7 random placement narrows the region | high seeds in the 7 differing cells: T3 < T2 | 6 against 67 | yes |

Cell classes over 10 seeds each (`1` fixed, `0` lost, `*` extinct cell, `m` mixed; rows patch width w = 1-10,
columns gap width g = 1-10):

```
          T2 (offspring next to parent)       T3 (offspring at a random cell)
w1   0 * * * * * * * * *                   0 * * * * * * * * *
w2   0 0 0 * * * * * * *                   0 0 0 * * * * * * *
w3   0 0 1 1 1 1 1 1 1 1                   0 0 1 1 1 1 1 1 1 1
w4   0 0 0 1 1 1 1 1 1 1                   0 0 0 1 1 1 1 1 1 1
w5   0 0 0 0 m 1 1 1 1 1                   0 0 0 0 0 0 0 0 m 1
w6   0 0 0 0 0 0 0 1 1 1                   0 0 0 0 0 0 0 0 0 0
w7   0 0 0 0 0 0 0 0 0 1                   0 0 0 0 0 0 0 0 0 0
w8-w10 all 0                               all 0
```

Against the source: Table 2 differs in two cells (w = 5, g = 5 mixed instead of lost; w = 7, g = 10 fixed instead of
lost); Table 3 differs in one (w = 5, g = 9 mixed, where the source shows 0.1). The extinct cells agree with the
source's asterisks in all 100 cells of both tables. In the fixed cells the unrestrained type was gone by step
10,000 in every high seed (true fixation).

### Reported, not judged

- **Uniform world:** pure restrained populations persisted in 20 of 20 runs (mean 102 foragers over the last 1,000
  steps); pure unrestrained populations in 4 of 20 (mean 20 among the 4 survivors), matching the source's "usually" extinct.
- **Viability flag (pure-D extinction ≥ 3 of 5):** 19 of the 24 fixed T2 cells and 7 of the 16 fixed T3 cells carry
  the flag; in most of them pure unrestrained populations died out in all 5 seeds. In those cells, restraint
  winning may owe something to over-grazers persisting poorly on their own (5 seeds do not establish that).
- **Fixed cells where pure unrestrained populations persisted (5 of 5 seeds):** T2: (w, g) = (3, 3), (3, 4),
  (4, 4), (4, 5), (5, 6); T3: (3, 3), (3, 4), (3, 5), (4, 4), (4, 5), (4, 6), (4, 7), (4, 8), (5, 10). Here
  restraint displaced over-grazers that can live on their own, including with offspring placed at random (kin
  association off). Alone, over-grazers held about 18-39 foragers in these worlds, restrainers about 124-139.
- Runtime: about 0.1-0.3 s per run in every arm.

### Prediction vs outcome

| Prediction (PREREG.md) | Outcome |
| --- | --- |
| Step 1 REPLICATED ~55% | REPLICATED (all 7 criteria) |

### Decision

Step 1 is met. Step 2 (the goal test: over-grazers arising by mutation, restraint common and rare, random placement
as the kin-off arm, the uniform world as the mechanism-off control, a neutral reference) needs the user's approval.
The cells listed above, where restraint fixed while pure over-grazer populations persisted, are the candidates for
it; the flagged cells raise a viability concern and would be left out conservatively (the flag does not explain why
over-grazers disappear in mixed populations).
