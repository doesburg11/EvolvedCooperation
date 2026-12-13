# Joint harvest with work that depends on the partner's last act

Two gatherers harvest more together than apart, and idling next to a worker pays. Does "I work as long as you did" keep joint work
going when all of it can mutate: how hard to work, what counts as work, and how much to forgive?

**Status: NOT PASSED, closed 2026-12-13** ([PREREG.md](PREREG.md), [RESULTS.md](RESULTS.md)). 0 of 414 ecologies were robust (83 needed); work was kept in none of
the 16,560 runs, nor in any run from rare. Memory of the partner went with somewhat more work than the control, mostly where idling no longer clearly paid.
`explore.py` holds the analysis made after the verdict.

**Why it collapsed** ([DIAGNOSTIC.md](DIAGNOSTIC.md), RESULTS.md section 2, `diagnose.py`): work lasted in 63% of runs when both demand and forgiveness were frozen, and in
0.2% or fewer when either could evolve. This is consistent with conditional work needing something that keeps partners strict (not tested).

Finite populations (200), pairs, exact expected incomes; the control lets everybody respond to a random other member's last act
instead of the partner's. Follows the scoping in [joint_harvest_partner_choice](../joint_harvest_partner_choice/) (RESULTS.md section 2).

```
.conda/bin/python -m pytest -q ecological_models/joint_harvest_reciprocity/tests
.conda/bin/python -m ecological_models.joint_harvest_reciprocity.screen --out <dir>
```
