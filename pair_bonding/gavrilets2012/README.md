# Gavrilets (2012): from promiscuity to pair-bonding, a toy check

**Status (2026-12-08): replication not met in full; hard stop.** The amended engine check was met (12 of 12
runs). In the pair-bonding model three of the four runs in the paper's Figure 1 were reproduced in all 10 seeds
(N = 8 shift: p 0.78, f 0.85 against the paper's 0.80, 0.85); the N = 16 shift was under way but far behind the
paper at the same number of generations (2 of 10 seeds counted, 8 needed). Our own test of choice was met:
without the pairing preference faithfulness stays near 0 and only the weakest ranks provision. Details in
[RESULTS.md](RESULTS.md). The next step is the user's decision.

**Check against the paper (2026-12-17, no new runs):** in all runs where a trait rises from a low start, the rebuild
is slower than the paper (arms B and D and the low starts of the engine check), and starting values do not explain
it. The paper's supplement shows 162 runs; four of those settings were tested here. Details in
[RESULTS.md section 4](RESULTS.md#4-check-against-the-papers-own-figures-2026-12-17).

**Step 2 (2026-12-17): neither of two open choices meets the registered criteria for explaining the slower pace; hard stop.**
With the two gene copies added instead of averaged, all four runs of Figure 1 are reproduced in 10 of 10 seeds and the engine check is
met at the paper's 4,000 generations, but groups of 8 change about twice as fast as in the paper. Letting groups compete through
their sons hardly changes the pace. The cause stays unknown and the verdict of step 1 stays. See [PREREG2.md](PREREG2.md) and
[RESULTS.md section 5](RESULTS.md).

**Step 3 (2026-12-17): the test of random pairs (arm E, our own addition) is also met with the gene copies added; hard stop.**
Faithfulness stayed low in 10 of 10 seeds (0.07 against 0.85 with the pairing preference) and mean provisioning was 0.40 lower (0.39
against 0.79). One setting, groups of 8. See [PREREG3.md](PREREG3.md) and [RESULTS.md section 6](RESULTS.md).

## Why

The project's goal is human cooperation. A line in the sibling repository PredPreyGrass asks whether
males come to provide food for the mothers of their children. Its first module on this
(`predator_sexual_reproduction`) paired a male and a female automatically, whenever both had enough energy
and stood close. A male that gave nothing mated as often as a male that gave food, and giving was never
learned in a targeted way.

Gavrilets (2012) is the closest published model. Its claim: provisioning by males does not spread on its
own, because the extra offspring it produces can be fathered by other males. It does spread once three
things are added together:

1. males differ in fighting strength, so weak males gain little by fighting;
2. females can be more or less faithful to the male who provisions them, and this evolves;
3. pairs form non-randomly: faithful females and provisioning males are more likely to end up together.

This module rebuilds that model and checks whether the paper's published outcomes are reproduced. It is
the first of three agreed steps; the second is a screen without training in PredPreyGrass, the third makes
the traits heritable there. Each step has a hard stop.

Source: S. Gavrilets (2012), Human origins and the transition from promiscuity to pair-bonding, *PNAS*
109(25): 9923-9928, with its Supplementary Information. No code was published with the paper, so this is a
rebuild from the text.

## The model

Groups of N males and N females. Each generation:

- Every male draws a fighting strength s, uniform on [(1 − σ)/2, (1 + σ)/2]. His rank in the group follows
  from s. He divides his effort between provisioning one female (p) and fighting for matings (m = 1 − p).
  His genes give one value of p for each rank he may hold.
- Every female has a faithfulness f between 0 and 1.
- Pairs form one to one. The chance that a male with effort p and a female with faithfulness f form a pair
  is proportional to exp(ω f p). With ω = 0 pairs form at random.
- The paired male fathers a share P = 1 − (1 − f)(1 − γ p) of the female's offspring. The rest is divided
  among all males of the group in proportion to (s m)^β.
- The female's fertility is B = (1 + p)^α (1 − ε P⁴): provisioning raises it, and faithfulness costs up to
  a share ε (the benefit of mating with several males).
- A female has on average (1.02 + ε) B sons and as many daughters. Sons stay in their group, daughters
  move to a random group. Group size and the number of groups (400) stay fixed.
- Two unlinked genes, two copies each. Mutation: probability 0.001 per gene copy per generation, change
  uniform on [−0.05, 0.05]; for the provisioning gene the values at all ranks change independently.

Code: [model.py](model.py) (numba), settings in [config.py](config.py), runs with [run.py](run.py),
verdicts with [analyze.py](analyze.py), unit tests in [tests/](tests/). The later check against the paper's
figures: [digitise_paper_figures.py](digitise_paper_figures.py) and
[check_against_paper.py](check_against_paper.py). Step 2: [variants.py](variants.py); step 3:
[variants_choice.py](variants_choice.py).

### Choices the paper leaves open

The paper does not specify the points below. They were fixed here before any registered run and are not
changed afterwards.

| Point | Choice here |
| --- | --- |
| Trait from two gene copies | the mean; values kept within [0, 1] |
| How one-to-one pairs are drawn | one pair at a time, among those still unpaired, with probability proportional to exp(ω f p) |
| Whole numbers of offspring | floor of the expected number, plus one with probability equal to the remainder |
| Which sons stay | each group keeps N of its own sons at random; a group with fewer than N is filled from the whole population's offspring (counted) |
| Which daughters survive | G·N drawn at random from all daughters, placed in groups at random |
| Nobody in a group fights | the unpaired share of paternity is divided equally |
| Starting values in the main runs | p = 0 and f = 0 for everyone (the paper says both sexes start promiscuous) |
| Starting values in the engine check | p = 0.2 and p = 0.8 (the paper says "different initial conditions") |
| Seeds per setting | the paper shows single runs; here 10 (main) and 3 per start (engine check) |

Added 2026-12-17, after the runs: the text of the paper gives no starting values, but its figures show them. In
Figure 1 all traits start at about 0, as here. In Figure S3 the two starts are about 0.1 and 0.9 (worked out from
the average fertility at generation 0), where the engine check used 0.2 and 0.8. The table also left out one
statement of the supplement: "Selection was hard". Here each group keeps N of its own sons, so groups compete
only through their daughters; the paper does not say how its groups were regulated.

## Pre-registration (2026-12-08, before any registered run)

Revised once the same day after a Codex review (gpt-6.1-sol, medium), still before any registered run: R2
now asks the top rank to be at least 0.10 below the weaker half and is stated as an end-state test; the
wording of H_choice no longer presents the paper's local formula as a general rule; the window for the
means is stated exactly; run files are validated before a verdict. The review found no error in the model
code.

The only computation before this text was a timing run of 2,000 generations (N = 8 and N = 16, arm B's
other settings), to estimate cost: about 1.3 and 3.6 milliseconds per generation. Its trait values at
generation 2,000 were printed (all near 0) and carry no information about the outcomes below.

### Step 0: engine check on the simpler mate-provisioning model

The paper's Figure S3 gives two outcomes for the model without ranks, faithfulness, choice or cost
(σ = 0, f fixed at 0, ω = 0, ε = 0; N = 8, α = 3, β = 1, 4,000 generations). The paper's formula gives the
same values (0.85 and 0.57).

| Arm | Setting | Paper | Met if |
| --- | --- | --- | --- |
| S3_gamma08 | γ = 0.8 | mean p 0.84 in two runs | mean p at generation 4,000 within 0.78-0.90 in at least 5 of 6 runs |
| S3_gamma06 | γ = 0.6 | mean p 0.57 in two runs, the population splitting into providers and fighters | mean p at generation 4,000 within 0.45-0.70 in at least 5 of 6 runs |

Six runs per arm: starts p = 0.2 and p = 0.8, seeds 100-102. The split into two types is reported from the
final allele histogram and not tested (the paper gives no time for it).

**If step 0 is not met, step 1 is not run** and the result goes to the user.

### Step 0, amended (2026-12-08, after the first engine check; agreed with the user before the run)

The first engine check was not met ([RESULTS.md](RESULTS.md) section 1): the runs that started at p = 0.8
matched the paper, the runs that started at p = 0.2 were still rising at generation 4,000. **This amendment
was written after seeing those data**, so a pass is weaker evidence than a pass of the first check would
have been.

The same 12 runs (same arms, starts and seeds) are run to 20,000 generations. The first 4,000 generations
repeat the first check exactly (same seeds, same code). An arm is met if in at least 5 of 6 runs the mean p
over the records later than 90% of the run and up to its end lies in the same band as before (0.78-0.90 for
γ = 0.8, 0.45-0.70 for γ = 0.6). The split into two types at γ = 0.6 is again reported from the final allele
histogram and not tested. Nothing else changes.

**If the amended step 0 is not met, step 1 is not run** and there is no further amendment without the user.
If it is met, step 1 runs as registered below.

### Step 1: the pair-bonding model (Figure 1 of the paper)

α = 1, β = 3, γ = 0.5, 10 seeds per arm (200-209), number of generations as in the paper's figure. Means
are taken over the records later than 90% of the run and up to its end (records every 500 generations),
because the paper reports occasional cycling.

| Arm | Setting | Paper (one run) | A seed counts if |
| --- | --- | --- | --- |
| A | N = 8, ε = 0.05, σ = 0.25, ω = 1, 260,000 generations | p 0.01, f 0.08: no shift | mean p < 0.10 and mean f < 0.25 |
| B | N = 8, ε = 0.05, σ = 1, ω = 1, 250,000 generations | p 0.80, f 0.85: shift to pair-bonding | mean p > 0.50 and mean f > 0.50 |
| C | N = 16, ε = 0.10, σ = 0.25, ω = 1, 145,000 generations | p 0.01, f 0.07: no shift | mean p < 0.10 and mean f < 0.25 |
| D | N = 16, ε = 0.10, σ = 1, ω = 1, 145,000 generations | p 0.65, f 0.70: shift to pair-bonding | mean p > 0.40 and mean f > 0.40 |
| E (ours) | arm B with ω = 0: pairs form at random | not in the paper | see H_choice |

- **R1, replication:** met if each of the arms A, B, C and D has at least 8 of 10 seeds that count.
- **R2, rank pattern at the end** (the paper: at the end all but the top-ranked males provision): met if
  in arms B and D at least 8 of 10 seeds count for R1 and also have mean p of the weaker half of the ranks
  at or above 0.70 and mean p of the top rank at least 0.10 below that. This tests the end state only. The
  paper's statement that weak males switch first is not tested; the order in which the ranks pass p = 0.5
  is reported.
- **H_choice, our addition:** the paper's local analysis (small p, little variation) gives that faithfulness
  rises from near 0 when 4γ³p²ε < ω. With ω = 0 that condition fails, so our hypothesis is that faithfulness
  stays low and provisioning stays lower than in arm B. Met if in arm E at least 8 of 10 seeds have mean
  f < 0.25 and the mean p of arm E (over seeds) is at least 0.20 below that of arm B. The 0.20 is our own
  bar and does not follow from the formula; weak males may still provision in arm E, because fighting
  gains them little. A failure would not contradict the paper's local analysis.

Reported and not tested: mean fertility B, mean paternity of the paired male, p by rank, the order in which
the ranks pass p = 0.5, final allele histograms, and how often a group had to be filled with sons from outside.

**Hard stop.** One round. If R1 is not met, the open choices in the table above are not tuned to make it
fit; the result is reported and the next step is the user's decision. R2 and H_choice are reported either
way.

Run files are checked before a verdict: every setting stored in the file must equal the registered one and
the records must run to the last generation.

**Limits known in advance.** The rebuild follows the text; the paper's own code is not available, so a
failure could come from one of the open choices and a pass does not show the two programs are identical.
The paper shows one run per setting, so its numbers are single examples and the thresholds here are wide.
The thresholds were set before any run and are not taken from the paper. A pass says the published claim
is reproduced in this abstract model; it says nothing yet about PredPreyGrass, where food, space and
movement are explicit.
