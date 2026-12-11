# Altruistic punishment and group selection

**Status (2026-12-11): steps 1-2 done, hard stop reached.** Step 1 replicated Boyd, Gintis, Bowles &
Richerson (2003). Step 2 (a grass commons): level 2 **not met**, narrowly (9/20 seeds vs 15 needed), though
punishment cut the defector share from 0.70 to 0.23 relative to its mechanism-off control. Details:
[RESULTS.md](RESULTS.md); pre-registration: [PREREG.md](PREREG.md).

## Question

Punishment is the main human cooperation mechanism not tried before in this project. Its cost falls as
defectors become rare, so, unlike sharing, it does not depend on energy being worth more to a receiver than to
a giver. Its built-in cheater is the second-order free rider, a contributor who never pays to punish. Can
punishment, with competition between groups, keep defectors out of a commons while defectors and
second-order free riders keep arising?

## Model

- **Step 1** (`model.py`, `commons=False`): Boyd et al. (2003, *PNAS* 100:3531). 128 groups of size n,
  contributors, defectors and punishers; payoff-biased imitation, mostly within the group; conflicts between
  groups that the group with fewer defectors tends to win, the loser replaced by a copy of the winner;
  mutation and errors.
- **Step 2** (`commons=True`): one new ingredient. Each group grazes a regrowing grass patch. Cooperating
  means grazing with restraint (the maximum sustainable yield); defecting means over-grazing. The cost of
  cooperating is harvest foregone, and the group with better grass tends to win conflicts. Transmission is
  still cultural imitation (no births yet).
- Controls: punishment off (mechanism off), coin-flip conflicts (group selection off), and a same-batch
  neutral reference (no dilemma), which the defector bar is measured against.

## Results (short)

- Step 1: without punishment, cooperation holds only in small groups (0.61 at n = 4, about 0.1 from n = 32);
  with punishment 0.69 at n = 32 and 0.51 at n = 64. Punishment at a fixed cost gives no benefit (0.09), as in
  the paper.
- Step 2 (n = 32): with punishment, defectors 0.23 against 0.70 without it and 0.33 under neutral drift, with
  punishers at about 0.43, in every seed. The registered bar (defectors at least 0.1 below neutral, also over
  the last 200 periods, jointly with punishers ≥ 0.25) was met in 9/20 seeds; 15 were needed. Spread from one
  cooperative group: 11/20. At n = 8: 17/20 (descriptive).

## Run

```bash
.conda/bin/python -m pytest -q ecological_models/altruistic_punishment/tests
.conda/bin/python -m ecological_models.altruistic_punishment.run step1 --out <new dir>
.conda/bin/python -m ecological_models.altruistic_punishment.run step2 --out <new dir> --step1-verdict <step1 dir>/verdict.json
```

Each step takes under a minute on 30 cores.
