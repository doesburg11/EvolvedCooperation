# Joint harvest with work that depends on the partner's last act

Two gatherers harvest more together than apart, and idling next to a worker pays. Does "I work as long as you did" keep joint work
going when all of it can mutate: how hard to work, what counts as work, and how much to forgive?

**Status: pre-registered 2026-12-13 ([PREREG.md](PREREG.md)), not run yet.**

Finite populations (200), pairs, exact expected incomes; the control lets everybody respond to a random other member's last act
instead of the partner's. Follows the scoping in [joint_harvest_partner_choice](../joint_harvest_partner_choice/) (RESULTS.md section 2).

```
.conda/bin/python -m pytest -q ecological_models/joint_harvest_reciprocity/tests
.conda/bin/python -m ecological_models.joint_harvest_reciprocity.screen --out <dir>
```
