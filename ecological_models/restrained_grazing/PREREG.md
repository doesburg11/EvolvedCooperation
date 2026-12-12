# Restrained grazing (Pepper & Smuts 2000): step 1 pre-registration, replication

**Status: registered 2026-12-12, revised after a Codex review (gpt-6.1-sol, medium) before any run. Nothing run.** Approved as a line by the user on 2026-12-12 ("go ahead with
the Pepper & Smuts replication"). This file registers step 1 only (replication). Step 2 (the goal test, outline at
the end) needs the user's approval after step 1.

## Sources

- **Model and results replicated:** Pepper, J.W. (about 2000), *An Agent-Based Model of Group Selection*, 4-page
  workshop paper (Santa Fe Institute), https://web.pdx.edu/~jeff/group_sel_workshop/pepper.pdf. It summarises
  Pepper & Smuts (2000), "The evolution of cooperation in an ecological context: an agent-based model", in Kohler &
  Gumerman (eds.), *Dynamics in Human and Primate Societies*, pp. 45-76 (not available here). Its Table 1 gives the
  parameters, Tables 2 and 3 the results replicated below, Figures 1 and 2 the uniform-world results.
- **Same model, extra rule detail:** Pepper & Smuts (2002), *Am. Nat.* 160:205-213, SFI working paper 00-12-065
  (foragers do not reproduce there; used only for the movement rule: "enough food" means the harvest the forager
  would take, e.g. a plant of 4 for restrained and 2.02 for unrestrained foragers at a metabolic cost of 2).
- **Independent re-implementation:** Bommel, *ECEC* (Cormas, CoMSES codebase 2492, v1.0.0). Its documentation
  reports instability in its own default setting (100 runs: restrained foragers extinct in 97). It is used only to
  confirm parameter values (K = 10, r = 0.2, metabolic rate 2, fertility threshold 100, initial energy 50), not as
  the replication target.

## Goal (PredPreyGrass/CLAUDE.md section 1)

- **Goal:** level 2 (once restraint is common, rare over-grazers are selected out), then level 1 (restraint that
  starts rare spreads and persists while over-grazers keep arising), in a gatherer ecology without prey.
- **How:** restraint is a commons dilemma: within a patch an unrestrained forager eats twice as much and out-
  reproduces a restrained one. Patchy food is reported to reverse this through selection between patches:
  over-grazed patches are exhausted and abandoned, restrained patches keep producing. The benefit comes from plant
  regrowth, not from an assumed b/c, and the mechanism needs only movement, energy, starvation and births, which
  PredPreyGrass has. Step 1 checks that the published model behaves as reported before any goal test is built on it.
- **Chance (estimate record):** step 1 REPLICATED about 55% (several rules are unstated, the paper ran one seed per
  cell, and the ECEC re-implementation was unstable). If replicated, step 2 level 2 about 25% (the kin-off arm and
  the question whether over-grazers persist on their own are the likely failure points).
- **Where:** `EvolvedCooperation/ecological_models/restrained_grazing/` (new). Model code is new (an agent-based grid,
  numba); the runner, judging and file layout follow `ecological_models/altruistic_punishment/run.py`.

## The model (reconstruction; choices the source leaves open are marked R1-R9)

World: a torus grid. Each cell holds at most one plant and at most one forager.

- **Plants** have fixed cells. Energy S starts uniform on (0, K), K = 10. When activated, a plant grows by
  ΔS = r S (K - S) / K, r = 0.2.
- **Patches (R1):** square patches of w × w plants, separated by gaps of g empty cells in each axis. The number of
  patches is the smallest square number n² with n² w² ≥ 500 (minimum plants 500); grid side L = n (w + g). This
  reproduces the sources' worked examples (uniform world: w = 1, g = 0 gives 23 × 23; 2002 paper: 1,000 plants,
  w = 4, g = 10 gives 64 patches and side 112).
- **Foragers:** 40 at the start, 20 restrained and 20 unrestrained, on distinct random cells that hold a plant;
  energy uniform on (0, 100). Restrained foragers take 50% of a plant's energy when they eat, unrestrained 99%.
  Type is inherited without mutation.
- **Time step:** every plant and every forager is activated once, in one random order (sources: "each agent was
  activated once in random order"). **R2:** a forager born during a step is first activated in the next step.
- **Forager activation:**
  1. **Move.** Candidates: its own cell and the 8 adjacent cells not occupied by another forager. It picks the
     candidate with the largest plant (a cell without a plant counts as 0; ties broken at random). **R3:** if its
     harvest there (own rate × S) is at least the metabolic rate 2, it moves there; otherwise it moves to a random
     adjacent cell not occupied by another forager (stays if there is none).
  2. **Eat:** if its cell holds a plant, it takes its rate × S; the plant loses the same amount.
  3. **Pay** the metabolic rate 2.
  4. **Birth:** if its energy is above the fertility threshold 100, it creates one offspring, losing 50, which
     becomes the offspring's energy. **R4:** the offspring is placed in the unoccupied cell nearest to the parent by
     toroidal Euclidean distance (ties at random); in the random-placement arm, in a uniformly random unoccupied cell
     of the whole grid.
  5. **R5:** a forager with energy 0 or below after its activation is marked dead and removed at the end of the time
     step (sources: "at the end of a time step"); until then it occupies its cell.
- **R6:** a dead forager's plant, if any, is unaffected. No population cap; the grid limits occupancy.
- **R7 final frequency:** the mean, over time steps 9,001-10,000, of the restrained share of living foragers, over
  the steps with at least one forager alive. A run with no forager alive at step 10,000 is recorded as **extinct**
  (the sources' asterisk: both types extinct).
- **R8 seed classes:** a seed is **high** if its final frequency is at least 0.95 (the source's "1", rounded to
  one decimal), **low** if at most 0.05 or if restrained foragers are extinct while unrestrained ones live (the
  source's "0"), **extinct** as in R7, otherwise intermediate. True fixation (no unrestrained forager alive at step
  10,000) is reported separately.
- **R9 cell classes:** each table cell is run with 10 seeds (the source ran one). Over **all 10 seeds**: a cell is
  **fixed** if at least 6 seeds are high, **lost** if at least 6 are low, an **extinct cell** if at least 5 are
  extinct, otherwise mixed.

## Arms

- **T2 (Table 2, offspring next to the parent):** patch width w = 1..10 × gap width g = 1..10, 10 seeds, 10,000 steps.
- **T3 (Table 3, offspring at a random cell):** the same grid with random placement.
- **U (uniform world, Figures 1-2):** w = 1, g = 0 (23 × 23, one plant per cell), offspring next to the parent,
  20 seeds, 10,000 steps: mixed (20 + 20), pure restrained (40) and pure unrestrained (40).
- **V2 / V3 (viability, descriptive):** pure restrained (40) and pure unrestrained (40) populations in every cell,
  5 seeds each, with offspring next to the parent (V2, matching T2) and at a random cell (V3, matching T3).

Seeds: each run's seed = 100,000 × arm index + 1,000 × cell index + seed number, so no two runs share a stream.

## Source values (transcribed)

Table 2 (T2), rows w = 1..10, columns g = 1..10 (`1` fixed, `0` lost, `*` both extinct):

```
w1  0 * * * * * * * * *
w2  0 0 0 * * * * * * *
w3  0 0 1 1 1 1 1 1 1 1
w4  0 0 0 1 1 1 1 1 1 1
w5  0 0 0 0 0 1 1 1 1 1
w6  0 0 0 0 0 0 0 1 1 1
w7-w10  all 0
```

Table 3 (T3): as Table 2 except w = 5 (`0 0 0 0 0 0 0 0 0.1 1`) and w = 6 (all 0). So: T2 has 23 fixed cells,
61 lost and 16 extinct; T3 has 16 fixed, 68 lost (the 0.1 cell counted as lost) and 16 extinct.

## Pass criteria (all must hold for REPLICATED)

- **C1 uniform world, mixed:** low (R8) in at least 90% of the runs that are not extinct, and in at least 15 of
  the 20 runs overall (source: lost in 5 of 5 runs, one of them a total extinction).
- **C2 uniform world, pure restrained:** survives 10,000 steps in at least 18 of 20 runs (source: "persisted
  indefinitely"). Pure unrestrained survival is reported, not judged (source: "usually" extinct).
- **C3 T2 fixed region:** of the source's 23 fixed cells, at least 16 (70%) are fixed.
- **C4 T2 lost region:** of the source's 61 lost cells, at least 49 (80%) are lost.
- **C5 T3 fixed region:** of the source's 16 fixed cells, at least 11 (70%) are fixed.
- **C6 T3 lost region:** of the source's 68 lost cells, at least 55 (80%) are lost.
- **C7 random placement narrows the region:** in the 7 cells where the source's tables differ (w = 5, g = 6-9;
  w = 6, g = 8-10; fixed in Table 2, not in Table 3), the total number of high seeds is lower in T3 than in T2.

The 70% and 80% agreement levels are pragmatic tolerances for a source with one run per cell, not statistically
calibrated thresholds.

Verdict: **REPLICATED** if C1-C7 all hold; **NOT REPLICATED** otherwise, each criterion reported. Extinct-cell
agreement with the source's asterisks is reported, not judged.

**Scope of the verdict.** REPLICATED means a qualitative reproduction of the workshop paper's frequency patterns
(Tables 2 and 3, Figures 1 and 2) under the reconstruction R1-R9. It does not replicate the paper's Price
decomposition (between-patch selection outweighing within-patch selection, its Figure 3), which is not measured
here, nor the book chapter, which was not available.

## Reported, not judged

- Viability (V2, V3): for each cell, the number of seeds (of 5) in which a pure unrestrained population survives
  10,000 steps, and the same for pure restrained, each against the table with the same birth placement. **Label,
  fixed now:** a cell that is fixed in T2 (or T3) and where pure unrestrained populations went extinct in at least
  3 of 5 seeds in V2 (or V3) is labelled **"pure-D extinction ≥ 3/5"**. In such a cell, restraint winning may owe
  something to over-grazers persisting poorly on their own; five seeds do not establish that, and the label is a
  flag for step 2's design (PredPreyGrass/CLAUDE.md section 1: if invaders are also removed when the mechanism is
  off, the removal comes from something else), not an explanation.
- T3 against T2: the number of fixed cells in each (source: 16 against 23, "a smaller region").
- Per-cell spread over seeds (how often each seed fixes), and run-time per arm.

## Budget, stop and runtime

- One CPU evening (30 workers). Expected size: 2,000 T2/T3 runs, 2,000 V2/V3 runs, 60 U runs.
- Code: numba, tested (plant growth, movement choice incl. the harvest threshold per type, feeding, birth and both
  placement rules, delayed death, world construction against the sources' worked examples, determinism by seed);
  Codex review of this registration and of the code before any registered run. A smoke run of one cell (w = 4,
  g = 5) may be inspected for speed and crashes only; its frequencies are not used to change anything here.
- **Kill rule:** if the projected wall time exceeds 6 hours after the first 100 runs, stop and report.
- **Hard stop:** NOT REPLICATED ends step 1: no retuning of R1-R9, no second implementation, without the user.

## Step 2 (outline only; needs the user's approval after step 1)

Mutation between the two types at each birth (both directions), so over-grazers keep arising. Starts with restraint
common (level 2) and rare (level 1). Arms: patchy with offspring next to the parent; patchy with random placement
(kin association off); uniform world (patches off: the mechanism-off control); a neutral reference with equal
harvest rates (types are labels only). Cells taken from step 1 where restraint fixed and pure unrestrained
populations were viable on their own. Bars, seeds and windows would be registered then.
