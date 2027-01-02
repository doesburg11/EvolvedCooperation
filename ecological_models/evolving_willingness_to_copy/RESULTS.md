# Results: does helping last when individuals may refuse to copy?

## 2027-01-02: PASSED, level 1, with a dilemma, in one setting

Level 1: helping that starts rare spreads, and lasts while cheaters keep arising. Registration ef81432 ([`PREREG.md`](PREREG.md)), run command there. Run 00:17-00:38, 28 processes, 9.6 CPU-hours
(forecast 30 to 45 minutes). Raw output: `data/main/` (`long.npz`, `trials.npz`, `result.json`). Verdict recomputed from the raw output with separate code: the same.

**Long runs** (100 × 100 sites, 40,000 generations, last half judged; held = help at least 0.75 in every window)

| Arm | Held, of 60 | Help | Willingness |
| --- | --- | --- | --- |
| **M** copy the partner | **60** (45 needed) | 0.94 | 0.55 |
| **A** copy anyone | **0** (at most 15) | 0.04 | 0.50 |
| **Z** no cost, no benefit | 0 | 0.50 (0.45-0.55 needed) | 0.50 |
| F0 nobody copies | 0 | 0.05 | 0 |
| N copy another neighbour (the paper's lattice) | 3 | 0.83 | 0.53 |
| G parents from the whole population | 0 | 0.09 | 0.29 |
| M from willing helpers | 60 | 0.94 | 0.55 |
| A from willing helpers | 0 | 0.04 | 0.50 |
| M at cost 0.05 | 34 | 0.89 | 0.55 |
| M at cost 0.10 | 0 | 0.23 | 0.36 |
| M on 50 × 50 sites | 38 | 0.94 | 0.55 |

**Single newcomers** (50 × 50 sites; no trial undecided; chance = 4 in 10,000)

| Newcomer | Trials | Took over | Per 10,000 (95%) | Carriers after 1,000 generations |
| --- | --- | --- | --- | --- |
| *Among cheaters, M:* full helper | 20,000 | 3,249 | 1,625 (1,542-1,713) | 403 |
| label | 50,000 | 18 | 3.6 (2.0-5.7) | 1.1 |
| *Among cheaters, A:* full helper | 50,000 | 0 | 0 (0-0.7) | 0 |
| label | 50,000 | 14 | 2.8 (1.5-4.7) | 0.8 |
| *Among helpers, M:* **D0** cheater, never copies | 100,000 | 1 | 0.1 (0-0.6) | 0.4 |
| **D1** cheater, willing | 100,000 | 0 | 0 (0-0.4) | 0 |
| **H0** half helper, never copies | 200,000 | 41 | 2.1 (1.0-3.4) | 1.1 |
| label, never copies | 100,000 | 384 | 38 (30-48) | 9.3 |
| label, willing | 100,000 | 2 | 0.2 (0-0.7) | 0.1 |
| *Among helpers, A:* D0 | 20,000 | 1,012 | 506 (397-631) | 124 |
| D1 | 20,000 | 27 | 14 (4.5-24) | 3.4 |
| H0 | 20,000 | 527 | 264 (203-335) | 63 |
| label, never copies | 20,000 | 97 | 49 (38-60) | 12 |

| Criterion | Outcome |
| --- | --- |
| L0, L1, L2 long runs | met |
| A1, A2, A3 a lone helper spreads, not when anyone is copied | met (after 200 generations 287 carriers, 268-307, label 1.0; in A 0.1) |
| B1 cheaters have fewer carriers than the label (D1: fewer than 1) | met |
| B2 each cheater takes over less often than chance, D0 and H0 less often than the label | met |
| B3 in A, D0 and H0 win more often than the label and than chance | met |
| A helper's takeover share lies above every cheater's | met |

## In plain words

- **Refusing to copy did not break helping here.** On paper, in an infinite population of full helpers without neighbourhoods, a rare cheater who never copies always gains. On the lattice its line did grow at first (2.3 carriers after 20 generations, 1.4 after 200) and then
  disappeared nearly always. One plausible reason, not tested separately: its neighbours copy the cheating, so those around it stop helping.
- **Willingness was not lost.** It was slightly higher than without selection (M minus Z 0.047, 0.041-0.054), so selection favoured it slightly; whether it would last without mutation was not tested. That is different from the paper, where copying one's partner less is favoured in a
  mixed population. At cost 0.10, where cheating is common, it was lower too (0.36), and with parents from everywhere (0.29).
- **Only partner copying with local births passed the bar for lasting.** Copying anyone, births from everywhere, and no copying all lost helping. Copying another neighbour kept it high on average, but not steadily.

## Limits

- **Help is very cheap: it costs 2.3% of what it gives.** At 3.8% the same test would have missed its bar (34 of 60), at 7.7% helping was mostly lost.
- **Half helpers who never copy are the weakest point.** They took over half as often as chance, not never, and in one of the 20 resident worlds more often than chance (12 of 10,000 trials). Their line was still at 1.1 carriers after 1,000 generations (0.9-1.5).
- **The single trials ran on the smaller world**, where the long runs held in only 38 of 60: help was as high on average (0.94) but dipped more. That arm carried no bar.
- In the paper's own way of copying (another neighbour, not the partner), help was high (0.83) but held in only 3 of 60 runs.
- The pilots had shown most of this, and the cost, the copying rate, local births, the world size and two of the marks were chosen after them. The run mostly confirms them.
- Single cheaters met worlds first made all-helper (on average 92% of these worlds were full helpers before, the lowest 49%). The single helper met cheaters with random willingness. No founder was followed from rare to lasting; only the long runs join the two.
- Cost and benefit are set by hand, the population has a fixed size, nobody eats or starves. Individuals copy helping itself, not whatever pays best: that is the assumption the mechanism rests on.
- Willingness is general. Cheaters that copy only other cheaters were not tested.

## Forecast against outcome

| | Forecast | Outcome |
| --- | --- | --- |
| Level 1 | 45% (10% before the pilots) | yes |
| M holds / A does not | 93% / 99% | yes / yes |
| A1-A3 | 95% | yes |
| B for D0 / D1 / H0 | 90% / 97% / 50% | yes / yes / yes |
| Willingness higher in M than in Z | 75% | yes |

The registration names the pilot seeds as 20-21 million; they ran up to 31 million. No overlap with the run (from 100 million).

**What it means for the goal.** A fifth model outside PredPreyGrass reaches level 1. It says that the link between copying and helping can stand up to cheaters who refuse to copy, if births are local and help is cheap. PredPreyGrass has no
copying of this kind, and there help has cost far more of what it gives. **Hard stop, as registered:** anything further needs the user.

**Line closed by the user, 2027-01-02.** The registered hard stop was reached and the question was answered: level 1 in one setting, with very cheap help. No port to PredPreyGrass follows: predators there do not copy each other, and food gifts
were worth only about 1 to 3 times their cost (here 43 times). Reopening needs the user.
