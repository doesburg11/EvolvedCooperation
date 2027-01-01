# Does helping last when individuals may refuse to copy? Pre-registration

**Status: REGISTERED 2027-01-02, before the registered run.** Approved by the user as an exception to the stop on new
cooperation lines ("yes, write the pre-registration for evolving willingness to copy"; the go-ahead for the run was given
before this text was finished). One attempt, hard stop after it.

**Duration and chance first.** About 30 to 45 minutes on 28 processes (budget 60 CPU-hours). Chance of the label **level 1**
(helping that starts rare spreads, and lasts while cheaters keep arising), with a dilemma: **about 45%**. It was 10% before the pilots.
Chance that it moves the project's target (level 1 among predators in PredPreyGrass): about 3%.

- **Goal:** level 1 with a dilemma, for copying the one you interact with.
- **Why:** Cohen et al. (2021), rebuilt in [`copying_your_partner`](../copying_your_partner/README.md), find that helping spreads when types are
  copied from the partner. Everybody there copies at the same fixed rate, and copying one's partner less is favoured. The obvious cheater is missing:
  one that is helped and never copies. On paper that cheater wins (below).
- **How:** each individual inherits its own willingness to copy, which mutates. Helping starts at zero, and so does willingness.
- **Where:** `EvolvedCooperation/ecological_models/evolving_willingness_to_copy`, a new module on the lattice of
  `EvolvedCooperation/ecological_models/copying_your_partner`.

## What paper says

In an infinite population of full helpers, a cheater that never copies is always helped and never changes. Its line grows by
(1 + b) / (1 + b − c) per generation, above 1 for every cost c, whatever the copying rate. There, helping cannot last. On a lattice the cheater turns its
neighbours into cheaters, so its line soon gets less help. Whether that is enough is the question.

## World

- 100 × 100 sites (trials 50 × 50), eight neighbours, no wrap-around. Each generation, in random order and each with chance 1/2, an individual plays with a random neighbour: helping costs
  c = **0.03** and gives b = **1.3**. Then the two may copy each other's type, each with chance 0.8 × its own willingness.
- **Types:** full helper C, half helper H (half the cost, half the benefit), cheater D. Type comes from the parent and from copying.
- **Willingness:** 0, ¼, ½, ¾ or 1. Only from the parent.
- Fitness is 1 + average payoff. Every site is refilled by a parent from its 3 × 3 block, drawn in proportion to fitness.
- **Mutation** per birth: type 0.001 (to a random type), willingness 0.001 (to a random level).

## Arms (long runs, 40,000 generations, 60 runs each)

| Arm | Change | For |
| --- | --- | --- |
| **M** | – | the tested mechanism: copy the partner you just played with |
| **A** | copy a random individual from the whole population | copying without the link to helping; births still local |
| **Z** | no cost, no benefit | reference without selection |
| F0 | willingness fixed at 0 | do local births alone do it? |
| N | copy a newly drawn neighbour (the paper's lattice) | must it be the partner? |
| G | parents from the whole population | are local births needed? |
| M_from_C, A_from_C | start from willing full helpers | does the start matter? |
| M_c05, M_c10 | cost 0.05, 0.10 | where does it stop? |
| M_side50 | 50 × 50 sites | world of the trials |

Bold arms carry the verdict. All start from cheaters who never copy, unless said otherwise.

## Criteria

**Long runs.** Help = average willingness to help in the population after births (C counts 1, H ½, D 0), in windows of 500 generations. A run **holds** if help is at least **0.75** in every window of the last
20,000 generations: help withheld is then at most half of what it is without selection (0.5).

| | Criterion |
| --- | --- |
| L0 | help in Z within 0.45-0.55, else the reference is invalid and no level is given |
| L1 | M holds in at least 45 of 60 runs |
| L2 | A holds in at most 15 of 60 |

**Single newcomers ("arises").** All residents cheat; their willingness is random (the mix without selection). One individual becomes a full helper, or gets a label that
changes nothing and is inherited and copied like a type. No mutation. 20,000 trials for the helper in M, 50,000 for the others.

| | Criterion |
| --- | --- |
| A1 | M: the helper's type after 200 generations has more than 1 carrier, and more than the label (95% intervals) |
| A2 | M: it takes over more often than the label (one-sided exact, 0.05) |
| A3 | A: the reverse, fewer than 1 carrier and fewer takeovers than the label |

**Single cheaters ("lasts").** Residents: 20 evolved M worlds (40,000 generations) in which everybody is then made a full helper, willingness as evolved. Newcomers: **D0** a cheater that never copies,
**D1** a fully willing cheater, **H0** a half helper that never copies, and labels with willingness 0 and 1 that help fully. 100,000 trials each in M (200,000 for H0), 20,000 in A.

| | Criterion |
| --- | --- |
| B1 | M: after 1,000 generations D0 and H0 have fewer carriers than the label that never copies (intervals apart); D1 fewer than 1 |
| B2 | M: each takes over in less than **1 in 2,500** trials (upper 95% bound), the chance of a newcomer that makes no difference; D0 and H0 also less often than the label |
| B3 | A: D0 and H0 take over more often than the label and more often than 1 in 2,500 |

**Why two references.** A label that never copies spreads better than 1 in 2,500, because others take it over and it never yields. A cheater can do worse than that label and
still better than chance. So both are asked.

Trials end when the type is gone or everywhere, or after 50,000 generations (undecided; above 1% the takeover criteria using that cell are inconclusive). Comparisons with a label that took over fewer
than 10 times are inconclusive.
Intervals: resampled over the 20 resident worlds, then over jobs of 50 trials; takeover
shares: the wider of the exact interval and one resampled over the 20 worlds; comparisons between shares by Fisher's exact test.

## Verdict

- **Level 1, dilemma:** all criteria, and a helper's takeover share in M has its lower bound above the upper bounds of D0, D1 and H0.
- A and B but not the long runs: "levels 2 and 3 separately". Only B: level 2 (once common, the tested cheaters do not spread). Only A: level 3 (starting rare, helping spreads). L0 missed: no level.
- **If only H0 fails** (its own criteria, or the comparison with a helper's takeover share because of H0; inconclusive is not failing): no level; "partial test points to level 1, full cheaters only".
- **Dilemma:** the same neighbours help a cheater as a helper, and the cheater saves c; a group of helpers earns b − c. That is how the game is built. B3 only
  shows that cheating wins under the other way of copying (A), where copying also spreads types differently; it does not measure the dilemma inside M.
- **Reported, no bar:** willingness in M against Z (is it favoured, or only refilled by mutation?), all other arms.

## Seen before registration

All on other seeds, 50 × 50 sites unless said. They chose the settings, so **this run mostly confirms them with more runs.**

- **Map, one run per setting** (b 1.3; T 0.4 and 0.8; c 0.01-0.3; three ways of copying; births local or global; willingness mutating at 0.01, later 0.001). Partner copying with local births gave help 0.86-0.95 at T 0.8 and c up to 0.05,
  0.25-0.32 at c 0.1. With parents from everywhere and the rarer mutation it failed (0.02-0.10). Random models: 0.01-0.09 with local births. Cost, T and local births were chosen from this map.
- **The whole script with 2% of the runs:** M held in 3 of 4 runs (4 of 4 at 100 × 100, hence that size), A in 0 of 4. Help M 0.94, A 0.05, Z 0.46, F0 0.05, N 0.81, G 0.11. Willingness M 0.57, Z 0.52. Helper in M: 160 takeovers
  in 1,000 against 1; in A: 0 against 1. In A, D0 took over 64 times, H0 24, the label 5.
- **Single cheaters in M, 7,000 trials each:** D0 0 takeovers, H0 2, the label 31. Chance gives 2.8. **H0 is the weakest point.** That is why it gets 200,000 trials.
- **The final script with 2% of the runs**, after the review: no errors, M held in 4 of 4 runs, A in 0 of 4; the cheater cells were too small to judge.
- D0 first rises (2 to 3 carriers after 20 generations) and is mostly gone after 1,000 (0.2). An earlier draft asked for fewer than 1 carrier after 200 generations; the mark was moved to 1,000 and the
  comparison to the label after seeing this. The bar of 1 in 2,500 in B2 was added for that reason.

## Entry checks (the eleven of PredPreyGrass/CLAUDE.md)

| Check | State |
| --- | --- |
| 1. Cheating pays at the real level of helping | met in A; tested by B3 |
| 2. The ecology produces the benefit | **missing**: b and c are set by hand |
| 3. Helping brings in more | met by assumption (b above c) |
| 4. Protection acts many times per life | missing: about once |
| 5. Strict does as well as lenient | not applicable: nobody refuses |
| 6. Evolving traits, half cheaters, mutation | met |
| 7. Worn-out protection can recover | met: the start is zero |
| 8. The control loses helping, tests finish | met in the pilots |
| 9. Refusing pays the refuser | not applicable |
| 10. The cost changes births | met in form; the population has a fixed size |
| 11. Helping can spread while rare | tested (A1-A3) |

Reason to go on with 2 and 4 missing: whether the cheater that never copies breaks the mechanism can be settled cheaply here first.

**Review** before registration by Codex (gpt-6.3-astra). It read the code before a planned update had been applied (sizes, numbers of trials, B1 after 1,000 generations, missing verdict rules); these
are now in and tested. Also taken over: one rule for inconclusive cells, Fisher's test, intervals that allow for differences between the 20 worlds, an enforced kill rule, and the wording on the dilemma
and on what the single trials show.

## Predictions

| Outcome | Chance |
| --- | --- |
| L1 M holds / L2 A does not | 93% / 99% |
| A1-A3 | 95% |
| B for D0 / D1 / H0 | 90% / 97% / 50% |
| **Level 1** | **45%** |
| Willingness higher in M than in Z (interval of the difference above 0) | 75% |

## Known limits

- **Help is cheap:** it costs 2.3% of what it gives. At c 0.10 (8%) it failed in the pilots.
- The population has a fixed size, no food, no starvation, b and c by assumption. PredPreyGrass has no copying of this kind.
- Whoever copies takes over helping itself, not what pays best. That is an assumption about learning, and the heart of the mechanism.
- Willingness is general: nobody can choose to copy only cheaters. Mutation keeps refilling it in the long runs.
- Cheaters are tested one at a time, in worlds without mutation that were first made all-helper. Any link between type and willingness that had evolved is gone there.
- The single helper meets cheaters with random willingness; the long runs start from cheaters who never copy. So the single trials do not by themselves show arising and
  lasting in one evolving population. The long runs do that, without following one founder.

## Run

```bash
systemd-run --user --unit=willing -p RuntimeMaxSec=7700 --setenv=OMP_NUM_THREADS=1 --working-directory=$PWD \
    $PWD/.conda/bin/python -m ecological_models.evolving_willingness_to_copy.run \
    --out ecological_models/evolving_willingness_to_copy/data/main
```

The script refuses to start with uncommitted changes here or in the base model. Seeds start at 100 million (pilots 20-21 and 300-330 million). Kill rule: above 60 CPU-hours (time times 28 processes, so 2 h 8 min) systemd stops without a verdict.
A bug found afterwards is disclosed, fixed and the whole test rerun once; no setting changes.
