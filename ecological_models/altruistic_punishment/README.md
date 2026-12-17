# Altruistic punishment and group selection

**Status (2026-12-12): line closed.** Steps 1-3 done; step 4 (starvation and variable group size) stopped at
the design stage for futility (predicted level 2 about 8%, below the 20% line). Step 1 replicated the pattern of Boyd, Gintis, Bowles &
Richerson (2003); the levels match the paper's Figure 1 only at twice the stated conflict rate (checked 2026-12-17).
Step 2 (a grass commons, types passed on by imitation): level 2 **not met** (9/20 seeds, 15
needed). Step 3 (the same with births at an energy threshold): level 2 **not met** again (12/20); spread from
one cooperative group **met** (16/20, control 0/20). In both steps punishment cut the defector share to about
0.2 against 0.7-0.76 with punishment off. Step 4: see
[RESULTS.md section 3](RESULTS.md). Details: [RESULTS.md](RESULTS.md); pre-registrations:
[PREREG.md](PREREG.md), [PREREG_STEP3.md](PREREG_STEP3.md).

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
- **Step 3** (`births=True`): imitation and spontaneous mutation are replaced by births: payoffs fill an
  energy store, an individual at the threshold gives birth, and the offspring (same type, rare mutation)
  replaces another group member or, rarely, a member of another group. Group size stays constant; there is
  no starvation yet.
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
- Step 3 (n = 32): defectors 0.19 with punishment, 0.76 without, 0.34 neutral. Level 2: 12/20 (18/20 met the
  bar on the long-run average, 13/20 over the last 200 periods). From one punisher group among 127 defector
  groups: 16/20, met. With conflicts decided by a coin, defectors were at about the neutral level. Births ran slower than
  planned (0.31 per individual per period against a registered 0.35-0.65), so step 3 is not a clean
  comparison with step 2.

- Step 4 (design only, nothing run): scratch estimates put selection against a lone over-grazer in a
  group that persists under starvation at about 4 times step 3's per generation, with cooperative groups
  losing part of their conflict advantage; the two designs closest to step 3 predicted level 2 at about 8%.
  Stopped for futility. In scratch runs of a design without baseline income, over-grazer groups burned out on
  their own (a possible new rung, not run).

## Run

```bash
.conda/bin/python -m pytest -q ecological_models/altruistic_punishment/tests
.conda/bin/python -m ecological_models.altruistic_punishment.run step1 --out <new dir>
.conda/bin/python -m ecological_models.altruistic_punishment.run step2 --out <new dir> --step1-verdict <step1 dir>/verdict.json
.conda/bin/python -m ecological_models.altruistic_punishment.run step3 --out <new dir> --step1-verdict <step1 dir>/verdict.json
```

Each step takes about a minute or less on 30 cores.
